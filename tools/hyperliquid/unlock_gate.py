"""Porta de entrada do V4: calendário de *unlocks* da época e contagem de *cliffs* (offline) — D-029.

Regra fixada antes: maelstrom-docs/plans/2026-12-24-unlocks-porta-entrada.md. Não lê preços.

    python3 -m tools.hyperliquid.unlock_gate
"""
from __future__ import annotations

import gzip
import json
import re
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from tools.hyperliquid.momentum_oos import write_manifest

OUT = Path("maelstrom-docs/raw/processed/2026-12-24-unlocks-porta")
CANDLES = Path("maelstrom-docs/raw/processed/2026-12-22-hyperliquid-momentum-oos/candles")
LEAD, MERGE, MIN_SHARE, NEED, MAX_AGE, INDEP = 14, 3, 0.02, 200, 120, 28
INSIDER = re.compile(r"team|investor|advis|seed|private|contributor|founder|backer|partner|strategic|series|vc\b|"
                     r"insider|employee|early", re.I)
NEXT = re.compile(r'__NEXT_DATA__" type="application/json"[^>]*>(.*?)</script>', re.S)


def day(y: int, m: int, d: int = 1) -> int:
    return int(datetime(y, m, d, tzinfo=timezone.utc).timestamp()) // 86400


START, END = day(2024, 1), day(2026, 12)
Event = dict[str, Any]


def iso(d: int) -> str:
    return datetime.fromtimestamp(d * 86400, timezone.utc).date().isoformat()


def norm(ticker: str) -> str:
    return (ticker[1:] if ticker[:1] == "k" and ticker[1:].isupper() else ticker).upper()


def parse(html: str) -> dict[str, dict[str, Any]] | None:
    """símbolo → {name, circ, events: [(dia, tokens, insider)]}; símbolo ambíguo sai. None se ilegível ou sem cronograma."""
    m = NEXT.search(html)
    data = json.loads(m[1])["props"].get("pageProps", {}).get("data") if m else None
    if not isinstance(data, list) or not any(p.get("events") for p in data):     # layout novo: sem cronograma
        return None
    seen = Counter(str(p.get("tSymbol") or "").upper() for p in data)
    out = {}
    for p in data:
        sym, circ = str(p.get("tSymbol") or "").upper(), p.get("circSupply")
        if not sym or seen[sym] > 1 or not circ or circ <= 0:
            continue
        out[sym] = {"name": p.get("name"), "circ": float(circ), "events": cliffs(p.get("events") or [])}
    return out


def cliffs(events: list[dict]) -> list[tuple[int, float, bool]]:
    out = []
    for e in events:
        text = e.get("description") or ""
        if not text.startswith("A cliff of") or e.get("category") == "noncirculating":
            continue
        try:
            d = int(float(e["timestamp"])) // 86400
        except (TypeError, ValueError):
            continue
        cat = e.get("category")
        out.append((d, float(sum(n or 0 for n in e.get("noOfTokens") or [])),
                    cat in ("insiders", "privateSale") or bool(INSIDER.search(text))))
    return sorted(out)


def merged(events: list[tuple[int, float, bool]], circ: float, insiders: bool = False) -> list[tuple[int, float]]:
    """Une *cliffs* a ≤ MERGE dias do primeiro do grupo; devolve (dia, fração da oferta circulante)."""
    out: list[list[float]] = []
    for d, n, ins in events:
        if insiders and not ins:
            continue
        if out and d - out[-1][0] <= MERGE:
            out[-1][1] += n / circ
        else:
            out.append([d, n / circ])
    return [(int(d), s) for d, s in out]


def listed(days: set[int], d: int) -> bool:
    return any(x in days for x in range(d - 2, d + 1)) and any(x in days for x in range(d - 21, d - 13))


def count(snaps: dict[int, dict], perps: dict[str, set[int]], lead: int = LEAD, insiders: bool = False) -> list[Event]:
    out = []
    caps = sorted(snaps)
    for i, cap in enumerate(caps):
        lo, hi = cap + lead, caps[i + 1] + lead if i + 1 < len(caps) else END
        for sym, p in snaps[cap].items():
            if sym not in perps:
                continue
            for d, share in merged(p["events"], p["circ"], insiders):
                if max(lo, START) <= d < min(hi, END) and share >= MIN_SHARE and listed(perps[sym], d):
                    if any(e["sym"] == sym and abs(e["day"] - d) <= MERGE for e in out[-400:]):
                        continue
                    out.append({"sym": sym, "name": p["name"], "day": d, "share": share, "cap": cap})
    return out


def independent(events: list[Event]) -> int:
    n, last = 0, {}
    for e in sorted(events, key=lambda e: e["day"]):
        if e["day"] - last.get(e["sym"], -10**6) >= INDEP:
            n, last[e["sym"]] = n + 1, e["day"]
    return n


def coverage(caps: list[int]) -> list[str]:
    """Meses sem captura legível nos MAX_AGE dias anteriores ao início."""
    months = [day(y, m) for y in (2024, 2025, 2026) for m in range(1, 13) if day(y, m) < END]
    return [iso(m)[:7] for m in months if not any(m - MAX_AGE <= c < m for c in caps)]


def confirmed(events: list[Event], snaps: dict[int, dict]) -> dict[str, int]:
    c: Counter[str] = Counter()
    for e in events:
        after = next((snaps[k] for k in sorted(snaps) if k > e["day"] and e["sym"] in snaps[k]), None)
        if after is None:
            c["sem_captura_posterior"] += 1
            continue
        old = snaps[e["cap"]][e["sym"]]
        tokens = e["share"] * old["circ"]
        same = any(abs(d - e["day"]) <= MERGE and abs(s - tokens) <= 0.2 * tokens
                   for d, s in merged(after[e["sym"]]["events"], 1.0))
        c["igual" if same else "mudou"] += 1
    return dict(c)


def main() -> None:
    snaps, unread = {}, []
    for f in sorted((OUT / "raw").glob("*.html.gz")):
        p = parse(gzip.open(f, "rt", encoding="utf-8", errors="replace").read())
        t = f.name[:8]
        if p is None:
            unread.append(t)
        else:
            snaps[day(int(t[:4]), int(t[4:6]), int(t[6:]))] = p
    perps: dict[str, set[int]] = defaultdict(set)
    for f in CANDLES.glob("*.json"):
        j = json.loads(f.read_text(encoding="utf-8"))
        perps[norm(j["coin"])] |= {int(c[0]) // 86_400_000 for c in j["candles"]}
    ev = count(snaps, perps)
    gaps = coverage(sorted(snaps))
    ages = [e["day"] - e["cap"] for e in ev]
    by: dict[str, list[Event]] = defaultdict(list)
    for e in ev:
        by[e["sym"]].append(e)
    res = {"capturas_legiveis": [iso(c) for c in sorted(snaps)], "capturas_ilegiveis": unread,
           "meses_sem_captura": gaps, "criterio_1_fonte": not gaps,
           "cliffs": len(ev), "criterio_2_quantidade": len(ev) >= NEED,
           "veredito": "PODE PROPOR PLANO" if not gaps and len(ev) >= NEED else "ENCERRAR V4",
           "moedas": len(by), "moedas_hl_com_calendario": len({s for p in snaps.values() for s in p} & set(perps)),
           "por_ano": dict(sorted(Counter(iso(e["day"])[:4] for e in ev).items())),
           "independentes_28d": independent(ev),
           "tamanho_mediano": statistics.median(e["share"] for e in ev) if ev else None,
           "acima_de_5pct": sum(e["share"] >= 0.05 for e in ev),
           "idade_captura_mediana_dias": statistics.median(ages) if ages else None,
           "antecedencia_7d": len(count(snaps, perps, 7)), "antecedencia_28d": len(count(snaps, perps, 28)),
           "investidores_e_equipe": {"cliffs": len(i := count(snaps, perps, insiders=True)),
                                     "independentes_28d": independent(i), "moedas": len({e["sym"] for e in i})},
           "confirmacao_posterior": confirmed(ev, snaps),
           "por_moeda": {s: {"nome": v[0]["name"], "n": len(v)} for s, v in
                         sorted(by.items(), key=lambda kv: -len(kv[1]))}}
    text = json.dumps(res, indent=1, ensure_ascii=False)
    (OUT / "gate.json").write_text(text + "\n", encoding="utf-8")
    write_manifest(OUT, ("raw",), "*.html.gz")
    print(text)


if __name__ == "__main__":
    main()
