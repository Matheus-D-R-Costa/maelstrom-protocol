"""Offline B0/B1/B1b engineering dry-run over a PumpSwap event sample."""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable

from tools.p0_pumpswap.adapter import load_events, normalize_record

DIRECTIONAL_BUY_SELL = {"buy", "sell"}
WSOL = "So11111111111111111111111111111111111111112"
USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
SUPPORTED_QUOTES = {WSOL, USDC}


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("timestamp sem timezone")
    return parsed


def _valid_market_event(event: dict[str, Any]) -> bool:
    return (
        not event.get("tx_err")
        and event.get("event_type") in DIRECTIONAL_BUY_SELL
        and isinstance(event.get("pool_base_reserves"), int)
        and isinstance(event.get("pool_quote_reserves"), int)
        and event["pool_base_reserves"] > 0
        and event["pool_quote_reserves"] > 0
    )


def normalize_events(events: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    for index, event in enumerate(events):
        item = normalize_record(event)
        item["_index"] = index
        if item.get("signature") and item.get("received_utc"):
            normalized.append(item)
    return normalized


def orient_events(
    events: Iterable[dict[str, Any]],
    metadata: dict[str, dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Canonicalize supported pairs so base is the non-quote token."""
    oriented: list[dict[str, Any]] = []
    stats = {"oriented": 0, "unchanged": 0, "skipped": 0, "missing_metadata": 0}
    for event in events:
        pool = event.get("pool")
        meta = metadata.get(pool) if pool else None
        if not meta:
            stats["missing_metadata"] += 1
            continue
        base_mint = meta.get("base_mint")
        quote_mint = meta.get("quote_mint")
        item = dict(event)
        item["native_event_type"] = event.get("event_type")
        item["native_base_mint"] = base_mint
        item["native_quote_mint"] = quote_mint
        item["native_base_amount"] = event.get("base_amount")
        item["native_quote_amount"] = event.get("quote_amount")
        # Fee amounts and bounded_quote_amount remain in the native event units.
        item["fee_mint"] = quote_mint
        if quote_mint in SUPPORTED_QUOTES and base_mint not in SUPPORTED_QUOTES:
            item["base_mint"] = base_mint
            item["quote_mint"] = quote_mint
            stats["unchanged"] += 1
        elif base_mint in SUPPORTED_QUOTES and quote_mint not in SUPPORTED_QUOTES:
            if item.get("event_type") in DIRECTIONAL_BUY_SELL:
                item["event_type"] = "sell" if item["event_type"] == "buy" else "buy"
            item["pool_base_reserves"] = event.get("pool_quote_reserves")
            item["pool_quote_reserves"] = event.get("pool_base_reserves")
            for base_key, quote_key in (("base_amount", "quote_amount"),
                                        ("user_base_token_reserves", "user_quote_token_reserves")):
                if base_key in event and quote_key in event:
                    item[base_key], item[quote_key] = event[quote_key], event[base_key]
            item["quote_mint"] = base_mint
            item["base_mint"] = quote_mint
            stats["oriented"] += 1
        else:
            stats["skipped"] += 1
            continue
        oriented.append(item)
    return oriented, stats


def warmup_end(events: list[dict[str, Any]], warmup_seconds: float) -> str:
    if not events:
        return ""
    first = _parse_time(events[0]["received_utc"])
    return (first + timedelta(seconds=warmup_seconds)).isoformat()


def select_wallets(
    events: Iterable[dict[str, Any]],
    warmup_end: str,
    min_buys: int,
) -> set[str]:
    cutoff = _parse_time(warmup_end)
    counts: dict[str, int] = defaultdict(int)
    for event in events:
        if event.get("tx_err") or event.get("event_type") != "buy" or not event.get("user"):
            continue
        if _parse_time(event["received_utc"]) > cutoff:
            continue
        counts[event["user"]] += 1
    return {user for user, count in counts.items() if count >= min_buys}


def build_pool_timeline(events: Iterable[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    timeline: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for event in events:
        if event.get("tx_err"):
            continue
        if event.get("event_type") not in DIRECTIONAL_BUY_SELL:
            continue
        pool = event.get("pool")
        if pool:
            timeline[pool].append(event)
    for items in timeline.values():
        items.sort(key=lambda item: (_parse_time(item["received_utc"]), item.get("_index", 0)))
    return dict(timeline)


def _price(event: dict[str, Any]) -> float | None:
    base = event.get("pool_base_reserves")
    quote = event.get("pool_quote_reserves")
    if not isinstance(base, int) or not isinstance(quote, int) or base <= 0 or quote <= 0:
        return None
    return quote / base


def forward_spot_return(
    events: list[dict[str, Any]],
    signal_index: int,
    horizon_seconds: float,
    min_slot_gap: int = 1,
) -> dict[str, Any] | None:
    """Enter at a later slot; exit at first pool observation after the horizon."""
    signal = events[signal_index]
    pool = signal.get("pool")
    if not pool:
        return None
    timeline = [event for event in events if event.get("pool") == pool and not event.get("tx_err")]
    # Use original order as the only ordering available; the sample has no tx_index.
    timeline.sort(key=lambda item: (_parse_time(item["received_utc"]), item.get("_index", 0)))
    try:
        signal_pos = next(i for i, item in enumerate(timeline) if item.get("_index") == signal.get("_index"))
    except StopIteration:
        return None
    signal_slot = signal.get("slot")
    entry = None
    for candidate in timeline[signal_pos + 1:]:
        candidate_slot = candidate.get("slot")
        if (
            isinstance(signal_slot, int)
            and isinstance(candidate_slot, int)
            and candidate_slot < signal_slot + min_slot_gap
        ):
            continue
        entry = candidate
        break
    if entry is None:
        return None
    entry_time = _parse_time(entry["received_utc"])
    entry_price = _price(entry)
    if entry_price is None:
        return None
    exit_event = None
    entry_pos = timeline.index(entry)
    for candidate in timeline[entry_pos + 1:]:
        if _parse_time(candidate["received_utc"]) >= entry_time + timedelta(seconds=horizon_seconds):
            exit_event = candidate
            break
    if exit_event is None:
        return None
    exit_price = _price(exit_event)
    if exit_price is None:
        return None
    return {
        "entry_index": entry.get("_index"),
        "exit_index": exit_event.get("_index"),
        "entry_time": entry["received_utc"],
        "exit_time": exit_event["received_utc"],
        "entry_price": entry_price,
        "exit_price": exit_price,
        "gross_return": exit_price / entry_price - 1.0,
    }


def dedupe_signals(signals: list[dict[str, Any]], cooldown_seconds: float) -> list[dict[str, Any]]:
    """Keep at most one signal per pool within the cooldown."""
    kept: list[dict[str, Any]] = []
    last_by_pool: dict[str, datetime] = {}
    for signal in sorted(signals, key=lambda item: _parse_time(item["received_utc"])):
        pool = signal.get("pool")
        timestamp = _parse_time(signal["received_utc"])
        if pool and pool in last_by_pool:
            if timestamp - last_by_pool[pool] < timedelta(seconds=cooldown_seconds):
                continue
        if pool:
            last_by_pool[pool] = timestamp
        kept.append(signal)
    return kept


def classify(
    events: list[dict[str, Any]],
    selected_wallets: set[str],
    warmup_end: str,
    accumulation_window: float,
    min_prior_buys: int,
) -> dict[str, list[dict[str, Any]]]:
    cutoff = _parse_time(warmup_end)
    window = timedelta(seconds=accumulation_window)
    history: dict[tuple[str, str], list[tuple[datetime, str]]] = defaultdict(list)
    classes: dict[str, list[dict[str, Any]]] = {"B0": [], "B1": [], "B1b": []}
    for event in events:
        if event.get("tx_err") or event.get("event_type") not in DIRECTIONAL_BUY_SELL:
            continue
        user = event.get("user")
        pool = event.get("pool")
        timestamp = _parse_time(event["received_utc"])
        if user and pool:
            history[(user, pool)].append((timestamp, event["event_type"]))
            history[(user, pool)] = [
                item for item in history[(user, pool)]
                if timestamp - item[0] <= window
            ]
        if timestamp <= cutoff or event.get("event_type") != "buy" or not user or not pool:
            continue
        classes["B0"].append(event)
        if user not in selected_wallets:
            continue
        classes["B1"].append(event)
        prior = history[(user, pool)][:-1]
        prior_buys = sum(1 for _, kind in prior if kind == "buy")
        prior_sells = sum(1 for _, kind in prior if kind == "sell")
        if prior_buys >= min_prior_buys and prior_sells == 0:
            classes["B1b"].append(event)
    return classes


def percentiles(values: list[float]) -> dict[str, float | None]:
    if not values:
        return {"p10": None, "median": None, "mean": None, "p90": None}
    ordered = sorted(values)
    def nearest(percent: float) -> float:
        position = (len(ordered) - 1) * percent
        lower = int(position)
        upper = min(lower + 1, len(ordered) - 1)
        fraction = position - lower
        return ordered[lower] * (1 - fraction) + ordered[upper] * fraction
    return {
        "p10": nearest(0.10),
        "median": statistics.median(ordered),
        "mean": statistics.fmean(ordered),
        "p90": nearest(0.90),
    }


def return_stats(values: list[float]) -> dict[str, Any]:
    if not values:
        return {
            "p10": None, "median": None, "mean": None, "p90": None,
            "trimmed_mean_1pct": None, "mean_excluding_top_1pct": None,
            "max": None, "min": None, "profit_factor": None, "main_driver": None,
        }
    ordered = sorted(values)
    drop = max(1, math.ceil(len(ordered) * 0.01))
    excluding_top = ordered[:-drop] if len(ordered) > drop else ordered[:-drop]
    trimmed = ordered[drop:-drop] if len(ordered) > 2 * drop else ordered
    positive = sum(value for value in ordered if value > 0)
    negative = sum(value for value in ordered if value < 0)
    stats = percentiles(ordered)
    stats.update({
        "trimmed_mean_1pct": statistics.fmean(trimmed) if trimmed else None,
        "mean_excluding_top_1pct": statistics.fmean(excluding_top) if excluding_top else None,
        "max": ordered[-1],
        "min": ordered[0],
        "profit_factor": positive / abs(negative) if negative else (float("inf") if positive else None),
        "main_driver": (
            "outlier"
            if excluding_top and stats["mean"] is not None
            and statistics.fmean(excluding_top) != 0
            and abs(stats["mean"]) > abs(statistics.fmean(excluding_top)) * 5
            else "distribution"
        ),
    })
    return stats


def _class_metrics(
    events: list[dict[str, Any]],
    signals: list[dict[str, Any]],
    horizon_seconds: float,
    fee_bps: float,
    min_slot_gap: int = 1,
    max_gross_return: float = 5.0,
) -> dict[str, Any]:
    gross: list[float] = []
    net: list[float] = []
    missing = 0
    outlier_excluded = 0
    for signal in signals:
        signal_index = signal["_index"]
        forward = forward_spot_return(events, signal_index, horizon_seconds, min_slot_gap)
        if forward is None:
            missing += 1
            continue
        gross_return = float(forward["gross_return"])
        if abs(gross_return) > max_gross_return:
            outlier_excluded += 1
            continue
        gross.append(gross_return)
        net.append(gross_return - fee_bps / 10_000)
    return {
        "signals": len(signals),
        "matched": len(net),
        "missing_forward": missing,
        "outlier_excluded": outlier_excluded,
        "unique_wallets": len({event.get("user") for event in signals if event.get("user")}),
        "unique_pools": len({event.get("pool") for event in signals if event.get("pool")}),
        "gross_return": return_stats(gross),
        "net_return": return_stats(net),
        "hit_rate": (sum(1 for value in net if value > 0) / len(net)) if net else None,
        "top5_contribution_sum": (
            sum(sorted(net, reverse=True)[:max(1, math.ceil(len(net) * 0.05))])
            if net else None
        ),
        "top5_multiple_of_total": (
            sum(sorted(net, reverse=True)[:max(1, math.ceil(len(net) * 0.05))]) / sum(net)
            if net and sum(net) > 0 else None
        ),
    }


def evaluate(
    events: list[dict[str, Any]],
    selected_wallets: set[str],
    warmup_seconds: float,
    horizon_seconds: float,
    fee_bps: float,
    accumulation_window: float = 15.0,
    min_prior_buys: int = 1,
    pool_metadata: dict[str, dict[str, Any]] | None = None,
    min_slot_gap: int = 1,
    max_gross_return: float = 5.0,
) -> dict[str, Any]:
    normalized = normalize_events(events)
    orientation = None
    if pool_metadata:
        normalized, orientation = orient_events(normalized, pool_metadata)
    cutoff = warmup_end(normalized, warmup_seconds)
    selected = selected_wallets & select_wallets(normalized, cutoff, min_buys=1)
    classes = classify(normalized, selected, cutoff, accumulation_window, min_prior_buys)
    end_time = max((_parse_time(item["received_utc"]) for item in normalized), default=None)
    filtered: dict[str, list[dict[str, Any]]] = {}
    selections: dict[str, dict[str, int]] = {}
    for name, signals in classes.items():
        raw_count = len(signals)
        if end_time is None:
            bounded = []
        else:
            bounded = [
                signal for signal in signals
                if _parse_time(signal["received_utc"]) + timedelta(seconds=horizon_seconds) <= end_time
            ]
        boundary_excluded = raw_count - len(bounded)
        deduped = dedupe_signals(bounded, horizon_seconds)
        selections[name] = {
            "raw_signals": raw_count,
            "boundary_excluded": boundary_excluded,
            "deduplicated": len(bounded) - len(deduped),
            "signals": len(deduped),
        }
        filtered[name] = deduped
    metrics = {
        name: _class_metrics(
            normalized, signals, horizon_seconds, fee_bps, min_slot_gap, max_gross_return
        )
        for name, signals in filtered.items()
    }
    for name, selection in selections.items():
        metrics[name].update(selection)
    return {
        "dry_run": True,
        "events_total": len(normalized),
        "warmup_end": cutoff,
        "warmup_seconds": warmup_seconds,
        "horizon_seconds": horizon_seconds,
        "fee_bps_round_trip": fee_bps,
        "fee_applied_once": True,
        "min_slot_gap": min_slot_gap,
        "max_gross_return": max_gross_return,
        "accumulation_window_seconds": accumulation_window,
        "min_prior_buys": min_prior_buys,
        "orientation": orientation,
        "selected_wallets": len(selected),
        "classes": metrics,
        "limitations": [
            "não é rentabilidade nem prova estatística: é validação do pipeline",
            "ordem de chegada não é ordem canônica intrasslot",
            "entrada usa a próxima observação da mesma pool; não simula impacto da nossa ordem",
            "saída usa o primeiro evento após o horizonte; posição truncada no fim é ausente",
            "B1 usa carteiras ativas no aquecimento, não desempenho comprovado; B1b usa acumulação mínima",
            "fee_bps é um custo redondo fixo opcional, não uma calibração de execução",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--warmup-seconds", type=float, default=30.0)
    parser.add_argument("--horizon-seconds", type=float, default=10.0)
    parser.add_argument("--fee-bps", type=float, default=0.0)
    parser.add_argument("--accumulation-window", type=float, default=15.0)
    parser.add_argument("--min-prior-buys", type=int, default=1)
    parser.add_argument("--pool-metadata", type=Path)
    parser.add_argument("--min-slot-gap", type=int, default=1)
    parser.add_argument("--max-gross-return", type=float, default=5.0)
    args = parser.parse_args(argv)
    pool_metadata = None
    if args.pool_metadata:
        raw_metadata = json.loads(args.pool_metadata.read_text())
        pool_metadata = raw_metadata.get("metadata", raw_metadata)
    events = load_events(args.events)
    normalized = normalize_events(events)
    cutoff = warmup_end(normalized, args.warmup_seconds)
    selected = select_wallets(normalized, cutoff, min_buys=2)
    result = evaluate(
        normalized,
        selected,
        warmup_seconds=args.warmup_seconds,
        horizon_seconds=args.horizon_seconds,
        fee_bps=args.fee_bps,
        accumulation_window=args.accumulation_window,
        min_prior_buys=args.min_prior_buys,
        pool_metadata=pool_metadata,
        min_slot_gap=args.min_slot_gap,
        max_gross_return=args.max_gross_return,
    )
    result["events_path"] = str(args.events)
    result["generated_utc"] = datetime.now(timezone.utc).isoformat()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({name: result["classes"][name] for name in ("B0", "B1", "B1b")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
