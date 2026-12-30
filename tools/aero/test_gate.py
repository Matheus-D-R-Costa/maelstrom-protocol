import contextlib
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.aero import gate as g

A, B, T0, T1 = ("0x" + c * 40 for c in "abcd")


def reply(items):
    """Resposta do Multicall3 montada à parte: None vira falha."""
    heads, tails, at = b"", b"", 32 * len(items)
    for x in items:
        body = g.word(0 if x is None else 1) + g.word(64) + g.word(len(x or b"")) + (x or b"") + b"\0" * (-len(x or b"") % 32)
        heads, tails, at = heads + g.word(at), tails + body, at + len(body)
    return g.word(32) + g.word(len(items)) + heads + tails


def words(*v):
    return b"".join(map(g.word, v))


class Fake:
    """Rede simulada: responde cada leitura por função."""
    def __init__(self, answers):
        self.answers, self.n = answers, 0

    def many(self, chain, calls):
        self.n += 1
        return [self.answers(to, sig.split("(")[0], args) for to, sig, args in calls]

    def ask(self, chain, to, sig, *args):
        return self.many(chain, [(to, sig, args)])[0]

    def send(self, url, body, label):
        return {"coins": {f"base:{T0}": {"price": 2.0, "decimals": 6}, f"base:{T1}": {"price": 1.0, "decimals": 0},
                          f"optimism:{T0}": {"price": 2.0, "decimals": 6}}}


class Encoding(unittest.TestCase):
    def test_known_selectors(self):
        self.assertEqual(g.data("transferFrom(address,address,uint256)")[:4].hex(), "23b872dd")
        self.assertEqual(g.data("ownerOf(uint256)", (5,)).hex(), "6352211e" + "0" * 63 + "5")
        self.assertEqual(g.bundle([])[:4].hex(), "82ad56cb")

    def test_bundle_layout(self):
        b = g.bundle([(A, "ownerOf(uint256)", (1,)), (B, "totalSupply()", ())])[4:]
        self.assertEqual((g.num(b, 0), g.num(b, 1), g.num(b, 2)), (32, 2, 64))
        second = b[64 + g.num(b, 3):]
        self.assertEqual((g.addr(second), g.num(second, 1), g.num(second, 2), g.num(second, 3)), (B, 1, 96, 4))
        self.assertEqual(second[128:132].hex(), "18160ddd")
        self.assertEqual(len(b) % 32, 0)

    def test_unbundle_keeps_failures(self):
        self.assertEqual(g.unbundle(reply([words(7), None, b"abc"])), [words(7), None, b"abc"])

    def test_relay_config_strings(self):
        name = b"Maxi AERO"
        cfg = words(32) + words(77, 0, 0, 0, 0, 0, 256, 320) + words(len(name)) + name.ljust(32, b"\0") + words(1) + b"M".ljust(32, b"\0")
        r = g.relay_row(A, cfg, words(50000, 25000, 0, 0, 0), words(3 * 10**18), words(200000))
        self.assertEqual((r["token_id"], r["name"], r["protocol_fee"], r["allocator_fee"], r["max_fee"], r["aero"]),
                         (77, "Maxi AERO", .05, .025, .2, 3.0))


class Requests(unittest.TestCase):
    def client(self, root, part="stage1"):
        c = g.Client(Path(root), part)
        c.next = -1e18
        return c

    def test_cap_and_block(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(g.CAPS, {"stage1": 1}), mock.patch.object(g.time, "sleep"):
            ok = mock.MagicMock(status=200, headers={})
            ok.read.return_value = b"{}"
            with mock.patch("urllib.request.urlopen", return_value=contextlib.nullcontext(ok)):
                c = self.client(d)
                self.assertEqual(c.send("http://x", None, "a"), {})
                with self.assertRaises(g.Blocked):
                    c.send("http://x", None, "b")
                with self.assertRaises(g.Blocked):   # o teto sobrevive a reinício
                    self.client(d).send("http://x", None, "c")
        with tempfile.TemporaryDirectory() as d, mock.patch.object(g.time, "sleep"):
            err = g.urllib.error.HTTPError("http://x", 429, "", {}, None)
            with mock.patch("urllib.request.urlopen", side_effect=err), self.assertRaises(g.Blocked):
                self.client(d).send("http://x", None, "a")
            with self.assertRaises(g.Blocked):       # bloqueio registrado impede nova tentativa
                g.Client(Path(d), "stage1")

    def test_rate_limit_inside_rpc_answer(self):
        with tempfile.TemporaryDirectory() as d:
            c = self.client(d)
            with mock.patch.object(c, "send", return_value={"error": {"code": -32016, "message": "over rate limit"}}), self.assertRaises(g.Blocked):
                c.call("base", A, b"")

    def test_refused_batch_is_split_in_order(self):
        with tempfile.TemporaryDirectory() as d:
            c, sizes = self.client(d), []

            def call(chain, to, payload):
                b = payload[4:]
                n = g.num(b, 1)
                sizes.append(n)
                return None if n > 30 else reply([b[64 + g.num(b, 2 + k):][132:164] for k in range(n)])
            with mock.patch.object(c, "call", side_effect=call):
                got = c.many("base", [(A, "ownerOf(uint256)", (k,)) for k in range(60)])
            self.assertEqual([g.num(x, 0) for x in got], list(range(60)))
            self.assertEqual(sizes, [60, 30, 30])
            with mock.patch.object(c, "call", return_value=None), self.assertRaises(g.Blocked):
                c.many("base", [(A, "ownerOf(uint256)", (1,))])


class Stage0(unittest.TestCase):
    def test_code_comparison(self):
        remote = {"V3/src/voter/Voter.sol": {"content": "a  b"}, "V3/src/x.sol": {"content": "new"}, "lib/o.sol": {"content": "?"}}
        self.assertEqual(g.same_code(remote, {"voter/Voter.sol": "a\nb", "x.sol": "old"}), {"files": 2, "different": ["x.sol"]})

    def test_verdict(self):
        good = {m: {"files": 3, "different": []} for m in g.CORE.values()}
        self.assertEqual(g.stage0_verdict(good, False, [True, True])[0], "SEGUE")
        self.assertEqual(g.stage0_verdict(good, True, [False])[0], "SEGUE")
        self.assertEqual(g.stage0_verdict(good, False, [True, False])[0], "PARAR")
        self.assertEqual(g.stage0_verdict(good, False, [])[0], "PARAR")
        for bad in ({"files": 0, "different": []}, {"files": 3, "different": ["voter/Voter.sol"]}):
            self.assertEqual(g.stage0_verdict(good | {"voter/Voter.sol": bad}, True, [True])[0], "INCONCLUSIVO")


class Income(unittest.TestCase):
    def test_fees_use_votes_and_precision(self):
        row = {"at": {0: {"votes": 100, "fee": [0, 0]}, 1: {"votes": 300, "fee": [10**24, 5 * 10**23]}, 2: {"votes": 0, "fee": [10**24, 0]}}}
        self.assertEqual(g.fees(row, 0, 1), [200.0, 100.0])
        self.assertEqual(g.fees(row, 1, 2), [0.0, 0.0])

    def test_dust_votes_do_not_explode(self):
        """Caso real do piloto: taxa creditada quando quase não havia votos, e muitos votos depois."""
        dust = [(words(0, 0), words(0, 0, 10, 1, 0)), (words(5 * 10**24, 0), words(0, 0, 20, 10**24, 0)), (words(5 * 10**24, 10**6), words(0, 0, 30, 10**24, 0))]
        self.assertAlmostEqual(g.exact(dust)[0], 5.0)
        self.assertAlmostEqual(g.exact(dust)[1], 10.0**6)
        row = {"at": {0: {"votes": 1, "fee": [0, 0]}, 1: {"votes": 10**24, "fee": [5 * 10**24, 0]}}}
        self.assertGreater(g.fees(row, 0, 1)[0], 10**24)
        self.assertEqual(g.fees(row | {"exact": {(0, 1): [5.0, 0.0]}}, 0, 1), [5.0, 0.0])

    def test_exact_decays_votes(self):
        self.assertEqual(g.exact([(words(0, 0), words(100, 2, 0, 50, 0)), (words(10**24, 0), words(0, 0, 10, 0, 0))])[0], 130.0)

    def test_refine_only_where_votes_moved(self):
        def answer(to, name, args):
            return words(args[0]) if name == "getPriorSupplyIndex" else \
                words(args[0] * 10**24, 0) if name.startswith("fee") else words(0, 0, args[0], 7, 0)
        rows = [{"rewards": A, "at": {1: {"votes": 5}, 3: {"votes": 10}}}, {"rewards": B, "at": {1: {"votes": 0}, 3: {"votes": 10}}}]
        self.assertEqual(g.refine(Fake(answer), "base", rows, [(1, 3)]), 1)
        self.assertNotIn("exact", rows[0])
        self.assertAlmostEqual(rows[1]["exact"][1, 3][0], 14.0)

    def test_streamed_overlap(self):
        p = words(int(T0, 16), 0, 3 * 10**18, 50, 150, 0)
        self.assertEqual(g.streamed(p, 100, 200), (T0, 150.0))
        self.assertEqual(g.streamed(p, 160, 200)[1], 0.0)

    def test_unpriced_counts_zero_and_decimals(self):
        self.assertEqual(g.usd([(T0, 5e6), (T1, 3.0), (A, 9.0)], {T0: (2.0, 6), T1: (1.0, 0)}), 13.0)

    def test_new_aero_uses_old_price(self):
        new = next(iter(g.AERO))
        c = mock.Mock()
        c.send.return_value = {"coins": {g.OLD_AERO: {"price": .5, "decimals": 18}}}
        self.assertEqual(g.prices(c, "ink", {new}, 1), {new: (.5, 18)})

    def chain(self, to, name, args):
        """Um pool com 100 votos: 1 unidade de taxa por voto por dia em T0 e um incentivo em T1."""
        day = lambda i: g.START + (i - 1) * g.DAY
        return {"gaugeFactories": lambda: words(32, 1, 1), "factoryToGauges": lambda: words(32, 1, int(A, 16)),
                "gaugeToRewards": lambda: words(int(B, 16)), "token0": lambda: words(int(T0, 16)), "token1": lambda: words(int(T1, 16)),
                "globalCheckpointIndex": lambda: words(100), "getPriorSupplyIndex": lambda: words((args[0] - g.START) // g.DAY + 1),
                "supplyAt": lambda: words(100 * 10**6), "feeRewardPerVotingPowerAt": lambda: words(args[0] * 10**24, 0, 0, 0),
                "globalRewardPointHistory": lambda: words(0, 0, day(args[0]), 0, 0), "incentiveCount": lambda: words(1),
                "incentive": lambda: words(int(T1, 16), 0, 10**18, 0, g.START + 7 * g.DAY + 50, 0),
                "userRewardCheckpointIndex": lambda: words(1), "balanceOfNFTAt": lambda: words(40),
                "allocationChainAmounts": lambda: words(40)}[name]()

    def test_onchain_week(self):
        r = g.onchain_week(Fake(self.chain), "base", g.START + 7 * g.DAY)
        self.assertEqual((r["fees"], r["incentives"], r["without_price"]), (7 * 100 * 2.0, 50.0, 0))

    def test_pilot(self):
        r = g.pilot(Fake(self.chain), {"chains": {"base": 95.0, "ink": 5.0}}, [{"token_id": 9}])
        self.assertEqual((r["verdict"], r["fresh_income"], r["relay_votes_traced"]), ("RECONSTRUÍVEL", 1.0, 1.0))
        self.assertEqual(list(r["chains"]), ["base"])
        self.assertFalse([k for k in r if "margin" in k or "ceiling" in k])
        self.assertIn("redes sem leitura", g.pilot(Fake(self.chain), {"chains": {"base": 50.0, "mars": 50.0}}, [{"token_id": 9}])["why"])

    def test_pilot_verdict(self):
        self.assertEqual(g.pilot_verdict(.9, 1.05, [])[0], "RECONSTRUÍVEL")
        for bad in ((.89, 1, []), (1, .8, []), (1, 1.2, []), (1, 1, ["x"])):
            self.assertEqual(g.pilot_verdict(*bad)[0], "NÃO RECONSTRUÍVEL")


class Stage1(unittest.TestCase):
    def series(self, value, skip=()):
        return {g.START + d * g.DAY: {"base": value, "ink": 1.0} for d in range(-3, 60) if d not in skip}

    def test_weeks(self):
        self.assertEqual(g.weekly([self.series(9.0), self.series(1.0)]), ([84.0] * 8, 0))
        self.assertEqual(g.weekly([self.series(9.0)], "base")[0], [63.0] * 8)
        self.assertEqual(g.weekly([self.series(9.0, skip=(5,))])[1], 1)

    def test_days_and_pick(self):
        self.assertEqual(g.days({"totalDataChartBreakdown": [[1, {"OP Mainnet": {"x": 2, "y": 3}, "Robinhood Chain": {"x": 1}}]]}),
                         {1: {"optimism": 5, "robinhood": 1}})
        rows = [{"name": "Aero V2", "slug": "aero-basic", "methodologyURL": "https://g/dexs/aero-v2/index.ts"}, {"name": "Aero", "module": "aero-lite"},
                {"name": "Other", "methodologyURL": "https://g/fees/other/index.ts"}]
        self.assertEqual(g.pick(rows, g.NEW), {"aero-v2": "aero-basic", "aero-lite": "aero"})

    def test_verdict(self):
        need = g.WEEKLY / g.SHARE
        self.assertAlmostEqual(need, 923_076.92, 1)
        self.assertEqual(g.stage1_verdict(need, 0, 1.0)[0], "SEGUE")
        self.assertEqual(g.stage1_verdict(need - 1, 0, 1.1)[0], "PARAR")
        self.assertEqual(g.stage1_verdict(need - 1, 0, 1.3)[0], "INCONCLUSIVO")
        self.assertEqual(g.stage1_verdict(need * 2, 0, .7)[0], "SEGUE")
        self.assertEqual(g.stage1_verdict(need / 3, 0, None)[0], "PARAR")
        self.assertEqual(g.stage1_verdict(need * 2, 1, 1.0)[0], "INCONCLUSIVO")

    def test_cover(self):
        self.assertEqual(g.cover({"a": 5, "b": 80, "c": 15}), ["b", "c"])


if __name__ == "__main__":
    unittest.main()
