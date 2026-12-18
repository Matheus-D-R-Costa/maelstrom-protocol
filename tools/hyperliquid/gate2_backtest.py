"""Hyperliquid Gate 2: out-of-sample follower backtest. Offline after fetch; no keys, orders or capital.

Regras pré-registradas (não alterar depois de ver resultados):
  * Janela de seleção = dias 1-15 (fills com time < split); janela futura = dias 16-30 (time >= split).
  * Filtros: não-HFT (>200 fills/dia ou hold mediano <30 min), não-martingale, não-hedger, hold mediano >= 30 min.
  * Ranking: PnL líquido realizado (closedPnl - fee) / drawdown máximo da curva realizada, só nos dias 1-15;
    elegível ao ranking se PnL líquido > 0 e >= MIN_CYCLES posições fechadas.
  * Seguidor: copia só a ABERTURA de posições novas (flat -> posição) nos dias 16-30; margem fixa US$ 20,
    alavancagem própria 1x ou 2x (nunca a do alvo), máx. 4 posições, stop próprio de -10% no preço.
  * Cenário primário do critério: base, 1x, saída espelhada. Demais saídas/alavancagens são secundárias.
"""

from __future__ import annotations

import argparse
import bisect
import gzip
import hashlib
import json
import random
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from tools.hyperliquid.gate1_probe import (
    DAY_MS,
    HFT_DAILY_FILLS,
    HOLD_MINUTES,
    ProbeClient,
    _num,
    estimate_hold_minutes,
    fetch_user_history,
    hedger_funding_proxy,
    martingale_signal,
)

CANDLE_MS = 900_000
SPLIT_DAYS = 15
TAKER_BPS = 4.5
SLIP_BPS = {"base": 15.0, "pess": 50.0}
BANK = 100.0
MARGIN = 20.0
MAX_POSITIONS = 4
STOP_PCT = 0.10
MMR = 0.05  # margem de manutenção conservadora p/ checar liquidação isolada
MIN_CYCLES = 5
MIN_TRADES_FOR_VERDICT = 20
EXIT_MODES = {"mirror": None, "4h": 4 * 3_600_000, "24h": 24 * 3_600_000}
SEED = 20261218
RANDOM_DRAWS = 200


# ----------------------------------------------------------------------------- fills -> ciclos

def extra_pre_cycles(cycles: list[dict[str, Any]]) -> int:
    """Sanidade: no máximo 1 ciclo pre=True por moeda é possível; o excedente indica fills fora de ordem."""
    counts: dict[str, int] = {}
    for c in cycles:
        if c.get("pre"):
            counts[c["coin"]] = counts.get(c["coin"], 0) + 1
    return sum(n - 1 for n in counts.values() if n > 1)


def is_perp(coin: Any) -> bool:
    coin = str(coin or "")
    return bool(coin) and not coin.startswith(("@", "#")) and "/" not in coin


def _after(f: dict[str, Any]) -> float:
    size = abs(_num(f.get("sz")))
    return _num(f.get("startPosition")) + (size if str(f.get("side")).upper() == "B" else -size)


def _chain(group: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Encadeia fills de um mesmo (coin, time) por startPosition -> after. Ambíguo/incompleto: ordem de entrada."""
    if len(group) < 2:
        return group
    tol = lambda a, b: abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))  # noqa: E731
    heads = [f for f in group if not any(g is not f and tol(_after(g), _num(f.get("startPosition"))) for g in group)]
    if len(heads) != 1:
        return group
    chain, rest = [heads[0]], [f for f in group if f is not heads[0]]
    while rest:
        nxt = [f for f in rest if tol(_num(f.get("startPosition")), _after(chain[-1]))]
        if len(nxt) != 1:
            return group
        chain.append(nxt[0])
        rest = [f for f in rest if f is not nxt[0]]
    return chain


def perp_fills(fills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Ordem estável por time (preserva a ordem da API; tid NÃO é sequencial) + cadeia exata por (coin, time)."""
    ordered = sorted((f for f in fills if is_perp(f.get("coin"))), key=lambda f: _num(f.get("time")))
    slots: dict[tuple[Any, float], list[int]] = {}
    for i, f in enumerate(ordered):
        slots.setdefault((f["coin"], _num(f["time"])), []).append(i)
    for idx in slots.values():
        if len(idx) > 1:
            for i, f in zip(idx, _chain([ordered[i] for i in idx])):
                ordered[i] = f
    return ordered


def position_cycles(fills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Ciclos flat->posição->flat por moeda. Ciclos iniciados antes do 1º fill observado têm pre=True."""
    cycles: list[dict[str, Any]] = []
    current: dict[str, dict[str, Any]] = {}
    for f in perp_fills(fills):
        coin, t, px = f["coin"], _num(f["time"]), _num(f["px"])
        size = abs(_num(f["sz"]))
        before = _num(f.get("startPosition"))
        after = before + (size if str(f.get("side")).upper() == "B" else -size)
        eps = 1e-9 * max(1.0, size)
        net = _num(f.get("closedPnl")) - _num(f.get("fee"))
        cur = current.get(coin)
        if cur is None and abs(before) > eps:
            cur = current[coin] = {"coin": coin, "dir": 1 if before > 0 else -1, "t_open": None, "px_open": None,
                                   "t_close": None, "px_close": None, "pre": True, "pnl_net": 0.0}
        if cur is not None:
            cur["pnl_net"] += net
            if abs(after) <= eps:
                cur["t_close"], cur["px_close"] = t, px
                cycles.append(cur)
                current.pop(coin)
            elif (after > 0) != (before > 0):
                cur["t_close"], cur["px_close"] = t, px
                cycles.append(cur)
                current[coin] = {"coin": coin, "dir": 1 if after > 0 else -1, "t_open": t, "px_open": px,
                                 "t_close": None, "px_close": None, "pre": False, "pnl_net": 0.0}
        elif abs(after) > eps:
            current[coin] = {"coin": coin, "dir": 1 if after > 0 else -1, "t_open": t, "px_open": px,
                             "t_close": None, "px_close": None, "pre": False, "pnl_net": net}
    cycles.extend(current.values())
    return cycles


# ----------------------------------------------------------------------------- seleção point-in-time

def max_drawdown(values: list[float]) -> float:
    peak, dd = 0.0, 0.0
    for v in values:
        peak = max(peak, v)
        dd = max(dd, peak - v)
    return dd


def selection_stats(fills: list[dict[str, Any]], split_ms: int, start_ms: int) -> dict[str, Any]:
    """Usa SOMENTE fills com time < split_ms."""
    win = [f for f in perp_fills(fills) if _num(f.get("time")) < split_ms]
    days = (split_ms - start_ms) / DAY_MS
    steps = [_num(f.get("closedPnl")) - _num(f.get("fee")) for f in win]
    curve, run = [], 0.0
    for s in steps:
        run += s
        curve.append(run)
    gross = sum(abs(_num(f.get("px")) * _num(f.get("sz"))) for f in win)
    dd = max_drawdown(curve)
    net = run
    hold = estimate_hold_minutes(win) if win else None
    fpd = len(win) / days
    closed = sum(1 for c in position_cycles(win) if c["t_close"] is not None and not c["pre"])
    hft = fpd > HFT_DAILY_FILLS or (hold is not None and hold < HOLD_MINUTES)
    mart = martingale_signal(win) if win else False
    hedg = hedger_funding_proxy(win) if win else False
    hold_ok = hold is not None and hold >= HOLD_MINUTES
    passed = bool(win) and not hft and not mart and not hedg and hold_ok
    floor = max(dd, 0.001 * gross, 1e-9)
    return {"fills_sel": len(win), "fills_per_day": fpd, "hold_min": hold, "net_pnl": net, "max_dd": dd,
            "gross": gross, "closed_cycles": closed, "hft": hft, "martingale": mart, "hedger": hedg,
            "hold_ok": hold_ok, "passed_filters": passed, "score": net / floor,
            "rank_eligible": passed and net > 0 and closed >= MIN_CYCLES}


def select_watchlists(stats: dict[str, dict[str, Any]]) -> dict[str, Any]:
    pool = sorted(a for a, s in stats.items() if s["passed_filters"])
    ranked = sorted((a for a in pool if stats[a]["rank_eligible"]), key=lambda a: (-stats[a]["score"], a))
    return {"pool": pool, "ranked": ranked, "top5": ranked[:5], "top10": ranked[:10]}


# ----------------------------------------------------------------------------- sinais (dias 16-30)

def future_signals(address: str, fills: list[dict[str, Any]], split_ms: int, end_ms: int) -> list[dict[str, Any]]:
    out = []
    for c in position_cycles(fills):
        if c["pre"] or c["t_open"] is None or c["t_open"] < split_ms or c["t_open"] >= end_ms:
            continue
        closed = c["t_close"] is not None and c["t_close"] <= end_ms
        out.append({"trader": address, "coin": c["coin"], "dir": c["dir"], "t_e": c["t_open"], "px_e": c["px_open"],
                    "t_close": c["t_close"] if closed else None, "px_close": c["px_close"] if closed else None})
    return sorted(out, key=lambda s: (s["t_e"], s["trader"], s["coin"]))


# ----------------------------------------------------------------------------- mercado

def build_market(candles: list[dict[str, Any]], funding: list[dict[str, Any]]) -> dict[str, Any]:
    rows = sorted(((_num(c["t"]), _num(c["o"]), _num(c["h"]), _num(c["l"]), _num(c["c"])) for c in candles))
    return {"ts": [r[0] for r in rows], "ohlc": [r[1:] for r in rows],
            "fund_t": [t for t, _ in sorted((_num(f["time"]), _num(f["fundingRate"])) for f in funding)],
            "fund_r": [r for _, r in sorted((_num(f["time"]), _num(f["fundingRate"])) for f in funding)]}


def candle_index(mk: dict[str, Any], t: float) -> int | None:
    i = bisect.bisect_right(mk["ts"], t) - 1
    return i if i >= 0 and t < mk["ts"][i] + CANDLE_MS else None


def funding_sum(mk: dict[str, Any], t0: float, t1: float) -> float:
    lo = bisect.bisect_right(mk["fund_t"], t0)
    hi = bisect.bisect_right(mk["fund_t"], t1)
    return sum(mk["fund_r"][lo:hi])


# ----------------------------------------------------------------------------- simulação de um trade

def _adverse(d: int, px: float, bps: float, entry: bool) -> float:
    sign = d if entry else -d
    return px * (1 + sign * bps / 1e4)


def simulate_trade(sig: dict[str, Any], mk: dict[str, Any], *, scenario: str, exit_mode: str, leverage: float,
                   margin: float = MARGIN, stop_pct: float | None = STOP_PCT, end_ms: float) -> dict[str, Any] | None:
    d, t_e = sig["dir"], sig["t_e"]
    ie = candle_index(mk, t_e)
    if ie is None:
        return None
    ohlc, ts = mk["ohlc"], mk["ts"]
    slip = SLIP_BPS[scenario]
    entry = _adverse(d, sig["px_e"], slip, True)
    if scenario == "pess":
        nx = ohlc[min(ie + 1, len(ohlc) - 1)]
        worst = nx[1] if d > 0 else nx[2]
        entry = max(entry, worst) if d > 0 else min(entry, worst)
    # saída-alvo (sem stop)
    if exit_mode == "mirror":
        if sig["t_close"] is not None:
            t_x, ref = sig["t_close"], sig["px_close"]
        else:
            t_x, ref = end_ms, None
    else:
        t_x, ref = min(t_e + EXIT_MODES[exit_mode], end_ms), None
    t_x = max(t_x, t_e)
    ix = candle_index(mk, min(t_x, ts[-1] + CANDLE_MS - 1))
    if ix is None:
        return None
    if ref is None:  # preço de referência de candle: abertura do candle (nunca depois do instante), fecho se for o fim
        ref = ohlc[ix][3] if t_x >= end_ms else ohlc[ix][0]
    reason = "target" if exit_mode == "mirror" and sig["t_close"] is not None else (
        "forced_end" if t_x >= end_ms else "fixed")
    liquidated = False
    t_exit = t_x
    if scenario == "pess" and reason != "forced_end":
        nx = ohlc[min(ix + 1, len(ohlc) - 1)]
        worst = nx[2] if d > 0 else nx[1]
        exit_px = _adverse(d, ref, slip, False)
        exit_px = min(exit_px, worst) if d > 0 else max(exit_px, worst)
    else:
        exit_px = _adverse(d, ref, slip, False)
    if stop_pct is not None:  # conservador: inclui o candle de entrada e o de saída inteiros
        sl = entry * (1 - d * stop_pct)
        for j in range(ie, ix + 1):
            o, h, lo, _c = ohlc[j]
            if (d > 0 and lo <= sl) or (d < 0 and h >= sl):
                raw = sl if j == ie else (min(sl, o) if d > 0 else max(sl, o))
                exit_px, reason = _adverse(d, raw, slip, False), "stop"
                t_exit = max(ts[j], t_e)
                break
    adverse_move = d * (entry - exit_px) / entry
    if adverse_move >= 1 / leverage - MMR:
        liquidated, reason = True, "liquidated"
    notional = margin * leverage
    units = notional / entry
    gross = d * (exit_px - entry) * units
    fees = TAKER_BPS / 1e4 * (notional + units * exit_px)
    fund = -d * funding_sum(mk, t_e, t_exit) * units * entry
    pnl = -margin if liquidated else gross - fees + fund
    return {"trader": sig["trader"], "coin": sig["coin"], "dir": d, "t_e": t_e, "t_x": t_exit, "entry": entry,
            "exit": exit_px, "reason": reason, "pnl": pnl, "gross": gross, "fees": fees, "funding": fund,
            "margin": margin, "units": units, "liquidated": liquidated, "ie": ie}


# ----------------------------------------------------------------------------- carteira

def run_portfolio(signals: list[dict[str, Any]], market: dict[str, dict[str, Any]], *, scenario: str,
                  exit_mode: str, leverage: float, start_ms: float, end_ms: float, margin: float = MARGIN,
                  bank: float = BANK, max_pos: int = MAX_POSITIONS, stop_pct: float | None = STOP_PCT,
                  cache: dict[Any, Any] | None = None) -> dict[str, Any]:
    open_t: list[dict[str, Any]] = []
    done: list[dict[str, Any]] = []
    skipped = {"no_data": 0, "max_positions": 0, "no_cash": 0}
    realized = 0.0
    for sig in sorted(signals, key=lambda s: (s["t_e"], s["trader"], s["coin"])):
        still = []
        for tr in open_t:
            if tr["t_x"] <= sig["t_e"]:
                realized += tr["pnl"]
                done.append(tr)
            else:
                still.append(tr)
        open_t = still
        mk = market.get(sig["coin"])
        if mk is None or not mk["ts"]:
            skipped["no_data"] += 1
            continue
        key = (sig["trader"], sig["coin"], sig["t_e"], scenario, exit_mode, leverage, margin, stop_pct)
        if cache is not None and key in cache:
            tr = cache[key]
        else:
            tr = simulate_trade(sig, mk, scenario=scenario, exit_mode=exit_mode, leverage=leverage, margin=margin,
                                stop_pct=stop_pct, end_ms=end_ms)
            if cache is not None:
                cache[key] = tr
        if tr is None:
            skipped["no_data"] += 1
        elif len(open_t) >= max_pos:
            skipped["max_positions"] += 1
        elif bank + realized - margin * len(open_t) < margin:
            skipped["no_cash"] += 1
        else:
            open_t.append(tr)
    for tr in open_t:
        realized += tr["pnl"]
        done.append(tr)
    return summarize(done, skipped, market, start_ms, end_ms, bank)


def equity_curve(trades: list[dict[str, Any]], market: dict[str, dict[str, Any]], start_ms: float, end_ms: float,
                 bank: float) -> list[float]:
    curve = []
    g = start_ms + CANDLE_MS
    while g <= end_ms + CANDLE_MS - 1:
        eq = bank
        for tr in trades:
            if tr["t_e"] > g:
                continue
            if tr["t_x"] <= g:
                eq += tr["pnl"]
            else:
                mk = market[tr["coin"]]
                i = candle_index(mk, g - 1)
                px = mk["ohlc"][i][3] if i is not None else tr["entry"]
                eq += tr["dir"] * (px - tr["entry"]) * tr["units"]
        curve.append(eq)
        g += CANDLE_MS
    return curve


def _concentration(trades: list[dict[str, Any]], key: str) -> dict[str, Any]:
    counts: dict[str, int] = {}
    pnl: dict[str, float] = {}
    for t in trades:
        counts[t[key]] = counts.get(t[key], 0) + 1
        pnl[t[key]] = pnl.get(t[key], 0.0) + t["pnl"]
    if not trades:
        return {"n_groups": 0, "top_trade_share": 0.0, "top_name": None, "pnl_by_group": {}}
    top = max(counts, key=lambda k: (counts[k], k))
    return {"n_groups": len(counts), "top_trade_share": counts[top] / len(trades), "top_name": top,
            "pnl_by_group": {k: round(v, 4) for k, v in sorted(pnl.items(), key=lambda kv: kv[1])}}


def summarize(trades: list[dict[str, Any]], skipped: dict[str, int], market: dict[str, dict[str, Any]],
              start_ms: float, end_ms: float, bank: float) -> dict[str, Any]:
    net = sum(t["pnl"] for t in trades)
    curve = equity_curve(trades, market, start_ms, end_ms, bank) if trades else [bank]
    peak, dd_pct, dd_usd = bank, 0.0, 0.0
    for e in curve:
        peak = max(peak, e)
        dd_usd = max(dd_usd, peak - e)
        dd_pct = max(dd_pct, (peak - e) / peak)
    wins = sum(1 for t in trades if t["pnl"] > 0)
    return {"net_usd": net, "net_pct": 100 * net / bank, "trades": len(trades), "win_rate": wins / len(trades) if trades else 0.0,
            "max_dd_usd": dd_usd, "max_dd_pct": 100 * dd_pct, "liquidations": sum(1 for t in trades if t["liquidated"]),
            "stops": sum(1 for t in trades if t["reason"] == "stop"),
            "fees": sum(t["fees"] for t in trades), "funding": sum(t["funding"] for t in trades),
            "skipped": skipped, "by_trader": _concentration(trades, "trader"),
            "by_asset": _concentration(trades, "coin"), "trades_list": trades}


def buy_and_hold(coin: str, market: dict[str, dict[str, Any]], *, scenario: str, start_ms: float, end_ms: float,
                 leverage: float = 1.0) -> dict[str, Any]:
    mk = market[coin]
    i0 = candle_index(mk, start_ms)
    sig = {"trader": f"B&H {coin}", "coin": coin, "dir": 1, "t_e": start_ms, "px_e": mk["ohlc"][i0][0],
           "t_close": None, "px_close": None}
    return run_portfolio([sig], market, scenario=scenario, exit_mode="mirror", leverage=leverage, start_ms=start_ms,
                         end_ms=end_ms, margin=BANK / leverage, stop_pct=None, max_pos=1)


# ----------------------------------------------------------------------------- experimento completo

def run_experiment(fills_by_acct: dict[str, list[dict[str, Any]]], market: dict[str, dict[str, Any]], start_ms: int,
                   split_ms: int, end_ms: int, draws: int = RANDOM_DRAWS, seed: int = SEED) -> dict[str, Any]:
    stats = {a: selection_stats(f, split_ms, start_ms) for a, f in fills_by_acct.items()}
    wl = select_watchlists(stats)
    signals = {a: future_signals(a, fills_by_acct[a], split_ms, end_ms) for a in wl["pool"]}
    cache: dict[Any, Any] = {}
    rng = random.Random(seed)
    random_sets = {n: [sorted(rng.sample(wl["pool"], min(n, len(wl["pool"])))) for _ in range(draws)] for n in (5, 10)}
    results: dict[str, Any] = {}
    for scen in ("base", "pess"):
        for lev in (1.0, 2.0):
            for ex in EXIT_MODES:
                cell: dict[str, Any] = {}
                def port(accts: list[str]) -> dict[str, Any]:
                    sigs = [s for a in accts for s in signals[a]]
                    return run_portfolio(sigs, market, scenario=scen, exit_mode=ex, leverage=lev, start_ms=split_ms,
                                         end_ms=end_ms, cache=cache)
                cell["top5"], cell["top10"], cell["pool"] = port(wl["top5"]), port(wl["top10"]), port(wl["pool"])
                for n in (5, 10):
                    rs = [port(s) for s in random_sets[n]]
                    nets = sorted(r["net_usd"] for r in rs)
                    cell[f"random{n}"] = {"median_net_usd": statistics.median(nets), "p5": nets[int(.05 * (len(nets) - 1))],
                                          "p95": nets[int(.95 * (len(nets) - 1))], "mean_trades": statistics.mean(r["trades"] for r in rs),
                                          "nets": nets}
                cell["bh"] = {c: buy_and_hold(c, market, scenario=scen, start_ms=split_ms, end_ms=end_ms, leverage=lev)
                              for c in ("BTC", "ETH")}
                results[f"{scen}|{int(lev)}x|{ex}"] = cell
    return {"stats": stats, "watchlists": wl, "results": results,
            "signals_per_account": {a: len(s) for a, s in signals.items()}}


def percentile_rank(value: float, sample: list[float]) -> float:
    return 100 * sum(1 for x in sample if x < value) / len(sample) if sample else float("nan")


def evaluate_gate2(res: dict[str, Any]) -> dict[str, Any]:
    """PASSAR só se Top5 E Top10 passam no cenário primário (1x, espelhado) em base e pessimista."""
    detail: dict[str, Any] = {}
    base, pess = res["base|1x|mirror"], res["pess|1x|mirror"]
    for name, n in (("top5", 5), ("top10", 10)):
        b, p = base[name], pess[name]
        rand_med = base[f"random{n}"]["median_net_usd"]
        bh = max(base["bh"]["BTC"]["net_usd"], base["bh"]["ETH"]["net_usd"])
        checks = {"base_net_positive": b["net_usd"] > 0, "pess_net_positive": p["net_usd"] > 0,
                  "beats_buy_and_hold": b["net_usd"] > bh, "beats_random_median": b["net_usd"] > rand_med,
                  "beats_pool": b["net_usd"] > base["pool"]["net_usd"],
                  "enough_trades": b["trades"] >= MIN_TRADES_FOR_VERDICT}
        detail[name] = {"checks": checks, "passed": all(checks.values())}
    if any(not detail[k]["checks"]["enough_trades"] for k in detail):
        verdict = "INCONCLUSIVO"
    else:
        verdict = "PASSAR" if all(detail[k]["passed"] for k in detail) else "PARAR"
    return {"verdict": verdict, "detail": detail}


# ----------------------------------------------------------------------------- coleta (somente leitura, gratuita)

def _save_gz(path: Path, obj: Any) -> None:
    with gzip.open(path, "wt") as fh:
        json.dump(obj, fh, separators=(",", ":"))


def _load_gz(path: Path) -> Any:
    with gzip.open(path, "rt") as fh:
        return json.load(fh)


def fetch_fills(out_dir: Path, accounts_file: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    accounts = [a for a in json.loads(accounts_file.read_text()) if a.get("complete_query") and a.get("fills_count", 0) > 0]
    now = int(datetime.now(timezone.utc).timestamp() * 1000)
    start = now - 30 * DAY_MS
    session = requests.Session()
    session.headers["User-Agent"] = "maelstrom-hyperliquid-gate2/1"
    client = ProbeClient(session, max_info_calls=400)
    data: dict[str, Any] = {}
    for a in accounts:
        if client.rate_limited:
            break
        h = fetch_user_history(client, a["ethAddress"], start, now, max_pages=3)
        data[a["ethAddress"]] = {"fills": h["fills"], "complete": h["complete_30d"], "pages": h["pages"], "error": h["error"]}
    _save_gz(out_dir / "fills.json.gz", data)
    meta = {"start_ms": start, "split_ms": start + SPLIT_DAYS * DAY_MS, "end_ms": now, "accounts": len(data),
            "complete": sum(1 for v in data.values() if v["complete"]), "calls": client.calls,
            "rate_limited": client.rate_limited, "request_log": client.request_log}
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(json.dumps({k: v for k, v in meta.items() if k != "request_log"}))


def needed_coins(fills_by_acct: dict[str, list[dict[str, Any]]], meta: dict[str, Any]) -> list[str]:
    stats = {a: selection_stats(f, meta["split_ms"], meta["start_ms"]) for a, f in fills_by_acct.items()}
    pool = select_watchlists(stats)["pool"]
    coins = {"BTC", "ETH"}
    for a in pool:
        coins.update(s["coin"] for s in future_signals(a, fills_by_acct[a], meta["split_ms"], meta["end_ms"]))
    return sorted(coins)


def fetch_market(out_dir: Path, only_missing: bool = False) -> None:
    meta = json.loads((out_dir / "meta.json").read_text())
    raw = _load_gz(out_dir / "fills.json.gz")
    fills = {a: v["fills"] for a, v in raw.items() if v["complete"]}
    coins = needed_coins(fills, meta)
    store: dict[str, Any] = {}
    if only_missing and (out_dir / "market.json.gz").exists():
        store = _load_gz(out_dir / "market.json.gz")
        coins = [c for c in coins if c not in store]
    session = requests.Session()
    session.headers["User-Agent"] = "maelstrom-hyperliquid-gate2/1"
    client = ProbeClient(session, max_info_calls=600)
    for coin in coins:
        if client.rate_limited:
            break
        cands, ce = client.info({"type": "candleSnapshot", "req": {"coin": coin, "interval": "15m",
                                 "startTime": meta["start_ms"], "endTime": meta["end_ms"]}}, f"candle15m:{coin}")
        fund: list[dict[str, Any]] = []
        fe = None
        nxt = meta["start_ms"]
        for _ in range(3):
            page, fe = client.info({"type": "fundingHistory", "coin": coin, "startTime": nxt, "endTime": meta["end_ms"]},
                                   f"funding:{coin}")
            if fe or not isinstance(page, list):
                break
            fund.extend(page)
            if len(page) < 500:
                break
            nxt = int(max(_num(r["time"]) for r in page)) + 1
        store[coin] = {"candles": cands if isinstance(cands, list) else [], "funding": fund, "candle_error": ce,
                       "funding_error": fe}
    _save_gz(out_dir / "market.json.gz", store)
    summary = {"coins": len(coins), "calls": client.calls, "rate_limited": client.rate_limited,
               "http_429": sum(1 for r in client.request_log if r.get("status") == 429),
               "errors": {c: [v["candle_error"], v["funding_error"]] for c, v in store.items() if v["candle_error"] or v["funding_error"]},
               "request_log": client.request_log}
    (out_dir / ("market-meta-v2.json" if only_missing else "market-meta.json")).write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "request_log"}))


def slim(exp: dict[str, Any]) -> None:
    """Remove detalhes por trade pesados; mantém só o necessário para auditoria."""
    for cell in exp["results"].values():
        for key, v in cell.items():
            if key == "bh":
                for w in v.values():
                    w.pop("trades_list", None)
            elif "trades_list" in v:
                v["trades_list"] = [{k: t[k] for k in ("trader", "coin", "dir", "t_e", "t_x", "reason", "pnl")}
                                    for t in v["trades_list"]]
            elif "nets" in v:
                v.pop("nets")


def run_from_disk(out_dir: Path) -> dict[str, Any]:
    meta = json.loads((out_dir / "meta.json").read_text())
    raw = _load_gz(out_dir / "fills.json.gz")
    fills = {a: v["fills"] for a, v in raw.items() if v["complete"]}
    store = _load_gz(out_dir / "market.json.gz")
    market = {c: build_market(v["candles"], v["funding"]) for c, v in store.items() if v["candles"]}
    exp = run_experiment(fills, market, meta["start_ms"], meta["split_ms"], meta["end_ms"])
    exp["verdict"] = evaluate_gate2(exp["results"])
    exp["meta"] = {k: meta[k] for k in ("start_ms", "split_ms", "end_ms", "accounts", "complete")}
    exp["sanity_extra_pre_cycles"] = {a[:10]: n for a, f in fills.items() if (n := extra_pre_cycles(position_cycles(f)))}
    exp["missing_market"] = sorted(c for c in store if c not in market)
    return exp


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--only-missing", action="store_true", help="fetch-market: só ativos ausentes de market.json.gz")
    p.add_argument("--suffix", default="", help="run: sufixo dos arquivos de saída (ex.: -v2); não sobrescreve v1")
    p.add_argument("cmd", choices=["fetch-fills", "fetch-market", "run", "hash"])
    p.add_argument("--dir", type=Path, default=Path("maelstrom-docs/raw/processed/2026-12-18-hyperliquid-gate2"))
    p.add_argument("--accounts", type=Path,
                   default=Path("maelstrom-docs/raw/processed/2026-12-18-hyperliquid-gate1-v2/accounts-final.json"))
    a = p.parse_args()
    if a.cmd == "fetch-fills":
        fetch_fills(a.dir, a.accounts)
    elif a.cmd == "fetch-market":
        fetch_market(a.dir, a.only_missing)
    elif a.cmd == "hash":
        print(hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    else:
        exp = run_from_disk(a.dir)
        slim(exp)
        (a.dir / f"results{a.suffix}.json").write_text(json.dumps(exp, indent=1, default=str) + "\n")
        print(json.dumps(exp["verdict"], indent=1))


if __name__ == "__main__":
    main()
