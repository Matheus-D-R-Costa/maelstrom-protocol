"""Read-only, budgeted Hyperliquid Gate 1 probe. No keys, orders, or capital."""

from __future__ import annotations

import argparse
import json
import math
import random
import time
from collections import deque
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests

INFO_URL = "https://api.hyperliquid.xyz/info"
LEADERBOARD_URL = "https://stats-data.hyperliquid.xyz/Mainnet/leaderboard"
MAX_TOTAL_CALLS = 100
MAX_INFO_CALLS = 99
MIN_PAUSE = 0.5
MAX_WEIGHT_PER_MINUTE = 1200
RESERVED_WEIGHT = 120
MAX_ACCOUNT_PAGES = 3
DAY_MS = 86_400_000
HOLD_MINUTES = 30.0
HFT_DAILY_FILLS = 200.0
MIN_ACCOUNT_VALUE = 1000.0
MIN_ORDER_NOTIONAL = 10.0


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _iso_ms(value: Any) -> str | None:
    return datetime.fromtimestamp(value / 1000, timezone.utc).isoformat() if isinstance(value, (int, float)) else None


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _month_perf(row: dict[str, Any]) -> dict[str, Any]:
    for pair in row.get("windowPerformances") or []:
        if isinstance(pair, list) and len(pair) == 2 and pair[0] == "month" and isinstance(pair[1], dict):
            return pair[1]
    return {}


def select_accounts(rows: list[dict[str, Any]], sample_size: int = 50, seed: int = 20261218) -> list[dict[str, Any]]:
    eligible = []
    for row in rows:
        address = row.get("ethAddress")
        account_value = _num(row.get("accountValue"))
        month = _month_perf(row)
        volume = _num(month.get("vlm"))
        pnl = _num(month.get("pnl"))
        if not address or account_value < MIN_ACCOUNT_VALUE or volume <= 0:
            continue
        if pnl > 0 and abs(pnl) > .01 * account_value:
            bucket = "positive"
        elif pnl < 0 and abs(pnl) > .01 * account_value:
            bucket = "negative"
        else:
            bucket = "neutral"
        eligible.append({"ethAddress": address, "accountValue": account_value, "monthPnl": pnl,
                         "monthVolume": volume, "bucket": bucket})
    by_bucket: dict[str, list[dict[str, Any]]] = {name: [] for name in ("positive", "negative", "neutral")}
    for item in eligible:
        by_bucket[item["bucket"]].append(item)
    base, rem = divmod(sample_size, 3)
    targets = {"positive": base + (rem > 0), "negative": base + (rem > 1), "neutral": base}
    rng = random.Random(seed)
    chosen: list[dict[str, Any]] = []
    chosen_addresses: set[str] = set()
    for name in ("positive", "negative", "neutral"):
        bucket = sorted(by_bucket[name], key=lambda x: x["ethAddress"])
        take = min(targets[name], len(bucket))
        picks = rng.sample(bucket, take)
        chosen.extend(picks)
        chosen_addresses.update(p["ethAddress"] for p in picks)
    leftovers = sorted((item for item in eligible if item["ethAddress"] not in chosen_addresses),
                       key=lambda x: x["ethAddress"])
    if len(chosen) < sample_size and leftovers:
        chosen.extend(rng.sample(leftovers, min(sample_size - len(chosen), len(leftovers))))
    chosen.sort(key=lambda x: x["ethAddress"])
    return chosen


def _signed(value: Any) -> float:
    return _num(value)


def _fill_sign(side: str) -> int:
    return 1 if str(side).upper() == "B" else -1


def estimate_hold_minutes(fills: list[dict[str, Any]]) -> float | None:
    """FIFO estimate from observed position changes; unknown lots are not invented."""
    lots: dict[str, deque[tuple[float, float]]] = {}
    samples: list[tuple[float, float]] = []
    for fill in sorted(fills, key=lambda x: _num(x.get("time"))):
        coin = fill.get("coin")
        if not coin or str(coin).startswith("@") or "/" in str(coin):
            continue
        try:
            before = _signed(fill.get("startPosition"))
            size = abs(_num(fill.get("sz")))
            if size <= 0:
                continue
            after = before + _fill_sign(fill.get("side") or "") * size
            t = _num(fill.get("time"))
            book = lots.setdefault(coin, deque())
            if before == 0:
                if after:
                    book.append((t, abs(after)))
                continue
            if after == 0:
                close = abs(before)
            elif (before > 0) == (after > 0):
                if abs(after) > abs(before):
                    book.append((t, abs(after - before)))
                    continue
                close = abs(before - after)
            else:
                close = abs(before)
                if abs(after):
                    book.append((t, abs(after)))
            remaining = close
            while remaining > 1e-12 and book:
                opened, qty = book[0]
                used = min(remaining, qty)
                samples.append(((t - opened) / 60_000, used))
                remaining -= used
                if used >= qty - 1e-12:
                    book.popleft()
                else:
                    book[0] = (opened, qty - used)
        except (TypeError, ValueError, ZeroDivisionError):
            continue
    if not samples:
        return None
    samples.sort()
    total = sum(weight for _, weight in samples)
    running = 0.0
    for duration, weight in samples:
        running += weight
        if running >= total / 2:
            return duration
    return samples[-1][0]


def _position_add(fill: dict[str, Any], before: float) -> tuple[float, bool]:
    try:
        after = before + _fill_sign(fill.get("side") or "") * abs(_num(fill.get("sz")))
    except (TypeError, ValueError):
        return 0.0, False
    add = abs(after) > abs(before) and (before == 0 or (before > 0) == (after > 0))
    return (abs(after - before) if add else 0.0), add


def martingale_signal(fills: list[dict[str, Any]]) -> bool:
    """Conservative proxy: three growing adds while realized PnL is negative."""
    by_coin: dict[str, list[tuple[float, float]]] = {}
    realized: dict[str, float] = {}
    for fill in sorted(fills, key=lambda x: _num(x.get("time"))):
        coin = str(fill.get("coin", ""))
        if not coin or coin.startswith("@"):
            continue
        before = _signed(fill.get("startPosition"))
        add_qty, is_add = _position_add(fill, before)
        if is_add and realized.get(coin, 0.0) < 0:
            by_coin.setdefault(coin, []).append((fill.get("time", 0), add_qty))
        realized[coin] = realized.get(coin, 0.0) + _num(fill.get("closedPnl"))
    for adds in by_coin.values():
        if len(adds) >= 3 and all(adds[i][1] > adds[i - 1][1] * 1.1 for i in range(1, len(adds))):
            return True
    return False


def hedger_funding_proxy(fills: list[dict[str, Any]]) -> bool:
    """Flag only a balanced, low-PnL, long-hold book; it is a proxy, not proof."""
    perp = [f for f in fills if not str(f.get("coin", "")).startswith("@") and "/" not in str(f.get("coin", ""))]
    if not perp:
        return False
    gross = 0.0
    long_volume = short_volume = 0.0
    for fill in perp:
        size = abs(_num(fill.get("sz")))
        notional = abs(_num(fill.get("px")) * size)
        gross += notional
        delta = _fill_sign(fill.get("side") or "") * size
        if delta > 0:
            long_volume += notional
        else:
            short_volume += notional
    if gross <= 0 or long_volume <= 0 or short_volume <= 0:
        return False
    imbalance = abs(long_volume - short_volume) / gross
    pnl_ratio = abs(sum(_num(f.get("closedPnl")) for f in perp)) / gross
    hold = estimate_hold_minutes(perp)
    return imbalance < .20 and pnl_ratio < .001 and hold is not None and hold >= 120


def classify_account(stats: dict[str, Any]) -> dict[str, Any]:
    fills = stats.get("fills") or []
    complete = bool(stats.get("complete_30d"))
    error = stats.get("error")
    fills_count = stats.get("fills_count", len(fills))
    span = stats.get("observed_span_days", 0.0)
    requested = stats.get("days_requested", 30.0)
    clean_30d = (complete and not error and fills_count > 0
                 and isinstance(span, (int, float)) and span >= max(0.0, requested - 1.0))
    hold = stats.get("median_hold_minutes")
    daily = stats.get("fills_per_day")
    hft = (isinstance(daily, (int, float)) and daily > HFT_DAILY_FILLS) or (
        isinstance(hold, (int, float)) and hold < HOLD_MINUTES
    )
    martingale = bool(stats.get("martingale"))
    hedger = bool(stats.get("hedger_funding_proxy"))
    order = stats.get("median_order_notional")
    small_bank = isinstance(order, (int, float)) and order >= MIN_ORDER_NOTIONAL
    hold_ok = isinstance(hold, (int, float)) and hold >= HOLD_MINUTES
    passed = (clean_30d and not hft and not martingale and not hedger
              and small_bank and hold_ok)
    return {
        "clean_30d": clean_30d,
        "hft": hft,
        "martingale": martingale,
        "hedger_funding": hedger,
        "small_bank_order_ok": small_bank,
        "hold_ok": hold_ok,
        "passed": passed,
    }


def account_metrics(fills: list[dict[str, Any]], complete_30d: bool, pages: int,
                    hit_2000: bool, error: str | None, requested_days: float = 30.0) -> dict[str, Any]:
    perp = [f for f in fills if not str(f.get("coin", "")).startswith("@") and "/" not in str(f.get("coin", ""))]
    times = [int(f["time"]) for f in perp if isinstance(f.get("time"), (int, float))]
    span_days = ((max(times) - min(times)) / DAY_MS) if times else 0.0
    notionals = [abs(_num(f.get("px")) * _num(f.get("sz"))) for f in perp]
    metrics = {
        "complete_30d": complete_30d and not error,
        "fills_count": len(perp),
        "pages": pages,
        "hit_2000_page": hit_2000,
        "hit_10k_observed": None,
        "pagination_incomplete": not complete_30d,
        "days_requested": requested_days,
        "observed_span_days": span_days,
        "clean_30d": complete_30d and not error and len(perp) > 0,
        "fills_per_day": len(perp) / requested_days,
        "assets": len({f.get("coin") for f in perp}),
        "closed_pnl": sum(_num(f.get("closedPnl")) for f in perp),
        "fees_paid": sum(_num(f.get("fee")) for f in perp),
        "gross_notional": sum(notionals),
        "median_order_notional": statistics_median(notionals),
        "median_hold_minutes": estimate_hold_minutes(perp),
        "martingale": martingale_signal(perp),
        "hedger_funding_proxy": hedger_funding_proxy(perp),
        "error": error,
    }
    metrics.update(classify_account(metrics))
    return metrics


def statistics_median(values: list[float]) -> float | None:
    if not values:
        return None
    values = sorted(values)
    n = len(values)
    return values[n // 2] if n % 2 else (values[n // 2 - 1] + values[n // 2]) / 2


def evaluate_verdict(clean_count: int, passed_count: int, market_ok: bool,
                     accounts_attempted: int, rate_limited: bool = False) -> str:
    if rate_limited or accounts_attempted < 50 or not market_ok:
        return "INCONCLUSIVO"
    if clean_count >= 30 and passed_count >= 10:
        return "PASSAR"
    return "PARAR"


def _dedupe(fills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[Any] = set()
    result = []
    for fill in fills:
        key = fill.get("tid")
        if key is None:
            key = (fill.get("time"), fill.get("oid"), fill.get("hash"), fill.get("coin"), fill.get("sz"), fill.get("side"))
        if key in seen:
            continue
        seen.add(key)
        result.append(fill)
    return sorted(result, key=lambda x: _num(x.get("time")))


def fetch_user_history(client: Any, address: str, start_ms: int, end_ms: int,
                       max_pages: int = 3, initial: dict[str, Any] | None = None) -> dict[str, Any]:
    """Page userFillsByTime with a hard page cap; mark incomplete after full capped pages."""
    if initial is None:
        fills: list[dict[str, Any]] = []
        pages = 0
        next_start = start_ms
        hit_2000 = False
        error = None
        last_count = None
    else:
        fills = list(initial.get("fills") or [])
        pages = int(initial.get("pages", 0))
        next_start = int(initial.get("next_start", start_ms))
        hit_2000 = bool(initial.get("hit_2000"))
        error = initial.get("error")
        last_count = initial.get("last_count")
    while pages < max_pages and error is None and next_start <= end_ms:
        result, err = client.info(
            {"type": "userFillsByTime", "user": address, "startTime": next_start, "endTime": end_ms},
            f"userFillsByTime:{address[:8]}:p{pages + 1}",
        )
        pages += 1
        if err or not isinstance(result, list):
            error = err or "resposta não-lista"
            break
        last_count = len(result)
        if last_count == 2000:
            hit_2000 = True
        fills = _dedupe(fills + result)
        if last_count < 2000:
            break
        if not result:
            break
        max_time = max(_num(f.get("time")) for f in result)
        if max_time >= end_ms:
            break
        next_start = int(max_time) + 1
    return {
        "fills": fills, "fills_count": len(fills), "pages": pages, "next_start": next_start,
        "hit_2000": hit_2000, "last_count": last_count, "error": error,
        "incomplete": error is None and last_count == 2000 and pages >= max_pages,
        "complete_30d": error is None and not (last_count == 2000 and pages >= max_pages),
    }


class ProbeClient:
    def __init__(self, session: requests.Session, max_info_calls: int = MAX_INFO_CALLS,
                 request_log: list[dict[str, Any]] | None = None,
                 max_weight_per_minute: int = MAX_WEIGHT_PER_MINUTE,
                 min_pause: float = MIN_PAUSE) -> None:
        self.session = session
        self.max_info_calls = max_info_calls
        self.request_log = request_log if request_log is not None else []
        self.max_weight_per_minute = max_weight_per_minute
        self.min_pause = min_pause
        self.calls = 0
        self.recent: deque[tuple[float, int]] = deque()
        self.last_call = 0.0
        self.rate_limited = False

    def _weight(self, payload: dict[str, Any], result: Any) -> int:
        kind = payload.get("type")
        if kind in ("l2Book", "clearinghouseState", "spotClearinghouseState", "allMids"):
            return 2
        if isinstance(result, list):
            return min(120, 20 + math.ceil(len(result) / 20))
        return 20

    def _wait(self) -> None:
        while True:
            now = time.monotonic()
            while self.recent and now - self.recent[0][0] >= 60:
                self.recent.popleft()
            used = sum(weight for _, weight in self.recent)
            pause = max(0.0, self.min_pause - (now - self.last_call))
            if used + RESERVED_WEIGHT <= self.max_weight_per_minute:
                if pause > 0:
                    time.sleep(pause)
                return
            oldest = self.recent[0][0] if self.recent else now
            time.sleep(max(0.5, 60 - (now - oldest) + 0.05))

    def info(self, payload: dict[str, Any], label: str) -> tuple[Any, str | None]:
        if self.calls >= self.max_info_calls:
            return None, "info_call_budget_exhausted"
        self._wait()
        self.calls += 1
        started = _utc()
        t0 = time.monotonic()
        status = None
        error = None
        result = None
        try:
            response = self.session.post(INFO_URL, json=payload, timeout=45)
            status = response.status_code
            if status == 200:
                body = response.json()
                if isinstance(body, dict) and "error" in body:
                    error = str(body["error"])
                else:
                    result = body
            else:
                error = f"HTTP {status}"
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
        elapsed = round(time.monotonic() - t0, 3)
        actual_weight = self._weight(payload, result)
        self.recent.append((time.monotonic(), actual_weight))
        self.last_call = time.monotonic()
        if status == 429:
            self.rate_limited = True
        self.request_log.append({"call": self.calls, "utc_started": started, "label": label,
                                 "payload": payload, "status": status, "elapsed_s": elapsed,
                                 "weight_estimate": actual_weight, "result_count": len(result) if isinstance(result, list) else None,
                                 "error": error})
        return result, error


def _fetch_candles(client: ProbeClient, coin: str, interval: str, start_ms: int, end_ms: int,
                   max_pages: int = 2) -> dict[str, Any]:
    by_time: dict[float, dict[str, Any]] = {}
    pages = 0
    next_end = end_ms
    error = None
    interval_ms = {"1m": 60_000, "5m": 300_000, "15m": 900_000}[interval]
    while pages < max_pages and next_end >= start_ms:
        res, err = client.info({"type": "candleSnapshot", "req": {"coin": coin, "interval": interval,
                                                                 "startTime": start_ms, "endTime": next_end}},
                               f"candle:{coin}:{interval}:p{pages + 1}")
        pages += 1
        if err or not isinstance(res, list):
            error = err or "resposta não-lista"
            break
        for row in res:
            if isinstance(row, dict) and isinstance(row.get("t"), (int, float)):
                by_time[float(row["t"])] = row
        if len(res) < 5000 or not res:
            break
        oldest = min(_num(r.get("t")) for r in res)
        if oldest <= start_ms + 2 * interval_ms:
            break
        next_end = int(oldest) - 1
    rows = [by_time[key] for key in sorted(by_time)]
    times = [key for key in sorted(by_time)]
    oldest = times[0] if times else None
    return {"coin": coin, "interval": interval, "pages": pages, "count": len(rows),
            "oldest_utc": _iso_ms(oldest), "newest_utc": _iso_ms(times[-1] if times else None),
            "covers_30d": bool(times and oldest is not None and oldest <= start_ms + 2 * interval_ms),
            "error": error}


def _fetch_funding(client: ProbeClient, coin: str, start_ms: int, end_ms: int) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    pages = 0
    next_start = start_ms
    error = None
    while pages < 2:
        res, err = client.info({"type": "fundingHistory", "coin": coin, "startTime": next_start, "endTime": end_ms},
                                f"funding:{coin}:p{pages + 1}")
        pages += 1
        if err or not isinstance(res, list):
            error = err or "resposta não-lista"
            break
        rows.extend(res)
        if len(res) < 500 or not res:
            break
        max_t = max(_num(r.get("time")) for r in res)
        if max_t >= end_ms:
            break
        next_start = int(max_t) + 1
    rows.sort(key=lambda r: _num(r.get("time")))
    times = [_num(r.get("time")) for r in rows]
    oldest = min(times) if times else None
    return {"coin": coin, "pages": pages, "count": len(rows), "oldest_utc": _iso_ms(oldest),
            "newest_utc": _iso_ms(max(times) if times else None),
            "covers_30d": bool(times and oldest is not None and oldest <= start_ms + 2 * 3_600_000),
            "error": error}


def _leaderboard(session: requests.Session, log: list[dict[str, Any]]) -> tuple[dict[str, Any] | None, str | None]:
    t = _utc()
    t0 = time.monotonic()
    status = None
    error = None
    payload = None
    try:
        response = session.get(LEADERBOARD_URL, timeout=90)
        status = response.status_code
        if status == 200:
            payload = response.json()
        else:
            error = f"HTTP {status}"
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
    log.append({"call": 1, "utc_started": t, "label": "leaderboard", "method": "GET", "url": LEADERBOARD_URL,
                "status": status, "elapsed_s": round(time.monotonic() - t0, 3), "error": error})
    return payload, error


def run(out_dir: Path, sample_size: int = 50, seed: int = 20261218) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers["User-Agent"] = "maelstrom-hyperliquid-gate1/2"
    request_log: list[dict[str, Any]] = []
    generated = _utc()
    leaderboard, lb_error = _leaderboard(session, request_log)
    rows = leaderboard.get("leaderboardRows") if isinstance(leaderboard, dict) else None
    if not isinstance(rows, list) or lb_error:
        summary = {"verdict": "INCONCLUSIVO", "reason": "leaderboard_não_recuperado", "error": lb_error,
                   "generated_utc": generated, "requests": request_log, "sample": [], "accounts": [],
                   "market": {}, "market_ok": False}
        (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
        return summary
    sample = select_accounts(rows, sample_size, seed)
    (out_dir / "sample.json").write_text(json.dumps({"seed": seed, "selected": sample,
                                                      "selected_count": len(sample)}, indent=2, ensure_ascii=False) + "\n")
    client = ProbeClient(session, request_log=request_log)
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    start_ms = now_ms - 30 * DAY_MS
    market: dict[str, Any] = {}
    # One book + one account state prove the corresponding read paths.
    book, book_err = client.info({"type": "l2Book", "coin": "BTC"}, "l2Book:BTC")
    market["l2Book"] = {"coin": "BTC", "error": book_err, "bids": len(((book or {}).get("levels") or [[], []])[0]) if isinstance(book, dict) else None,
                         "asks": len(((book or {}).get("levels") or [[], []])[1]) if isinstance(book, dict) and len((book or {}).get("levels") or []) > 1 else None}
    if sample:
        state, state_err = client.info({"type": "clearinghouseState", "user": sample[0]["ethAddress"]}, "clearinghouseState")
        market["clearinghouseState"] = {"sample": sample[0]["ethAddress"], "error": state_err,
                                        "has_margin_summary": isinstance(state, dict) and isinstance(state.get("marginSummary"), dict),
                                        "asset_positions": len(state.get("assetPositions") or []) if isinstance(state, dict) else None}
    if sample:
        recent_fills, recent_error = client.info({"type": "userFills", "user": sample[0]["ethAddress"]}, "userFills_sample")
        market["userFills"] = {"sample": sample[0]["ethAddress"], "error": recent_error,
                               "count": len(recent_fills) if isinstance(recent_fills, list) else None,
                               "hit_2000": isinstance(recent_fills, list) and len(recent_fills) == 2000}
    market["candles"] = []
    market["funding"] = []
    for coin in ("BTC", "ETH", "SOL"):
        for interval in ("15m", "5m"):
            market["candles"].append(_fetch_candles(client, coin, interval, start_ms, now_ms, max_pages=1 if interval == "15m" else 2))
        market["funding"].append(_fetch_funding(client, coin, start_ms, now_ms))
    market_ok = (all(x["covers_30d"] and not x["error"] for x in market["candles"])
                 and all(x["covers_30d"] and not x["error"] for x in market["funding"]))
    histories: dict[str, dict[str, Any]] = {}
    for item in sample:
        if client.rate_limited or client.calls >= client.max_info_calls:
            break
        histories[item["ethAddress"]] = fetch_user_history(client, item["ethAddress"], start_ms, now_ms, max_pages=1)
    # Use remaining budget to extend capped 30-day histories, never beyond 3 pages/account.
    for item in sample:
        address = item["ethAddress"]
        hist = histories.get(address)
        if not hist or hist.get("incomplete") is not True or hist.get("pages", 0) >= MAX_ACCOUNT_PAGES:
            continue
        if client.rate_limited or client.calls >= client.max_info_calls:
            break
        histories[address] = fetch_user_history(client, address, start_ms, now_ms, max_pages=MAX_ACCOUNT_PAGES, initial=hist)
    accounts = []
    for item in sample:
        hist = histories.get(item["ethAddress"]) or {"fills": [], "pages": 0, "hit_2000": False, "error": "not_tested",
                                                     "complete_30d": False, "last_count": None}
        metrics = account_metrics(hist["fills"], bool(hist.get("complete_30d")), int(hist.get("pages", 0)),
                                  bool(hist.get("hit_2000")), hist.get("error"))
        accounts.append({**item, **metrics, "history_error": hist.get("error")})
    attempted = sum(1 for item in accounts if item.get("history_error") != "not_tested")
    clean_count = sum(1 for item in accounts if item.get("clean_30d"))
    passed_count = sum(1 for item in accounts if item.get("passed"))
    verdict = evaluate_verdict(clean_count, passed_count, market_ok, attempted, client.rate_limited)
    summary = {
        "verdict": verdict,
        "generated_utc": generated,
        "sample_seed": seed,
        "sample_requested": sample_size,
        "leaderboard_rows": len(rows),
        "sample_bucket_counts": {b: sum(1 for x in sample if x["bucket"] == b) for b in ("positive", "negative", "neutral")},
        "accounts_attempted": attempted,
        "clean_30d_count": clean_count,
        "passed_filter_count": passed_count,
        "counts": {key: sum(1 for x in accounts if x.get(key) is True) for key in
                   ("hft", "martingale", "hedger_funding", "small_bank_order_ok", "hold_ok")},
        "market_ok": market_ok,
        "rate_limited": client.rate_limited,
        "info_calls": client.calls,
        "total_requests": len(request_log),
        "budget": {"max_total_calls": MAX_TOTAL_CALLS, "max_info_calls": MAX_INFO_CALLS, "min_pause_seconds": MIN_PAUSE,
                   "max_weight_per_minute": MAX_WEIGHT_PER_MINUTE},
        "market": market,
        "accounts": accounts,
        "request_log": request_log,
        "limitations": [
            "leaderboard é público e atual; a seleção das 50 contas é estratificada/aleatória com seed, mas a população tem viés de vencedores e pode incluir vaults/spot",
            "a cobertura de 30 dias foi consultada em até 3 páginas de 2.000 fills; accounts com paginação incompleta não passam",
            "hold é estimativa FIFO por mudanças de posição; posições abertas antes da janela ou fills spot/ambíguos não são adivinhados",
            "martingale e hedger/funding-only são proxies diagnósticos, não prova de intenção",
            "não houve capital, chave, API paga, bot, assinatura ou execução; o veredito é de fonte/copiabilidade, não de lucro",
        ],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    (out_dir / "accounts.json").write_text(json.dumps(accounts, indent=2, ensure_ascii=False) + "\n")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path("maelstrom-docs/raw/processed/2026-12-18-hyperliquid-gate1-v2"))
    parser.add_argument("--sample-size", type=int, default=50)
    parser.add_argument("--seed", type=int, default=20261218)
    args = parser.parse_args()
    summary = run(args.out_dir, args.sample_size, args.seed)
    print(json.dumps({key: summary[key] for key in
                      ("verdict", "accounts_attempted", "clean_30d_count", "passed_filter_count",
                       "market_ok", "rate_limited", "info_calls", "total_requests") if key in summary},
                     indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
