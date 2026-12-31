import json
import math
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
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

    def test_windows_fit_the_limit_and_cover_the_month(self):
        for y, m in g.MONTHS:
            (a, b), (c, d) = g.windows(y, m)
            self.assertEqual(b + 1, c)
            self.assertLess(max(b - a, d - c), 30 * 86400_000)
            self.assertEqual(datetime.fromtimestamp((d + 1) / 1000, timezone.utc).day, 1)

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

    def test_photos(self):
        shot = lambda usd, gap: {"usd": usd, "pairs": [{"derive": None if gap is None else .5 - gap / 100, "deribit": .5}] * 4}
        self.assertEqual(g.judge_photos([shot(6e5, .5)] * 3)[:2], ("SEGUE", "SEGUE"))
        self.assertEqual(g.judge_photos([shot(6e5, 2)] * 2 + [shot(1e5, 2)])[:2], ("INCONCLUSIVO", "INCONCLUSIVO"))
        self.assertEqual(g.judge_photos([shot(6e5, 3)] * 3)[1], "FALHOU")
        self.assertEqual(g.judge_photos([shot(6e5, None)] * 3)[1], "FALHOU")          # sem comprador não some da conta
        self.assertEqual(g.judge_photos([shot(6e5, .5)] * 2)[:2], ("INCONCLUSIVO", "INCONCLUSIVO"))


class World(unittest.TestCase):
    """As três etapas contra uma rede falsa."""

    def setUp(self):
        self.pages, self.vol = 9, .5
        d = datetime.now(timezone.utc)
        self.days = [(d + timedelta(days=k)).strftime("%Y%m%d") for k in (5, 22, 29, 60)]
        self.names = [f"BTC-{x}-{s}-{c}" for x in self.days for s in (76000, 78000, 80000, 82000, 84000) for c in "CP"]

    def http(self, n, url, body=None):
        n.spend("x")
        if url.endswith("get_trade_history"):
            return {"pagination": {"count": self.pages * 1000, "num_pages": self.pages}, "trades": [trade(1000 + body["page"], 5), trade(1000 + body["page"], 5, "maker")] * 500}
        if url.endswith("get_vaults"):
            conf = {"cooldown_sec": 1, "management_fee_bps": 1, "performance_fee_bps": 1, "max_slippage_bps": 1}
            return {"vaults": [{"name": "v", "nav_usd": "5.5", "whitelist_only": False, "protocol": {"closed": False, "protocol_fee_share_bps": 1000, "config": conf}}]}
        if url.endswith("get_all_instruments"):
            return {"instruments": [{"instrument_name": x} for x in self.names], "pagination": {"num_pages": 1}}
        price = lambda x, v: g.black(80100, g.parse(x)[1], (g.parse(x)[0] - time.time()) / 31_536_000, v, g.parse(x)[2])
        if url.endswith("get_tickers"):
            return {"tickers": {x: {"b": str(price(x, self.vol - .01)), "I": "80000", "option_pricing": {"f": "80100", "df": "1", "i": str(self.vol)}} for x in self.names if x.split("-")[1] == str(body["expiry_date"])}}
        name = next(x for x in self.names if g.deribit_name(x) in url)
        return {"underlying_price": 80100, "best_bid_price": price(name, .495) / 80100, "mark_iv": 50}

    def books(self, n, names):
        n.spend("orderbook", len(names))
        price = lambda x, v: g.black(80100, g.parse(x)[1], (g.parse(x)[0] - time.time()) / 31_536_000, v, g.parse(x)[2])
        return {x: {"bids": [[str(price(x, self.vol - .01)), "1"], [str(price(x, self.vol - .03)), "50"]], "asks": []} for x in names}

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(g.Net, "http", self.wrap(self.http)), mock.patch.object(g.Net, "books", self.wrap(self.books)), mock.patch.object(g.time, "sleep"), mock.patch("builtins.print"):
            for mode in ("size", "photo", "report"):
                with mock.patch.object(g.sys, "argv", ["x", mode, d]):
                    g.main()
            out, calls = json.loads((Path(d) / "report.json").read_text()), len((Path(d) / "calls.txt").read_text().splitlines())
            shot = json.loads((Path(d) / "photo-1.json").read_text())
        self.assertLessEqual(calls, g.CAP)
        self.assertEqual(shot["expiries"], self.days[1:3])
        self.assertEqual((len(shot["options"]), len(shot["pairs"])), (12, 4))
        self.assertAlmostEqual(shot["usd"], 12 * 80000)                               # só o nível a 1 ponto conta; o de 3 pontos fica fora
        self.assertAlmostEqual(out["gap_points"], .5, delta=.02)
        self.assertEqual(out["items"], {"1. tamanho": "SEGUE", "2. venda": "SEGUE", "3. preço": "SEGUE"})
        self.assertAlmostEqual(out["months"][0]["premium"], 2 * 9 * 500 * 5 * 1005, delta=2e5)

    def wrap(self, f):
        return lambda n, *a: f(n, *a)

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
