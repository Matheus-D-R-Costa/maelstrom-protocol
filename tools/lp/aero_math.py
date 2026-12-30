"""Conta do LP da Aero (D-054), sem rede: posição, intervalos e regra.

Plano: maelstrom-docs/plans/2026-12-30-aero-slipstream-lp-realizado.md
"""
from __future__ import annotations

import random
from collections.abc import Callable
from typing import Any

CUT, LEVEL, TAX, DRAWS = .01, .975, .003, 10_000
MIN_POSITIONS, MIN_OWNERS, MIN_POOLS, MAX_FAILED, TOP = 300, 100, 8, .05, 3
MIN_MOMENTS, MIN_KIND = 30, 5                               # momentos de nascimento ao todo; e em pregão e em fim de semana
Q96 = 2.0 ** 96
Row = dict[str, Any]
Value = Callable[[int, float, float], float]                # (bloco, quantidade0, quantidade1) -> dólares


def amounts(liquidity: float, low: int, high: int, sqrt: float) -> tuple[float, float]:
    """Tokens crus dentro de uma faixa, dado o preço (raiz, sem o 2^96)."""
    a, b = 1.0001 ** (low / 2), 1.0001 ** (high / 2)
    s = min(max(sqrt, a), b)
    return liquidity * (1 / s - 1 / b), liquidity * (s - a)


def account(events: list[Row], end: Row, value: Value, aero: Callable[[int], float], when: Callable[[int], float], gas: float) -> Row:
    """Resultado de uma posição. `end` traz bloco, tokens restantes e AERO ainda não sacado."""
    basket, liquidity, capital, last = [0.0, 0.0], 0, 0.0, 0.0
    dep = out = hold = reward = usd_days = 0.0
    for e in sorted(events, key=lambda e: (e["block"], e["index"])):
        b, t = e["block"], when(e["block"])
        usd_days += capital * (t - last) / 86400
        last = t
        if e["kind"] == "in":
            v = value(b, e["a0"], e["a1"])
            dep, capital, liquidity = dep + v, capital + v, liquidity + e["liquidity"]
            basket = [basket[0] + e["a0"], basket[1] + e["a1"]]
        elif e["kind"] == "out" and liquidity:
            f = min(1.0, e["liquidity"] / liquidity)
            hold += f * value(b, *basket)
            basket, capital, liquidity = [x * (1 - f) for x in basket], capital * (1 - f), liquidity - e["liquidity"]
        elif e["kind"] == "collect":
            out += value(b, e["a0"], e["a1"])
        elif e["kind"] == "aero":
            reward += e["amount"] * aero(b)
    b = end["block"]
    usd_days += capital * (when(b) - last) / 86400
    out += value(b, end["a0"], end["a1"])
    hold += value(b, *basket)
    reward += end["aero"] * aero(b)
    cost = gas + TAX * reward
    return {"deposit": dep, "usd_days": usd_days, "aero": reward, "gas": gas, "price_and_fees": out - hold, "vs_hold": out + reward - hold - cost,
            "dollars": out + reward - dep - cost, "vs_hold_swaps": out + reward - hold - cost - TAX * (dep + out) / 2}


def rate(rows: list[Row], key: str = "vs_hold") -> float:
    """Fração do capital por 30 dias."""
    time = sum(r["usd_days"] for r in rows)
    return 30 * sum(r[key] for r in rows) / time if time else 0.0


def interval(rows: list[Row], by: str, key: str = "vs_hold", seed: int = 20261230) -> tuple[float, float]:
    groups: dict[str, list[float]] = {}
    for r in rows:
        g = groups.setdefault(r[by], [0.0, 0.0])
        g[0] += r[key]
        g[1] += r["usd_days"]
    pairs, rng, out = list(groups.values()), random.Random(seed), []
    for _ in range(DRAWS):
        pick = rng.choices(pairs, k=len(pairs))
        out.append(30 * sum(p[0] for p in pick) / max(1e-9, sum(p[1] for p in pick)))
    out.sort()
    cut = int(DRAWS * (1 - LEVEL) / 2)
    return out[cut], out[-cut - 1]


def without_top(rows: list[Row], n: int = TOP) -> float:
    total: dict[str, float] = {}
    for r in rows:
        total[r["owner"]] = total.get(r["owner"], 0) + r["vs_hold"]
    top = set(sorted(total, key=lambda o: -total[o])[:n])
    return rate([r for r in rows if r["owner"] not in top])


def judge(rows: list[Row], failed: int) -> Row:
    owners, pools = {r["owner"] for r in rows}, {r["pool"] for r in rows}
    moments = {r["moment"]: r["when"] for r in rows}
    kinds = [sum(w == k for w in moments.values()) for k in ("pregão", "fim de semana")]
    out: Row = {"positions": len(rows), "owners": len(owners), "pools": len(pools), "moments": len(moments), "moments_open_weekend": kinds, "failed": failed}
    if not rows:
        return out | {"verdict": "INCONCLUSIVO", "why": "sem posições"}
    three = [interval(rows, by) for by in ("owner", "pool", "moment")]
    low, high = max(three, key=lambda x: x[1] - x[0])
    main, dollars, rest = rate(rows), rate(rows, "dollars"), without_top(rows)
    out |= {"vs_hold": main, "interval": [low, high], "dollars": dollars, "without_top3": rest, "vs_hold_with_swaps": rate(rows, "vs_hold_swaps")}
    if len(rows) < MIN_POSITIONS or len(owners) < MIN_OWNERS or len(pools) < MIN_POOLS or len(moments) < MIN_MOMENTS or min(kinds) < MIN_KIND:
        word, why = "INCONCLUSIVO", "amostra abaixo do mínimo"
    elif failed > MAX_FAILED * (len(rows) + failed):
        word, why = "INCONCLUSIVO", "mais de 5% de falhas"
    elif main <= 0 or high < CUT:
        word, why = "PARAR", "perde para segurar os tokens" if main <= 0 else "intervalo inteiro abaixo de 1%"
    elif main >= CUT and low > 0 and dollars > 0 and rest > 0:
        word, why = "SEGUE", "passou em todas"
    else:
        word, why = "INCONCLUSIVO", "entre os cortes"
    return out | {"verdict": word, "why": why}
