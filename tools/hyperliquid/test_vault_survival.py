import math
import random
import unittest

from tools.hyperliquid import vault_survival as vs

T0 = vs.SPLIT - 52 * vs.WEEK


def pts(values):
    return [(T0 + i * vs.WEEK, float(v)) for i, v in enumerate(values)]


class ShareTests(unittest.TestCase):
    def test_flows_do_not_move_share(self):
        s = vs.share_series(pts([1e5, 1e6, 2e4]), pts([0, 0, 0]))
        self.assertEqual([x["q"] for x in s], [1, 1, 1])
        self.assertEqual(s[2]["flow"], 2e4 - 1e6)

    def test_drawdown_is_on_share_not_dollar_pnl(self):
        # ganha 100% com 100 mil, recebe 9,8 mi e perde 100 mil: PnL volta a zero, mas a cota cai só 1%
        s = vs.share_series(pts([1e5, 2e5, 1e7, 9.9e6]), pts([0, 1e5, 1e5, 0]))
        self.assertAlmostEqual(s[-1]["q"], 2 * 0.99)

    def test_wipe_small_base_and_mildest(self):
        self.assertEqual(vs.interval_return(1e5, 0, -1e5), vs.FLOOR)
        self.assertEqual(vs.interval_return(10, 1e5, 5e4), 0.0)
        self.assertAlmostEqual(vs.interval_return(100_000, 0, -50_000), -50 / 75)
        self.assertAlmostEqual(vs.interval_return(100_000, 0, -50_000, mildest=True), -0.5)


class RowTests(unittest.TestCase):
    def test_features_do_not_see_the_future(self):
        a, p = [2e5] * 12, [0.0] * 12
        cut = T0 + 11 * vs.WEEK
        x = vs.features(vs.share_series(pts(a), pts(p)), cut)
        y = vs.features(vs.share_series(pts(a + [0.0]), pts(p + [-2e5])), cut)
        self.assertEqual(x, y)
        self.assertEqual(x["queda"], 0)

    def test_eligibility(self):
        s = vs.share_series(pts([2e5] * 12), pts([0] * 12))
        self.assertIsNone(vs.features(s, T0 + 7 * vs.WEEK))
        self.assertIsNotNone(vs.features(s, T0 + 8 * vs.WEEK))
        self.assertIsNone(vs.features(s, T0 + 15 * vs.WEEK))

    def test_break_versus_emptying(self):
        cut = T0 + 9 * vs.WEEK
        base, z = [2e5] * 10, [0.0] * 10
        lost = vs.share_series(pts(base + [5e4]), pts(z + [-1.5e5]))
        left = vs.share_series(pts(base + [1e4]), pts(z + [0.0]))
        self.assertEqual(vs.outcome(lost, cut, 12), (T0 + 10 * vs.WEEK, False))
        self.assertEqual(vs.outcome(left, cut, 12), (None, True))


class ModelTests(unittest.TestCase):
    def rows(self, n=400):
        rnd = random.Random(1)
        out = []
        for i in range(n):
            x = {k: rnd.gauss(0, 1) for k in vs.FEATURES}
            hit = rnd.random() < 1 / (1 + math.exp(-3 * x["volatilidade"] + 2))
            cut = vs.SPLIT + (i % 4) * 4 * vs.WEEK
            out.append({"vault": f"v{i}", "cut": cut, "x": x, "broke": cut + 3 * vs.WEEK if hit else None,
                        "emptied": False})
        return out

    def test_fit_finds_signal_and_budget_holds(self):
        rows = self.rows()
        ys = [vs.broke(r) for r in rows]
        score, coef = vs.fit(rows, ys)
        self.assertGreater(coef["volatilidade"], 1.5)
        self.assertLess(abs(coef["tamanho"]), 0.6)
        flags = vs.alerts(rows, score, vs.top20)
        self.assertEqual(sum(flags), 80)
        self.assertGreater(vs.recall(flags, ys), 0.4)
        self.assertTrue(all(x == 21 for x in vs.leads(rows, flags)))

    def test_verdict(self):
        m = {"vaults_com_desfecho": 25, "captura_20": .6, "ganho": .15, "antecedencia_mediana": 20, "ganho_ic95": [.01, .3]}
        self.assertEqual(vs.verdict(m), "PASSAR")
        self.assertEqual(vs.verdict({**m, "ganho_ic95": [-.01, .3]}), "INCONCLUSIVO")
        self.assertEqual(vs.verdict({**m, "ganho": .05}), "PARAR")
        self.assertEqual(vs.verdict({**m, "vaults_com_desfecho": 19}), "INCONCLUSIVO")


if __name__ == "__main__":
    unittest.main()
