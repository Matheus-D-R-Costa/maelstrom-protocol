import unittest
from tools.pendle import pt_gate as g


def rows(n, start="2025-01-", **kw):
    base = {"impliedApy": .1, "ptPrice": .9, "syPrice": 1.0, "tvl": 2e6, "tradingVolume": 1e5}
    return [{**base, "timestamp": f"{start}{i + 1:02d}T00:00:00.000Z", "underlyingApy": .05 + i / 1e4, **kw} for i in range(n)]


def market(**kw):
    return {"name": "A", "address": "0x1", "chainId": 1, "protocol": "P", "timestamp": "2025-01-01T00:00:00.000Z",
            "expiry": "2025-01-31T00:00:00.000Z", **kw}


def item(i=0, **kw):
    return {"id": str(i), "name": "A", "protocol": f"P{i % 30}", "chain": 1, "expiry": f"{2024 + i // 12 % 2}-{i % 12 + 1:02d}-20", "days": 90,
            "points": False, "stable": True, "coverage": 1.0, "frozen": 0.0, "pool_median": 2e6, "pool_last": 0.0,
            "volume_median": 0.0, "first_row": "2024-01-01", "last_row": "2026-12-20", "sy_drop5": False, **kw}


def universe():
    old = [item(i) for i in range(120)]
    live = [item(i, expiry="2027-06-30", pool_last=2e7, volume_median=1e6) for i in range(12)]
    broke = [item(500 + i, name=n, expiry="2026-12-01") for i, n in enumerate(("USD0++", "sdeUSD", "ezETH"))]
    return old + live + broke


class Gate(unittest.TestCase):
    def test_coverage_frozen_and_drop(self):
        s = g.summarize(market(), rows(30))
        self.assertEqual((s["coverage"], s["frozen"], s["sy_drop5"]), (1.0, 0.0, False))
        s = g.summarize(market(), rows(15, underlyingApy=0))
        self.assertEqual((s["coverage"], s["frozen"]), (0.5, 1.0))
        r = rows(30)
        r[20]["syPrice"] = .9
        self.assertTrue(g.summarize(market(), r)["sy_drop5"])
        self.assertEqual(g.summarize(market(), [])["coverage"], 0)

    def test_broken_names(self):
        for n, f in {"PT-USD0++-26JUN2025": "USD0++", "sdeUSD": "deUSD (Elixir)", "PT-xUSD-1": "xUSD (Stream)", "wstUSR": "USR/RLP (Resolv)",
                     "sUSDX": "USDX (Stables Labs)", "USDe": None, "syrupUSDC": None, "sUSDe": None, "PT-dUSDX2": None}.items():
            self.assertEqual(g.broken_family(n), f, n)

    def test_broken_needs_history_through_event(self):
        ok = item(name="USD0++", expiry="2025-06-26", first_row="2024-10-01", last_row="2025-06-25")
        self.assertTrue(g.broken_ok([ok], "2025-01-10"))
        self.assertFalse(g.broken_ok([{**ok, "last_row": "2025-01-11"}], "2025-01-10"))
        self.assertFalse(g.broken_ok([{**ok, "expiry": "2024-12-26"}], "2025-01-10"))

    def test_capacity_is_the_tighter_limit(self):
        self.assertEqual(g.capacity({"pool_last": 1e7, "volume_median": 1e6}), 5e5)
        self.assertEqual(g.capacity({"pool_last": 1e7, "volume_median": 1e4}), 3e4)

    def test_verdicts(self):
        u = universe()
        self.assertEqual(g.evaluate(u, [])["veredito"], "PASSAR")
        self.assertEqual(g.evaluate(u, ["PT-xUSD-1"])["veredito"], "INCONCLUSIVO")      # família escondida pelo catálogo
        self.assertEqual(g.evaluate([m for m in u if m["expiry"] < "2027"], [])["veredito"], "PARAR")  # sem liquidez
        self.assertEqual(g.evaluate([{**m, "points": True} for m in u], [])["veredito"], "PARAR")      # só mercado com pontos
        self.assertEqual(g.evaluate([{**m, "coverage": .5} for m in u], [])["veredito"], "PARAR")


if __name__ == "__main__":
    unittest.main()
