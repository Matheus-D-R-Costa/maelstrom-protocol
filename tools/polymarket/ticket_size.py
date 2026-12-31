"""Etapa 1 dos bilhetes: dólares pagos em compras de até 15 centavos de "acima de X", BTC e ETH. Só leitura pública.

Uso: python3 -m tools.polymarket.ticket_size collect|report PASTA
Plano: maelstrom-docs/plans/2026-12-31-polymarket-bilhetes-contra-opcoes.md
"""
from __future__ import annotations

import gzip
import json
import random
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from tools.polymarket import informed_wallets as pm
from tools.polymarket.threshold_size import MONTHS, kind

Row = dict[str, Any]
LISTING = Path("maelstrom-docs/raw/processed/2026-12-31-polymarket-limiar/events.jsonl.gz")
CAP, DRAWS, PAGES, SEED, REPS = 300, 20, 15, 20261231, 5000          # 20 sorteios por mês; até 15 páginas por contrato
CHEAP, DAY, CUT, MAX_LOST = .15, 86_400, 1.7e6, 6
BANDS = (.05, .15, .40, .60, .85, 1.01)
COIN = re.compile(r"\b(bitcoin|btc|ethereum|eth)\b", re.I)


def universe(listing: Path = LISTING) -> dict[str, list[Row]]:
    """Contratos 'acima de X' de BTC e ETH com 1 dia ou mais, por mês do fim, com o volume publicado."""
    out: dict[str, dict[str, Row]] = defaultdict(dict)
    for line in gzip.open(listing, "rt"):
        for m in json.loads(line)["markets"]:
            q, end, start = m["question"] or "", pm._iso(m["endDate"]), pm._iso(m["startDate"])
            volume = float(m["volumeNum"] or m["volume"] or 0)
            if kind(q) == "acima" and COIN.search(q) and "difficulty" not in q.lower() and start and end and end - start >= DAY and volume > 0:
                out[m["endDate"][:7]][m["conditionId"]] = {"condition": m["conditionId"], "question": q, "end": end, "volume": volume}
    return {m: sorted(out[m].values(), key=lambda x: x["condition"]) for m in MONTHS}


def draw(everyone: dict[str, list[Row]]) -> dict[str, list[Row]]:
    """Sorteio com reposição e chance proporcional ao volume: um contrato pode sair duas vezes e conta duas vezes."""
    rng = random.Random(SEED)
    return {m: rng.choices(x, weights=[c["volume"] for c in x], k=DRAWS) for m, x in everyone.items()}


def read(c: pm.Client, condition: str, label: str) -> Row:
    rows, cursor = [], None
    for k in range(PAGES):
        r = c.get(f"{pm.DATA}/v2/trades", {"condition": condition, "taker_only": "true", "limit": 1000, "cursor": cursor}, f"{label}:p{k}")
        if r is None:                                                 # qualquer 4xx, inclusive 401 e 403
            raise SystemExit(f"PAROU: {label} recusado")
        rows += r.get("data") or []
        cursor = (r.get("pagination") or {}).get("next_cursor")
        if not cursor or not r.get("data"):
            return {"whole": True, "rows": rows}
    return {"whole": False, "rows": rows}


def collect(root: Path, c: pm.Client, sample: dict[str, list[Row]]) -> None:
    order = [x[i] for i in range(DRAWS) for x in sample.values()]      # alterna os meses: se faltar consulta, falta igual
    for i, m in enumerate(dict((x["condition"], x) for x in order).values()):
        path = root / "trades" / f"{m['condition']}.json.gz"
        if path.exists():
            continue
        try:
            got = read(c, m["condition"], f"t{i}")
        except pm.ItemFailed:
            got = {"whole": False, "rows": []}
        got["rows"] = pm.slim(got["rows"], ("token_id", "side", "price", "size", "timestamp"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gzip.compress(json.dumps(got).encode()))
        if i % 10 == 9:
            print(i + 1, "contratos,", c.n, "consultas", flush=True)


def when(t: Any) -> int:
    return int(t) if str(t).isdigit() else pm._iso(t)


def measure(m: Row, rows: list[Row]) -> Row:
    """Soma de um contrato. Bilhete = compra de até 15 centavos, de qualquer lado, com 24 horas ou mais até o fim."""
    out: Row = {"shares": 0.0, "paid": 0.0, "ticket": 0.0, "ticket_shares": 0.0, "ticket_last_day": 0.0, "ticket_1_3d": 0.0, "last_day_shares": 0.0, "bands": [0.0] * len(BANDS)}
    for t in rows:
        p, s, left = float(t["price"]), float(t["size"]), m["end"] - when(t["timestamp"])
        out["shares"] += s
        out["paid"] += p * s
        out["last_day_shares"] += s * (left < DAY)
        if t["side"] != "BUY":
            continue
        out["bands"][next(i for i, b in enumerate(BANDS) if p <= b)] += p * s
        if p <= CHEAP and left >= DAY:
            out["ticket"] += p * s
            out["ticket_shares"] += s
            out["ticket_1_3d"] += p * s * (left < 3 * DAY)
        elif p <= CHEAP:
            out["ticket_last_day"] += p * s
    return out


def judge(low: float, high: float, lost: int) -> str:
    if lost > MAX_LOST:
        return "INCONCLUSIVO"
    return "PARAR" if high < CUT else "PASSA" if low >= CUT else "INCONCLUSIVO"


def report(root: Path, everyone: dict[str, list[Row]], sample: dict[str, list[Row]]) -> Row:
    got, lost = {}, set()
    for m in (m for x in sample.values() for m in x):
        path = root / "trades" / f"{m['condition']}.json.gz"
        d = json.loads(gzip.decompress(path.read_bytes())) if path.exists() else {"whole": False}
        if d["whole"]:
            got[m["condition"]] = measure(m, d["rows"])
        else:
            lost.add(m["condition"])
    total = {k: sum(c["volume"] for c in x) for k, x in everyone.items()}
    ratio = lambda key: {k: [got[m["condition"]][key] / m["volume"] for m in x if m["condition"] in got] for k, x in sample.items()}

    def month(key: str) -> dict[str, float]:
        return {k: total[k] * statistics.fmean(v) if v else 0.0 for k, v in ratio(key).items()}

    r, rng = ratio("ticket"), random.Random(SEED)
    whole = all(r.values())
    reps = sorted(statistics.fmean(total[k] * statistics.fmean(rng.choices(v, k=len(v))) for k, v in r.items()) for _ in range(REPS)) if whole else [0.0, float("inf")] * (REPS // 2)
    low, high = (reps[int(REPS * .025)], reps[int(REPS * .975) - 1]) if whole else (0.0, float("inf"))
    seen = [got[m["condition"]] | {"volume": m["volume"]} for x in sample.values() for m in x if m["condition"] in got]
    bands = [statistics.fmean(sum(total.values()) / 3 * s["bands"][i] / s["volume"] for s in seen) for i in range(len(BANDS))] if seen else []
    return {"verdict": judge(low, high, len(lost)), "ticket_usd_month": statistics.fmean(month("ticket").values()), "low": low, "high": high, "by_month": month("ticket"),
            "contracts": len(got), "lost": sorted(lost), "field_total": total,
            "field_vs_shares": statistics.median(s["shares"] / s["volume"] for s in seen) if seen else None, "field_vs_paid": statistics.median(s["paid"] / s["volume"] for s in seen) if seen else None,
            **{f"{k}_month": statistics.fmean(month(k).values()) for k in ("paid", "ticket_shares", "ticket_1_3d", "ticket_last_day", "last_day_shares")},
            "buy_usd_by_band": dict(zip(map(str, BANDS), bands))}


def main() -> None:
    mode, root = sys.argv[1], Path(sys.argv[2])
    root.mkdir(parents=True, exist_ok=True)
    everyone = universe()
    sample = draw(everyone)
    if mode == "collect":
        (root / "sample.json").write_text(json.dumps(sample, ensure_ascii=False, indent=1) + "\n")
        c = pm.Client(root, cap=CAP)
        collect(root, c, sample)
        print("fim,", c.n, "consultas")
        return
    out = report(root, everyone, sample)
    (root / "report.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
