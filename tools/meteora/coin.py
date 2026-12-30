"""LP só com SOL na Meteora: a escolha da moeda vira regra? (D-045). Só leitura pública da API da Meteora, sem conta nem chave.

Uso: python3 -m tools.meteora.coin pilot PASTA_DO_PASSO_2 PASTA_DO_CUSTO_DE_VENDA PASTA_DE_SAIDA
O piloto não calcula retorno. Plano: maelstrom-docs/plans/2026-12-30-meteora-escolha-de-moeda.md
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
import time
from pathlib import Path
from typing import Any

from tools.meteora.lp_realized import SOL, Client, read_rows

SEED, POOLS, LONG, CAP, CAP_STAGE1 = 20261231, 40, 5, 200, 9_000
STEP, HOUR, DAY, WEEK = 300, 3600, 86400, 7 * 86400
SHARE, NEAR = .9, .10
Row = dict[str, Any]


# --- Variáveis conhecidas antes da entrada ---
def before(candles: list[Row], opened: int) -> list[Row]:
    """Velas de 5 minutos da hora anterior, só as já fechadas na entrada."""
    return [c for c in candles if opened - HOUR <= c["timestamp"] and c["timestamp"] + STEP <= opened]


def features(created: int, candles: list[Row], opened: int, inverted: bool = False) -> Row:
    """Idade em segundos, volume e variação de preço da hora anterior. Sem vela fechada, só a idade."""
    past = before(candles, opened)
    move = None
    if past and past[0]["open"] > 0 and past[-1]["close"] > 0:
        move = past[-1]["close"] / past[0]["open"]
        move = (1 / move if inverted else move) - 1
    return {"age": opened - created, "volume": sum(c["volume"] for c in past) if past else None, "move": move}


# --- Piloto ---
def candles(c: Client, pool: str, frame: str, start: int, end: int) -> list[Row]:
    d = c.get(f"/pools/{pool}/ohlcv?timeframe={frame}&start_time={start}&end_time={end}")
    return sorted((d or {}).get("data") or [], key=lambda x: x["timestamp"])


def near_top(rows: list[Row], opened: int, top: float, inverted: bool) -> bool | None:
    """O topo da faixa (SOL por memecoin) cabe na vela da entrada, com 10% de folga? Sem negócio nela, usa a anterior."""
    past = [r for r in rows if r["timestamp"] <= opened]
    if not past or past[-1]["low"] <= 0:
        return None
    lo, hi = past[-1]["low"], past[-1]["high"]
    if inverted:
        lo, hi = 1 / hi, 1 / lo
    return lo * (1 - NEAR) <= top <= hi * (1 + NEAR)


def covers(rows: list[Row], first: int, last: int) -> bool:
    """A resposta longa chega às duas pontas em que sabemos que havia atividade?"""
    return bool(rows) and rows[0]["timestamp"] <= first + HOUR and rows[-1]["timestamp"] >= last - HOUR


def windows(entries: list[int], span: int) -> int:
    """Quantas respostas de `span` segundos cobrem todas as entradas e a hora anterior a cada uma."""
    n, end = 0, -1
    for t in sorted(entries):
        if t > end:
            n, end = n + 1, t - HOUR + span
    return n


def share(ok: list[bool]) -> float:
    return sum(ok) / len(ok) if ok else 0.0


def pilot(entries: dict[str, list[Row]], c: Client) -> Row:
    """`entries`: pool → posições de outubro e novembro, com `opened` e `hi`."""
    rng, now, rows = random.Random(SEED), int(time.time()), []
    for p in rng.sample(sorted(entries), POOLS):
        e = rng.choice(sorted(entries[p], key=lambda x: x["id"]))
        info, day = c.get(f"/pools/{p}"), e["opened"] // DAY * DAY
        if not info:
            rows.append({"pool": p, "opened": e["opened"], "found": False})
            continue
        fine, created = candles(c, p, "5m", day - HOUR, day + DAY - 1), info["created_at"] // 1000
        life, inverted = candles(c, p, "24h", created // DAY * DAY, now), info["token_x"]["address"] == SOL
        total, summed = info["cumulative_metrics"]["volume"], sum(x["volume"] for x in life)
        same_day = [x["volume"] for x in life if x["timestamp"] == day]
        rows.append({"pool": p, "opened": e["opened"], "found": True, "created": created, "dead": not info["volume"]["24h"], "inverted": inverted, "candles": len(fine),
                     "dense": len(fine) > 1 and all(b["timestamp"] - a["timestamp"] == STEP for a, b in zip(fine, fine[1:])),
                     "price_ok": near_top(fine, e["opened"], e["hi"], inverted), "features": features(created, fine, e["opened"], inverted),
                     "volume_ratio": summed / total if total else None,
                     "day_ratio": sum(x["volume"] for x in fine if x["timestamp"] >= day) / same_day[0] if same_day and same_day[0] else None})
    spread = lambda p: max(x["opened"] for x in entries[p]) - min(x["opened"] for x in entries[p])
    long = []
    for p in sorted(entries, key=lambda p: (-spread(p), p))[:LONG]:
        first, last = min(x["opened"] for x in entries[p]), max(x["opened"] for x in entries[p])
        times = sorted(x["opened"] for x in entries[p])
        stop = max(t for t in times if t <= first + WEEK - HOUR)
        whole, week = candles(c, p, "5m", first - HOUR, last), candles(c, p, "5m", first - HOUR, stop)
        long.append({"pool": p, "days": (last - first) / DAY, "whole": len(whole), "whole_ok": covers(whole, first, last), "week": len(week), "week_ok": covers(week, first, stop)})
    return judge(rows, long, entries) | {"calls": c.n}


def judge(rows: list[Row], long: list[Row], entries: dict[str, list[Row]]) -> Row:
    found = [r for r in rows if r["found"]]
    ratios = [r["volume_ratio"] for r in found if r["volume_ratio"] is not None]
    span = 62 * DAY if all(r["whole_ok"] for r in long) else WEEK if all(r["week_ok"] for r in long) else DAY
    need = len(entries) + sum(windows([x["opened"] for x in e], span) for e in entries.values())
    prices = [r["price_ok"] for r in found if r["price_ok"] is not None]
    checks = {"1_velas_antigas": share([r["found"] and r["candles"] > 0 for r in rows]) >= SHARE,
              "2_preco": share(prices) >= SHARE,
              "3_volume_em_dolar": share([abs(x - 1) <= NEAR for x in ratios]) >= SHARE,
              "4_cabe_no_teto": need <= CAP_STAGE1}
    return {"pilot": "PASSOU" if all(checks.values()) else "PARAR E AVISAR", "checks": checks,
            "with_candles": sum(r["found"] and r["candles"] > 0 for r in rows), "pools": len(rows), "dead": sum(r["dead"] for r in found), "inverted": sum(r["inverted"] for r in found),
            "price_checked": len(prices), "price_ok": sum(prices), "volume_checked": len(ratios), "volume_ratio_median": st.median(ratios) if ratios else None,
            "with_hour_before": sum(r["features"]["volume"] is not None for r in found), "with_move": sum(r["features"]["move"] is not None for r in found),
            "span_days": span // DAY, "stage1_calls": need, "long": long, "rows": rows}


def load(step2: Path, sale: Path) -> dict[str, list[Row]]:
    """Só horário de entrada e topo da faixa; nenhum campo de resultado é usado."""
    opened = {p["id"]: p["opened"] for r in read_rows(step2 / "draws.jsonl") if "wallet" in r for p in r["wallet"]["positions"]}
    out: dict[str, list[Row]] = {}
    for r in read_rows(sale / "positions.jsonl"):
        for p in r.get("positions", []):
            out.setdefault(p["pool"], []).append({"id": p["id"], "opened": opened[p["id"]], "hi": p["hi"]})
    return out


def main(argv: list[str]) -> None:
    if len(argv) != 4 or argv[0] != "pilot":
        raise SystemExit(__doc__)
    root = Path(argv[3])
    root.mkdir(parents=True, exist_ok=True)
    text = json.dumps(pilot(load(Path(argv[1]), Path(argv[2])), Client(root, {"api": CAP})), indent=1, ensure_ascii=False)
    (root / "pilot.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
