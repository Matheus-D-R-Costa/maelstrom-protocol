"""Tendência (M1) e força relativa (M2) nos 10 perps, teste kill-fast 100% OFFLINE.

Plano (regras e critério fixados antes): maelstrom-docs/plans/2026-12-22-hyperliquid-momentum.md.
Lê só os `data-*.json` já salvos pela etapa A do Bloco 2; zero consultas à API.

    python3 -m tools.hyperliquid.momentum
"""

from __future__ import annotations

import json
import math
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from tools.hyperliquid.gate1_probe import _num
from tools.hyperliquid.gate2_backtest import SLIP_BPS, TAKER_BPS

HOUR_MS = 3_600_000
DAY_MS = 24 * HOUR_MS
LOOKBACK = 14
VOL_TARGET = 0.021
VOL_DAYS = 14
WARMUP_EXPOSURE = 0.5
BAND = 0.10
M2_EVERY = 3
M2_N = 3
SIDE_COST = {s: (TAKER_BPS + SLIP_BPS[s]) / 10_000 for s in ("base", "pess")}   # 19,5 / 54,5 bps por lado
PASS_CAGR, PASS_SHARPE, STOP_CAGR, MAX_SHARE = 0.15, 0.8, 0.08, 0.50
DATA_DIR = Path("maelstrom-docs/raw/processed/2026-12-22-hyperliquid-bloco2-stage-a")
OUT_DIR = Path("maelstrom-docs/raw/processed/2026-12-22-hyperliquid-momentum")


def daily(data_dir: Path = DATA_DIR) -> tuple[list[int], dict[str, list[float]], dict[str, list[float]]]:
    """Dias UTC completos comuns a todas as moedas: fechamento às 00:00 do dia seguinte e funding do dia."""
    frozen = json.loads((data_dir / "coins.json").read_text(encoding="utf-8"))
    end = frozen["end_ms"]
    closes: dict[str, dict[int, float]] = {}
    fund: dict[str, dict[int, float]] = {}
    for coin in frozen["coins"]:
        data = json.loads((data_dir / f"data-{coin}.json").read_text(encoding="utf-8"))
        hours = {int(t): _num(c) for t, _, c in data["candles"] if int(t) + HOUR_MS <= end}
        days: dict[int, float] = {}
        for d in sorted({t // DAY_MS * DAY_MS for t in hours}):
            if all(d + h * HOUR_MS in hours for h in range(24)):
                days[d] = hours[d + 23 * HOUR_MS]
        closes[coin] = days
        f_by_day: dict[int, float] = {}
        for t, r in data["funding"]:
            t = int(_num(t)) // HOUR_MS * HOUR_MS
            d = (t - 1) // DAY_MS * DAY_MS                 # taxa da hora que termina em t pertence ao dia de t − 1 ms
            f_by_day[d] = f_by_day.get(d, 0.0) + _num(r)
        fund[coin] = f_by_day
    common = sorted(set.intersection(*(set(v) for v in closes.values())))
    common = [d for i, d in enumerate(common) if i == 0 or d - common[i - 1] == DAY_MS]   # sem buracos
    return common, {c: [closes[c][d] for d in common] for c in closes}, \
        {c: [fund[c].get(d, 0.0) for d in common] for c in fund}


def _ret(px: list[float], i: int, n: int) -> float:
    return px[i] / px[i - n] - 1


def _vol(px: list[float], i: int, n: int) -> float:
    return statistics.pstdev([px[k] / px[k - 1] - 1 for k in range(i - n + 1, i + 1)])


def m1_base(px: dict[str, list[float]], i: int, coins: list[str]) -> dict[str, float]:
    raw = {}
    for c in coins:
        s = _ret(px[c], i, LOOKBACK)
        v = _vol(px[c], i, LOOKBACK)
        if s != 0 and v > 0:
            raw[c] = math.copysign(1 / v, s)
    gross = sum(abs(w) for w in raw.values())
    return {c: w / gross for c, w in raw.items()} if gross else {}


def m2_members(px: dict[str, list[float]], i: int, coins: list[str]) -> tuple[list[str], list[str]]:
    ranked = sorted(coins, key=lambda c: (-_ret(px[c], i, LOOKBACK), c))
    if len(ranked) < 2 * M2_N:
        return [], []
    return ranked[:M2_N], ranked[-M2_N:]


def exposure(unscaled: list[float]) -> float:
    if len(unscaled) < VOL_DAYS:
        return WARMUP_EXPOSURE
    sd = statistics.pstdev(unscaled[-VOL_DAYS:])
    return 1.0 if sd == 0 else min(1.0, VOL_TARGET / sd)


def needs_trade(target: float, cur: float) -> bool:
    if target == 0:
        return cur != 0
    return cur == 0 or (target > 0) != (cur > 0) or abs(target - cur) > BAND * abs(target)


def _day_ret(px: list[float | None], i: int) -> float:
    a, b = px[i], px[i + 1]
    return b / a - 1 if a and b else 0.0


def simulate(name: str, days: list[int], px: dict[str, list[float | None]], fund: dict[str, list[float | None]],
             side_cost: float, lag: int = 0, universe: Callable[[int], list[str]] | None = None,
             start: int = LOOKBACK, every: int = M2_EVERY,
             select: Callable[[int], tuple[list[str], list[str]]] | None = None) -> dict[str, Any]:
    """Retornos líquidos diários dos dias start+1 .. fim; decisões só com fechamentos até o dia da decisão.

    - `universe(i)`: moedas elegíveis na decisão i (point-in-time); sem ele, todas as moedas todos os dias.
    - Nomes: M1, M2, BTC (compra e segura), EW (cesta igual comprada no início e segurada),
      EWU (cesta igual do universo do dia, refeita a cada M2_EVERY dias, sem alvo de volatilidade).
    - M2 refaz a carteira a cada `every` dias; `select(i)` troca a escolha padrão (3 fortes / 3 fracas do universo)
      por outra; cada ponta tem 50% do bruto, dividido igualmente entre suas moedas.
    - `lag` (diagnóstico) atrasa os sinais; `legs` separa o resultado bruto entre comprado e vendido.
    - Preço ausente no dia seguinte conta retorno 0; *funding* ausente numa moeda mantida conta 0 e é contado."""
    coins = sorted(px)
    pick = universe or (lambda i: coins)
    w: dict[str, float] = {}
    unscaled: list[float] = []
    members: tuple[list[str], list[str]] = ([], [])
    ew_base: dict[str, float] = {}
    rets: list[float] = []
    contrib = {c: 0.0 for c in coins}
    turnover = 0.0
    legs = {"long": 0.0, "short": 0.0}
    missing_funding = 0
    for i in range(start, len(days) - 1):
        j = max(start, i - lag)
        if name == "M1":
            base = m1_base(px, j, pick(j))
        elif name == "M2":
            if (i - start) % every == 0:
                members = select(j) if select else m2_members(px, j, pick(j))
            base = {**{c: 0.5 / len(members[0]) for c in members[0]},
                    **{c: -0.5 / len(members[1]) for c in members[1]}}
        elif name == "BTC":
            base = {"BTC": 1.0}
        elif name == "EW":
            base = {c: 1 / len(coins) for c in coins}
        else:
            if (i - start) % M2_EVERY == 0:
                u = pick(i)
                ew_base = {c: 1 / len(u) for c in u} if u else {}
            base = ew_base
        hold = name in ("BTC", "EW")
        flat = name in ("BTC", "EW", "EWU")
        target = base if flat else {c: v * exposure(unscaled) for c, v in base.items()}
        cost = 0.0
        if not hold or i == start:
            for c in sorted(set(target) | set(w)):
                t, cur = target.get(c, 0.0), w.get(c, 0.0)
                if needs_trade(t, cur):
                    cost += abs(t - cur) * side_cost
                    contrib[c] -= abs(t - cur) * side_cost
                    turnover += abs(t - cur)
                    w[c] = t
            w = {c: v for c, v in w.items() if v != 0}
        r = {c: _day_ret(px[c], i) for c in set(w) | set(base)}
        unscaled.append(sum(v * r[c] for c, v in base.items()))
        pnl = 0.0
        for c, v in w.items():
            f = fund[c][i + 1]
            if f is None:
                missing_funding += 1
                f = 0.0
            part = v * r[c] - v * f
            contrib[c] += part
            legs["long" if v > 0 else "short"] += part
            pnl += part
        rets.append((1 - cost) * (1 + pnl) - 1)
        w = {c: v * (1 + r[c]) / (1 + pnl) for c, v in w.items()}
    exit_cost = sum(abs(v) for v in w.values()) * side_cost
    for c, v in w.items():
        contrib[c] -= abs(v) * side_cost
    rets[-1] = (1 + rets[-1]) * (1 - exit_cost) - 1
    return {"rets": rets, "contrib": contrib, "turnover": turnover, "legs": legs, "missing_funding": missing_funding}


def _cagr(xs: list[float]) -> float:
    eq = math.prod(1 + x for x in xs)
    return eq ** (365 / len(xs)) - 1 if xs and eq > 0 else -1.0


def metrics(rets: list[float], days: list[int], contrib: dict[str, float], start: int = LOOKBACK) -> dict[str, Any]:
    eval_days = days[start + 1:]
    mid = (eval_days[0] + eval_days[-1]) / 2
    halves = [[x for x, d in zip(rets, eval_days) if d < mid], [x for x, d in zip(rets, eval_days) if d >= mid]]
    years: dict[str, list[float]] = {}
    for x, d in zip(rets, eval_days):
        years.setdefault(datetime.fromtimestamp(d / 1000, timezone.utc).strftime("%Y"), []).append(x)
    eq, peak, dd = 1.0, 1.0, 0.0
    for x in rets:
        eq *= 1 + x
        peak = max(peak, eq)
        dd = max(dd, 1 - eq / peak)
    sd = statistics.pstdev(rets)
    total = sum(contrib.values())
    return {"days": len(rets), "cagr": _cagr(rets), "total_return": math.prod(1 + x for x in rets) - 1,
            "sharpe": statistics.mean(rets) / sd * math.sqrt(365) if sd else 0.0, "max_drawdown": dd,
            "halves_cagr": [_cagr(h) for h in halves], "halves_days": [len(h) for h in halves],
            "years": {y: {"days": len(xs), "return": math.prod(1 + x for x in xs) - 1} for y, xs in years.items()},
            "max_coin_share": max(contrib.values()) / total if total > 0 else None,
            "contrib": contrib}


def verdict(m1: dict[str, Any], m2: dict[str, Any]) -> str:
    def passes(m: dict[str, Any]) -> bool:
        return (m["cagr"] >= PASS_CAGR and m["sharpe"] >= PASS_SHARPE and all(h > 0 for h in m["halves_cagr"])
                and m["max_coin_share"] is not None and m["max_coin_share"] <= MAX_SHARE)

    def fails(m: dict[str, Any]) -> bool:
        return m["cagr"] < STOP_CAGR or any(h <= 0 for h in m["halves_cagr"])
    if passes(m1) or passes(m2):
        return "PASSAR"
    if fails(m1) and fails(m2):
        return "PARAR"
    return "INCONCLUSIVO"


def analyze() -> dict[str, Any]:
    days, px, fund = daily()
    out: dict[str, Any] = {"first_day": days[0], "last_day": days[-1], "eval_days": len(days) - LOOKBACK - 1,
                           "results": {}}
    for name in ("M1", "M2", "BTC", "EW"):
        for scen, cost in SIDE_COST.items():
            sim = simulate(name, days, px, fund, cost)
            out["results"][f"{name}|{scen}"] = {**metrics(sim["rets"], days, sim["contrib"]), "turnover": sim["turnover"]}
    out["verdict"] = verdict(out["results"]["M1|base"], out["results"]["M2|base"])
    out["diagnostics"] = {}                            # só descritivo: não muda o veredito
    for name in ("M1", "M2"):
        base = simulate(name, days, px, fund, SIDE_COST["base"])
        late = simulate(name, days, px, fund, SIDE_COST["base"], lag=1)
        out["diagnostics"][name] = {"legs_base": base["legs"],
                                    "lag1_base": {k: v for k, v in metrics(late["rets"], days, late["contrib"]).items()
                                                  if k != "contrib"}}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "analysis.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


def main() -> None:
    out = analyze()
    print(json.dumps({"verdict": out["verdict"], "eval_days": out["eval_days"]}, indent=1))


if __name__ == "__main__":
    main()
