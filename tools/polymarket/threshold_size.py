"""Porta de tamanho do Motor 1: volume dos contratos de preço de BTC, ETH e SOL na Polymarket. Só leitura pública.

Uso: python3 -m tools.polymarket.threshold_size collect|report PASTA
Plano: maelstrom-docs/plans/2026-12-31-polymarket-limiar-tamanho.md
"""
from __future__ import annotations

import gzip
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from tools.polymarket import informed_wallets as pm

Row = dict[str, Any]
CAP, CUT, COVER = 100, 1.7e6, .95
MONTHS, EXTRA = ("2026-09", "2026-10", "2026-11"), "2026-12"        # dezembro é só informativo
SEEN = pm.OUT / "markets"                                           # mercados já vistos na D-025, para conferir a cobertura

COIN = re.compile(r"\b(bitcoin|btc|ethereum|eth|ether|solana|sol)\b", re.I)
NOT_PRICE = re.compile(r"microstrategy|\betf|reserve|dominance|gas\b|flip|market cap|holdings?|\bbuy|purchase|\bhold", re.I)
UPDOWN = re.compile(r"up or down", re.I)
TOUCH = re.compile(r"\b(reach|hit|dip|touch|fall to|drop to|all[- ]time high|ath)\b", re.I)
RANGE = re.compile(r"\bbetween\b", re.I)
ABOVE = re.compile(r"\b(above|below|less than|greater than|more than|higher than|lower than|over|under|or higher|or lower)\b", re.I)


def kind(q: str) -> str | None:
    """acima | faixa | tocar | sobe-desce | outro; None se não é sobre BTC, ETH ou SOL."""
    if not COIN.search(q):
        return None
    if UPDOWN.search(q):
        return "sobe-desce"
    if NOT_PRICE.search(q) or not re.search(r"\d", q):
        return "outro"
    if TOUCH.search(q):
        return "tocar"
    if RANGE.search(q):
        return "faixa"
    return "acima" if ABOVE.search(q) else "outro"


def collect(root: Path, c: pm.Client) -> None:
    def get(path: str, params: Row, label: str) -> Any:
        r = c.get(pm.GAMMA + path, params, label)
        if r is None:                                               # qualquer 4xx, inclusive 401 e 403
            raise SystemExit(f"PAROU: {label} recusado")
        return r

    tag = {s: int(get(f"/tags/slug/{s}", {}, f"tag:{s}")["id"]) for s in ("crypto", "up-or-down")}
    raw = root / "events.jsonl.gz"
    for month in (*MONTHS, EXTRA):
        y, m = map(int, month.split("-"))
        after = f"{y + m // 12}-{m % 12 + 1:02d}-01T00:00:00Z"
        cursor, page = None, 0
        while True:
            r = get("/events/keyset", {"tag_id": tag["crypto"], "exclude_tag_id": tag["up-or-down"], "closed": "true", "limit": 100,
                                       "end_date_min": f"{month}-01T00:00:00Z", "end_date_max": after, "after_cursor": cursor}, f"{month}:{page}")
            events, cursor, page = r.get("events") or [], r.get("next_cursor"), page + 1
            with raw.open("ab") as f:
                f.write(gzip.compress(b"".join(json.dumps({"month": month, "markets": [
                    {k: x.get(k) for k in ("conditionId", "question", "startDate", "endDate", "volumeNum", "volume")} for x in e.get("markets") or []]}).encode() + b"\n" for e in events)))
            if page == 1 and events and sum(bool(UPDOWN.search(e.get("title") or "")) for e in events) > len(events) / 2:
                raise SystemExit("PAROU: o filtro não tirou as binárias de sobe-desce")
            if not cursor or not events:
                break
        with (root / "done.txt").open("a") as f:
            f.write(f"{month} {page}\n")
        print(month, "páginas", page, "consultas", c.n, flush=True)


def tidy(events: list[Row]) -> dict[str, Row]:
    """Um registro por contrato; o mês é o do fim do contrato."""
    out = {}
    for m in (m for e in events for m in e["markets"]):
        k, end, start = kind(m["question"] or ""), pm._iso(m["endDate"]), pm._iso(m["startDate"])
        if k and end:
            out[m["conditionId"]] = {"kind": k, "month": m["endDate"][:7], "volume": float(m["volumeNum"] or m["volume"] or 0),
                                     "long": start is not None and end - start >= 86_400, "question": m["question"]}
    return out


def table(markets: dict[str, Row]) -> dict[str, dict[str, Row]]:
    out: dict = defaultdict(lambda: defaultdict(lambda: {"contracts": 0, "volume": 0.0, "volume_1d": 0.0}))
    for m in markets.values():
        x = out[m["month"]][m["kind"]]
        x["contracts"] += 1
        x["volume"] += m["volume"]
        x["volume_1d"] += m["volume"] * m["long"]
    return {a: dict(b) for a, b in sorted(out.items())}


def judge(t: dict, done: set[str], cover: float) -> str:
    """PARAR usa todos os contratos 'acima de X'; PASSA exige os de 1 dia ou mais, nos três meses."""
    if not set(MONTHS) <= done or cover < COVER:
        return "INCONCLUSIVO"
    see = lambda key: [t.get(m, {}).get("acima", {}).get(key, 0.0) for m in MONTHS]
    if sum(see("volume")) / 3 < CUT:
        return "PARAR"
    return "PASSA" if min(see("volume_1d")) >= CUT else "INCONCLUSIVO"


def seen_before(folder: Path = SEEN) -> dict[str, Row]:
    """Contratos 'acima' e 'tocar' de US$ 500 mil ou mais que a D-025 já tinha listado no período."""
    out = {}
    for p in folder.glob("*/page_*.json"):
        for m in json.loads(p.read_text())["markets"]:
            if kind(m["question"]) in ("acima", "tocar") and pm.ts("2026-09-01") <= m["end"] < pm.ts("2026-12-01"):
                out[m["condition"]] = m
    return out


def report(root: Path, old: dict[str, Row]) -> Row:
    markets = tidy([json.loads(x) for x in gzip.open(root / "events.jsonl.gz", "rt")])
    done = {x.split()[0] for x in (root / "done.txt").read_text().splitlines()} if (root / "done.txt").exists() else set()
    miss = [m["question"] for c, m in old.items() if c not in markets]
    cover = 1 - len(miss) / len(old) if old else 0.0
    t = table(markets)
    big = lambda k: [[m["question"], m["month"], round(m["volume"])] for m in sorted((m for m in markets.values() if m["kind"] == k), key=lambda m: -m["volume"])[:15]]
    return {"verdict": judge(t, done, cover), "coverage": cover, "known": len(old), "missing": miss, "months_done": sorted(done), "table": t, "largest": {k: big(k) for k in ("acima", "tocar", "outro")}}


def main() -> None:
    mode, root = sys.argv[1], Path(sys.argv[2])
    root.mkdir(parents=True, exist_ok=True)
    if mode == "collect":
        if (root / "events.jsonl.gz").exists():
            raise SystemExit("já coletado")
        collect(root, pm.Client(root, cap=CAP))
        return
    out = report(root, seen_before())
    (root / "report.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
