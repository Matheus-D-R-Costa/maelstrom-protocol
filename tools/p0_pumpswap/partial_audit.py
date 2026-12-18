"""Reproducible W02-W08 partial audit; never restarts collection or edits W09."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import statistics
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from tools.p0_pumpswap.accumulation_harness import build
from tools.p0_pumpswap.adapter import load_events, normalize_record
from tools.p0_pumpswap.harness import WSOL, return_stats
from tools.p0_pumpswap.probe import PROGRAM_ID, DEFAULT_RPC_URL
from tools.p0_pumpswap.risk_scenarios import Policy, replay, window_trades
from tools.p0_pumpswap.vault_check import decode_pool_account

BASE = Path("maelstrom-docs/raw/processed")
CAMPAIGN = BASE / "2026-12-09-accumulation-campaign"
WINDOWS = tuple(range(2, 9))
ARMS = ("B0", "B1", "A0", "FLOW")
CONFIG: dict[str, Any] = dict(quote_mint=WSOL, warmup_seconds=300, accumulation_seconds=120,
              min_lots=2, min_flow_sol=.05, min_flow_reserve_bps=10,
              notional_sol=.1, fallback_fee_bps=50, max_abs_return=10)


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        h = hashlib.file_digest(stream, "sha256")
    return h.hexdigest()


def write_json(path: Path, data) -> None:
    def safe(value):
        if isinstance(value, float) and not math.isfinite(value):
            return None
        if isinstance(value, dict):
            return {k: safe(v) for k, v in value.items()}
        if isinstance(value, list):
            return [safe(v) for v in value]
        return value
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(safe(data), indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    temporary.replace(path)


def merge_metadata(metadata: dict, pool: str, info: dict, source: str) -> None:
    pair = (info["base_mint"], info["quote_mint"])
    if pool in metadata and pair != (metadata[pool]["base_mint"], metadata[pool]["quote_mint"]):
        raise ValueError(f"conflito de mints para {pool}")
    if pool not in metadata:
        metadata[pool] = {**info, "metadata_source": source}


def validate_pool(account: dict | None, slot: int | None) -> dict:
    if not account:
        raise ValueError("conta não encontrada")
    if account.get("owner") != PROGRAM_ID or account.get("executable") is not False:
        raise ValueError("owner/tipo de conta inválido")
    if not isinstance(slot, int) or slot < 0:
        raise ValueError("context.slot ausente")
    data = account.get("data")
    if not isinstance(data, list) or len(data) != 2 or data[1] != "base64" or not isinstance(data[0], str):
        raise ValueError("codificação de conta inválida")
    parsed = decode_pool_account(data[0])
    if parsed is None:
        raise ValueError("discriminador/tamanho de pool inválido")
    return {**parsed, "owner": account["owner"], "source_slot": slot}


def paired_summary(rows: list[dict], a: str, b: str) -> dict:
    deltas = [row[a] - row[b] for row in rows if row.get(a) is not None and row.get(b) is not None]
    return {"windows": len(deltas), "wins": sum(v > 0 for v in deltas), "deltas": deltas,
            "median_delta": statistics.median(deltas) if deltas else None,
            "mean_delta": statistics.fmean(deltas) if deltas else None,
            "leave_one_out_mean_deltas": [statistics.fmean(deltas[:i] + deltas[i + 1:])
                                           for i in range(len(deltas))] if len(deltas) > 1 else []}


def equivalence_projection(classes: dict) -> dict:
    # Missing-exit rows gained entry reserves in the reviewed export correction.
    return {name: {**item, "trades": [
        {k: v for k, v in row.items() if not (row["status"] == "missing_exit"
                                             and k in ("entry_base_reserve_raw", "entry_quote_reserve_raw"))}
        for row in item["trades"]]} for name, item in classes.items()}


def reusable_analysis(payload: dict, source_hash: str, metadata_hash: str, horizon: int, hashes: dict) -> bool:
    return (payload.get("source_sha256") == source_hash
            and payload.get("metadata_sha256") == metadata_hash
            and payload.get("horizon_seconds") == horizon
            and payload.get("audit_config") == CONFIG
            and all(payload.get("code_sha256", {}).get(name) == hashes[name]
                    for name in ("harness.py", "accumulation_harness.py")))


def inventory() -> tuple[dict, dict, set]:
    metadata = {}
    caches = [BASE / "2026-12-08-microflow-campaign/pool-metadata.json",
              BASE / "2026-12-09-accumulation-technical/pool-metadata.json"]
    cache_hashes = {}
    for path in caches:
        cache_hashes[str(path)] = digest(path)
        for pool, info in json.loads(path.read_text())["metadata"].items():
            merge_metadata(metadata, pool, info, str(path))
    manifest = json.loads((CAMPAIGN / "manifest.json").read_text())
    expected = {w["window"]: w for w in manifest["windows"]}
    rows = []
    for i in WINDOWS:
        path = CAMPAIGN / f"w{i:02d}-events.jsonl.gz"
        result_path = CAMPAIGN / f"w{i:02d}-result.json"
        result = json.loads(result_path.read_text())
        if (result.get("version") != 2 or not result.get("local_collection_valid")
                or expected[i]["status"] != "done"):
            raise ValueError(f"W{i:02d} não passa o escopo técnico v2")
        counts = Counter()
        records = 0
        with gzip.open(path, "rt") as stream:
            for line in stream:
                record = json.loads(line)
                records += 1
                if record.get("tx_err"):
                    continue
                if record.get("event_type") == "CreatePoolEvent":
                    created = normalize_record(record)
                    if created.get("pool") and created.get("base_mint") and created.get("quote_mint"):
                        merge_metadata(metadata, created["pool"], created,
                                       f"{path}:CreatePoolEvent:{record['signature']}")
                if record.get("event_type") in ("buy", "sell") and record.get("pool"):
                    counts[record["pool"]] += 1
        if records != expected[i]["event_output"]["records"]:
            raise ValueError(f"contagem divergente em W{i:02d}")
        rows.append({"window": i, "path": str(path), "sha256": digest(path),
                     "records": records, "successful_swaps_by_pool": dict(counts),
                     "collector_version": result["version"], "gap_fraction": result["gap_fraction"],
                     "max_delivery_silence_seconds": result["max_delivery_silence_seconds"],
                     "coverage_verified": result["coverage_verified"]})
    pools = {pool for row in rows for pool in row["successful_swaps_by_pool"]}
    preserved = {str(path): digest(path) for path in
                 (CAMPAIGN / "manifest.json", CAMPAIGN / "w09-events.jsonl.gz",
                  Path("maelstrom-docs/plans/2026-12-09-accumulation-campaign.md"))}
    return {"scope": "partial_W02_W08", "windows": rows, "cache_hashes": cache_hashes,
            "preserved_files": preserved, "w09": "incomplete_excluded_no_repair",
            "new_collection": False}, metadata, pools


def complete_metadata(out: Path, metadata: dict, pools: set, fetch: bool) -> dict:
    target = out / "metadata.json"
    if target.exists():
        return json.loads(target.read_text())
    missing = sorted(pools - set(metadata))
    if missing and not fetch:
        raise ValueError("metadados faltantes; use --fetch-metadata uma única vez após autorização")
    if math.ceil(len(missing) / 100) > 49:
        raise ValueError("orçamento autorizado de 49 chamadas seria excedido")
    result = {"metadata": metadata, "requested_rpc_pools": len(missing), "rpc_calls": 0,
              "rpc_batches": [], "errors": [], "observed_utc": datetime.now(timezone.utc).isoformat()}
    write_json(target, result)
    with requests.Session() as session:
        session.headers["User-Agent"] = "maelstrom-partial-audit/1"
        for offset in range(0, len(missing), 100):
            batch = missing[offset:offset + 100]
            result["rpc_calls"] += 1
            try:
                response = session.post(DEFAULT_RPC_URL, json={"jsonrpc": "2.0", "id": result["rpc_calls"],
                    "method": "getMultipleAccounts", "params": [batch, {"encoding": "base64", "commitment": "confirmed"}]},
                    timeout=(10, 45))
                response.raise_for_status()
                body = response.json()
                if body.get("error"):
                    raise ValueError(str(body["error"]))
                payload = body.get("result") or {}
                slot = (payload.get("context") or {}).get("slot")
                values = payload.get("value")
                if not isinstance(values, list) or len(values) != len(batch):
                    raise ValueError("lote RPC incompleto")
                for pool, account in zip(batch, values):
                    try:
                        parsed = validate_pool(account, slot)
                        merge_metadata(result["metadata"], pool, parsed, "getMultipleAccounts")
                    except ValueError as exc:
                        result["errors"].append({"pool": pool, "error": str(exc)})
                result["rpc_batches"].append({"offset": offset, "pools": len(batch), "context_slot": slot})
            except (requests.RequestException, ValueError) as exc:
                result["network_stop"] = str(exc)
                result["unqueried_after_stop"] = missing[offset:]
                write_json(target, result)
                break
            write_json(target, result)
            if offset + 100 < len(missing):
                time.sleep(1.5)
    return result


def compact_metrics(item: dict, withdrawals: dict) -> dict:
    priced = [t for t in item["trades"] if t["status"] == "priced"]
    values = [t["net_return"] for t in priced]
    positive_by_pool = defaultdict(float)
    for trade in priced:
        positive_by_pool[trade["pool"]] += max(0, trade["net_return"])
    positive_total = sum(positive_by_pool.values())
    overlaps = sum(any(trade["entry_time"] <= stamp <= trade["exit_time"]
                       for stamp in withdrawals.get(trade["pool"], [])) for trade in priced)
    return {**{k: v for k, v in item.items() if k != "trades"},
            "priced_only": return_stats(values), "priced_only_count": len(priced),
            "status_counts": dict(Counter(t["status"] for t in item["trades"])),
            "withdrawal_overlap_priced_trades": overlaps,
            "top_positive_pool_share": max(positive_by_pool.values(), default=0) / positive_total if positive_total else None,
            "worst_five_priced_returns": sorted(values)[:5]}


def analyze(out: Path, scope: dict, metadata: dict, reuse_analysis: bool = False) -> dict:
    summary = {"scope": "partial_W02_W08", "config": CONFIG, "metadata_rpc_calls": metadata["rpc_calls"],
               "metadata_errors": metadata["errors"], "windows": [], "horizons": {},
               "performance_equivalence_checks": [], "individual_artifacts": []}
    analysis_hashes = {name: digest(Path(__file__).with_name(name)) for name in
                       ("partial_audit.py", "accumulation_harness.py", "harness.py", "risk_scenarios.py")}
    portfolio_windows: dict = {arm: [] for arm in ARMS}
    for source in scope["windows"]:
        number = source["window"]
        events = load_events(Path(source["path"]))
        withdrawals = defaultdict(list)
        for event in events:
            if event.get("event_type") == "WithdrawEvent" and not event.get("tx_err"):
                decoded = normalize_record(event)
                if decoded.get("pool"):
                    withdrawals[decoded["pool"]].append(event["received_utc"])
        counts = source["successful_swaps_by_pool"]
        row = {k: v for k, v in source.items() if k != "successful_swaps_by_pool"}
        row["successful_swaps"] = sum(counts.values())
        row["missing_metadata_swaps"] = sum(n for pool, n in counts.items() if pool not in metadata["metadata"])
        row["missing_metadata_pools"] = sum(pool not in metadata["metadata"] for pool in counts)
        row["analysis"] = {}
        for horizon in (300, 60):
            final_path = out / f"w{number:02d}-h{horizon}-final.json"
            if reuse_analysis:
                payload = json.loads(final_path.read_text())
                if not reusable_analysis(payload, source["sha256"], digest(out / "metadata.json"), horizon, analysis_hashes):
                    raise ValueError(f"artefato não corresponde ao cálculo congelado: {final_path}")
            else:
                payload = build(events, metadata["metadata"], horizon_seconds=horizon, **CONFIG)
                payload.update(source_sha256=source["sha256"], metadata_sha256=digest(out / "metadata.json"),
                               code_sha256=analysis_hashes, window=number, events_path=source["path"], audit_config=CONFIG)
            reference = out / f"w{number:02d}-h{horizon}-v2.json"
            if reference.exists():
                previous = json.loads(reference.read_text())
                if equivalence_projection(payload["classes"]) != equivalence_projection(previous["classes"]):
                    raise ValueError(f"otimização mudou resultados: {reference}")
                summary["performance_equivalence_checks"].append({"file": str(reference), "sha256": digest(reference)})
            if not reuse_analysis:
                write_json(final_path, payload)
            summary["individual_artifacts"].append({"path": str(final_path), "sha256": digest(final_path)})
            row["analysis"][str(horizon)] = {arm: compact_metrics(payload["classes"][arm], withdrawals) for arm in ARMS}
            if horizon == 300:
                for arm in ARMS:
                    portfolio_windows[arm].append(payload if arm == "A0" else {"analysis_version": payload["analysis_version"],
                                               "classes": {arm: payload["classes"][arm]}})
            print(json.dumps({"window": number, "horizon": horizon,
                  "A0_median": payload["classes"]["A0"]["net_return"]["median"],
                  "A0_trimmed": payload["classes"]["A0"]["net_return"]["trimmed_mean_1pct"]}), flush=True)
        summary["windows"].append(row)
        del events
    for horizon in ("300", "60"):
        comparisons = {}
        for label, key in (("reported", "net_return"), ("priced_only", "priced_only")):
            rows = [{arm: row["analysis"][horizon][arm][key]["median"] for arm in ARMS} for row in summary["windows"]]
            comparisons[label] = {arm: paired_summary(rows, "A0", arm) for arm in ("B0", "B1", "FLOW")}
        summary["horizons"][horizon] = comparisons
    cost_scenarios = {}
    for network in (0, 1.8):
        portfolio = {}
        for guarded in (False, True):
            policy = Policy(900, network, enforce_loss_budget=guarded)
            results = {}
            for arm in ARMS:
                sequence = []
                window_results = []
                for payload in portfolio_windows[arm]:
                    rows = payload["classes"][arm]["trades"]
                    converted = window_trades(payload, arm, policy)
                    window_results.append(replay(converted, policy))
                    if rows:
                        origin = min(datetime.fromisoformat(t["signal_time"]).timestamp() for t in rows)
                        sequence.extend({**t, "start": t["start"] + origin, "end": t["end"] + origin} for t in converted)
                results[arm] = {"continuous_seven_windows": replay(sequence, policy), "windows_reset_bankroll": window_results}
            portfolio["candidate_loss_budget" if guarded else "D005_trigger"] = results
        cost_scenarios[str(network)] = portfolio
    summary["portfolio_scenarios"] = {"brl_per_sol_hypothesis": 900,
                                      "not_measured_bot_costs": True,
                                      "network_roundtrip_brl_scenarios": cost_scenarios,
                                      "zero_network_is_optimistic_lower_bound": True}
    summary["code_sha256"] = analysis_hashes
    for path, original_hash in scope["preserved_files"].items():
        if digest(Path(path)) != original_hash:
            raise ValueError(f"arquivo preservado foi alterado: {path}")
    summary["preserved_files_verified"] = True
    write_json(out / "summary.json", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--fetch-metadata", action="store_true", help="até 49 chamadas; sem retry")
    parser.add_argument("--reuse-analysis", action="store_true", help="reutiliza somente artefatos com hashes e parâmetros idênticos")
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    scope, metadata, pools = inventory()
    if (args.out_dir / "scope.json").exists():
        if json.loads((args.out_dir / "scope.json").read_text()) != scope:
            raise ValueError("escopo mudou desde a preparação")
    else:
        write_json(args.out_dir / "scope.json", scope)
    completed = complete_metadata(args.out_dir, metadata, pools, args.fetch_metadata)
    print(json.dumps({"rpc_calls": completed["rpc_calls"], "errors": len(completed["errors"]),
                      "known_pools": len(completed["metadata"])}), flush=True)
    analyze(args.out_dir, scope, completed, args.reuse_analysis)


if __name__ == "__main__":
    main()
