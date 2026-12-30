import time
import unittest

from tools.meteora import coin as x

T = 1_793_000_000 // x.DAY * x.DAY + 7200


def candle(t, o=1.0, c=1.0, v=10.0):
    return {"timestamp": t, "open": o, "close": c, "high": max(o, c), "low": min(o, c), "volume": v}


def row(**k):
    return {"candles": 5, "price_ok": True, "volume_ratio": 1.0, "dead": True, "inverted": False, "features": {"volume": 1, "move": 0}} | k


def first(n=40, **k):
    return [{"pool": f"p{i:02}", "opened": T, "created": T - 250 * x.DAY, "dead": True, "inverted": False, "volume_ratio": 1.0} | k for i in range(n)]


class Fake:
    """Como a API: recusa mais de 100 velas (400 vira None no cliente)."""
    def __init__(self, missing=()):
        self.missing, self.n, self.asked = missing, {"api": 0}, []

    def get(self, path):
        self.n["api"] += 1
        pool = path.split("/")[2]
        if "ohlcv" not in path:
            return {"cumulative_metrics": {"volume": 10.0 * self.days}}
        q = dict(kv.split("=") for kv in path.split("?")[1].split("&"))
        a, b, step = int(q["start_time"]), int(q["end_time"]), {"5m": 300, "24h": x.DAY}[q["timeframe"]]
        rows = [candle(t) for t in range(-(-a // step) * step, b + 1, step)]
        self.asked.append((q["timeframe"], len(rows), rows[0]["timestamp"]))
        return None if len(rows) > 100 or pool in self.missing else {"data": rows}


def entries(n=45, days=20):
    return {f"p{i:02}": [{"id": "a", "opened": T, "hi": 1.0}, {"id": "b", "opened": T + days * x.DAY, "hi": 1.0}] for i in range(n)}


class CoinTests(unittest.TestCase):
    def test_features_never_see_the_entry_candle(self):
        rows = [candle(T - 3900, 9, 9, 99), candle(T - 3600, 1, 2), candle(T - 300, 2, 3), candle(T - 299, 3, 50, 999), candle(T, 3, 50, 999)]
        f = x.features(T - 100, rows, T)
        self.assertEqual((f["age"], f["volume"], f["move"]), (100, 20, 2))

    def test_price_direction_when_sol_is_token_x(self):
        rows = [candle(T - 600, 1, 2)]                       # memecoin por SOL dobra: a memecoin cai pela metade
        self.assertEqual(x.features(0, rows, T, inverted=True)["move"], -.5)
        self.assertTrue(x.near_top([candle(T, 4, 5)], T, .22, True))
        self.assertFalse(x.near_top([candle(T, 4, 5)], T, .5, True))

    def test_no_closed_candle_leaves_only_age(self):
        self.assertEqual(x.features(T - 60, [candle(T)], T), {"age": 60, "volume": None, "move": None})

    def test_top_of_range(self):
        rows = [candle(T - 900, 1, 1.2), candle(T + 300, 9, 9)]
        self.assertEqual([x.near_top(rows, T, v, False) for v in (.89, .91, 1.3, 1.33)], [False, True, True, False])
        self.assertIsNone(x.near_top([candle(T + 300)], T, 1, False))

    def test_windows(self):
        self.assertEqual(x.windows([T, T + 100, T + x.DAY], x.DAY), 2)
        self.assertEqual(x.windows([T, T + x.DAY - x.HOUR], x.DAY), 1)

    def test_pilot_repeats_with_short_requests(self):
        c = Fake()
        r = x.pilot(entries(), first(), c)
        self.assertEqual(r["pilot"], "PASSOU", r["checks"])
        self.assertEqual((c.n["api"], r["stage1_calls"], r["with_hour_before"]), (40, 135, 40))
        self.assertEqual(r["rows"][0]["features"]["volume"], 120)
        self.assertNotIn("pnl", str(r))

    def test_old_pool_volume_is_read_in_pieces_without_overlap(self):
        c = Fake()
        now = int(time.time())
        c.days = len(range((T - 250 * x.DAY) // x.DAY * x.DAY, now, x.DAY))
        r = x.pilot(entries(), first(39) + first(40, volume_ratio=0.0)[39:], c)
        daily = [a for a in c.asked if a[0] == "24h"]
        self.assertEqual(sum(a[1] for a in daily), c.days)
        self.assertLessEqual(max(a[1] for a in daily), 100)
        self.assertAlmostEqual(r["rows"][-1]["volume_ratio"], 1)

    def test_each_check_can_fail(self):
        ok, e = [row() for _ in range(40)], {"p": [{"opened": T}]}
        for name, bad in (("1_velas_antigas", {"candles": 0}), ("2_preco", {"price_ok": False}), ("3_volume_em_dolar", {"volume_ratio": 60})):
            r = x.judge(ok[:35] + [row(**bad)] * 5, e)
            self.assertEqual((r["pilot"], [k for k, v in r["checks"].items() if not v]), ("PARAR E AVISAR", [name]))
        self.assertFalse(x.judge(ok, {str(i): [{"opened": T}] for i in range(5_001)})["checks"]["4_cabe_no_teto"])

    def test_missing_candles_count_as_failure(self):
        self.assertFalse(x.pilot(entries(), first(), Fake(missing={f"p{i:02}" for i in range(5)}))["checks"]["1_velas_antigas"])


if __name__ == "__main__":
    unittest.main()
