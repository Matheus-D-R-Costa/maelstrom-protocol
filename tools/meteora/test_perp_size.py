import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.meteora import perp_size as x

TABLE = {"SOL": {"price": 60.0, "oi": 4e8, "volume": 1e9}, "BTC": {"price": 9e4, "oi": 3e9, "volume": 3e9}, "WIF": {"price": .5, "oi": 2e7, "volume": 1e7}, "kBONK": {"price": .02, "oi": 1e7, "volume": 5e6}}
SOL, USDC = {"address": x.WSOL, "symbol": "SOL", "is_verified": True, "price": 60.0}, {"address": x.USDC, "symbol": "USDC", "is_verified": True, "price": 1.0}


def tok(symbol="$WIF", price=.5, verified=True, address="m"):
    return {"address": address, "symbol": symbol, "is_verified": verified, "price": price}


def pool(i="p", asset="WIF", tvl=1e6, net=1e6, read=True, **k):
    return {"address": i, "asset": asset, "tvl": tvl, "net": net, "gross": net / .9, "read": read, "fees_24h": net / 30} | k


class MatchTests(unittest.TestCase):
    def test_the_right_coin(self):
        for t, want in ((tok(), "WIF"), (tok("wif"), "WIF"), (tok("Bonk", .00002), "kBONK"), (tok("cbBTC", 9.1e4), "BTC"), (SOL, "SOL")):
            self.assertEqual(x.match(t, TABLE)[0], want)

    def test_clones_are_refused(self):
        for t, why in ((tok(price=.52), "preço diferente"), (tok(verified=False), "não verificado"), (tok("Bonk", .02), "preço diferente"), (tok("SOL", 60.0), "cópia de SOL"), (tok("JitoSOL", 70.0), "sem perpétuo"), (tok(price=None), "preço diferente")):
            self.assertEqual(x.match(t, TABLE), (None, why))

    def test_delisted_perps_are_out_and_oi_becomes_dollars(self):
        c = {"markPx": "2", "openInterest": "10", "dayNtlVlm": "5"}
        r = x.perps([{"universe": [{"name": "A"}, {"name": "B", "isDelisted": True}]}, [c, c]])
        self.assertEqual(r, {"A": {"price": 2.0, "oi": 20.0, "volume": 5.0}})

    def test_official_usdc_address(self):                                  # página da Circle
        self.assertEqual(x.USDC, "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v")

    def test_groups(self):
        at = lambda a, b: x.place({"token_x": a, "token_y": b}, TABLE)
        self.assertEqual([at(SOL, USDC), at(USDC, SOL), at(tok(), USDC), at(tok(), SOL), at(tok(), tok("BTC", 9e4)), at(tok("JitoSOL", 70.0), SOL)],
                         [("B", "SOL"), ("B", "SOL"), ("C", "WIF"), ("D", "WIF"), None, None])


class RuleTests(unittest.TestCase):
    def test_example_of_the_plan(self):
        r = x.group([pool(tvl=1e6, net=2e6)], TABLE, False, True)
        self.assertAlmostEqual(r["needed"], .1)
        self.assertEqual((r["verdict"], r["without_top_pool"]["needed"]), ("CABE", None))
        self.assertAlmostEqual(r["capital"], 1e5 * 4 / 3)

    def test_the_cut_is_800_thousand(self):
        verdict = lambda net: x.rule(x.measure([pool(net=net)], TABLE, False)["needed"])
        self.assertEqual((verdict(800_001), verdict(799_000)), ("CABE", "PARAR"))
        self.assertEqual(x.rule(None), "PARAR")

    def test_open_interest_limits_our_share(self):
        s = x.shares({"WIF": 2e7}, TABLE, False)["WIF"]                    # 5% de 20 milhões = 1 milhão em 20 milhões
        self.assertAlmostEqual(s, .05)
        s = x.shares({"BTC": 1e9}, TABLE, True)["BTC"]                     # no D, 5% de 400 milhões em SOL manda
        self.assertAlmostEqual(s, .02)
        two = x.measure([pool("a", tvl=1e7), pool("b", tvl=1e7)], TABLE, False)
        self.assertAlmostEqual(two["share"]["WIF"], .05)                  # soma os pools do mesmo ativo

    def test_inconclusive(self):
        big = pool(net=2e6)
        self.assertEqual(x.group([big], TABLE, False, False)["verdict"], "INCONCLUSIVO")
        self.assertEqual(x.group([big, pool("b", tvl=6e4, net=0, read=False)], TABLE, False, True)["verdict"], "INCONCLUSIVO")
        self.assertEqual(x.group([big, pool("b", tvl=5e4, net=0, read=False)], TABLE, False, True)["verdict"], "CABE")
        self.assertEqual(x.group([pool(net=750_000)], TABLE, False, True)["verdict"], "INCONCLUSIVO")   # a parte do protocolo decide

    def test_old_sample_uses_only_november_and_coins_with_perp(self):
        p = lambda coin, at, fees: {"coin": coin, "opened": at, "fees": fees, "dep": 10.0, "w": 1.0}
        rows = [p("m", x.NOV - 1, 5.0), p("m", x.NOV, 1.0), p("z", x.NOV, 3.0)]
        r = x.old_sample(rows, 3000, {"m": "WIF"})
        self.assertAlmostEqual(r["fees_november"], 3000 * 61 / 30 / 3 * 1 * x.SOL_USD)
        self.assertEqual((r["fees_share"], r["deposits_share"], r["coins_with_perp"]), (.25, .5, 1))


class CollectTests(unittest.TestCase):
    def fake(self, pools):
        raw = [{"universe": [{"name": n} for n in TABLE]}, [{"markPx": str(v["price"]), "openInterest": str(v["oi"] / v["price"]), "dayNtlVlm": "1"} for v in TABLE.values()]]
        c = mock.Mock()
        c._send.return_value = (200, raw)

        def get(path):
            if path.startswith("/pools?"):
                return {"pages": 1, "data": pools}
            if "/dead/" in path:
                raise LookupError(path)
            return {"data": [{"timestamp": t, "volume": 100.0, "fees": 10.0, "protocol_fees": 1.0} for t in (x.NOV - 86400, x.NOV, x.DEC - 86400, x.DEC)]}
        c.get.side_effect = get
        return c

    def raw(self, i, created=x.NOV - 1, x_=None):
        return {"address": i, "name": i, "created_at": created, "tvl": 1e6, "token_x": x_ or SOL, "token_y": USDC, "pool_config": {"bin_step": 1, "base_fee_pct": .1}, "fees": {"24h": 10}, "protocol_fees": {"24h": 1}}

    def test_collects_only_november_of_matched_pools(self):
        c = self.fake([self.raw("live"), self.raw("dead"), self.raw("new", x.DEC * 1000), self.raw("other", x_=tok("ZZZ"))])
        with tempfile.TemporaryDirectory() as d:
            x.collect(c, Path(d))
            h = {r["address"]: r for r in x.read_rows(Path(d) / "history.jsonl")}
        self.assertEqual((set(h), h["live"]["days"], h["live"]["gross"], h["dead"]["read"], h["new"]["read"], h["new"]["gross"]), ({"live", "dead", "new"}, 2, 20.0, False, True, 0.0))

    def test_stops_without_sol_usdc(self):
        with tempfile.TemporaryDirectory() as d, self.assertRaises(x.Blocked):
            x.collect(self.fake([self.raw("a", x_=tok())]), Path(d))

    def test_stops_above_400_pools(self):
        c = self.fake([self.raw(f"p{i}") for i in range(401)])
        with tempfile.TemporaryDirectory() as d, self.assertRaises(x.Blocked):
            x.collect(c, Path(d))
        self.assertEqual(c.get.call_count, 1)


if __name__ == "__main__":
    unittest.main()
