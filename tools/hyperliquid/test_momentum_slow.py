import unittest

from tools.hyperliquid.momentum import simulate
from tools.hyperliquid.momentum_oos import DAY_MS
from tools.hyperliquid.momentum_slow import (
    LOOKBACK, START_MS, first_day, ret30, route_ok, s1_select, s2_select, verdict,
)

N = 60
DAYS = [i * DAY_MS for i in range(N)]


def trend(rate: float) -> list[float | None]:
    return [100 * (1 + rate) ** i for i in range(N)]


class SelectionTests(unittest.TestCase):
    def test_ret30_needs_both_closes(self):
        px = {"A": trend(0.01), "B": [None] + trend(0.01)[1:]}
        self.assertAlmostEqual(ret30(px, "A", 30), 1.01 ** 30 - 1)
        self.assertIsNone(ret30(px, "B", 30))
        self.assertIsNone(ret30(px, "A", 29))

    def test_s1_top3_bottom3_and_flat_when_short_of_coins(self):
        rates = {f"C{k}": 0.001 * k for k in range(10)}
        px = {c: trend(r) for c, r in rates.items()}
        top10 = [sorted(px)] * N
        longs, shorts = s1_select(px, top10)(40)
        self.assertEqual(longs, ["C9", "C8", "C7"])
        self.assertEqual(shorts, ["C2", "C1", "C0"])
        self.assertEqual(s1_select(px, [sorted(px)[:5]] * N)(40), ([], []))

    def test_s2_longs_from_top10_shorts_from_positions_11_to_20(self):
        px = {f"T{k}": trend(0.001 * k) for k in range(10)} | {f"M{k}": trend(0.001 * k - 0.005) for k in range(10)}
        top10 = [[f"T{k}" for k in range(10)]] * N
        top20 = [top10[0] + [f"M{k}" for k in range(10)]] * N
        longs, shorts = s2_select(px, top10, top20)(40)
        self.assertEqual(longs, ["T9", "T8", "T7"])
        self.assertEqual(shorts, ["M4", "M3", "M2", "M1", "M0"])
        self.assertEqual(s2_select(px, top10, [top10[0] + ["M0", "M1"]] * N)(40), ([], []))

    def test_first_day_needs_lookback_and_full_universes(self):
        top10 = [["x"] * 10] * N
        top20 = [["x"] * 19] * 35 + [["x"] * 20] * (N - 35)
        days = [START_MS + (i - 32) * DAY_MS for i in range(N)]          # índice 32 = 2023-01-30
        self.assertEqual(first_day(days, top10, top20), 35)
        self.assertEqual(first_day(days, top10, [["x"] * 20] * N), 32)
        self.assertEqual(first_day([START_MS + (i - 5) * DAY_MS for i in range(N)], top10, [["x"] * 20] * N),
                         LOOKBACK)


class SimulationTests(unittest.TestCase):
    def test_asymmetric_weights_and_hold_between_rebalances(self):
        coins = ["L1", "L2", "L3", "S1", "S2", "S3", "S4", "S5", "X"]
        px = {c: trend(0.0) for c in coins}
        fund = {c: [0.0] * N for c in coins}
        calls = []

        def pick(i):
            calls.append(i)
            return (["L1", "L2", "L3"], ["S1", "S2", "S3", "S4", "S5"]) if i < 44 else (["X"], ["S1"])
        sim = simulate("M2", DAYS, px, fund, 0.0, start=30, every=14, select=pick)
        self.assertEqual(calls, [30, 44, 58])
        self.assertTrue(all(r == 0 for r in sim["rets"]))
        # dia 30: 0,5 de exposição × (3 × 1/6 + 5 × 1/10) = 0,5; dia 44 (exposição 1): sai 3 × 1/12 + 4 × 1/20,
        # S1 vai de −0,05 a −0,5 e X entra a 0,5 → 1,4; dia 58 repete a escolha e não negocia
        self.assertAlmostEqual(sim["turnover"], 1.9, places=9)


def _m(cagr, sharpe, years, share=0.3):
    return {"cagr": cagr, "sharpe": sharpe, "max_coin_share": share,
            "years": {y: {"return": r} for y, r in zip(("2023", "2024", "2025", "2026"), years)}}


class VerdictTests(unittest.TestCase):
    def test_route_needs_three_positive_years_and_share(self):
        self.assertTrue(route_ok(_m(0.2, 1.0, [0.1, 0.1, -0.1, 0.1]), 0.15, 0.8))
        self.assertFalse(route_ok(_m(0.2, 1.0, [0.1, -0.1, -0.1, 0.1]), 0.15, 0.8))
        self.assertFalse(route_ok(_m(0.2, 1.0, [0.1, 0.1, 0.1, 0.1], share=0.6), 0.15, 0.8))
        self.assertFalse(route_ok(_m(0.2, 1.0, [0.1, 0.1, 0.1, 0.1], share=None), 0.15, 0.8))

    def test_verdict_s1_routes_then_s2_then_stop(self):
        good, bad = _m(0.25, 1.2, [0.1] * 4), _m(0.0, 0.0, [-0.1] * 4)
        mk = lambda s1b, s1m, s2b: {"S1|base": s1b, "S1|maker": s1m, "S2|base": s2b}
        self.assertEqual(verdict(mk(bad, good, bad))["verdict"], "PASSAR (S1)")
        self.assertEqual(verdict(mk(_m(0.16, 0.9, [0.1] * 4), bad, bad))["s1_routes_passed"], ["base"])
        self.assertEqual(verdict(mk(bad, bad, good))["verdict"], "CANDIDATA A SHADOW (S2)")
        self.assertEqual(verdict(mk(bad, bad, _m(0.18, 1.2, [0.1] * 4)))["verdict"], "PARAR")
        self.assertEqual(verdict(mk(bad, _m(0.19, 1.2, [0.1] * 4), bad))["verdict"], "PARAR")


if __name__ == "__main__":
    unittest.main()
