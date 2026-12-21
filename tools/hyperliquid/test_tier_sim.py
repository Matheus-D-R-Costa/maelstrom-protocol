import unittest
from datetime import datetime, timezone

from tools.hyperliquid.gate_v5b import cutoff_av
from tools.hyperliquid.tier_sim import capped_weights, evaluate, metrics, percentile, run_series


def states(rets_by_month, scores):
    """Estados sintéticos: todas as contas aprovadas e elegíveis, volatilidade 1."""
    out = {}
    for i, rets in enumerate(rets_by_month):
        out[f"2026-{i + 1:02d}"] = {"approved": sorted(scores), "eligible": sorted(scores), "score": scores,
                                    "vol": {a: 1.0 for a in scores}, "ret": rets}
    return out


class WeightTests(unittest.TestCase):
    def test_cap_redistributes(self):
        w = capped_weights({"a": 10, "b": 1, "c": 1, "d": 1, "e": 1, "f": 1})
        self.assertAlmostEqual(w["a"], 0.20)
        self.assertAlmostEqual(sum(w.values()), 1.0)
        self.assertTrue(all(v <= 0.20 + 1e-9 for v in w.values()))

    def test_few_names_equal(self):
        self.assertEqual(capped_weights({"a": 5, "b": 1}), {"a": 0.5, "b": 0.5})


class SeriesTests(unittest.TestCase):
    def setUp(self):
        self.scores = {f"t{i:02d}": 100 - i for i in range(12)}   # t00..t09 titulares, t10 e t11 reservas

    def test_demotion_and_quarantine(self):
        flat = {a: 0.0 for a in self.scores}
        crash = {**flat, "t00": -0.5}
        res = run_series(states([crash, flat, flat, flat, flat], self.scores), risk=False, brake=False)
        self.assertEqual(res["demotions"], 1)                    # t00 cai depois de -50%
        self.assertEqual(res["entries"], 11)                     # 10 iniciais + t10
        self.assertAlmostEqual(res["curve"][0], -0.05)

    def test_no_lookahead_on_demotion(self):
        flat = {a: 0.0 for a in self.scores}
        crash = {**flat, "t00": -0.5}
        res = run_series(states([crash], self.scores), risk=False, brake=False)
        self.assertEqual(res["demotions"], 0)                    # perda do mês só é conhecida depois dele

    def test_brake_halves_next_month(self):
        down = {a: -0.2 for a in self.scores}
        up = {a: 0.1 for a in self.scores}
        res = run_series(states([down, up, up], self.scores), risk=False, brake=True)
        self.assertAlmostEqual(res["curve"][1], 0.05)            # 10 rebaixados, 2 reservas entram, freio em 50%
        res = run_series(states([{a: -0.16 for a in self.scores}, up, up], self.scores), risk=False, brake=True)
        self.assertAlmostEqual(res["curve"][1], 0.05)            # -16% aciona o freio sem rebaixar (> -20%)
        self.assertAlmostEqual(res["curve"][2], 0.10)            # mês não negativo devolve 100%


class CopyableTests(unittest.TestCase):
    def test_cutoff_av_uses_only_decision_month(self):
        ms = lambda d: int(datetime(2026, *d, tzinfo=timezone.utc).timestamp() * 1000)
        perp = {"accountValueHistory": [[ms((4, 28)), "90000"], [ms((5, 2)), "0.5"], [ms((5, 28)), "1.5"],
                                        [ms((6, 2)), "50000"]]}
        self.assertAlmostEqual(cutoff_av(perp, "2026-05"), 1.0)
        self.assertEqual(cutoff_av({"accountValueHistory": []}, "2026-05"), 0.0)


class MetricTests(unittest.TestCase):
    def test_drawdown_and_total(self):
        m = metrics([0.10, -0.50, 0.20])
        self.assertAlmostEqual(m["total"], 1.1 * 0.5 * 1.2 - 1)
        self.assertAlmostEqual(m["max_drawdown"], 0.5)
        self.assertEqual(m["positive_months"], 2)

    def test_percentile(self):
        self.assertEqual(percentile(5, [1, 2, 3, 4]), 100.0)
        self.assertEqual(percentile(0.1, [0.2, 0.3], higher_is_better=False), 100.0)

    def test_evaluate_runs(self):
        scores = {f"t{i:02d}": 100 - i for i in range(30)}
        rets = [{a: (0.05 if int(a[1:]) < 10 else -0.05) for a in scores} for _ in range(4)]
        out = evaluate(states(rets, scores), draws=200)
        self.assertEqual(out["variants"]["V0"]["verdict"], "PROMISSORA")


if __name__ == "__main__":
    unittest.main()
