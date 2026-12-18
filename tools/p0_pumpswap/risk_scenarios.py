"""Offline D-005 portfolio replay and conditional window-block scenarios.

Frequencies describe the supplied blocks and stresses, not real ruin probabilities.
"""

from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import math
import random
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from tools.p0_pumpswap.accumulation_harness import _round_trip_return


@dataclass(frozen=True)
class Policy:
    brl_per_sol: float
    network_roundtrip_brl: float
    bankroll: float = 500.0
    position: float = 50.0
    max_positions: int = 3
    exposure: float = 150.0
    daily_loss: float = 50.0
    hard_loss: float = 100.0
    reserve: float = 350.0
    tip_roundtrip_brl: float = 0.0
    failed_attempt_cost_brl: float = 0.0
    account_setup_cost_brl: float = 0.0
    enforce_loss_budget: bool = False

    def __post_init__(self):
        values = asdict(self)
        if any(not math.isfinite(v) for v in values.values()):
            raise ValueError("parâmetros devem ser finitos")
        cost_fields = ("network_roundtrip_brl", "tip_roundtrip_brl", "failed_attempt_cost_brl", "account_setup_cost_brl")
        if any(values[k] < 0 for k in cost_fields):
            raise ValueError("custos devem ser não negativos")
        if any(values[k] <= 0 for k in values if k not in (*cost_fields, "enforce_loss_budget")):
            raise ValueError("limites devem ser positivos")
        if self.position > self.exposure or self.reserve + self.exposure > self.bankroll:
            raise ValueError("posição, exposição e reserva incompatíveis")


def replay(trades: list[dict], policy: Policy) -> dict:
    """Replay entry/exit events; MTM between observations is unavailable."""
    cash = policy.bankroll
    open_positions: list[tuple] = []
    pools: set[str] = set()
    daily: dict[int, float] = {}
    paused_days: set[int] = set()
    peak = cash
    max_drawdown = max_open = worst_open_loss = 0.0
    hard_kill = False
    accepted = 0
    skipped: dict[str, int] = {}
    exit_fee = (policy.network_roundtrip_brl + policy.tip_roundtrip_brl) / 2
    entry_fee = exit_fee + policy.failed_attempt_cost_brl + policy.account_setup_cost_brl
    costs_paid = 0.0

    def mark(day: int) -> None:
        nonlocal peak, max_drawdown, hard_kill, worst_open_loss
        # Nominal open principal is not an executable mark-to-market valuation.
        equity = cash + len(open_positions) * policy.position
        peak = max(peak, equity)
        max_drawdown = max(max_drawdown, peak - equity)
        worst_open_loss = max(worst_open_loss, policy.bankroll - cash + len(open_positions) * exit_fee)
        if policy.bankroll - equity >= policy.hard_loss - 1e-9:
            hard_kill = True
        if daily.get(day, 0.0) <= -policy.daily_loss:
            paused_days.add(day)

    def settle(until: float) -> None:
        nonlocal cash, costs_paid
        while open_positions and open_positions[0][0] <= until:
            end, _, pool, result = heapq.heappop(open_positions)
            cash += policy.position * (1 + result) - exit_fee
            costs_paid += exit_fee
            pools.remove(pool)
            day = int(end // 86400)
            daily[day] = daily.get(day, 0.0) + policy.position * result - exit_fee
            mark(day)

    for sequence, trade in enumerate(sorted(trades, key=lambda t: (t["start"], t.get("id", "")))):
        start = float(trade["start"])
        end = float(trade["end"])
        result = float(trade["return"])
        if not all(math.isfinite(x) for x in (start, end, result)) or end < start or result < -1:
            raise ValueError("operação inválida")
        settle(start)
        day = int(start // 86400)
        reason = None
        if hard_kill:
            reason = "hard_kill"
        elif day in paused_days:
            reason = "daily_pause"
        elif trade["pool"] in pools:
            reason = "pool_already_open"
        elif len(open_positions) >= policy.max_positions:
            reason = "max_positions"
        elif (len(open_positions) + 1) * policy.position > policy.exposure:
            reason = "exposure"
        elif (policy.enforce_loss_budget and policy.bankroll - cash + policy.position + entry_fee
              + (len(open_positions) + 1) * exit_fee > policy.hard_loss + 1e-9):
            reason = "loss_budget"
        elif cash - policy.position - entry_fee < policy.reserve + (len(open_positions) + 1) * exit_fee:
            reason = "cash_reserve"
        elif trade.get("depth_ok") is False:
            reason = "entry_depth_proxy"
        if reason:
            skipped[reason] = skipped.get(reason, 0) + 1
            continue
        cash -= policy.position + entry_fee
        costs_paid += entry_fee
        daily[day] = daily.get(day, 0.0) - entry_fee
        heapq.heappush(open_positions, (end, sequence, trade["pool"], result))
        pools.add(trade["pool"])
        accepted += 1
        max_open = max(max_open, len(open_positions) * policy.position)
        mark(day)
    settle(float("inf"))
    return {
        "final_brl": cash, "pnl_brl": cash - policy.bankroll,
        "max_realized_drawdown_brl": max_drawdown,
        "worst_loss_if_open_positions_zero_brl": worst_open_loss,
        "hard_kill_triggered": hard_kill, "accepted": accepted,
        "max_open_notional_brl": max_open, "skipped": skipped,
        "fixed_costs_paid_brl": costs_paid,
    }


def window_trades(payload: dict, arm: str, policy: Policy) -> list[dict]:
    if payload.get("analysis_version") != "orientation-units-v2":
        raise ValueError("recalcule os dados com orientation-units-v2")
    rows = payload["classes"][arm]["trades"]
    entries = [r for r in rows if r.get("entry_time")]
    if not entries:
        return []
    origin = min(datetime.fromisoformat(r["signal_time"]).timestamp() for r in rows)
    result = []
    for row in entries:
        start = datetime.fromisoformat(row["entry_time"]).timestamp() - origin
        # Never release capital early because the final price observation is stale.
        end = max(datetime.fromisoformat(row[k]).timestamp() - origin
                  for k in ("target_exit_time", "exit_time") if row.get(k))
        value = -1.0
        reserve = row.get("entry_quote_reserve_raw")
        if row["status"] == "priced":
            events = []
            for prefix in ("entry", "exit"):
                events.append({
                    "pool_base_reserves": row[f"{prefix}_base_reserve_raw"],
                    "pool_quote_reserves": row[f"{prefix}_quote_reserve_raw"],
                    "lp_fee_basis_points": row[f"{prefix}_fee_bps"],
                    "protocol_fee_basis_points": 0,
                    "native_event_type": row.get(f"{prefix}_native_event_type"),
                })
            value = _round_trip_return(events[0], events[1], policy.position / policy.brl_per_sol * 1e9, 50)
            if value is None:
                raise ValueError("não foi possível reprecificar a operação")
        result.append({
            "start": start, "end": end, "pool": row["pool"], "id": str(row["signal_index"]),
            "return": value,
            "depth_ok": reserve is not None and policy.position / policy.brl_per_sol * 1e9 <= 0.01 * reserve,
        })
    return result


def block_scenarios(windows: list[list[dict]], policy: Policy, paths: int = 1000,
                    horizon_windows: int = 12, block_windows: int = 2, seed: int = 20261209) -> dict:
    if len(windows) < 3 or not 1 <= block_windows <= len(windows):
        raise ValueError("bootstrap exige pelo menos 3 janelas e bloco válido")
    if paths < 1 or horizon_windows < 1:
        raise ValueError("número de trajetórias e horizonte devem ser positivos")
    rng = random.Random(seed)
    outcomes = []
    for _ in range(paths):
        sample: list[dict] = []
        count = 0
        while count < horizon_windows:
            start = rng.randrange(len(windows) - block_windows + 1)
            for window in windows[start:start + block_windows]:
                if count >= horizon_windows:
                    break
                for trade in window:
                    sample.append({**trade, "start": trade["start"] + count * 21600,
                                   "end": trade["end"] + count * 21600})
                count += 1
        outcomes.append(replay(sample, policy))
    finals = sorted(r["final_brl"] for r in outcomes)
    return {
        "paths": paths, "seed": seed, "observed_windows": len(windows),
        "block_windows": block_windows, "horizon_windows": horizon_windows,
        "conditional_hard_kill_frequency": sum(r["hard_kill_triggered"] for r in outcomes) / paths,
        "final_brl_p05": finals[int((paths - 1) * .05)],
        "final_brl_median": finals[(paths - 1) // 2],
        "final_brl_p95": finals[int((paths - 1) * .95)],
        "interpretation": "frequência condicional ao cenário; não probabilidade real de ruína",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, action="append", required=True,
                        help="janelas v2 distintas em ordem cronológica")
    parser.add_argument("--arm", choices=("A0", "FLOW", "B0", "B1"), default="A0")
    parser.add_argument("--brl-per-sol", type=float, required=True)
    parser.add_argument("--network-cost-brl", type=float, required=True)
    parser.add_argument("--tips-brl", type=float, default=0, help="hipótese por ciclo, não somar de novo à rede")
    parser.add_argument("--failed-attempt-cost-brl", type=float, default=0, help="custos de falhas/retries por operação aceita")
    parser.add_argument("--account-setup-cost-brl", type=float, default=0, help="rent/setup sem restituição presumida")
    parser.add_argument("--enforce-loss-budget", action="store_true", help="cenário candidato; não altera D-005")
    parser.add_argument("--paths", type=int, default=0, help="0 faz apenas replay; bootstrap exige 3 janelas")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if len({p.resolve() for p in args.input}) != len(args.input):
        parser.error("não repita a mesma janela")
    payloads = [json.loads(p.read_text()) for p in args.input]
    hashes = [p["source_sha256"] for p in payloads]
    if len(set(hashes)) != len(hashes):
        parser.error("fontes repetidas não são janelas independentes")
    policy = Policy(args.brl_per_sol, args.network_cost_brl, tip_roundtrip_brl=args.tips_brl,
                    failed_attempt_cost_brl=args.failed_attempt_cost_brl,
                    account_setup_cost_brl=args.account_setup_cost_brl,
                    enforce_loss_budget=args.enforce_loss_budget)
    windows = [window_trades(p, args.arm, policy) for p in payloads]
    result = {
        "scenario_version": 2,
        "code_sha256": {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                        for name in ("risk_scenarios.py", "accumulation_harness.py")},
        "policy": asdict(policy), "arm": args.arm, "source_sha256": hashes,
        "scenario": "candidate_pretrade_loss_budget" if policy.enforce_loss_budget else "D005_trigger_replay",
        "window_replays": [replay(w, policy) for w in windows],
        "stress_all_open_zero_brl": policy.position * policy.max_positions,
        "limitations": [
            "cenários exploratórios; não estimativa de rentabilidade nem autorização de capital",
            "câmbio e custo de rede fornecidos pelo usuário; não são preços medidos",
            "censura, outliers e last_known tratados como perda integral no estresse",
            "limites de perda observados na realização; sem marcação executável intraposição",
            "reserva de quote é proxy; não comprova profundidade executável de D-005",
            "gaps podem ultrapassar R$100 antes do kill-switch; três posições arriscam R$150",
            "reserva prospectiva só limita perdas sob os custos fornecidos e perda máxima de 100% por posição",
            "valores extras omitidos são hipóteses zero, não comprovação de custo inexistente",
        ],
    }
    if args.paths:
        result["bootstrap"] = block_scenarios(windows, policy, paths=args.paths)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "limitations"}, indent=2))


if __name__ == "__main__":
    main()
