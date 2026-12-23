import unittest

from tools.hyperliquid import funding_xex as fx
from tools.hyperliquid.momentum_oos import DAY_MS, HOUR_MS

DAYS = [fx.START_MS + i * DAY_MS for i in range(12)]


def metric(cagr, halves=(0.1, 0.1), years=(0.1, 0.1, 0.1, 0.1), share=0.2):
    return {"cagr": cagr, "halves_cagr": list(halves), "max_coin_share": share,
            "years": {y: {"return": r} for y, r in zip(fx.YEARS, years)}}


class SymbolTests(unittest.TestCase):
    def test_k_prefix_becomes_1000(self):
        self.assertEqual(fx.symbol("kPEPE"), "1000PEPEUSDT")
        self.assertEqual(fx.symbol("BTC"), "BTCUSDT")
        self.assertEqual(fx.symbol("kaito"), "kaitoUSDT")

    def test_identity_median_gap(self):
        px = [100.0] * 40
        rows = [[d, "101"] for d in DAYS] + [[DAYS[-1] + k * DAY_MS, "101"] for k in range(1, 40)]
        days = [DAYS[0] + k * DAY_MS for k in range(40)]
        self.assertTrue(fx.identity(days, px, rows)["ok"])
        self.assertFalse(fx.identity(days, px, [[d, "110"] for d in days])["ok"])
        self.assertFalse(fx.identity(days[:20], px[:20], rows)["ok"])
        self.assertFalse(fx.identity(days, px, None)["ok"])


class DailyTests(unittest.TestCase):
    def test_payment_at_midnight_belongs_to_previous_day_and_dedups(self):
        d1 = DAYS[1]
        rows = [[d1 + 8 * HOUR_MS, "0.001"], [d1 + 16 * HOUR_MS, "0.001"], [d1 + DAY_MS + 3, "0.001"],
                [d1 + DAY_MS + 3, "0.001"]]
        out = fx.bn_daily(DAYS[:3], rows)
        self.assertIsNone(out[0])
        self.assertAlmostEqual(out[1], 0.003)
        self.assertIsNone(out[2])


class SimulateTests(unittest.TestCase):
    def test_entry_hold_exit_and_costs(self):
        # A: spread +0,1%/dia (36,5% a.a.) nos dias 0–6, depois 0 → entra no dia 3 (X1), sai na decisão do dia 8.
        a = [0.001] * 7 + [0.0] * 5
        b = [-0.0005] * 12                      # 18,25% a.a. no sentido inverso: abaixo da entrada de 25%
        tops = [["A", "B"]] * 12
        s = {"A": a, "B": b}
        self.assertEqual(fx.first_day(tops, s), 3)
        sim = fx.simulate("X1", 0.004, 1.0, tops, s, 3)
        self.assertEqual(sim["entries"], 1)
        self.assertEqual(sim["direction"], {"short_binance": 1, "short_hyperliquid": 0})
        leg = fx.WEIGHT * 0.004 / 2
        self.assertAlmostEqual(sim["rets"][0], fx.WEIGHT * 0.001 - leg)        # dia 3: entra e recebe
        self.assertAlmostEqual(sim["rets"][3], fx.WEIGHT * 0.001)              # dia 6
        self.assertAlmostEqual(sim["rets"][4], 0.0)                            # dia 7: spread 0, ainda aberta
        self.assertAlmostEqual(sim["rets"][5], -leg)                           # dia 8: sai (24 h < 5%)
        self.assertEqual(sim["mean_duration_days"], 5)
        self.assertNotIn("B", sim["contrib"])
        half = fx.simulate("X1", 0.004, 0.67, tops, s, 3)
        self.assertAlmostEqual(half["rets"][0], 0.67 * sim["rets"][0])

    def test_short_hyperliquid_and_forced_exit_without_data(self):
        a = [-0.002] * 5 + [None] + [-0.002] * 6
        tops = [["A"]] * 12
        sim = fx.simulate("X2", 0.0012, 1.0, tops, {"A": a}, 3)
        self.assertEqual(sim["direction"]["short_hyperliquid"], 2)       # reentra no dia 9, após 3 dias com dado
        self.assertEqual(sim["forced_exits"], 1)
        self.assertEqual(sim["missing_held_days"], 1)
        self.assertAlmostEqual(sim["rets"][0], fx.WEIGHT * 0.002 - fx.WEIGHT * 0.0012 / 2)

    def test_slots_are_capped_and_not_replaced(self):
        tops = [[f"C{k}" for k in range(7)]] * 12
        s = {f"C{k}": [0.001 * (k + 1)] * 12 for k in range(7)}
        sim = fx.simulate("X1", 0.0, 1.0, tops, s, 3)
        self.assertEqual(sim["entries"], 5)
        self.assertEqual(set(sim["contrib"]), {"C2", "C3", "C4", "C5", "C6"})
        self.assertAlmostEqual(sim["avg_positions"], 5)


class VerdictTests(unittest.TestCase):
    def res(self, **over):
        base = {f"{v}|{c}|{e}": metric(0.0) for v in fx.VARIANTS for c in fx.COSTS for e in fx.EFFS}
        base.update(over)
        return base

    def test_rules(self):
        self.assertEqual(fx.verdict(self.res()), "PARAR")
        self.assertEqual(fx.verdict(self.res(**{"X1|taker|1.0": metric(0.16), "X1|taker|0.67": metric(0.1)})),
                         "PASSAR")
        self.assertEqual(fx.verdict(self.res(**{"X1|taker|1.0": metric(0.16, share=0.5),
                                                "X1|taker|0.67": metric(0.1)})), "INCONCLUSIVO")
        self.assertEqual(fx.verdict(self.res(**{"X2|maker|1.0": metric(0.19)})), "INCONCLUSIVO")
        self.assertEqual(fx.verdict(self.res(**{"X2|maker|1.0": metric(0.25, halves=(0.3, -0.1))})), "PARAR")
        self.assertEqual(fx.verdict(self.res(**{"X2|maker|1.0": metric(0.10)})), "PARAR")


if __name__ == "__main__":
    unittest.main()
