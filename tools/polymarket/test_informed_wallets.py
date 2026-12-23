import json
import tempfile
import unittest
from pathlib import Path

from tools.polymarket import informed_wallets as iw


def mk(cond="c1", prices=("1", "0"), q="Will X happen?", start="2025-03-01T00:00:00Z", end="2025-03-10T00:00:00Z",
       vol=600_000, fees=False):
    return {"conditionId": cond, "question": q, "outcomes": '["Yes","No"]', "outcomePrices": json.dumps(list(prices)),
            "clobTokenIds": json.dumps([cond + "Y", cond + "N"]), "startDate": start, "endDate": end,
            "volumeNum": vol, "feesEnabled": fees}


class ParseMarket(unittest.TestCase):
    def test_binary_resolved(self):
        m = iw.parse_market(mk())
        self.assertEqual(m["win_token"], "c1Y")
        self.assertFalse(m["excluded"])
        self.assertTrue(iw.in_formation(m))
        self.assertFalse(iw.in_test(m))

    def test_void_and_fraction_rejected(self):
        self.assertIsNone(iw.parse_market(mk(prices=("0.5", "0.5"))))
        self.assertIsNone(iw.parse_market(mk(prices=("0", "0"))))
        self.assertEqual(iw.parse_market(mk(prices=("0.0", "1.0")))["win_token"], "c1N")

    def test_exclusions(self):
        self.assertTrue(iw.parse_market(mk(q="Bitcoin Up or Down on August 14?"))["excluded"])
        self.assertTrue(iw.parse_market(mk(start="2025-03-01T00:00:00Z", end="2025-03-01T20:00:00Z"))["excluded"])
        self.assertFalse(iw.in_formation(iw.parse_market(mk(vol=499_999))))

    def test_test_window(self):
        m = iw.parse_market(mk(start="2026-02-01T00:00:00Z", end="2026-11-30T23:00:00Z"))
        self.assertTrue(iw.in_test(m))
        self.assertFalse(iw.in_test(iw.parse_market(mk(start="2025-12-31T00:00:00Z", end="2026-02-01T00:00:00Z"))))
        self.assertFalse(iw.in_test(iw.parse_market(mk(start="2026-11-01T00:00:00Z", end="2026-12-02T00:00:00Z"))))


def pos(w, cond, tok, avg, size, status="CLOSED"):
    return {"proxy_wallet": w, "condition_id": cond, "token_id": tok, "avg_price": avg, "total_size": size,
            "status": status, "first_entry_at": 1_770_000_000}


class WalletStats(unittest.TestCase):
    def setUp(self):
        self.markets = {c: iw.parse_market(mk(cond=c)) for c in ("a", "b", "c")}

    def test_hold_return_weighted_and_extremes_excluded(self):
        ps = [pos("w", "a", "aY", 0.5, 100),      # ganha: custo 50, pagamento 100
              pos("w", "b", "bY", 0.25, 100),     # ganha: custo 25, pagamento 100
              pos("w", "c", "cN", 0.5, 100),      # perde: custo 50
              pos("w", "c", "cY", 0.02, 1000)]    # extremo: entra no custo e na recorrência, não no retorno
        s = iw.wallet_stats(ps, self.markets, iw.in_formation)
        self.assertEqual(s["markets"], 3)
        self.assertAlmostEqual(s["cost"], 145)
        self.assertAlmostEqual(s["ret"], (200 - 125) / 125)
        self.assertAlmostEqual(s["two_side"], 1 / 3)

    def test_unknown_market_ignored(self):
        s = iw.wallet_stats([pos("w", "zz", "zzY", 0.5, 10)], self.markets, iw.in_formation)
        self.assertEqual(s["markets"], 0)
        self.assertIsNone(s["ret"])

    def test_dedupe_keeps_first(self):
        a = [pos("w", "a", "aY", 0.5, 10, "CLOSED")]
        b = [pos("w", "a", "aY", 0.9, 10, "OPEN"), pos("w", "a", "aN", 0.3, 10, "OPEN")]
        d = iw.dedupe_positions(a, b)
        self.assertEqual(len(d), 2)
        self.assertEqual([p["avg_price"] for p in d if p["token_id"] == "aY"], [0.5])


class MakerFraction(unittest.TestCase):
    def test_uncapped(self):
        self.assertAlmostEqual(iw.maker_fraction([{"timestamp": 1}] * 3, [{"timestamp": 1}] * 10, False), 0.7)

    def test_capped_pages_compare_same_window(self):
        # página com maker cheia cobre só t ≥ 500; página taker vai mais longe no passado
        allr = [{"timestamp": t} for t in range(500, 1500)]
        taker = [{"timestamp": t} for t in range(0, 1500, 4)]
        f = iw.maker_fraction(taker, allr, True)
        n_t = sum(t > 500 for t in range(0, 1500, 4))
        self.assertAlmostEqual(f, 1 - n_t / 999)
        self.assertGreater(f, 0.7)

    def test_empty(self):
        self.assertIsNone(iw.maker_fraction([], [], False))


class Follower(unittest.TestCase):
    def setUp(self):
        self.e = {"wallet": "w", "token": "T", "t0": 1000}

    def rows(self):
        return [{"proxy_wallet": "w", "token_id": "T", "side": "BUY", "price": 0.40, "timestamp": 1100},
                {"proxy_wallet": "x", "token_id": "U", "side": "BUY", "price": 0.70, "timestamp": 1070},
                {"proxy_wallet": "x", "token_id": "T", "side": "BUY", "price": 0.45, "timestamp": 1080},
                {"proxy_wallet": "y", "token_id": "T", "side": "BUY", "price": 0.50, "timestamp": 1320},
                {"proxy_wallet": "z", "token_id": "T", "side": "BUY", "price": 0.55, "timestamp": 1310},
                {"proxy_wallet": "x", "token_id": "T", "side": "BUY", "price": 0.30, "timestamp": 900}]

    def test_first_buy_other_wallet_after_delay(self):
        self.assertEqual(iw.follower_price(self.rows(), False, self.e, 60), ("ok", 0.45))
        self.assertEqual(iw.follower_price(self.rows(), False, self.e, 300), ("ok", 0.55))

    def test_window_and_cap(self):
        late = [{"proxy_wallet": "x", "token_id": "T", "side": "BUY", "price": 0.5, "timestamp": 9000}]
        self.assertEqual(iw.follower_price(late, False, self.e, 60), ("none", None))
        self.assertEqual(iw.follower_price(late, True, self.e, 60), ("cap", None))
        self.assertEqual(iw.follower_price([], True, self.e, 60), ("cap", None))

    def test_net_return_with_fee(self):
        self.assertAlmostEqual(iw.net_return(1.0, 0.5, False), 1.0)
        self.assertAlmostEqual(iw.net_return(1.0, 0.5, True), 1 / (0.5 + 0.05 * 0.25) - 1)
        self.assertAlmostEqual(iw.net_return(0.0, 0.5, True), -1.0)


class Verdict(unittest.TestCase):
    def s(self, mean, lo, n=400, mk=150, h1=0.1, h2=0.1, top=0.1):
        return {"n": n, "markets": mk, "mean": mean, "ci95": [lo, mean + 0.05], "half1": h1, "half2": h2,
                "top_market_share": top}

    def test_cases(self):
        ctl = self.s(0.0, -0.05)
        self.assertEqual(iw.verdict(self.s(0.08, 0.02), ctl), "PASSAR")
        self.assertEqual(iw.verdict(self.s(0.08, -0.01), ctl), "PARAR")
        self.assertEqual(iw.verdict(self.s(0.008, 0.001), ctl), "PARAR")
        self.assertEqual(iw.verdict(self.s(0.03, 0.01), ctl), "INCONCLUSIVO")
        self.assertEqual(iw.verdict(self.s(0.08, 0.02, h2=-0.01), ctl), "INCONCLUSIVO")
        self.assertEqual(iw.verdict(self.s(0.08, 0.02, top=0.3), ctl), "INCONCLUSIVO")
        self.assertEqual(iw.verdict(self.s(0.08, 0.02, n=200), ctl), "INCONCLUSIVO")
        self.assertEqual(iw.verdict(self.s(0.08, 0.02), self.s(0.09, 0.01)), "PARAR")

    def test_summarize_and_bootstrap(self):
        rets = [("m1", 1, 1.0), ("m1", 2, -1.0), ("m2", iw.TEST_MID, 0.5)]
        s = iw.summarize(rets)
        self.assertAlmostEqual(s["mean"], 0.5 / 3)
        self.assertEqual(s["markets"], 2)
        self.assertEqual(s["n_half2"], 1)
        self.assertAlmostEqual(s["top_market_share"], 0.5 / 0.5)
        self.assertLessEqual(s["ci95"][0], s["ci95"][1])


class Selection(unittest.TestCase):
    def test_check_orders(self):
        ranked = [{"wallet": f"w{i}", "ret": r} for i, r in enumerate([0.5, 0.2, 0.0, -0.1, -0.3])]
        top, mid = iw.check_orders(ranked)
        self.assertEqual([r["wallet"] for r in top], ["w0", "w1"])
        self.assertEqual([r["wallet"] for r in mid][:3], ["w2", "w1", "w3"])

    def test_formation_sample_deterministic_and_split(self):
        ms = {}
        for i in range(40):
            end = "2025-03-10T00:00:00Z" if i % 2 else "2025-09-10T00:00:00Z"
            start = "2025-03-01T00:00:00Z" if i % 2 else "2025-09-01T00:00:00Z"
            m = iw.parse_market(mk(cond=f"c{i:02d}", start=start, end=end))
            ms[m["condition"]] = m
        a, b = iw.formation_sample(ms, 10), iw.formation_sample(ms, 10)
        self.assertEqual(a, b)
        self.assertEqual(sum(ms[c]["end"] < iw.ts("2025-07-01") for c in a), 5)

    def test_test_entries_one_per_market(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            m = iw.parse_market(mk(cond="t", start="2026-02-01T00:00:00Z", end="2026-03-01T00:00:00Z"))
            hist = {"CLOSED": [pos("w", "t", "tY", 0.4, 100)], "OPEN": [pos("w", "t", "tN", 0.6, 10, "OPEN")]}
            (root / "history").mkdir()
            (root / "history" / "w.json").write_text(json.dumps(hist))
            ents = iw.test_entries(root, {"t": m}, ["w"])
            self.assertEqual(len(ents), 1)
            self.assertEqual((ents[0]["token"], ents[0]["payout"]), ("tY", 1.0))


class StopRule(unittest.TestCase):
    def client(self, d, answers):
        c = iw.Client(Path(d), pause=0)
        seq = iter(answers)
        c._fetch = lambda url, params: next(seq)
        return c

    def setUp(self):
        self._sleep = iw.time.sleep
        iw.time.sleep = lambda s: None

    def tearDown(self):
        iw.time.sleep = self._sleep

    def test_timeout_retries_then_ok(self):
        with tempfile.TemporaryDirectory() as d:
            to = (503, '{"code":"request_timeout"}')
            c = self.client(d, [to, to, to, (200, '{"x":1}')])
            self.assertEqual(c.get("u", {}, "l"), {"x": 1})
            self.assertEqual(c.n, 4)

    def test_timeout_persistent_fails_item_and_streak_stops(self):
        with tempfile.TemporaryDirectory() as d:
            to = (503, '{"code":"request_timeout"}')
            c = self.client(d, [to] * 12)
            for k in range(2):
                c.item(Path(d) / f"i{k}.json", lambda: c.get("u", {}, "l"))
                self.assertTrue(json.loads((Path(d) / f"i{k}.json").read_text())["failed"])
            with self.assertRaises(SystemExit):
                c.item(Path(d) / "i2.json", lambda: c.get("u", {}, "l"))

    def test_success_resets_streak(self):
        with tempfile.TemporaryDirectory() as d:
            to = (503, '{"code":"request_timeout"}')
            c = self.client(d, [to] * 4 + [(200, "{}")] + [to] * 4)
            c.item(Path(d) / "a.json", lambda: c.get("u", {}, "l"))
            c.item(Path(d) / "b.json", lambda: c.get("u", {}, "l"))
            c.item(Path(d) / "c.json", lambda: c.get("u", {}, "l"))
            self.assertEqual(c.streak, 1)

    def test_other_5xx_and_429_stop(self):
        with tempfile.TemporaryDirectory() as d:
            c = self.client(d, [(500, "x"), (502, "y")])
            with self.assertRaises(SystemExit):
                c.get("u", {}, "l")
            c = self.client(d, [(429, "")])
            with self.assertRaises(SystemExit):
                c.get("u", {}, "l")
            c = self.client(d, [(500, "x"), (200, "[]")])
            self.assertEqual(c.get("u", {}, "l"), [])

    def test_4xx_returns_none(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(self.client(d, [(422, "bad")]).get("u", {}, "l"))


class Parallel(unittest.TestCase):
    def test_run_writes_all_and_respects_global_spacing(self):
        with tempfile.TemporaryDirectory() as d:
            c = iw.Client(Path(d), pause=0.02, workers=4)
            starts = []
            def fake(url, params):
                starts.append(iw.time.monotonic())
                return 200, "{}"
            c._fetch = fake
            jobs = [(Path(d) / f"j{k}.json", lambda k=k: c.get("u", {"k": k}, f"l{k}")) for k in range(12)]
            c.run(jobs, "t")
            self.assertEqual(len(list(Path(d).glob("j*.json"))), 12)
            self.assertEqual(c.n, 12)
            starts.sort()
            self.assertGreaterEqual(min(b - a for a, b in zip(starts, starts[1:])), 0.015)

    def test_stop_propagates(self):
        with tempfile.TemporaryDirectory() as d:
            c = iw.Client(Path(d), pause=0, workers=3)
            c._fetch = lambda url, params: (429, "")
            jobs = [(Path(d) / f"j{k}.json", lambda k=k: c.get("u", {}, f"l{k}")) for k in range(10)]
            with self.assertRaises(SystemExit):
                c.run(jobs, "t")
            self.assertTrue(c.stopped)
            self.assertLess(c.n, 10)


if __name__ == "__main__":
    unittest.main()
