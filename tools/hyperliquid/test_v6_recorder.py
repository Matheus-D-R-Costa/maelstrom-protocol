import tempfile
import unittest
from pathlib import Path

from tools.hyperliquid import v6_recorder as rec
from tools.hyperliquid.v6_recorder import Client, CycleAborted, RateLimited, append, cycle, next_slot, spot_names
from tools.hyperliquid.v6_replay import Recorded, records, replay, verdict

T = ["a", "b", "c"]


class Api:
    def __init__(self, fail_at=None, exc=RateLimited):
        self.n, self.fail_at, self.exc, self.kinds = 0, fail_at, exc, []

    def info(self, body):
        self.n += 1
        self.kinds.append(body["type"])
        if self.n == self.fail_at:
            raise self.exc
        return {"spotClearinghouseState": {"balances": [{"coin": "USDC", "total": "20000"}, {"coin": "UBTC", "total": "8.4"}]},
                "clearinghouseState": {"marginSummary": {"accountValue": "20000"}, "assetPositions": []},
                "userAbstraction": "unifiedAccount", "allMids": {"BTC": "100", "@1": "99", "#7": "1"},
                "spotMeta": {"tokens": [{"index": 0, "name": "USDC"}, {"index": 5, "name": "UBTC"}],
                             "universe": [{"name": "@1", "tokens": [5, 0]}, {"name": "@2", "tokens": [0, 5]}]},
                "metaAndAssetCtxs": [{"universe": [{"name": "BTC"}]}, [{"funding": "0.0001", "markPx": "100"}]]}[body["type"]]


class RecorderTests(unittest.TestCase):
    def test_full_cycle_keeps_volatile_spot_and_prices(self):
        r = cycle(Api(), T, 300, True)
        self.assertIsNone(r["stop"])
        self.assertEqual(len(r["accounts"]), 3)
        self.assertEqual(r["accounts"]["a"]["spot"]["balances"][1], {"coin": "UBTC", "total": "8.4"})
        self.assertEqual(r["mids"], {"BTC": "100", "@1": "99"})
        self.assertEqual(r["spot_names"], {"@1": "UBTC"})
        self.assertEqual([a for a, x in r["accounts"].items() if "mode" in x], ["b"])

    def test_first_429_stops_immediately_and_skips_next_slot(self):
        api = Api(fail_at=3)
        r = cycle(api, T, 300, False)
        self.assertEqual((api.n, r["stop"]), (3, "429"))
        self.assertNotIn("mids", r)
        self.assertEqual(next_slot(310, r), 900)
        self.assertEqual(next_slot(310, {"stop": None}), 600)
        self.assertEqual(next_slot(310, None), 600)

    def test_client_raises_on_429_and_aborts_after_repeated_errors(self):
        c = Client(sleep=lambda s: None)
        c._post = lambda b: (429, b"")
        self.assertRaises(RateLimited, c.info, {})
        c._post = lambda b: (502, b"")
        self.assertIsNone(c.info({}))
        self.assertIsNone(c.info({}))
        self.assertRaises(CycleAborted, c.info, {})
        c._post = lambda b: (200, b'{"x":1}')
        self.assertEqual(c.info({}), {"x": 1})

    def test_append_daily_files_and_truncated_tail(self):
        with tempfile.TemporaryDirectory() as d:
            for slot in (86100, 86400, 86700):
                append(Path(d), {"slot": slot})
            files = sorted(Path(d).iterdir())
            self.assertEqual([p.name for p in files], ["rec-1970-01-01.jsonl.gz", "rec-1970-01-02.jsonl.gz"])
            self.assertEqual([r["slot"] for r in records(Path(d))], [86100, 86400, 86700])
            files[1].write_bytes(files[1].read_bytes()[:-5])
            self.assertEqual([r["slot"] for r in records(Path(d))], [86100, 86400])

    def test_stops_after_v6_period(self):
        self.assertGreater(rec.END_TS, 1797956974 + 30 * 86400)   # início da v6: 2026-12-22 16:29:34 UTC


def initial():
    book = {"cash": 10_000.0, "units": {}, "fees": 0, "slippage": 0, "funding": 0, "traded": 0}
    vol = {"frac": {}, "mids": {}, "day": None, "day_growth": 1.0, "daily": [.01, -.01] * 7}
    return {"start_ms": 0, "last": {"rebalance": 0, "funding": 0, "mark": 0, "spot": 0}, "exposures": {}, "stables": {},
            "books": {f"{b}|{s}": dict(book) for b in "ABC" for s in ("base", "pess")}, "vol": {"index": vol, "control": vol}}


def recorded(slot, price, mode="unifiedAccount"):
    acc = {"perp": {"marginSummary": {"accountValue": "20000"},
                    "assetPositions": [{"position": {"coin": "BTC", "szi": "1", "positionValue": "20000"}}]},
           "spot": {"balances": [{"coin": "USDC", "total": "20000"}]}, "mode": mode}
    return {"slot": slot, "accounts": {"a": acc}, "mids": {"BTC": str(price)}, "ctx": {"BTC": ["0", str(price)]}}


class ReplayTests(unittest.TestCase):
    watch = {"weights": {"index": {"a": .1}, "control": {"a": .1}}}

    def test_corrected_balance_doubles_exposure_only_for_unified(self):
        for mode, ratio in (("unifiedAccount", 2.0), ("default", 1.0)):
            recs = [recorded(300, 100, mode), recorded(600, 110, mode)]
            now, fix = (replay(recs, self.watch, initial(), c)["returns"]["A|base"] for c in (False, True))
            self.assertGreater(now, 0)
            self.assertAlmostEqual(fix / now, ratio, places=1)

    def test_cycle_without_prices_is_skipped_and_mode_is_backfilled(self):
        recs = [recorded(300, 100), recorded(600, 100), recorded(900, 110)]
        del recs[0]["accounts"]["a"]["mode"], recs[1]["mids"]
        r = replay(recs, self.watch, initial(), True)
        self.assertEqual((r["start"], r["end"]), (300, 900))
        full = replay([recs[0] | {"accounts": {"a": recorded(300, 100)["accounts"]["a"]}}, recs[2]], self.watch, initial(), True)
        self.assertEqual(r["returns"], full["returns"])

    def test_unknown_mode_is_refused_instead_of_silently_uncorrected(self):
        r = recorded(300, 100)
        del r["accounts"]["a"]["mode"]
        self.assertRaises(ValueError, replay, [r], self.watch, initial(), True)

    def test_missing_account_is_an_error_not_a_zero(self):
        c = Recorded({}, False)
        c.rec = {"accounts": {"a": {"spot": None, "perp": None}}}
        self.assertEqual(c.info({"type": "clearinghouseState", "user": "a"}, ""), (None, "não gravado"))

    def test_rule(self):
        self.assertEqual(verdict(-.01, .01), "INCONCLUSIVO")
        self.assertEqual(verdict(.01, -.01), "INCONCLUSIVO")
        self.assertEqual(verdict(-.01, -.02), "mantém o veredito oficial")
        self.assertEqual(verdict(.01, 0), "INCONCLUSIVO")


if __name__ == "__main__":
    unittest.main()
