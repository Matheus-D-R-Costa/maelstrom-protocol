import unittest
from datetime import datetime, timedelta, timezone

from tools.p0_pumpswap.campaign_runner import build_plan


class PlanTests(unittest.TestCase):
    def test_plan_uses_fixed_interval(self):
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        plan = build_plan(start, 3, 3600)
        self.assertEqual(plan[0], start)
        self.assertEqual(plan[1], start + timedelta(hours=1))
        self.assertEqual(plan[2], start + timedelta(hours=2))


if __name__ == "__main__":
    unittest.main()
