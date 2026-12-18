"""Offline intraposition trajectory diagnostic (MFE/MAE/giveback/target-sell) for A0 W02-W08.

Retrospective diagnostic only: observing peak returns does not mean an online policy
could capture them. Any exit rule motivated by this diagnostic requires fresh out-of-sample data.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from tools.p0_pumpswap.accumulation_harness import LAMPORTS_PER_SOL, _round_trip_return, _valid
from tools.p0_pumpswap.adapter import load_events
from tools.p0_pumpswap.harness import WSOL, normalize_events, orient_events


def _parse(value: str) -> datetime:
    return datetime.fromisoformat(value)


def sha(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _stats(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "median": None, "mean": None, "p10": None, "p25": None, "p75": None, "p90": None}
    s = sorted(values)
    n = len(s)
    def pct(p: float) -> float:
        return s[int((n - 1) * p)]
    return {
        "count": n,
        "median": statistics.median(s),
        "mean": statistics.fmean(s),
        "p10": pct(0.10),
        "p25": pct(0.25),
        "p75": pct(0.75),
        "p90": pct(0.90),
    }


def analyze_trajectory(
    timeline: list[dict[str, Any]],
    entry_pos: int,
    exit_pos: int,
    target_wallet: str | None,
    notional_quote: float,
    fallback_fee_bps: float = 50.0,
) -> dict[str, Any] | None:
    """Compute MFE, MAE, giveback, liquidity-drop timing, and target-sell next-slot return."""
    if exit_pos <= entry_pos:
        return None
    entry = timeline[entry_pos]
    entry_time = _parse(entry["received_utc"])
    entry_q = float(entry["pool_quote_reserves"])

    mfe = -math.inf
    mae = math.inf
    mfe_s = 0.0
    mae_s = 0.0
    final_ret: float | None = None
    steps = 0

    first_sell_slot: int | None = None
    first_sell_s: float | None = None
    target_sell_next_slot_ret: float | None = None

    liq_drop_30_s: float | None = None
    liq_drop_30_next_slot_ret: float | None = None
    liq_drop_30_slot: int | None = None

    for cand in timeline[entry_pos + 1:exit_pos + 1]:
        ret = _round_trip_return(entry, cand, notional_quote, fallback_fee_bps)
        if ret is None or not math.isfinite(ret):
            continue
        elapsed = (_parse(cand["received_utc"]) - entry_time).total_seconds()
        steps += 1
        final_ret = ret
        if ret > mfe:
            mfe = ret
            mfe_s = elapsed
        if ret < mae:
            mae = ret
            mae_s = elapsed

        slot = cand.get("slot")
        if first_sell_slot is not None and target_sell_next_slot_ret is None and isinstance(slot, int) and slot >= first_sell_slot + 1:
            target_sell_next_slot_ret = ret
        if first_sell_slot is None and target_wallet and cand.get("user") == target_wallet and cand.get("event_type") == "sell":
            if isinstance(slot, int):
                first_sell_slot = slot
                first_sell_s = elapsed

        if liq_drop_30_slot is not None and liq_drop_30_next_slot_ret is None and isinstance(slot, int) and slot >= liq_drop_30_slot + 1:
            liq_drop_30_next_slot_ret = ret
        if liq_drop_30_slot is None and entry_q > 0 and float(cand["pool_quote_reserves"]) <= 0.70 * entry_q:
            if isinstance(slot, int):
                liq_drop_30_slot = slot
                liq_drop_30_s = elapsed

    if steps == 0 or final_ret is None:
        return None
    return {
        "steps": steps,
        "final_net_return": final_ret,
        "mfe": mfe,
        "mae": mae,
        "time_to_mfe_s": mfe_s,
        "time_to_mae_s": mae_s,
        "mfe_before_mae": mfe_s < mae_s,
        "giveback": mfe - final_ret,
        "target_sold": first_sell_slot is not None,
        "target_first_sell_s": first_sell_s,
        "target_sell_next_slot_ret": target_sell_next_slot_ret,
        "liq_drop_30_triggered": liq_drop_30_slot is not None,
        "liq_drop_30_s": liq_drop_30_s,
        "liq_drop_30_next_slot_ret": liq_drop_30_next_slot_ret,
    }


def summarize_group(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    if n == 0:
        return {"count": 0}
    mfes = [r["mfe"] for r in rows]
    maes = [r["mae"] for r in rows]
    finals = [r["final_net_return"] for r in rows]
    givebacks = [r["giveback"] for r in rows]
    target_sold = [r for r in rows if r["target_sold"]]
    target_sell_rets = [r["target_sell_next_slot_ret"] for r in target_sold if r["target_sell_next_slot_ret"] is not None]
    liq30 = [r for r in rows if r["liq_drop_30_triggered"]]
    liq30_rets = [r["liq_drop_30_next_slot_ret"] for r in liq30 if r["liq_drop_30_next_slot_ret"] is not None]
    return {
        "count": n,
        "steps_median": statistics.median(r["steps"] for r in rows),
        "final_net_return": _stats(finals),
        "mfe": _stats(mfes),
        "mae": _stats(maes),
        "giveback": _stats(givebacks),
        "time_to_mfe_s": _stats([r["time_to_mfe_s"] for r in rows]),
        "time_to_mae_s": _stats([r["time_to_mae_s"] for r in rows]),
        "mfe_buckets": {
            "never_positive_mfe_le_0": sum(v <= 0.0 for v in mfes),
            "mfe_gt_0": sum(v > 0.0 for v in mfes),
            "mfe_ge_1pct": sum(v >= 0.01 for v in mfes),
            "mfe_ge_2pct": sum(v >= 0.02 for v in mfes),
            "mfe_ge_5pct": sum(v >= 0.05 for v in mfes),
            "mfe_ge_10pct": sum(v >= 0.10 for v in mfes),
        },
        "mfe_before_mae_count": sum(r["mfe_before_mae"] for r in rows),
        "target_sell_diagnostics": {
            "target_sold_count": len(target_sold),
            "target_first_sell_s": _stats([r["target_first_sell_s"] for r in target_sold if r["target_first_sell_s"] is not None]),
            "next_slot_return_available": len(target_sell_rets),
            "next_slot_return": _stats(target_sell_rets),
            "improved_vs_final_count": sum(
                r["target_sell_next_slot_ret"] > r["final_net_return"]
                for r in target_sold
                if r["target_sell_next_slot_ret"] is not None
            ),
        },
        "liq_drop_30_diagnostics": {
            "triggered_count": len(liq30),
            "trigger_s": _stats([r["liq_drop_30_s"] for r in liq30 if r["liq_drop_30_s"] is not None]),
            "next_slot_return_available": len(liq30_rets),
            "next_slot_return": _stats(liq30_rets),
            "improved_vs_final_count": sum(
                r["liq_drop_30_next_slot_ret"] > r["final_net_return"]
                for r in liq30
                if r["liq_drop_30_next_slot_ret"] is not None
            ),
        },
    }


def _find_pos(timeline: list[dict[str, Any]], slot: int, received_utc: str, base_res: int, quote_res: int, start: int = 0) -> int:
    for i in range(start, len(timeline)):
        e = timeline[i]
        if (
            e.get("slot") == slot
            and e.get("received_utc") == received_utc
            and e.get("pool_base_reserves") == base_res
            and e.get("pool_quote_reserves") == quote_res
        ):
            return i
    raise ValueError(f"evento não encontrado na timeline: slot={slot} time={received_utc}")


def run(base: Path) -> dict[str, Any]:
    campaign = base / "2026-12-09-accumulation-campaign"
    analysis = base / "2026-12-14-accumulation-partial-audit"
    scope = json.loads((analysis / "scope.json").read_text())
    metadata_path = analysis / "metadata.json"
    metadata = json.loads(metadata_path.read_text())["metadata"]
    inputs = {str(metadata_path): sha(metadata_path)}
    notional_quote = 0.1 * LAMPORTS_PER_SOL

    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_window: list[dict[str, Any]] = []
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

        events = load_events(event_path)
        normalized = normalize_events(events)
        normalized, _ = orient_events(normalized, metadata)
        normalized = [e for e in normalized if e.get("quote_mint") == WSOL and _valid(e)]
        by_pool: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for e in normalized:
            by_pool[e["pool"]].append(e)
        for timeline in by_pool.values():
            timeline.sort(key=lambda item: (_parse(item["received_utc"]), item.get("_index", 0)))

        win_rows: list[dict[str, Any]] = []
        for t in payload["classes"]["A0"]["trades"]:
            status = t.get("status")
            if status not in ("priced", "last_known"):
                unmatched += 1
                continue
            timeline = by_pool[t["pool"]]
            entry_pos = _find_pos(
                timeline, t["entry_slot"], t["entry_time"],
                t["entry_base_reserve_raw"], t["entry_quote_reserve_raw"],
            )
            exit_pos = _find_pos(
                timeline, t["exit_slot"], t["exit_time"],
                t["exit_base_reserve_raw"], t["exit_quote_reserve_raw"],
                start=entry_pos + 1,
            )
            traj = analyze_trajectory(timeline, entry_pos, exit_pos, t.get("wallet"), notional_quote, 50.0)
            if traj is None:
                unmatched += 1
                continue
            if abs(traj["final_net_return"] - float(t["net_return"])) > 1e-9:
                raise ValueError(f"retorno final divergente em W{number:02d} {t['signature']}")
            group_key = "last_known" if status == "last_known" else ("priced_loss" if t["net_return"] < 0 else "priced_nonloss")
            row = {"window": number, "pool": t["pool"], "signature": t["signature"], "group": group_key, **traj}
            buckets[group_key].append(row)
            if status == "priced":
                buckets["all_priced"].append(row)
            buckets["all_matched"].append(row)
            win_rows.append(row)

        by_window.append({
            "window": number,
            "matched": len(win_rows),
            "priced_loss_mfe_median": statistics.median(r["mfe"] for r in win_rows if r["group"] == "priced_loss") if any(r["group"] == "priced_loss" for r in win_rows) else None,
            "all_matched_mfe_median": statistics.median(r["mfe"] for r in win_rows) if win_rows else None,
            "all_matched_mae_median": statistics.median(r["mae"] for r in win_rows) if win_rows else None,
            "all_matched_giveback_median": statistics.median(r["giveback"] for r in win_rows) if win_rows else None,
        })

    return {
        "scope": "W02-W08_A0_h300_intraposition_trajectories",
        "source_sha256": inputs,
        "notional_sol": 0.1,
        "unmatched_signals_excluded": unmatched,
        "groups": {k: summarize_group(buckets[k]) for k in ("all_matched", "all_priced", "priced_loss", "priced_nonloss", "last_known")},
        "windows": by_window,
        "limitations": [
            "MFE e MAE são diagnósticos retrospectivos; não representam retorno capturável por regra online",
            "retornos intraposição usam o mesmo modelo aproximado de produto constante e taxas do harness, cuja auditoria de execução encontrou lacunas em alguns formatos",
            "saídas por venda do alvo ou queda de 30% de reserva são medidas no próximo slot observado, sem custo adicional de rede/tip ou reação adversarial",
            "qualquer regra de saída motivada por este diagnóstico exige validação fora da amostra em dados novos",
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
    for name in ("all_matched", "priced_loss", "priced_nonloss", "last_known"):
        g = result["groups"][name]
        print(json.dumps({
            "group": name,
            "count": g["count"],
            "mfe_median": g["mfe"]["median"],
            "mae_median": g["mae"]["median"],
            "giveback_median": g["giveback"]["median"],
            "mfe_buckets": g["mfe_buckets"],
        }, ensure_ascii=False))


if __name__ == "__main__":
    main()
