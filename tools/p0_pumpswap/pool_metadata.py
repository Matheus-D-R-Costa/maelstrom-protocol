"""Fetch and cache static PumpSwap pool metadata for orientation checks."""

from __future__ import annotations

import argparse
import base64
import gzip
import json
import sys
import time
from pathlib import Path
from typing import Any, Iterable

import requests

from tools.p0_pumpswap.probe import DEFAULT_RPC_URL
from tools.p0_pumpswap.vault_check import decode_pool_account

WSOL = "So11111111111111111111111111111111111111112"
USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
SUPPORTED_QUOTES = {WSOL, USDC}


def read_pool_ids(paths: Iterable[Path]) -> list[str]:
    pools: set[str] = set()
    for path in paths:
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                record = json.loads(line)
                pool = record.get("pool")
                if isinstance(pool, str) and pool:
                    pools.add(pool)
    return sorted(pools)


class Rpc:
    def __init__(self, url: str) -> None:
        self.url = url
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "maelstrom-pool-metadata/0.1"
        self.calls = 0

    def call(self, method: str, params: list[Any], retries: int = 4) -> Any:
        last_error = None
        for attempt in range(retries + 1):
            self.calls += 1
            try:
                response = self.session.post(
                    self.url,
                    json={"jsonrpc": "2.0", "id": self.calls, "method": method, "params": params},
                    timeout=45,
                )
                if response.status_code == 429:
                    last_error = "HTTP 429"
                    time.sleep(1.5 + attempt * 2)
                    continue
                if response.status_code != 200:
                    last_error = f"HTTP {response.status_code}"
                    time.sleep(1.5 + attempt * 2)
                    continue
                body = response.json()
                if "error" in body:
                    last_error = body["error"]
                    time.sleep(1.5 + attempt * 2)
                    continue
                return body.get("result")
            except Exception as exc:
                last_error = f"{type(exc).__name__}: {exc}"
                time.sleep(1.5 + attempt * 2)
        raise RuntimeError(f"{method} falhou: {last_error}")


def fetch_metadata(pool_ids: list[str], rpc_url: str, batch_size: int = 100) -> dict[str, Any]:
    rpc = Rpc(rpc_url)
    metadata: dict[str, Any] = {}
    errors: list[dict[str, Any]] = []
    for start in range(0, len(pool_ids), batch_size):
        batch = pool_ids[start:start + batch_size]
        try:
            result = rpc.call(
                "getMultipleAccounts",
                [batch, {"encoding": "base64", "commitment": "confirmed"}],
            )
        except Exception as exc:
            errors.extend({"pool": pool, "error": f"{type(exc).__name__}: {exc}"} for pool in batch)
            continue
        values = (result or {}).get("value") or []
        for pool, account in zip(batch, values):
            if not account:
                errors.append({"pool": pool, "error": "account not found"})
                continue
            data = account.get("data") or []
            if isinstance(data, list):
                data = data[0]
            parsed = decode_pool_account(data)
            if parsed is None:
                errors.append({"pool": pool, "error": "pool decode failed"})
                continue
            parsed["source_slot"] = account.get("slot")
            metadata[pool] = parsed
        time.sleep(1.5)
    return {"metadata": metadata, "errors": errors, "rpc_calls": rpc.calls}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=Path, action="append", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--rpc-url", default=DEFAULT_RPC_URL)
    parser.add_argument("--batch-size", type=int, default=100)
    args = parser.parse_args(argv)
    pools = read_pool_ids(args.events)
    result = fetch_metadata(pools, args.rpc_url, args.batch_size)
    result["requested_pools"] = len(pools)
    result["fetched_pools"] = len(result["metadata"])
    result["supported_quote_mints"] = sorted(SUPPORTED_QUOTES)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "requested_pools": result["requested_pools"],
        "fetched_pools": result["fetched_pools"],
        "errors": len(result["errors"]),
        "rpc_calls": result["rpc_calls"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
