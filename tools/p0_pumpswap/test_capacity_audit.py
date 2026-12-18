import unittest

from tools.p0_pumpswap.capacity_audit import opex_breakeven_table, reprice_trade, scale_policy


class CapacityAuditTests(unittest.TestCase):
    def test_reprice_trade_increases_impact_with_notional_and_extra_fee(self):
        row = {
            "entry_base_reserve_raw": 100_000_000_000,
            "entry_quote_reserve_raw": 100_000_000_000,
            "exit_base_reserve_raw": 100_000_000_000,
            "exit_quote_reserve_raw": 110_000_000_000,
            "entry_fee_bps": 25.0,
            "exit_fee_bps": 25.0,
            "entry_native_event_type": "buy",
            "exit_native_event_type": "sell",
        }
        small = reprice_trade(row, 100_000_000)       # 0.1 SOL
        large = reprice_trade(row, 5_000_000_000)     # 5.0 SOL
        stressed = reprice_trade(row, 100_000_000, extra_roundtrip_bps=95.0)
        self.assertGreater(small, large)
        self.assertGreater(small, stressed)
        self.assertAlmostEqual(stressed, (1 + small) * (1 - 0.0095) - 1, places=9)

    def test_opex_breakeven_and_scale_policy_proportions(self):
        rows = opex_breakeven_table((500.0, 5000.0), (100.0, 600.0))
        self.assertEqual(rows[0]["required_monthly_return_pct_by_opex"]["opex_100_brl"], 20.0)
        self.assertEqual(rows[0]["required_monthly_return_pct_by_opex"]["opex_600_brl"], 120.0)
        self.assertEqual(rows[1]["required_monthly_return_pct_by_opex"]["opex_600_brl"], 12.0)

        pol = scale_policy(500.0, 1.80, 900.0, enforce_loss_budget=True)
        self.assertEqual(pol.bankroll, 5000.0)
        self.assertEqual(pol.exposure, 1500.0)
        self.assertEqual(pol.reserve, 3500.0)
        self.assertEqual(pol.hard_loss, 1000.0)


if __name__ == "__main__":
    unittest.main()
