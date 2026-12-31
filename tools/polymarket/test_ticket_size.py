import gzip
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.polymarket import ticket_size as g

END = 1_790_000_000


def trade(price, size, days, side="BUY"):
    return {"token_id": "1", "side": side, "price": price, "size": size, "timestamp": int(END - days * g.DAY)}


class Measure(unittest.TestCase):
    def test_ticket_rules(self):
        m = g.measure({"end": END}, [trade(.10, 100, 2), trade(.15, 100, 5), trade(.16, 100, 2), trade(.10, 100, .5), trade(.10, 100, 2, "SELL"), trade(.92, 100, 2)])
        self.assertAlmostEqual(m["ticket"], 25)                    # só as duas compras até 15¢ com 24 h ou mais
        self.assertAlmostEqual(m["ticket_last_day"], 10)
        self.assertAlmostEqual(m["ticket_1_3d"], 10)
        self.assertEqual((m["shares"], m["last_day_shares"], m["ticket_shares"]), (600, 100, 200))
        self.assertAlmostEqual(sum(m["bands"]), 10 + 15 + 16 + 10 + 92)

    def test_edges(self):
        self.assertEqual(g.measure({"end": END}, [trade(.1, 10, 1)])["ticket"], 1)
        self.assertEqual(g.when("2026-09-08T17:03:34Z"), g.when(1788887014))

    def test_judge(self):
        self.assertEqual(g.judge(1e5, 1.6e6, 0), "PARAR")
        self.assertEqual(g.judge(1.7e6, 3e6, 6), "PASSA")
        self.assertEqual(g.judge(1e6, 3e6, 0), "INCONCLUSIVO")
        self.assertEqual(g.judge(1e5, 2e5, 7), "INCONCLUSIVO")


class World(unittest.TestCase):
    def setUp(self):
        self.all = {m: [{"condition": f"{m}-{i}", "question": "q", "end": END, "volume": 1000.0 * (i + 1)} for i in range(200)] for m in g.MONTHS}
        self.total = sum(1000.0 * (i + 1) for i in range(200))

    def fetch(self, c, url, p):
        v = 1000.0 * (int(p["condition"].split("-")[-1]) + 1)       # 40% das ações em bilhetes de 10¢, o resto a 50¢
        rows = [trade(.5, .6 * v, 2)] if p["cursor"] else [trade(.1, .4 * v, 2)]
        return 200, json.dumps({"data": rows, "pagination": {"next_cursor": None if p["cursor"] else "x"}})

    def run_all(self, d, fetch, cap=g.CAP):
        sample = g.draw(self.all)
        with mock.patch.object(g.pm.Client, "_fetch", fetch), mock.patch.object(g.pm.time, "sleep"), mock.patch("builtins.print"):
            c = g.pm.Client(Path(d), cap=cap)
            g.collect(Path(d), c, sample)
        return c, g.report(Path(d), self.all, sample)

    def test_estimate_is_right(self):
        with tempfile.TemporaryDirectory() as d:
            c, out = self.run_all(d, lambda c, u, p: self.fetch(c, u, p))
        self.assertLessEqual(c.n, 120)
        self.assertAlmostEqual(out["ticket_usd_month"], .04 * self.total, delta=1)
        self.assertAlmostEqual(out["field_vs_shares"], 1)
        self.assertAlmostEqual(out["field_vs_paid"], .34)
        self.assertAlmostEqual(out["buy_usd_by_band"]["0.15"], .04 * self.total, delta=1)
        self.assertEqual(out["verdict"], "PARAR")

    def test_draw_is_repeatable_and_weighted(self):
        a, b = g.draw(self.all), g.draw(self.all)
        self.assertEqual(a, b)
        self.assertGreater(sum(m["volume"] for x in a.values() for m in x) / 60, 110_000)     # média ponderada 133 mil; simples, 100 mil

    def test_unfinished_reading_is_not_a_verdict(self):
        endless = lambda c, u, p: (200, json.dumps({"data": [trade(.1, 1, 2)], "pagination": {"next_cursor": "x"}}))
        with tempfile.TemporaryDirectory() as d:
            _, out = self.run_all(d, endless, cap=10_000)
        self.assertEqual(out["verdict"], "INCONCLUSIVO")

    def test_refusal_stops(self):
        for code in (401, 403, 429):
            with tempfile.TemporaryDirectory() as d, self.assertRaises(SystemExit):
                self.run_all(d, lambda c, u, p: (code, ""))


class Listing(unittest.TestCase):
    def test_universe(self):
        m = lambda q, start="2026-09-01T00:00:00Z", v=5: {"conditionId": q, "question": q, "startDate": start, "endDate": "2026-09-08T16:00:00Z", "volumeNum": v, "volume": None}
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "e.gz"
            p.write_bytes(gzip.compress(json.dumps({"markets": [m("Bitcoin above 60,000 on September 8?"), m("Solana above 100 on September 8?"), m("Will Bitcoin reach $90,000 in September?"),
                                                                m("Bitcoin above 60,000 on September 8, 12PM ET?", "2026-09-08T10:00:00Z"), m("Ethereum above 2,000 on September 8?", v=0)]}).encode() + b"\n"))
            u = g.universe(p)
        self.assertEqual([x["question"] for x in u["2026-09"]], ["Bitcoin above 60,000 on September 8?"])


if __name__ == "__main__":
    unittest.main()
