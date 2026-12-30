import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from tools.liquity import gate as g


def answer(values):
    """Resposta de aggregate3 montada à mão."""
    items = [g.word(1) + g.word(64) + g.word(32) + g.word(v) for v in values]
    return "0x" + g.word(32) + g.word(len(values)) + "".join(g.word(32 * len(values) + 128 * i) for i in range(len(values))) + "".join(items)


def point(i, rate=.05, debt=1e8, fees=0.0, scale=0):
    """Dívida `debt` por ramo, 50 mi depositados, contador B crescendo com 75% dos juros mais `fees` por foto."""
    b = int(i * (g.SPLIT * rate * debt * 15 / 365 + fees) / 5e7 * 1e36)
    return {"block": i * g.STEP, "time": i * 15 * 86400, "supply": 3 * debt,
            **{n: {"yearly": rate * debt, "debt": debt, "shut": 0, "deposits": 5e7, "P": 10**36, "scale": scale, "B": b, "S": 0} for n in g.BRANCHES}}


def liquidation(block, debt, coll, price):
    v = [int(debt * 1e18), 0, 0, 0, int(coll * 1e18), 0, 0, 0, 0, int(price * 1e18)]
    return {"blockNumber": hex(block), "data": "0x" + "".join(map(g.word, v))}


def raw(logs=(), **k):
    return {"points": [point(i, **k) for i in range(g.POINTS)], "logs": {"WETH": list(logs), "wstETH": [], "rETH": []}}


class Gate(unittest.TestCase):
    def test_known_hashes(self):
        self.assertEqual(g.sha("totalSupply()")[:8], "18160ddd")
        self.assertEqual(g.sha("aggregate3((address,bool,bytes)[])")[:8], "82ad56cb")
        self.assertEqual(g.LIQUIDATION, "0x7243af9a1cff94d3429b2ee00b78c1c10589259f20dc167cb67704f38f9e824e")

    def test_encoding_layout(self):
        b = bytes.fromhex(g.encode(g.plan())[10:])
        n = lambda at: int.from_bytes(b[at:at + 32], "big")
        self.assertEqual((n(0), n(32), len(b) % 32), (32, 26, 0))
        for i, (target, sig) in enumerate(g.plan()):
            at = 64 + n(64 + 32 * i)
            size = n(at + 96)
            self.assertEqual((n(at), n(at + 32), n(at + 64), size), (int(target, 16), 0, 96, 36 if "uint256" in sig else 4))
            self.assertEqual(b[at + 128:at + 132].hex(), g.sha(sig)[:8])

    def test_decode(self):
        self.assertEqual(g.decode(answer([7, 8, 9]), 3), [7, 8, 9])
        with self.assertRaises(ValueError):
            g.decode("0x", 3)

    def test_interest_two_ways(self):
        r = g.report(raw())
        want = 3 * .75 * .05 * 1e8 * 30 / 365
        self.assertAlmostEqual(r["month_average"], want, delta=1)
        self.assertAlmostEqual(r["months"][0]["interest_by_counter"], want, delta=1)
        self.assertAlmostEqual(r["average_rate"][0], .05)
        self.assertEqual(r["verdict"], "PARAR")
        self.assertAlmostEqual(g.report(raw(fees=1e5))["month_average"], want + 6e5, delta=1)   # a taxa de entrada só aparece no contador
        self.assertEqual(g.report(raw(rate=.06))["verdict"], "SEGUE")

    def test_liquidation_gain_and_window(self):
        logs = [liquidation(5, 1000, 1, 1050), liquidation(6, 1000, 1, 900), liquidation(2 * g.STEP + 1, 100, 1, 110)]
        m = g.report(raw(logs, rate=0.0))["months"]
        self.assertEqual([(x["liquidations"], round(x["liquidation_gain"], 6)) for x in m[:3]], [(2, 50.0), (1, 10.0), (0, 0.0)])

    def test_single_month_does_not_pass(self):
        self.assertEqual(g.verdict([9e6, 1e5, 1e5, 1e5, 1e5, 1e5]), "PARAR")
        self.assertEqual(g.verdict([1e6] * 6), "SEGUE")

    def test_missing_or_rescaled(self):
        self.assertEqual(g.report(raw(scale=1))["verdict"], "INCONCLUSIVO")
        self.assertEqual(g.report({"points": [], "logs": {}})["verdict"], "INCONCLUSIVO")

    def test_collect_budget_fallback_and_block(self):
        def fake(req, timeout):
            body = json.loads(req.data) if req.data else None
            if body is None:
                r = {"result": []}
            elif body["method"] == "eth_blockNumber":
                r = {"result": hex(25_000_000)}
            elif "mevblocker" in req.full_url:
                r = {"error": "missing trie node"}
            else:
                r = {"result": answer([1] * 26)}
            return io.BytesIO(json.dumps(r).encode())
        with tempfile.TemporaryDirectory() as d, mock.patch.object(g.time, "sleep"), mock.patch("builtins.print"):
            with mock.patch("urllib.request.urlopen", side_effect=fake):
                g.collect(Path(d))
            self.assertEqual(len((Path(d) / "calls.txt").read_text().splitlines()), 18)
            for _ in range(2):
                with mock.patch("urllib.request.urlopen", side_effect=fake):
                    g.http(Path(d), g.NODES[1], {"method": "eth_blockNumber"})
            with self.assertRaises(SystemExit):
                g.http(Path(d), g.NODES[1], {"method": "eth_blockNumber"})
        with tempfile.TemporaryDirectory() as d, mock.patch.object(g.time, "sleep"):
            with mock.patch("urllib.request.urlopen", side_effect=urllib.error.HTTPError("u", 403, "", {}, None)) as m:
                for _ in range(2):
                    with self.assertRaises(SystemExit):
                        g.collect(Path(d))
                self.assertEqual(m.call_count, 1)


if __name__ == "__main__":
    unittest.main()
