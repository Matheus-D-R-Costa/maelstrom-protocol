"""Offline diagnostic of observed PumpSwap amounts and partial A0 losses."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from tools.p0_pumpswap.accumulation_harness import _round_trip_return
from tools.p0_pumpswap.adapter import normalize_record
from tools.p0_pumpswap.risk_scenarios import Policy, replay


def gross_quote(kind: str, base_amount: int, base_reserve: int, quote_reserve: int) -> float | None:
    if kind not in ("buy", "sell") or min(base_amount, base_reserve, quote_reserve) <= 0:
        return None
    denominator = base_reserve - base_amount if kind == "buy" else base_reserve + base_amount
    return quote_reserve * base_amount / denominator if denominator > 0 else None


def analyze_trade(trade: dict) -> str:
    if trade.get("status") != "priced":
        return str(trade.get("status", "unknown"))
    value = trade.get("net_return")
    if not isinstance(value, (int, float)) or not math.isfinite(value):
        return "unpriced_invalid"
    return "priced_loss" if value < 0 else "priced_nonloss"


def classify_priced_loss(trade: dict, has_withdraw: bool) -> dict:
    """Decompose an observed priced loss into price move, friction drag, and liquidity drop."""
    gross = float(trade["gross_return"])
    net = float(trade["net_return"])
    entry_q = trade.get("entry_quote_reserve_raw")
    exit_q = trade.get("exit_quote_reserve_raw")
    reserve_ratio = (exit_q / entry_q) if isinstance(entry_q, (int, float)) and entry_q > 0 and isinstance(exit_q, (int, float)) else None
    return {
        "gross_negative": gross < 0,
        "turned_negative_by_friction": gross >= 0 and net < 0,
        "friction_drag": gross - net,
        "has_withdraw": has_withdraw,
        "quote_reserve_drop_90pct": reserve_ratio is not None and reserve_ratio <= 0.10,
    }


def build_portfolio_trade(row: dict, policy: Policy, mode: str) -> dict | None:
    """Convert an A0 trade row for sensitivity replay under explicit exit-uncertainty rules."""
    if not row.get("entry_time"):
        return None
    status = row.get("status")
    if mode == "priced_only_survivorship_diagnostic" and status != "priced":
        return None
    start = datetime.fromisoformat(row["entry_time"]).timestamp()
    end = max(
        datetime.fromisoformat(row[k]).timestamp()
        for k in ("target_exit_time", "exit_time")
        if row.get(k)
    )
    reserve = row.get("entry_quote_reserve_raw")
    reprice_statuses = {"priced"} if mode == "stress_uncertain_100pct" else {"priced", "last_known"}
    value = -1.0
    if status in reprice_statuses:
        events = []
        for prefix in ("entry", "exit"):
            events.append({
                "pool_base_reserves": row[f"{prefix}_base_reserve_raw"],
                "pool_quote_reserves": row[f"{prefix}_quote_reserve_raw"],
                "lp_fee_basis_points": row[f"{prefix}_fee_bps"],
                "protocol_fee_basis_points": 0,
                "native_event_type": row.get(f"{prefix}_native_event_type"),
            })
        computed = _round_trip_return(events[0], events[1], policy.position / policy.brl_per_sol * 1e9, 50)
        if computed is None:
            raise ValueError("não foi possível reprecificar a operação na sensibilidade")
        value = computed
    return {
        "start": start,
        "end": end,
        "pool": row["pool"],
        "id": f"{row.get('window', '')}:{row['signal_index']}",
        "return": value,
        "status": status,
        "depth_ok": reserve is not None and policy.position / policy.brl_per_sol * 1e9 <= 0.01 * reserve,
    }


def sha(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def median(values: list[float]) -> float | None:
    return statistics.median(values) if values else None


def run(base: Path) -> dict:
    campaign = base / "2026-12-09-accumulation-campaign"
    analysis = base / "2026-12-14-accumulation-partial-audit"
    scope = json.loads((analysis / "scope.json").read_text())
    groups: dict[tuple, dict] = defaultdict(lambda: {
        "count": 0, "relative_errors": [], "user_quote_rel_errors": [],
        "identities": Counter(), "residual_bps": [], "example": None,
    })
    statuses = Counter()
    values: dict[str, list[float]] = defaultdict(list)
    worst: list[dict] = []
    loss_breakdown = Counter()
    loss_friction_drags: list[float] = []
    all_priced_friction_drags: list[float] = []
    nonloss_withdraw_count = 0
    last_known_returns: list[float] = []
    last_known_breakdown = Counter()
    all_a0_rows: list[dict] = []
    inputs = {}
    for number in range(2, 9):
        path = campaign / f"w{number:02d}-events.jsonl.gz"
        expected_hash = next(w["sha256"] for w in scope["windows"] if w["window"] == number)
        if sha(path) != expected_hash:
            raise ValueError(f"hash divergente: {path}")
        inputs[str(path)] = expected_hash
        withdrawals: dict[str, list[str]] = defaultdict(list)
        with gzip.open(path, "rt") as stream:
            for line in stream:
                e = json.loads(line)
                kind = e.get("event_type")
                if e.get("tx_err"):
                    continue
                if kind == "WithdrawEvent":
                    decoded = normalize_record(e)
                    if decoded.get("pool") and e.get("received_utc"):
                        withdrawals[decoded["pool"]].append(e["received_utc"])
                    continue
                if kind not in ("buy", "sell"):
                    continue
                q = e.get("quote_amount")
                predicted = gross_quote(kind, e.get("base_amount", 0), e.get("pool_base_reserves", 0), e.get("pool_quote_reserves", 0))
                if predicted is None or not isinstance(q, int) or q <= 0:
                    continue
                key = (kind, e.get("body_bytes"))
                group = groups[key]
                group["count"] += 1
                group["relative_errors"].append(abs(predicted - q) / q)
                identities = group["identities"]
                lp, protocol = e.get("lp_fee"), e.get("protocol_fee")
                with_fee, user = e.get("quote_amount_with_fee"), e.get("user_quote_amount")
                if isinstance(user, int) and user > 0:
                    group["user_quote_rel_errors"].append(abs(predicted - user) / user)
                if all(isinstance(x, int) for x in (lp, protocol, with_fee, user)):
                    identities["quote_equals_bound"] += q == e.get("bounded_quote_amount")
                    identities["with_fee_equals_quote_plus_lp"] += with_fee == q + lp
                    identities["with_fee_equals_quote_minus_lp"] += with_fee == q - lp
                    identities["user_below_quote"] += user < q
                    if kind == "sell" and with_fee == q - lp:
                        residual = with_fee - protocol - user
                        identities["positive_unexplained_fee_residual"] += residual > 0
                        group["residual_bps"].append(residual * 10000 / q)
                    elif kind == "buy" and with_fee == q + lp:
                        residual = user - with_fee - protocol
                        identities["positive_unexplained_fee_residual"] += residual > 0
                        group["residual_bps"].append(residual * 10000 / q)
                if group["example"] is None:
                    group["example"] = {k: e.get(k) for k in ("signature", "slot", "pool", "base_amount", "bounded_quote_amount", "quote_amount", "lp_fee", "protocol_fee", "quote_amount_with_fee", "user_quote_amount", "pool_base_reserves", "pool_quote_reserves")}
                    group["example"]["predicted_gross_quote_float"] = predicted
        trade_path = analysis / f"w{number:02d}-h300-final.json"
        payload = json.loads(trade_path.read_text())
        if payload["source_sha256"] != expected_hash:
            raise ValueError(f"artefato não corresponde à fonte: {trade_path}")
        inputs[str(trade_path)] = sha(trade_path)
        for t in payload["classes"]["A0"]["trades"]:
            all_a0_rows.append({**t, "window": number})
            status = analyze_trade(t)
            statuses[status] += 1
            entry_time, exit_time = t.get("entry_time"), t.get("exit_time")
            has_withdraw = bool(
                entry_time and exit_time
                and any(entry_time <= stamp <= exit_time for stamp in withdrawals.get(t["pool"], []))
            )
            if status in ("priced_loss", "priced_nonloss"):
                values[status].append(t["net_return"])
                all_priced_friction_drags.append(float(t["gross_return"]) - float(t["net_return"]))
                if status == "priced_loss":
                    info = classify_priced_loss(t, has_withdraw)
                    loss_friction_drags.append(info["friction_drag"])
                    for flag in ("gross_negative", "turned_negative_by_friction", "has_withdraw", "quote_reserve_drop_90pct"):
                        loss_breakdown[flag] += int(info[flag])
                    worst.append({"window": number, "has_withdraw": has_withdraw, **{k: t.get(k) for k in ("signature", "pool", "wallet", "signal_time", "entry_time", "exit_time", "target_exit_time", "gross_return", "net_return", "entry_fee_bps", "exit_fee_bps", "entry_base_reserve_raw", "entry_quote_reserve_raw", "exit_base_reserve_raw", "exit_quote_reserve_raw")}})
                elif has_withdraw:
                    nonloss_withdraw_count += 1
            elif status == "last_known" and isinstance(t.get("net_return"), (int, float)):
                net = float(t["net_return"])
                last_known_returns.append(net)
                info = classify_priced_loss(t, has_withdraw)
                last_known_breakdown["negative"] += int(net < 0)
                last_known_breakdown["at_most_minus_50pct"] += int(net <= -0.50)
                last_known_breakdown["at_most_minus_90pct"] += int(net <= -0.90)
                last_known_breakdown["has_withdraw"] += int(info["has_withdraw"])
                last_known_breakdown["quote_reserve_drop_90pct"] += int(info["quote_reserve_drop_90pct"])
    output_groups = []
    for (kind, size), g in sorted(groups.items(), key=lambda kv: -kv[1]["count"]):
        errors = g.pop("relative_errors")
        user_errors = g.pop("user_quote_rel_errors")
        residuals = g.pop("residual_bps")
        output_groups.append({"event_type": kind, "body_bytes": size, **g,
                              "median_abs_relative_error": median(errors),
                              "median_abs_relative_error_vs_user_quote": median(user_errors),
                              "fee_identity_comparable_count": len(residuals),
                              "median_residual_bps": median(residuals),
                              "within_1pct": sum(v <= .01 for v in errors),
                              "within_01pct": sum(v <= .001 for v in errors),
                              "user_quote_within_1pct": sum(v <= .01 for v in user_errors)})
    sensitivity = {}
    for mode in ("stress_uncertain_100pct", "last_known_observed_stress_missing", "priced_only_survivorship_diagnostic"):
        mode_results = {}
        for network in (0.0, 1.8):
            net_results = {}
            for guarded in (False, True):
                policy = Policy(900, network, enforce_loss_budget=guarded)
                converted = [c for row in all_a0_rows if (c := build_portfolio_trade(row, policy, mode)) is not None]
                net_results["candidate_loss_budget" if guarded else "D005_trigger"] = replay(converted, policy)
            mode_results[str(network)] = net_results
        sensitivity[mode] = mode_results
    losses = values["priced_loss"]
    wins = values["priced_nonloss"]
    return {"scope": "W02-W08_sucesso_onchain_eventos_nativos; A0_h300_precificado",
            "source_sha256": inputs, "method": "comparação diagnóstica float de quote bruto contra curva de produto constante, decomposição de perdas A0 e sensibilidade de portfólio a saídas incertas; não valida fee, tipo de instrução nem execução",
            "groups": output_groups, "a0_status_counts": dict(statuses),
            "priced_loss_count": len(losses), "priced_nonloss_count": len(wins),
            "priced_loss_median": median(losses), "priced_nonloss_median": median(wins),
            "priced_loss_mean": statistics.fmean(losses) if losses else None,
            "priced_nonloss_mean": statistics.fmean(wins) if wins else None,
            "priced_losses_at_most_minus_10pct": sum(x <= -.10 for x in losses),
            "priced_losses_at_most_minus_50pct": sum(x <= -.50 for x in losses),
            "priced_loss_decomposition": {
                **dict(loss_breakdown),
                "nonloss_with_withdraw": nonloss_withdraw_count,
                "priced_loss_friction_drag_median": median(loss_friction_drags),
                "priced_loss_friction_drag_mean": statistics.fmean(loss_friction_drags) if loss_friction_drags else None,
                "all_priced_friction_drag_median": median(all_priced_friction_drags),
                "all_priced_friction_drag_mean": statistics.fmean(all_priced_friction_drags) if all_priced_friction_drags else None,
            },
            "last_known_diagnostics": {
                "count": len(last_known_returns),
                "median_net_return": median(last_known_returns),
                "mean_net_return": statistics.fmean(last_known_returns) if last_known_returns else None,
                **dict(last_known_breakdown),
            },
            "portfolio_uncertainty_sensitivity": sensitivity,
            "worst_20_priced_losses": sorted(worst, key=lambda x: x["net_return"])[:20],
            "limitations": ["comparação com o mesmo evento não equivale a validação independente da transação",
                            "estado da vault só foi comprovado em 3 buys de outra amostra",
                            "último estado, missing e outliers não são classificados como perdas observadas",
                            "priced_only_survivorship_diagnostic exclui saídas incertas e tem viés de sobrevivência; não é executável",
                            "causa econômica da perda não é identificável apenas pela trajetória"]}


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
    print(json.dumps({k: result[k] for k in ("a0_status_counts", "priced_loss_count", "priced_nonloss_count", "priced_loss_median", "priced_nonloss_median", "priced_losses_at_most_minus_10pct", "priced_losses_at_most_minus_50pct")}, indent=2))


if __name__ == "__main__":
    main()
