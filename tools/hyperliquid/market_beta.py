"""Mercado ou habilidade: decompõe o retorno mensal perp das contas em beta ao BTC e alfa (diagnóstico).

Desenho em maelstrom-docs/plans/2026-12-21-hyperliquid-gate-v5b.md (extensão "mercado ou habilidade").
Uso:

    python3 -m tools.hyperliquid.market_beta fetch     # 1 consulta candleSnapshot BTC, salva as velas
    python3 -m tools.hyperliquid.market_beta analyze   # sem consultas
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from tools.hyperliquid.gate_v5b import OUT_DIR, _month_end_ms, as_of_rows, assign_groups, load_cache, spearman, universe

INFO_URL = "https://api.hyperliquid.xyz/info"
CANDLES = OUT_DIR / "btc-candles-1d.json"
WATCHLIST = Path("maelstrom-docs/plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json")
START = "2024-01-01"
LAST_MONTH = "2026-11"
MIN_MONTHS = 12
T_SIG = 2.0


def fetch_candles() -> dict[str, Any]:
    start = int(datetime.fromisoformat(START).replace(tzinfo=timezone.utc).timestamp() * 1000)
    body = {"type": "candleSnapshot", "req": {"coin": "BTC", "interval": "1d", "startTime": start,
                                                "endTime": _month_end_ms(LAST_MONTH)}}
    resp = requests.post(INFO_URL, json=body, timeout=60, headers={"User-Agent": "maelstrom-hyperliquid-gate-v5b/1"})
    resp.raise_for_status()
    candles = resp.json()
    out = {"utc": datetime.now(timezone.utc).isoformat(), "request": body, "status": resp.status_code,
           "candles": candles}
    CANDLES.write_text(json.dumps(out), encoding="utf-8")
    return {"status": resp.status_code, "candles": len(candles),
            "first": candles[0]["t"] if candles else None, "last": candles[-1]["t"] if candles else None}


def monthly_btc(candles: list[dict[str, Any]]) -> dict[str, float]:
    """Retorno mensal do BTC entre fechamentos do último dia de cada mês (só meses com mês anterior)."""
    close: dict[str, tuple[int, float]] = {}
    for c in candles:
        t = int(c["t"])
        ym = datetime.fromtimestamp(t / 1000, timezone.utc).strftime("%Y-%m")
        if ym not in close or t > close[ym][0]:
            close[ym] = (t, float(c["c"]))
    months = sorted(close)
    return {m: close[m][1] / close[p][1] - 1 for p, m in zip(months, months[1:])}


def ols(x: list[float], y: list[float]) -> dict[str, float] | None:
    """Regressão y = alfa + beta·x com erro padrão do alfa."""
    n = len(x)
    if n < 3:
        return None
    mx, my = statistics.mean(x), statistics.mean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    if sxx == 0:
        return None
    beta = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx
    alpha = my - beta * mx
    resid = [b - alpha - beta * a for a, b in zip(x, y)]
    sse = sum(r * r for r in resid)
    sst = sum((b - my) ** 2 for b in y)
    s2 = sse / (n - 2)
    se_alpha = math.sqrt(s2 * (1 / n + mx * mx / sxx)) if s2 > 0 else 0.0
    return {"alpha": alpha, "beta": beta, "r2": 1 - sse / sst if sst > 0 else 0.0,
            "t_alpha": alpha / se_alpha if se_alpha > 0 else 0.0, "n": n}


def fit_accounts(cache: dict[str, Any], addrs: list[str], btc: dict[str, float]) -> dict[str, dict[str, float]]:
    fits = {}
    for a in addrs:
        perp = cache.get(a)
        if not perp:
            continue
        rows = [r for r in as_of_rows(perp, LAST_MONTH) if r["month"] in btc]
        if len(rows) < MIN_MONTHS:
            continue
        f = ols([btc[r["month"]] for r in rows], [r["ret"] for r in rows])
        if f:
            fits[a] = f
    return fits


def summarize(fits: dict[str, dict[str, float]], group: list[str]) -> dict[str, Any]:
    g = [fits[a] for a in group if a in fits]
    if not g:
        return {"n": 0}
    return {"n": len(g),
            "median_beta": statistics.median(f["beta"] for f in g),
            "median_alpha": statistics.median(f["alpha"] for f in g),
            "median_r2": statistics.median(f["r2"] for f in g),
            "frac_alpha_positive": sum(f["alpha"] > 0 for f in g) / len(g),
            "frac_alpha_t_gt_2": sum(f["t_alpha"] > T_SIG for f in g) / len(g),
            "frac_alpha_t_lt_minus_2": sum(f["t_alpha"] < -T_SIG for f in g) / len(g)}


def analyze() -> dict[str, Any]:
    btc = monthly_btc(json.loads(CANDLES.read_text(encoding="utf-8"))["candles"])
    cache = load_cache()
    addrs = universe()
    data = {a: cache[a] for a in addrs if a in cache}
    g = assign_groups(data, LAST_MONTH)
    principal = [p["address"] for p in json.loads(WATCHLIST.read_text(encoding="utf-8"))["principal"]]
    fits = fit_accounts(cache, addrs, btc)
    by_month: dict[str, list[float]] = {}
    for a in g["A"]:
        for r in as_of_rows(cache[a], LAST_MONTH):
            by_month.setdefault(r["month"], []).append(r["ret"])
    months = sorted(m for m in by_month if m in btc and m >= "2025-01")
    med = [statistics.median(by_month[m]) for m in months]
    result = {
        "btc_monthly": btc,
        "groups": {"approved_2026_11": summarize(fits, g["A"]), "other_eligible": summarize(fits, g["B"]),
                   "principal_v5b": summarize(fits, principal), "all": summarize(fits, list(fits))},
        "principal_detail": {a[:10]: fits.get(a) for a in principal},
        "approved_median_by_month": dict(zip(months, med)),
        "spearman_approved_median_vs_btc": spearman(med, [btc[m] for m in months]),
    }
    (OUT_DIR / "analysis-market-beta.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    return result


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["fetch", "analyze"])
    a = p.parse_args()
    print(json.dumps(fetch_candles() if a.cmd == "fetch" else analyze(), indent=1))


if __name__ == "__main__":
    main()
