import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.meteora import exit_cost as x, lp_realized
from tools.meteora.lp_realized import NOV, SOL


def pos(pnl=0.0, fees=0.0, dep=10.0, opened=NOV + 10, minutes=10, f=1.0, w=1.0, **k):
    return {"id": "p", "coin": "c", "pnl": pnl, "fees": fees, "dep": dep, "opened": opened, "closed": opened + minutes * 60, "depth": .3, "f": f, "w": w} | k


class ExitCost(unittest.TestCase):
    def setUp(self):   # menos reamostragens: os testes não dependem da precisão do intervalo
        p = mock.patch.object(lp_realized, "BOOT", 200)
        p.start()
        self.addCleanup(p.stop)

    def test_price_and_cap(self):
        lost = pos(pnl=-1, fees=1)                      # preço tirou 2 de 10: no máximo 8 voltaram em memecoin
        self.assertAlmostEqual(x.price(lost), -.2)
        self.assertAlmostEqual(x.meme_cap(lost), 8)
        self.assertEqual(x.meme_cap(pos(pnl=1, fees=1)), 0)
        self.assertEqual(x.meme_cap(pos(pnl=-.0005)), 0)   # dentro da margem de 0,01%

    def test_cut_charges_network_and_flags_small_sample(self):
        r = x.cut({"a": [pos(pnl=.105)]}, lambda p: True)
        self.assertAlmostEqual(r["return"], .01)
        self.assertEqual(r["status"], "amostra insuficiente")
        many = {str(i): [pos(pnl=.105)] for i in range(30)}
        self.assertEqual(x.cut(many, lambda p: True)["status"], "no azul")
        self.assertEqual(x.cut({k: [pos(pnl=.004)] for k in many}, lambda p: True)["status"], "não está no azul")
        self.assertEqual(x.cut(many, lambda p: False)["wallets"], 0)

    def test_top_uses_only_october(self):
        october = NOV - 5 * 86400
        by = {"oct": [pos(pnl=1, opened=october)], "nov": [pos(pnl=99)], "late": [pos(pnl=50, opened=NOV - 60, minutes=5)],
              "open": [pos(pnl=50, opened=october, closed=None)], "loser": [pos(pnl=-1, opened=october)]}
        self.assertEqual(x.top_october(by), ["oct"])
        self.assertEqual(len(x.top_october({str(i): [pos(pnl=i + 1, opened=october)] for i in range(25)})), 20)

    def test_profile_corrects_pool_cut(self):
        r = x.profile([pos(pnl=.105, f=3.0), pos(pnl=.005, dep=2.0, minutes=50)])
        self.assertEqual((r["positions_month"], r["median_dep"], r["median_minutes"]), (4, 10, 10))
        self.assertAlmostEqual(r["sol_month"], .3)
        self.assertAlmostEqual(r["return"], .3 / 32)
        self.assertIsNone(x.profile([])["return"])

    def test_stop_and_size_edges(self):
        clean = {"a": [pos(w=95), pos(pnl=.2, w=5)]}
        self.assertFalse(x.offline(clean)["stop"])          # exatamente 5% não para
        self.assertTrue(x.offline({"a": [pos(w=94), pos(pnl=.2, w=6)]})["stop"])
        r = x.offline({"a": [pos(dep=5.0), pos(dep=200.0), pos(dep=1.0)]})["size_all"]
        self.assertEqual([v["positions"] for v in r.values()], [1, 1, 0, 0, 1])


def raw(name="p", sol_x=False, wsol="5", wmeme="100", wmeme_sol="4", closed=True, **k):
    s, m = ("tokenX", "tokenY") if sol_x else ("tokenY", "tokenX")
    t = lambda a, b, bs: {s: {"amount": a, "amountSol": a}, m: {"amount": b, "amountSol": bs}}
    return {"positionAddress": name, "createdAt": NOV + 10, "closedAt": NOV + 99, "isClosed": closed, "pnlSol": "-0.5", "minPrice": "20" if sol_x else "0.04",
            "maxPrice": "25" if sol_x else "0.05", "allTimeDeposits": t("10", "0", "0"), "allTimeWithdrawals": t(wsol, wmeme, wmeme_sol), "allTimeFees": t("0.2", "7", "0.3")} | k


def page(sol_x=False):
    return {"tokenX": SOL if sol_x else "M", "tokenY": "M" if sol_x else SOL}


def fresh(**k):
    return {"pool": "P", "dep": 10.0, "pnl": 0.0, "lo": .04, "hi": .05, "withdraw_sol": 5.0, "withdraw_meme_sol": 4.0, "withdraw_meme_amount": 100.0,
            "fees_sol": .2, "fees_meme_sol": .3, "left_meme_sol": 0.0} | k


class PartTwo(unittest.TestCase):
    def setUp(self):   # menos reamostragens: os testes não dependem da precisão do intervalo
        p = mock.patch.object(lp_realized, "BOOT", 200)
        p.start()
        self.addCleanup(p.stop)

    def test_record_both_orientations(self):
        for side in (False, True):
            r = x.record(page(side), raw(sol_x=side), "P")
            self.assertAlmostEqual(r["lo"], .04)
            self.assertAlmostEqual(r["hi"], .05)
            self.assertEqual([r[k] for k in ("dep", "pnl", "withdraw_sol", "withdraw_meme_sol", "withdraw_meme_amount", "fees_sol", "fees_meme_sol", "left_meme_sol")],
                             [10, -.5, 5, 4, 100, .2, .3, 0])

    def test_open_position_counts_balance(self):
        u = {"balanceTokenX": {"amountSol": "2"}, "balanceTokenY": {"amountSol": "9"}, "unclaimedFeeTokenX": {"amountSol": "0.5"}}
        self.assertEqual(x.record(page(), raw(closed=False, unrealizedPnl=u), "P")["left_meme_sol"], 2.5)

    def test_pairs_and_collision(self):
        rows = [{"owner": "AAAAA1", "wallet": {}}, {"owner": "BBBBB1"}]
        log = ["1 api 200 /positions/P1/pnl?user=AAAAA", "1 api 200 /positions/P1/pnl?user=AAAAA1", "1 api 200 /positions/P2/pnl?user=BBBBB",
               "1 api 200 /portfolio?user=AAAAA", "1 rpc 200 getBlock [1]"]
        self.assertEqual(x.pairs(rows, log), [("AAAAA1", "P1")])
        with self.assertRaises(SystemExit):
            x.pairs(rows + [{"owner": "AAAAA2"}], log)

    def test_join_rules(self):
        by = {"a": [pos(id=i) for i in ("ok", "gone", "dep", "pnl")] + [pos(id="open", closed=None)]}
        new = {"ok": fresh(), "dep": fresh(dep=10.2), "pnl": fresh(pnl=.2), "open": fresh(pnl=5.0, left_meme_sol=1.0)}
        out, lost = x.join(by, new, {"P": 2.0})
        self.assertEqual([p["id"] for p in lost], ["gone", "dep", "pnl"])
        self.assertEqual([(p["id"], p["pnl"], round(p["meme"], 6), p["base_fee"]) for p in out["a"]], [("ok", 0, 4.3, 2), ("open", 0, 5.3, 2)])

    def test_price_limit_uses_top_or_bottom(self):
        excess = lambda **k: x.join({"a": [pos()]}, {"p": fresh(**k)}, {})[0]["a"][0]["excess"]
        self.assertEqual(excess(withdraw_meme_sol=5.2), 0)                              # 4% acima do topo: tolerado
        self.assertAlmostEqual(excess(withdraw_meme_sol=6.0), 1.0)                      # topo: 100 × 0,05
        self.assertAlmostEqual(excess(withdraw_meme_sol=5.0, withdraw_sol=0.0), 1.0)    # só memecoin: fundo, 100 × 0,04

    def many(self, pnl, meme=1.0, excess=0.0):
        return {str(i): [pos(pnl=pnl, coin=str(i), meme=meme, fees_meme=0.0, excess=excess, base_fee=1.5)] for i in range(200)}

    def test_verdict_and_locks(self):
        r = x.judge(self.many(.115), [])     # 0,115 − 0,005 − 1% × 1 = 0,1
        self.assertAlmostEqual(r["main"]["return"], .01)
        self.assertAlmostEqual(r["main"]["f_meme"], .1)
        self.assertEqual(r["verdict"], "SEGUE líquido")
        self.assertEqual(x.judge(self.many(.014), [])["verdict"], "PARAR")
        self.assertEqual(x.judge(self.many(.115, excess=.5), [])["verdict"], "INCONCLUSIVO")   # o preço alto muda o veredito
        self.assertEqual(x.judge(self.many(.115), [pos()] * 4)["verdict"], "SEGUE líquido")    # 4 de 204 = 1,96%
        self.assertEqual(x.judge(self.many(.115), [pos()] * 5)["verdict"], "INCONCLUSIVO")
        self.assertEqual(x.judge({k: v for k, v in self.many(.115).items() if k != "0"}, [])["verdict"], "INCONCLUSIVO")
        self.assertEqual(r["base_fee"]["1% a <2%"]["wallets"], 200)

    def test_collect_keeps_saved_ids_and_resumes(self):
        with tempfile.TemporaryDirectory() as t:
            old, new = Path(t) / "old", Path(t) / "new"
            old.mkdir()
            (old / "draws.jsonl").write_text(json.dumps({"owner": "AAAAA1", "wallet": {"positions": [pos(id="mine")]}}) + "\n")
            (old / "calls.txt").write_text("1 api 200 /positions/P1/pnl?user=AAAAA\n1 api 200 /positions/P2/pnl?user=AAAAA\n")
            asked = []

            def get(self, path):
                asked.append(path)
                if path.startswith("/pools/"):
                    return {"pool_config": {"base_fee_pct": 2}}
                if "/P2/" in path and len(asked) < 4:
                    raise LookupError(path)
                return page() | {"positions": [raw("mine"), raw("other")] if "/P1/" in path else [], "hasNext": False}
            with mock.patch.object(x.Client, "get", get):
                x.collect(old, new)
                self.assertEqual(len(asked), 3)
                x.collect(old, new)
            self.assertEqual(len(asked), 4)      # só o par que falhou é relido
            rows = x.read_rows(new / "positions.jsonl")
            self.assertEqual([p["id"] for r in rows for p in r.get("positions", [])], ["mine"])
            self.assertEqual(x.read_rows(new / "pools.jsonl"), [{"pool": "P1", "base_fee_pct": 2}])


if __name__ == "__main__":
    unittest.main()
