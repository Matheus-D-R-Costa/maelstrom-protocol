import random
import unittest

from tools.polymarket import maker_gate as g


def q(a, b):
    return max(min(a, b), a / 3, b / 3)


def mk(**k):
    return {"rate": 100, "native": 100, "v": 3, "min": 10, "cat": "politics", "q": "Will X?", "tok": "1", "end": "2027-01-01T00:00:00Z",
            "bids": [(.49, 1000)], "asks": [(.51, 1000)], "tick": .01} | k


class Rivals(unittest.TestCase):
    def test_bounds_hold_and_are_reached(self):
        r = random.Random(1)
        for _ in range(3000):
            ms = [(r.random() ** 3, r.random() ** 3) for _ in range(r.randint(1, 6))]
            lo, hi = g.rivals(sum(a for a, _ in ms), sum(b for _, b in ms), True)
            t = sum(q(a, b) for a, b in ms)
            self.assertTrue(lo - 1e-9 <= t <= hi + 1e-9)
        self.assertAlmostEqual(g.rivals(4, 4, True)[0], q(1, 3) + q(3, 1))   # mínimo com carteiras 1:3 e 3:1
        self.assertAlmostEqual(g.rivals(1, 9, True)[0], q(1, 9))
        self.assertAlmostEqual(g.rivals(1, 4, True)[1], q(1, 1) + q(0, 3))   # máximo: par casado e sobra isolada

    def test_outside_range_uses_smaller_side(self):
        self.assertEqual(g.rivals(2, 5, False), (2, 2))


class Terms(unittest.TestCase):
    def test_score(self):
        self.assertAlmostEqual(g.score(.03, .01), 4 / 9)
        self.assertEqual(g.score(.03, .03), 0)

    def test_book(self):
        t = g.market_terms(mk(), 0)
        self.assertAlmostEqual(t["S"], 4 / 9)
        self.assertAlmostEqual(t["cons"], 4000 / 9)
        self.assertAlmostEqual(t["cap"], 980)

    def test_small_orders_only_count_in_conservative(self):
        t = g.market_terms(mk(bids=[(.50, 5), (.49, 1000)]), 0)
        self.assertGreater(t["cons"], t["fav"])

    def test_started_game_is_out(self):
        self.assertIsNone(g.market_terms(mk(cat="sports", end="1970-01-01T00:00:00Z"), 10))
        self.assertIsNotNone(g.market_terms(mk(cat="sports", end="1970-01-01T01:00:00Z"), 10))
        self.assertIsNone(g.market_terms(mk(cat="sports", end="1970-01-01 00:00:00+00"), 10))  # formato real da API

    def test_empty_side_is_free_only_in_favourable(self):
        t = g.market_terms(mk(bids=[]), 0)
        self.assertEqual((t["fav"], t["cons"]), (0.0, None))


class Allocation(unittest.TestCase):
    T = {"rate": 100, "S": 1.0, "cons": 1000.0, "min": 10, "cat": "x"}

    def test_dilution_and_budget(self):
        r = g.allocate([self.T] * 40, "cons", 100_000)
        self.assertAlmostEqual(r["used"], 100_000, delta=1)
        self.assertAlmostEqual(r["day"], 40 * 100 * 2500 / 3500, places=2)

    def test_better_than_equal_split(self):
        ts = [self.T, self.T | {"rate": 900}, self.T | {"cons": 5000.0}] * 20
        eq = sum(t["rate"] * 500 / (500 + t["cons"]) for t in ts)
        self.assertGreater(g.allocate(ts, "cons", 30_000)["day"], eq)

    def test_cap_and_minimum(self):
        r = g.allocate([self.T], "cons", 100_000)
        self.assertAlmostEqual(r["used"], 5000)
        self.assertEqual(g.allocate([self.T | {"min": 9000}], "cons", 100_000)["used"], 0)
        self.assertAlmostEqual(g.allocate([self.T | {"cons": 0.0}], "cons", 100_000)["day"], 100)


class Gates(unittest.TestCase):
    def test_rules(self):
        self.assertEqual(g.gates(9_999, .3, .3), ("PARAR", "PASSAR"))
        self.assertEqual(g.gates(20_000, .3, .1), ("INCONCLUSIVO", "INCONCLUSIVO"))
        self.assertEqual(g.gates(33_000, .19, .1), ("PASSAR", "PARAR"))
        self.assertEqual(g.gate_four(.01, -.001, .001), "INCONCLUSIVO")
        self.assertEqual(g.gate_four(.01, .006, .009), "PARAR")
        self.assertEqual(g.gate_four(.01, .002, .005), "PASSAR")

    def test_pool_excludes_crypto(self):
        s = {"t": 0, "markets": {"a": mk(), "b": mk(cat="crypto", rate=900), "c": {"rate": 5, "native": 0, "v": 3, "min": 10}}}
        p = g.pool_stats(s)
        self.assertEqual((p["pool"], p["native"], p["unnamed_pool"], p["categories"]["crypto"]), (105, 100, 5, 900))


class Jumps(unittest.TestCase):
    def rows(self, after):
        r = [("A", 0, .50), ("B", 10, .51), ("A", 400, .60), ("B", 402, .40)]
        r += [("A", 1000, after), ("B", 1001, 1 - after), ("A", 90000, after)]
        return [{"token_id": k, "timestamp": t, "price": p, "size": 1, "proxy_wallet": "w"} for k, t, p in r]

    def test_run_over_costs_the_move(self):
        r = g.runs(self.rows(.60), None, .01)
        self.assertAlmostEqual(r["loss"], .60 - (.495 + .01))
        self.assertEqual((r["hits"], r["j5"], r["j10"]), (1, 1, 1))

    def test_whipsaw_hits_both_sides(self):
        r = g.runs(self.rows(.50), None, .01)
        self.assertEqual(r["hits"], 2)
        self.assertAlmostEqual(r["loss"], (.50 - .505) + (.59 - .50))


if __name__ == "__main__":
    unittest.main()
