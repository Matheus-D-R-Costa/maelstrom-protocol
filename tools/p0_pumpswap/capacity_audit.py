"""Offline economic capacity audit for A0 (W02-W08) across position sizes, fees, and OPEX.

Evaluates whether any trade size survives modeled DEX fees, constant-product impact,
network costs, and monthly OPEX under D-005 proportions. Diagnostic only; does not
authorize capital or change D-005/D-006.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from datetime import datetime
from pathlib import Path
from typing import Any

from tools.p0_pumpswap.accumulation_harness import LAMPORTS_PER_SOL, _round_trip_return
from tools.p0_pumpswap.execution_audit import build_portfolio_trade
from tools.p0_pumpswap.risk_scenarios import Policy, replay

BRL_PER_SOL_HYPOTHESIS = 900.0
POSITION_SIZES_BRL = (50.0, 150.0, 500.0, 1500.0, 5000.0)
NETWORK_COSTS_BRL = (0.0, 0.02, 0.50, 1.80, 5.00)
MONTHLY_OPEX_BRL = (0.0, 100.0, 600.0, 2750.0)


def sha(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def reprice_trade(row: dict[str, Any], notional_lamports: float, extra_roundtrip_bps: float = 0.0) -> float | None:
    """Reprice an A0 trade at a target notional with optional extra round-trip fee stress."""
    events = []
    for prefix in ("entry", "exit"):
        events.append({
            "pool_base_reserves": row[f"{prefix}_base_reserve_raw"],
            "pool_quote_reserves": row[f"{prefix}_quote_reserve_raw"],
            "lp_fee_basis_points": row[f"{prefix}_fee_bps"],
            "protocol_fee_basis_points": 0,
            "native_event_type": row.get(f"{prefix}_native_event_type"),
        })
    base_ret = _round_trip_return(events[0], events[1], notional_lamports, 50.0)
    if base_ret is None or not math.isfinite(base_ret):
        return None
    if extra_roundtrip_bps <= 0:
        return base_ret
    # Extra fee stress (e.g. unmodeled creator fee) applied multiplicatively to gross proceeds.
    return max(-1.0, (1.0 + base_ret) * (1.0 - extra_roundtrip_bps / 10_000.0) - 1.0)


def opex_breakeven_table(bankrolls_brl: tuple[float, ...], opex_brl: tuple[float, ...]) -> list[dict[str, Any]]:
    """Compute required monthly net return (%) on bankroll solely to cover monthly OPEX."""
    rows = []
    for bankroll in bankrolls_brl:
        entry: dict[str, Any] = {"bankroll_brl": bankroll, "position_brl_10pct": bankroll * 0.10}
        entry["required_monthly_return_pct_by_opex"] = {
            f"opex_{int(opex)}_brl": round((opex / bankroll) * 100.0, 4) for opex in opex_brl
        }
        rows.append(entry)
    return rows


def scale_policy(position_brl: float, network_cost_brl: float, brl_per_sol: float, enforce_loss_budget: bool) -> Policy:
    """Create a D-005-proportional Policy (10% position, Kmax=3, 70% reserve, 10% daily, 20% hard kill)."""
    bankroll = position_brl * 10.0
    return Policy(
        brl_per_sol=brl_per_sol,
        network_roundtrip_brl=network_cost_brl,
        bankroll=bankroll,
        position=position_brl,
        max_positions=3,
        exposure=position_brl * 3.0,
        daily_loss=position_brl,
        hard_loss=position_brl * 2.0,
        reserve=bankroll * 0.70,
        enforce_loss_budget=enforce_loss_budget,
    )


def run(base: Path) -> dict[str, Any]:
    analysis = base / "2026-12-14-accumulation-partial-audit"
    scope = json.loads((analysis / "scope.json").read_text())
    inputs = {}
    all_a0_rows: list[dict[str, Any]] = []

    for number in range(2, 9):
        expected_hash = next(w["sha256"] for w in scope["windows"] if w["window"] == number)
        trade_path = analysis / f"w{number:02d}-h300-final.json"
        payload = json.loads(trade_path.read_text())
        if payload["source_sha256"] != expected_hash:
            raise ValueError(f"artefato não corresponde à fonte: {trade_path}")
        inputs[str(trade_path)] = sha(trade_path)
        for t in payload["classes"]["A0"]["trades"]:
            all_a0_rows.append({**t, "window": number})

    matched = [r for r in all_a0_rows if r.get("status") in ("priced", "last_known")]
    priced = [r for r in matched if r["status"] == "priced"]

    # 1. Per-trade repricing & depth curve by position size
    size_curve = []
    for pos_brl in POSITION_SIZES_BRL:
        q_sol = pos_brl / BRL_PER_SOL_HYPOTHESIS
        q_lamports = q_sol * LAMPORTS_PER_SOL
        depth_ok_all = 0
        all_rets: list[float] = []
        priced_rets: list[float] = []
        drags: list[float] = []
        priced_rets_plus30: list[float] = []
        priced_rets_plus95: list[float] = []

        for r in matched:
            res_q = r.get("entry_quote_reserve_raw")
            if isinstance(res_q, (int, float)) and q_lamports <= 0.01 * res_q:
                depth_ok_all += 1
            ret = reprice_trade(r, q_lamports, 0.0)
            if ret is None:
                continue
            all_rets.append(ret)
            if r["status"] == "priced":
                priced_rets.append(ret)
                drags.append(float(r["gross_return"]) - ret)
                r30 = reprice_trade(r, q_lamports, 30.0)
                r95 = reprice_trade(r, q_lamports, 95.0)
                if r30 is not None:
                    priced_rets_plus30.append(r30)
                if r95 is not None:
                    priced_rets_plus95.append(r95)

        size_curve.append({
            "position_brl": pos_brl,
            "bankroll_brl_d005_10x": pos_brl * 10.0,
            "notional_sol": q_sol,
            "depth_ok_1pct_count": depth_ok_all,
            "depth_ok_1pct_rate": depth_ok_all / len(matched) if matched else 0.0,
            "all_matched_median": statistics.median(all_rets),
            "all_matched_mean": statistics.fmean(all_rets),
            "priced_median": statistics.median(priced_rets),
            "priced_mean": statistics.fmean(priced_rets),
            "priced_median_plus_30bps_fee_stress": statistics.median(priced_rets_plus30),
            "priced_median_plus_95bps_fee_stress": statistics.median(priced_rets_plus95),
            "priced_friction_drag_median": statistics.median(drags),
            "priced_friction_drag_mean": statistics.fmean(drags),
            "network_cost_pct_of_position": {
                f"net_{c:.2f}_brl": round((c / pos_brl) * 100.0, 4) for c in NETWORK_COSTS_BRL
            },
        })

    # 2. Chronological portfolio replay across bankroll scales (D-005 proportions)
    portfolio_scaling = []
    for pos_brl in POSITION_SIZES_BRL:
        scale_entry: dict[str, Any] = {
            "position_brl": pos_brl,
            "bankroll_brl": pos_brl * 10.0,
            "scenarios": {},
        }
        for mode in ("stress_uncertain_100pct", "last_known_observed_stress_missing"):
            mode_out = {}
            for net_brl in (0.0, 0.02, 1.80):
                net_out = {}
                for guarded in (False, True):
                    policy = scale_policy(pos_brl, net_brl, BRL_PER_SOL_HYPOTHESIS, guarded)
                    converted = [c for row in all_a0_rows if (c := build_portfolio_trade(row, policy, mode)) is not None]
                    rep = replay(converted, policy)
                    net_out["candidate_loss_budget" if guarded else "D005_trigger"] = {
                        "accepted": rep["accepted"],
                        "skipped_depth": rep["skipped"].get("entry_depth_proxy", 0),
                        "final_brl": round(rep["final_brl"], 2),
                        "pnl_brl": round(rep["pnl_brl"], 2),
                        "pnl_pct": round((rep["pnl_brl"] / policy.bankroll) * 100.0, 4),
                        "max_drawdown_pct": round((rep["max_realized_drawdown_brl"] / policy.bankroll) * 100.0, 4),
                        "hard_kill": rep["hard_kill_triggered"],
                        "fixed_costs_paid_brl": round(rep["fixed_costs_paid_brl"], 2),
                    }
                mode_out[f"net_{net_brl:.2f}_brl"] = net_out
            scale_entry["scenarios"][mode] = mode_out
        portfolio_scaling.append(scale_entry)

    # 3. Effective opportunity rate
    effective_minutes = 7 * 15  # 7 windows x (20 min - 5 min warmup)
    return {
        "scope": "W02-W08_A0_h300_economic_capacity_and_opex",
        "source_sha256": inputs,
        "assumptions": {
            "brl_per_sol_hypothesis": BRL_PER_SOL_HYPOTHESIS,
            "d005_proportions": "position=10% bankroll, Kmax=3, reserve=70%, daily_loss=10%, hard_kill=20%",
            "effective_post_warmup_minutes_observed": effective_minutes,
            "total_a0_signals": len(all_a0_rows),
            "matched_a0_signals": len(matched),
            "priced_a0_signals": len(priced),
            "signals_per_effective_minute": len(all_a0_rows) / effective_minutes,
            "theoretical_max_trades_per_hour_kmax3_h5m": 3 * (60 / 5),
        },
        "opex_breakeven": opex_breakeven_table(tuple(p * 10.0 for p in POSITION_SIZES_BRL), MONTHLY_OPEX_BRL),
        "size_impact_curve": size_curve,
        "portfolio_scaling_w02_w08": portfolio_scaling,
        "limitations": [
            "R$900/SOL e faixas de OPEX/rede são hipóteses paramétricas de planejamento, não cotações medidas",
            "reprecificação usa a mesma aproximação de produto constante e taxas do harness, sem modelar reação adversarial ou custos de falha",
            "o estresse +30/+95 bps é diagnóstico paramétrico motivado pela auditoria de execução da Frente 1, não distribuição exata de taxa de criador",
            "sete janelas de 20 min em 36 h não permitem extrapolar frequência mensal nem retorno anual composto",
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
    for row in result["size_impact_curve"]:
        print(json.dumps({
            "pos_brl": row["position_brl"],
            "depth_ok_rate": round(row["depth_ok_1pct_rate"], 4),
            "all_med": round(row["all_matched_median"], 5),
            "priced_med": round(row["priced_median"], 5),
            "priced_med_p95": round(row["priced_median_plus_95bps_fee_stress"], 5),
            "drag_med": round(row["priced_friction_drag_median"], 5),
        }))


if __name__ == "__main__":
    main()
