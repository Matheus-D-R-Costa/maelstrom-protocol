import statistics
import unittest

from tools.hyperliquid import vault_index as vi

CUTS = vi.month_starts(1_672_531_200_000, 1_704_067_200_000)       # 2023-01-01 … 2024-01-01
WEEK = 7 * 86_400_000


def vault(addr, rets, av=200_000.0, commission=0.1, allow=True, closed=False, start=0):
    """Conta com valor constante `av` e PnL que rende `rets[k]` no mês k (pontos no corte e no meio do mês)."""
    avs, pnls, pnl = [], [], 0.0
    for k, r in enumerate(rets):
        a = CUTS[start + k]
        avs += [(a, av), (a + WEEK, av)]
        pnls += [(a, pnl), (a + WEEK, pnl)]
        pnl += r * av
    end = CUTS[start + len(rets)]
    avs.append((end, av))
    pnls.append((end, pnl))
    return vi.Vault(addr, addr, avs, pnls, commission, allow, closed)


def row(addr, typ="normal", tvl="0", pnls=("0",), closed=False):
    return {"summary": {"vaultAddress": addr, "tvl": tvl, "isClosed": closed, "relationship": {"type": typ}},
            "pnls": [["allTime", list(pnls)]]}


class SelectionTests(unittest.TestCase):
    def test_selection_excludes_child_keeps_parent_and_floor(self):
        rows = [row("0xA", tvl="20000"), row("0xB", pnls=("0", "-15000")), row("0xC", tvl="5000"),
                row("0xD", "child", tvl="1e9"), row("0xE", "parent")]
        self.assertEqual(vi.selection(rows, 10_000), ["0xa", "0xb", "0xe"])
        self.assertEqual(vi.collect_floor(rows), vi.COLLECT_MIN)

    def test_month_starts(self):
        self.assertEqual(len(CUTS), 13)
        self.assertEqual(CUTS[1] - CUTS[0], 31 * 86_400_000)


class ReturnTests(unittest.TestCase):
    def test_month_return_and_closure_ignores_zero_points(self):
        v = vault("a", [0.05, -0.02])
        self.assertAlmostEqual(vi.month_return(v, CUTS[0], CUTS[1]), 0.05)
        self.assertAlmostEqual(vi.month_return(v, CUTS[1], CUTS[2]), -0.02)
        closing = vi.Vault("c", "c", [(CUTS[0], 241_000.0), (CUTS[0] + WEEK, 0.0), (CUTS[1], 0.0)],
                           [(CUTS[0], 0.0), (CUTS[0] + WEEK, -47_000.0), (CUTS[1], -47_000.0)], 0.1, True, True)
        self.assertAlmostEqual(vi.month_return(closing, CUTS[0], CUTS[1]), -47_000 / 241_000)
        self.assertFalse(vi.eligible(closing, [0.0, 0.0, 0.0], CUTS, 1, False))   # conta zerada no corte
        wiped = vi.Vault("w", "w", [(CUTS[0], 10.0), (CUTS[1], 10.0)], [(CUTS[0], 0.0), (CUTS[1], -50.0)],
                         0.1, True, False)
        self.assertEqual(vi.month_return(wiped, CUTS[0], CUTS[1]), -1.0)

    def test_eligibility(self):
        v = vault("a", [0.01] * 6)
        rets = vi.monthly(v, CUTS)
        self.assertFalse(vi.eligible(v, rets, CUTS, 2, False))          # só 2 meses completos
        self.assertTrue(vi.eligible(v, rets, CUTS, 3, False))
        small = vault("s", [0.01] * 6, av=50_000)
        self.assertFalse(vi.eligible(small, vi.monthly(small, CUTS), CUTS, 4, False))
        shut = vault("x", [0.01] * 6, allow=False)
        self.assertTrue(vi.eligible(shut, vi.monthly(shut, CUTS), CUTS, 4, False))
        self.assertFalse(vi.eligible(shut, vi.monthly(shut, CUTS), CUTS, 4, True))


class WeightTests(unittest.TestCase):
    def test_v0_v1_v2(self):
        vs = [vault(f"v{k}", [0.01 * (k + 1), 0.0, 0.02 * (k + 1), 0.01]) for k in range(3)]
        loser = vault("neg", [-0.05, -0.05, 0.01, 0.0])
        rets = {v.addr: vi.monthly(v, CUTS) for v in vs + [loser]}
        w0 = vi.weights("V0", vs + [loser], rets, CUTS, 4)
        self.assertEqual(set(w0.values()), {0.2})
        w1 = vi.weights("V1", vs + [loser], rets, CUTS, 4)
        self.assertNotIn("neg", w1)                                       # PnL acumulado ≤ 0
        sds = {v.addr: statistics.stdev(rets[v.addr][:4]) for v in vs}
        inv = {a: 1 / s for a, s in sds.items()}
        self.assertAlmostEqual(w1["v0"], min(0.2, inv["v0"] / sum(inv.values())))
        self.assertTrue(all(x <= 0.2 for x in w1.values()))
        w2 = vi.weights("V2", vs + [loser], rets, CUTS, 4)
        self.assertEqual(set(w2), set(w1))


class SimulateTests(unittest.TestCase):
    def test_fees_and_hlp_fill(self):
        vs = {f"v{k}": vault(f"v{k}", [0.1] * 12) for k in range(5)}
        rets = {a: vi.monthly(v, CUTS) for a, v in vs.items()}
        hlp = [0.01] * 12
        sim = vi.simulate("V0", vs, hlp, rets, CUTS, 3, False)
        self.assertEqual(sim["valid_months"], 9)
        self.assertAlmostEqual(sim["avg_hlp_weight"], 0.0)
        net = 0.1 - 0.1 * 0.1                                             # 10% do lucro acima do máximo
        pre = (1 + net) - 0.01 / 12
        self.assertAlmostEqual(sim["rets"][0], pre - 0.05 * (pre - 1) - 1)
        one = vi.simulate("V0", {"v0": vs["v0"]}, hlp, {"v0": rets["v0"]}, CUTS, 3, False)
        self.assertAlmostEqual(one["avg_hlp_weight"], 0.8)
        self.assertEqual(one["valid_months"], 0)

    def test_high_water_mark_after_loss(self):
        v = vault("v", [0.0, 0.0, 0.0, -0.1, 0.1, 0.1])
        rets = {"v": vi.monthly(v, CUTS)}
        sim = vi.simulate("V0", {"v": v}, [0.0] * 12, rets, CUTS, 3, False)
        self.assertAlmostEqual(sim["contrib"]["v"], 0.2 * (-0.1 + 0.1 + 0.1 - 0.1 * (0.9 * 1.1 * 1.1 - 1) / 0.99))


class WipeTests(unittest.TestCase):
    def test_position_wiped_out_restarts_index(self):
        v = vault("v", [0.0, 0.0, 0.0, -1.0, 0.1, 0.0])
        rets = {"v": vi.monthly(v, CUTS)}
        sim = vi.simulate("V0", {"v": v}, [0.0] * 12, rets, CUTS, 3, False)
        self.assertAlmostEqual(sim["contrib"]["v"], 0.2 * (-1.0 + 0.1 - 0.1 * 0.1))


class VerdictTests(unittest.TestCase):
    hlp = {"cagr": 0.08, "sharpe": 1.5}

    def m(self, cagr, sharpe=2.0, dd=0.1, halves=(0.1, 0.1), share=0.2):
        return {"cagr": cagr, "sharpe": sharpe, "max_drawdown": dd, "halves_cagr": list(halves),
                "max_vault_share": share}

    def test_rules(self):
        base = {"V0": self.m(0.05), "V1": self.m(0.05), "V2": self.m(0.05)}
        self.assertEqual(vi.verdict(base, self.hlp, 20), "PARAR")
        self.assertEqual(vi.verdict({**base, "V2": self.m(0.16)}, self.hlp, 20), "PASSAR")
        self.assertEqual(vi.verdict({**base, "V2": self.m(0.16)}, self.hlp, 10), "INCONCLUSIVO")
        self.assertEqual(vi.verdict({**base, "V2": self.m(0.12)}, self.hlp, 20), "INCONCLUSIVO")
        self.assertEqual(vi.verdict({**base, "V2": self.m(0.12, sharpe=1.0)}, self.hlp, 20), "PARAR")
        self.assertEqual(vi.verdict({**base, "V2": self.m(0.16, share=0.6)}, self.hlp, 20), "PARAR")
        self.assertEqual(vi.verdict({**base, "V2": self.m(0.16, sharpe=0.9, dd=0.3)}, self.hlp, 20), "PARAR")


if __name__ == "__main__":
    unittest.main()
