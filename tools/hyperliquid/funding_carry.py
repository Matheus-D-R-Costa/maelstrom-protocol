"""Carry de funding delta-neutro (long spot + short perp), teste kill-fast 100% OFFLINE.

Plano (regras e critério fixados antes): maelstrom-docs/plans/2026-12-22-hyperliquid-funding-carry.md.
Lê só os `data-*.json` já salvos pela etapa A do Bloco 2; zero consultas à API.

    python3 -m tools.hyperliquid.funding_carry
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Any

from tools.hyperliquid.gate1_probe import _num

HOUR_MS = 3_600_000
DAY_MS = 24 * HOUR_MS
HOURS_YEAR = 8_760
WARMUP_H = 72
ENTER_H, EXIT_H = 72, 24
ENTER_APR = 0.10             # +10% a.a.
EXIT_APR = 0.0
TOP_N = 3
COST_BPS = {"maker": 2 * (1.5 + 4.0), "taker": 2 * (4.5 + 7.0) + 15.0}    # 11 / 38 bps por ida e volta
EFFICIENCY = {"0.50x": 0.50, "0.67x": 2 / 3}
CORE4 = ("BTC", "ETH", "HYPE", "SOL")
PASS_APR, STOP_APR, MAX_SHARE = 0.12, 0.08, 0.50
DATA_DIR = Path("maelstrom-docs/raw/processed/2026-12-22-hyperliquid-bloco2-stage-a")
OUT_DIR = Path("maelstrom-docs/raw/processed/2026-12-22-hyperliquid-funding-carry")


def load(data_dir: Path = DATA_DIR) -> tuple[list[int], dict[str, list[float]], dict[str, int]]:
    """Grade horária comum (5.000 h até `end_ms`) e taxa por hora; hora sem registro conta 0 e é contada."""
    frozen = json.loads((data_dir / "coins.json").read_text(encoding="utf-8"))
    end = frozen["end_ms"]
    grid = list(range(end - 5_000 * HOUR_MS, end + 1, HOUR_MS))
    rates, missing = {}, {}
    for coin in frozen["coins"]:
        data = json.loads((data_dir / f"data-{coin}.json").read_text(encoding="utf-8"))
        by_h = {int(_num(t)) // HOUR_MS * HOUR_MS: _num(r) for t, r in data["funding"]}
        rates[coin] = [by_h.get(t, 0.0) for t in grid]
        missing[coin] = sum(t not in by_h for t in grid)
    return grid, rates, missing


def apr(r: list[float], k: int, hours: int) -> float:
    """Média anualizada das `hours` taxas fechadas até o índice k (inclusive)."""
    if k - hours + 1 < 0:
        raise ValueError("janela maior que o histórico")
    return statistics.mean(r[k - hours + 1:k + 1]) * HOURS_YEAR


class Ledger:
    """Contribuições em retorno sobre o nocional, por moeda e por metade da janela."""

    def __init__(self, mid_t: int) -> None:
        self.mid_t = mid_t
        self.by_coin: dict[str, float] = {}
        self.halves = [0.0, 0.0]

    def add(self, coin: str, t: int, value: float) -> None:
        self.by_coin[coin] = self.by_coin.get(coin, 0.0) + value
        self.halves[t >= self.mid_t] += value


def simulate(variant: str, coins: list[str], grid: list[int], rates: dict[str, list[float]], cost: float,
             ledger: Ledger) -> int:
    """Roda a variante sobre a janela (índices WARMUP_H .. fim); devolve o número de aberturas."""
    k0, kn = WARMUP_H, len(grid) - 1
    half = cost / 2 / 10_000
    opens = 0
    if variant in ("F0", "F1"):
        w = 1 / len(coins)
        for c in coins:
            r, on = rates[c], False
            for k in range(k0, kn):
                stay = apr(r, k, EXIT_H) > EXIT_APR       # entrada também exige saída inativa (sem vaivém)
                want = True if variant == "F0" else (stay and (on or apr(r, k, ENTER_H) > ENTER_APR))
                if want != on:
                    ledger.add(c, grid[k], -w * half)
                    opens += want
                    on = want
                if on:
                    ledger.add(c, grid[k + 1], w * r[k + 1])
            if on:
                ledger.add(c, grid[kn], -w * half)
        return opens
    w = 1 / TOP_N                                      # F2: 3 vagas
    held: list[str] = []
    for k in range(k0, kn):
        if grid[k] % DAY_MS == 0:
            score = {c: apr(rates[c], k, ENTER_H) for c in coins}
            target = [c for c in sorted(coins, key=lambda c: (-score[c], c)) if score[c] > ENTER_APR][:TOP_N]
            for c in [c for c in held if c not in target and score[c] <= EXIT_APR]:
                held.remove(c)
                ledger.add(c, grid[k], -w * half)
            for new in [c for c in target if c not in held]:
                if len(held) < TOP_N:
                    held.append(new)
                    ledger.add(new, grid[k], -w * half)
                    opens += 1
                    continue
                out = [c for c in held if c not in target]
                if not out:
                    break
                worst = min(out, key=lambda c: (score[c], c))
                if (score[new] - score[worst]) / HOURS_YEAR * 24 >= 2 * half:
                    held.remove(worst)
                    ledger.add(worst, grid[k], -w * half)
                    held.append(new)
                    ledger.add(new, grid[k], -w * half)
                    opens += 1
        for c in held:
            ledger.add(c, grid[k + 1], w * rates[c][k + 1])
    for c in held:
        ledger.add(c, grid[kn], -w * half)
    return opens


def run_case(variant: str, coins: list[str], grid: list[int], rates: dict[str, list[float]], cost: float) -> dict[str, Any]:
    k0, kn = WARMUP_H, len(grid) - 1
    mid_t = (grid[k0] + grid[kn]) // 2
    led = Ledger(mid_t)
    opens = simulate(variant, coins, grid, rates, cost, led)
    hours = kn - k0
    half_hours = [(mid_t - grid[k0]) / HOUR_MS, (grid[kn] - mid_t) / HOUR_MS]
    total = sum(led.by_coin.values())
    share = max(led.by_coin.values()) / total if total > 0 and led.by_coin else None
    return {"apr_notional": total * HOURS_YEAR / hours, "total_notional": total, "opens": opens,
            "halves_apr_notional": [led.halves[i] * HOURS_YEAR / half_hours[i] for i in (0, 1)],
            "max_coin_share": share, "by_coin": led.by_coin}


def verdict(cases: list[dict[str, Any]]) -> str:
    maker = [c for c in cases if c["cost"] == "maker" and c["universe"] in ("core4", "all10")]
    ok = lambda c, lvl: c["apr_capital"] >= lvl and all(h > 0 for h in c["halves_apr_capital"])
    if any(ok(c, PASS_APR) and c["universe"] == "core4" and (c["max_coin_share"] or 1) <= MAX_SHARE for c in maker):
        return "PASSAR"
    if not any(ok(c, STOP_APR) for c in maker):
        return "PARAR"
    return "INCONCLUSIVO"


def analyze() -> dict[str, Any]:
    grid, rates, missing = load()
    coins = list(rates)
    universes = {"core4": list(CORE4), "all10": coins, **{c: [c] for c in coins}}
    cases = []
    for uni, members in universes.items():
        for variant in ("F0", "F1", "F2"):
            if variant == "F2" and len(members) == 1:
                continue
            for cname, cbps in COST_BPS.items():
                res = run_case(variant, members, grid, rates, cbps)
                for ename, eff in EFFICIENCY.items():
                    cases.append({"universe": uni, "variant": variant, "cost": cname, "efficiency": ename,
                                  "apr_capital": res["apr_notional"] * eff,
                                  "halves_apr_capital": [h * eff for h in res["halves_apr_notional"]], **res})
    gross = {c: statistics.mean(rates[c][WARMUP_H + 1:]) * HOURS_YEAR for c in coins}
    out = {"window": [grid[WARMUP_H], grid[-1]], "hours": len(grid) - 1 - WARMUP_H, "missing_hours": missing,
           "mean_funding_apr": gross, "cost_bps": COST_BPS, "verdict": verdict(cases), "cases": cases}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "analysis.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


def main() -> None:
    out = analyze()
    print(json.dumps({"verdict": out["verdict"], "hours": out["hours"], "missing": out["missing_hours"]}, indent=1))


if __name__ == "__main__":
    main()
