import unittest
from datetime import datetime, timezone

from tools.hyperliquid.market_beta import monthly_btc, ols, summarize


def ms(y, m, d):
    return int(datetime(y, m, d, tzinfo=timezone.utc).timestamp() * 1000)


class BtcTests(unittest.TestCase):
    def test_month_end_closes(self):
        candles = [{"t": ms(2026, 1, 30), "c": "90"}, {"t": ms(2026, 1, 31), "c": "100"},
                   {"t": ms(2026, 2, 1), "c": "200"}, {"t": ms(2026, 2, 28), "c": "110"},
                   {"t": ms(2026, 3, 31), "c": "99"}]
        r = monthly_btc(candles)
        self.assertEqual(sorted(r), ["2026-02", "2026-03"])
        self.assertAlmostEqual(r["2026-02"], 0.10)
        self.assertAlmostEqual(r["2026-03"], -0.10)


class OlsTests(unittest.TestCase):
    def test_recovers_alpha_beta(self):
        x = [0.1, -0.05, 0.2, 0.0, -0.1, 0.05]
        f = ols(x, [0.02 + 1.5 * v for v in x])
        self.assertAlmostEqual(f["beta"], 1.5)
        self.assertAlmostEqual(f["alpha"], 0.02)
        self.assertAlmostEqual(f["r2"], 1.0)

    def test_degenerate(self):
        self.assertIsNone(ols([0.1, 0.1, 0.1], [1, 2, 3]))
        self.assertIsNone(ols([0.1, 0.2], [1, 2]))

    def test_summary(self):
        fits = {"a": {"beta": 1, "alpha": 0.1, "r2": 0.5, "t_alpha": 3},
                "b": {"beta": 0, "alpha": -0.1, "r2": 0.1, "t_alpha": -3}}
        s = summarize(fits, ["a", "b", "missing"])
        self.assertEqual(s["n"], 2)
        self.assertEqual(s["frac_alpha_t_gt_2"], 0.5)


if __name__ == "__main__":
    unittest.main()
