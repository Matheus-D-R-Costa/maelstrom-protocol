import json
import math
import random
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.lp import aero_cota as c
from tools.lp import aero_lp as lp

Q128, Q96 = 2 ** 128, 2 ** 96


def pad(*v):
    return b"".join((x % 2 ** 256).to_bytes(32, "big") for x in v)


def tag(kind, k):
    return "0x" + f"{kind:02x}" * 18 + f"{k:04x}"


class Rules(unittest.TestCase):
    def rows(self, net=2.0, back=.1, noise=1.0, vaults=20, weeks=8, **k):
        wave = lambda v, w: noise * math.sin(v * 7.1 + w * 3.3)
        return [{"vault": v, "week": w, "days": 7.0, "usd": 1000 + v, "net": (net + wave(v, w)) * 7 / 3000, "gross": (net + back + wave(v, w)) * 7 / 3000, "dollars": .01} | k for v in range(vaults) for w in range(weeks)]

    def test_student(self):
        for df, want in ((1, 25.452), (7, 2.8412), (30, 2.3596)):
            self.assertAlmostEqual(c.student(df), want, places=2)

    def test_estimate_uses_the_widest_grouping(self):
        rows = [{"vault": v, "week": w, "x": w - 3.5, "d": 1.0} for v in range(20) for w in range(8)]       # tudo se move junto na semana
        rate, half = c.estimate(rows, "x", "d", ("vault", "week"))
        self.assertAlmostEqual(rate, 0)
        self.assertAlmostEqual(half, c.student(7) * math.sqrt(8 / 7 * 42) / 8, places=6)
        self.assertEqual(c.estimate([], "x", "d", ("week",)), (0.0, math.inf))
        self.assertEqual(c.estimate(rows[:1], "x", "d", ("week",))[1], math.inf)

    def test_interval_holds_when_vault_and_week_move_together(self):
        """Verdade 0, com vault e semana persistentes: a margem erra no máximo cerca de 2,5% das vezes. Só um agrupamento por vez erraria 5%."""
        rng, out, alone = random.Random(3), 0, 0
        for _ in range(1500):
            ve, we = [rng.gauss(0, 8) for _ in range(30)], [rng.gauss(0, 2) for _ in range(8)]
            rows = [{"vault": v, "week": w, "x": ve[v] + we[w] + rng.gauss(0, 4), "d": 1.0} for v in range(30) for w in range(8)]
            rate, half = c.estimate(rows, "x", "d", ("vault", "week"))
            out += abs(rate) > half
            alone += abs(rate) > max(c.estimate(rows, "x", "d", (k,))[1] for k in ("vault", "week"))
        self.assertLess(out / 1500, .03)
        self.assertGreater(alone / 1500, .03)

    def test_verdicts(self):
        see = lambda rows, failed=0, roof="COBRE": c.judge(rows, failed, roof)["verdict"]
        self.assertEqual(see(self.rows()), "SEGUE")
        self.assertEqual(see(self.rows(), roof="NÃO COBRE"), "PARAR")
        self.assertEqual(see(self.rows(-.5)), "PARAR")
        self.assertEqual(see(self.rows(-.05, .1)), "PARAR")                  # devolve a taxa e mesmo assim fica inteiro abaixo de 1%
        self.assertEqual(see(self.rows(.8, .5)), "INCONCLUSIVO")             # passa só com a taxa devolvida: não basta para SEGUE
        self.assertEqual(see(self.rows(dollars=-.01)), "INCONCLUSIVO")
        self.assertEqual(see(self.rows(vaults=14)), "INCONCLUSIVO")
        self.assertEqual(see(self.rows(weeks=5)), "INCONCLUSIVO")
        self.assertEqual(see(self.rows(), failed=9), "INCONCLUSIVO")
        for net, noise, want in ((-.1, 60, "INCONCLUSIVO"), (-5, 60, "INCONCLUSIVO"), (-5, 12, "PARAR"), (5, 12, "SEGUE"), (3, 60, "INCONCLUSIVO")):      # o intervalo decide: ruído não vira PARAR, efeito grande aparece
            got = c.judge(self.rows(net, noise=noise), 0, "COBRE")
            self.assertEqual(got["verdict"], want, (net, noise, got["gross_interval"]))
            self.assertGreater(got["half_width_30d"], .01)
        few = [r | ({"net": 1.0, "gross": 1.0} if r["vault"] < 3 else {"net": -.0001, "gross": -.0001}) for r in self.rows()]
        self.assertNotEqual(see(few), "SEGUE")

    def test_precision_is_blind(self):
        a, b = c.precision(self.rows(5), 0), c.precision(self.rows(-5), 0)
        self.assertEqual(a, b)                                               # ganho ou perda dão a mesma saída
        self.assertEqual(set(a), {"vaults", "weeks", "pieces", "failed", "half_width_30d", "enough"})

    def test_ceiling(self):
        rows = lambda aero, fees: [{"pool": p, "week": w, "loss": 1.0, "aero": aero + .1 * math.sin(p + w), "fees": fees} for p in range(12) for w in range(8)]
        self.assertEqual(c.ceiling(rows(.5, .4))["verdict"], "NÃO COBRE")
        self.assertNotEqual(c.ceiling(rows(.5, 1.2))["verdict"], "NÃO COBRE")      # basta uma das receitas
        self.assertEqual(c.ceiling(rows(.5, .4)[:40])["verdict"], "INSUFICIENTE")


class World(unittest.TestCase):
    """Etapa 0, coleta e relatório contra uma rede falsa. A cota cresce `gain` por 30 dias contra segurar; o pool paga `cover` vezes a perda."""

    N = 18
    NAMES = ("getPool(address,address,int24)", "allPoolsLength()", "allPools(uint256)", "token0()", "token1()", "tickSpacing()", "gauge()", "voter()", "gaugeFactory()", "referralConfig(address)", "decimals()", "symbol()", "slot0()", "balanceOf(address)",
             "liquidity()", "stakedLiquidity()", "feeGrowthGlobal0X128()", "feeGrowthGlobal1X128()", "rewardGrowthGlobalX128()", "lastCumulativeRewardShare()", "projectedCumulativeRewardShare(address)", "getCurrentBlockTimestamp()",
             "balances()", "totalSupply()", "getPricePerFullShare()", "strategy()", "wants()", "positionMain()", "positionAlt()", "positions(uint256)", "ownerOf(uint256)", "positions(bytes32)", "getAllFees()")

    def setUp(self):
        self.sel = {lp.digest(k)[:4]: k for k in self.NAMES}
        self.gain, self.cover, self.calls, self.noise = 2.0, 1.5, 0, .3
        self.pools = {tag(0xa1, k): (tag(0x11, k), lp.USDC, 10) for k in range(2 * self.N)}                # token de 18 casas contra USDC; ímpares são ações
        for k, (t, s) in enumerate([(t, 100) for t in lp.REFS] + [(lp.AERO, 200), (lp.AERO, 50)]):
            self.pools[tag(0xb1, k)] = (*sorted((t, lp.USDC)), s)
        self.stocks = [tag(0x11, k) for k in range(1, 2 * self.N, 2)]
        self.vaults = [{"id": f"v{k}", "cow": tag(0xc1, k), "moo": tag(0xd1, k), "pays": tag(0xe1, k), "pool": tag(0xa1, k), "label": "AERO" if k % 4 < 2 else "taxas", "status": "active"} for k in range(2 * self.N)]
        self.fixed = {"vaults": self.vaults, "official": self.stocks, "pass": self.stocks, "stocks": {t: {"policies": {s: (5, None) for s in lp.SCOPES}} for t in self.stocks}}

    def sqrt(self, pool, t):
        if pool[2:4] == "b1":
            t0, t1, _ = self.pools[pool]
            dec = {lp.USDC: 6, lp.BTC: 8}
            return 10.0 ** ((dec.get(t1, 18) - dec.get(t0, 18)) / 2)
        return 1e-6 * (1 + .01 * (int((t - c.START) // c.STEP) % 2))

    def grown(self, pool, t):
        """Perda acumulada por unidade de liquidez, em USDC crus, até o último trecho de 6 horas."""
        steps = max(0, int((t - c.START) // c.STEP))
        up, down = (1e-8) ** 2 / 1e-6, (1e-8) ** 2 / 1.01e-6
        return (steps + 1) // 2 * up + steps // 2 * down

    def answer(self, to, d, t):
        sig, arg = self.sel[d[:4]], [c.num(d[4:], i) for i in range((len(d) - 4) // 32)]
        k, liquid = int(to[-4:], 16), 10 ** 15
        days = (t - c.START) / 86400
        if sig == "getPool(address,address,int24)":
            pair = (f"0x{arg[0]:040x}", f"0x{arg[1]:040x}")
            return pad(int(next((p for p, x in self.pools.items() if (x[0], x[1]) == pair and x[2] == arg[2]), "0x0"), 16))
        if sig == "allPools(uint256)":
            return pad(int(list(self.pools)[arg[0]], 16))
        if sig in ("token0()", "token1()", "tickSpacing()"):
            x = self.pools[to][("token0()", "token1()", "tickSpacing()").index(sig)]
            return pad(x if isinstance(x, int) else int(x, 16))
        if sig == "wants()":
            return pad(*(int(x, 16) for x in self.pools[tag(0xa1, k)][:2]))
        if sig == "symbol()":
            text = {lp.USDC: b"USDC", lp.WETH: b"WETH", lp.AERO: b"AERO", lp.BTC: b"cbBTC"}.get(to, b"XYZ")
            return pad(32, len(text)) + text.ljust(32, b"\0")
        if sig == "slot0()":
            return pad(int(self.sqrt(to, t) * Q96), 0, 0, 0, 0, 0)
        if sig in ("rewardGrowthGlobalX128()", "feeGrowthGlobal1X128()"):
            usd = self.grown(to, t) / 1e6                                    # dólares por unidade de liquidez; o AERO vale US$ 1
            if sig[0] == "f":
                return pad(2 ** 256 - 9 + int(.5 * usd * 1e6 * Q128))         # taxas pagam metade da perda
            return pad(2 ** 256 - 9 + int(self.cover * usd * 1e18 * Q128) - self.waiting(to, t))
        if sig == "projectedCumulativeRewardShare(address)":
            return pad(77 + self.waiting(tag(0xa1, arg[0] % 65536), t) * liquid // Q128 if arg[0] >> 144 == 0xf1f1 else 77)
        if sig == "balances()":
            x = (1 + self.gain / 100) ** (days / 30) * (1 + self.noise / 100 * math.sin(k * 7.1 + days / 7 * 3.3))
            return pad(int(5000e18 * x), int(5000e6 * x))
        if sig in ("positionMain()", "positionAlt()"):
            n = 100 + 2 * (k % 1000) + (sig == "positionAlt()")
            return pad(n, -100, 100) if k % 4 < 2 else pad(-100, 100)
        if sig == "ownerOf(uint256)":
            return pad(int(tag(0xf1, (arg[0] - 100) // 2), 16))
        if sig == "getAllFees()":
            total = 95 * 10 ** 15 if to[2:4] == "71" else 0
            return pad(32, 96, 0, 0, total, 1, 2, 3, 192, 1, 4) + b"nome".ljust(32, b"\0")
        table = {"allPoolsLength()": len(self.pools), "gauge()": int(tag(0xf1, k), 16), "voter()": 6, "gaugeFactory()": 9, "decimals()": {lp.USDC: 6, lp.BTC: 8}.get(to, 18), "balanceOf(address)": 10 ** 12 if to in (lp.USDC, lp.BTC) else 10 ** 24,
                 "liquidity()": liquid, "stakedLiquidity()": liquid, "feeGrowthGlobal0X128()": 5, "lastCumulativeRewardShare()": 77, "getCurrentBlockTimestamp()": int(t), "totalSupply()": 10 ** 22, "getPricePerFullShare()": 10 ** 18,
                 "strategy()": int(tag(0x71 if to[2:4] == "c1" else 0x72, k), 16)}
        if sig == "referralConfig(address)":
            return pad(8, 0)
        if sig == "positions(uint256)":
            return pad(*[0] * 7, 10 ** 13, 0, 0, 0, 0)
        if sig == "positions(bytes32)":
            return pad(10 ** 13, 0, 0, 0, 0)
        return pad(table[sig])

    def waiting(self, pool, t):
        return int(self.cover * self.grown(pool, t) * 1e12 * Q128) // 10 if pool[2:4] == "a1" else 0      # um décimo ainda não gravado no pool

    def http(self, n, url, body, label):
        self.calls += 1
        n.total, n.mine = n.total + 1, n.mine + 1
        q = body["params"]
        t = lp.when(int(q[1], 16)) if q[1] != "latest" else c.STOP
        if body["method"] == "eth_simulateV1":
            calls = q[0]["blockStateCalls"][0]["calls"]
            k = int(calls[2]["to"][-4:], 16)
            part = c.num(bytes.fromhex(calls[2]["data"][2:])[4:], 0)
            bal = self.answer(tag(0xc1, k), lp.digest("balances()")[:4], t)
            after = [c.num(bal, i) * part // 10 ** 22 for i in (0, 1)]
            return {"result": [{"calls": [{"status": "0x1", "returnData": "0x" + pad(x).hex()} for x in (0, 0, 0, *after)]}]}
        d, parts = bytes.fromhex(q[0]["data"][2:])[4:], []
        for k in range(c.num(d, 1)):
            at = 64 + c.num(d, 2 + k)
            parts.append(self.answer(lp.addr(d[at:]), d[at + 128:at + 128 + c.num(d[at:], 3)], t))
        heads, tails, at = b"", b"", 32 * len(parts)
        for r in parts:
            one = pad(1, 64, len(r)) + r + b"\0" * (-len(r) % 32)
            heads, tails, at = heads + pad(at), tails + one, at + len(one)
        return {"result": "0x" + (pad(32, len(parts)) + heads + tails).hex()}

    def run_all(self, d):
        root = Path(d)
        with mock.patch.object(c.Node, "http", lambda n, *x: self.http(n, *x)), mock.patch("builtins.print"), mock.patch.object(lp, "CLOCK", list(lp.CLOCK)):
            n = c.Node(root, "stage0")
            n.seen["official"] = self.stocks
            first = c.stage0(n, self.fixed)
            used = n.mine
            n = c.Node(root, "photos")
            n.seen["official"] = self.stocks
            blind = c.blind(c.collect(n, json.loads(json.dumps(self.fixed))))
            spent, before = n.mine, self.calls
            off = c.Offline(root, "photos")
            off.seen["official"] = self.stocks
            out = c.report(c.collect(off, json.loads(json.dumps(self.fixed))))
            self.assertEqual((self.calls, off.missing), (before, 0))
        return first, used, blind, spent, out

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            first, used, blind, spent, out = self.run_all(d)
        self.assertEqual((first["fails"], first["redeem"], first["fees_seen"]), ([], [10, 10], [.095]))
        self.assertEqual((first["earning"]["AERO"], first["earning"]["label_agrees"], first["paired"]), (self.N, 2 * self.N, 2 * self.N))
        self.assertEqual(first["pools_first_week"], {"ações": self.N, "criptos": self.N + 3})      # mais os 3 pools de AERO
        self.assertLess(used, 100)
        self.assertLess(spent, 1700)
        self.assertNotIn("net", json.dumps(blind))
        self.assertEqual(out["verdict"], {"ações": "SEGUE", "criptos": "SEGUE"})
        x = out["mediana"]["ações"]
        self.assertAlmostEqual(x["pool"]["aero"]["income_over_loss"], 1.5 * .997, delta=.02)      # inclui o décimo que o pool ainda não gravou
        self.assertAlmostEqual(x["pool"]["fees"]["income_over_loss"], .5, delta=.01)
        self.assertAlmostEqual(x["cota"]["net"], .0199, delta=.002)
        self.assertGreater(x["cota"]["gross"], x["cota"]["net"])
        one = next(r for r in out["rows"] if r["vault"] == "v1" and r["week"] == 2)
        lost = 14 * (1e-16 / 1e-6 + 1e-16 / 1.01e-6) / 1e6
        self.assertEqual(one["income"], "AERO")
        self.assertLess(one["gross"] - one["net"], .095 * 2 * 10 ** 13 * lost * 1.5 / 9900)         # a posição devolve só a taxa, nunca mais que o teto

    def test_losing_world_stops(self):
        self.gain, self.cover = -2.0, .4
        with tempfile.TemporaryDirectory() as d:
            *_, out = self.run_all(d)
        self.assertEqual(out["mediana"]["criptos"]["pool"]["verdict"], "NÃO COBRE")
        self.assertEqual(out["verdict"], {"ações": "PARAR", "criptos": "PARAR"})

    def test_going_up_and_back_is_not_a_gain(self):
        """Cota que oscila 25% e não rende: a média simples das semanas mostraria lucro; a composta, não."""
        path = [1.0, 1.25] * 4 + [1.0]
        px = c.Prices(None, {}, {"p": {"token0": "0x01", "token1": lp.USDC, "gauge": "g", "referral": 0.0}}, {lp.USDC: {"decimals": 6}, "0x01": {"decimals": 18}})
        d = {"px": px, "vaults": [{"id": "v", "pool": "p", "group": "criptos"}], "fees": [[0.0]] * 8, "spots": {c.START + k * c.WEEK: [None] for k in range(9)},
             "cotas": {c.START + k * c.WEEK: [{"x": 0.0, "y": 5e-9 * x, "all": (0, 5e9 * x), "moo": 1.0}] for k, x in enumerate(path)}}
        with mock.patch.object(lp, "CLOCK", c.CLOCK), mock.patch.object(c, "given_back", lambda *x: 0.0):
            px.sqrt = {(lp.block_at(t), "p"): 1e-6 for t in d["cotas"]}
            with mock.patch.object(c, "MIN_MOO", 0):
                rows, failed, _ = c.cota_rows(d)
        self.assertEqual((len(rows), sum(failed.values())), (8, 0))
        self.assertAlmostEqual(sum(r["net"] for r in rows), 0)
        self.assertGreater(sum(math.exp(r["net"]) - 1 for r in rows), .1)

    def test_noise_is_inconclusive_not_a_loss(self):
        self.noise = 25
        with tempfile.TemporaryDirectory() as d:
            _, _, blind, _, out = self.run_all(d)
        self.assertGreater(blind["groups"]["ações"]["half_width_30d"], .01)
        self.assertEqual(out["verdict"], {"ações": "INCONCLUSIVO", "criptos": "INCONCLUSIVO"})

    def test_piece(self):
        px = c.Prices(None, {}, {"p": {"token0": "0x01", "token1": lp.USDC, "gauge": "g", "referral": 0.0}}, {lp.USDC: {"decimals": 6}, "0x01": {"decimals": 18}})
        with mock.patch.object(lp, "CLOCK", c.CLOCK):
            end = lp.block_at(c.START + 60)
            px.sqrt[end, "p"] = 1.1e-6
            low, high = -276324 - 2000, -276324 + 2000
            r = c.piece(px, "p", c.START, c.START + 60, {"s": 1e-6, "f0": 0, "f1": 0, "aero": None}, {"s": 1.1e-6, "f0": 0, "f1": 0, "aero": None})
        q0, q1 = (lp.am.amounts(10 ** 15, low, high, s) for s in (1e-6, 1.1e-6))
        usd = lambda q: (q[0] * 1.21e-12 + q[1]) / 1e6
        self.assertAlmostEqual(10 ** 15 * r["loss"], usd(q0) - usd(q1), places=6)          # a mesma perda de uma faixa real que contém o trecho
        self.assertIsNone(r["aero"])


if __name__ == "__main__":
    unittest.main()
