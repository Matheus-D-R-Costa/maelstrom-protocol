"""Read-only long-window PumpSwap event collector with controlled reconnects."""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from tools.p0_pumpswap.probe import (
    DEFAULT_WS_URL,
    PROGRAM_ID,
    GzipJsonlSink,
    observe_logs,
    write_result,
)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def merge_stats(segments: list[dict[str, Any]]) -> dict[str, Any]:
    types: Counter[str] = Counter()
    other: Counter[str] = Counter()
    errors: Counter[str] = Counter()
    for segment in segments:
        stats = segment.get("event_stats") or {}
        types.update(stats.get("decoded_by_type") or {})
        other.update(stats.get("other_pump_event_counts") or {})
        for error in segment.get("errors") or []:
            errors[str(error)] += 1
    return {
        "decoded_by_type": dict(types),
        "other_pump_event_counts": dict(other),
        "errors": dict(errors),
        "decoded_event_count": sum(types.values()),
    }


def connection_gaps(start: float, end: float, intervals: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Complement of acknowledged subscription intervals within a fixed window."""
    if not math.isfinite(start) or not math.isfinite(end) or end < start:
        raise ValueError("janela monotônica inválida")
    cursor = start
    gaps = []
    for left, right in sorted(intervals):
        if not all(math.isfinite(x) for x in (left, right)) or right < left:
            raise ValueError("intervalo de assinatura inválido")
        left, right = max(start, left), min(end, right)
        if right <= cursor or left >= end:
            continue
        if left > cursor:
            gaps.append((cursor, left))
        cursor = max(cursor, right)
    if cursor < end:
        gaps.append((cursor, end))
    return gaps


async def collect(
    ws_url: str,
    duration: float,
    event_sink: GzipJsonlSink,
    reconnect_delay: float = 2.0,
) -> dict[str, Any]:
    started_wall = utc_now_iso()
    started = time.monotonic()
    deadline = started + duration
    segments: list[dict[str, Any]] = []
    intervals = []
    while time.monotonic() < deadline and len(segments) < 10:
        remaining = max(0.1, deadline - time.monotonic())
        result = await observe_logs(ws_url, PROGRAM_ID, remaining, event_sink)
        result["requested_seconds"] = round(remaining, 3)
        lo, hi = result.get("subscription_started_mono_ns"), result.get("observation_stopped_mono_ns")
        if lo is not None and hi is not None:
            intervals.append((lo / 1e9, hi / 1e9))
        result.pop("events", None)
        segments.append(result)
        if time.monotonic() < deadline:
            await asyncio.sleep(min(reconnect_delay * 2 ** min(len(segments) - 1, 4),
                                    30.0, max(0.0, deadline - time.monotonic())))
    gaps = connection_gaps(started, deadline, intervals)
    total_gap = sum(right - left for left, right in gaps)
    total_observed = sum(float(s.get("observation_elapsed_seconds") or 0.0) for s in segments)
    observed_slots = [value for s in segments for key in ("observed_slot_min", "observed_slot_max")
                      if isinstance(value := s.get(key), int)]
    return {
        "probe": "maelstrom-long-window",
        "version": 2,
        "gap_measurement": "subscription_interval_complement_v2",
        "coverage_verified": False,
        "limitations": ["disponibilidade da assinatura não comprova cobertura de eventos on-chain",
                        "silêncio de entrega é suspeita de falha ou inatividade, não prova de perdas"],
        "started_utc": started_wall,
        "finished_utc": utc_now_iso(),
        "duration_requested_seconds": duration,
        "reconnect_delay_seconds": reconnect_delay,
        "connected_segments": len(intervals),
        "attempts": len(segments),
        "total_gap_seconds": round(total_gap, 3),
        "gap_fraction": round(total_gap / max(duration, 1e-9), 6),
        "max_gap_seconds": round(max((right - left for left, right in gaps), default=0.0), 6),
        "gap_intervals": [{"start_offset_seconds": left - started,
                           "end_offset_seconds": right - started} for left, right in gaps],
        "max_delivery_silence_seconds": max((s.get("max_delivery_silence_seconds", 0) for s in segments), default=0),
        "observation_elapsed_seconds": round(total_observed, 3),
        "observed_slot_min": min(observed_slots) if observed_slots else None,
        "observed_slot_max": max(observed_slots) if observed_slots else None,
        "segments": [
            {
                key: segment.get(key)
                for key in (
                    "started_utc", "finished_utc", "requested_seconds", "elapsed_seconds",
                    "observation_elapsed_seconds", "connected", "subscribe_latency_ms",
                    "notifications", "pump_invoked_notifications", "error_notifications",
                    "subscription_started_mono_ns", "observation_stopped_mono_ns",
                    "observed_slot_min", "observed_slot_max", "max_delivery_silence_seconds", "errors",
                )
            }
            for segment in segments
        ],
        "event_stats": merge_stats(segments),
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration", type=float, default=900.0)
    parser.add_argument("--events-gzip-out", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-events", type=int, default=2_000_000)
    parser.add_argument("--reconnect-delay", type=float, default=2.0)
    parser.add_argument("--ws-url", default=DEFAULT_WS_URL)
    return parser.parse_args(argv)


async def run(args: argparse.Namespace) -> dict[str, Any]:
    if not math.isfinite(args.duration) or args.duration <= 0 or not math.isfinite(args.reconnect_delay) or args.reconnect_delay < 0:
        raise ValueError("duração positiva e backoff não negativo são obrigatórios")
    if args.max_events <= 0:
        raise ValueError("max-events deve ser positivo")
    if args.events_gzip_out.exists() or args.out.exists():
        raise FileExistsError("não sobrescrever coleta existente")
    sink = GzipJsonlSink(args.events_gzip_out, args.max_events)
    try:
        result = await collect(args.ws_url, args.duration, sink, args.reconnect_delay)
    finally:
        output = sink.close()
    result["event_output"] = output
    result["code_sha256"] = {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                             for name in ("probe.py", "long_probe.py", "accumulation_campaign.py")}
    return result


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    result = asyncio.run(run(args))
    from tools.p0_pumpswap.accumulation_campaign import technical_gate
    valid, reason = technical_gate(result)
    result.update(local_collection_valid=valid, invalid_reason=reason)
    write_result(args.out, result)
    print(json.dumps({
        "duration_requested_seconds": result["duration_requested_seconds"],
        "connected_segments": result["connected_segments"],
        "attempts": result["attempts"],
        "total_gap_seconds": result["total_gap_seconds"],
        "gap_fraction": result["gap_fraction"],
        "max_gap_seconds": result["max_gap_seconds"],
        "event_output": result["event_output"],
        "decoded_by_type": result["event_stats"]["decoded_by_type"],
    }, indent=2))
    return 0 if valid else 2


if __name__ == "__main__":
    sys.exit(main())
