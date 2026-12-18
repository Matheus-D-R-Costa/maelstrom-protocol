"""Offline point-in-time wallet and pool profile audit for A0 signals in W02-W08.

All profile features are computed strictly from events prior to each signal's timestamp
(and index) inside the same window — zero lookahead. Results are exploratory diagnostics,
not validated filters or trading rules.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from tools.p0_pumpswap.accumulation_harness import LAMPORTS_PER_SOL, _valid
from tools.p0_pumpswap.adapter import load_events, normalize_record
from tools.p0_pumpswap.harness import WSOL, normalize_events, orient_events


def _parse(value: str) -> datetime:
    return datetime.fromisoformat(value)


def sha(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


class PointInTimeWalletTracker:
    """Tracks per-wallet and per-pool activity strictly before each signal."""

    def __init__(self) -> None:
        self.wallet_buys: Counter[str] = Counter()
        self.wallet_sells: Counter[str] = Counter()
        self.wallet_pools: dict[str, set[str]] = defaultdict(set)
        self.wallet_first_buy: dict[tuple[str, str], datetime] = {}
        self.wallet_flip_holds: dict[str, list[float]] = defaultdict(list)
        self.wallet_flipped_pools: dict[str, set[str]] = defaultdict(set)
        self.pool_swaps: Counter[str] = Counter()
        self.pool_wallets: dict[str, set[str]] = defaultdict(set)
        self.created_pools: dict[str, dict[str, str | None]] = {}

    def record_create_pool(self, pool: str, creator: str | None, coin_creator: str | None) -> None:
        self.created_pools[pool] = {"creator": creator, "coin_creator": coin_creator}

    def record_swap(self, user: str | None, pool: str | None, kind: str, timestamp: datetime) -> None:
        if pool:
            self.pool_swaps[pool] += 1
            if user:
                self.pool_wallets[pool].add(user)
        if not user or not pool:
            return
        self.wallet_pools[user].add(pool)
        if kind == "buy":
            self.wallet_buys[user] += 1
            if (user, pool) not in self.wallet_first_buy:
                self.wallet_first_buy[(user, pool)] = timestamp
        elif kind == "sell":
            self.wallet_sells[user] += 1
            first_buy = self.wallet_first_buy.get((user, pool))
            if first_buy is not None and pool not in self.wallet_flipped_pools[user]:
                hold_s = (timestamp - first_buy).total_seconds()
                if hold_s >= 0:
                    self.wallet_flip_holds[user].append(hold_s)
                    self.wallet_flipped_pools[user].add(pool)

    def snapshot(self, user: str, pool: str) -> dict[str, Any]:
        buys = self.wallet_buys[user]
        sells = self.wallet_sells[user]
        holds = self.wallet_flip_holds.get(user, [])
        created = self.created_pools.get(pool)
        return {
            "pre_buy_count": buys,
            "pre_sell_count": sells,
            "pre_sell_to_buy_ratio": (sells / buys) if buys > 0 else None,
            "pre_distinct_pools": len(self.wallet_pools.get(user, ())),
            "pre_same_pool_flips": len(holds),
            "pre_median_hold_s": statistics.median(holds) if holds else None,
            "pre_min_hold_s": min(holds) if holds else None,
            "pool_created_in_window": created is not None,
            "wallet_is_creator": bool(created and user in (created.get("creator"), created.get("coin_creator"))),
            "pool_pre_swaps": self.pool_swaps[pool],
            "pool_pre_distinct_wallets": len(self.pool_wallets.get(pool, ())),
        }


def summarize_slice(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    if n == 0:
        return {"count": 0}
    priced = [r for r in rows if r["status"] == "priced"]
    last_known = [r for r in rows if r["status"] == "last_known"]
    all_rets = [r["net_return"] for r in rows]
    priced_rets = [r["net_return"] for r in priced]
    severe = sum(v <= -0.50 for v in all_rets)
    losses = sum(v < 0.0 for v in all_rets)
    sold_after = sum(r["target_sold_after"] for r in rows)
    return {
        "count": n,
        "priced_count": len(priced),
        "last_known_count": len(last_known),
        "last_known_rate": len(last_known) / n,
        "all_median_return": statistics.median(all_rets),
        "all_mean_return": statistics.fmean(all_rets),
        "priced_median_return": statistics.median(priced_rets) if priced_rets else None,
        "priced_mean_return": statistics.fmean(priced_rets) if priced_rets else None,
        "loss_rate": losses / n,
        "severe_loss_count": severe,
        "severe_loss_rate": severe / n,
        "target_sold_after_rate": sold_after / n,
    }


def _slice_by(rows: list[dict[str, Any]], key_fn) -> dict[str, dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[key_fn(row)].append(row)
    return {name: summarize_slice(items) for name, items in groups.items()}


def run(base: Path) -> dict[str, Any]:
    campaign = base / "2026-12-09-accumulation-campaign"
    analysis = base / "2026-12-14-accumulation-partial-audit"
    scope = json.loads((analysis / "scope.json").read_text())
    metadata_path = analysis / "metadata.json"
    metadata = json.loads(metadata_path.read_text())["metadata"]
    inputs = {str(metadata_path): sha(metadata_path)}

    matched_rows: list[dict[str, Any]] = []
    wallet_windows: dict[str, set[int]] = defaultdict(set)
    unmatched = 0

    for number in range(2, 9):
        event_path = campaign / f"w{number:02d}-events.jsonl.gz"
        expected_hash = next(w["sha256"] for w in scope["windows"] if w["window"] == number)
        if sha(event_path) != expected_hash:
            raise ValueError(f"hash divergente: {event_path}")
        inputs[str(event_path)] = expected_hash

        trade_path = analysis / f"w{number:02d}-h300-final.json"
        payload = json.loads(trade_path.read_text())
        if payload["source_sha256"] != expected_hash:
            raise ValueError(f"artefato não corresponde à fonte: {trade_path}")
        inputs[str(trade_path)] = sha(trade_path)

        a0_by_index: dict[int, dict[str, Any]] = {}
        for t in payload["classes"]["A0"]["trades"]:
            if t.get("status") in ("priced", "last_known") and isinstance(t.get("net_return"), (int, float)):
                a0_by_index[int(t["signal_index"])] = t
            else:
                unmatched += 1

        raw_events = load_events(event_path)
        create_events: list[tuple[datetime, int, dict[str, Any]]] = []
        for idx, raw in enumerate(raw_events):
            if not raw.get("tx_err") and raw.get("event_type") == "CreatePoolEvent":
                decoded = normalize_record(raw)
                if decoded.get("pool") and raw.get("received_utc"):
                    create_events.append((_parse(raw["received_utc"]), idx, decoded))

        normalized = normalize_events(raw_events)
        normalized, _ = orient_events(normalized, metadata)
        wsol_swaps = [e for e in normalized if e.get("quote_mint") == WSOL and _valid(e)]

        # Merge CreatePoolEvent and WSOL swaps in chronological order for strict point-in-time tracking
        stream: list[tuple[datetime, int, str, dict[str, Any]]] = []
        for ts, idx, decoded in create_events:
            stream.append((ts, idx, "create", decoded))
        for e in wsol_swaps:
            stream.append((_parse(e["received_utc"]), int(e.get("_index", 0)), "swap", e))
        stream.sort(key=lambda item: (item[0], item[1]))

        # Also index target-wallet sells after entry (post-signal diagnostic only)
        sells_by_wallet_pool: dict[tuple[str, str], list[str]] = defaultdict(list)
        for e in wsol_swaps:
            if e.get("event_type") == "sell" and e.get("user") and e.get("pool"):
                sells_by_wallet_pool[(e["user"], e["pool"])].append(e["received_utc"])

        tracker = PointInTimeWalletTracker()
        found_in_window = 0
        for ts, idx, kind, item in stream:
            if kind == "create":
                tracker.record_create_pool(item["pool"], item.get("creator"), item.get("coin_creator"))
                continue
            if idx in a0_by_index:
                t = a0_by_index[idx]
                snap = tracker.snapshot(t["wallet"], t["pool"])
                entry_q_sol = float(t["entry_quote_reserve_raw"]) / LAMPORTS_PER_SOL
                entry_time, exit_time = t["entry_time"], t["exit_time"]
                target_sold_after = any(
                    entry_time < stamp <= exit_time
                    for stamp in sells_by_wallet_pool.get((t["wallet"], t["pool"]), ())
                )
                wallet_windows[t["wallet"]].add(number)
                matched_rows.append({
                    "window": number,
                    "wallet": t["wallet"],
                    "pool": t["pool"],
                    "signature": t["signature"],
                    "status": t["status"],
                    "net_return": float(t["net_return"]),
                    "gross_return": float(t["gross_return"]),
                    "entry_quote_reserve_sol": entry_q_sol,
                    "lot_count": int(t["lot_count"]),
                    "target_sold_after": target_sold_after,
                    **snap,
                })
                found_in_window += 1
            tracker.record_swap(item.get("user"), item.get("pool"), item["event_type"], ts)
        if found_in_window != len(a0_by_index):
            raise ValueError(f"sinais A0 não encontrados em W{number:02d}: {found_in_window}/{len(a0_by_index)}")

    # Wallet concentration and recurrence
    by_wallet: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in matched_rows:
        by_wallet[row["wallet"]].append(row)

    wallet_summaries = []
    for wallet, rows in by_wallet.items():
        rets = [r["net_return"] for r in rows]
        wallet_summaries.append({
            "wallet": wallet,
            "signals": len(rows),
            "windows": len(wallet_windows[wallet]),
            "priced": sum(r["status"] == "priced" for r in rows),
            "last_known": sum(r["status"] == "last_known" for r in rows),
            "severe_losses": sum(v <= -0.50 for v in rets),
            "median_return": statistics.median(rets),
            "mean_return": statistics.fmean(rets),
            "pre_distinct_pools_median": statistics.median(r["pre_distinct_pools"] for r in rows),
            "pre_sells_median": statistics.median(r["pre_sell_count"] for r in rows),
        })

    def _hold_bucket(r: dict[str, Any]) -> str:
        h = r["pre_median_hold_s"]
        if h is None:
            return "no_prior_flip"
        if h < 15:
            return "flip_under_15s"
        if h < 60:
            return "flip_15s_to_60s"
        return "flip_60s_plus"

    def _pools_bucket(r: dict[str, Any]) -> str:
        p = r["pre_distinct_pools"]
        if p <= 2:
            return "focused_1_to_2_pools"
        if p <= 5:
            return "moderate_3_to_5_pools"
        if p <= 15:
            return "broad_6_to_15_pools"
        return "spray_16plus_pools"

    def _reserve_bucket(r: dict[str, Any]) -> str:
        q = r["entry_quote_reserve_sol"]
        if q < 50:
            return "reserve_under_50_sol"
        if q < 150:
            return "reserve_50_to_150_sol"
        if q < 500:
            return "reserve_150_to_500_sol"
        return "reserve_500plus_sol"

    def _sell_activity_bucket(r: dict[str, Any]) -> str:
        if r["pre_sell_count"] == 0:
            return "zero_prior_sells"
        ratio = r["pre_sell_to_buy_ratio"] or 0.0
        if ratio < 0.5:
            return "low_sell_ratio_lt_0_5"
        if ratio < 1.0:
            return "mid_sell_ratio_0_5_to_1"
        return "high_sell_ratio_ge_1"

    return {
        "scope": "W02-W08_A0_h300_point_in_time_wallet_and_pool_profiles",
        "source_sha256": inputs,
        "matched_signals": len(matched_rows),
        "unmatched_signals_excluded": unmatched,
        "distinct_wallets": len(by_wallet),
        "distinct_pools": len({r["pool"] for r in matched_rows}),
        "overall": summarize_slice(matched_rows),
        "wallet_recurrence": {
            "single_window_wallets": sum(len(ws) == 1 for ws in wallet_windows.values()),
            "multi_window_wallets": sum(len(ws) > 1 for ws in wallet_windows.values()),
            "single_signal_wallets": sum(len(rows) == 1 for rows in by_wallet.values()),
            "repeat_signal_wallets": sum(len(rows) > 1 for rows in by_wallet.values()),
            "top_10_wallets_signal_share": sum(w["signals"] for w in sorted(wallet_summaries, key=lambda x: -x["signals"])[:10]) / len(matched_rows),
            "top_10_wallets_by_signals": sorted(wallet_summaries, key=lambda x: (-x["signals"], x["wallet"]))[:10],
            "top_10_wallets_by_severe_losses": sorted(wallet_summaries, key=lambda x: (-x["severe_losses"], x["mean_return"], x["wallet"]))[:10],
        },
        "slices": {
            "by_prior_flip_hold": _slice_by(matched_rows, _hold_bucket),
            "by_prior_sell_activity": _slice_by(matched_rows, _sell_activity_bucket),
            "by_prior_distinct_pools": _slice_by(matched_rows, _pools_bucket),
            "by_pool_created_in_window": _slice_by(matched_rows, lambda r: "new_pool_in_window" if r["pool_created_in_window"] else "preexisting_pool"),
            "by_wallet_is_creator": _slice_by(matched_rows, lambda r: "is_creator" if r["wallet_is_creator"] else "not_creator"),
            "by_entry_quote_reserve": _slice_by(matched_rows, _reserve_bucket),
            "by_wallet_multi_window_diagnostic_not_point_in_time": _slice_by(
                matched_rows, lambda r: "multi_window_wallet" if len(wallet_windows[r["wallet"]]) > 1 else "single_window_wallet"
            ),
        },
        "limitations": [
            "todos os perfis pré-sinal usam apenas o histórico da janela local de 20 min (não o histórico de 7-30 dias da blockchain)",
            "a fatia by_wallet_multi_window_diagnostic_not_point_in_time usa a campanha inteira e é apenas diagnóstico descritivo",
            "não há grafo de financiamento nem vinculação de clusters nesta etapa; carteiras distintas podem pertencer ao mesmo operador",
            "cortes exploratórios nesta mesma amostra NÃO validam filtros; qualquer filtro derivado exige teste fora da amostra em dados novos",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError("não sobrescrever evidência existente")
    result = run(Path("maelstrom-docs/raw/processed"))
    result["code_sha256"] = sha(Path(__file__))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    print(json.dumps({
        "matched_signals": result["matched_signals"],
        "distinct_wallets": result["distinct_wallets"],
        "distinct_pools": result["distinct_pools"],
        "top_10_wallets_signal_share": result["wallet_recurrence"]["top_10_wallets_signal_share"],
    }, indent=2))


if __name__ == "__main__":
    main()
