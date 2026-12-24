import math
import unittest

from tools.hyperliquid.hip3_gap import HOUR, annual_pct, cost_bps, simulate


def series(gaps, n=5):
    return ({i * HOUR: (100.0, 5) for i in range(len(gaps))},
            {i * HOUR: (100.0 * math.exp(g / 1e4), n) for i, g in enumerate(gaps)})


class GapTest(unittest.TestCase):
    def test_cost(self):
        self.assertAlmostEqual(cost_bps(6.7), 11.0)

    def test_enters_and_exits_one_hour_late(self):
        xyz, io = series([0, 50, 40, 20, -1, 3, 0])
        tr, hours, is_open = simulate(xyz, io, {}, {}, 10)
        self.assertEqual((len(tr), hours, is_open), (1, 7, False))
        self.assertAlmostEqual(tr[0]["gap"], 40 - 3, places=6)
        self.assertAlmostEqual(tr[0]["net"], 27, places=6)

    def test_negative_gap_and_funding_sign(self):
        xyz, io = series([0, -50, -40, 1, 0, 0])
        f_io, f_xyz = {i * HOUR: 1e-4 for i in range(6)}, {i * HOUR: 0.0 for i in range(6)}
        tr, _, _ = simulate(xyz, io, f_xyz, f_io, 10)
        self.assertAlmostEqual(tr[0]["gap"], 40, places=6)
        self.assertAlmostEqual(tr[0]["funding"], -tr[0]["hours"], places=6)  # comprado em io paga

    def test_ignores_hours_without_trades_and_small_gaps(self):
        self.assertEqual(simulate(*series([0, 50, 40, 0, 0], n=0), {}, {}, 10)[0], [])
        self.assertEqual(simulate(*series([0, 19, 15, 0, 0]), {}, {}, 10)[0], [])

    def test_split_adjusted_on_one_side_is_not_profit(self):
        tr, _, _ = simulate(*series([0, 50, 40, -20794, -20794, -1, 3, 0]), {}, {}, 10)
        self.assertEqual(len(tr), 1)
        self.assertAlmostEqual(tr[0]["gap"], 37, places=6)

    def test_annualisation_uses_both_legs(self):
        self.assertAlmostEqual(annual_pct([{"net": 100}], 8760), 0.5)


if __name__ == "__main__":
    unittest.main()
