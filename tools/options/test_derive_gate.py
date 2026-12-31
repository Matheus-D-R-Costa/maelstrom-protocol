import json
import math
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from tools.options import derive_gate as g


def trade(price, amount, role="taker", rfq=None):
    return {"liquidity_role": role, "trade_price": str(price), "trade_amount": str(amount), "index_price": "80000", "rfq_id": rfq, "block_trade_id": None}


class Math(unittest.TestCase):
    def test_black_and_implied(self):
        self.assertAlmostEqual(g.black(100, 100, 1, .2, True), 7.9656, places=3)
        self.assertAlmostEqual(g.black(100, 110, .5, .4, True) - g.black(100, 110, .5, .4, False), -10)
        for call in (True, False):
            self.assertAlmostEqual(g.implied(g.black(80000, 82000, .08, .55, call), 80000, 82000, .08, call), .55, places=6)
        self.assertIsNone(g.implied(1, 100, 50, 1, True))

    def test_names(self):
        self.assertEqual(g.deribit_name("BTC-20270108-70000-C"), "BTC-8JAN27-70000-C")
        end, strike, call = g.parse("BTC-20270129-70000-P")
        self.assertEqual((datetime.fromtimestamp(end, timezone.utc).isoformat(), strike, call), ("2027-01-29T08:00:00+00:00", 70000, False))

    def test_each_trade_counts_once(self):
        r = g.tidy([trade(1000, 2), trade(1000, 2, "maker"), trade(500, 1, rfq="x")])
        self.assertEqual((r["premium"], r["block"], r["rows"], r["notional"]), (2500, 500, 3, 240000))


class Rules(unittest.TestCase):
    def months(self, *mid, spread=.1):
        return [{"premium": x * 1e6, "low": x * (1 - spread) * 1e6, "high": x * (1 + spread) * 1e6} for x in mid]

    def test_size(self):
        see = lambda *m, **k: g.judge_size(self.months(*m, **k))
        self.assertEqual(see(30, 30, 30, 30, 30, 30), "SEGUE")
        self.assertEqual(see(21, 21, 21, 21, 21, 21), "INCONCLUSIVO")                 # a faixa ainda passa por baixo do corte
        self.assertEqual(see(8, 8, 8, 8, 8, 8), "PARAR")
        self.assertEqual(see(1, 1, 12, 12, 12, 200), "PARAR")                         # só o melhor mês sustenta
        self.assertEqual(see(8, 8, 8, 8, 8, 8, spread=.5), "INCONCLUSIVO")
        self.assertEqual(g.judge_size(self.months(30, 30, 30, 30, 30) + [{"premium": None}]), "INCONCLUSIVO")

    def test_monthly_estimate(self):
        page = lambda x: {"rows": 100, "taker_rows": 50, "premium": x, "block": 0, "notional": 1}
        full = [{"month": "a", "count": 200, "num": 2, "pages": {1: page(5), 2: page(7)}}]
        m = g.monthly(full)[0]
        self.assertEqual((m["premium"], m["low"], m["high"], m["read"]), (12, 12, 12, 1))
        part = [{"month": "a", "count": 1000, "num": 10, "pages": {k: page(k) for k in range(1, 6)}}]
        m = g.monthly(part)[0]
        self.assertAlmostEqual(m["premium"], 30)
        self.assertTrue(m["low"] < 30 < m["high"])
        few = g.monthly([{"month": "a", "count": 1000, "num": 10, "pages": {1: page(9)}}])[0]
        self.assertEqual((few["low"], few["high"]), (0, math.inf))
        self.assertIsNone(g.monthly([{"month": "a", "count": None, "num": None, "pages": {}}])[0]["premium"])

    def test_price(self):
        shot = lambda gap: {"pairs": [{"derive": None if gap is None else .5 - gap / 100, "deribit": .5}] * 6}
        self.assertEqual(g.judge_price([shot(.5)] * 3)[0], "SEGUE")
        self.assertEqual(g.judge_price([shot(2)] * 3)[0], "INCONCLUSIVO")
        self.assertEqual(g.judge_price([shot(3)] * 3)[0], "PARAR")
        self.assertEqual(g.judge_price([shot(None)] * 3)[0], "PARAR")                 # sem comprador não some da conta
        self.assertEqual(g.judge_price([shot(.5)] * 2)[0], "INCONCLUSIVO")


class World(unittest.TestCase):
    """A repetição inteira contra uma rede falsa."""

    def setUp(self):
        self.count = 9000
        self.names = [f"BTC-{g.EXPIRY}-{s}-{c}" for s in (76000, 78000, 80000, 82000, 84000) for c in "CP"]
        page = {"rows": 1000, "taker_rows": 500, "premium": 5e6, "block": 0, "notional": 1}
        self.size = {"halves": [{"month": f"2026-{m:02d}", "window": [m, m + 1], "count": 9000, "num": 9, "pages": {str(k): page for k in (1, 4)}} for m in range(6, 12)]}

    def http(self, n, url, body=None):
        n.spend("x")
        price = lambda x, v: g.black(80100, g.parse(x)[1], (g.parse(x)[0] - 1_798_000_000) / 31_536_000, v, g.parse(x)[2])
        if url.endswith("get_trade_history"):
            return {"pagination": {"count": self.count}, "trades": [trade(1000, 10), trade(1000, 10, "maker")] * 500}
        if url.endswith("get_tickers"):
            return {"tickers": {x: {"b": str(price(x, .49)), "option_pricing": {"f": "80100", "df": "1", "i": ".5"}} for x in self.names}}
        name = next(x for x in self.names if g.deribit_name(x) in url)
        return {"underlying_price": 80100, "best_bid_price": price(name, .495) / 80100}

    def run_all(self, d, *modes):
        root = Path(d)
        (root / "size.json").write_text(json.dumps(self.size))
        (root / "calls.txt").write_text("1 x\n" * 122)
        for k in (1, 2, 3):
            (root / f"photo-{k}.json").write_text('{"usd": 5000000}')
        with mock.patch.object(g.Net, "http", lambda n, *a: self.http(n, *a)), mock.patch.object(g.time, "sleep"), mock.patch.object(g.time, "time", return_value=1_798_000_000), mock.patch("builtins.print"):
            for mode in modes:
                with mock.patch.object(g.sys, "argv", ["x", mode, d]):
                    g.main()

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            self.run_all(d, "repeat", "report")
            out = json.loads((Path(d) / "report-2.json").read_text())
            calls = len((Path(d) / "calls.txt").read_text().splitlines())
            shot = json.loads((Path(d) / "repeat-3.json").read_text())
        self.assertEqual(calls, 122 + 6 * 7 + 3 * 7)
        self.assertEqual(len(shot["pairs"]), 6)
        self.assertAlmostEqual(out["gap_points"], .5, places=3)
        self.assertEqual({m["read"] for m in out["months"]}, {1})
        self.assertEqual(out["months"][0]["premium"], 2 * 5e6 + 7 * 5e6)
        self.assertEqual(out["months"][0]["low"], out["months"][0]["high"])
        self.assertEqual(out["items"], {"1. tamanho": "SEGUE", "2. venda": "SEGUE", "3. preço": "SEGUE"})

    def test_changed_history_stops(self):
        self.count = 9001
        with tempfile.TemporaryDirectory() as d, self.assertRaises(SystemExit):
            self.run_all(d, "repeat")

    def test_block_and_cap_stop(self):
        with tempfile.TemporaryDirectory() as d:
            n = g.Net(Path(d))
            with self.assertRaises(SystemExit):
                n.spend("x", g.CAP + 1)
            err = g.urllib.error.HTTPError("u", 429, "", None, None)
            with mock.patch.object(g.urllib.request, "urlopen", side_effect=err), self.assertRaises(SystemExit):
                n.http("https://api.derive.xyz/v3/x", {})
            self.assertIn("429", (Path(d) / "BLOQUEIO.txt").read_text())
            with self.assertRaises(SystemExit):
                n.http("https://api.derive.xyz/v3/x", {})


if __name__ == "__main__":
    unittest.main()
