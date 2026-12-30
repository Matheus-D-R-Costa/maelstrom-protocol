import asyncio
import gzip
import http
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import websockets

from tools.hyperliquid import hip3_maker as h

S = h.BLOCKS["ter-1130"]


def ms(seconds):
    return int((S + seconds) * 1000)


def book(t, bid, ask, coin="x"):
    return [ms(t), coin, "B", bid, ask]


def deal(t, side, px, usd=100.0, buyer="b", seller="s", coin="x", tid=None):
    return [ms(t), coin, "T", side, px, usd / px, buyer, seller, tid if tid is not None else int(t * 1000)]


ON, OFF = [ms(0), "", "ON"], [ms(h.HOURS + 305), "", "OFF"]


class Fees(unittest.TestCase):
    def test_official_formula(self):
        self.assertAlmostEqual(h.fee(h.TIER0, 1.0), .30)
        self.assertAlmostEqual(h.fee(h.TIER3, 1.0), .08)
        self.assertAlmostEqual(h.fee(h.TIER0, 0.0), .15)
        self.assertAlmostEqual(h.fee(h.TIER0, 0.5), .225)

    def test_markets_filter(self):
        u = {"name": "a", "growthMode": "enabled", "deployerFeeScale": "1.0"}
        c = {"impactPxs": ["99.99", "100.01"], "midPx": "100", "dayNtlVlm": "5"}
        got = h.markets([{"universe": [u, u | {"name": "gold", "growthMode": None}, u | {"name": "dead", "isDelisted": True}, u | {"name": "empty"}]},
                         [c, c, c, c | {"impactPxs": None}]])
        self.assertEqual([r["coin"] for r in got], ["a"])
        self.assertAlmostEqual(got[0]["half"], 1.0)

    def test_daily_volume_counts_empty_days(self):
        now = 1000 * h.D + 50
        c = lambda day: {"t": day * h.D * 1000, "v": "28", "o": "1", "c": "3"}
        self.assertEqual(h.daily([c(999), c(972), c(971), c(1000)], now), 4.0)   # hoje e o 29º dia ficam fora


class Snapshot(unittest.TestCase):
    def run_snapshot(self, day):
        def ask(root, body):
            k = body["type"]
            if k == "perpDexs":
                return [None, {"name": "xyz"}]
            if k == "metaAndAssetCtxs":
                n = range(50)
                return [{"universe": [{"name": f"xyz:{i}", "growthMode": "enabled", "deployerFeeScale": "1.0"} for i in n]},
                        [{"impactPxs": [str(100 - .01 * (1 + i / 50)), str(100 + .01 * (1 + i / 50))], "midPx": "100", "dayNtlVlm": str(day)} for i in n]]
            if k == "candleSnapshot":
                t = int(h.time.time() // h.D) * h.D * 1000
                return [{"t": t - i * h.D * 1000, "v": str(day / 100), "o": "100", "c": "100"} for i in range(29)]
            return {"levels": [[{"px": "99.99", "sz": "1"}], [{"px": "100.01", "sz": "1"}]]}
        with mock.patch.object(h, "ask", side_effect=ask) as m:
            return h.snapshot(Path(".")), m.call_count

    def test_pass_stop_and_budget(self):
        r, calls = self.run_snapshot(1e7)
        self.assertEqual((r["verdict"], len(r["chosen"]), calls), ("SEGUE", 20, 62))
        self.assertEqual(r["chosen"][0]["coin"], "xyz:49")
        self.assertAlmostEqual(r["chosen"][0]["top_half"], 1.0)
        self.assertEqual(self.run_snapshot(1e5)[0]["verdict"], "PARAR")

    def test_block_is_permanent(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(h.time, "sleep"):
            err = h.urllib.error.HTTPError("u", 429, "", {}, None)
            with mock.patch("urllib.request.urlopen", side_effect=err) as m:
                for _ in range(2):
                    with self.assertRaises(h.Blocked):
                        h.ask(Path(d), {"type": "perpDexs"})
                self.assertEqual(m.call_count, 1)
            with self.assertRaises(h.Blocked):
                asyncio.run(h.record(Path(d), "ter-1130"))


class Markout(unittest.TestCase):
    def test_sign_for_both_sides(self):
        data = [ON, book(1, 99.99, 100.01), deal(10, "B", 100.01), deal(11, "A", 99.99, tid=2), book(30, 100.09, 100.11), OFF]
        t, cover, side = h.markouts(data, S)
        self.assertEqual((cover, side), (1.0, [2, 2]))
        self.assertEqual([r["maker"] for r in t], ["s", "b"])            # agressor comprou: o maker é o vendedor
        self.assertAlmostEqual(t[0]["m5"], 1.0, 2)                       # ganhou o meio spread
        self.assertAlmostEqual(t[0]["m60"], -9.0, 1)                     # preço subiu depois que vendeu
        self.assertAlmostEqual(t[1]["m60"], 11.0, 1)

    def test_side_check_catches_inversion(self):
        self.assertEqual(h.markouts([ON, book(1, 99, 101), deal(10, "A", 101.0), OFF], S)[2], [0, 1])

    def test_gap_invalidates_only_what_crosses_it(self):
        data = [ON, book(1, 99, 101), deal(10, "B", 101.0), deal(100, "B", 101.0), [ms(120), "", "OFF"], [ms(140), "", "ON"], deal(150, "B", 101.0),
                book(200, 99, 101), deal(210, "B", 101.0), OFF]
        t, cover, _ = h.markouts(data, S)
        self.assertEqual([r["m60"] is not None for r in t], [True, False, True, True])
        self.assertEqual([r["m5"] is not None for r in t], [True, True, False, True])     # aos 155 s ainda não havia livro novo
        self.assertAlmostEqual(cover, 1 - 20 / h.HOURS)

    def test_snapshot_duplicates_and_outside_are_dropped(self):
        data = [ON, book(0, 99, 101), deal(-5, "B", 101.0), deal(5, "B", 101.0), deal(5, "B", 101.0), deal(h.HOURS + 1, "B", 101.0), deal(6, "B", 101.0, buyer="s"), OFF]
        self.assertEqual(len(h.markouts(data, S)[0]), 1)

    def test_truncated_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "a.gz"
            full = gzip.compress(b"".join(json.dumps(deal(i, "B", 101.0)).encode() + b"\n" for i in range(5000)))
            p.write_bytes(full[:len(full) // 2])
            self.assertTrue(0 < len(h.rows(p)) < 5000)
            self.assertEqual(h.online([ON, book(50, 1, 2)], S), [(ms(0), ms(50))])


class Rule(unittest.TestCase):
    def test_verdict(self):
        self.assertEqual(h.verdict(10, 0, 1, 25e3, 21e3, 1)[0], "SEGUE")
        self.assertEqual(h.verdict(10, 0, 1, 19e3, 19e3, 1)[0], "PARAR")
        self.assertEqual(h.verdict(10, 0, 1, 25e3, 19e3, 1)[0], "INCONCLUSIVO")
        self.assertEqual(h.verdict(10, 0, 1, 25e3, 21e3, -1)[0], "INCONCLUSIVO")
        for bad in ((7, 0, 1), (10, .06, 1), (10, 0, .5)):
            self.assertEqual(h.verdict(*bad, 9e9, 9e9, 1)[0], "INCONCLUSIVO")

    def test_income_and_weighting(self):
        t = [{"coin": "x", "usd": 300.0, "m60": 1.0}, {"coin": "x", "usd": 100.0, "m60": -1.0}, {"coin": "x", "usd": 9e9, "m60": None}]
        self.assertEqual(h.margins(t), {"x": .5})
        self.assertAlmostEqual(h.income({"x": .5}, ["x", "y"], {"x": {"volume": 1e8, "fee0": .3}, "y": {}}, "fee0"), .05 * 1e8 * 30 * .2 / 1e4)

    def full(self, good, first=None, blocks=None):
        """Dez blocos simulados: 5 grandes que perdem e 5 pequenos com margem `good` em bp no mercado x."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "snapshot.json").write_text(json.dumps({"chosen": [{"coin": "x", "volume": 1e9, "fee0": .3, "fee3": .08}]}))
            for b, s in h.BLOCKS.items():
                if blocks and b not in blocks:
                    continue
                m = (first if first is not None and b in h.CHOOSE else good) / 1e4
                k = (s - S) * 1000
                data = [ON]
                for i in range(0, h.HOURS, 120):      # o pequeno vende em 100 e o preço anda; o grande vende depois que ele volta
                    n, mid = i // 120 % 5, 100.001 * (1 - m)
                    data += [book(i, 99.999, 100.001), deal(i + 1, "B", 100.001, 100, seller=f"small{n}", tid=i), book(i + 30, mid - .001, mid + .001),
                             book(i + 65, 99.999, 100.001), deal(i + 66, "B", 100.001, 9e3, seller=f"big{n}", tid=i + 1)]
                with gzip.open(root / f"live-{b}.jsonl.gz", "wt") as f:
                    for r in data + [OFF]:
                        f.write(json.dumps([r[0] + k, *r[1:]]) + "\n")
            return h.report(root)

    def test_end_to_end(self):
        r = self.full(1.0)
        self.assertEqual(r["verdict"], "SEGUE")
        self.assertAlmostEqual(r["month"]["fee0"], .05 * 1e9 * 30 * .7 / 1e4, delta=50)
        self.assertAlmostEqual(r["gross_bp"]["small_60s"], 1.0, 3)
        self.assertAlmostEqual(r["gross_bp"]["largest_60s"], .1, 3)
        self.assertEqual(self.full(-1.0)["verdict"], "PARAR")
        self.assertEqual(self.full(.3)["verdict"], "INCONCLUSIVO")       # só paga com a taxa menor
        self.assertEqual(self.full(-1.0, first=1.0)["verdict"], "PARAR")  # venceu na escolha e perdeu na medição
        self.assertEqual(self.full(1.0, first=-1.0)["verdict"], "PARAR")  # nenhum mercado passou na escolha
        self.assertEqual(self.full(1.0, blocks=h.MEASURE)["verdict"], "INCONCLUSIVO")


class Live(unittest.TestCase):
    def go(self, handler, seconds, process=None):
        async def scene(root):
            async with websockets.serve(handler, "127.0.0.1", 0, process_request=process) as srv:
                port = srv.sockets[0].getsockname()[1]
                real = asyncio.sleep

                async def short(s, *_):
                    await real(min(s, .05))
                with mock.patch.object(h.asyncio, "sleep", new=short):
                    await h.record(root, "ter-1130", f"ws://127.0.0.1:{port}", seconds)
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        root = Path(d.name)
        (root / "snapshot.json").write_text(json.dumps({"chosen": [{"coin": "x"}, {"coin": "y"}]}))
        try:
            asyncio.run(scene(root))
            err = None
        except h.Blocked as e:
            err = str(e)
        path = root / "live-ter-1130.jsonl.gz"
        return h.rows(path) if path.exists() else [], err, root

    def test_records_and_reconnects(self):
        asked = []

        async def handler(ws):
            for _ in range(4):
                asked.append(json.loads(await ws.recv())["subscription"])
            await ws.send(json.dumps({"channel": "bbo", "data": {"coin": "x", "time": 1, "bbo": [{"px": "1"}, {"px": "2"}]}}))
            await ws.send(json.dumps({"channel": "trades", "data": [{"coin": "x", "side": "B", "px": "2", "sz": "3", "time": 5, "tid": 9, "users": ["b", "s"]}]}))
            if len(asked) > 4:
                await ws.wait_closed()
        got, err, _ = self.go(handler, 1.5)
        self.assertIsNone(err)
        self.assertEqual([r[2] for r in got], ["ON", "B", "T", "OFF"] * 2)
        self.assertEqual(got[2], [5, "x", "T", "B", 2.0, 3.0, "b", "s", 9])
        self.assertEqual(asked[:4], [{"type": k, "coin": c} for c in "xy" for k in ("bbo", "trades")])

    def test_http_block_stops_everything(self):
        async def refuse(path, headers):
            return http.HTTPStatus.TOO_MANY_REQUESTS, [], b""
        _, err, root = self.go(None, 1, refuse)
        self.assertIn("429", err)
        self.assertTrue((root / "BLOQUEIO.txt").exists())

    def test_too_many_reconnections(self):
        async def drop(ws):
            await ws.close()
        self.assertIn("reconexões", self.go(drop, 5)[1])


if __name__ == "__main__":
    unittest.main()
