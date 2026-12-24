import random
import unittest

from tools.polymarket import clv

END = 1777636800  # antes de 01/06


def row(t, w, tok, p, size=100):
    return {"timestamp": t, "proxy_wallet": w, "token_id": tok, "price": p, "size": size}


def game_rows(end=END):
    return [row(end - 9000, "x", "N", .51), row(end - 9000, "w", "Y", .50), row(end - 8650, "w", "Y", .59),
            row(end - 8640, "z", "Y", .52), row(end - 100, "z", "Y", .60), row(end - 90, "x", "N", .42),
            row(end - 50, "w", "Y", .80), row(end + 5000, "z", "Y", .99)]


def world(skill, seed=3):
    """Jogos inventados; as carteiras s* antecipam o movimento se skill > 0."""
    r, out = random.Random(seed), []
    for i in range(400):
        start = (clv.CUT - 86400 * 120 if i < 200 else clv.CUT + 86400) + (i % 200) * 72000
        up = r.choice((-1, 1)) * .04
        for j in range(60):
            good = j < 12
            if r.random() > .3:
                continue
            side = 1 if (good and r.random() < .5 + skill / 2) or r.random() < .5 else -1
            side = (1 if up > 0 else -1) * side if good and skill else r.choice((-1, 1))
            g = side * up + r.gauss(0, .01)
            d = {"net": g - .0175, "gross": g, "paid": g, "pf": .5}
            out.append({"w": f"{'s' if good else 'r'}{j}", "m": f"m{i}", "tok": "Y" if side > 0 else "N", "start": start, "t": start - 9000,
                        "p": .5, "stake": 20 if j % 2 else 200, "two": False, "cat": "outros", "d5": d, "d1": d, "g2": d, "own": g, "impact": 0.0})
    info = [{"m": m, "start": 0, "tok": "Y", "move": r.gauss(0, 1)} for m in {e["m"] for e in out}]
    return out, info


class Measures(unittest.TestCase):
    def setUp(self):
        self.m = {"condition": "c", "end": END, "question": "A vs. B"}

    def test_net_gross_and_own_trades_ignored(self):
        kind, es, _ = clv.market(self.m, game_rows())
        d = next(e for e in es if e["w"] == "w")["d5"]
        self.assertEqual(kind, "g")
        self.assertAlmostEqual(d["pf"], .52)                      # ignora a recompra da própria carteira a 0,59
        close, now = (.60 + 1 - .42) / 2, (.52 + 1 - .51) / 2     # ignora o 0,80 da própria carteira
        self.assertAlmostEqual(d["gross"], close - now)
        self.assertAlmostEqual(d["net"], close - .52 - .05 * .52 * .48)

    def test_time_filter(self):
        rows = game_rows()
        self.assertIsNone(clv.market(self.m, rows[:-1]))                              # acaba no início
        self.assertIsNone(clv.market(self.m, rows + [row(END + 90000, "z", "Y", .9)]))  # segue um dia depois

    def test_follower_must_be_one_hour_before(self):
        b = clv.Book(game_rows())
        self.assertIsNone(b.follower("Y", END - 3900, "w", 300, END - 3600))

    def test_stale_price_is_missing(self):
        self.assertIsNone(clv.Book(game_rows()).last("Y", END - 3000, None))


class Selection(unittest.TestCase):
    def test_eligibility(self):
        e = lambda w, i, two=False, stake=10: {"w": w, "start": i, "two": two, "stake": stake}
        es = [e("ok", i) for i in range(5)] + [e("few", i) for i in (1, 1, 2, 3, 4)] + [e("two", i, True) for i in range(5)] + [e("dust", i, stake=1) for i in range(5)]
        self.assertEqual(set(clv.eligible(es)), {"ok"})

    def test_shrinkage_prefers_evidence(self):
        by = {"many": [{"start": i, "v": .02 + .02 * (i % 2)} for i in range(60)], "few": [{"start": i, "v": .025 + .02 * (i % 2)} for i in range(2)]}
        by |= {f"r{j}": [{"start": i, "v": (.02 if (i + j) % 2 else -.02) + j / 1000} for i in range(10)] for j in range(-5, 5)}
        s, fit = clv.scores(by, lambda e: e["v"])
        self.assertGreater(fit["k"], 0)
        self.assertGreater(s["many"], s["few"])

    def test_no_between_variance_uses_50(self):
        by = {f"r{j}": [{"start": i, "v": 1 if i % 2 else -1} for i in range(10)] for j in range(5)}
        self.assertEqual(clv.scores(by, lambda e: e["v"])[1]["k"], 50)

    def test_weights_sum_to_one_per_side(self):
        self.assertEqual(clv.weighted([{"m": 1, "tok": "Y"}, {"m": 1, "tok": "Y"}, {"m": 1, "tok": "N"}]), [.5, .5, 1])


class Verdict(unittest.TestCase):
    def s(self, m, lo, n=200):
        return {"entries": n, "sides": 150, "starts": 90, "net": {"mean": m, "ci": [lo, .05]}}

    def test_rules(self):
        v = clv.verdict
        self.assertEqual(v(self.s(.01, .002), .01, 0, [.01, .01], .1), "PASSAR")
        self.assertEqual(v(self.s(-.001, -.01), .01, -.02, [.01, .01], None), "PARAR")
        self.assertEqual(v(self.s(.01, .002), .6, .02, [.01, .01], .1), "PARAR")
        self.assertEqual(v(self.s(.01, -.002), .01, 0, [.01, .01], .1), "INCONCLUSIVO")
        self.assertEqual(v(self.s(.01, .002), .01, 0, [.01, -.01], .1), "INCONCLUSIVO")
        self.assertEqual(v(self.s(-.01, -.02, 100), .9, 0, [0, 0], None), "INCONCLUSIVO")


class EndToEnd(unittest.TestCase):
    def test_planted_skill_passes_and_noise_stops(self):
        good = clv.analyze(*world(1), [], set(), draws=200)
        self.assertEqual(good["verdict"], "PASSAR")
        self.assertEqual(clv.analyze(*world(0), [], set(), draws=200)["verdict"], "PARAR")


if __name__ == "__main__":
    unittest.main()
