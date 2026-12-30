import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.meteora import coin_rule as x

T = 1_793_000_100


def pos(i=0, pnl=.2, **k):
    return {"id": f"p{i}", "owner": f"w{i}", "coin": f"c{i}", "pnl": pnl, "fees": .1, "dep": 10.0, "meme": 0.0, "w": 1.0, "age": 1, "volume": 1, "move": 0} | k


class Fake:
    def __init__(self, broken=()):
        self.broken, self.asked = broken, []

    def get(self, path):
        self.asked.append(path)
        if any(b in path for b in self.broken):
            raise LookupError(path)
        if "ohlcv" not in path:
            return {"created_at": (T - 9000) * 1000, "token_x": {"address": "meme"}}
        q = dict(kv.split("=") for kv in path.split("?")[1].split("&"))
        a, b = int(q["start_time"]), int(q["end_time"])
        assert (b - a) // 300 + 1 <= 100
        return {"data": [{"timestamp": t, "open": 1, "close": 1, "high": 1, "low": 1, "volume": 1} for t in range(-(-a // 300) * 300, b + 1, 300)]}


class RuleTests(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(x, "BOOT", 100)
        p.start()
        self.addCleanup(p.stop)

    def test_every_entry_has_its_full_hour(self):
        times = [T + d for d in (0, 1, 299, 26_399, 26_400, 26_401, 90_000)]
        self.assertEqual([len(b) for b in x.batches(times)], [5, 1, 1])
        r = x.read_pool(Fake(), "pool", [{"id": str(t), "opened": t} for t in times])
        for t in times:
            grid = sum(t - 3600 <= s and s + 300 <= t for s in range(T // 300 * 300 - 6000, T + 99_000, 300))
            self.assertEqual(r["positions"][str(t)]["volume"], grid)
        self.assertEqual(r["positions"][str(T)]["age"], 9000)

    def test_failure_leaves_the_variable_empty(self):
        self.assertIsNone(x.read_pool(Fake(["pools/p"]), "p", [{"id": "a", "opened": T}])["positions"]["a"]["age"])
        r = x.read_pool(Fake(["ohlcv"]), "p", [{"id": "a", "opened": T}])
        self.assertEqual((r["failed"], r["positions"]["a"]["age"], r["positions"]["a"]["volume"]), (1, 9000, None))

    def test_collection_resumes(self):
        with tempfile.TemporaryDirectory() as d:
            root, e = Path(d), {"a": [{"id": "1", "opened": T}], "b": [{"id": "2", "opened": T}]}
            x.collect({"a": e["a"]}, Fake(), root)
            c = Fake()
            x.collect(e, c, root)
            self.assertEqual((len(c.asked), len((root / "features.jsonl").read_text().splitlines())), (2, 2))

    def test_thirds(self):
        self.assertEqual(x.thirds([(v, 1) for v in range(1, 10)]), [3, 6])
        self.assertEqual(x.thirds([(1, 4), (2, 1), (3, 1)]), [1, 1])
        self.assertEqual([x.tier(v, [3, 6]) for v in (3, 3.1, 6, 7)], [0, 1, 1, 2])

    def test_cuts_do_not_need_returns(self):
        rows = [{k: v for k, v in pos(i, age=i).items() if k not in ("pnl", "fees", "meme")} for i in range(1, 10)]
        rows[0]["volume"] = None
        r = x.cuts(rows)
        self.assertEqual(r["age"]["cuts"], [3, 6])
        self.assertAlmostEqual(r["volume"]["covered_deposits"], 8 / 9)

    def test_net_and_our_share(self):
        self.assertAlmostEqual(x.net(pos(meme=1.0), .5), .2 - .05 - .005 - .01)
        r = x.candidate([pos(i) for i in range(60)], [pos(99, .1)], 6000, 120)
        self.assertAlmostEqual(r["ours_sol_month"]["none"], .1 * 6000 * .5 * .195)
        self.assertAlmostEqual(r["ours_sol_month"]["worst"], .1 * 6000 * .5 * (.195 - .1 / 11))
        self.assertAlmostEqual(r["advantage"], .01)

    def test_five_wallets_or_five_coins_can_not_carry_it(self):
        rows = [pos(i, 9 if i < 5 else -.1) for i in range(60)]
        r = x.candidate(rows, [pos(99, 0)], 1e6, 60)
        self.assertEqual({k for k, v in r["checks"].items() if not v}, {"sem_5_carteiras", "sem_5_moedas"})
        r = x.candidate([p | {"owner": f"w{i % 40}", "coin": "c0" if i < 20 else p["coin"], "pnl": 9 if i < 20 else -.1} for i, p in enumerate(rows + [pos(i, -.1) for i in range(60, 90)])],
                        [pos(99, 0)], 1e6, 90)
        self.assertTrue(r["checks"]["sem_5_carteiras"])
        self.assertFalse(r["checks"]["sem_5_moedas"])

    def data(self, good=.5):
        return [pos(i, good if i % 3 == 2 else -.1, age=i % 3 + 1, volume=1 + i // 3 % 3, move=i // 9 % 3) for i in range(540)]

    def test_picks_the_good_tier(self):
        rows = self.data()
        r = x.propose(rows, x.cuts(rows), 1e6)
        self.assertEqual((r["verdict"], r["chosen"], len(r["candidates"])), ("PROPÕE UMA REGRA", "age alta", 9))
        self.assertFalse(r["candidates"]["age baixa"]["serves"])

    def test_small_or_uncovered_rule_stops(self):
        rows = self.data()
        r = x.propose(rows, x.cuts(rows), 1000)
        self.assertEqual((r["verdict"], r["chosen"]), ("PARAR", None))
        self.assertEqual([k for k, v in r["candidates"]["age alta"]["checks"].items() if not v], ["tamanho"])
        frozen = x.cuts(rows)
        for v in frozen.values():
            v["covered_deposits"] = .89
        self.assertEqual(x.propose(rows, frozen, 1e6)["verdict"], "PARAR")

    def test_ties_can_leave_an_empty_tier(self):
        rows = [p | {"move": 0, "volume": i % 10 > 6} for i, p in enumerate(self.data())]
        names = list(x.propose(rows, x.cuts(rows), 1e6)["candidates"])
        self.assertEqual([n for n in names if not n.startswith("age")], ["volume baixa", "volume alta"])


if __name__ == "__main__":
    unittest.main()
