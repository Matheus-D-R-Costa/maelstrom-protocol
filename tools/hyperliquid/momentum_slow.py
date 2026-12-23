"""Momentum lento S1/S2, teste final 100% OFFLINE sobre os dados do momentum fora da amostra (D-018).

Plano (regras e critério fixados antes): maelstrom-docs/plans/2026-12-23-hyperliquid-momentum-lento.md.
Lê candles/, funding/ e universe.json já em disco; zero consultas à API.

    python3 -m tools.hyperliquid.momentum_slow
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from tools.hyperliquid.momentum import SIDE_COST, metrics, simulate
from tools.hyperliquid.momentum_oos import MAKER_SIDE, OUT as OOS, load_funding, load_prices

LOOKBACK = 30
EVERY = 14
S1_N = 3
S2_LONG, S2_SHORT = 3, 5
START_MS = int(datetime(2023, 1, 30, tzinfo=timezone.utc).timestamp() * 1000)
YEARS = ("2023", "2024", "2025", "2026")
MIN_POSITIVE_YEARS = 3
MAX_SHARE = 0.50
S1_ROUTES = {"base": (0.15, 0.8), "maker": (0.20, 1.0)}
S2_ROUTE = ("base", 0.20, 1.0)
OUT = Path("maelstrom-docs/raw/processed/2026-12-23-hyperliquid-momentum-lento")

Prices = dict[str, list[float | None]]


def ret30(px: Prices, c: str, i: int) -> float | None:
    a, b = (px[c][i - LOOKBACK], px[c][i]) if i >= LOOKBACK else (None, None)
    return b / a - 1 if a and b else None


def _ranked(px: Prices, coins: list[str], i: int) -> list[str]:
    """Mais forte primeiro; só moedas com fechamento no dia e 30 dias antes."""
    r = {c: ret30(px, c, i) for c in coins}
    return sorted((c for c in coins if r[c] is not None), key=lambda c: (-r[c], c))


def s1_select(px: Prices, top10: list[list[str]]) -> Callable[[int], tuple[list[str], list[str]]]:
    def pick(i: int) -> tuple[list[str], list[str]]:
        ranked = _ranked(px, top10[i], i)
        return (ranked[:S1_N], ranked[-S1_N:]) if len(ranked) >= 2 * S1_N else ([], [])
    return pick


def s2_select(px: Prices, top10: list[list[str]], top20: list[list[str]]) -> Callable[[int], tuple[list[str], list[str]]]:
    def pick(i: int) -> tuple[list[str], list[str]]:
        strong = _ranked(px, top10[i], i)
        mid = _ranked(px, [c for c in top20[i] if c not in top10[i]], i)
        return (strong[:S2_LONG], mid[-S2_SHORT:]) if len(strong) >= S2_LONG and len(mid) >= S2_SHORT else ([], [])
    return pick


def first_day(days: list[int], top10: list[list[str]], top20: list[list[str]]) -> int:
    return next(i for i in range(LOOKBACK, len(days))
                if days[i] >= START_MS and len(top10[i]) == 10 and len(top20[i]) == 20)


def _positive_years(m: dict[str, Any]) -> int:
    return sum(1 for y in YEARS if y in m["years"] and m["years"][y]["return"] > 0)


def route_ok(m: dict[str, Any], cagr: float, sharpe: float) -> bool:
    return (m["cagr"] >= cagr and m["sharpe"] >= sharpe and _positive_years(m) >= MIN_POSITIVE_YEARS
            and m["max_coin_share"] is not None and m["max_coin_share"] <= MAX_SHARE)


def verdict(res: dict[str, dict[str, Any]]) -> dict[str, Any]:
    s1 = [scen for scen, (c, s) in S1_ROUTES.items() if route_ok(res[f"S1|{scen}"], c, s)]
    scen, c, s = S2_ROUTE
    s2 = route_ok(res[f"S2|{scen}"], c, s)
    final = "PASSAR (S1)" if s1 else "CANDIDATA A SHADOW (S2)" if s2 else "PARAR"
    return {"s1_routes_passed": s1, "s2_shadow_candidate": s2, "verdict": final}


def analyze() -> dict[str, Any]:
    days, px, _, _ = load_prices()
    uni = json.loads((OOS / "universe.json").read_text(encoding="utf-8"))
    top10, top20 = uni["top10"], uni["top20"]
    fund = load_funding(days, px)
    start = first_day(days, top10, top20)
    costs = {**SIDE_COST, "maker": MAKER_SIDE}
    runs: dict[str, dict[str, Any]] = {
        "S1": {"name": "M2", "select": s1_select(px, top10), "every": EVERY},
        "S2": {"name": "M2", "select": s2_select(px, top10, top20), "every": EVERY},
        "BTC": {"name": "BTC"},
        "EWU": {"name": "EWU", "universe": lambda i: top10[i]},
    }
    res: dict[str, dict[str, Any]] = {}
    for key, kw in runs.items():
        for scen, cost in costs.items():
            if key in ("BTC", "EWU") and scen != "base":
                continue
            sim = simulate(kw["name"], days, px, fund, cost, universe=kw.get("universe"), start=start,
                           every=kw.get("every", 3), select=kw.get("select"))
            m = metrics(sim["rets"], days, sim["contrib"], start=start)
            top_coin = max(m["contrib"], key=m["contrib"].get)
            res[f"{key}|{scen}"] = {**m, "turnover": sim["turnover"], "legs": sim["legs"],
                                    "missing_funding_position_days": sim["missing_funding"],
                                    "top_coin": top_coin}
    out = {"start_day": days[start], "last_day": days[-1], "eval_days": len(days) - 1 - start,
           "api_calls": 0, **verdict(res), "results": res}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "analysis.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


def main() -> None:
    out = analyze()
    print(json.dumps({k: v for k, v in out.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    main()
