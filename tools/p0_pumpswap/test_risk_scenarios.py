import unittest

from tools.p0_pumpswap.risk_scenarios import Policy, block_scenarios, replay, window_trades


def trade(start, end, pool="p", value=0.0):
    return {"start": start, "end": end, "pool": pool, "return": value}


class PortfolioTests(unittest.TestCase):
    def test_candidate_loss_budget_reserves_open_notional_and_future_fees(self):
        trades = [trade(0, 60, str(i), -1) for i in range(3)]
        zero_fee = replay(trades, Policy(900, 0, enforce_loss_budget=True))
        self.assertEqual(zero_fee["accepted"], 2)
        self.assertEqual(zero_fee["final_brl"], 400)
        self.assertEqual(zero_fee["skipped"]["loss_budget"], 1)
        with_fees = replay(trades, Policy(900, 2, enforce_loss_budget=True))
        self.assertEqual(with_fees["accepted"], 1)
        self.assertEqual(with_fees["final_brl"], 448)
        self.assertLessEqual(with_fees["worst_loss_if_open_positions_zero_brl"], 100)

    def test_additional_costs_are_charged_once_and_reported(self):
        result = replay([trade(0, 60)], Policy(900, 2, tip_roundtrip_brl=4,
                         failed_attempt_cost_brl=3, account_setup_cost_brl=1))
        self.assertEqual(result["final_brl"], 490)
        self.assertEqual(result["fixed_costs_paid_brl"], 10)

    def test_fee_paid_once_per_side(self):
        result = replay([trade(0, 60)], Policy(900, 2))
        self.assertEqual(result["final_brl"], 498)

    def test_three_correlated_losses_can_exceed_hard_limit(self):
        events = [trade(0, 60, str(i), -1) for i in range(4)]
        events += [trade(61, 90, "later")]
        result = replay(events, Policy(900, 0))
        self.assertEqual(result["accepted"], 3)
        self.assertEqual(result["final_brl"], 350)
        self.assertTrue(result["hard_kill_triggered"])
        self.assertEqual(result["skipped"]["max_positions"], 1)
        self.assertEqual(result["skipped"]["hard_kill"], 1)

    def test_pool_cannot_overlap_and_cash_released_only_at_exit(self):
        result = replay([trade(0, 60), trade(1, 70), trade(60, 100)], Policy(900, 0))
        self.assertEqual(result["accepted"], 2)
        self.assertEqual(result["skipped"]["pool_already_open"], 1)

    def test_daily_pause_latches_despite_later_profit(self):
        events = [trade(0, 10, "loss", -1), trade(1, 20, "win", 2), trade(21, 30)]
        result = replay(events, Policy(900, 0))
        self.assertEqual(result["accepted"], 2)
        self.assertEqual(result["skipped"]["daily_pause"], 1)
        self.assertEqual(result["final_brl"], 550)

    def test_daily_pause_resets_next_utc_day(self):
        result = replay([trade(0, 10, value=-1), trade(86400, 86410)], Policy(900, 0))
        self.assertEqual(result["accepted"], 2)

    def test_invalid_inputs_rejected(self):
        for price, fee in ((0, 1), (900, -1), (float("nan"), 0)):
            with self.assertRaises(ValueError):
                Policy(price, fee)
        with self.assertRaises(ValueError):
            replay([trade(2, 1)], Policy(900, 0))

    def test_synthetic_bootstrap_reproducible(self):
        windows = [[trade(0, 60, value=r)] for r in (.1, -.2, .05)]
        a = block_scenarios(windows, Policy(900, 1), paths=30, seed=7)
        b = block_scenarios(windows, Policy(900, 1), paths=30, seed=7)
        self.assertEqual(a, b)
        self.assertEqual(a["observed_windows"], 3)
        with self.assertRaises(ValueError):
            block_scenarios(windows[:1], Policy(900, 0))

    def test_stale_exit_remains_reserved_to_horizon_and_is_loss_stress(self):
        row = {"signal_time": "2026-12-09T00:00:00+00:00", "entry_time": "2026-12-09T00:00:01+00:00",
               "exit_time": "2026-12-09T00:00:02+00:00", "target_exit_time": "2026-12-09T00:05:01+00:00",
               "pool": "p", "signal_index": 0, "status": "last_known", "entry_quote_reserve_raw": 10**12}
        payload = {"analysis_version": "orientation-units-v2", "classes": {"A0": {"trades": [row]}}}
        result = window_trades(payload, "A0", Policy(900, 0))
        self.assertEqual(result[0]["end"], 301)
        self.assertEqual(result[0]["return"], -1)


if __name__ == "__main__":
    unittest.main()
