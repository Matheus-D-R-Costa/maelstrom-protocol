import random
import unittest

from tools.meteora import lp_realized as m


def pool(x="MEME", y=m.SOL, fee=2.0, symbol="MEME"):
    tok = lambda a: {"address": a, "symbol": "SOL" if a == m.SOL else symbol}
    return {"token_x": tok(x), "token_y": tok(y), "pool_config": {"base_fee_pct": fee}}


def pair(x, y, xs=0.0, ys=0.0):
    return {"tokenX": {"amount": str(x), "amountSol": str(xs)}, "tokenY": {"amount": str(y), "amountSol": str(ys)}}


def pos(x, y):
    return {"allTimeDeposits": pair(x, y)}


def ix(name, *keys, prog=1):
    disc = next(k for k, v in m.EVENTS.items() if v == name)
    return {"programIdIndex": prog, "data": m.b58encode(m.TAG + disc + b"".join(keys) + b"\x07" * 8)}


class DecodeTests(unittest.TestCase):
    def test_base58_roundtrip(self):
        for b in (b"\0\0\x01", b"\xff" * 32, m.TAG, b"\0" * 32):
            self.assertEqual(m.b58decode(m.b58encode(b)), b)
        self.assertEqual(m.b58encode(m.b58decode(m.DLMM)), m.DLMM)

    def test_events_only_from_dlmm_in_successful_transactions(self):
        a, b, c = (bytes([i]) * 32 for i in (1, 2, 3))
        def tx(ixs, err=None, program=m.DLMM):
            return {"meta": {"err": err, "innerInstructions": [{"instructions": ixs}], "loadedAddresses": {"writable": [], "readonly": [program]}},
                    "transaction": {"message": {"accountKeys": ["x"]}}}
        block = {"transactions": [tx([ix("create", a, b, c), ix("swap", a, b)]), tx([ix("create", a, b, c)], err={"e": 1}),
                                  tx([ix("create", a, b, c)], program="outro"), tx([ix("create", a, b, c, prog=0)])]}
        got = list(m.events(block))
        self.assertEqual([e["kind"] for e in got], ["create", "swap"])
        self.assertEqual((got[0]["pool"], got[0]["position"], got[0]["owner"]), tuple(m.b58encode(k) for k in (a, b, c)))


class RuleTests(unittest.TestCase):
    def test_eligibility(self):
        self.assertTrue(m.eligible(pool(), pos(0, 5)))
        self.assertTrue(m.eligible(pool(x=m.SOL, y="MEME"), pos(5, 0)))
        self.assertFalse(m.eligible(pool(), pos(1, 5)))        # dois lados
        self.assertFalse(m.eligible(pool(), pos(5, 0)))        # só memecoin
        self.assertFalse(m.eligible(pool(), pos(0, .5)))       # menos de 1 SOL
        self.assertFalse(m.eligible(pool(fee=.9), pos(0, 5)))
        self.assertFalse(m.eligible(pool(symbol="jitoSOL"), pos(0, 5)))
        self.assertFalse(m.eligible(pool(y="USDC", symbol="USDC"), pos(0, 5)))

    def test_only_eligible_creation_triggers_draw(self):
        self.assertEqual(m.draws([("w", "usdc")], {"w": {"a", "b"}}), {})
        self.assertEqual(m.draws([("w", "a"), ("w", "usdc")], {"w": {"a", "b"}}), {"a": .5, "b": .5})
        self.assertEqual(m.draws([("w", "a"), ("w", "b")], {"w": {"a", "b"}}), {"a": 1.0, "b": 1.0})

    def test_weighting_is_unbiased_even_with_many_ineligible_positions(self):
        # w1: 20 elegíveis com -1; w2: 2 elegíveis com +5 e 200 inelegíveis; w3: 5 elegíveis com 0
        value = {f"w1-{i}": -1.0 for i in range(20)} | {f"w2-{i}": 5.0 for i in range(2)} | {f"w3-{i}": 0.0 for i in range(5)}
        by = {w: {p for p in value if p.startswith(w)} for w in ("w1", "w2", "w3")}
        everything = [(p[:2], p) for p in value] + [("w2", f"usdc{i}") for i in range(200)]
        rng = random.Random(1)
        w = m.draws(rng.choices(everything, k=60_000), by)
        self.assertAlmostEqual(sum(w[p] * value[p] for p in w) / sum(w.values()), sum(value.values()) / len(value), delta=.03)

    def test_pnl_reconciliation(self):
        p = {"allTimeDeposits": pair(0, 10, 0, 10), "allTimeWithdrawals": pair(5, 3, 4, 3), "allTimeFees": pair(1, 1, .5, 1), "pnlSol": "-1.5"}
        self.assertAlmostEqual(m.pnl_gap(p), 0)
        p["unrealizedPnl"] = {"balanceTokenX": {"amountSol": "1"}, "unclaimedFeeTokenY": {"amountSol": None}}
        self.assertAlmostEqual(m.pnl_gap(p), .1)
        self.assertIsNone(m.pnl_gap(p | {"pnlSol": None}))

    def test_find_positions_pages_within_budget(self):
        class C:
            calls = 0
            def left(self, kind):
                return 26 - self.calls
            def api(self, path):
                self.calls += 1
                owner, k = path.split("user=")[1].split("&")[0], int(path.rsplit("=", 1)[1])
                total = {"a": 1, "b": 250, "c": 5000, "d": 0}[owner]
                hit = [{"positionAddress": "p" + owner}] if (owner, k) in (("a", 1), ("b", 3)) else []
                return 200, {"positions": hit, "hasNext": k * 100 < total, "totalCount": total}
        seen, waiting = m.find_positions(C(), [{"pool": "x", "owner": o, "position": "p" + o} for o in "abcd"])
        self.assertEqual([e["owner"] for e, _ in seen], ["a", "b"])
        self.assertEqual(waiting, [5000])   # "d" foi conferida e não existe; "c" não coube

    def test_projection_and_checks(self):
        self.assertFalse(m.project(130, 0, 1, 1)["fits"])
        self.assertTrue(m.project(130, 10, 1e6, 1.5)["fits"])
        self.assertFalse(m.project(130, 10, 5e6, 1.5)["fits"])   # 26 GB
        self.assertFalse(m.project(130, 4, 1e5, 1)["fits"])      # 13 mil blocos
        self.assertEqual(m.share_ok(38, 40, 40), "OK")
        self.assertEqual(m.share_ok(37, 40, 40), "FALHOU")
        self.assertEqual(m.share_ok(14, 14, 15), "AMOSTRA INSUFICIENTE")

    def test_slot_search_handles_wrong_rate_and_skipped_slots(self):
        class C:
            def rpc(self, method, params):
                s = params[0]
                return {"result": None if s % 7 == 0 else 1_000_000 + int(s * .39)}
        slot = m.slot_at(C(), 1_000_000 + 400_000, (5_000_000, 1_000_000 + 1_950_000))
        self.assertLessEqual(abs(slot * .39 - 400_000), 601)


if __name__ == "__main__":
    unittest.main()
