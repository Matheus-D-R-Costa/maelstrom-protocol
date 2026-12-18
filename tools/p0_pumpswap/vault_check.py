"""Validate PumpSwap event reserves against on-chain vault balances."""

from __future__ import annotations

import argparse
import base64
import binascii
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import requests

from tools.p0_pumpswap.adapter import load_events, normalize_record
from tools.p0_pumpswap.probe import DEFAULT_RPC_URL, account_keys, b58encode

POOL_DISCRIMINATOR = bytes([241, 154, 109, 4, 17, 177, 109, 188])


def decode_pool_account(data_b64: str) -> dict[str, Any] | None:
    try:
        data = base64.b64decode(data_b64, validate=False)
    except (binascii.Error, ValueError):
        return None
    if len(data) < 244 or data[:8] != POOL_DISCRIMINATOR:
        return None
    return {
        "pool_bump": data[8],
        "index": int.from_bytes(data[9:11], "little"),
        "creator": b58encode(data[11:43]),
        "base_mint": b58encode(data[43:75]),
        "quote_mint": b58encode(data[75:107]),
        "lp_mint": b58encode(data[107:139]),
        "pool_base_token_account": b58encode(data[139:171]),
        "pool_quote_token_account": b58encode(data[171:203]),
        "lp_supply": int.from_bytes(data[203:211], "little"),
        "coin_creator": b58encode(data[211:243]),
        "is_mayhem_mode": bool(data[243]) if len(data) > 243 else False,
    }


def vault_balances_from_transaction(
    tx: dict[str, Any] | None,
    base_vault: str,
    quote_vault: str,
) -> dict[str, int | None]:
    if tx is None:
        return {"base": None, "quote": None}
    keys = account_keys(tx)
    meta = tx.get("meta") or {}
    by_index = {index: key for index, key in enumerate(keys)}
    result: dict[str, int | None] = {"base": None, "quote": None}
    for balance in meta.get("preTokenBalances") or []:
        key = by_index.get(balance.get("accountIndex"))
        amount = (balance.get("uiTokenAmount") or {}).get("amount")
        if key == base_vault:
            result["base"] = int(amount) if amount is not None else None
        elif key == quote_vault:
            result["quote"] = int(amount) if amount is not None else None
    return result


def select_single_event_signatures(
    events: list[dict[str, Any]],
    limit: int,
    event_types: set[str] | None = None,
) -> list[dict[str, Any]]:
    wanted = event_types or {"buy", "sell"}
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for event in events:
        grouped[event.get("signature")].append(event)
    selected: list[dict[str, Any]] = []
    pools: set[str] = set()
    for signature, group in grouped.items():
        if len(group) != 1:
            continue
        event = group[0]
        if event.get("tx_err"):
            continue
        if event.get("event_type") not in wanted:
            continue
        pool = event.get("pool")
        if not pool or pool in pools:
            continue
        pools.add(pool)
        selected.append(event)
        if len(selected) >= limit:
            break
    return selected


class Rpc:
    def __init__(self, url: str) -> None:
        self.url = url
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "maelstrom-vault-check/0.1"
        self.calls = 0

    def call(self, method: str, params: list[Any], retries: int = 3) -> Any:
        last_error = None
        for attempt in range(retries + 1):
            self.calls += 1
            try:
                response = self.session.post(
                    self.url,
                    json={"jsonrpc": "2.0", "id": self.calls, "method": method, "params": params},
                    timeout=30,
                )
                default_retry = 1.0 + attempt * 1.5
                if response.status_code == 429:
                    last_error = "HTTP 429"
                    time.sleep(default_retry)
                    continue
                if response.status_code != 200:
                    last_error = f"HTTP {response.status_code}"
                    time.sleep(default_retry)
                    continue
                body = response.json()
                if "error" in body:
                    last_error = body["error"]
                    time.sleep(default_retry)
                    continue
                return body.get("result")
            except Exception as exc:
                last_error = f"{type(exc).__name__}: {exc}"
                time.sleep(1.0 + attempt * 1.5)
        raise RuntimeError(f"{method} falhou: {last_error}")


def validate(
    events_path: Path,
    rpc_url: str,
    limit: int,
    out_path: Path,
    event_types: set[str] | None = None,
) -> dict[str, Any]:
    events = [normalize_record(event) for event in load_events(events_path)]
    candidates = select_single_event_signatures(events, max(limit * 4, limit), event_types)
    rpc = Rpc(rpc_url)
    checks: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    seen_pools: set[str] = set()
    for event in candidates:
        if len(checks) >= limit:
            break
        pool_id = event["pool"]
        if pool_id in seen_pools:
            continue
        seen_pools.add(pool_id)
        try:
            account = rpc.call(
                "getAccountInfo",
                [pool_id, {"encoding": "base64", "commitment": "confirmed"}],
            )
            if not account or not account.get("value"):
                errors.append({"signature": event["signature"], "pool": pool_id, "error": "pool not found"})
                continue
            data = account["value"].get("data") or []
            if isinstance(data, list):
                data = data[0]
            pool = decode_pool_account(data)
            if pool is None:
                errors.append({"signature": event["signature"], "pool": pool_id, "error": "pool decode failed"})
                continue
            tx = rpc.call(
                "getTransaction",
                [
                    event["signature"],
                    {
                        "encoding": "json",
                        "commitment": "confirmed",
                        "maxSupportedTransactionVersion": 1,
                    },
                ],
            )
            balances = vault_balances_from_transaction(
                tx, pool["pool_base_token_account"], pool["pool_quote_token_account"]
            )
            event_base = event.get("pool_base_reserves")
            event_quote = event.get("pool_quote_reserves")
            base_match = event_base == balances["base"]
            quote_match = event_quote == balances["quote"]
            checks.append(
                {
                    "signature": event["signature"],
                    "slot": event.get("slot"),
                    "event_type": event.get("event_type"),
                    "pool": pool_id,
                    "base_mint": pool["base_mint"],
                    "quote_mint": pool["quote_mint"],
                    "event_base_reserves": event_base,
                    "event_quote_reserves": event_quote,
                    "vault_base_balance": balances["base"],
                    "vault_quote_balance": balances["quote"],
                    "base_match": base_match,
                    "quote_match": quote_match,
                    "both_match": base_match and quote_match,
                }
            )
            if not (base_match and quote_match):
                errors.append({"signature": event["signature"], "pool": pool_id, "error": "reserve mismatch"})
            time.sleep(1.2)
        except Exception as exc:
            errors.append({"signature": event["signature"], "pool": pool_id, "error": f"{type(exc).__name__}: {exc}"})
    summary = {
        "checks_total": len(checks),
        "both_match": sum(1 for check in checks if check["both_match"]),
        "base_match": sum(1 for check in checks if check["base_match"]),
        "quote_match": sum(1 for check in checks if check["quote_match"]),
        "checks": checks,
        "errors": errors,
        "rpc_calls": rpc.calls,
        "limitations": [
            "preTokenBalances são do instante da transação; não é uma leitura histórica do estado atual",
            "pool account é lido no estado atual apenas para obter os endereços das vaults",
            "uma divergência pode indicar ordem, evento auxiliar ausente ou semântica de reserva não coberta",
        ],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--rpc-url", default=DEFAULT_RPC_URL)
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--types", default="buy,sell", help="tipos de evento, ex.: withdraw,buy")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    summary = validate(
        args.events,
        args.rpc_url,
        args.limit,
        args.out,
        {item.strip() for item in args.types.split(",") if item.strip()},
    )
    print(json.dumps({key: summary[key] for key in (
        "checks_total", "both_match", "base_match", "quote_match", "rpc_calls",
    )}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
