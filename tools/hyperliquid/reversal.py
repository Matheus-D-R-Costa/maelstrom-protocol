"""Reversão de 3 e 5 dias entre os 20 perps de maior volume (D-052). 100% offline, zero consultas.

Uso: python3 -m tools.hyperliquid.reversal
Plano: maelstrom-docs/plans/2026-12-30-hyperliquid-reversao-curta.md
"""
from __future__ import annotations

import json
import random
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from tools.hyperliquid.momentum import SIDE_COST, metrics
from tools.hyperliquid.momentum_oos import MAKER_SIDE, load_prices, top_n
from tools.hyperliquid.size_factor import load_funding

RULES = {"R5": 5, "R3": 3}                       # janela do sinal = dias na carteira = número de partes
TOP, SIDE = 20, 5
COSTS = {**SIDE_COST, "maker": MAKER_SIDE}       # 19,5 / 54,5 / 5 bps por lado
ADVERSE = .00166                                 # funding diário cobrado contra nós nos dias faltantes
FIRST = int(datetime(2023, 5, 31, tzinfo=timezone.utc).timestamp() * 1000)   # primeira decisão: fechamento deste dia
BLOCK, DRAWS, TAIL = 20, 5000, .0125             # intervalo de 97,5%
MAX_SHARE, MIN_YEARS = .50, 3
FLOORS = {"base": (.15, 1.0), "maker": (.20, 1.0)}
OUT = Path("maelstrom-docs/raw/processed/2026-12-30-hyperliquid-reversao")
Series = dict[str, list[float | None]]
Pick = Callable[[int], tuple[list[str], list[str]]]


def picker(px: Series, tops: list[list[str]], back: int) -> Pick:
    """(comprar, vender) no fechamento i: as 5 que mais caíram e as 5 que mais subiram em `back` dias."""
    def pick(i: int) -> tuple[list[str], list[str]]:
        move = {c: px[c][i] / px[c][i - back] for c in tops[i]}  # type: ignore[operator]
        order = sorted(move, key=lambda c: (move[c], c))
        return (order[:SIDE], order[-SIDE:]) if len(order) >= 2 * SIDE else ([], [])
    return pick


def simulate(px: Series, fund: Series, pick: Pick, parts: int, cost: float, start: int, lag: int = 0, adverse: bool = False) -> dict[str, Any]:
    """Partes independentes com 1/parts do capital; a parte k troca nos dias start+k, start+k+parts, ... e fica em caixa antes disso.
    Posições em dólares. Decisão com dados até i−lag, execução no fechamento i; retorno e funding do dia i+1."""
    n = len(next(iter(px.values())))
    cash = [1 / parts] * parts                    # patrimônio de cada parte
    held: list[dict[str, float]] = [{} for _ in range(parts)]
    contrib: dict[str, float] = defaultdict(float)
    legs = {"long": 0.0, "short": 0.0, "funding": 0.0, "cost": 0.0}
    rets, turnover, missing, position_days, exits = [], 0.0, 0, 0, []
    before = 1.0

    def pay(k: int, coin: str, traded: float, equity: float) -> None:
        nonlocal turnover
        cash[k] -= traded * cost
        contrib[coin] -= traded * cost
        legs["cost"] -= traded * cost
        turnover += traded / equity
    for i in range(start, n - 1):
        k = (i - start) % parts
        buy, sell = pick(i - lag)
        size = cash[k] / (2 * SIDE)
        live = lambda c: px[c][i] is not None
        target = {**{c: size for c in buy if live(c)}, **{c: -size for c in sell if live(c)}}
        for c in sorted(set(target) | set(held[k])):
            pay(k, c, abs(target.get(c, 0.0) - held[k].get(c, 0.0)), before)
        held[k] = target
        for k in range(parts):
            for c, v in list(held[k].items()):
                a, b = px[c][i], px[c][i + 1]
                if b is None:                     # delistada: sai no último fechamento
                    pay(k, c, abs(v), before)
                    exits.append(c)
                    del held[k][c]
                    continue
                f = fund[c][i + 1]
                position_days += 1
                missing += f is None
                paid = v * f if f is not None else abs(v) * ADVERSE if adverse else 0.0
                gain = v * (b / a - 1)  # type: ignore[operator]
                cash[k] += gain - paid
                contrib[c] += gain - paid
                legs["long" if v > 0 else "short"] += gain
                legs["funding"] -= paid
                held[k][c] = v + gain
        if i == n - 2:
            for k in range(parts):
                for c, v in held[k].items():
                    pay(k, c, abs(v), before)
        if min(cash) <= 0:
            raise ValueError("uma das partes quebrou")
        rets.append(sum(cash) / before - 1)
        before = sum(cash)
    return {"rets": rets, "contrib": dict(contrib), "legs": legs, "turnover": turnover, "missing_funding": missing,
            "position_days": position_days, "delisted_exits": exits}


def interval(rets: list[float]) -> list[float]:
    """Intervalo de 97,5% da média diária, sorteando blocos circulares de 20 dias."""
    n, rng = len(rets), random.Random(52)
    double = rets + rets[:BLOCK]
    sums = [sum(double[i:i + BLOCK]) for i in range(n)]
    m = -(-n // BLOCK)
    means = sorted(sum(rng.choices(sums, k=m)) / (m * BLOCK) for _ in range(DRAWS))
    return [means[int(TAIL * DRAWS)], means[int((1 - TAIL) * DRAWS) - 1]]


def summary(sim: dict[str, Any], days: list[int], start: int) -> dict[str, Any]:
    m = metrics(sim["rets"], days, sim["contrib"], start=start)
    recent = 1.0
    for y in ("2025", "2026"):
        recent *= 1 + m["years"].get(y, {"return": 0.0})["return"]
    order = sorted(sim["contrib"].items(), key=lambda x: x[1])
    return {k: v for k, v in m.items() if k != "contrib"} | {"recent": recent - 1, "interval": interval(sim["rets"]), "worst": order[:5], "best": order[:-6:-1],
                                                             **{k: v for k, v in sim.items() if k not in ("rets", "contrib")}}


def passes(m: dict[str, Any], late: dict[str, Any], route: str) -> dict[str, bool]:
    cagr, sharpe = FLOORS[route]
    return {"retorno": m["cagr"] >= cagr, "sharpe": m["sharpe"] >= sharpe, "intervalo": m["interval"][0] > 0,
            "anos": sum(y["return"] > 0 for y in m["years"].values()) >= MIN_YEARS, "2025-2026": m["recent"] > 0,
            "moeda": m["max_coin_share"] is not None and m["max_coin_share"] <= MAX_SHARE, "atraso": late["cagr"] > 0}


def verdict(res: dict[str, Any]) -> str:
    """`res[regra|custo]` e `res[regra|custo|atraso]`."""
    for route, word in (("base", "PASSAR"), ("maker", "INCONCLUSIVO")):
        if any(all(passes(res[f"{r}|{route}"], res[f"{r}|{route}|atraso"], route).values()) for r in RULES):
            return word
    return "PARAR"


def final(zero: str, adverse: str) -> str:
    return zero if zero == adverse else "INCONCLUSIVO"


def analyze() -> dict[str, Any]:
    days, px, dvol, _ = load_prices()
    start = days.index(FIRST)
    tops = [top_n(px, dvol, i, TOP) if i >= start - 1 else [] for i in range(len(days))]
    fund, _ = load_funding(days, sorted(px))
    book: dict[str, dict[str, Any]] = {}
    for adverse in (False, True):
        res: dict[str, Any] = {}
        for rule, h in RULES.items():
            pick = picker(px, tops, h)
            for scen, cost in COSTS.items():
                for lag in (0, 1):
                    if scen == "pess" and lag:
                        continue
                    res[f"{rule}|{scen}" + ("|atraso" if lag else "")] = summary(simulate(px, fund, pick, h, cost, start, lag, adverse), days, start)
        book["adverse" if adverse else "zero"] = res
    words = {k: verdict(v) for k, v in book.items()}
    return {"verdict": final(words["zero"], words["adverse"]), "by_funding": words, "first_return_day": days[start + 1], "last_day": days[-1], "api_calls": 0,
            "checks": {f"{r}|{s}": passes(book["zero"][f"{r}|{s}"], book["zero"][f"{r}|{s}|atraso"], s) for r in RULES for s in FLOORS}, "results": book}


def main() -> None:
    out = analyze()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "analysis.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "results"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
