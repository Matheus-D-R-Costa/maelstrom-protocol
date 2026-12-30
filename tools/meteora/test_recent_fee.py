import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.meteora import mechanics, recent_fee as x
from tools.meteora.lp_realized import NOV

H = 3600


def pos(i, at, minutes=30, fees=.1, pnl=.1, **k):
    return {"id": str(i), "owner": "w", "pool": "p", "coin": "c", "opened": at, "closed": at + minutes * 60, "dep": 10.0, "pnl": pnl, "fees": fees, "meme": 0.0, "w": 1.0} | k


class SignalTests(unittest.TestCase):
    def test_only_positions_already_closed_in_the_last_hour(self):
        t = NOV
        rows = [pos("old", t - 3 * H), pos("a", t - H, fees=.1), pos("b", t - H, 60, fees=.5, owner="z"), pos("open", t - H, 61, fees=9.0), pos("still", t - H, fees=9.0, closed=None), pos("pool", t - H, fees=9.0, pool="q"), pos("now", t, fees=99.0)]
        self.assertAlmostEqual(x.recent(rows)["now"], .6 / (10 * .5 + 10 * 1))
        self.assertAlmostEqual(x.recent(rows, others=True)["now"], .05)
        self.assertNotIn("old", x.recent(rows))
        self.assertNotIn("now", x.recent([pos("late", t - 2 * H, 59), rows[-1]]))

    def test_a_short_position_counts_one_minute(self):
        self.assertAlmostEqual(x.recent([pos("s", NOV - 10, fees=.1, closed=NOV - 5), pos("n", NOV)])["n"], .1 / (10 / 60))

    def test_an_instant_position_does_not_see_itself(self):
        self.assertEqual(x.recent([pos("i", NOV, 0)]), {})

    def test_split_and_middle(self):
        rows = [pos(i, NOV) for i in range(4)] + [pos("big", NOV, dep=100.0)]
        s = {"0": 1, "1": 2, "2": 3, "big": 4}
        self.assertEqual(x.middle(rows, s), 4)
        self.assertEqual([len(v) for v in x.split(rows, s, 3)], [2, 2])                      # a posição 3 não tem medida


class RuleTests(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(mechanics, "BOOT", 60)
        p.start()
        self.addCleanup(p.stop)

    def market(self, good=.3, bad=-.1):
        """60 pools que pagam muito e 60 que pagam pouco, na mesma moeda e dia, com 3 entradas seguidas por mês."""
        rows = []
        for i in range(120):
            high = i % 2 == 0
            for m, t in enumerate((NOV - 9 * 86400, NOV + 86400)):
                for j in range(4):
                    rows.append(pos(f"{i}-{m}-{j}", t + j * 1860, fees=.1 if high else .001, pnl=good if high else bad, owner=f"w{i}", pool=f"p{i}", coin=f"c{i // 2}"))
        return rows

    def run_month(self, rows, name, levels):
        return x.measure(rows, name, 1e6, {p["id"]: {"base_fee": 1.0, "move": .1} for p in rows}, [.02, .3], levels)

    def test_october_then_november(self):
        rows = self.market()
        o = x.october(self.run_month(rows, "october", ("moderate",)))
        self.assertTrue(o["chosen"])
        self.assertEqual((o["candidate"]["items"], o["candidate"]["measured"]), (180, .75))   # a primeira entrada não tem passado
        self.assertAlmostEqual(o["candidate"]["levels"]["moderate"]["return"], (.3 - .003 - .005) / 10)
        self.assertEqual(x.november(self.run_month(rows, "november", ("worst", "moderate")))["verdict"], "PASSA")

    def test_stop(self):
        rows = self.market(good=-.1, bad=.3)
        self.assertFalse(x.october(self.run_month(rows, "october", ("moderate",)))["chosen"])
        self.assertEqual(x.november(self.run_month(rows, "november", ("worst", "moderate")))["verdict"], "PARAR")

    def test_low_measurement(self):
        r = self.run_month(self.market(), "november", ("worst", "moderate"))
        r["candidate"]["measured"] = .69
        self.assertEqual((x.november(r)["verdict"], x.october(r)["chosen"]), ("INCONCLUSIVO", False))

    def test_informative_groups(self):
        i = self.run_month(self.market(), "october", ("moderate",))["informative"]
        self.assertEqual((i["base 1-2%"]["high"], i["base 2-5%"]["high"], i["movimento média"]["high"], i["movimento alta"]["high"]), (180, 0, 180, 0))
        self.assertEqual(i["only_others"]["high"], 0)
        self.assertLess(i["low_half"]["return"], 0)

    def test_november_is_locked(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "october.json").write_text(json.dumps({"chosen": False}))
            with self.assertRaises(SystemExit):
                x.main(["november", d, d, d, d])


if __name__ == "__main__":
    unittest.main()
