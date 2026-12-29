import unittest

from tools.meteora import exit_cost as x
from tools.meteora.lp_realized import NOV


def pos(pnl=0.0, fees=0.0, dep=10.0, opened=NOV + 10, minutes=10, f=1.0, w=1.0, **k):
    return {"id": "p", "coin": "c", "pnl": pnl, "fees": fees, "dep": dep, "opened": opened, "closed": opened + minutes * 60, "depth": .3, "f": f, "w": w} | k


class ExitCost(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
