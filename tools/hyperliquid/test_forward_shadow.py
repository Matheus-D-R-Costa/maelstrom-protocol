import json
import tempfile
import unittest
from pathlib import Path

from tools.hyperliquid.forward_shadow import (
    MARGIN, Shadow, ShadowBook, detect_events, executable_price, summarize, walk_book,
)


def fill(t, side, sz, start, coin="BTC", px=100.0, tid=None):
    return {"coin": coin, "side": side, "sz": str(sz), "startPosition": str(start), "time": t,
            "tid": tid if tid is not None else t, "px": str(px)}


def book(bids, asks):
    return {"levels": [[{"px": str(p), "sz": str(s), "n": 1} for p, s in bids],
                       [{"px": str(p), "sz": str(s), "n": 1} for p, s in asks]]}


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


class BookTests(unittest.TestCase):
    def test_allocation_limits(self):
        b = ShadowBook("principal", 1, 3)
        self.assertIsNone(b.try_reserve("t1", "BTC", 1, 0))
        self.assertEqual(b.try_reserve("t1", "ETH", 1, 0), "trader_busy")  # 1 por trader
        for i in range(2, 5):
            self.assertIsNone(b.try_reserve(f"t{i}", "BTC", 1, 0))
        self.assertEqual(b.try_reserve("t9", "BTC", 1, 0), "max_positions")  # 4 globais
        self.assertEqual(dict(b.skips), {"trader_busy": 1, "max_positions": 1})

    def test_pnl_fees_funding_and_stop(self):
        b = ShadowBook("principal", 2, 3)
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

    def test_liquidation_2x_on_gap_and_short_stop(self):
        b = ShadowBook("control", 2, 5)
        b.try_reserve("t", "BTC", -1, 0)
        b.fill_entry("t", "BTC", 100.0, 1)
        self.assertEqual(b.stop_hits({"BTC": 150})[0][2], "liquidated")
        self.assertEqual(b.close("t", "BTC", 150.0, 2, "stop")["pnl"], -MARGIN)
        b1 = ShadowBook("control", 1, 5)
        b1.try_reserve("t", "BTC", -1, 0)
        b1.fill_entry("t", "BTC", 100.0, 1)
        self.assertEqual(b1.stop_hits({"BTC": 110.5}), [("t", "BTC", "stop")])

    def test_no_depth_releases_slot_and_cancel(self):
        b = ShadowBook("principal", 1, 3)
        b.try_reserve("t", "BTC", 1, 0)
        self.assertIsNone(b.fill_entry("t", "BTC", None, 1))
        self.assertEqual(b.positions, {})
        b.try_reserve("t", "ETH", 1, 0)
        b.cancel("t", "ETH")
        self.assertEqual(b.positions, {})


class FakeApi:
    def __init__(self):
        self.fills = {}
        self.calls = []

    def info(self, payload, label):
        self.calls.append(payload["type"])
        if payload["type"] == "userFillsByTime":
            return [f for f in self.fills.get(payload["user"], []) if f["time"] >= payload["startTime"]], None
        if payload["type"] == "l2Book":
            return book([(99.9, 100)], [(100.1, 100)]), None
        if payload["type"] == "allMids":
            return {"BTC": "100.0", "ETH": "10.0"}, None
        return [], None


class Clock:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s


class ShadowEndToEnd(unittest.TestCase):
    def test_signal_to_trades_for_principal_only(self):
        watch = {"principal": [{"address": "0xp"}], "control": [{"address": "0xc"}], "sha256": "x"}
        api, clock = FakeApi(), Clock()
        with tempfile.TemporaryDirectory() as d:
            sh = Shadow(watch, Path(d), api, clock=clock, sleep=clock.sleep)
            now_ms = int(clock.t * 1000)
            api.fills["0xp"] = [fill(now_ms + 10, "B", 1, 0, px=100.0, tid=7)]
            sh.round()
            self.assertEqual(sum(len(b.positions) for b in sh.books if b.group == "principal"), 4)
            self.assertEqual(sum(len(b.positions) for b in sh.books if b.group == "control"), 0)
            api.fills["0xp"].append(fill(now_ms + 20_000, "A", 1, 1, px=101.0, tid=8))
            clock.t += 20
            sh.round()
            trades = [t for b in sh.books for t in b.trades]
            self.assertEqual(len(trades), 4)
            self.assertTrue(all(t["entry"] == 100.1 and t["exit"] == 99.9 for t in trades))  # preço do book, não do alvo
            self.assertEqual({t["delay"] for t in trades}, {3, 5})
            kinds = [json.loads(l)["kind"] for p in Path(d).glob("events-*.jsonl") for l in p.read_text().splitlines()]
            self.assertEqual(kinds.count("entry"), 4)
            self.assertEqual(kinds.count("exit"), 4)
            s = summarize(Path(d))
            self.assertEqual(s["exits"], 4)
            self.assertIn("principal|1x|3s", s["books"])
            self.assertTrue((Path(d) / "state.json").exists())
            sh2 = Shadow(watch, Path(d), api, clock=clock, sleep=clock.sleep)
            self.assertTrue(sh2.load_state())
            self.assertEqual(sh2.books[0].realized, sh.books[0].realized)

    def test_restart_does_not_refire_fill_inside_overlap(self):
        watch = {"principal": [{"address": "0xp"}], "control": [], "sha256": "x"}
        api, clock = FakeApi(), Clock()
        with tempfile.TemporaryDirectory() as d:
            sh = Shadow(watch, Path(d), api, clock=clock, sleep=clock.sleep)
            api.fills["0xp"] = [fill(int(clock.t * 1000) + 10, "B", 1, 0, tid=7)]
            sh.round()
            clock.t += 1  # reinício: o fill ainda cai dentro do OVERLAP_MS de 5 s
            sh2 = Shadow(watch, Path(d), api, clock=clock, sleep=clock.sleep)
            self.assertTrue(sh2.load_state())
            sh2.round()
            kinds = [json.loads(l)["kind"] for p in Path(d).glob("events-*.jsonl") for l in p.read_text().splitlines()]
            self.assertEqual(kinds.count("signal"), 1)
            self.assertEqual(kinds.count("skip"), 0)
            # sem a persistência o mesmo fill seria detectado de novo
            sh3 = Shadow(watch, Path(d), api, clock=clock, sleep=clock.sleep)
            self.assertEqual(len(detect_events(api.fills["0xp"], sh3.seen)), 1)

    def test_target_closing_before_entry_cancels(self):
        watch = {"principal": [{"address": "0xp"}], "control": [], "sha256": "x"}
        api, clock = FakeApi(), Clock()
        with tempfile.TemporaryDirectory() as d:
            sh = Shadow(watch, Path(d), api, clock=clock, sleep=clock.sleep)
            n = int(clock.t * 1000)
            api.fills["0xp"] = [fill(n + 1, "B", 1, 0, tid=1), fill(n + 2, "A", 1, 1, tid=2)]
            sh.round()
            self.assertEqual(sum(len(b.trades) for b in sh.books), 4)  # entrada precede saída (mesma detecção)


if __name__ == "__main__":
    unittest.main()
