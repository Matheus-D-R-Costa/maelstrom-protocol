import unittest

from tools.polymarket import informed_wallets as iw
from tools.polymarket import makers_2026 as mk


def pos(token, status, pnl, cond="c"):
    return {"condition_id": cond, "token_id": token, "status": status, "avg_price": 0.5, "total_size": 100,
            "realized_pnl": pnl}


class MakersTests(unittest.TestCase):
    def test_bounds(self):
        self.assertEqual(mk.position_pnl(pos("w", "CLOSED", 7), "w"), (7, 7))
        self.assertEqual(mk.position_pnl(pos("l", "REDEEMABLE", 0), "w"), (0, -50))
        self.assertEqual(mk.position_pnl(pos("l", "CLOSED", -3), "w"), (-3, -3))

    def test_wallet_year(self):
        m = {"c": {"excluded": False, "volume": 1e6, "start": iw.TEST_START, "end": iw.TEST_MID, "win_token": "w"}}
        s = mk.wallet_year([pos("w", "CLOSED", 7), pos("l", "REDEEMABLE", 0), pos("w", "CLOSED", 9, "x")], m)
        self.assertEqual(s, {"2026": [2, 100.0, 7.0, -43.0], "S2": [2, 100.0, 7.0, -43.0]})


if __name__ == "__main__":
    unittest.main()
