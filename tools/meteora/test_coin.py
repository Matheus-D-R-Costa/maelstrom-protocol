import unittest

from tools.meteora import coin as x

T = 1_793_000_000 // x.DAY * x.DAY + 7200


def candle(t, o=1.0, c=1.0, v=10.0):
    return {"timestamp": t, "open": o, "close": c, "high": max(o, c), "low": min(o, c), "volume": v}


def row(**k):
    return {"found": True, "candles": 5, "price_ok": True, "volume_ratio": 1.0, "dead": True, "inverted": False, "features": {"volume": 1, "move": 0}} | k


class Fake:
    """API com velas de 5 minutos, uma por intervalo, e no máximo `limit` por resposta."""
    def __init__(self, limit=10**9, missing=()):
        self.limit, self.missing, self.n = limit, missing, {"api": 0}

    def get(self, path):
        self.n["api"] += 1
        pool = path.split("/")[2]
        if pool in self.missing:
            return None
        if "ohlcv" not in path:
            return {"created_at": (T - 5 * x.DAY) * 1000, "token_x": {"address": "meme"}, "volume": {"24h": 0}, "cumulative_metrics": {"volume": 70.0}}
        q = dict(kv.split("=") for kv in path.split("?")[1].split("&"))
        a, b = int(q["start_time"]), int(q["end_time"])
        if q["timeframe"] == "24h":
            return {"data": [candle(a + i * x.DAY) for i in range(7)]}
        return {"data": [candle(t) for t in range(-(-a // 300) * 300, b + 1, 300)][:self.limit]}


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

    def test_pilot_passes_and_stays_under_the_cap(self):
        c = Fake()
        r = x.pilot(entries(), c)
        self.assertEqual(r["pilot"], "PASSOU", r["checks"])
        self.assertEqual((r["span_days"], r["stage1_calls"], r["with_hour_before"]), (62, 90, 40))
        self.assertLessEqual(c.n["api"], 130)
        self.assertNotIn("pnl", str(r))

    def test_short_answers_shrink_the_span(self):
        self.assertEqual(x.pilot(entries(), Fake(limit=2100))["span_days"], 7)
        self.assertEqual(x.pilot(entries(days=6), Fake(limit=400))["span_days"], 1)

    def test_each_check_can_fail(self):
        ok, e = [row() for _ in range(40)], {"p": [{"opened": T}]}
        long = [{"whole_ok": True, "week_ok": True}]
        for name, bad in (("1_velas_antigas", {"candles": 0}), ("2_preco", {"price_ok": False}), ("3_volume_em_dolar", {"volume_ratio": 60})):
            r = x.judge(ok[:35] + [row(**bad)] * 5, long, e)
            self.assertEqual((r["pilot"], [k for k, v in r["checks"].items() if not v]), ("PARAR E AVISAR", [name]))
        many = {str(i): [{"opened": T}] for i in range(4_501)}
        self.assertFalse(x.judge(ok, long, many)["checks"]["4_cabe_no_teto"])

    def test_missing_pool_counts_as_failure(self):
        r = x.pilot(entries(40), Fake(missing={f"p{i:02}" for i in range(5)}))
        self.assertFalse(r["checks"]["1_velas_antigas"])


if __name__ == "__main__":
    unittest.main()
