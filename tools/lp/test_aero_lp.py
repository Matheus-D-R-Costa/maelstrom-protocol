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


def log(kind, i, block, *data, index=0, address=a.NPM, owner=7, caller=7):
    at = {"in": [i], "out": [i], "collect": [i], "stake": [caller, owner, i], "claim": [owner, i, owner], "mint": [0, owner, i]}[kind]
    return {"blockNumber": hex(block), "logIndex": hex(index), "transactionHash": f"0x{i}{block}", "address": address, "topics": [a.SIG[kind], *map(a.topic, at)], "data": "0x" + pad(*data).hex()}


class Chain(a.Node):
    """Nó falso: devolve os eventos que casam com o filtro."""

    def __init__(self, root, logs):
        super().__init__(root, "main")
        self.all, self.asked = logs, 0

    def http(self, url, body, label):
        self.asked += 1
        q = body["params"][0]
        lo, hi = int(q["fromBlock"], 16), int(q["toBlock"], 16)
        def fits(x):
            return lo <= int(x["blockNumber"], 16) <= hi and all(t is None or x["topics"][k] in (t if isinstance(t, list) else [t]) for k, t in enumerate(q["topics"]))
        return {"result": [x for x in self.all if fits(x)]}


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
        return [{"owner": f"o{i % 200}", "pool": f"p{i % 20}", "vs_hold": gain + (i % 7 - 3) * .1, "vs_hold_swaps": 0, "dollars": gain if dollars is None else dollars, "usd_days": 3000.0} for i in range(n)]

    def test_verdicts(self):
        with mock.patch.object(m, "DRAWS", 400):
            self.assertEqual(m.judge(self.rows(3), 0)["verdict"], "SEGUE")
            self.assertEqual(m.judge(self.rows(-1), 0)["verdict"], "PARAR")
            self.assertEqual(m.judge(self.rows(.3), 0)["why"], "intervalo inteiro abaixo de 1%")
            self.assertEqual(m.judge(self.rows(3, dollars=-1), 0)["why"], "entre os cortes")
            self.assertEqual(m.judge(self.rows(-1, 299), 0)["why"], "amostra abaixo do mínimo")
            self.assertEqual(m.judge(self.rows(3), 30)["why"], "mais de 5% de falhas")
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

    def test_openings_find_all_and_respect_the_hour(self):
        lo, logs, ids = a.block_at(a.START), [], list(range(10, 4000, 2))
        for i in ids:
            b = lo + i * 300
            logs.append(log("in", i, b, 5, 1, 1, -10, 10))
            logs.append(log("in", i, b + 5, 5, 1, 1, -10, 10))
            if i % 4 == 0:
                logs.append(log("stake", i, b + (1802 if i % 8 == 0 else 1799), 5, address="0xg"))
        n = Chain(self.root, logs)
        birth, stake = a.openings(n, ids[::-1] + [5001], 10_000)
        self.assertEqual({i: e["block"] for i, e in birth.items()}, {i: lo + i * 300 for i in ids})
        self.assertEqual(set(stake), {i for i in ids if i % 8 == 4})
        self.assertLess(n.asked, 330)

    def test_clock_finds_the_change_of_pace(self):
        turn = (53556127, 1793901601)
        real = lambda b: 1686789347 + 2 * b if b <= turn[0] else turn[1] + (b - turn[0]) // 5
        with mock.patch.object(a, "CLOCK", list(a.CLOCK)), mock.patch.object(a, "stamp", lambda n, b: real(b)):
            self.assertLessEqual(max(map(abs, a.set_clock(None))), 1)
            self.assertEqual(a.CLOCK[2], turn)
            self.assertLessEqual(abs(real(a.block_at(a.STOP)) - a.STOP), 1)
            self.assertAlmostEqual(a.when(a.later(turn[0] - 900, 3600)) - a.when(turn[0] - 900), 3600, delta=1)
            self.assertEqual(a.later(turn[0] - 900, 3600), turn[0] + 9000)

    def test_refused_range_is_split(self):
        n = Chain(self.root, [log("in", 3, b, 5) for b in (1, 4000, 9999)])
        answer = n.http
        n.http = lambda u, q, l: answer(u, q, l) if int(q["params"][0]["toBlock"], 16) - int(q["params"][0]["fromBlock"], 16) < 3000 else {"error": {"code": -32000, "message": "too big"}}
        self.assertEqual([x["block"] for x in n.logs(0, 9999, [a.SIG["in"]])], [1, 4000, 9999])
        n.http = lambda *x: {"error": {"code": -32000, "message": "no"}}
        self.assertIsNone(n.logs(0, 9999, [a.SIG["out"]]))

    def test_events(self):
        n = Chain(self.root, [log("in", 3, 1, 5, 6, 7, -20, 40), log("out", 3, 2, 5, 6, 7), log("collect", 3, 3, 9, 6, 7), log("claim", 3, 4, 2 * 10 ** 18, address="0xG", owner=8), log("stake", 3, 1, 5, address="0xG", owner=8, caller=9), log("in", 4, 1, 5, 6, 7, 0, 0)])
        e = {x["kind"]: x for x in a.follow(n, [3], 0, 9)}
        self.assertEqual((e["in"]["low"], e["in"]["high"], e["in"]["a0"], e["in"]["liquidity"]), (-20, 40, 6, 5))
        self.assertEqual((e["collect"]["a0"], e["collect"]["a1"], e["aero"]["amount"], e["aero"]["gauge"]), (6, 7, 2, "0xg"))
        self.assertEqual((e["stake"]["owner"][-1], e["stake"]["caller"][-1]), ("8", "9"))
        self.assertEqual(len(a.follow(n, [3], 0, 9)), 5)

    def test_claim_matches_transfer(self):
        claim = [log("claim", i, 1, v, address="0xg", owner=8) for i, v in ((3, 10), (4, 5))]
        sent = log("mint", 0, 1, 15, address=a.AERO, owner=8)
        sent["topics"] = sent["topics"][:3]
        self.assertTrue(a.matches({"logs": claim + [sent]}))
        self.assertFalse(a.matches({"logs": claim[:1] + [sent]}))
        self.assertFalse(a.matches({"logs": [sent]}))

    def trial(self, **k):
        return {"step": 10_000, "blocks_each": 4, "txs_each": 4, "share": {"ações": .1, "criptos": .3}, "first_id": 0, "last_id": 100_000, "drawn": 48, "found": 48, "liquidity_ok": 20, "claims_ok": 10, "price_gap": [.001]} | k

    def test_plan(self):
        p = a.plan(self.trial(), 300)
        self.assertEqual(p["fails"], [])
        self.assertLessEqual(p["fixed_calls"] + p["calls_each"] * 2 * p["per_group"], 24_700)
        for bad, why in (({"found": 40}, "sorteio"), ({"liquidity_ok": 19}, "liquidez"), ({"claims_ok": 9}, "AERO"), ({"price_gap": [.02]}, "preço"), ({"txs_each": 90}, "projeção"), ({"last_id": 500}, "projeção"), ({"step": 200}, "projeção")):
            self.assertIn(why, a.plan(self.trial(**bad), 300)["fails"], bad)

    def test_owner_and_fee(self):
        self.assertEqual([a.owner_kind(*x) for x in (("0x", False, False), ("0xef0100ab", True, False), ("0x60", True, False), ("0x60", False, False), ("0x", False, True), (None, False, False))],
                         ["carteira comum", "carteira comum", "carteira-contrato", "ALM ou outro contrato", "ALM ou outro contrato", "não lido"])
        r = {"gasUsed": hex(100), "effectiveGasPrice": hex(10 ** 16), "l1Fee": hex(10 ** 18), "logs": [log("in", 1, 1, 0), log("in", 2, 1, 0), log("collect", 2, 1, 0)]}
        self.assertEqual(a.fee(r), (2.0, 2))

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


class Whole(unittest.TestCase):
    """Coleta e relatório de ponta a ponta com uma rede falsa de preço constante."""

    POOLS = {"0x" + "a1" * 20: ("0x" + "11" * 20, "VVV"), "0x" + "a2" * 20: ("0x" + "22" * 20, "NVDAc")}
    REF = {t: "0x" + f"{k:02x}" * 20 for k, t in enumerate(a.REFS, 0xb1)}
    OWNER = "0x" + "07".rjust(40, "0")

    def answer(self, to, d, block):
        sig = {a.digest(k)[:4]: k for k in ("pool()", "token0()", "token1()", "gauge()", "tickSpacing()", "isPool(address)", "decimals()", "symbol()", "slot0()", "positions(uint256)", "ownerOf(uint256)",
                                            "earned(address,uint256[])", "deferredEmissions(address)", "getThreshold()", "entryPoint()")}[d[:4]]
        arg = [a.num(d[4:], i) for i in range((len(d) - 4) // 32)]
        gauge = {p: "0x" + p[2:4].replace("a", "c") * 20 for p in self.POOLS}
        back = {g: p for p, g in gauge.items()}
        dec = {a.USDC: 6, a.BTC: 8}
        if sig == "pool()":
            return pad(int(back[to], 16))
        if sig in ("token0()", "token1()"):
            return pad(int(self.POOLS[to][0] if sig == "token0()" else a.USDC, 16))
        if sig == "gauge()":
            return pad(int(gauge[to], 16))
        if sig in ("tickSpacing()", "isPool(address)"):
            return pad(1)
        if sig == "decimals()":
            return pad(dec.get(to, 18))
        if sig == "symbol()":
            text = {t: n for t, n in self.POOLS.values()}.get(to, "WETH").encode()
            return pad(32, len(text)) + text.ljust(32, b"\0")
        if sig == "slot0()":                                      # tudo vale US$ 1
            for t, p in self.REF.items():
                if p == to:
                    raw = 10.0 ** (6 - dec.get(t, 18)) if t < a.USDC else 10.0 ** (dec.get(t, 18) - 6)
                    return pad(int(raw ** .5 * 2 ** 96), *[0] * 5)
            return pad(int(1e-6 * 2 ** 96), *[0] * 5)
        if sig == "positions(uint256)":
            return None if arg[0] % 2 else pad(0, 0, 0, 0, 1, self.low, self.high, self.liq, 0, 0, 0, 0)
        if sig == "ownerOf(uint256)":
            return pad(int(gauge[list(self.POOLS)[arg[0] // 2 % 2]], 16))
        return {"earned(address,uint256[])": pad(3 * 10 ** 18), "deferredEmissions(address)": pad(10 ** 18)}.get(sig)

    def http(self, url, body, label):
        self.calls += 1
        m, q = body["method"], body["params"]
        if m == "eth_getLogs":
            return Chain.http(self, url, body, label)
        if m == "eth_getCode":
            return {"result": "0x"}
        if m == "eth_getTransactionReceipt":
            return {"result": {"gasUsed": hex(10 ** 6), "effectiveGasPrice": hex(10 ** 10), "logs": []}}      # 0,01 ETH = US$ 0,01
        d = bytes.fromhex(q[0]["data"][2:])[4:]
        parts = []
        for k in range(a.num(d, 1)):
            at = 64 + a.num(d, 2 + k)
            to, size = a.addr(d[at:]), a.num(d[at:], 3)
            parts.append(self.answer(to, d[at + 128:at + 128 + size], int(q[1], 16)))
        heads, tails, at = b"", b"", 32 * len(parts)
        for r in parts:
            body_ = pad(int(r is not None), 64, len(r or b"")) + (r or b"") + b"\0" * (-len(r or b"") % 32)
            heads, tails, at = heads + pad(at), tails + body_, at + len(body_)
        return {"result": "0x" + (pad(32, len(parts)) + heads + tails).hex()}

    def test_collection_and_report(self):
        self.calls, self.asked, self.low, self.high = 0, 0, -277320, -275320
        lo = a.block_at(a.START)
        unit = m.amounts(1, self.low, self.high, 1e-6)
        self.liq = int(500e18 / unit[0])
        a0, a1 = (int(x) for x in m.amounts(self.liq, self.low, self.high, 1e-6))
        self.all, value = [], (a0 / 1e18 + a1 / 1e6)
        for i in range(100, 160):                                 # pares ficam abertas; ímpares fecham em 10 dias e queimam o NFT
            b, gauge = lo + i * 1000, "0x" + ("c1", "c2")[i // 2 % 2] * 20
            self.all += [log("in", i, b, self.liq, a0, a1, self.low, self.high, index=1), log("stake", i, b, self.liq, index=2, address=gauge)]
            if i % 2:
                e = b + 10 * 43200
                self.all += [log("claim", i, e, 5 * 10 ** 18, index=1, address=gauge), log("out", i, e, self.liq, a0, a1, index=2), log("collect", i, e, 7, a0, a1, index=3)]
                self.all.append(log("claim", i, e, 10 ** 24, index=9, address="0x" + "ee" * 20))      # gauge falso não conta
        with tempfile.TemporaryDirectory() as d, mock.patch.object(a.Node, "http", lambda n, *x: self.http(*x)), mock.patch("builtins.print"), mock.patch.object(m, "DRAWS", 200):
            n = a.Node(Path(d), "main")
            n.seen["official"] = [self.POOLS["0x" + "a2" * 20][0]]
            zero = {"pass": n.seen["official"], "stocks": {n.seen["official"][0]: {"policies": {s: (5, None) for s in a.SCOPES}}}}
            n.keep("official", n.seen["official"])
            a.main_run(n, zero, {"step": 10_000, "per_group": 50, "first_id": 100, "last_id": 160, "draw": 60, "refs": self.REF, "fails": []})
            before = self.calls
            out = a.report(Path(d))
            self.assertEqual(self.calls, before)
            rows = [json.loads(x) for x in (Path(d) / "rows.jsonl").read_text().splitlines()]
        self.assertEqual([out["groups"][g]["positions"] for g in ("ações", "criptos")], [30, 30])
        self.assertEqual([out["groups"][g]["failed"] for g in ("ações", "criptos")], [0, 0])
        for r in rows:
            odd = r["id"] % 2
            self.assertAlmostEqual(r["vs_hold"], (5 * .997 - .02) if odd else (2 * .997 - .01), places=3)
            self.assertAlmostEqual(r["usd_days"], value * (10 if odd else 30), delta=1)
            self.assertEqual((r["days"], r["type"]), (10 if odd else 30, "carteira comum"))
        w = out["weekend"]
        self.assertGreater(w["fim de semana"]["pieces"], 20)
        self.assertAlmostEqual(w["fim de semana"]["gain"], 0, places=6)      # acumulado constante, preço constante


if __name__ == "__main__":
    unittest.main()
