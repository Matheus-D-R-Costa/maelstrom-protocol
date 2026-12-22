import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from tools.hyperliquid.test_gate_v5b import perp
from tools.hyperliquid.v6_index import (
    CAPITAL, Book, IndexVol, V6Shadow, book_target, cap_assets, cap_direction, inv_vol_weights, parse_ctxs,
    live_balance_filter, rebalance_orders, select, spot_stables, summarize, triage, trader_exposures, triage_order, universe, vol_exposure,
)

NOW = int(datetime(2026, 12, 21, tzinfo=timezone.utc).timestamp() * 1000)


def state(av, positions):
    return {"marginSummary": {"accountValue": str(av)},
            "assetPositions": [{"position": {"coin": c, "szi": str(s), "positionValue": str(v)}} for c, s, v in positions]}


def spot(**balances):
    return {"balances": [{"coin": c, "total": str(v)} for c, v in balances.items()]}


class FakeClient:
    def __init__(self, states, mids, ctxs=None, spots=None):
        self.states, self.mids_, self.ctxs, self.spots = states, mids, ctxs, spots or {}
        self.rate_limited = False

    def info(self, payload, label):
        kind = payload["type"]
        if kind == "spotClearinghouseState":
            return self.spots.get(payload["user"], spot()), None
        if kind == "clearinghouseState":
            s = self.states.get(payload["user"])
            return (s, None) if s is not None else (None, "HTTP 500")
        if kind == "allMids":
            return {k: str(v) for k, v in self.mids_.items()}, None
        return self.ctxs, None


class UniverseTests(unittest.TestCase):
    def test_uses_perp_pnl_not_alltime(self):
        frozen = {"accounts": [{"address": "a", "alltime_pnl_ge_50k": True}, {"address": "b", "alltime_pnl_ge_50k": True},
                               {"address": "c", "alltime_pnl_ge_50k": False}]}
        cache = {"a": perp([5_000] * 12), "b": perp([1_000] * 12), "c": None}   # a: 60k perp; b: 12k perp
        self.assertEqual(universe(frozen, cache), ["a"])

    def test_order_is_seeded_permutation(self):
        addrs = [f"0x{i:04x}" for i in range(200)]
        o = triage_order(list(reversed(addrs)))
        self.assertEqual(o, triage_order(addrs))
        self.assertEqual(sorted(o), addrs)
        self.assertNotEqual(o, addrs)


class WeightTests(unittest.TestCase):
    def test_inverse_vol_cap_and_median_for_short_history(self):
        steady = perp([1_000] * 20)                                   # desvio ~0 -> piso, peso alto
        wild = perp([(-1) ** i * 20_000 for i in range(20)])
        short = perp([1_000] * 5)
        cache = {f"s{i}": steady for i in range(3)} | {f"w{i}": wild for i in range(27)} | {"x": short}
        w = inv_vol_weights(sorted(cache), cache, NOW)
        self.assertAlmostEqual(sum(w.values()), 1.0)
        self.assertAlmostEqual(w["s0"], 0.05)                         # teto de 5%
        self.assertAlmostEqual(w["x"], w["w0"])                       # sem 12 meses -> peso cru mediano


class TargetTests(unittest.TestCase):
    def test_exposures_are_signed_and_relative_to_balance(self):
        e = trader_exposures(state(10_000, [("BTC", 0.1, 20_000), ("ETH", -1, 5_000)]), 0.0)
        self.assertEqual(e, {"BTC": 2.0, "ETH": -0.5})
        self.assertEqual(trader_exposures(state(0, [("BTC", 1, 10)]), 0.0), {})

    def test_low_balance_is_zero_and_leverage_capped_at_3x(self):
        self.assertEqual(trader_exposures(state(9_999, [("BTC", 1, 5_000)]), 0.0), {})
        e = trader_exposures(state(10_000, [("BTC", 1, 40_000), ("ETH", -1, 20_000)]), 0.0)   # 6x bruto -> 3x
        self.assertAlmostEqual(e["BTC"], 2.0)
        self.assertAlmostEqual(e["ETH"], -1.0)
        self.assertIsNone(trader_exposures(None, 0.0))

    def test_unified_account_uses_effective_balance(self):
        # conta unificada: perp US$ 3.432, posição US$ 22.040, US$ 64.446 em stablecoins no spot -> ~0,32x, não 3x
        e = trader_exposures(state(3_432, [("ETH", 1, 22_040)]), 64_446)
        self.assertAlmostEqual(e["ETH"], 22_040 / 67_878)
        self.assertEqual(trader_exposures(state(0, [("BTC", 1, 1_000)]), 9_999), {})       # efetivo < 10 mil
        self.assertEqual(trader_exposures(state(20_000, [("BTC", 1, 1_000)]), -15_000), {})  # empréstimo reduz
        e = trader_exposures(state(2_000, [("BTC", 1, 60_000)]), 18_000)                    # 3x bruto sobre 20 mil
        self.assertAlmostEqual(e["BTC"], 3.0)

    def test_spot_stables_signed_and_only_usd(self):
        self.assertEqual(spot_stables(spot(USDC=100, HYPE=1_000, USDT0=-30, USDE=5, USDH=1, BTC=2)), 76.0)
        self.assertEqual(spot_stables(spot()), 0.0)
        self.assertIsNone(spot_stables(None))
        self.assertIsNone(spot_stables({"error": "x"}))

    def test_asset_cap_then_direction_cap(self):
        self.assertEqual(cap_assets({"BTC": 0.9, "ETH": -0.3}), {"BTC": 0.2, "ETH": -0.2})
        out = cap_direction({"BTC": 0.6, "SOL": 0.2, "ETH": -0.1})
        self.assertAlmostEqual(out["BTC"] + out["SOL"] + out["ETH"], 0.5)
        self.assertAlmostEqual(out["BTC"] / out["SOL"], 3.0)
        self.assertEqual(out["ETH"], -0.1)
        short = cap_direction({"BTC": -0.9, "ETH": 0.1})
        self.assertAlmostEqual(short["BTC"] + short["ETH"], -0.5)

    def test_vol_exposure(self):
        self.assertEqual(vol_exposure([0.01] * 13), 0.5)
        self.assertEqual(vol_exposure([0.0] * 14), 1.0)
        self.assertAlmostEqual(vol_exposure([0.042, -0.042] * 7), 0.5)

    def test_rebalance_thresholds(self):
        orders = rebalance_orders({"BTC": 1_000, "ETH": 1_000, "SOL": 0}, {"BTC": 950, "ETH": 800, "SOL": 40, "XRP": 300})
        self.assertEqual(orders, {"ETH": 200, "XRP": -300})          # BTC < 10%; SOL < US$ 50

    def test_book_b_ignores_locks(self):
        exp = {"t": {"BTC": 3.0, "ETH": 3.0, "SOL": 3.0}}
        a, b = Book("A", "index", "inv_vol", True, "base"), Book("B", "index", "equal", False, "base")
        self.assertEqual(book_target(b, {"t": 1.0}, exp, 0.5, 1_000), {"BTC": 200.0, "ETH": 200.0, "SOL": 200.0})
        self.assertAlmostEqual(sum(book_target(a, {"t": 1.0}, exp, 0.5, 1_000).values()), 250.0)   # 0,6 → 0,5 → × 0,5


class BookTests(unittest.TestCase):
    def test_round_trip_costs_and_funding(self):
        b = Book("A", "index", "inv_vol", True, "base")
        b.trade("BTC", 1_000, 100.0)
        self.assertAlmostEqual(b.equity({"BTC": 100.0}), CAPITAL - 1_000 * 0.0015 - 1_000 * 1.0015 * 0.00045)
        b.trade("BTC", 1_000 * 1.1, 110.0)                             # dobra a posição a 110
        self.assertAlmostEqual(b.units["BTC"], 20.0)
        paid = b.pay_funding({"BTC": 0.0001}, {"BTC": 110.0})
        self.assertAlmostEqual(paid, 20 * 110 * 0.0001)                # comprado paga com taxa positiva
        b.trade("BTC", -20 * 110.0, 110.0)
        self.assertNotIn("BTC", b.units)
        self.assertLess(b.equity({}), CAPITAL + 100)                    # +US$ 100 bruto menos custos

    def test_pess_costs_more(self):
        base, pess = Book("A", "index", "inv_vol", True, "base"), Book("A", "index", "inv_vol", True, "pess")
        for bk in (base, pess):
            bk.trade("ETH", 2_000, 10.0)
        self.assertLess(pess.equity({"ETH": 10.0}), base.equity({"ETH": 10.0}))

    def test_parse_ctxs(self):
        rates, marks = parse_ctxs([{"universe": [{"name": "BTC"}, {"name": "ETH"}]},
                                   [{"funding": "0.0001", "markPx": "100"}, {"funding": "-0.0002", "markPx": "10"}]])
        self.assertEqual(rates, {"BTC": 0.0001, "ETH": -0.0002})
        self.assertEqual(marks["ETH"], 10.0)


class IndexVolTests(unittest.TestCase):
    def test_daily_rollover(self):
        v = IndexVol()
        d0 = datetime(2026, 12, 22, 12, tzinfo=timezone.utc).timestamp() * 1000
        v.step({"BTC": 0.5}, {"BTC": 100.0}, d0)
        v.step({"BTC": 0.5}, {"BTC": 110.0}, d0 + 3_600_000)          # +10% × 0,5 = +5%
        v.step({"BTC": 0.5}, {"BTC": 110.0}, d0 + 86_400_000)         # dia novo fecha o anterior
        self.assertEqual(len(v.daily), 1)
        self.assertAlmostEqual(v.daily[0], 0.05)


class ShadowTests(unittest.TestCase):
    def test_step_rebalances_logs_and_resumes(self):
        watch = {"weights": {"index": {"t1": 0.5, "t2": 0.5}, "control": {"t3": 1.0}}}
        states = {"t1": state(10_000, [("BTC", 1, 10_000)]), "t2": state(10_000, [("ETH", -1, 5_000)]),
                  "t3": state(10_000, [("BTC", 1, 1_000)])}
        ctxs = [{"universe": [{"name": "BTC"}, {"name": "ETH"}]}, [{"funding": "0", "markPx": "100"},
                                                                  {"funding": "0", "markPx": "10"}]]
        clock = [1_766_400_000.0]
        with tempfile.TemporaryDirectory() as d:
            sh = V6Shadow(watch, Path(d), FakeClient(states, {"BTC": 100.0, "ETH": 10.0}, ctxs), clock=lambda: clock[0])
            sh.step()
            a = next(b for b in sh.books if b.key == "A|base")
            # alvo: BTC 0,5 → teto 0,2; ETH −0,25 → −0,2; líquido 0; exposição de aquecimento 0,5
            self.assertAlmostEqual(a.units["BTC"] * 100, 1_000, delta=1)
            self.assertAlmostEqual(a.units["ETH"] * 10, -1_000, delta=1)
            c = next(b for b in sh.books if b.key == "C|base")
            self.assertAlmostEqual(c.units["BTC"] * 100, 500, delta=1)
            kinds = [json.loads(line)["kind"] for p in Path(d).glob("events-*.jsonl") for line in p.read_text().splitlines()]
            self.assertIn("trade", kinds)
            self.assertIn("mark", kinds)
            again = V6Shadow(watch, Path(d), FakeClient({}, {}), clock=lambda: clock[0])
            self.assertTrue(again.load_state())
            self.assertEqual(next(b for b in again.books if b.key == "A|base").units, a.units)
            out = summarize(Path(d))
            self.assertEqual(out["marks"], 1)
            self.assertLess(out["books"]["A|pess"]["equity"], out["books"]["A|base"]["equity"])

    def test_spot_refreshed_on_rebalance_pace_and_cached(self):
        watch = {"weights": {"index": {"t1": 1.0}, "control": {"t1": 1.0}}}
        clock = [1_766_400_000.0]
        st = {"t1": state(0, [("BTC", 1, 10_000)])}
        with tempfile.TemporaryDirectory() as d:
            client = FakeClient(st, {"BTC": 1.0}, spots={"t1": spot(USDC=20_000)})
            calls = []
            orig = client.info
            client.info = lambda p, l: (calls.append(p["type"]), orig(p, l))[1]
            sh = V6Shadow(watch, Path(d), client, clock=lambda: clock[0])
            sh.step()
            self.assertEqual(sh.exposures["t1"], {"BTC": 0.5})                  # 10 mil ÷ (0 + 20 mil)
            clock[0] += 60
            client.spots = {"t1": {"error": "x"}}                             # antes de 5 min o spot não é relido
            sh.step()
            self.assertEqual(calls.count("spotClearinghouseState"), 1)
            self.assertEqual(sh.exposures["t1"], {"BTC": 0.5})
            clock[0] += 300
            sh.step()                                                         # spot ilegível: mantém o cache
            self.assertEqual(calls.count("spotClearinghouseState"), 2)
            self.assertEqual(sh.stables["t1"], 20_000)
            again = V6Shadow(watch, Path(d), FakeClient({}, {}), clock=lambda: clock[0])
            again.load_state()
            self.assertEqual(again.stables, {"t1": 20_000})

    def test_failed_state_keeps_last_exposure(self):
        watch = {"weights": {"index": {"t1": 1.0}, "control": {"t1": 1.0}}}
        with tempfile.TemporaryDirectory() as d:
            sh = V6Shadow(watch, Path(d), FakeClient({"t1": state(10_000, [("BTC", 1, 10_000)])}, {"BTC": 1.0}))
            sh.poll_states()
            sh.client = FakeClient({}, {"BTC": 1.0})
            sh.poll_states()
            self.assertEqual(sh.exposures["t1"], {"BTC": 1.0})


class SelectTests(unittest.TestCase):
    def test_split_rules(self):
        ev = [{"address": f"a{i}", "passed": i % 2 == 0} for i in range(250)]
        g = select(ev)
        self.assertEqual((len(g["index"]), len(g["control"])), (50, 50))
        self.assertFalse(set(g["index"]) & set(g["control"]))
        self.assertEqual(g["index"][0], "a0")
        g87 = select(ev[:174])                                        # 87 aprovadas -> 43 + 43
        self.assertEqual((len(g87["index"]), len(g87["control"])), (43, 43))
        self.assertEqual(g87["control"][0], "a86")
        g50 = select(ev[:100])                                        # 50 aprovadas -> 25 + 25
        self.assertEqual((len(g50["index"]), len(g50["control"])), (25, 25))
        self.assertIsNone(select(ev[:98]))                            # 49 aprovadas -> nada congelado

    def test_live_balance_filter_keeps_order_and_stops_on_error(self):
        class C:
            rate_limited = False

            def __init__(self, avs):
                self.avs = avs

            def info(self, payload, label):
                av = self.avs.get(payload["user"])
                if av is None:
                    return None, "HTTP 500"
                if payload["type"] == "spotClearinghouseState":
                    return spot(USDC=av[1], HYPE=1_000_000), None
                return state(av[0], []), None
        avs = {"a": (50_000, 0), "b": (2_000, 0), "c": (0, 10_000), "d": (30_000, -25_000)}
        kept, bal, stop = live_balance_filter(C(avs), ["a", "b", "c", "d"])
        self.assertEqual((kept, stop), (["a", "c"], None))                    # c: só spot; d: empréstimo
        self.assertEqual(bal["b"], {"perp": 2_000, "spot_stables": 0, "effective": 2_000})
        self.assertEqual(bal["d"]["effective"], 5_000)
        kept, _, stop = live_balance_filter(C({"a": (50_000, 0)}), ["a", "x"])
        self.assertEqual(kept, [])
        self.assertIn("x", stop)


class TriageTests(unittest.TestCase):
    def _client(self, fail_on=None):
        class C:
            rate_limited = False
            calls = 0

            def info(self, payload, label):
                self.calls += 1
                if payload.get("user") == fail_on:
                    self.rate_limited = True
                    return None, "HTTP 429"
                if payload["type"] == "clearinghouseState":
                    return state(10_000, []), None
                return [], None
        return C()

    def test_stops_on_error_without_recording_and_resumes(self):
        order = ["a", "b", "c", "d"]
        saved = []
        ev, stop = triage(self._client(fail_on="c"), order, NOW, [], lambda e: saved.append(list(e)))
        self.assertEqual([e["address"] for e in ev], ["a", "b"])
        self.assertIn("c", stop)
        self.assertEqual(saved[-1], ev)
        ev2, stop2 = triage(self._client(), order, NOW, ev, lambda e: None)
        self.assertIsNone(stop2)
        self.assertEqual([e["address"] for e in ev2], order)


if __name__ == "__main__":
    unittest.main()
