"""Offline minute-horizon A0 and pool-flow evaluation for PumpSwap events."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import sys
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable

from tools.p0_pumpswap.adapter import load_events
from tools.p0_pumpswap.harness import (
    WSOL,
    normalize_events,
    orient_events,
    return_stats,
    select_wallets,
    warmup_end,
)

LAMPORTS_PER_SOL = 1_000_000_000
DIRECTIONAL = {"buy", "sell"}


def _parse(value: str) -> datetime:
    return datetime.fromisoformat(value)


def _valid(event: dict[str, Any]) -> bool:
    return (
        not event.get("tx_err")
        and event.get("event_type") in DIRECTIONAL
        and isinstance(event.get("pool_base_reserves"), int)
        and isinstance(event.get("pool_quote_reserves"), int)
        and event["pool_base_reserves"] > 0
        and event["pool_quote_reserves"] > 0
        and isinstance(event.get("quote_amount"), int)
        and event["quote_amount"] > 0
    )


def _fee_bps(event: dict[str, Any], fallback_bps: float) -> float:
    lp = event.get("lp_fee_basis_points")
    protocol = event.get("protocol_fee_basis_points")
    if isinstance(lp, (int, float)) and isinstance(protocol, (int, float)):
        total = float(lp) + float(protocol)
        if 0 <= total <= 500:
            return total
    return float(fallback_bps)


def _round_trip_return(
    entry: dict[str, Any],
    exit_event: dict[str, Any],
    notional_quote: float,
    fallback_fee_bps: float,
) -> float | None:
    """Constant-product buy/sell of q quote units, with fees on both sides."""
    if notional_quote <= 0:
        return None
    base0 = float(entry["pool_base_reserves"])
    quote0 = float(entry["pool_quote_reserves"])
    base1 = float(exit_event["pool_base_reserves"])
    quote1 = float(exit_event["pool_quote_reserves"])
    fee_in = _fee_bps(entry, fallback_fee_bps) / 10_000
    fee_out = _fee_bps(exit_event, fallback_fee_bps) / 10_000
    entry_output_fee = entry.get("native_event_type") == "sell"
    effective_in = notional_quote if entry_output_fee else notional_quote * (1 - fee_in)
    base_out = base0 * effective_in / (quote0 + effective_in)
    if entry_output_fee:
        base_out *= 1 - fee_in
    if base_out <= 0:
        return None
    exit_output_fee = exit_event.get("native_event_type", "sell") == "sell"
    effective_base = base_out if exit_output_fee else base_out * (1 - fee_out)
    quote_out = quote1 * effective_base / (base1 + effective_base)
    if exit_output_fee:
        quote_out *= 1 - fee_out
    return quote_out / notional_quote - 1.0


def _flow_threshold(event: dict[str, Any], min_sol: float, min_reserve_bps: float) -> float:
    reserve_floor = float(event["pool_quote_reserves"]) * min_reserve_bps / 10_000
    return max(min_sol * LAMPORTS_PER_SOL, reserve_floor)


class RollingQuoteFlow:
    """Exact integer aggregates over an inclusive rolling window."""

    def __init__(self, seconds: float):
        self.window = timedelta(seconds=seconds)
        self.entries: deque[tuple[datetime, str, int]] = deque()
        self.last_timestamp: datetime | None = None
        self.buy_count = self.sell_count = self.buy_quote = self.net_quote = 0

    def add(self, timestamp: datetime, kind: str, quote: int) -> None:
        if self.last_timestamp is not None and timestamp < self.last_timestamp:
            raise ValueError("eventos fora da ordem temporal no fluxo acumulado")
        self.last_timestamp = timestamp
        self.entries.append((timestamp, kind, quote))
        self.buy_count += kind == "buy"
        self.sell_count += kind == "sell"
        self.buy_quote += quote if kind == "buy" else 0
        self.net_quote += quote if kind == "buy" else -quote
        while self.entries and timestamp - self.entries[0][0] > self.window:
            _, old_kind, old_quote = self.entries.popleft()
            self.buy_count -= old_kind == "buy"
            self.sell_count -= old_kind == "sell"
            self.buy_quote -= old_quote if old_kind == "buy" else 0
            self.net_quote -= old_quote if old_kind == "buy" else -old_quote


def classify_minutes(
    events: list[dict[str, Any]],
    selected_wallets: set[str],
    warmup_end_iso: str,
    accumulation_seconds: float,
    min_lots: int,
    min_flow_sol: float,
    min_flow_reserve_bps: float,
) -> dict[str, list[dict[str, Any]]]:
    cutoff = _parse(warmup_end_iso)
    wallet_history: dict[tuple[str, str], RollingQuoteFlow] = defaultdict(lambda: RollingQuoteFlow(accumulation_seconds))
    pool_history: dict[str, RollingQuoteFlow] = defaultdict(lambda: RollingQuoteFlow(accumulation_seconds))
    classes: dict[str, list[dict[str, Any]]] = {"B0": [], "B1": [], "A0": [], "FLOW": []}
    for event in events:
        if not _valid(event):
            continue
        user = event.get("user")
        pool = event.get("pool")
        timestamp = _parse(event["received_utc"])
        quote = int(event["quote_amount"])
        if user and pool:
            wallet_history[(user, pool)].add(timestamp, event["event_type"], quote)
        if pool:
            pool_history[pool].add(timestamp, event["event_type"], quote)
        if timestamp <= cutoff or event["event_type"] != "buy" or not user or not pool:
            continue
        classes["B0"].append(event)
        if user in selected_wallets:
            classes["B1"].append(event)
            history = wallet_history[(user, pool)]
            flow = history.buy_quote
            if history.buy_count >= min_lots and history.sell_count == 0 and flow >= _flow_threshold(event, min_flow_sol, min_flow_reserve_bps):
                classes["A0"].append({**event, "flow_quote_raw": flow,
                                      "required_flow_quote_raw": _flow_threshold(event, min_flow_sol, min_flow_reserve_bps),
                                      "lot_count": history.buy_count})
        pool_window = pool_history[pool]
        net_flow = pool_window.net_quote
        if net_flow >= _flow_threshold(event, min_flow_sol, min_flow_reserve_bps):
            classes["FLOW"].append({**event, "flow_quote_raw": net_flow,
                                    "required_flow_quote_raw": _flow_threshold(event, min_flow_sol, min_flow_reserve_bps)})
    return classes


def _exit_event(
    timeline: list[dict[str, Any]],
    entry_index: int,
    horizon_seconds: float,
) -> tuple[dict[str, Any] | None, bool]:
    entry_time = _parse(timeline[entry_index]["received_utc"])
    target = entry_time + timedelta(seconds=horizon_seconds)
    for candidate in timeline[entry_index + 1:]:
        if _parse(candidate["received_utc"]) >= target:
            return candidate, False
    for candidate in reversed(timeline[entry_index + 1:]):
        return candidate, True
    return None, False


def metrics(
    events: list[dict[str, Any]],
    signals: list[dict[str, Any]],
    horizon_seconds: float,
    notional_sol: float,
    fallback_fee_bps: float,
    max_abs_return: float,
) -> dict[str, Any]:
    by_pool: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for event in events:
        if _valid(event):
            by_pool[event["pool"]].append(event)
    for timeline in by_pool.values():
        timeline.sort(key=lambda item: (_parse(item["received_utc"]), item.get("_index", 0)))
    gross: list[float] = []
    net: list[float] = []
    fees: list[float] = []
    missing = 0
    last_known = 0
    outlier = 0
    trades: list[dict[str, Any]] = []
    for signal in signals:
        trade = {
            "signal_index": signal.get("_index"), "signature": signal.get("signature"),
            "pool": signal.get("pool"), "wallet": signal.get("user"),
            "signal_time": signal["received_utc"], "signal_slot": signal.get("slot"),
            "quote_mint": signal.get("quote_mint"), "notional_sol": notional_sol,
            "signal_quote_amount_raw": signal.get("quote_amount"),
            "flow_quote_raw": signal.get("flow_quote_raw"),
            "required_flow_quote_raw": signal.get("required_flow_quote_raw"),
            "lot_count": signal.get("lot_count"),
            "status": "missing_entry", "gross_return": None, "net_return": None,
        }
        trades.append(trade)
        timeline = by_pool.get(signal["pool"], [])
        try:
            signal_pos = next(i for i, item in enumerate(timeline) if item.get("_index") == signal.get("_index"))
        except StopIteration:
            missing += 1
            continue
        entry = None
        for candidate in timeline[signal_pos + 1:]:
            if candidate.get("slot", -1) >= signal.get("slot", 0) + 1:
                entry = candidate
                break
        if entry is None:
            missing += 1
            continue
        entry_pos = timeline.index(entry)
        trade.update({"entry_time": entry["received_utc"], "entry_slot": entry.get("slot"),
                      "entry_base_reserve_raw": entry["pool_base_reserves"],
                      "entry_quote_reserve_raw": entry["pool_quote_reserves"],
                      "target_exit_time": (_parse(entry["received_utc"]) + timedelta(seconds=horizon_seconds)).isoformat(),
                      "status": "missing_exit"})
        exit_event, used_last = _exit_event(timeline, entry_pos, horizon_seconds)
        if exit_event is None:
            missing += 1
            continue
        if used_last:
            last_known += 1
        trade.update({"exit_time": exit_event["received_utc"], "exit_slot": exit_event.get("slot"),
                      "last_known_exit": used_last,
                      "exit_base_reserve_raw": exit_event["pool_base_reserves"],
                      "exit_quote_reserve_raw": exit_event["pool_quote_reserves"],
                      "entry_fee_bps": _fee_bps(entry, fallback_fee_bps),
                      "exit_fee_bps": _fee_bps(exit_event, fallback_fee_bps),
                      "entry_native_event_type": entry.get("native_event_type"),
                      "exit_native_event_type": exit_event.get("native_event_type"),
                      "fee_fallback": any(not isinstance(e.get(k), (int, float))
                                          for e in (entry, exit_event)
                                          for k in ("lp_fee_basis_points", "protocol_fee_basis_points"))})
        gross_value = exit_event["pool_quote_reserves"] / exit_event["pool_base_reserves"] / (
            entry["pool_quote_reserves"] / entry["pool_base_reserves"]
        ) - 1.0
        net_value = _round_trip_return(entry, exit_event, notional_sol * LAMPORTS_PER_SOL, fallback_fee_bps)
        trade.update({"gross_return": gross_value, "net_return": net_value,
                      "status": "last_known" if used_last else "priced"})
        if net_value is None or abs(gross_value) > max_abs_return or abs(net_value) > max_abs_return:
            outlier += 1
            trade["status"] = "unpriced" if net_value is None else "outlier"
            continue
        gross.append(gross_value)
        net.append(net_value)
        fees.append((_fee_bps(entry, fallback_fee_bps) + _fee_bps(exit_event, fallback_fee_bps)))
    return {
        "signals": len(signals),
        "matched": len(net),
        "missing_forward": missing,
        "last_known_exit": last_known,
        "outlier_excluded": outlier,
        "gross_return": return_stats(gross),
        "net_return": return_stats(net),
        "round_trip_fee_bps_median": statistics.median(fees) if fees else None,
        "hit_rate": (sum(value > 0 for value in net) / len(net)) if net else None,
        "trades": trades,
    }


def build(
    events: list[dict[str, Any]],
    metadata: dict[str, Any] | None,
    quote_mint: str,
    warmup_seconds: float,
    horizon_seconds: float,
    accumulation_seconds: float,
    min_lots: int,
    min_flow_sol: float,
    min_flow_reserve_bps: float,
    notional_sol: float,
    fallback_fee_bps: float,
    max_abs_return: float,
) -> dict[str, Any]:
    if not metadata:
        raise ValueError("metadados de pool são obrigatórios para fluxos em SOL")
    if quote_mint != WSOL:
        raise ValueError("notional_sol exige quote WSOL; USDC precisa de conversão explícita")
    if any(not math.isfinite(value) or value <= 0 for value in
           (horizon_seconds, accumulation_seconds, notional_sol, max_abs_return)):
        raise ValueError("horizonte, acumulação, notional e limite devem ser positivos e finitos")
    if warmup_seconds < 0 or min_lots < 2 or min_flow_sol < 0 or min_flow_reserve_bps < 0:
        raise ValueError("configuração de sinal inválida")
    normalized = normalize_events(events)
    orientation = None
    if metadata:
        normalized, orientation = orient_events(normalized, metadata)
        normalized = [e for e in normalized if e.get("quote_mint") == quote_mint]
    cutoff = warmup_end(normalized, warmup_seconds)
    selected = select_wallets(normalized, cutoff, min_buys=2)
    classes = classify_minutes(
        normalized, selected, cutoff, accumulation_seconds, min_lots,
        min_flow_sol, min_flow_reserve_bps,
    )
    end_time = max((_parse(item["received_utc"]) for item in normalized), default=None)
    result = {}
    for name, signals in classes.items():
        bounded = [
            signal for signal in signals
            if end_time and _parse(signal["received_utc"]) + timedelta(seconds=horizon_seconds) <= end_time
        ]
        bounded = sorted(bounded, key=lambda item: _parse(item["received_utc"]))
        deduped = []
        last_by_pool: dict[str, datetime] = {}
        for signal in bounded:
            timestamp = _parse(signal["received_utc"])
            previous = last_by_pool.get(signal["pool"])
            if previous is not None and timestamp - previous < timedelta(seconds=horizon_seconds):
                continue
            last_by_pool[signal["pool"]] = timestamp
            deduped.append(signal)
        result[name] = {
            "raw": len(signals),
            "boundary_excluded": len(signals) - len(bounded),
            "deduplicated": len(bounded) - len(deduped),
            **metrics(normalized, deduped, horizon_seconds, notional_sol, fallback_fee_bps, max_abs_return),
        }
    return {
        "analysis_version": "orientation-units-v2",
        "trade_export_revision": 2,
        "cost_model": "constant_product_fee_side_approximation",
        "limitations": [
            "taxas de rede, tips e eventuais taxas de criador não estão incluídas",
            "net_return é retorno modelado DEX, não lucro executável garantido",
            "last_known e outliers permanecem identificados no registro de operações",
            "não há rastreamento completo de transferências nem retenção AFLC reconciliada",
        ],
        "events_total": len(normalized),
        "warmup_seconds": warmup_seconds,
        "horizon_seconds": horizon_seconds,
        "accumulation_seconds": accumulation_seconds,
        "min_lots": min_lots,
        "min_flow_sol": min_flow_sol,
        "min_flow_reserve_bps": min_flow_reserve_bps,
        "notional_sol": notional_sol,
        "fallback_fee_bps_per_side": fallback_fee_bps,
        "quote_mint": quote_mint,
        "orientation": orientation,
        "selected_wallets": len(selected),
        "classes": result,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pool-metadata", type=Path)
    parser.add_argument("--quote-mint", default=WSOL)
    parser.add_argument("--warmup-seconds", type=float, default=300)
    parser.add_argument("--horizon-seconds", type=float, default=300)
    parser.add_argument("--accumulation-seconds", type=float, default=120)
    parser.add_argument("--min-lots", type=int, default=2)
    parser.add_argument("--min-flow-sol", type=float, default=0.05)
    parser.add_argument("--min-flow-reserve-bps", type=float, default=10)
    parser.add_argument("--notional-sol", type=float, default=0.1)
    parser.add_argument("--fallback-fee-bps", type=float, default=50)
    parser.add_argument("--max-abs-return", type=float, default=10)
    args = parser.parse_args(argv)
    metadata = None
    if args.pool_metadata:
        raw = json.loads(args.pool_metadata.read_text())
        metadata = raw.get("metadata", raw)
    payload = build(
        load_events(args.events), metadata, args.quote_mint,
        args.warmup_seconds, args.horizon_seconds, args.accumulation_seconds,
        args.min_lots, args.min_flow_sol, args.min_flow_reserve_bps,
        args.notional_sol, args.fallback_fee_bps, args.max_abs_return,
    )
    payload["events_path"] = str(args.events)
    payload["generated_utc"] = datetime.now(timezone.utc).isoformat()
    payload["source_sha256"] = hashlib.sha256(args.events.read_bytes()).hexdigest()
    payload["metadata_sha256"] = hashlib.sha256(args.pool_metadata.read_bytes()).hexdigest() if args.pool_metadata else None
    payload["code_sha256"] = {
        name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
        for name in ("accumulation_harness.py", "harness.py")
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({name: {
        "signals": item["signals"], "matched": item["matched"],
        "median": item["net_return"]["median"], "trimmed": item["net_return"]["trimmed_mean_1pct"],
    } for name, item in payload["classes"].items()}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
