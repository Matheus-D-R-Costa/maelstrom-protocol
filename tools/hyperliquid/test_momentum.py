import unittest

from tools.hyperliquid.momentum import (
    DAY_MS, LOOKBACK, exposure, m1_base, m2_members, metrics, needs_trade, simulate, verdict,
)

N = 60
DAYS = [i * DAY_MS for i in range(N)]


def trend(g, n=N, start=100.0):
    return [start * (1 + g) ** i for i in range(n)]


class SignalTests(unittest.TestCase):
    def test_m1_sign_and_inverse_vol(self):
        px = {"UP": [100 * (1.01 ** i) * (1 + 0.002 * (i % 2)) for i in range(N)],
              "DN": [100 * (0.99 ** i) * (1 + 0.006 * (i % 2)) for i in range(N)]}
        b = m1_base(px, 30, sorted(px))
        self.assertGreater(b["UP"], 0)
        self.assertLess(b["DN"], 0)
        self.assertAlmostEqual(sum(abs(v) for v in b.values()), 1.0)
        self.assertGreater(abs(b["UP"]), abs(b["DN"]))          # mais estável pesa mais

    def test_m2_top_and_bottom(self):
        px = {c: trend(g) for c, g in zip("ABCDEFG", (0.03, 0.02, 0.01, 0.0, -0.01, -0.02, -0.03))}
        self.assertEqual(m2_members(px, 20, sorted(px)), (["A", "B", "C"], ["E", "F", "G"]))

    def test_exposure_and_band(self):
        self.assertEqual(exposure([0.01] * 5), 0.5)
        self.assertEqual(exposure([0.0] * 14), 1.0)
        self.assertAlmostEqual(exposure([0.042, -0.042] * 7), 0.5)
        self.assertFalse(needs_trade(0.10, 0.095))
        self.assertTrue(needs_trade(0.10, 0.08))
        self.assertTrue(needs_trade(-0.1, 0.1))
        self.assertTrue(needs_trade(0.0, 0.1))


class SimTests(unittest.TestCase):
    def test_trend_follower_wins_in_trend_and_costs_hurt(self):
        px = {"A": trend(0.01), "B": trend(-0.01)}
        fund = {c: [0.0] * N for c in px}
        base = simulate("M1", DAYS, px, fund, 0.00195)
        self.assertGreater(metrics(base["rets"], DAYS, base["contrib"])["cagr"], 0)
        pess = simulate("M1", DAYS, px, fund, 0.00545)
        self.assertLess(sum(pess["rets"]), sum(base["rets"]))
        self.assertEqual(len(base["rets"]), N - LOOKBACK - 1)

    def test_funding_paid_by_long(self):
        px = {"BTC": [100.0] * N}
        fund = {"BTC": [0.001] * N}
        sim = simulate("BTC", DAYS, px, fund, 0.0)
        self.assertAlmostEqual(sim["rets"][0], -0.001)

    def test_baseline_buy_and_hold_entry_and_exit_cost(self):
        px = {"BTC": [100.0] * N}
        sim = simulate("BTC", DAYS, px, {"BTC": [0.0] * N}, 0.002)
        self.assertAlmostEqual(sim["rets"][0], -0.002)
        self.assertAlmostEqual(sim["rets"][-1], -0.002)
        self.assertTrue(all(abs(x) < 1e-12 for x in sim["rets"][1:-1]))

    def test_verdict(self):
        def m(cagr, sharpe=1.0, halves=(0.1, 0.1), share=0.3):
            return {"cagr": cagr, "sharpe": sharpe, "halves_cagr": list(halves), "max_coin_share": share}
        self.assertEqual(verdict(m(0.2), m(-0.1)), "PASSAR")
        self.assertEqual(verdict(m(0.2, sharpe=0.5), m(-0.1)), "INCONCLUSIVO")
        self.assertEqual(verdict(m(0.2, share=0.7), m(0.05)), "INCONCLUSIVO")
        self.assertEqual(verdict(m(0.07), m(0.3, halves=(0.5, -0.1))), "PARAR")
        self.assertEqual(verdict(m(0.10), m(0.0)), "INCONCLUSIVO")


if __name__ == "__main__":
    unittest.main()
