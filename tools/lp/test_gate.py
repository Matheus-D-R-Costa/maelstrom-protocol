import gzip
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from tools.lp import gate as g


def overview(name, day, n=95, last=20000):
    return {"totalDataChartBreakdown": [[(last - i) * g.DAY, {name: day, "Outra DEX": 9e9}] for i in range(n)]}


def page(rows):
    data, inc = [], {}
    for i, (a, b, fee, vol) in enumerate(rows):
        for t in (a, b):
            inc[t] = {"id": "n_" + t, "type": "token", "attributes": {"symbol": t}}
        data.append({"id": f"n_{a}{b}{fee}", "attributes": {"name": f"{a} / {b}" + (f" {fee}%" if fee else ""), "volume_usd": {"h24": str(vol)}, "reserve_in_usd": "1"},
                     "relationships": {"base_token": {"data": {"id": "n_" + a}}, "quote_token": {"data": {"id": "n_" + b}}}})
    return {"data": data, "included": list(inc.values())}


class Gate(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        (self.root / "raw").mkdir()

    def put(self, name, obj):
        (self.root / "raw" / f"{name}.json.gz").write_bytes(gzip.compress(json.dumps(obj).encode()))

    def test_volatile(self):
        for pair in (["WETH", "USDC"], ["WBNB", "USDT"], ["cbBTC", "WETH"], ["wstETH", "WETH"], ["USD₮0", "WHYPE"], ["sAVAX", "WAVAX"], ["BTCB", "slisBNB"], ["kHYPE", "WHYPE"], ["EURC", "USDC"]):
            self.assertFalse(g.volatile(pair), pair)
        for pair in (["PEPE", "WETH"], ["AERO", "USDC"], ["CAKE", "WBNB"], ["VIRTUAL", "WETH"], ["JOE", "WAVAX"], ["BETH2", "USDC"], ["HYPER", "USDC"]):
            self.assertTrue(g.volatile(pair), pair)

    def test_names(self):
        import re
        ok = {"PancakeSwap V3": ["PancakeSwap AMM V3", "Pancake AMM V3"], "Uniswap V4": ["Uniswap V4"], "Aero Slipstream": ["Aerodrome Slipstream", "Aero Slipstream"],
              "LFJ": ["Joe V2.2", "Trader Joe LB V2.2", "LFJ V2.1", "Joe V2.1"]}
        no = {"PancakeSwap V3": ["PancakeSwap AMM"], "Uniswap V4": ["Uniswap V3"], "Aero Slipstream": ["Aero V2", "Velodrome Slipstream", "Aerodrome V1"], "LFJ": ["Joe DEX", "LFJ POE"]}
        for d in ok:
            for n in ok[d]:
                self.assertTrue(re.search(g.DEXES[d][1], n, re.I), n)
            for n in no[d]:
                self.assertFalse(re.search(g.DEXES[d][1], n, re.I), n)

    def test_median_of_three_blocks_and_missing_is_not_zero(self):
        days = {100 - i: 1.0 if i < 30 else 5.0 if i < 60 else 2.0 for i in range(90)}
        self.assertEqual(g.blocks(days, 100), [30, 150, 60])
        self.put("BSC-dailySupplySideRevenue", overview("PancakeSwap AMM V3", 1e5))
        s = g.summary(self.root)
        self.assertAlmostEqual(s["PancakeSwap V3"]["ceiling"], 3e6)
        self.assertIsNone(s["Uniswap V4"]["ceiling"])
        self.assertEqual(g.report(self.root)["Uniswap V4"]["verdict"], "INCONCLUSIVO")

    def test_missing_incentives_are_not_zero(self):
        self.put("Aval-dailySupplySideRevenue", overview("Joe V2.2", 100))
        self.assertEqual(g.report(self.root)["LFJ"]["verdict"], "INCONCLUSIVO")
        self.put("yields", {"data": [self.reward(chain="Avalanche", project="joe-v2.2", symbol="WAVAX-USDC")]})
        self.assertAlmostEqual(g.summary(self.root)["LFJ"]["ceiling"], 3e6 + 3000)
        self.put("yields", {"data": []})
        self.assertEqual(g.report(self.root)["LFJ"]["verdict"], "PARAR")

    def test_fees_are_only_an_upper_bound(self):
        self.put("BSC-dailyFees", overview("Pancake AMM V3", 3e5))
        self.put("pools-PancakeSwap-V3-x-1", page([(f"M{i}", "WBNB", 1, 3e6) for i in range(10)]))
        self.put("yields", {"data": [self.reward()]})
        self.put("token-bsc-0xa", {"data": {"attributes": {"price_usd": "1", "volume_usd": {"h24": "9e9"}}}})
        r = g.report(self.root)["PancakeSwap V3"]
        self.assertTrue(r["lp_is_upper_bound"])
        self.assertEqual(r["verdict"], "INCONCLUSIVO")

    def test_hyperevm_choice(self):
        rows = [("Hyperliquid Spot Orderbook", 99), ("Project X", 9), ("HyperSwap V2", 8), ("HyperSwap V3", 7), ("Curve DEX", 6), ("Nest", 5)]
        self.assertEqual(g.hyperevm({"protocols": [{"name": n, "total30d": v, "category": "Dexs"} for n, v in rows] + [{"name": "Unit", "total30d": 50, "category": "Bridge"}]}), ["Project X", "HyperSwap V3"])

    def test_verdict(self):
        self.assertEqual(g.verdict(4e6, 0, 2e6, .9, .3)[0], "SEGUE")
        self.assertEqual(g.verdict(4e6, 0, 2e6, .9, .1)[0], "INCONCLUSIVO")
        self.assertEqual(g.verdict(2e6, 0, 15e5, .9, .9)[0], "INCONCLUSIVO")
        self.assertEqual(g.verdict(4e6, 0, 9e5, .9, .3)[0], "PARAR")
        self.assertEqual(g.verdict(5e5, 0, 0, .9, 1)[0], "PARAR")
        self.assertEqual(g.verdict(5e5, 6e5, 0, .7, 1)[0], "INCONCLUSIVO")
        self.assertEqual(g.verdict(3e5, 6e5, 0, .2, 1)[0], "PARAR")

    def dex(self, rows, lp=2e5, fees=3e5, extra=None):
        self.put("BSC-dailyFees", overview("PancakeSwap AMM V3", fees))
        self.put("BSC-dailySupplySideRevenue", overview("PancakeSwap AMM V3", lp))
        self.put("pools-PancakeSwap-V3-x-1", page(rows))
        self.put("yields", {"data": extra or []})
        return g.report(self.root)["PancakeSwap V3"]

    def test_only_volatile_high_fee_counts(self):
        # 300 mil por dia: 100 mil em cada pool; só um é volátil com 1%
        r = self.dex([("PEPE", "WBNB", 1, 1e7), ("CAKE", "USDT", .25, 4e7), ("USDC", "WBNB", 1, 1e7)])
        self.assertAlmostEqual(r["coverage"], 1)
        self.assertAlmostEqual(r["eligible_month"], 2e6)
        self.assertAlmostEqual(r["volatile_any_fee"], 4e6)
        self.assertEqual((r["verdict"], r["without_top3"]), ("PARAR", 0))

    def test_unseen_and_unknown_fee_are_not_zero(self):
        r = self.dex([("PEPE", "WBNB", 1, 1e7), ("X", "WBNB", None, 9e9)])
        self.assertAlmostEqual(r["coverage"], 1 / 3)
        self.assertAlmostEqual(r["eligible_month"], 2e6)
        self.assertEqual((r["verdict"], r["without_fee"]), ("INCONCLUSIVO", 1))

    def reward(self, **k):
        return {"chain": "BSC", "project": "pancakeswap-amm-v3", "symbol": "PEPE-WBNB", "tvlUsd": 1e8, "apyBase": 0, "apyReward": 36.5, "rewardTokens": ["0xA"], "poolMeta": "1%"} | k

    def test_incentive_needs_a_market(self):
        many = [(f"M{i}", "WBNB", 1, 3e6) for i in range(10)]
        extra = [self.reward()]                                        # 3 milhões em 30 dias, 100 mil por dia
        self.assertEqual(self.dex(many, extra=extra)["incentives_sellable"], 0)
        for volume, want in ((9e5, 0), (1e6, 3e6)):
            self.put("token-bsc-0xa", {"data": {"attributes": {"price_usd": "1", "volume_usd": {"h24": str(volume)}}}})
            r = self.dex(many, extra=extra)
            self.assertAlmostEqual(r["incentives_sellable"], want)
        self.assertEqual((r["verdict"], round(r["incentive_share"], 2)), ("SEGUE", .33))
        self.assertEqual(self.dex(many, extra=[self.reward(symbol="USDC-WBNB")])["incentives_listed"], 0)

    def test_aero_counts_reward_or_fee_never_both(self):
        p = [self.reward(chain="Base", project="aerodrome-slipstream", apyBase=50)]
        self.assertEqual(g.rewards(p, "Base", "Aero Slipstream")[0]["fee"], 0)
        self.assertGreater(g.rewards([self.reward(apyBase=50)], "BSC", "PancakeSwap V3")[0]["fee"], 0)

    def test_budget_block_and_soft_failure(self):
        with mock.patch.object(g.time, "sleep"):
            for code, dead in ((402, False), (429, True)):
                err = urllib.error.HTTPError("u", code, "", {}, None)
                with mock.patch("urllib.request.urlopen", side_effect=err) as m:
                    if dead:
                        for _ in range(2):
                            with self.assertRaises(SystemExit):
                                g.fetch(self.root, "a", "https://h/x")
                        self.assertEqual(m.call_count, 1)
                    else:
                        self.assertIsNone(g.fetch(self.root, "a", "https://h/x"))
            (self.root / "BLOQUEIO.txt").unlink()
            (self.root / "calls.txt").write_text("x\n" * 59)
            ok = mock.MagicMock()
            ok.__enter__.return_value = mock.Mock(read=lambda: b"{}", status=200)
            with mock.patch("urllib.request.urlopen", return_value=ok) as m:
                self.assertEqual(g.fetch(self.root, "b", "https://h/x"), {})
                self.assertEqual(g.fetch(self.root, "b", "https://h/x"), {})      # do disco
                with self.assertRaises(SystemExit):
                    g.fetch(self.root, "c", "https://h/x")
                self.assertEqual(m.call_count, 1)


if __name__ == "__main__":
    unittest.main()
