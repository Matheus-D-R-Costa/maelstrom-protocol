import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from tools.p0_pumpswap.long_probe import connection_gaps, collect, merge_stats


class LongProbeTests(unittest.TestCase):
    def test_gap_is_complement_of_subscribed_intervals(self):
        self.assertEqual(connection_gaps(100, 200, [(101, 125), (130, 200)]),
                         [(100, 101), (125, 130)])

    def test_overlaps_do_not_double_count_or_extend_the_window(self):
        self.assertEqual(connection_gaps(100, 200, [(90, 150), (140, 220)]), [])

    def test_no_subscription_is_a_full_gap(self):
        self.assertEqual(connection_gaps(100, 200, []), [(100, 200)])

    def test_merge_stats_sums_types(self):
        merged = merge_stats([
            {"event_stats": {"decoded_by_type": {"buy": 2}, "other_pump_event_counts": {"WithdrawEvent": 1}}},
            {"event_stats": {"decoded_by_type": {"sell": 3}, "other_pump_event_counts": {}}},
        ])
        self.assertEqual(merged["decoded_by_type"], {"buy": 2, "sell": 3})
        self.assertEqual(merged["other_pump_event_counts"], {"WithdrawEvent": 1})
        self.assertEqual(merged["decoded_event_count"], 5)


class ReconnectTests(unittest.IsolatedAsyncioTestCase):
    async def test_reconnect_counts_real_unsubscribed_time_not_remaining_budget(self):
        clock = SimpleNamespace(now=100.0)
        calls = []

        async def observe(url, program, remaining, sink):
            calls.append(remaining)
            if len(calls) == 1:
                clock.now = 125
                lo, hi = 101, 125
            else:
                clock.now = 200
                lo, hi = 130, 200
            return {"connected": True, "subscription_started_mono_ns": lo * 10**9,
                    "observation_stopped_mono_ns": hi * 10**9,
                    "observation_elapsed_seconds": hi - lo, "notifications": 10,
                    "max_delivery_silence_seconds": 0.1, "events": [], "errors": []}

        async def sleep(delay):
            clock.now += delay

        with patch("tools.p0_pumpswap.long_probe.time", SimpleNamespace(monotonic=lambda: clock.now)), \
             patch("tools.p0_pumpswap.long_probe.observe_logs", observe), \
             patch("tools.p0_pumpswap.long_probe.asyncio", SimpleNamespace(sleep=sleep)):
            result = await collect("unused", 100, MagicMock(), 2)
        self.assertEqual(result["total_gap_seconds"], 6)
        self.assertEqual(result["max_gap_seconds"], 5)
        self.assertEqual(result["gap_fraction"], .06)
        self.assertEqual(calls, [100, 73])
        self.assertFalse(result["coverage_verified"])


if __name__ == "__main__":
    unittest.main()
