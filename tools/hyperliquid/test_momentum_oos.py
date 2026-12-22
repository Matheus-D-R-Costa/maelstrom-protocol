import unittest

from tools.hyperliquid.momentum import simulate
from tools.hyperliquid.momentum_oos import (
    DAY_MS, HOUR_MS, _day_spans, _span_days, daily_funding, holding_spans, top_n, verdict,
)

N = 40
DAYS = [i * DAY_MS for i in range(N)]


class UniverseTests(unittest.TestCase):
    def test_top_n_needs_30_full_days_and_ranks_by_dollar_volume(self):
        px = {"A": [1.0] * N, "B": [1.0] * N, "NEW": [None] * 20 + [1.0] * 20, "GAP": [1.0] * N}
        px["GAP"][25] = None
        dvol = {"A": [5.0] * N, "B": [9.0] * N, "NEW": [0.0] * 20 + [100.0] * 20, "GAP": [50.0] * N}
        self.assertEqual(top_n(px, dvol, 28, 2), [])                  # menos de 30 dias de janela
        self.assertEqual(top_n(px, dvol, 39, 2), ["B", "A"])          # NEW só tem 20 dias; GAP tem buraco
        self.assertEqual(top_n(px, dvol, 39, 1), ["B"])

    def test_holding_spans_merge_small_gaps(self):
        members = [[] for _ in range(N)]
        for i in (0, 5, 30):
            members[i] = ["X"]
        spans = holding_spans(members, DAYS)
        self.assertEqual(spans["X"], [[DAYS[1], DAYS[8] + DAY_MS], [DAYS[31], DAYS[33] + DAY_MS]])

    def test_day_span_round_trip_and_difference(self):
        have = [[DAYS[1], DAYS[4]]]
        need = [[DAYS[0], DAYS[6]]]
        self.assertEqual(_day_spans(_span_days(need) - _span_days(have)), [[DAYS[0], DAYS[1]], [DAYS[4], DAYS[6]]])

    def test_daily_funding_by_day_and_coverage(self):
        rows = [[DAY_MS + h * HOUR_MS + 3, "0.001"] for h in range(1, 25)] + [[2 * DAY_MS + 5 * HOUR_MS, "1.0"]]
        f = daily_funding(DAYS[:4], [[DAY_MS, 2 * DAY_MS]], rows)
        self.assertIsNone(f[0])
        self.assertAlmostEqual(f[1], 0.024)
        self.assertIsNone(f[2])                                        # fora do intervalo coletado


class SimTests(unittest.TestCase):
    def test_coin_leaving_universe_is_sold(self):
        px = {"A": [100 * 1.01 ** i for i in range(N)], "B": [100 * 0.99 ** i for i in range(N)]}
        fund = {c: [0.0] * N for c in px}
        uni = [["A", "B"] if i < 25 else ["B"] for i in range(N)]
        sim = simulate("M1", DAYS, px, fund, 0.0, universe=lambda i: uni[i], start=20)
        self.assertGreater(sim["contrib"]["A"], 0)
        late = simulate("M1", DAYS, px, fund, 0.0, universe=lambda i: uni[i], start=26)
        self.assertEqual(late["contrib"]["A"], 0.0)

    def test_missing_price_and_funding(self):
        px = {"A": [100.0] * N}
        px["A"][30] = None
        fund = {"A": [None] * N}
        sim = simulate("EWU", DAYS, px, fund, 0.0, universe=lambda i: ["A"], start=20)
        self.assertTrue(all(abs(x) < 1e-12 for x in sim["rets"]))
        self.assertEqual(sim["missing_funding"], N - 21)


class VerdictTests(unittest.TestCase):
    def m(self, cagr, years=(0.1, 0.1, 0.1), halves=(0.1, 0.1), sharpe=1.0, share=0.3):
        return {"cagr": cagr, "sharpe": sharpe, "halves_cagr": list(halves), "max_coin_share": share,
                "years": {y: {"return": r} for y, r in zip(("2024", "2025", "2026"), years)}}

    def test_rules(self):
        self.assertEqual(verdict(self.m(0.2, years=(0.3, -0.1, 0.1)), self.m(0.0)), "PASSAR")
        self.assertEqual(verdict(self.m(0.2, years=(0.3, -0.1, -0.1), halves=(0.2, 0.1)), self.m(0.0)), "PASSAR")
        self.assertEqual(verdict(self.m(0.2, years=(0.3, -0.1, -0.1), halves=(0.2, -0.1)), self.m(0.0)), "PARAR")
        self.assertEqual(verdict(self.m(0.07), self.m(0.05)), "PARAR")
        self.assertEqual(verdict(self.m(0.10), self.m(0.05)), "INCONCLUSIVO")
        self.assertEqual(verdict(self.m(0.2, sharpe=0.5), self.m(0.05)), "INCONCLUSIVO")


if __name__ == "__main__":
    unittest.main()
