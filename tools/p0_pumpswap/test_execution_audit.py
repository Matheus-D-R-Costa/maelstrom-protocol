import unittest

from tools.p0_pumpswap.execution_audit import (
    analyze_trade,
    build_portfolio_trade,
    classify_priced_loss,
    gross_quote,
)
from tools.p0_pumpswap.risk_scenarios import Policy


class ExecutionAuditTests(unittest.TestCase):
    def test_buy_exact_base_quote_and_invalid_reserve(self):
        self.assertAlmostEqual(gross_quote("buy", 10, 100, 1000), 1000 * 10 / 90)
        self.assertIsNone(gross_quote("buy", 100, 100, 1000))

    def test_sell_base_input_gross_quote(self):
        self.assertAlmostEqual(gross_quote("sell", 10, 100, 1000), 1000 * 10 / 110)

    def test_censored_is_not_misclassified_as_observed_loss(self):
        self.assertEqual(analyze_trade({"status": "last_known", "net_return": -.5}), "last_known")
        self.assertEqual(analyze_trade({"status": "missing_exit", "net_return": None}), "missing_exit")
        self.assertEqual(analyze_trade({"status": "priced", "net_return": -.5}), "priced_loss")

    def test_classify_priced_loss_separates_friction_and_reserve_drop(self):
        friction_only = classify_priced_loss(
            {"gross_return": 0.002, "net_return": -0.005, "entry_quote_reserve_raw": 1000, "exit_quote_reserve_raw": 990},
            has_withdraw=False,
        )
        self.assertFalse(friction_only["gross_negative"])
        self.assertTrue(friction_only["turned_negative_by_friction"])
        self.assertAlmostEqual(friction_only["friction_drag"], 0.007)
        self.assertFalse(friction_only["quote_reserve_drop_90pct"])

        drained = classify_priced_loss(
            {"gross_return": -0.95, "net_return": -0.99, "entry_quote_reserve_raw": 1000, "exit_quote_reserve_raw": 50},
            has_withdraw=True,
        )
        self.assertTrue(drained["gross_negative"])
        self.assertFalse(drained["turned_negative_by_friction"])
        self.assertTrue(drained["has_withdraw"])
        self.assertTrue(drained["quote_reserve_drop_90pct"])

    def test_portfolio_trade_sensitivity_modes(self):
        policy = Policy(900, 0.0)
        row = {
            "window": 2, "signal_index": 1, "pool": "P1", "status": "last_known",
            "entry_time": "2026-12-09T20:20:00+00:00",
            "target_exit_time": "2026-12-09T20:25:00+00:00",
            "exit_time": "2026-12-09T20:24:00+00:00",
            "entry_base_reserve_raw": 100_000_000_000, "entry_quote_reserve_raw": 100_000_000_000,
            "exit_base_reserve_raw": 100_000_000_000, "exit_quote_reserve_raw": 100_000_000_000,
            "entry_fee_bps": 25.0, "exit_fee_bps": 25.0,
            "entry_native_event_type": "buy", "exit_native_event_type": "sell",
        }
        stressed = build_portfolio_trade(row, policy, "stress_uncertain_100pct")
        self.assertEqual(stressed["return"], -1.0)
        observed = build_portfolio_trade(row, policy, "last_known_observed_stress_missing")
        self.assertGreater(observed["return"], -0.05)
        self.assertIsNone(build_portfolio_trade(row, policy, "priced_only_survivorship_diagnostic"))


if __name__ == "__main__":
    unittest.main()
