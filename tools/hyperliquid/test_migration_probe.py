import unittest

from tools.hyperliquid.migration_probe import (
    HLP_VAULT, candidates, classify_ledger, is_system, sample, top_destinations,
)


def perp(pnls, avs):
    return {"pnlHistory": [[i, str(v)] for i, v in enumerate(pnls)],
            "accountValueHistory": [[i, str(v)] for i, v in enumerate(avs)]}


def row(t, **delta):
    return {"time": t, "delta": delta}


A = "0x" + "a" * 40
B = "0x" + "b" * 40


class CandidateTests(unittest.TestCase):
    def test_exit_in_profit_within_band(self):
        cache = {
            "keep": perp([0, 400_000, 350_000], [100_000, 500_000, 10]),       # 87,5% do pico, zerou
            "broke": perp([0, 400_000, 250_000], [100_000, 500_000, 10]),      # devolveu demais
            "alive": perp([0, 400_000, 400_000], [100_000, 500_000, 5_000]),   # saldo ainda > 1 mil
            "small": perp([0, 300_000, 300_000], [10_000, 40_000, 0]),         # nunca teve 50 mil
            "big": perp([0, 2_000_000, 2_000_000], [100_000, 900_000, 0]),     # fora da faixa
            "none": None,
        }
        self.assertEqual([c["address"] for c in candidates(cache, 200_000, 1_000_000)], ["keep"])

    def test_sample_is_seeded_and_capped(self):
        cands = [{"address": f"a{i:03d}"} for i in range(100)]
        self.assertEqual(sample(cands), sample(list(reversed(cands))))
        self.assertEqual(len(sample(cands)), 20)
        self.assertEqual(len(sample(cands[:5])), 5)


class LedgerTests(unittest.TestCase):
    def test_routes_and_system_addresses(self):
        self.assertTrue(is_system("0x2000000000000000000000000000000000000000"))
        self.assertTrue(is_system("0x" + "2" * 40))
        self.assertFalse(is_system(B))
        ledger = [
            row(1, type="send", user=A, destination=B, usdcValue="50000"),
            row(2, type="subAccountTransfer", user=A, destination=B, usdc="5000"),           # < 10 mil
            row(3, type="send", user=B, destination=A, usdcValue="90000"),                   # entrada
            row(4, type="send", user=A, destination="0x2000000000000000000000000000000000000000", usdcValue="7"),
            row(5, type="withdraw", usdc="1000"),
            row(6, type="spotTransfer", user=A, destination=HLP_VAULT, usdcValue="80000"),
        ]
        out = classify_ledger(A.upper().replace("0X", "0x"), ledger)
        self.assertEqual(out["route"], "internal")
        self.assertEqual([(t["dest"], t["usd"]) for t in out["internal"]], [(B, 50_000.0)])
        self.assertEqual((out["bridge_usd"], out["withdraw_usd"]), (7.0, 1_000.0))
        self.assertEqual(classify_ledger(A, ledger[3:5])["route"], "bridge")
        self.assertEqual(classify_ledger(A, ledger[4:5])["route"], "withdraw")
        self.assertEqual(classify_ledger(A, [])["route"], "unknown")

    def test_destinations_ranked_by_amount(self):
        res = [{"address": "x", "internal": [{"dest": "d1", "usd": 10}, {"dest": "d2", "usd": 50}]},
               {"address": "y", "internal": [{"dest": "d1", "usd": 45}]}]
        top = top_destinations(res, k=1)
        self.assertEqual(top, [{"dest": "d1", "received_usd": 55, "from": ["x", "y"]}])


if __name__ == "__main__":
    unittest.main()
