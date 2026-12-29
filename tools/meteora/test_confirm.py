import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.meteora import confirm as x, lp_realized as lp

K = {n: lp.b58encode(bytes([i]) * 32) for i, n in enumerate(("payer", "position", "other", "bins", "pool", "owner"), 1)}
TIP = sorted(x.TIPS)[0]


def system(kind, accounts, lamports=0, owner=b"", keys=()):
    return {"programIdIndex": keys.index(x.SYSTEM), "accounts": [keys.index(a) for a in accounts],
            "data": lp.b58encode(kind.to_bytes(4, "little") + (lamports.to_bytes(8, "little") if kind != 1 else b"") + owner)}


def tx(sig="s1", two=False, err=None):
    """Abre posição: taxa 0,001, gorjeta 0,002, rent da posição 0,05 (volta) e do bin array 0,07 (não volta)."""
    keys = [K["payer"], K["position"], K["other"], K["bins"], TIP, x.SYSTEM, lp.DLMM]
    dl, raw = lp.b58decode(lp.DLMM), {n: lp.b58decode(v) for n, v in K.items()}
    ev = lambda h, *ks: {"programIdIndex": 6, "accounts": [], "data": lp.b58encode(lp.TAG + bytes.fromhex(h) + b"".join(raw[k] for k in ks))}
    inner = [system(0, [K["payer"], K["position"]], 5, (8).to_bytes(8, "little") + dl, keys), system(1, [K["bins"]], owner=dl, keys=keys),
             ev("908efc549d352579", "pool", "position", "owner"), ev("1f5e7d5ae3343dba", "pool", "owner", "position")]
    if two:
        inner.append(ev("1f5e7d5ae3343dba", "pool", "owner", "other"))
    return {"meta": {"err": err, "fee": 1_000_000, "preBalances": [0] * 7, "postBalances": [0, 50_000_000, 0, 70_000_000, 0, 0, 0],
                     "innerInstructions": [{"instructions": inner}], "loadedAddresses": {}},
            "transaction": {"signatures": [sig], "message": {"accountKeys": keys, "instructions": [system(2, [K["payer"], TIP], 2_000_000, keys=keys),
                                                                                                    system(2, [K["payer"], K["other"]], 9_000_000, keys=keys)]}}}


def cost(sig, fee=.001, tip=0.0, rent=0.0, n=1):
    return {"sig": sig, "signatures": 1, "fee": fee, "tip": tip, "rent": rent, "positions": [str(i) for i in range(n)], "created": {}}


def pos(i, pnl=.2, dep=10.0, meme=0.0, **k):
    return {"id": f"p{i}", "coin": f"c{i}", "pnl": pnl, "fees": .1, "dep": dep, "opened": x.START, "closed": x.START + 60, "depth": .5, "f": 1.0, "w": 1.0,
            "meme": meme, "excess": 0.0, "base_fee": 2.0, "gap": 0.0} | k


def drawn(i, *txs, kinds=None):
    return {"position": f"p{i}", "owner": f"w{i}", "kinds": {"open": ["add"], "out": ["remove"]} if kinds is None else kinds, "txs": list(txs) or [cost("open"), cost("out")]}


class CostTests(unittest.TestCase):
    def test_parts_of_a_transaction(self):
        r = x.tx_cost(tx())
        self.assertEqual((r["fee"], r["tip"]), (.001, .002))
        self.assertAlmostEqual(r["rent"], .07)                       # o rent da posição volta e não conta
        self.assertEqual(r["positions"], [K["position"]])
        self.assertEqual(set(r["created"]), {K["position"], K["bins"]})
        self.assertEqual(len(x.tx_cost(tx(two=True))["positions"]), 2)

    def test_creation_carries_its_transaction(self):
        got = list(x.events_with_cost({"transactions": [tx("a"), tx("b", err={"e": 1})]}))
        self.assertEqual([e["kind"] for e in got], ["create", "add"])
        self.assertEqual((got[0]["position"], got[0]["tx"]["sig"]), (K["position"], "a"))
        self.assertNotIn("tx", got[1])

    def test_network_shares_floor_and_missing(self):
        known = {f"p{i}": pos(i) for i in range(4)}
        rows = [drawn(0, cost("open", rent=.07, n=2), cost("out", fee=.002, tip=.001)), drawn(1, cost("open"), None), drawn(2, kinds={"open": ["add"]})]
        by, s = x.network(rows, known)
        self.assertEqual((s["draws"], s["measured"]), (3, 1))        # falta transação; falta saque
        self.assertAlmostEqual(by["w0"], .071 / 2 + .003)
        self.assertAlmostEqual(by["w1"], by["w0"])                   # recebe a média
        by, s = x.network([drawn(0), drawn(1)], known)
        self.assertAlmostEqual(s["mean"], .002)
        self.assertEqual((s["used_mean"], by["w0"]), (.005, .005))   # piso

    def test_sale_adds_one_transaction(self):
        rows = [drawn(0, cost("open", fee=.01), cost("out", fee=.02))]
        self.assertAlmostEqual(x.network(rows, {"p0": pos(0, meme=.2)})[0]["w0"], .05)
        self.assertAlmostEqual(x.network(rows, {"p0": pos(0, meme=.05)})[0]["w0"], .03)   # até 1% do depósito não vende
        self.assertAlmostEqual(x.network(rows, {})[0]["w0"], .05)                          # sem informação, supõe venda

    def test_open_position_needs_no_exit(self):
        r = [drawn(0, cost("open", fee=.01), kinds={"open": ["add"]})]
        self.assertEqual(x.network(r, {"p0": pos(0, closed=None)})[1]["measured"], 1)


class VerdictTests(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(lp, "BOOT", 200)
        p.start()
        self.addCleanup(p.stop)

    def judge(self, n=220, seen=60, costs=None, **k):
        return x.judge({f"w{i}": [pos(i, **k)] for i in range(n)}, costs or [drawn(i) for i in range(n)], {f"w{i}" for i in range(seen)})

    def test_confirmed_and_stop(self):
        r = self.judge(pnl=.115, meme=1.0)       # 0,115 − 0,005 − 1% × 1 = 0,1
        self.assertEqual((r["verdict"], r["title"]), ("CONFIRMADO", "CONFIRMADO"))
        self.assertAlmostEqual(r["main"]["return"], .01)
        self.assertEqual((r["new_wallets"]["wallets"], r["seen_wallets"]["wallets"]), (160, 60))
        self.assertAlmostEqual(r["top20_share_of_gain"], 20 / 220)
        self.assertEqual(r["without_top20"]["wallets"], 200)
        self.assertEqual(self.judge(pnl=.014, meme=1.0)["verdict"], "PARAR")

    def test_hard_sale_only_changes_title(self):
        r = self.judge(pnl=.2, meme=6.0)         # 1%: +0,135; 5%: −0,105
        self.assertEqual((r["verdict"], r["title"]), ("CONFIRMADO", "CONFIRMADO, sensível ao custo de venda"))

    def test_locks(self):
        self.assertEqual(self.judge(n=199)["verdict"], "INCONCLUSIVO")
        self.assertEqual(self.judge(seen=121)["verdict"], "INCONCLUSIVO")
        half = [drawn(i) if i % 5 else drawn(i, None) for i in range(220)]
        self.assertFalse(self.judge(costs=half)["locks"]["2_custo_de_rede"])
        self.assertFalse(self.judge(pnl=.1, excess=.2)["locks"]["3_preco"])

    def test_new_wallets_must_gain(self):
        ok = {"return": .01, "ci95": [.001, .02], "wallets": 200}
        self.assertEqual(x.rule(ok, ok | {"return": -.001}), "INCONCLUSIVO")
        self.assertEqual(x.rule(ok | {"ci95": [-.001, .02]}, ok), "INCONCLUSIVO")
        self.assertEqual(x.rule(ok, ok), "CONFIRMADO")


class CollectTests(unittest.TestCase):
    def test_configure_and_full_row(self):
        saved = {k: getattr(lp, k) for k in ("SEED", "START", "END", "FULL", "events", "compact")}
        try:
            x.configure()
            self.assertEqual((lp.END - lp.START, lp.FULL["blocks"], lp.FULL["bytes"]), (21 * 86400, 15_000, 20e9))
            t = lambda a, b, s: {"tokenX": {"amount": b, "amountSol": s}, "tokenY": {"amount": a, "amountSol": a}}
            row = lp.compact({"token_x": {"address": "M"}, "token_y": {"address": lp.SOL}, "pool_config": {"base_fee_pct": 3}},
                             {"positionAddress": "p", "createdAt": 1, "closedAt": 2, "isClosed": True, "pnlSol": "0", "minPrice": "0.04", "maxPrice": "0.05",
                              "allTimeDeposits": t("10", "0", "0"), "allTimeWithdrawals": t("4", "100", "6"), "allTimeFees": t("0", "1", "0.5")}, 2.0)
            self.assertEqual((row["dep"], row["meme"], row["base_fee"], row["f"]), (10, 6.5, 3, 2))
            self.assertAlmostEqual(row["excess"], 1)
        finally:
            for k, v in saved.items():
                setattr(lp, k, v)

    def test_revalidate_reads_missed_block_first(self):
        with tempfile.TemporaryDirectory() as t:
            old, new = Path(t) / "old", Path(t) / "new"
            old.mkdir(), new.mkdir()
            block = lambda i, p: json.dumps({"slot": i, "creates": [{"position": p}]}) + "\n"
            (old / "blocks.jsonl").write_text("".join(block(i, "q") for i in range(20)) + block(77, K["position"]))
            (old / "draws.jsonl").write_text("".join(json.dumps({"position": p, "status": "elegível"}) + "\n" for p in ("q", K["position"])))
            (new / "validation.json").write_text(json.dumps({"rows": [{"position": K["position"], "txs": []}]}))
            sent = []
            with mock.patch.object(lp.Client, "rpc", lambda self, m, a: sent.append(a[0]) or {"result": {"transactions": [tx()]}}):
                r = x.revalidate(old, new)
            self.assertEqual((sent[0], len(sent), r["with_rent"]), (77, 10, 10))
            self.assertEqual(r["validation"], "PARAR E AVISAR")      # "q" não apareceu nos blocos

    def test_costs_skip_opening_and_resume(self):
        class C:
            sent = []
            def get(self, path):
                return {"events": [{"signature": s, "eventType": k} for s, k in (("s1", "add"), ("s2", "claim_fee"), ("s2", "remove"))]}
            def rpc(self, method, params):
                self.sent.append(params[0])
                return {"result": tx(params[0])}
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            e = {"kind": "create", "pool": "P", "position": "p0", "owner": "w0", "tx": x.tx_cost(tx("s1"))}
            (root / "blocks.jsonl").write_text(json.dumps({"time": x.START + 5, "creates": [e]}) + "\n")
            (root / "draws.jsonl").write_text(json.dumps({"owner": "w0", "position": "p0", "status": "elegível"}) + "\n" + json.dumps({"owner": "w1", "position": "p1", "status": "inelegível"}) + "\n")
            with mock.patch.object(lp, "START", x.START), mock.patch.object(lp, "END", x.END):
                x.collect_costs(C(), root)
                x.collect_costs(C(), root)
            self.assertEqual(C.sent, ["s2"])
            r = lp.read_rows(root / "costs.jsonl")
            self.assertEqual((len(r), r[0]["kinds"]["s2"], [q["sig"] for q in r[0]["txs"]]), (1, ["claim_fee", "remove"], ["s1", "s2"]))


if __name__ == "__main__":
    unittest.main()
