"""Offline PumpSwap event adapter and state reconstruction for Maelstrom P0-A."""

from __future__ import annotations

import argparse
import base64
import binascii
import gzip
import json
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

from tools.p0_pumpswap.probe import (
    EVENT_DISCRIMINATORS,
    b58encode,
    decode_pump_event_base64,
)

CREATE_POOL = "CreatePoolEvent"
DEPOSIT = "DepositEvent"
WITHDRAW = "WithdrawEvent"
DECODED_RAW = {CREATE_POOL, DEPOSIT, WITHDRAW}
DIRECTIONAL = {"buy", "sell", "deposit", "withdraw"}


def _u64(body: bytes, offset: int) -> int:
    return struct.unpack_from("<Q", body, offset)[0]


def _i64(body: bytes, offset: int) -> int:
    return struct.unpack_from("<q", body, offset)[0]


def _pubkey(body: bytes, offset: int) -> str:
    return b58encode(body[offset:offset + 32])


def decode_create_pool(body: bytes) -> dict[str, Any]:
    if len(body) < 325:
        raise ValueError(f"CreatePoolEvent curto: {len(body)} bytes")
    return {
        "event_type": "create_pool",
        "timestamp": _i64(body, 0),
        "index": struct.unpack_from("<H", body, 8)[0],
        "creator": _pubkey(body, 10),
        "base_mint": _pubkey(body, 42),
        "quote_mint": _pubkey(body, 74),
        "base_mint_decimals": body[106],
        "quote_mint_decimals": body[107],
        "base_amount": _u64(body, 108),
        "quote_amount": _u64(body, 116),
        "pool_base_reserves": _u64(body, 124),
        "pool_quote_reserves": _u64(body, 132),
        "minimum_liquidity": _u64(body, 140),
        "initial_liquidity": _u64(body, 148),
        "lp_amount": _u64(body, 156),
        "pool_bump": body[164],
        "pool": _pubkey(body, 165),
        "lp_mint": _pubkey(body, 197),
        "user_base_token_account": _pubkey(body, 229),
        "user_quote_token_account": _pubkey(body, 261),
        "coin_creator": _pubkey(body, 293),
        "body_bytes": len(body),
    }


def decode_deposit(body: bytes) -> dict[str, Any]:
    if len(body) < 248:
        raise ValueError(f"DepositEvent curto: {len(body)} bytes")
    return {
        "event_type": "deposit",
        "timestamp": _i64(body, 0),
        "lp_amount": _u64(body, 8),
        "base_amount": _u64(body, 64),
        "quote_amount": _u64(body, 72),
        "pool_base_reserves": _u64(body, 48),
        "pool_quote_reserves": _u64(body, 56),
        "lp_supply": _u64(body, 80),
        "pool": _pubkey(body, 88),
        "user": _pubkey(body, 120),
        "user_base_token_account": _pubkey(body, 152),
        "user_quote_token_account": _pubkey(body, 184),
        "body_bytes": len(body),
    }


def decode_withdraw(body: bytes) -> dict[str, Any]:
    if len(body) < 248:
        raise ValueError(f"WithdrawEvent curto: {len(body)} bytes")
    return {
        "event_type": "withdraw",
        "timestamp": _i64(body, 0),
        "lp_amount": _u64(body, 8),
        "base_amount": _u64(body, 64),
        "quote_amount": _u64(body, 72),
        "pool_base_reserves": _u64(body, 48),
        "pool_quote_reserves": _u64(body, 56),
        "lp_supply": _u64(body, 80),
        "pool": _pubkey(body, 88),
        "user": _pubkey(body, 120),
        "user_base_token_account": _pubkey(body, 152),
        "user_quote_token_account": _pubkey(body, 184),
        "body_bytes": len(body),
    }


def decode_raw_program_data(raw_b64: str, record: dict[str, Any]) -> dict[str, Any]:
    try:
        raw = base64.b64decode(raw_b64, validate=False)
    except (binascii.Error, ValueError) as exc:
        return {"event_type": record.get("event_type", "unknown"), "decode_error": str(exc)}
    if len(raw) < 8:
        return {"event_type": record.get("event_type", "unknown"), "decode_error": "short-discriminator"}
    discriminator, body = raw[:8], raw[8:]
    event_name = EVENT_DISCRIMINATORS.get(discriminator)
    try:
        if discriminator in {bytes([103, 244, 82, 31, 44, 245, 119, 119]),
                             bytes([62, 47, 55, 10, 165, 3, 220, 42])}:
            decoded = decode_pump_event_base64(raw_b64)
            if decoded is None:
                raise ValueError("BuyEvent/SellEvent inválido")
        elif event_name == CREATE_POOL:
            decoded = decode_create_pool(body)
        elif event_name == DEPOSIT:
            decoded = decode_deposit(body)
        elif event_name == WITHDRAW:
            decoded = decode_withdraw(body)
        else:
            return {
                "event_type": event_name or record.get("event_type", "unknown"),
                "decoded": False,
                "raw_program_data_b64": raw_b64,
            }
    except (ValueError, struct.error) as exc:
        return {"event_type": event_name or record.get("event_type", "unknown"), "decode_error": str(exc)}
    decoded["decoded"] = True
    return decoded


def normalize_record(record: dict[str, Any]) -> dict[str, Any]:
    if "raw_program_data_b64" in record:
        decoded = decode_raw_program_data(record["raw_program_data_b64"], record)
    else:
        decoded = {
            key: value
            for key, value in record.items()
            if key not in {"signature", "slot", "received_utc", "tx_err"}
        }
        decoded["decoded"] = True
    for key in ("signature", "slot", "received_utc", "tx_err"):
        if key in record:
            decoded[key] = record[key]
    return decoded


def _expected_base_delta(event_type: str, base_amount: int) -> int:
    if event_type == "buy":
        return -base_amount
    if event_type in {"sell", "deposit"}:
        return base_amount
    if event_type == "withdraw":
        return -base_amount
    return 0


def _expected_quote_direction(event_type: str) -> int:
    if event_type in {"buy", "deposit"}:
        return 1
    if event_type in {"sell", "withdraw"}:
        return -1
    return 0


def reconstruct(events: Iterable[dict[str, Any]]) -> dict[str, Any]:
    pools: dict[str, dict[str, Any]] = {}
    wallets: dict[str, dict[str, Any]] = {}
    decoded_by_type: Counter[str] = Counter()
    undecoded_by_type: Counter[str] = Counter()
    decode_errors: Counter[str] = Counter()
    direction_mismatch_by_type: Counter[str] = Counter()
    failed_events = 0
    direction_checks = 0
    direction_mismatches = 0
    total = 0
    first_slot = None
    last_slot = None
    first_utc = None
    last_utc = None

    for index, record in enumerate(events):
        total += 1
        event = normalize_record(record)
        event_type = str(event.get("event_type", "unknown"))
        signature = str(event.get("signature", ""))
        slot = event.get("slot")
        received_utc = event.get("received_utc")
        if isinstance(slot, int):
            first_slot = slot if first_slot is None else first_slot
            last_slot = slot
        if received_utc:
            first_utc = first_utc or received_utc
            last_utc = received_utc
        if event.get("decode_error"):
            decode_errors[event_type] += 1
            continue
        if event.get("decoded") is False:
            undecoded_by_type[event_type] += 1
            continue
        decoded_by_type[event_type] += 1
        if record.get("tx_err"):
            failed_events += 1
            continue
        pool_id = event.get("pool")
        if not pool_id:
            continue
        pool = pools.setdefault(
            pool_id,
            {
                "pool": pool_id,
                "base_reserves": None,
                "quote_reserves": None,
                "lp_supply": None,
                "event_count": 0,
                "swaps": 0,
                "buys": 0,
                "sells": 0,
                "deposits": 0,
                "withdrawals": 0,
                "direction_checks": 0,
                "direction_mismatches": 0,
                "last_event": None,
                "users": set(),
                "first_index": index,
                "last_index": index,
                "first_slot": slot,
                "last_slot": slot,
            },
        )
        pool["event_count"] += 1
        pool["last_index"] = index
        pool["last_slot"] = slot
        if event.get("user"):
            pool["users"].add(str(event["user"]))

        if event_type == "create_pool":
            pool["base_mint"] = event.get("base_mint")
            pool["quote_mint"] = event.get("quote_mint")
            pool["lp_mint"] = event.get("lp_mint")
            pool["lp_supply"] = event.get("lp_amount")
        elif event_type == "deposit":
            pool["deposits"] += 1
            pool["lp_supply"] = event.get("lp_supply", pool["lp_supply"])
        elif event_type == "withdraw":
            pool["withdrawals"] += 1
            pool["lp_supply"] = event.get("lp_supply", pool["lp_supply"])
        elif event_type == "buy":
            pool["buys"] += 1
        elif event_type == "sell":
            pool["sells"] += 1
        if event_type in {"buy", "sell"}:
            pool["swaps"] += 1

        new_base = event.get("pool_base_reserves")
        new_quote = event.get("pool_quote_reserves")
        previous = pool.get("last_event")
        if (
            event_type in DIRECTIONAL
            and isinstance(new_base, int)
            and isinstance(new_quote, int)
            and isinstance(previous, dict)
            and previous.get("event_type") in DIRECTIONAL
        ):
            expected_base = previous["base_reserves"] + _expected_base_delta(
                previous["event_type"], previous["base_amount"]
            )
            quote_direction = _expected_quote_direction(previous["event_type"])
            quote_delta = new_quote - previous["quote_reserves"]
            base_ok = new_base == expected_base
            quote_ok = quote_direction == 0 or (quote_delta > 0 if quote_direction > 0 else quote_delta < 0)
            direction_checks += 1
            pool["direction_checks"] += 1
            if not (base_ok and quote_ok):
                direction_mismatches += 1
                direction_mismatch_by_type[event_type] += 1
                pool["direction_mismatches"] += 1
        if isinstance(new_base, int) and isinstance(new_quote, int):
            pool["base_reserves"] = new_base
            pool["quote_reserves"] = new_quote
        if event_type in DIRECTIONAL:
            pool["last_event"] = {
                "event_type": event_type,
                "base_amount": int(event.get("base_amount") or 0),
                "base_reserves": new_base,
                "quote_reserves": new_quote,
            }
        elif event_type == "create_pool":
            pool["last_event"] = None
        if event_type in {"buy", "sell", "deposit", "withdraw"} and event.get("user"):
            wallet_key = f"{event['user']}:{pool_id}"
            wallet = wallets.setdefault(
                wallet_key,
                {
                    "user": event["user"],
                    "pool": pool_id,
                    "swaps": 0,
                    "base_bought": 0,
                    "base_sold": 0,
                    "quote_spent": 0,
                    "quote_received": 0,
                    "lp_deposits": 0,
                    "lp_withdrawals": 0,
                },
            )
            if event_type == "buy":
                wallet["swaps"] += 1
                wallet["base_bought"] += int(event.get("base_amount") or 0)
                wallet["quote_spent"] += int(event.get("user_quote_amount") or event.get("quote_amount") or 0)
            elif event_type == "sell":
                wallet["swaps"] += 1
                wallet["base_sold"] += int(event.get("base_amount") or 0)
                wallet["quote_received"] += int(event.get("user_quote_amount") or event.get("quote_amount") or 0)
            elif event_type == "deposit":
                wallet["lp_deposits"] += 1
            elif event_type == "withdraw":
                wallet["lp_withdrawals"] += 1

    for pool in pools.values():
        pool["users"] = len(pool["users"])
    return {
        "events_total": total,
        "decoded_by_type": dict(decoded_by_type),
        "undecoded_by_type": dict(undecoded_by_type),
        "decode_errors": dict(decode_errors),
        "pools": pools,
        "wallets": wallets,
        "first_slot": first_slot,
        "last_slot": last_slot,
        "first_received_utc": first_utc,
        "last_received_utc": last_utc,
        "failed_events": failed_events,
        "direction_checks": direction_checks,
        "direction_mismatches": direction_mismatches,
        "direction_mismatch_by_type": dict(direction_mismatch_by_type),
    }


def load_events(path: Path) -> list[dict[str, Any]]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def summarize(events: list[dict[str, Any]]) -> dict[str, Any]:
    result = reconstruct(events)
    pools = result["pools"]
    wallets = result["wallets"]
    top_pools = sorted(
        pools.values(),
        key=lambda pool: (pool["swaps"], pool["event_count"]),
        reverse=True,
    )[:10]
    top_wallets = sorted(
        wallets.values(),
        key=lambda wallet: (wallet["swaps"], wallet["base_bought"] + wallet["base_sold"]),
        reverse=True,
    )[:10]
    pools_with_reserves = [
        pool for pool in pools.values()
        if isinstance(pool.get("base_reserves"), int) and isinstance(pool.get("quote_reserves"), int)
    ]
    total_events = max(result["events_total"], 1)
    return {
        "events_total": result["events_total"],
        "decoded_by_type": result["decoded_by_type"],
        "undecoded_by_type": result["undecoded_by_type"],
        "decode_errors": result["decode_errors"],
        "pools_total": len(pools),
        "pools_with_reserves": len(pools_with_reserves),
        "pools_created_in_sample": result["decoded_by_type"].get("create_pool", 0),
        "wallets_total": len(wallets),
        "swaps_decoded": result["decoded_by_type"].get("buy", 0) + result["decoded_by_type"].get("sell", 0),
        "failed_events": result["failed_events"],
        "direction_checks": result["direction_checks"],
        "direction_mismatches": result["direction_mismatches"],
        "direction_mismatch_by_type": result["direction_mismatch_by_type"],
        "direction_mismatch_ratio": round(result["direction_mismatches"] / max(result["direction_checks"], 1), 6),
        "first_slot": result["first_slot"],
        "last_slot": result["last_slot"],
        "first_received_utc": result["first_received_utc"],
        "last_received_utc": result["last_received_utc"],
        "top_pools": [
            {
                "pool": pool["pool"],
                "swaps": pool["swaps"],
                "buys": pool["buys"],
                "sells": pool["sells"],
                "deposits": pool["deposits"],
                "withdrawals": pool["withdrawals"],
                "users": pool["users"],
                "base_reserves": pool["base_reserves"],
                "quote_reserves": pool["quote_reserves"],
                "lp_supply": pool.get("lp_supply"),
            }
            for pool in top_pools
        ],
        "top_wallets": top_wallets,
        "limitations": [
            "ordem de eventos é a de chegada do WebSocket, não a ordem canônica intrasslot",
            "estado de pools é semeado no primeiro evento observado, não no nascimento histórico",
            "eventos fora de Buy/Sell/Deposit/Withdraw/CreatePool foram catalogados sem decodificação completa",
            "wallet quote flows usam user_quote_amount quando presente; se ausente, caem em quote_amount aproximado",
            "direção de reservas é diagnóstico, não prova de reconstrução contábil independente",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    events = load_events(args.events)
    summary = summarize(events)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: summary[key] for key in (
        "events_total", "decoded_by_type", "undecoded_by_type", "decode_errors",
        "pools_total", "pools_with_reserves", "wallets_total", "swaps_decoded",
        "direction_checks", "direction_mismatches", "direction_mismatch_ratio",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
