import unittest

from tools.hyperliquid.weight_sim import evaluate, run_hedge, shrink_weights


def state(approved, eligible, ret, hist=None):
    return {"approved": approved, "eligible": eligible, "ret": ret, "hist": hist or {}}


class ShrinkTests(unittest.TestCase):
    def test_noisy_short_history_weighs_less(self):
        names = [f"x{i:02d}" for i in range(12)]
        hist = {a: (0.0 + 0.01 * i, 0.10, 24) for i, a in enumerate(names)}
        hist["x10"] = (0.11, 0.10, 24)                     # bom e longo
        hist["x11"] = (0.11, 0.40, 3)                      # igual em média, mas curto e ruidoso
        w = shrink_weights(state(names, names, {}, hist))
        self.assertGreater(w["x10"], w.get("x11", 0.0))
        self.assertAlmostEqual(sum(w.values()), 1.0)
        self.assertTrue(all(v <= 0.10 + 1e-9 for v in w.values()))

    def test_all_non_positive_falls_back_to_equal(self):
        names = [f"x{i:02d}" for i in range(10)]
        w = shrink_weights(state(names, names, {}, {a: (-0.05, 0.1, 12) for a in names}))
        self.assertTrue(all(abs(v - 0.1) < 1e-9 for v in w.values()))


class HedgeTests(unittest.TestCase):
    def test_winner_gains_weight_without_lookahead(self):
        names = [f"x{i:02d}" for i in range(20)]
        good = {a: (0.5 if a == "x00" else 0.0) for a in names}
        states = {"2026-01": state(names, names, good), "2026-02": state(names, names, good)}
        curve = run_hedge(states, "approved")
        self.assertAlmostEqual(curve[0], 0.025)           # mês 1: pesos iguais (5%), ainda sem saber
        self.assertGreater(curve[1], 0.025)               # mês 2: x00 ganhou peso
        self.assertLessEqual(curve[1], 0.10 * 0.5 + 1e-9) # sem passar do teto de 10%

    def test_entrant_gets_average_weight(self):
        a = [f"x{i:02d}" for i in range(10)]
        b = a[1:] + ["new"]
        flat = {n: 0.0 for n in a + ["new"]}
        states = {"2026-01": state(a, a, flat), "2026-02": state(b, b, {**flat, "new": 1.0})}
        self.assertAlmostEqual(run_hedge(states, "approved")[1], 0.10)


class EvaluateTests(unittest.TestCase):
    def test_runs(self):
        names = [f"x{i:02d}" for i in range(40)]
        ret = {a: (0.05 if i < 20 else -0.05) for i, a in enumerate(names)}
        hist = {a: (0.05 if i < 20 else -0.05, 0.05, 12) for i, a in enumerate(names)}
        states = {f"2026-{m:02d}": state(names[:20], names, ret, hist) for m in range(1, 5)}
        out = evaluate(states, draws=200)
        self.assertEqual(out["variants"]["W1"]["verdict"], "PROMISSORA")


if __name__ == "__main__":
    unittest.main()
