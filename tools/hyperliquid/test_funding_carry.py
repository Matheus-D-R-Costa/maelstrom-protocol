import unittest

from tools.hyperliquid.funding_carry import (
    DAY_MS, HOUR_MS, HOURS_YEAR, WARMUP_H, Ledger, apr, run_case, simulate, verdict,
)

N = WARMUP_H + 24 * 20 + 1                  # 20 dias de janela
GRID = [i * HOUR_MS for i in range(N)]      # começa à 00:00 UTC
CONST = 0.20 / HOURS_YEAR                   # 20% a.a.


class CarryTests(unittest.TestCase):
    def test_f0_collects_funding_minus_one_round_trip(self):
        res = run_case("F0", ["A"], GRID, {"A": [CONST] * N}, 11.0)
        self.assertAlmostEqual(res["total_notional"], CONST * (N - 1 - WARMUP_H) - 0.0011)
        self.assertEqual(res["opens"], 1)
        self.assertGreater(min(res["halves_apr_notional"]), 0)

    def test_f1_turns_off_on_negative_funding(self):
        r = [CONST] * N
        for k in range(WARMUP_H + 100, WARMUP_H + 400):
            r[k] = -5 * CONST                                   # 300 h pagando caro
        f0 = run_case("F0", ["A"], GRID, {"A": r}, 11.0)["total_notional"]
        f1 = run_case("F1", ["A"], GRID, {"A": r}, 11.0)
        self.assertGreater(f1["total_notional"], f0)
        self.assertEqual(f1["opens"], 2)                        # sai após 24 h ≤ 0 e volta após 72 h > 10%
        self.assertEqual(run_case("F1", ["A"], GRID, {"A": [0.05 / HOURS_YEAR] * N}, 11.0)["opens"], 0)

    def test_f2_picks_top3_daily_and_swaps_only_if_worth_it(self):
        rates = {"A": [0.50 / HOURS_YEAR] * N, "B": [0.40 / HOURS_YEAR] * N, "C": [0.30 / HOURS_YEAR] * N,
                 "D": [0.05 / HOURS_YEAR] * N}
        res = run_case("F2", list(rates), GRID, rates, 11.0)
        self.assertEqual(res["opens"], 3)
        self.assertNotIn("D", res["by_coin"])
        # E sobe pouco acima de C na segunda metade: 1 ponto a.a. não paga a troca
        rates["E"] = [0.0] * (N // 2) + [0.31 / HOURS_YEAR] * (N - N // 2)
        self.assertNotIn("E", run_case("F2", list(rates), GRID, rates, 11.0)["by_coin"])
        # E muito acima: troca C por E
        rates["E"] = [0.0] * (N // 2) + [2.0 / HOURS_YEAR] * (N - N // 2)
        swapped = run_case("F2", list(rates), GRID, rates, 11.0)
        self.assertIn("E", swapped["by_coin"])
        self.assertEqual(swapped["opens"], 4)

    def test_apr_window(self):
        r = [0.0] * 24 + [1.0 / HOURS_YEAR] * 24
        self.assertAlmostEqual(apr(r, 47, 24), 1.0)
        self.assertAlmostEqual(apr(r, 47, 48), 0.5)
        with self.assertRaises(ValueError):
            apr(r, 10, 24)

    def test_verdict(self):
        def case(uni, a, halves=(1, 1), share=0.3):
            return {"universe": uni, "cost": "maker", "apr_capital": a, "halves_apr_capital": list(halves),
                    "max_coin_share": share}
        self.assertEqual(verdict([case("core4", 0.13)]), "PASSAR")
        self.assertEqual(verdict([case("core4", 0.13, share=0.6)]), "INCONCLUSIVO")
        self.assertEqual(verdict([case("all10", 0.20), case("core4", 0.05)]), "INCONCLUSIVO")
        self.assertEqual(verdict([case("core4", 0.07), case("all10", 0.079)]), "PARAR")
        self.assertEqual(verdict([case("core4", 0.15, halves=(1, -1))]), "PARAR")
        self.assertEqual(verdict([case("core4", 0.10)]), "INCONCLUSIVO")


if __name__ == "__main__":
    unittest.main()
