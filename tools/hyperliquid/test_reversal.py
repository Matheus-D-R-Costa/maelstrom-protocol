import random
import unittest
from datetime import datetime, timezone

from tools.hyperliquid import reversal as r

COINS = [f"c{i:02d}" for i in range(20)]
DAY = 86_400_000


def flat(n, value=100.0):
    return {c: [value] * n for c in COINS}


def zero(n):
    return {c: [0.0] * n for c in COINS}


class Reversal(unittest.TestCase):
    def test_pick_buys_losers_sells_winners_without_future(self):
        px = flat(8)
        for i, c in enumerate(COINS):
            px[c][5] = 100.0 + i
            px[c][6] = 1000.0 - i                          # futuro oposto não pode mudar a escolha
        buy, sell = r.picker(px, [COINS] * 8, 5)(5)
        self.assertEqual((buy, sell), (COINS[:5], COINS[15:]))

    def test_cost_only(self):
        n = 5                                              # 4 dias de retorno, escolha fixa, preços parados
        fixed = lambda i: (COINS[:5], COINS[15:])
        s = r.simulate(flat(n), zero(n), fixed, 1, .01, 0)
        total = 1.0
        for x in s["rets"]:
            total *= 1 + x
        self.assertAlmostEqual(total, 1 - .01 - .01, places=3)   # uma entrada e uma saída de 100% do patrimônio
        self.assertAlmostEqual(s["turnover"], 2, places=1)

    def test_parts_enter_one_per_day(self):
        n = 8
        fixed = lambda i: (COINS[:5], COINS[15:])
        s = r.simulate(flat(n), zero(n), fixed, 5, .01, 0)
        for x in s["rets"][:5]:
            self.assertAlmostEqual(x, -.002, places=4)
        self.assertAlmostEqual(s["rets"][5], 0, places=4)

    def test_price_and_funding_signs(self):
        px, fund = flat(2), zero(2)
        for c in COINS[:5]:
            px[c][1] = 110.0
        for c in COINS[15:]:
            px[c][1] = 90.0
            fund[c][1] = .01                               # vendido recebe funding positivo
        s = r.simulate(px, fund, lambda i: (COINS[:5], COINS[15:]), 1, 0, 0)
        self.assertAlmostEqual(s["rets"][0], .05 + .05 + .005)
        self.assertAlmostEqual(sum(s["contrib"].values()), .105)
        self.assertAlmostEqual(s["legs"]["funding"], .005)

    def test_missing_funding(self):
        fund = zero(2) | {"c00": [None, None]}
        go = lambda a: r.simulate(flat(2), fund, lambda i: (COINS[:5], COINS[15:]), 1, 0, 0, adverse=a)
        self.assertEqual((go(False)["missing_funding"], go(False)["rets"][0]), (1, 0.0))
        self.assertAlmostEqual(go(True)["rets"][0], -.1 * r.ADVERSE)

    def test_delisted_leaves_at_last_close(self):
        px = flat(4)
        px["c00"][1:] = [None] * 3
        s = r.simulate(px, zero(4), lambda i: (COINS[:5], COINS[15:]) if i == 0 else (COINS[1:5], COINS[15:]), 1, .01, 0)
        self.assertEqual(s["delisted_exits"], ["c00"])
        self.assertAlmostEqual(s["contrib"]["c00"], -.002, places=5)

    def test_lag_uses_older_signal(self):
        asked = []
        r.simulate(flat(6), zero(6), lambda i: asked.append(i) or (COINS[:5], COINS[15:]), 3, 0, 2, lag=1)
        self.assertEqual(asked, [1, 2, 3])

    def test_finds_planted_reversal_and_rejects_noise(self):
        rng, n = random.Random(1), 900
        start = int(datetime(2024, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
        days = [start + i * DAY for i in range(n)]
        out = {}
        for name, pull in (("reversao", .3), ("ruido", 0.0)):
            px = {}
            for c in COINS:
                gap, p = 0.0, [100.0]
                for _ in range(n - 1):
                    move = rng.gauss(0, .03) - pull * gap
                    gap += move
                    p.append(p[-1] * (1 + move) if pull == 0 else 100 * (1 + max(-.9, gap)))
                px[c] = p
            sim = r.simulate(px, zero(n), r.picker(px, [COINS] * n, 5), 5, r.COSTS["base"], 10)
            out[name] = r.summary(sim, days, 10)
        self.assertGreater(out["reversao"]["interval"][0], 0)
        self.assertLess(out["ruido"]["interval"][0], 0)
        self.assertAlmostEqual(sum(v for k, v in out["ruido"]["legs"].items()), out["ruido"]["total_return"], places=9)

    def make(self, **k):
        base = {"cagr": .3, "sharpe": 1.5, "interval": [.001, .002], "years": {y: {"return": .1} for y in "abcd"}, "recent": .1, "max_coin_share": .2} | k
        return {f"{a}|{c}{l}": base for a in r.RULES for c in ("base", "maker") for l in ("", "|atraso")}

    def test_verdict(self):
        self.assertEqual(r.verdict(self.make()), "PASSAR")
        for bad in ({"cagr": .1}, {"sharpe": .9}, {"interval": [-1, 1]}, {"recent": -.1}, {"max_coin_share": .6}, {"max_coin_share": None},
                    {"years": {"a": {"return": .1}, "b": {"return": .1}, "c": {"return": -1}, "d": {"return": -1}}}):
            self.assertEqual(r.verdict(self.make(**bad)), "PARAR")
        weak = self.make(cagr=.1)
        weak["R3|maker"] = weak["R3|maker|atraso"] = self.make()["R3|maker"]
        self.assertEqual(r.verdict(weak), "INCONCLUSIVO")
        late = self.make()
        for x in r.RULES:
            for c in ("base", "maker"):
                late[f"{x}|{c}|atraso"] = {"cagr": -.01}
        self.assertEqual(r.verdict(late), "PARAR")
        self.assertEqual((r.final("PARAR", "PARAR"), r.final("PASSAR", "PARAR")), ("PARAR", "INCONCLUSIVO"))


if __name__ == "__main__":
    unittest.main()
