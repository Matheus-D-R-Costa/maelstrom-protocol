import unittest

from tools.p0_pumpswap.trajectory_audit import analyze_trajectory, summarize_group


def _ev(slot: int, sec: int, base: int, quote: int, kind: str = "buy", user: str = "U1") -> dict:
    return {
        "slot": slot,
        "received_utc": f"2026-12-09T20:20:{sec:02d}+00:00",
        "pool_base_reserves": base,
        "pool_quote_reserves": quote,
        "lp_fee_basis_points": 25,
        "protocol_fee_basis_points": 5,
        "native_event_type": kind,
        "event_type": kind,
        "user": user,
    }


class TrajectoryAuditTests(unittest.TestCase):
    def test_mfe_mae_giveback_and_next_slot_target_sell(self):
        # Entry at price 1.0 (quote=100B, base=100B); peak at +20% (t=10s);
        # target sells at slot 12 (t=20s), next slot 13 (t=25s) still positive,
        # liquidity drops >=30% at slot 14 (t=30s), exit at slot 15 (t=40s) deeply negative.
        timeline = [
            _ev(10, 0, 100_000_000_000, 100_000_000_000, "buy", "TARGET"),
            _ev(11, 10, 100_000_000_000, 120_000_000_000, "buy", "OTHER"),
            _ev(12, 20, 100_000_000_000, 115_000_000_000, "sell", "TARGET"),
            _ev(12, 21, 100_000_000_000, 114_000_000_000, "sell", "OTHER"),  # same slot, must NOT be used
            _ev(13, 25, 100_000_000_000, 110_000_000_000, "sell", "OTHER"),
            _ev(14, 30, 100_000_000_000, 65_000_000_000, "sell", "OTHER"),   # >=30% quote drop
            _ev(15, 40, 100_000_000_000, 50_000_000_000, "sell", "OTHER"),
        ]
        res = analyze_trajectory(timeline, 0, 6, "TARGET", 100_000_000, 50.0)
        self.assertIsNotNone(res)
        self.assertEqual(res["steps"], 6)
        self.assertGreater(res["mfe"], 0.15)
        self.assertLess(res["mae"], -0.45)
        self.assertEqual(res["time_to_mfe_s"], 10.0)
        self.assertEqual(res["time_to_mae_s"], 40.0)
        self.assertTrue(res["mfe_before_mae"])
        self.assertAlmostEqual(res["giveback"], res["mfe"] - res["final_net_return"])
        self.assertTrue(res["target_sold"])
        self.assertEqual(res["target_first_sell_s"], 20.0)
        # Must use slot 13 (price 1.10 -> ~+9%), NOT same slot 12 (price 1.14)
        self.assertGreater(res["target_sell_next_slot_ret"], 0.05)
        self.assertLess(res["target_sell_next_slot_ret"], 0.11)
        self.assertTrue(res["liq_drop_30_triggered"])
        self.assertEqual(res["liq_drop_30_s"], 30.0)
        self.assertLess(res["liq_drop_30_next_slot_ret"], -0.45)

    def test_summarize_group_buckets(self):
        rows = [
            {
                "steps": 3, "final_net_return": -0.10, "mfe": -0.02, "mae": -0.10,
                "time_to_mfe_s": 5.0, "time_to_mae_s": 30.0, "mfe_before_mae": True, "giveback": 0.08,
                "target_sold": False, "target_first_sell_s": None, "target_sell_next_slot_ret": None,
                "liq_drop_30_triggered": False, "liq_drop_30_s": None, "liq_drop_30_next_slot_ret": None,
            },
            {
                "steps": 5, "final_net_return": -0.20, "mfe": 0.06, "mae": -0.25,
                "time_to_mfe_s": 10.0, "time_to_mae_s": 40.0, "mfe_before_mae": True, "giveback": 0.26,
                "target_sold": True, "target_first_sell_s": 12.0, "target_sell_next_slot_ret": 0.03,
                "liq_drop_30_triggered": True, "liq_drop_30_s": 25.0, "liq_drop_30_next_slot_ret": -0.15,
            },
        ]
        summary = summarize_group(rows)
        self.assertEqual(summary["count"], 2)
        self.assertEqual(summary["mfe_buckets"]["never_positive_mfe_le_0"], 1)
        self.assertEqual(summary["mfe_buckets"]["mfe_ge_5pct"], 1)
        self.assertEqual(summary["target_sell_diagnostics"]["improved_vs_final_count"], 1)
        self.assertEqual(summary["liq_drop_30_diagnostics"]["improved_vs_final_count"], 1)


if __name__ == "__main__":
    unittest.main()
