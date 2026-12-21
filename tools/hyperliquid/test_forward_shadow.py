import json
import tempfile
import unittest
from pathlib import Path

from tools.hyperliquid.forward_shadow import (
    MARGIN, STATE_SAFETY_POLL_S, Shadow, ShadowBook, backoff_if_limited, detect_events, executable_price,
    guard_reason, parse_positions, summarize, walk_book,
)


def fill(t, side, sz, start, coin="BTC", px=100.0, tid=None):
    return {"coin": coin, "side": side, "sz": str(sz), "startPosition": str(start), "time": t,
            "tid": tid if tid is not None else t, "px": str(px)}


def book(bids, asks):
    return {"levels": [[{"px": str(p), "sz": str(s), "n": 1} for p, s in bids],
                       [{"px": str(p), "sz": str(s), "n": 1} for p, s in asks]]}


def state(*positions):
    """clearinghouseState sintético: (coin, szi, positionValue)."""
    return {"assetPositions": [{"position": {"coin": c, "szi": str(s), "positionValue": str(v)}} for c, s, v in positions]}


class DetectTests(unittest.TestCase):
    def test_open_close_flip_dedupe_and_filters(self):
        seen = set()
        ev = detect_events([fill(1, "B", 1, 0), fill(2, "A", 1, 1), fill(3, "A", 2, 0, tid=3),
                            fill(4, "B", 3, -2), fill(5, "B", 1, 0, coin="xyz:NVDA"),
                            fill(6, "B", 1, 3, tid=6)], seen)  # último só aumenta posição: ignorado
        self.assertEqual([(e["action"], e["dir"]) for e in ev],
                         [("open", 1), ("close", 1), ("open", -1), ("close", -1), ("open", 1)])
        self.assertEqual(detect_events([fill(1, "B", 1, 0)], seen), [])  # dedupe por tid

    def test_same_ms_chain_with_random_tid_is_one_open(self):
        f = [fill(5000, "A", 0.5, 0, tid=900), fill(5000, "A", 1.0, -0.5, tid=100)]
        ev = detect_events(f, set())
        self.assertEqual([(e["action"], e["dir"]) for e in ev], [("open", -1)])


class PriceTests(unittest.TestCase):
    def test_walk_and_side_selection(self):
        b = book([(99, 1), (98, 10)], [(101, 0.1), (102, 10)])
        self.assertAlmostEqual(walk_book(b["levels"][1], 20.2), 20.2 / (10.1 / 101 + 10.1 / 102), places=9)
        self.assertAlmostEqual(executable_price(b, 1, True, 10.0), 101.0)     # long entra: compra ask
        self.assertAlmostEqual(executable_price(b, -1, True, 10.0), 99.0)     # short entra: vende bid
        self.assertAlmostEqual(executable_price(b, 1, False, 10.0), 99.0)     # long sai: vende bid
        self.assertAlmostEqual(executable_price(b, -1, False, 10.0), 101.0)   # short sai: compra ask
        self.assertIsNone(walk_book([{"px": "100", "sz": "0.1"}], 20.0))      # sem profundidade


class GuardTests(unittest.TestCase):
    def pos(self, *p):
        return parse_positions(state(*p))

    def test_parse_positions(self):
        self.assertEqual(self.pos(("BTC", -1.5, 70000.0)), [{"coin": "BTC", "szi": -1.5, "value": 70000.0}])
        self.assertEqual(parse_positions({}), [])

    def test_clean_directional_passes(self):
        reason, info = guard_reason(self.pos(("HYPE", 10, 600.0)), "HYPE")
        self.assertIsNone(reason)
        self.assertAlmostEqual(info["leg_fraction"], 1.0)
        reason, _ = guard_reason(self.pos(("HYPE", 10, 600.0), ("BTC", 1, 400.0)), "HYPE")   # só longs: ok
        self.assertIsNone(reason)

    def test_long_and_short_open_skips(self):
        reason, info = guard_reason(self.pos(("ETH", 40, 61_000.0), ("BTC", -1, 70_000.0)), "ETH")
        self.assertEqual(reason, "long_short")
        self.assertEqual(info["n_open"], 2)

    def test_too_many_positions_skips_first(self):
        p = self.pos(("A", 1, 100.0), ("B", 1, 100.0), ("C", 1, 100.0), ("D", 1, 100.0))
        self.assertEqual(guard_reason(p, "A")[0], "too_many_positions")

    def test_minor_leg_skips(self):
        p = self.pos(("ETH", 40, 95_000.0), ("UNI", 2, 4_000.0))     # UNI ~4% do livro bruto
        self.assertEqual(guard_reason(p, "UNI")[0], "minor_leg")
        self.assertIsNone(guard_reason(p, "ETH")[0])

    def test_missing_position_and_unavailable_state(self):
        self.assertEqual(guard_reason(self.pos(("ETH", 1, 100.0)), "BTC")[0], "position_not_in_state")
        self.assertEqual(guard_reason([], "BTC")[0], "position_not_in_state")
        self.assertEqual(guard_reason(None, "BTC")[0], "guard_unavailable")


class BookTests(unittest.TestCase):
    def test_book_keys_and_variants(self):
        self.assertEqual(ShadowBook("principal", "1x_stop", 3).key, "principal|1x_stop|3s")
        self.assertEqual(ShadowBook("control", "2x_stop", 5).leverage, 2)
        self.assertIsNone(ShadowBook("control", "1x_mirror", 5).stop_pct)

    def test_allocation_limits(self):
        b = ShadowBook("principal", "1x_stop", 3)
        self.assertIsNone(b.try_reserve("t1", "BTC", 1, 0))
        self.assertEqual(b.try_reserve("t1", "ETH", 1, 0), "trader_busy")  # 1 por trader
        self.assertIsNone(b.try_reserve("t2", "ETH", 1, 0))
        self.assertIsNone(b.try_reserve("t3", "SOL", 1, 0))
        self.assertIsNone(b.try_reserve("t4", "HYPE", 1, 0))
        self.assertEqual(b.try_reserve("t9", "ZEC", 1, 0), "max_positions")  # 4 globais
        self.assertEqual(dict(b.skips), {"trader_busy": 1, "max_positions": 1})

    def test_netting_opposite_and_same_coin_cap(self):
        b = ShadowBook("principal", "1x_stop", 3)
        self.assertIsNone(b.try_reserve("t1", "BTC", 1, 0))
        self.assertEqual(b.try_reserve("t2", "BTC", -1, 0), "netting_opposite")
        self.assertIsNone(b.try_reserve("t2", "BTC", 1, 0))                # mesma direção: ok (2º)
        self.assertEqual(b.try_reserve("t3", "BTC", 1, 0), "coin_crowded")   # 3º na mesma moeda/direção
        self.assertIsNone(b.try_reserve("t3", "ETH", -1, 0))                # outra moeda não conta
        self.assertEqual(dict(b.skips), {"netting_opposite": 1, "coin_crowded": 1})

    def test_pnl_fees_funding_and_stop(self):
        b = ShadowBook("principal", "2x_stop", 3)
        b.try_reserve("t", "BTC", 1, 0)
        b.fill_entry("t", "BTC", 100.0, 1)
        self.assertEqual(b.stop_hits({"BTC": 95}), [])
        self.assertEqual(b.stop_hits({"BTC": 89.9}), [("t", "BTC", "stop")])
        tr = b.close("t", "BTC", 110.0, 2, "target", funding_sum=0.001)
        units, notional = 0.4, 40.0
        self.assertAlmostEqual(tr["gross"], 4.0)
        self.assertAlmostEqual(tr["fees"], 0.00045 * (notional + units * 110))
        self.assertAlmostEqual(tr["funding"], -0.001 * units * 100)  # long paga funding positivo
        self.assertAlmostEqual(b.realized, tr["pnl"])
        self.assertEqual(tr["variant"], "2x_stop")

    def test_mirror_variant_has_no_fixed_stop_but_keeps_liquidation_guard(self):
        b = ShadowBook("principal", "1x_mirror", 3)
        b.try_reserve("t", "BTC", 1, 0)
        b.fill_entry("t", "BTC", 100.0, 1)
        self.assertEqual(b.stop_hits({"BTC": 85.0}), [])                    # −15%: 1x_stop teria saído
        self.assertEqual(b.stop_hits({"BTC": 4.0})[0][2], "liquidated")     # 1x só liquida perto de −95%
        s = ShadowBook("principal", "1x_stop", 3)
        s.try_reserve("t", "BTC", 1, 0)
        s.fill_entry("t", "BTC", 100.0, 1)
        self.assertEqual(s.stop_hits({"BTC": 85.0}), [("t", "BTC", "stop")])

    def test_liquidation_2x_on_gap_and_short_stop(self):
        b = ShadowBook("control", "2x_stop", 5)
        b.try_reserve("t", "BTC", -1, 0)
        b.fill_entry("t", "BTC", 100.0, 1)
        self.assertEqual(b.stop_hits({"BTC": 150})[0][2], "liquidated")
        self.assertEqual(b.close("t", "BTC", 150.0, 2, "stop")["pnl"], -MARGIN)
        b1 = ShadowBook("control", "1x_stop", 5)
        b1.try_reserve("t", "BTC", -1, 0)
        b1.fill_entry("t", "BTC", 100.0, 1)
        self.assertEqual(b1.stop_hits({"BTC": 110.5}), [("t", "BTC", "stop")])

    def test_no_depth_releases_slot_and_cancel(self):
        b = ShadowBook("principal", "1x_stop", 3)
        b.try_reserve("t", "BTC", 1, 0)
        self.assertIsNone(b.fill_entry("t", "BTC", None, 1))
        self.assertEqual(b.positions, {})
        b.try_reserve("t", "ETH", 1, 0)
        b.cancel("t", "ETH")
        self.assertEqual(b.positions, {})


class FakeApi:
    def __init__(self):
        self.fills = {}
        self.states = {}
        self.calls = []
        self.state_error = False

    def info(self, payload, label):
        self.calls.append((payload["type"], payload.get("user")))
        if payload["type"] == "userFillsByTime":
            return [f for f in self.fills.get(payload["user"], []) if f["time"] >= payload["startTime"]], None
        if payload["type"] == "clearinghouseState":
            if self.state_error:
                return None, "HTTP 500"
            return self.states.get(payload["user"], state()), None
        if payload["type"] == "l2Book":
            return book([(99.9, 100)], [(100.1, 100)]), None
        if payload["type"] == "allMids":
            return {"BTC": "100.0", "ETH": "10.0"}, None
        return [], None

    def count(self, kind):
        return sum(1 for k, _ in self.calls if k == kind)


class Clock:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s


def kinds_of(d, kind=None):
    recs = [json.loads(l) for p in Path(d).glob("events-*.jsonl") for l in p.read_text().splitlines()]
    return [r for r in recs if kind is None or r["kind"] == kind]


class ShadowEndToEnd(unittest.TestCase):
    def watch(self, control=True):
        return {"principal": [{"address": "0xp"}], "control": [{"address": "0xc"}] if control else [], "sha256": "x"}

    def test_signal_to_trades_for_principal_only(self):
        api, clock = FakeApi(), Clock()
        api.states["0xp"] = state(("BTC", 1, 100.0))
        with tempfile.TemporaryDirectory() as d:
            sh = Shadow(self.watch(), Path(d), api, clock=clock, sleep=clock.sleep)
            now_ms = int(clock.t * 1000)
            api.fills["0xp"] = [fill(now_ms + 10, "B", 1, 0, px=100.0, tid=7)]
            sh.round()
            self.assertEqual(sum(len(b.positions) for b in sh.books if b.group == "principal"), 6)  # 3 variantes x 2 atrasos
            self.assertEqual(sum(len(b.positions) for b in sh.books if b.group == "control"), 0)
            api.fills["0xp"].append(fill(now_ms + 20_000, "A", 1, 1, px=101.0, tid=8))
            api.states["0xp"] = state()
            clock.t += 20
            sh.round()
            trades = [t for b in sh.books for t in b.trades]
            self.assertEqual(len(trades), 6)
            self.assertTrue(all(t["entry"] == 100.1 and t["exit"] == 99.9 for t in trades))  # preço do book, não do alvo
            self.assertEqual({t["delay"] for t in trades}, {3, 5})
            self.assertEqual({t["variant"] for t in trades}, {"1x_stop", "1x_mirror", "2x_stop"})
            ks = [r["kind"] for r in kinds_of(d)]
            self.assertEqual(ks.count("entry"), 6)
            self.assertEqual(ks.count("exit"), 6)
            self.assertEqual(ks.count("guard"), 1)                                  # auditoria do snapshot
            s = summarize(Path(d))
            self.assertEqual(s["exits"], 6)
            self.assertIn("principal|1x_mirror|3s", s["books"])
            self.assertTrue((Path(d) / "state.json").exists())
            sh2 = Shadow(self.watch(), Path(d), api, clock=clock, sleep=clock.sleep)
            self.assertTrue(sh2.load_state())
            self.assertEqual(sh2.books[0].realized, sh.books[0].realized)
            self.assertEqual(sh2.pos_sig, sh.pos_sig)

    def test_guard_skips_hedge_leg_and_logs_reason_per_book(self):
        api, clock = FakeApi(), Clock()
        api.states["0xp"] = state(("ETH", 40, 95_000.0), ("UNI", -2, 4_000.0))     # long + short simultâneos
        with tempfile.TemporaryDirectory() as d:
            sh = Shadow(self.watch(control=False), Path(d), api, clock=clock, sleep=clock.sleep)
            api.fills["0xp"] = [fill(int(clock.t * 1000) + 10, "A", 2, 0, coin="UNI", px=4.5, tid=3)]
            sh.round()
            self.assertEqual(sum(len(b.positions) for b in sh.books), 0)
            skips = kinds_of(d, "skip")
            self.assertEqual(len(skips), 6)
            self.assertEqual({s["reason"] for s in skips}, {"long_short"})
            self.assertEqual(kinds_of(d, "guard")[0]["reason"], "long_short")
            self.assertEqual(summarize(Path(d))["skips"]["principal|1x_stop|3s"], {"long_short": 1})
            self.assertEqual(api.count("l2Book"), 0)                                 # nunca chegou a precificar

    def test_guard_fails_closed_when_state_unavailable(self):
        api, clock = FakeApi(), Clock()
        with tempfile.TemporaryDirectory() as d:
            sh = Shadow(self.watch(control=False), Path(d), api, clock=clock, sleep=clock.sleep)
            api.state_error = True
            sh.round()                                                              # estado indisponível: sem polling de fills
            self.assertEqual(api.count("userFillsByTime"), 0)
            self.assertEqual(kinds_of(d, "error")[0]["where"], "clearinghouseState")

    def test_unchanged_state_skips_fills_poll_until_safety_interval(self):
        api, clock = FakeApi(), Clock()
        api.states["0xp"] = state(("BTC", 1, 100.0))
        with tempfile.TemporaryDirectory() as d:
            sh = Shadow(self.watch(control=False), Path(d), api, clock=clock, sleep=clock.sleep)
            sh.round()                                                              # 1ª vez: sempre consulta fills
            self.assertEqual(api.count("userFillsByTime"), 1)
            clock.t += 20
            sh.round()
            sh.round()
            self.assertEqual(api.count("userFillsByTime"), 1)                       # estado igual: não paga peso 20
            clock.t += STATE_SAFETY_POLL_S
            sh.round()
            self.assertEqual(api.count("userFillsByTime"), 2)                       # varredura de segurança
            api.states["0xp"] = state()
            clock.t += 1
            sh.round()
            self.assertEqual(api.count("userFillsByTime"), 3)                       # mudança de posição dispara consulta

    def test_restart_does_not_refire_fill_inside_overlap(self):
        api, clock = FakeApi(), Clock()
        api.states["0xp"] = state(("BTC", 1, 100.0))
        with tempfile.TemporaryDirectory() as d:
            sh = Shadow(self.watch(control=False), Path(d), api, clock=clock, sleep=clock.sleep)
            api.fills["0xp"] = [fill(int(clock.t * 1000) + 10, "B", 1, 0, tid=7)]
            sh.round()
            clock.t += 1  # reinício: o fill ainda cai dentro do OVERLAP_MS de 5 s
            sh2 = Shadow(self.watch(control=False), Path(d), api, clock=clock, sleep=clock.sleep)
            self.assertTrue(sh2.load_state())
            sh2.round()
            self.assertEqual([r["kind"] for r in kinds_of(d)].count("signal"), 1)
            sh3 = Shadow(self.watch(control=False), Path(d), api, clock=clock, sleep=clock.sleep)
            self.assertEqual(len(detect_events(api.fills["0xp"], sh3.seen)), 1)

    def test_target_closing_before_entry_cancels(self):
        api, clock = FakeApi(), Clock()
        api.states["0xp"] = state(("BTC", 1, 100.0))
        with tempfile.TemporaryDirectory() as d:
            sh = Shadow(self.watch(control=False), Path(d), api, clock=clock, sleep=clock.sleep)
            n = int(clock.t * 1000)
            api.fills["0xp"] = [fill(n + 1, "B", 1, 0, tid=1), fill(n + 2, "A", 1, 1, tid=2)]
            sh.round()
            self.assertEqual(sum(len(b.trades) for b in sh.books), 6)  # entrada precede saída (mesma detecção)


class BackoffTests(unittest.TestCase):
    def test_backoff_clears_flag_and_does_not_stop(self):
        class C:
            rate_limited = True
        slept, logs = [], []
        self.assertTrue(backoff_if_limited(C, lambda kind, **kw: logs.append((kind, kw)), slept.append))
        self.assertFalse(C.rate_limited)
        self.assertEqual(len(slept), 1)
        self.assertGreater(slept[0], 0)
        self.assertEqual(logs[0][0], "error")
        self.assertFalse(backoff_if_limited(C, lambda *a, **k: None, slept.append))
        self.assertEqual(len(slept), 1)


if __name__ == "__main__":
    unittest.main()
