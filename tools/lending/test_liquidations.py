import unittest
from tools.lending import liquidations as q

w = lambda *xs: "0x" + "".join(f"{x:064x}" for x in xs)
A, B, C = (("0x" + "0" * 24 + c * 40) for c in "abc")


class Liquidations(unittest.TestCase):
    def test_decode(self):
        log = lambda t, d: {"topics": t, "data": d, "address": "0x" + "E" * 40}
        self.assertEqual(q.decode(log([q.AAVE, A, B, C], w(5, 6, 1, 0)))[2:], ("0x" + "b" * 40, 5, "0x" + "a" * 40, 6))
        self.assertEqual(q.decode(log([q.MORPHO, "0x01", A, B], w(7, 1, 8, 0, 0)))[2:], ("0x01", 7, None, 8))
        self.assertEqual(q.decode(log([q.COMPOUND], w(1, 2, 9, 0xaa, 4)))[2:4], ("0x" + "e" * 40, 9))
        self.assertEqual(q.decode(log([q.EULER, A, B], w(0xbb, 3, 4)))[3], 3)

    def test_correlated(self):
        self.assertTrue(q.correlated("WHYPE", "kHYPE"))
        self.assertTrue(q.correlated("USDT", "sUSDe"))
        self.assertFalse(q.correlated("USDC", "WETH"))
        self.assertFalse(q.correlated("XYZ", "ABC"))

    def test_price_and_lif(self):
        self.assertEqual(q.price_at([(0, 1.0), (7200, 2.0)], 7000), 2.0)
        self.assertIsNone(q.price_at([(0, 1.0)], 10 * 3600))
        self.assertAlmostEqual(q.lif(.86), 1.0438, 3)

    def test_summary(self):
        s, weeks = q.summary([(q.START + 1, "m", 100.0, .05, "USDC", "WETH"), (q.START + 8 * 86400, "m", 300.0, .05, "WHYPE", "kHYPE"), (q.START, "m", None, None, None, None)])
        self.assertEqual((s["quitado_usd_180d"], s["multa_estimada_usd_180d"], s["correlacionado_usd"], s["sem_preco"]), (400, 20, 300, 1))
        self.assertEqual(dict(weeks), {0: 100.0, 1: 300.0})


if __name__ == "__main__":
    unittest.main()
