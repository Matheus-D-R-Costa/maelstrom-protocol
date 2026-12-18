import unittest
from datetime import datetime, timezone

from tools.p0_pumpswap.wallet_audit import PointInTimeWalletTracker, summarize_slice


def _ts(sec: int) -> datetime:
    return datetime(2026, 12, 9, 20, 20, sec, tzinfo=timezone.utc)


class WalletAuditTests(unittest.TestCase):
    def test_point_in_time_tracker_records_flips_and_creator(self):
        tracker = PointInTimeWalletTracker()
        tracker.record_create_pool("P_NEW", "CREATOR_1", "COIN_CREATOR_1")
        tracker.record_swap("W1", "P1", "buy", _ts(0))
        tracker.record_swap("W1", "P1", "sell", _ts(10))
        tracker.record_swap("W1", "P2", "buy", _ts(20))

        snap = tracker.snapshot("W1", "P_NEW")
        self.assertEqual(snap["pre_buy_count"], 2)
        self.assertEqual(snap["pre_sell_count"], 1)
        self.assertAlmostEqual(snap["pre_sell_to_buy_ratio"], 0.5)
        self.assertEqual(snap["pre_distinct_pools"], 2)
        self.assertEqual(snap["pre_same_pool_flips"], 1)
        self.assertEqual(snap["pre_median_hold_s"], 10.0)
        self.assertTrue(snap["pool_created_in_window"])
        self.assertFalse(snap["wallet_is_creator"])

        creator_snap = tracker.snapshot("CREATOR_1", "P_NEW")
        self.assertTrue(creator_snap["wallet_is_creator"])

    def test_summarize_slice_tracks_last_known_and_severe_losses(self):
        rows = [
            {"status": "priced", "net_return": 0.10, "target_sold_after": False},
            {"status": "priced", "net_return": -0.60, "target_sold_after": True},
            {"status": "last_known", "net_return": -0.95, "target_sold_after": True},
        ]
        s = summarize_slice(rows)
        self.assertEqual(s["count"], 3)
        self.assertEqual(s["priced_count"], 2)
        self.assertEqual(s["last_known_count"], 1)
        self.assertEqual(s["severe_loss_count"], 2)
        self.assertAlmostEqual(s["target_sold_after_rate"], 2 / 3)


if __name__ == "__main__":
    unittest.main()
