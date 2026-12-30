import unittest
from unittest import mock

from tools.meteora import persist as x

CUT, MIN = x.CUT_DEC, 60


def pos(pnl=.2, dep=10.0, at=CUT + 60, minutes=20, **k):
    return {"coin": "c", "pnl": pnl, "fees": .1, "dep": dep, "opened": at, "closed": at + minutes * MIN, "depth": .5, "w": 1.0, "meme": 0.0, "base_fee": 2.0} | k


def wallet(past, future, minutes=20, n=10, **k):
    return [pos(past, at=CUT - 86400 + i, minutes=minutes, **k) for i in range(n)] + [pos(future, **k)]


def answer(win=.01, diff=.01, share=.9, n=30, lose_n=30):
    return {"winners": {"wallets": n, "return": win}, "losers": {"wallets": lose_n, "return": 0.0}, "difference": diff, "share": share}


class PersistTests(unittest.TestCase):
    def setUp(self):
        for name, v in (("BOOT", 200), ("BOOT_CELLS", 100)):
            p = mock.patch.object(x, name, v)
            p.start()
            self.addCleanup(p.stop)

    def test_costs(self):
        self.assertAlmostEqual(x.own(pos(.2, meme=1.0)), .2 - .005 - .01)
        # cópia de 1 SOL: preço +0,1, taxas 0,1/1,1, venda 1% de 1 SOL, tudo × 10%, menos a rede
        self.assertAlmostEqual(x.copied(pos(.2, meme=1.0), .1, .002), .1 * (.1 + .1 / 1.1 - .01) - .002)

    def test_groups_use_only_the_past(self):
        good, bad = x.split({"g": wallet(.2, -5), "b": wallet(-.2, 5)}, CUT, lambda m: m >= 10)
        self.assertEqual((list(good), list(bad)), (["g"], ["b"]))
        self.assertEqual([p["pnl"] for p in good["g"]], [-5])

    def test_position_crossing_the_cut_is_in_neither_side(self):
        cross = pos(99, at=CUT - 60, minutes=20)
        good, bad = x.split({"b": wallet(-.2, 1) + [cross]}, CUT, lambda m: True)
        self.assertEqual((good, len(bad["b"])), ({}, 1))

    def test_who_stays_out(self):
        by = {"few": wallet(.2, 1, n=9), "fast": wallet(.2, 1, minutes=9), "gone": wallet(.2, 1)[:-1]}
        self.assertEqual(x.split(by, CUT, lambda m: m >= 10), ({}, {}))

    def test_duration_filter_ignores_the_future_position(self):
        ps = wallet(.2, 1)[:-1] + [pos(1, minutes=1)]
        self.assertIn("a", x.split({"a": ps}, CUT, lambda m: m >= 10)[0])

    def test_persistence(self):
        r = x.persistence({f"g{i}": [pos(.205)] for i in range(5)}, {f"b{i}": [pos(.105)] for i in range(5)})
        self.assertAlmostEqual(r["difference"], .01)
        self.assertEqual(r["share"], 1)
        self.assertEqual(x.persistence({"g": [pos(-.1)]}, {"b": [pos(-.5)]})["share"], 0)      # melhor, mas perdendo

    def test_copy_joins_the_same_wallet_and_filters_size(self):
        r = x.copy([{"a": [pos(dep=20.0), pos(dep=19.9)]}, {"a": [pos(dep=30.0)], "b": [pos(dep=5.0)]}], 20)
        self.assertEqual((r["wallets"], r["positions"], r["enough"]), (1, 2, False))
        want = (2 * x.copied(pos(), .1, .002)) / 5.0
        self.assertAlmostEqual(r["return"], want)
        self.assertAlmostEqual(r["fees_we_can_lose_to_delay"] * r["fees_left"], want)
        self.assertEqual(x.copy([{}], 20)["wallets"], 0)

    def test_cells_remove_what_comes_from_the_parameters(self):
        # dentro de cada faixa todos rendem igual; ganhadoras só usam mais a faixa boa
        hi, lo = lambda: pos(.505, base_fee=5.0), lambda: pos(.005, base_fee=1.0)
        r = x.by_cell({"g": [hi(), hi(), hi(), lo()]}, {"b": [hi(), lo(), lo(), lo()]}, x.params)
        self.assertAlmostEqual(r["matched"], 0)
        self.assertAlmostEqual(r["raw"], .025)
        self.assertEqual(r["winners_deposits_covered"], 1)

    def test_cells_keep_what_does_not(self):
        r = x.by_cell({"g": [pos(.205), pos(9, coin="só dela")]}, {"b": [pos(.105)]}, x.coin_day)
        self.assertAlmostEqual(r["matched"], .01)
        self.assertEqual(r["winners_deposits_covered"], .5)
        self.assertIsNone(x.by_cell({"g": [pos()]}, {"b": [pos(coin="d")]}, x.coin_day)["matched"])

    def test_bands(self):
        self.assertEqual([x.shape(pos(depth=d, base_fee=f)) for d, f in ((.1, 1), (.15, 2), (.4, 4.9), (.41, 5), (None, 1))], [(0, 0), (1, 1), (1, 1), (2, 2), (0, 0)])
        self.assertEqual([x.params(pos(dep=d))[2] for d in (1, 5, 20)], [0, 1, 2])

    def test_robot_is_chosen_without_december(self):
        old = {f"w{i}": [pos(.5, base_fee=5.0), pos(.1, base_fee=1.0)] for i in range(30)} | {"solo": [pos(9, base_fee=2.0)]}
        r = x.robot(old, {"n": [pos(-.5, base_fee=5.0), pos(3, base_fee=1.0)]})
        self.assertEqual(r["chosen"], "profundidade >40%, taxa >=5%")
        self.assertLess(r["december"]["return"], 0)

    def test_rule(self):
        ok = {"enough": True, "return": .001}
        for want, args in (("VALE COLETAR", (answer(), answer(), ok)), ("INCONCLUSIVO", (answer(n=29), answer(), ok)), ("INCONCLUSIVO", (answer(lose_n=29), answer(), ok)),
                           ("PARAR a cópia", (answer(win=0), answer(), ok)), ("PARAR a cópia", (answer(diff=0), answer(), ok)),
                           ("PARAR a cópia", (answer(), answer(), {"enough": True, "return": 0})), ("INCONCLUSIVO", (answer(), answer(), {"enough": False, "return": -1})),
                           ("INCONCLUSIVO", (answer(), answer(), {"enough": False, "return": 1})), ("INCONCLUSIVO", (answer(share=.79), answer(), ok)),
                           ("INCONCLUSIVO", (answer(), answer(diff=0), ok))):
            self.assertEqual(x.rule(*args), want, args)

    def test_whole_run(self):
        new = {f"g{i}": wallet(.2, .3, dep=20.0) for i in range(30)} | {f"b{i}": wallet(-.2, -.1, dep=20.0) for i in range(30)}
        shift = CUT - x.NOV
        old = {o: [p | {"opened": p["opened"] - shift, "closed": p["closed"] - shift} for p in ps] for o, ps in new.items()}
        r = x.judge(old, new)
        self.assertEqual(r["verdict"], "VALE COLETAR")
        self.assertEqual(r["copy"]["wallets"], 30)
        self.assertEqual(r["persistence_info"]["<10 min"]["B"]["winners"]["wallets"], 0)


if __name__ == "__main__":
    unittest.main()
