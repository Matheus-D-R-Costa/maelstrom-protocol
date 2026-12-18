import unittest
from datetime import datetime, timezone, timedelta

from tools.p0_pumpswap.wallet_observation import compare_exits


def event(second, slot, wallet, kind, reserve=100_000_000_000):
    return {"received_utc": (datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=second)).isoformat(),
            "slot": slot, "user": wallet, "event_type": kind, "signature": str(second),
            "pool": "p", "pool_base_reserves": 1_000_000_000,
            "pool_quote_reserves": reserve, "lp_fee_basis_points": 20,
            "protocol_fee_basis_points": 5}


class ObservationTests(unittest.TestCase):
    def test_first_sell_exit_waits_for_next_slot_and_reports_missing_fixed_exit(self):
        events = [event(0, 10, "target", "buy"), event(1, 11, "other", "buy"),
                  event(20, 12, "target", "sell"), event(21, 12, "other", "buy"),
                  event(22, 13, "other", "buy")]
        result = compare_exits(events, "target")
        self.assertEqual(result[0]["entry_slot"], 11)
        self.assertEqual(result[0]["first_sell_exit_slot"], 13)
        self.assertIsNotNone(result[0]["first_sell_model_return"])
        self.assertIsNone(result[0]["fixed_5min_model_return"])

    def test_cannot_enter_after_target_has_already_sold(self):
        events = [event(0, 10, "target", "buy"), event(1, 10, "target", "sell"),
                  event(2, 11, "other", "buy")]
        result = compare_exits(events, "target")
        self.assertEqual(result[0]["status"], "target_sold_before_entry")
        self.assertIsNone(result[0]["first_sell_model_return"])


if __name__ == "__main__":
    unittest.main()
