"""Read-only PumpSwap data-route probe for Maelstrom Phase 0."""

from __future__ import annotations

import argparse
import asyncio
import base64
import binascii
import gzip
import json
import os
import struct
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import requests
from websockets.legacy.client import connect as ws_connect

PROGRAM_ID = "pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA"
DEFAULT_RPC_URL = "https://api.mainnet-beta.solana.com"
DEFAULT_WS_URL = "wss://api.mainnet-beta.solana.com"
BUY_EVENT_DISCRIMINATOR = bytes([103, 244, 82, 31, 44, 245, 119, 119])
SELL_EVENT_DISCRIMINATOR = bytes([62, 47, 55, 10, 165, 3, 220, 42])
B58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_EVENTS_CATALOG = json.loads((Path(__file__).with_name("pump_amm_events.json")).read_text())
EVENT_DISCRIMINATORS = {
    bytes(values): name for name, values in _EVENTS_CATALOG.items()
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def b58encode(raw: bytes) -> str:
    value = int.from_bytes(raw, "big")
    encoded = ""
    while value:
        value, remainder = divmod(value, 58)
        encoded = B58_ALPHABET[remainder] + encoded
    padding = len(raw) - len(raw.lstrip(b"\x00"))
    return "1" * padding + (encoded or "")


def decode_pump_event_base64(value: str) -> dict[str, Any] | None:
    """Decode the first 352 bytes of PumpSwap Buy/Sell event bodies."""
    try:
        raw = base64.b64decode(value, validate=False)
    except (binascii.Error, ValueError):
        return None
    if len(raw) < 312:
        return None
    discriminator, body = raw[:8], raw[8:]
    if discriminator not in {BUY_EVENT_DISCRIMINATOR, SELL_EVENT_DISCRIMINATOR} or len(body) < 304:
        return None
    event_type = "buy" if discriminator == BUY_EVENT_DISCRIMINATOR else "sell"
    return {
        "event_type": event_type,
        "timestamp": struct.unpack_from("<q", body, 0)[0],
        "base_amount": struct.unpack_from("<Q", body, 8)[0],
        "bounded_quote_amount": struct.unpack_from("<Q", body, 16)[0],
        "user_base_token_reserves": struct.unpack_from("<Q", body, 24)[0],
        "user_quote_token_reserves": struct.unpack_from("<Q", body, 32)[0],
        "pool_base_reserves": struct.unpack_from("<Q", body, 40)[0],
        "pool_quote_reserves": struct.unpack_from("<Q", body, 48)[0],
        "quote_amount": struct.unpack_from("<Q", body, 56)[0],
        "lp_fee_basis_points": struct.unpack_from("<Q", body, 64)[0],
        "lp_fee": struct.unpack_from("<Q", body, 72)[0],
        "protocol_fee_basis_points": struct.unpack_from("<Q", body, 80)[0],
        "protocol_fee": struct.unpack_from("<Q", body, 88)[0],
        "quote_amount_with_fee": struct.unpack_from("<Q", body, 96)[0],
        "user_quote_amount": struct.unpack_from("<Q", body, 104)[0],
        "pool": b58encode(body[112:144]),
        "user": b58encode(body[144:176]),
        "user_base_token_account": b58encode(body[176:208]),
        "user_quote_token_account": b58encode(body[208:240]),
        "protocol_fee_recipient": b58encode(body[240:272]),
        "protocol_fee_recipient_token_account": b58encode(body[272:304]),
        "body_bytes": len(body),
    }


def account_keys(tx: dict[str, Any]) -> list[str]:
    """Return static and ALT-loaded account keys in instruction-index order."""
    message = (
        tx.get("transaction", {}).get("message")
        or tx.get("message")
        or {}
    )
    keys = [str(key) for key in message.get("accountKeys", [])]
    meta = tx.get("meta") or {}
    loaded = meta.get("loadedAddresses") or {}
    keys.extend(str(key) for key in loaded.get("writable", []))
    keys.extend(str(key) for key in loaded.get("readonly", []))
    return keys


def _instruction_groups(tx: dict[str, Any]) -> Iterable[dict[str, Any]]:
    message = (
        tx.get("transaction", {}).get("message")
        or tx.get("message")
        or {}
    )
    yield from message.get("instructions", [])
    meta = tx.get("meta") or {}
    for group in meta.get("innerInstructions", []) or []:
        yield from group.get("instructions", []) or []


def program_instruction_indices(tx: dict[str, Any], program_id: str) -> list[int]:
    keys = account_keys(tx)
    found: list[int] = []
    for instruction in _instruction_groups(tx):
        index = instruction.get("programIdIndex")
        if isinstance(index, int) and 0 <= index < len(keys) and keys[index] == program_id:
            found.append(index)
    return found


def find_program_signatures(block: dict[str, Any], program_id: str) -> set[str]:
    """Find transaction IDs (first signature) that invoke the program."""
    signatures: set[str] = set()
    for tx in block.get("transactions") or []:
        if not program_instruction_indices(tx, program_id):
            continue
        sigs = tx.get("transaction", {}).get("signatures") or []
        if sigs:
            signatures.add(str(sigs[0]))
    return signatures


def log_invokes_program(logs: Iterable[str], program_id: str) -> bool:
    """True only when the transaction logs show an actual program invocation."""
    prefix = f"Program {program_id} "
    return any(str(line).startswith(prefix) for line in logs or [])


def pump_program_data_logs(logs: Iterable[str], program_id: str) -> list[str]:
    """Return only Program data emitted while program_id is the innermost program."""
    stack: list[str] = []
    data: list[str] = []
    for raw_line in logs or []:
        line = str(raw_line)
        if line.startswith("Program ") and " invoke [" in line:
            parts = line.split()
            if len(parts) >= 3:
                stack.append(parts[1])
            continue
        if line.startswith("Program data:"):
            if stack and stack[-1] == program_id:
                data.append(line.split(":", 1)[1].strip())
            continue
        if line.startswith("Program ") and (line.endswith(" success") or " failed:" in line):
            parts = line.split()
            if len(parts) >= 2:
                if stack and stack[-1] == parts[1]:
                    stack.pop()
                elif parts[1] in stack:
                    del stack[len(stack) - 1 - stack[::-1].index(parts[1])]
    return data


def find_invoked_program_signature_sequence(block: dict[str, Any], program_id: str) -> list[str]:
    """Return executed invocations in transaction order, excluding skipped instructions."""
    signatures: list[str] = []
    for tx in block.get("transactions") or []:
        logs = (tx.get("meta") or {}).get("logMessages") or []
        if not log_invokes_program(logs, program_id):
            continue
        sigs = tx.get("transaction", {}).get("signatures") or []
        if sigs:
            signatures.append(str(sigs[0]))
    return signatures


def find_invoked_program_signatures(block: dict[str, Any], program_id: str) -> set[str]:
    return set(find_invoked_program_signature_sequence(block, program_id))


def compare_order(canonical: list[str], observed: list[str]) -> dict[str, Any]:
    canonical_positions = {signature: index for index, signature in enumerate(canonical)}
    common_observed = [signature for signature in observed if signature in canonical_positions]
    positions = [canonical_positions[signature] for signature in common_observed]
    inversions = 0
    for i, left in enumerate(positions):
        for right in positions[i + 1:]:
            if left > right:
                inversions += 1
    exact = canonical == observed
    first_mismatch = None
    if not exact:
        for index, (left, right) in enumerate(zip(canonical, observed)):
            if left != right:
                first_mismatch = index
                break
        if first_mismatch is None:
            first_mismatch = min(len(canonical), len(observed))
    return {
        "exact": exact,
        "common": len(common_observed),
        "inversions": inversions,
        "first_mismatch_index": first_mismatch,
    }


def compare_signatures(canonical: set[str], observed: set[str]) -> dict[str, Any]:
    matched = len(canonical & observed)
    return {
        "canonical_count": len(canonical),
        "observed_count": len(observed),
        "matched": matched,
        "missing": sorted(canonical - observed),
        "extra": sorted(observed - canonical),
    }


def choose_evenly(values: list[Any], limit: int) -> list[Any]:
    if limit <= 0 or not values:
        return []
    if limit >= len(values):
        return list(values)
    if limit == 1:
        return [values[(len(values) - 1) // 2]]
    return [values[round(i * (len(values) - 1) / (limit - 1))] for i in range(limit)]


def summarize_transaction(tx: dict[str, Any] | None, program_id: str) -> dict[str, Any]:
    if tx is None:
        return {"null": True}
    meta = tx.get("meta") or {}
    keys = account_keys(tx)
    inner_groups = meta.get("innerInstructions") or []
    return {
        "null": False,
        "signature": ((tx.get("transaction") or {}).get("signatures") or [None])[0],
        "slot": tx.get("slot"),
        "block_time": tx.get("blockTime"),
        "version": tx.get("version"),
        "err": meta.get("err"),
        "fee": meta.get("fee"),
        "compute_units_consumed": meta.get("computeUnitsConsumed"),
        "account_key_count": len(keys),
        "loaded_writable_count": len((meta.get("loadedAddresses") or {}).get("writable", [])),
        "loaded_readonly_count": len((meta.get("loadedAddresses") or {}).get("readonly", [])),
        "program_instruction_count": len(program_instruction_indices(tx, program_id)),
        "inner_instruction_groups": len(inner_groups),
        "pre_balance_count": len(meta.get("preBalances") or []),
        "post_balance_count": len(meta.get("postBalances") or []),
        "pre_token_balance_count": len(meta.get("preTokenBalances") or []),
        "post_token_balance_count": len(meta.get("postTokenBalances") or []),
    }


class GzipJsonlSink:
    def __init__(self, path: Path, max_records: int) -> None:
        self.path = path
        self.max_records = max_records
        self.records = 0
        self.error: str | None = None
        self.truncated = False
        path.parent.mkdir(parents=True, exist_ok=True)
        self._fh = gzip.open(path, "wt", encoding="utf-8", compresslevel=6)

    def write(self, record: dict[str, Any]) -> None:
        if self.records >= self.max_records:
            self.truncated = True
            return
        try:
            self._fh.write(json.dumps(record, separators=(",", ":"), ensure_ascii=False) + "\n")
            self.records += 1
        except Exception as exc:
            self.error = f"{type(exc).__name__}: {exc}"

    def close(self) -> dict[str, Any]:
        try:
            self._fh.close()
        except Exception as exc:
            self.error = f"{type(exc).__name__}: {exc}"
        return {
            "path": str(self.path),
            "records": self.records,
            "truncated": self.truncated,
            "compressed_bytes": os.path.getsize(self.path) if self.path.exists() else 0,
            "error": self.error,
        }


def event_record(
    decoded: dict[str, Any],
    *,
    signature: str,
    slot: Any,
    received_utc: str,
    err: bool,
) -> dict[str, Any]:
    return {
        "signature": signature,
        "slot": slot,
        "received_utc": received_utc,
        "tx_err": err,
        **decoded,
    }


class HttpRpc:
    def __init__(self, url: str) -> None:
        self.url = url
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "maelstrom-p0-probe/0.1"
        self.calls = 0
        self.errors: Counter[str] = Counter()
        self.response_bytes = 0

    def call(
        self,
        method: str,
        params: list[Any],
        *,
        retries: int = 0,
        timeout: float = 30.0,
    ) -> tuple[Any, dict[str, Any]]:
        payload = {"jsonrpc": "2.0", "id": self.calls + 1, "method": method, "params": params}
        last_error: Any = None
        for attempt in range(retries + 1):
            self.calls += 1
            started = time.monotonic()
            try:
                response = self.session.post(self.url, json=payload, timeout=timeout)
                elapsed_ms = (time.monotonic() - started) * 1000
                self.response_bytes += len(response.content)
                if response.status_code != 200:
                    last_error = f"HTTP {response.status_code}: {response.text[:300]}"
                    self.errors[method] += 1
                else:
                    body = response.json()
                    if "error" in body:
                        last_error = body["error"]
                        self.errors[method] += 1
                    else:
                        return body.get("result"), {
                            "method": method,
                            "attempt": attempt + 1,
                            "elapsed_ms": round(elapsed_ms, 3),
                            "response_bytes": len(response.content),
                        }
            except Exception as exc:  # network, JSON, timeout
                last_error = f"{type(exc).__name__}: {exc}"
                self.errors[method] += 1
            if attempt < retries:
                time.sleep(0.25 * (attempt + 1))
        return None, {"method": method, "error": last_error, "attempts": retries + 1}


async def rpc_subscription_probe(
    ws_url: str,
    method: str,
    params: list[Any],
    duration: float,
) -> dict[str, Any]:
    started = time.monotonic()
    result: dict[str, Any] = {
        "method": method,
        "supported": False,
        "connected": False,
        "responses": 0,
        "errors": [],
    }
    try:
        async with ws_connect(
            ws_url,
            open_timeout=15,
            close_timeout=5,
            ping_interval=20,
            ping_timeout=20,
            max_size=2**26,
        ) as ws:
            result["connected"] = True
            await ws.send(json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}))
            deadline = time.monotonic() + duration
            while time.monotonic() < deadline:
                remaining = max(0.1, deadline - time.monotonic())
                try:
                    raw = await asyncio.wait_for(ws.recv(), timeout=remaining)
                except asyncio.TimeoutError:
                    break
                message = json.loads(raw)
                if "error" in message:
                    result["errors"].append(message["error"])
                    break
                if message.get("id") == 1 and "result" in message:
                    result["subscription_id"] = message["result"]
                    result["supported"] = True
                    continue
                if message.get("method") in {"blockNotification", "logsNotification"}:
                    result["responses"] += 1
                    if result["responses"] >= 2:
                        break
    except Exception as exc:
        result["errors"].append(f"{type(exc).__name__}: {exc}")
    result["elapsed_ms"] = round((time.monotonic() - started) * 1000, 3)
    return result


async def observe_logs(
    ws_url: str,
    program_id: str,
    duration: float,
    event_sink: GzipJsonlSink | None = None,
) -> dict[str, Any]:
    started_wall = utc_now()
    started_mono = time.monotonic()
    result: dict[str, Any] = {
        "started_utc": started_wall,
        "duration_requested_seconds": duration,
        "connected": False,
        "subscribe_latency_ms": None,
        "notifications": 0,
        "unique_mention_signatures": 0,
        "pump_invoked_notifications": 0,
        "pump_invoked_unique_signatures": 0,
        "nonpump_mentions": 0,
        "notification_bytes": 0,
        "log_lines": 0,
        "pump_log_lines": 0,
        "pump_log_bytes": 0,
        "nonpump_log_bytes": 0,
        "error_notifications": 0,
        "pump_error_notifications": 0,
        "events": [],
        "errors": [],
    }
    seen_mentions: set[str] = set()
    seen_pump: set[str] = set()
    event_counts: Counter[str] = Counter()
    event_pools: set[str] = set()
    event_users: set[str] = set()
    event_samples: list[dict[str, Any]] = []
    event_tx_with = 0
    event_tx_without = 0
    event_unknown_data = 0
    event_base_total = 0
    event_quote_total = 0
    event_json_bytes_total = 0
    event_min_json_bytes_total = 0
    other_pump_event_counts: Counter[str] = Counter()
    other_pump_event_samples: dict[str, list[str]] = {}
    pump_decode_errors = 0
    nonpump_program_data = 0
    observation_started: float | None = None
    observation_stopped: float | None = None
    last_delivery: float | None = None
    max_delivery_silence = 0.0
    deadline = started_mono + duration
    try:
        async with ws_connect(
            ws_url,
            open_timeout=15,
            close_timeout=5,
            ping_interval=20,
            ping_timeout=20,
            max_size=2**26,
        ) as ws:
            result["connected"] = True
            sub_started = time.monotonic()
            await ws.send(
                json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "logsSubscribe",
                        "params": [{"mentions": [program_id]}, {"commitment": "confirmed"}],
                    }
                )
            )
            while time.monotonic() < deadline:
                remaining = max(0.1, deadline - time.monotonic())
                try:
                    raw = await asyncio.wait_for(ws.recv(), timeout=remaining)
                except asyncio.TimeoutError:
                    observation_stopped = time.monotonic()
                    break
                except Exception:
                    observation_stopped = time.monotonic()
                    raise
                received_mono_ns = time.monotonic_ns()
                received_utc = utc_now()
                result["notification_bytes"] += len(raw)
                message = json.loads(raw)
                if message.get("id") == 1:
                    if "error" in message:
                        result["errors"].append(message["error"])
                        break
                    result["subscription_id"] = message.get("result")
                    result["subscribe_latency_ms"] = round((time.monotonic() - sub_started) * 1000, 3)
                    observation_started = time.monotonic()
                    last_delivery = observation_started
                    continue
                if message.get("method") != "logsNotification":
                    continue
                delivered = time.monotonic()
                if last_delivery is not None:
                    max_delivery_silence = max(max_delivery_silence, delivered - last_delivery)
                last_delivery = delivered
                params = message.get("params") or {}
                value = (params.get("result") or {}).get("value") or {}
                context = (params.get("result") or {}).get("context") or {}
                signature = value.get("signature")
                if not signature:
                    continue
                result["notifications"] += 1
                logs = value.get("logs") or []
                result["log_lines"] += len(logs)
                log_bytes = sum(len(str(line).encode("utf-8")) for line in logs)
                if value.get("err") is not None:
                    result["error_notifications"] += 1
                seen_mentions.add(signature)
                if not log_invokes_program(logs, program_id):
                    result["nonpump_mentions"] += 1
                    result["nonpump_log_bytes"] += log_bytes
                    continue
                result["pump_invoked_notifications"] += 1
                result["pump_log_lines"] += len(logs)
                result["pump_log_bytes"] += log_bytes
                if signature in seen_pump:
                    continue
                seen_pump.add(signature)
                is_error = value.get("err") is not None
                if is_error:
                    result["pump_error_notifications"] += 1
                decoded_events: list[dict[str, Any]] = []
                for raw_value in pump_program_data_logs(logs, program_id):
                    decoded = decode_pump_event_base64(raw_value)
                    if decoded is None:
                        event_unknown_data += 1
                        try:
                            raw_bytes = base64.b64decode(raw_value, validate=False)
                            discriminator = raw_bytes[:8] if len(raw_bytes) >= 8 else b""
                        except (binascii.Error, ValueError):
                            discriminator = b""
                        if discriminator in {BUY_EVENT_DISCRIMINATOR, SELL_EVENT_DISCRIMINATOR}:
                            pump_decode_errors += 1
                            continue
                        event_name = EVENT_DISCRIMINATORS.get(discriminator)
                        if event_name is None:
                            nonpump_program_data += 1
                            continue
                        other_pump_event_counts[event_name] += 1
                        samples = other_pump_event_samples.setdefault(event_name, [])
                        if len(samples) < 3:
                            samples.append(raw_value[:1400])
                        if event_sink is not None:
                            event_sink.write(
                                {
                                    "signature": signature,
                                    "slot": context.get("slot"),
                                    "received_utc": received_utc,
                                    "tx_err": is_error,
                                    "event_type": event_name,
                                    "raw_program_data_b64": raw_value,
                                }
                            )
                        continue
                    decoded_events.append(decoded)
                if decoded_events:
                    event_tx_with += 1
                    for decoded in decoded_events:
                        event_counts[decoded["event_type"]] += 1
                        event_pools.add(decoded["pool"])
                        event_users.add(decoded["user"])
                        event_base_total += decoded["base_amount"]
                        event_quote_total += decoded["quote_amount"]
                        event_json_bytes_total += len(
                            json.dumps(decoded, separators=(",", ":"), sort_keys=True).encode("utf-8")
                        )
                        minimal_record = {
                            "signature": signature,
                            "slot": context.get("slot"),
                            **decoded,
                        }
                        event_min_json_bytes_total += len(
                            json.dumps(minimal_record, separators=(",", ":"), sort_keys=True).encode("utf-8")
                        )
                        if event_sink is not None:
                            event_sink.write(
                                event_record(
                                    decoded,
                                    signature=signature,
                                    slot=context.get("slot"),
                                    received_utc=received_utc,
                                    err=is_error,
                                )
                            )
                        if len(event_samples) < 5:
                            event_samples.append(
                                {
                                    "signature": signature,
                                    "slot": context.get("slot"),
                                    "event_type": decoded["event_type"],
                                    "base_amount": decoded["base_amount"],
                                    "quote_amount": decoded["quote_amount"],
                                    "pool": decoded["pool"],
                                    "user": decoded["user"],
                                    "body_bytes": decoded["body_bytes"],
                                }
                            )
                else:
                    event_tx_without += 1
                result["events"].append(
                    {
                        "signature": signature,
                        "slot": context.get("slot"),
                        "received_utc": received_utc,
                        "received_mono_ns": received_mono_ns,
                        "err": is_error,
                        "log_lines": len(logs),
                        "decoded_events": len(decoded_events),
                    }
                )
            observation_stopped = time.monotonic()
    except Exception as exc:
        result["errors"].append(f"{type(exc).__name__}: {exc}")
    finally:
        if observation_started is not None and observation_stopped is None:
            observation_stopped = time.monotonic()
        result["finished_utc"] = utc_now()
        result["elapsed_seconds"] = round(time.monotonic() - started_mono, 3)
    result["unique_mention_signatures"] = len(seen_mentions)
    result["subscription_started_mono_ns"] = int(observation_started * 1e9) if observation_started is not None else None
    result["observation_stopped_mono_ns"] = int(observation_stopped * 1e9) if observation_stopped is not None else None
    if last_delivery is not None and observation_stopped is not None:
        max_delivery_silence = max(max_delivery_silence, observation_stopped - last_delivery)
    result["max_delivery_silence_seconds"] = round(max_delivery_silence, 6)
    result["pump_invoked_unique_signatures"] = len(result["events"])
    result["observed_slot_min"] = min((e["slot"] for e in result["events"] if isinstance(e.get("slot"), int)), default=None)
    result["observed_slot_max"] = max((e["slot"] for e in result["events"] if isinstance(e.get("slot"), int)), default=None)
    result["observation_elapsed_seconds"] = round(
        (observation_stopped - observation_started)
        if observation_started is not None and observation_stopped is not None
        else 0.0,
        3,
    )
    result["pump_events_per_second"] = round(
        len(result["events"]) / max(result["observation_elapsed_seconds"], 1e-9), 3
    )
    result["mention_notifications_per_second"] = round(
        result["notifications"] / max(result["observation_elapsed_seconds"], 1e-9), 3
    )
    result["pump_log_bytes_per_second"] = round(
        result["pump_log_bytes"] / max(result["observation_elapsed_seconds"], 1e-9), 3
    )
    result["notification_bytes_per_second"] = round(
        result["notification_bytes"] / max(result["observation_elapsed_seconds"], 1e-9), 3
    )
    result["event_stats"] = {
        "transactions_with_decoded_buy_or_sell": event_tx_with,
        "transactions_without_decoded_buy_or_sell": event_tx_without,
        "decoded_event_count": sum(event_counts.values()),
        "decoded_by_type": dict(event_counts),
        "other_pump_program_data_lines": event_unknown_data,
        "other_pump_event_counts": dict(other_pump_event_counts),
        "other_pump_event_samples": other_pump_event_samples,
        "pump_event_decode_errors": pump_decode_errors,
        "nonpump_program_data_lines": nonpump_program_data,
        "unique_pools": len(event_pools),
        "unique_users": len(event_users),
        "sum_base_amount_raw": event_base_total,
        "sum_quote_amount_raw": event_quote_total,
        "event_json_bytes_total": event_json_bytes_total,
        "minimal_event_json_bytes_total": event_min_json_bytes_total,
        "full_event_json_bytes_per_day": round(
            event_json_bytes_total / max(result["observation_elapsed_seconds"], 1e-9) * 86400, 3
        ) if "observation_elapsed_seconds" in result else None,
        "samples": event_samples,
    }
    return result


def enrich_sample(
    rpc: HttpRpc,
    signature_slots: dict[str, Any],
    sample_size: int,
    rps: float,
) -> dict[str, Any]:
    signatures = list(signature_slots)
    sample = choose_evenly(signatures, sample_size)
    summaries: list[dict[str, Any]] = []
    interval = 1.0 / rps if rps > 0 else 0.0
    for signature in sample:
        started = time.monotonic()
        result, call_meta = rpc.call(
            "getTransaction",
            [
                signature,
                {
                    "encoding": "json",
                    "commitment": "confirmed",
                    "maxSupportedTransactionVersion": 1,
                },
            ],
            retries=2,
            timeout=20,
        )
        if interval:
            time.sleep(max(0.0, interval - (time.monotonic() - started)))
        if result is None:
            summary = {"signature": signature, "null": True, "rpc": call_meta}
        else:
            summary = summarize_transaction(result, PROGRAM_ID)
            summary["rpc"] = call_meta
        summaries.append(summary)
    success = [s for s in summaries if not s.get("null")]
    return {
        "sampled": len(sample),
        "success": len(success),
        "null_or_error": len(sample) - len(success),
        "newly_observed_slots": len({s.get("slot") for s in success}),
        "samples": summaries,
    }


def coverage_sample(
    rpc: HttpRpc,
    events: list[dict[str, Any]],
    max_samples: int,
    finality_wait: float,
) -> dict[str, Any]:
    observed_by_slot: dict[int, set[str]] = {}
    observed_order_by_slot: dict[int, list[str]] = {}
    for event in events:
        slot = event.get("slot")
        if isinstance(slot, int):
            observed_by_slot.setdefault(slot, set()).add(event["signature"])
            observed_order_by_slot.setdefault(slot, []).append(event["signature"])
    all_slots = sorted(observed_by_slot)
    edge_slots = all_slots[:1] + all_slots[-1:] if len(all_slots) > 1 else []
    interior = [slot for slot in all_slots if slot not in set(edge_slots)]
    slots = choose_evenly(interior, max_samples)
    result: dict[str, Any] = {
        "requested_slots": slots,
        "excluded_edge_slots": edge_slots,
        "samples": [],
        "rpc": {"calls": 0, "errors": 0, "response_bytes": 0},
    }
    if not slots:
        return result
    wait_started = time.monotonic()
    finalized = None
    while time.monotonic() - wait_started < finality_wait:
        finalized, _ = rpc.call("getSlot", [{"commitment": "finalized"}], retries=1, timeout=10)
        if isinstance(finalized, int) and finalized >= max(slots):
            break
        time.sleep(2)
    result["finalized_slot_at_fetch"] = finalized
    for slot in slots:
        block, meta = rpc.call(
            "getBlock",
            [
                slot,
                {
                    "encoding": "json",
                    "commitment": "finalized",
                    "transactionDetails": "full",
                    "maxSupportedTransactionVersion": 1,
                    "rewards": False,
                },
            ],
            retries=1,
            timeout=45,
        )
        result["rpc"]["calls"] += 1
        result["rpc"]["response_bytes"] += meta.get("response_bytes", 0)
        if block is None:
            result["rpc"]["errors"] += 1
            result["samples"].append({"slot": slot, "error": meta.get("error", "null block")})
            continue
        canonical_order = find_invoked_program_signature_sequence(block, PROGRAM_ID)
        canonical = set(canonical_order)
        comparison = compare_signatures(canonical, observed_by_slot.get(slot, set()))
        comparison["slot"] = slot
        comparison["order"] = compare_order(canonical_order, observed_order_by_slot.get(slot, []))
        comparison["block_transaction_count"] = len(block.get("transactions") or [])
        comparison["block_height"] = block.get("blockHeight")
        result["samples"].append(comparison)
    return result


def write_result(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


async def run(args: argparse.Namespace) -> dict[str, Any]:
    rpc = HttpRpc(args.rpc_url)
    result: dict[str, Any] = {
        "probe": "maelstrom-p0-pumpswap",
        "version": 1,
        "started_utc": utc_now(),
        "program_id": PROGRAM_ID,
        "rpc_url": args.rpc_url,
        "ws_url": args.ws_url,
        "read_only": True,
        "capital_at_risk": 0,
        "rpc_health": {},
        "block_subscribe_probe": None,
        "logs_subscription": None,
        "enrichment": None,
        "block_coverage": None,
        "limits": [],
    }
    for method, params in [
        ("getHealth", []),
        ("getVersion", []),
        ("getSlot", [{"commitment": "confirmed"}]),
    ]:
        value, meta = rpc.call(method, params, retries=1, timeout=15)
        result["rpc_health"][method] = {"result": value, **meta}

    if not args.skip_block_subscribe_probe:
        result["block_subscribe_probe"] = await rpc_subscription_probe(
            args.ws_url,
            "blockSubscribe",
            [
                {"mentionsAccountOrProgram": PROGRAM_ID},
                {
                    "commitment": "confirmed",
                    "encoding": "json",
                    "transactionDetails": "signatures",
                    "maxSupportedTransactionVersion": 1,
                    "showRewards": False,
                },
            ],
            min(5.0, max(1.0, args.duration / 10)),
        )

    event_sink = None
    event_output = None
    if args.events_gzip_out:
        event_sink = GzipJsonlSink(args.events_gzip_out, args.max_events)
    try:
        logs = await observe_logs(args.ws_url, PROGRAM_ID, args.duration, event_sink)
    finally:
        if event_sink is not None:
            event_output = event_sink.close()
    result["logs_subscription"] = logs
    result["event_output"] = event_output
    if logs["errors"]:
        result["limits"].append("logsSubscribe retornou erro; cobertura não pode ser concluída.")
    if not logs["events"]:
        result["limits"].append("nenhuma assinatura PumpSwap observada na janela.")

    result["enrichment"] = enrich_sample(
        rpc,
        {event["signature"]: event for event in logs["events"]},
        args.enrich_sample,
        args.rpc_rps,
    )

    if not args.skip_block_coverage:
        result["block_coverage"] = coverage_sample(
            rpc,
            logs["events"],
            args.block_samples,
            args.finality_wait,
        )

    if args.omit_events:
        result["logs_subscription"]["events"] = []
        result["logs_subscription"]["event_count_before_omission"] = logs["pump_invoked_unique_signatures"]

    result["http_rpc"] = {
        "calls": rpc.calls,
        "errors_downstream": dict(rpc.errors),
        "response_bytes": rpc.response_bytes,
    }
    result["finished_utc"] = utc_now()
    result["limitations"] = [
        "uma janela curta não prova cobertura contínua nem disponibilidade 24/7",
        "RPC público não representa os limites de todos os provedores gratuitos",
        "assinatura/taxa/cobertura medidos não demonstram rentabilidade",
        "mentions do logsSubscribe inclui transações que referenciam o programa sem invocá-lo; os eventos Pump são filtrados pelos logs",
        "slots de borda da janela são excluídos da conferência porque a assinatura pode começar ou terminar no meio do slot",
        "nenhum estado de pool foi reconstruído ou adaptador PumpSwap foi validado nesta sonda",
    ]
    return result


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration", type=float, default=60.0, help="janela de logs em segundos")
    parser.add_argument("--enrich-sample", type=int, default=20, help="transações para getTransaction")
    parser.add_argument("--block-samples", type=int, default=3, help="slots para conferir getBlock")
    parser.add_argument("--rpc-rps", type=float, default=5.0, help="limite conservador de chamadas HTTP/s")
    parser.add_argument("--finality-wait", type=float, default=30.0, help="espera máxima por finalização")
    parser.add_argument("--events-gzip-out", type=Path, help="grava eventos Buy/Sell decodificados em JSONL gzip")
    parser.add_argument("--max-events", type=int, default=100_000, help="teto de registros no arquivo de eventos")
    parser.add_argument("--omit-events", action="store_true", help="não inclui a lista completa de assinaturas no JSON de resultado")
    parser.add_argument("--rpc-url", default=DEFAULT_RPC_URL)
    parser.add_argument("--ws-url", default=DEFAULT_WS_URL)
    parser.add_argument("--skip-block-subscribe-probe", action="store_true")
    parser.add_argument("--skip-block-coverage", action="store_true")
    parser.add_argument("--out", type=Path, required=True)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    result = asyncio.run(run(args))
    write_result(args.out, result)
    print(json.dumps({
        "out": str(args.out),
        "logs_connected": result["logs_subscription"]["connected"] if result["logs_subscription"] else False,
        "pump_invoked_unique_signatures": result["logs_subscription"]["pump_invoked_unique_signatures"] if result["logs_subscription"] else 0,
        "notifications": result["logs_subscription"]["notifications"] if result["logs_subscription"] else 0,
        "pump_invoked_notifications": result["logs_subscription"]["pump_invoked_notifications"] if result["logs_subscription"] else 0,
        "block_subscribe_supported": (result["block_subscribe_probe"] or {}).get("supported"),
        "enrichment_success": (result["enrichment"] or {}).get("success"),
        "coverage_samples": len((result["block_coverage"] or {}).get("samples", [])),
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
