import json
import tempfile
import unittest
import urllib.error
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from tools.lp import aero_lp as a
from tools.lp import aero_math as m


def pad(*v):
    return b"".join((x % 2 ** 256).to_bytes(32, "big") for x in v)


class Math(unittest.TestCase):
    def run_it(self, events, end, price=lambda b: 1.0, gas=0.0):
        return m.account(events, end, lambda b, x, y: x * price(b) + y, lambda b: 2.0, lambda b: b * 86400.0, gas)

    def test_flat_price_leaves_only_reward_and_costs(self):
        e = [{"kind": "in", "block": 0, "index": 0, "a0": 50, "a1": 50, "liquidity": 9}, {"kind": "aero", "block": 5, "index": 0, "amount": 5},
             {"kind": "out", "block": 10, "index": 0, "liquidity": 9}, {"kind": "collect", "block": 10, "index": 1, "a0": 50, "a1": 50}]
        r = self.run_it(e, {"block": 30, "a0": 0, "a1": 0, "aero": 0}, gas=1)
        self.assertAlmostEqual(r["vs_hold"], 10 - 1 - .03)
        self.assertAlmostEqual(r["dollars"], r["vs_hold"])
        self.assertAlmostEqual(r["usd_days"], 1000)                         # o tempo para na retirada
        self.assertAlmostEqual(m.rate([r]), 30 * 8.97 / 1000)

    def test_double_price_is_dollars_but_not_merit(self):
        # preço 1 -> 4: raiz dobra; o LP sai com metade do token e o dobro do dólar
        e = [{"kind": "in", "block": 0, "index": 0, "a0": 50, "a1": 50, "liquidity": 9}]
        r = self.run_it(e, {"block": 30, "a0": 25, "a1": 100, "aero": 0}, lambda b: 4 if b else 1)
        self.assertAlmostEqual(r["dollars"], 100)
        self.assertAlmostEqual(r["vs_hold"], 200 - 250)

    def test_partial_exit_and_new_deposit(self):
        e = [{"kind": "in", "block": 0, "index": 0, "a0": 0, "a1": 100, "liquidity": 10}, {"kind": "out", "block": 10, "index": 0, "liquidity": 5},
             {"kind": "collect", "block": 10, "index": 1, "a0": 0, "a1": 50}, {"kind": "in", "block": 20, "index": 0, "a0": 0, "a1": 30, "liquidity": 3}]
        r = self.run_it(e, {"block": 30, "a0": 0, "a1": 80, "aero": 1})
        self.assertAlmostEqual(r["usd_days"], 1000 + 500 + 800)
        self.assertAlmostEqual(r["vs_hold"], 2 - .006)

    def test_amounts(self):
        x, y = m.amounts(1e6, -1000, 1000, 1.0)
        self.assertAlmostEqual(x, y)
        self.assertEqual(m.amounts(1e6, -1000, 1000, 9.0)[0], 0)
        self.assertEqual(m.amounts(1e6, -1000, 1000, .1)[1], 0)

    def rows(self, gain, n=400, dollars=None):
        return [{"owner": f"o{i % 200}", "pool": f"p{i % 20}", "moment": i % 40, "when": ("pregão", "noite", "fim de semana")[i % 40 % 3], "vs_hold": gain + (i % 7 - 3) * .1, "vs_hold_swaps": 0, "dollars": gain if dollars is None else dollars, "usd_days": 3000.0} for i in range(n)]

    def test_verdicts(self):
        with mock.patch.object(m, "DRAWS", 400):
            self.assertEqual(m.judge(self.rows(3), 0)["verdict"], "SEGUE")
            self.assertEqual(m.judge(self.rows(-1), 0)["verdict"], "PARAR")
            self.assertEqual(m.judge(self.rows(.3), 0)["why"], "intervalo inteiro abaixo de 1%")
            self.assertEqual(m.judge(self.rows(3, dollars=-1), 0)["why"], "entre os cortes")
            self.assertEqual(m.judge(self.rows(-1, 299), 0)["why"], "amostra abaixo do mínimo")
            self.assertEqual(m.judge(self.rows(3), 30)["why"], "mais de 5% de falhas")
            for change in ({"moment": 1}, {"when": "noite"}):
                self.assertEqual(m.judge([r | change for r in self.rows(3)], 0)["why"], "amostra abaixo do mínimo")
            one = [r | {"vs_hold": 300 if r["moment"] == 3 else 1} for r in self.rows(3)]        # um só momento carrega o ganho
            low, high = m.judge(one, 0)["interval"]
            self.assertGreaterEqual(high - low, m.interval(one, "moment")[1] - m.interval(one, "moment")[0])
            lucky = self.rows(-1)
            for r in lucky:
                if r["owner"] in ("o1", "o2", "o3"):
                    r["vs_hold"] = 500
            self.assertLess(m.without_top(lucky), 0)
            self.assertEqual(m.judge(lucky, 0)["verdict"], "INCONCLUSIVO")


class Collect(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        p = mock.patch.object(a.time, "sleep")
        p.start()
        self.addCleanup(p.stop)

    def test_policy(self):
        block, allow, union, both = 5, 1 << 56 | 5, 2 << 56 | 5, 3 << 56 | 5
        self.assertTrue(a.policy_ok(0) and a.policy_ok(block) and a.policy_ok(both, [5, 6]))
        for bad in ((allow,), (union, [5, 6]), (both, [5, allow]), (both, None), (1 << 63 | block,), (1 << 63 | allow,)):
            self.assertFalse(a.policy_ok(*bad), bad)
        good = {"policies": {s: (5, None) for s in a.SCOPES}, "authorized": [True] * 18, "paused": False, "transfer": True}
        self.assertEqual(a.access(good), [])
        for change in ({"paused": None}, {"transfer": False}, {"authorized": [True, False]}, {"authorized": []}, {"policies": {a.SCOPES[0]: (None, None)}}):
            self.assertTrue(a.access(good | change), change)

    def test_official_list_reads_every_page(self):
        n = a.Node(self.root, "stage0")
        n.http = mock.Mock(side_effect=[{"tokens": [{"contract_address": "0xA"}], "next_page_token": "a+b"}, {"tokens": [{"contract_address": "0xB"}]}])
        self.assertEqual((a.official(n), a.official(n)), ({"0xa", "0xb"},) * 2)
        self.assertIn("page_token=a%2Bb", n.http.call_args[0][0])
        n.seen.clear()
        n.http = mock.Mock(side_effect=[{"tokens": [{"contract_address": "0xA"}], "next_page_token": "x"}, None])
        with self.assertRaises(a.Stop):
            a.official(n)

    def test_new_stock_needs_the_same_rules(self):
        n = a.Node(self.root, "main")
        n.seen["official"] = ["0xold", "0xsame", "0xother", "0xpaused", "0xfailed"]
        zero = {"pass": ["0xold"], "stocks": {t: {"policies": {s: (5, None) for s in a.SCOPES}} for t in ("0xold", "0xfailed")}}
        rule = {"0xsame": (5, 0), "0xother": (6, 0), "0xpaused": (5, 1)}
        n.many = lambda calls: [pad(rule[t][sig.startswith("isPaused")]) for t, sig, _ in calls]
        self.assertEqual(a.cleared(n, zero, [*rule, "0xold", "0xfailed", "0xcrypto"]), {"0xold", "0xsame"})

    def test_calendar(self):
        s = [[datetime.fromtimestamp(t, timezone.utc).strftime("%a %d/%m %H:%M") for t in x] for x in a.sessions()]
        self.assertEqual(s[0], ["Fri 30/10 20:00", "Mon 02/11 15:30"])
        self.assertEqual(s[1], ["Fri 06/11 21:00", "Mon 09/11 15:30"])
        self.assertEqual(s[4], ["Fri 27/11 18:00", "Mon 30/11 15:30"])
        self.assertEqual(datetime.fromtimestamp(a.START, timezone.utc).isoformat()[:10], "2026-10-28")

    def test_prices_both_orders(self):
        n = a.Node(self.root, "main")
        tok = {a.WETH: {"decimals": 18}, a.USDC: {"decimals": 6}, a.BTC: {"decimals": 8}, "0xff": {"decimals": 18}, "0x01": {"decimals": 18}}
        px = a.Prices(n, {a.WETH: "w", a.BTC: "b"}, {"x": {"token0": a.WETH, "token1": "0xff"}, "y": {"token0": "0x01", "token1": a.USDC}, "z": {"token0": "0x01", "token1": "0xff"}}, tok)
        px.sqrt = {(1, "w"): (3000e6 / 1e18) ** .5, (1, "b"): (1e8 / 90000e6) ** .5, (1, "x"): 1000 ** .5, (1, "y"): (5e6 / 1e18) ** .5, (1, "z"): 1.0}
        self.assertAlmostEqual(px.ref(1, a.WETH), 3000)
        self.assertAlmostEqual(px.ref(1, a.BTC), 90000)
        self.assertAlmostEqual(px.value("x", 1, 1e18, 1000e18), 6000)
        self.assertAlmostEqual(px.value("y", 1, 2e18, 5e6), 15)
        with self.assertRaises(KeyError):
            px.value("z", 1, 1, 1)

    def test_group(self):
        t = {k: {"symbol": s} for k, s in ((a.USDC, "USDC"), (a.WETH, "WETH"), ("0xs", "NVDAc"), ("0xv", "VVV"), ("0xe", "EURC"))}
        g = lambda x, y, ok=("0xs",): a.group({"token0": x, "token1": y}, t, {"0xs"}, set(ok))
        self.assertEqual((g("0xs", a.USDC), g("0xv", a.WETH), g(a.WETH, a.USDC), g("0xe", a.USDC), g("0xv", "0xe")), ("ações", "criptos", None, None, None))
        self.assertIsNone(g("0xs", a.USDC, ()))

    def test_clock_finds_the_change_of_pace(self):
        turn = (53556127, 1793901601)
        real = lambda b: 1686789347 + 2 * b if b <= turn[0] else turn[1] + (b - turn[0]) // 5
        with mock.patch.object(a, "CLOCK", list(a.CLOCK)), mock.patch.object(a, "stamp", lambda n, b: real(b)):
            self.assertLessEqual(max(map(abs, a.set_clock(None))), 1)
            self.assertEqual(a.CLOCK[2], turn)
            self.assertLessEqual(abs(real(a.block_at(a.STOP)) - a.STOP), 1)
            self.assertAlmostEqual(a.when(a.later(turn[0] - 900, 3600)) - a.when(turn[0] - 900), 3600, delta=1)
            self.assertEqual(a.later(turn[0] - 900, 3600), turn[0] + 9000)

    def test_moments(self):
        utc = lambda *x: datetime(2026, *x, tzinfo=timezone.utc).timestamp()
        for x, want in (((10, 28, 13, 29), "noite"), ((10, 28, 13, 30), "pregão"), ((10, 28, 20, 0), "noite"), ((10, 30, 20, 0), "fim de semana"), ((11, 2, 14, 29), "fim de semana"), ((11, 2, 14, 30), "pregão"),
                        ((11, 26, 16, 0), "noite"), ((11, 27, 17, 59), "pregão"), ((11, 27, 18, 0), "fim de semana"), ((11, 28, 16, 0), "fim de semana")):
            self.assertEqual(a.session(utc(*x)), want, x)
        every = a.order()
        self.assertEqual((len(every), len(set(every))), ((a.STOP - a.START) // a.WINDOW,) * 2)
        kinds = [a.session(t) for t in every]
        for size in (a.TRIAL, *a.MOMENTS):
            for k in set(kinds):
                self.assertAlmostEqual(kinds[:size].count(k), size * kinds.count(k) / len(kinds), delta=1.01)
        self.assertGreaterEqual(kinds[:a.TRIAL].count("pregão"), 2)
        self.assertGreaterEqual(kinds[:60].count("pregão"), 10)

    def test_stops_for_d050(self):
        n = a.Node(self.root, "main")
        self.assertEqual((len(a.D050), datetime.fromtimestamp(a.D050[0], timezone.utc).isoformat()[:16]), (10, "2027-01-02T17:00"))
        with mock.patch.object(a.time, "time", lambda: a.D050[3] - 1700), mock.patch("urllib.request.urlopen") as net, self.assertRaises(a.Stop):
            n.rpc("x", [])
        self.assertEqual((net.call_count, n.total), (0, 0))
        self.assertFalse((self.root / "BLOQUEIO.txt").exists())

    def trial(self, **k):
        return {"found": {"ações": 24, "criptos": 48}, "calls_moment": 40, "steps_moment": {1: 40, 2: 34, 5: 26, 10: 20}, "tally": {"born": 300, "hidden": 30}, "owners_ok": [10, 20, 20], "aero": [9, 10], "amounts": [10, 10], "prices": [{"gap": -.01}] * 10} | k

    def test_plan(self):
        p = a.plan(self.trial(), 1500)
        self.assertEqual((p["fails"], p["count"], p["fine"]), ([], 180, 1))
        for bad, why in (({"found": {"ações": 9, "criptos": 9}}, "amostra do piloto"), ({"tally": {"born": 100, "hidden": 11}}, "posições invisíveis"), ({"tally": {"born": 0, "hidden": 0}}, "posições invisíveis"), ({"owners_ok": [9, 20, 20]}, "donos"),
                         ({"owners_ok": [10, 19, 20]}, "donos"), ({"aero": [8, 10]}, "AERO"), ({"aero": [9, 9]}, "AERO"), ({"amounts": [9, 10]}, "tokens"), ({"prices": [{"gap": -.0101}] * 10}, "preço"), ({"prices": [{"gap": 0}] * 9}, "preço"),
                         ({"calls_moment": 900}, "projeção"), ({"found": {"ações": 10, "criptos": 12}}, "projeção")):
            self.assertIn(why, a.plan(self.trial(**bad), 1500)["fails"], bad)
        self.assertEqual(a.plan(self.trial(found={"ações": 2, "criptos": 60}), 1500)["fails"], [])      # um grupo raro não derruba o outro

    def test_owner_kind(self):
        self.assertEqual([a.owner_kind(*x) for x in (("0x", False), ("0xef0100ab", True), ("0x60", True), ("0x60", False), (None, False))],
                         ["carteira comum", "carteira comum", "carteira-contrato", "ALM ou outro contrato", "não lido"])

    def test_node_limits(self):
        n = a.Node(self.root, "stage0")
        reply = mock.MagicMock()
        reply.__enter__.return_value = mock.Mock(status=200, headers={}, read=lambda: b'{"result": "0x1"}')
        with mock.patch("urllib.request.urlopen", return_value=reply) as net:
            self.assertEqual([n.rpc("x", [1]), n.rpc("x", [1]), a.Node(self.root, "pilot").rpc("x", [1])], ["0x1"] * 3)
            self.assertEqual(net.call_count, 1)
            n.mine = 40
            with self.assertRaises(a.Stop):
                n.rpc("x", [2])
        n = a.Node(self.root, "pilot")
        with mock.patch("urllib.request.urlopen", side_effect=OSError) as net:
            self.assertIsNone(n.rpc("y", []))
            self.assertEqual(net.call_count, 3)
        with mock.patch("urllib.request.urlopen", side_effect=urllib.error.HTTPError("u", 429, "", {}, None)) as net:
            for _ in range(2):
                with self.assertRaises(a.Stop):
                    n.rpc("y", [])
            self.assertEqual(net.call_count, 1)
        (self.root / "BLOQUEIO.txt").unlink()
        reply.__enter__.return_value.read = lambda: json.dumps({"error": {"code": -32016, "message": "over rate limit"}}).encode()
        with mock.patch("urllib.request.urlopen", return_value=reply), self.assertRaises(a.Stop):
            n.rpc("z", [])


CLOCK = [(0, 1686789347), (53178127, 1793145601), (53556127, 1793901601), (76560122, 1798502400)]


class Whole(unittest.TestCase):
    """Coleta e relatório de ponta a ponta com uma rede falsa. Tudo vale US$ 1; o AERO acumula em ritmo constante."""

    POOLS = {"0x" + "a1" * 20: ("0x" + "11" * 20, "VVV", 1), "0x" + "a2" * 20: ("0x" + "22" * 20, "NVDAc", 1)}
    REF = {t: "0x" + f"{k:02x}" * 20 for k, t in enumerate(a.REFS, 0xb1)}
    NAMES = ("pool()", "token0()", "token1()", "gauge()", "decimals()", "symbol()", "slot0()", "positions(uint256)", "ownerOf(uint256)", "getBasefee()", "getPool(address,address,int24)", "gaugeFactory()", "referralConfig(address)",
             "getRewardGrowthInside(int24,int24,uint256)", "getThreshold()", "entryPoint()", "balanceOf(address)", "policyId(bytes32)", "isPaused(uint8)",
             "voter()", "stakedLiquidity()", "lastCumulativeRewardShare()", "projectedCumulativeRewardShare(address)", "stakedContains(address,uint256)", "earned(address,uint256[])", "rewardGrowthInside(uint256)")
    LOW, HIGH = -277320, -275320

    def setUp(self):
        unit = m.amounts(1, self.LOW, self.HIGH, 1e-6)
        self.liq = int(500e18 / unit[0])
        self.size = sum(x / d for x, d in zip(m.amounts(self.liq, self.LOW, self.HIGH, 1e-6), (1e18, 1e6)))
        self.sel, self.calls, self.lives = {a.digest(k)[:4]: k for k in self.NAMES}, 0, {}
        # uma posição a cada 2,5 s: resto 0 fica aberta; 1 sai em 3,4 dias; 2 vive 100 s; 3 pisca; 4 dobra em 2,5 dias; 5 só entra no gauge após 30 min
        self.first, self.brief = 1000, 1.6
        self.total = int((a.STOP - a.START) / 2.5)

    def life(self, i):
        if not self.first <= i < self.first + self.total:
            return None
        born, k = a.START + 2.5 * (i - self.first) + .35, (i - self.first) % 6
        return born, born + {1: 3.4 * 86400, 2: 100, 3: self.brief}.get(k, 1e9), k

    def answer(self, to, d, block):
        t, sig, arg = a.when(block), self.sel[d[:4]], [a.num(d[4:], i) for i in range((len(d) - 4) // 32)]
        gauge = lambda p: "0x" + p[2:4].replace("a", "c") * 20
        dec = {a.USDC: 6, a.BTC: 8}
        if sig == "positions(uint256)" or sig == "ownerOf(uint256)":
            x = self.life(arg[0])
            if not x or not x[0] <= t < x[1]:
                return None
            pool = list(self.POOLS)[arg[0] // 6 % 2]
            staked = t >= x[0] + ((1800 if arg[0] < self.first + self.total - 200 else 9e9) if x[2] == 5 else 0)
            if sig == "ownerOf(uint256)":
                return pad(int(gauge(pool), 16) if staked else 7)
            size = self.liq * (2 if x[2] == 4 and t > x[0] + 2.5 * 86400 else 1)
            return pad(0, 0, int(self.POOLS[pool][0], 16), int(a.USDC, 16), 1, self.LOW, self.HIGH, size, 0, 0, 0, 0)
        if sig == "getPool(address,address,int24)":
            pair = {f"0x{x:040x}" for x in arg[:2]}
            for p, (t0, _, spacing) in self.POOLS.items():
                if pair == {t0, a.USDC} and arg[2] == spacing:
                    return pad(int(p, 16))
            for token, p in self.REF.items():
                if pair == {token, a.USDC} and arg[2] == 100:
                    return pad(int(p, 16))
            return pad(0)
        # 1 AERO por dia para a liquidez padrão, dando a volta no contador; o pool só grava a cada 5.000 s, e o resto fica pendente no gauge
        grown = lambda x: int((x - a.START) / 86400 * 1e18 * 2 ** 128 / self.liq)
        if sig == "getRewardGrowthInside(int24,int24,uint256)":
            return pad(2 ** 256 - 1000 + grown(t - t % 5000))
        if sig == "projectedCumulativeRewardShare(address)":
            return pad(77 + (grown(t) - grown(t - t % 5000)) * 3 * self.liq // 2 ** 128)
        if sig == "gauge()":
            return pad(int(gauge(to), 16))
        if sig == "earned(address,uint256[])":
            return pad(int(.9e18 * (t - a.START) / 86400 * (2 if self.life(arg[3])[2] == 4 and t > self.life(arg[3])[0] + 2.5 * 86400 else 1)))
        if sig == "decimals()":
            return pad(dec.get(to, 18))
        if sig == "symbol()":
            text = {x[0]: x[1] for x in self.POOLS.values()}.get(to, "WETH").encode()
            return pad(32, len(text)) + text.ljust(32, b"\0")
        if sig == "slot0()":
            for token, p in self.REF.items():
                if p == to:
                    e = dec.get(token, 18) - 6
                    return pad(int(10.0 ** ((-e if token < a.USDC else e) / 2) * 2 ** 96), *[0] * 5)
            return pad(int(1e-6 * 2 ** 96), -276324, *[0] * 4)
        return {"voter()": pad(6), "stakedLiquidity()": pad(3 * self.liq), "lastCumulativeRewardShare()": pad(77), "getBasefee()": pad(10 ** 9), "gaugeFactory()": pad(9), "referralConfig(address)": pad(8, 100_000), "balanceOf(address)": pad(5), "policyId(bytes32)": pad(5), "isPaused(uint8)": pad(0), "stakedContains(address,uint256)": pad(1), "rewardGrowthInside(uint256)": pad(4)}.get(sig)

    def http(self, url, body, label):
        self.calls += 1
        if body is None:
            return {"coins": {f"base:{t}": {"price": 1.0, "timestamp": int(url.split("/")[-2]) - 90} for t in (a.AERO, a.WETH)}}
        q = body["params"]
        if q[0]["to"] == a.NPM if isinstance(q[0], dict) else False:
            size = a.num(bytes.fromhex(q[0]["data"][2:])[4:], 1)
            return {"result": "0x" + pad(*(int(x) for x in m.amounts(size, self.LOW, self.HIGH, 1e-6))).hex()}
        if body["method"] == "eth_getCode":
            return {"result": "0x"}
        if body["method"] == "eth_getStorageAt":
            if q[0] != a.NPM:
                return {"result": a.topic(int(q[1][-4:], 16) % 150 + 1)}
            t = a.when(int(q[2], 16))
            return {"result": a.topic((3 << 176) + self.first + min(self.total, max(0, int((t - a.START - .35) // 2.5 + 1))))}
        d, parts = bytes.fromhex(q[0]["data"][2:])[4:], []
        for k in range(a.num(d, 1)):
            at = 64 + a.num(d, 2 + k)
            to, size = a.addr(d[at:]), a.num(d[at:], 3)
            parts.append(self.answer(to, d[at + 128:at + 128 + size], int(q[1], 16)))
        heads, tails, at = b"", b"", 32 * len(parts)
        for r in parts:
            one = pad(int(r is not None), 64, len(r or b"")) + (r or b"") + b"\0" * (-len(r or b"") % 32)
            heads, tails, at = heads + pad(at), tails + one, at + len(one)
        return {"result": "0x" + (pad(32, len(parts)) + heads + tails).hex()}

    def counted(self, n, *x):
        n.mine += 1
        return self.http(*x)

    def run_pilot(self):
        stock = self.POOLS["0x" + "a2" * 20][0]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(a.Node, "http", lambda n, *x: self.counted(n, *x)), mock.patch.object(a, "set_clock", lambda n: [0.0]):
            n = a.Node(Path(d), "pilot")
            n.keep("official", [stock])
            return a.pilot(n, {"pass": [stock], "stocks": {stock: {"policies": {s: (5, None) for s in a.SCOPES}}}}), n.mine

    def test_pilot_passes_and_fits(self):
        with mock.patch.object(a, "CLOCK", CLOCK), mock.patch.object(a, "PER_POOL", 8):       # só há 2 pools falsos
            out, used = self.run_pilot()
            self.assertEqual(out["fails"], [])
            self.assertGreaterEqual(out["aero"][1], 10)
            self.assertEqual((out["aero"][0], out["amounts"][0]), (out["aero"][1], out["amounts"][1]))
            self.assertLess(used, 1100)
            self.assertTrue(set(out["unseen"]) <= {"menos de 2 s, no gauge"})
            self.brief = .01                                                 # mesmo bloco: a trava pega e o piloto diz o que são
            out, _ = self.run_pilot()
            self.assertEqual((out["fails"], list(out["unseen"])), (["posições invisíveis"], ["nasceu e morreu no mesmo bloco"]))
            self.assertAlmostEqual(out["hidden_share"], 1 / 6, delta=.03)

    def test_collection_and_report(self):
        stock = self.POOLS["0x" + "a2" * 20][0]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(a.Node, "http", lambda n, *x: self.http(*x)), mock.patch("builtins.print"), mock.patch.object(m, "DRAWS", 200), mock.patch.object(a, "CLOCK", CLOCK):
            n = a.Node(Path(d), "main")
            n.keep("official", [stock])
            zero = {"pass": [stock], "stocks": {stock: {"policies": {s: (5, None) for s in a.SCOPES}}}}
            trial = {"count": 16, "fine": 1}
            px, chosen, tally = a.collect(n, zero, trial)
            a.weekend(n, px, chosen)
            before = self.calls
            out = a.report(Path(d), zero, trial)
            self.assertEqual((self.calls, out["missing_reads"], out["tally"]), (before, 0, tally))
            rows = [json.loads(x) for x in (Path(d) / "rows.jsonl").read_text().splitlines()]
        self.assertEqual(sum(g["positions"] for g in out["groups"].values()), len(chosen))
        self.assertEqual([g["failed"] for g in out["groups"].values()], [0, 0])
        self.assertEqual((tally["moments"], tally["born"]), (16, 8 * 16))
        self.assertEqual(tally["hidden"] + len(chosen), tally["born"])       # tudo o que não foi visto está contado
        kinds = set()
        for r in rows:
            born, dead, k = self.life(r["id"])
            kinds.add(k)
            self.assertIn(r["when"], ("pregão", "noite", "fim de semana"))
            if k == 1:
                self.assertAlmostEqual(r["days"], 3.4, delta=.0021)          # precisão de 1 a 2 minutos
            elif k == 2:
                self.assertLess(r["days"], .0021)
            elif k != 3:
                self.assertTrue(29 <= r["days"] <= 30, r)
            days = r["days"] if k != 4 else 2.5 + 2 * (r["days"] - 2.5)
            self.assertAlmostEqual(r["aero"], .9 * days, delta=.005)         # já sem os 10% de comissão
            self.assertAlmostEqual(r["usd_days"], self.size * days, delta=5)
            gas = r["moves"] * .001
            self.assertEqual(r["moves"], 3 if k == 4 else 2)
            self.assertAlmostEqual(r["gas"], gas)
            self.assertAlmostEqual(r["vs_hold"], r["aero"] * .997 - gas, places=4)
            self.assertAlmostEqual(r["dollars"], r["vs_hold"], places=4)
            self.assertEqual(r["type"], "carteira comum")
        self.assertLessEqual({0, 1, 2, 3, 4, 5}, kinds)
        w = out["weekend"]
        self.assertGreater(w["fim de semana"]["pieces"], 20)
        self.assertAlmostEqual(w["fim de semana"]["gain"] / w["fim de semana"]["usd_days"], w["semana"]["gain"] / w["semana"]["usd_days"], delta=.0008)


if __name__ == "__main__":
    unittest.main()
