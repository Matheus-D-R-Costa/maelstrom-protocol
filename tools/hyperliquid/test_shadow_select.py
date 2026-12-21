import unittest
from datetime import datetime, timezone

from tools.hyperliquid.shadow_select import (
    consistency, control_pool, copiability, mean_pairwise_corr, monthly_returns, native_fills, opposite_overlap,
    pick_control, sha_of, stage1, startposition_jumps,
)

H = 3_600_000


def fill(t, side, sz, start, coin="BTC", px=100.0, pnl=0.0):
    return {"coin": coin, "side": side, "sz": str(sz), "startPosition": str(start), "time": t, "tid": t,
            "closedPnl": str(pnl), "fee": "0", "px": str(px)}


def lb(addr, value, pnl_all, roi, vlm_all, pnl_m, vlm_m):
    return {"ethAddress": addr, "accountValue": str(value), "windowPerformances": [
        ["month", {"pnl": str(pnl_m), "roi": "0.1", "vlm": str(vlm_m)}],
        ["allTime", {"pnl": str(pnl_all), "roi": str(roi), "vlm": str(vlm_all)}]]}


def ms(y, m, d):
    return int(datetime(y, m, d, tzinfo=timezone.utc).timestamp() * 1000)


def portfolio(deltas, av=100_000.0, start=(2025, 1)):
    """Resposta sintética de `portfolio`: PnL mensal só em perpAllTime; allTime (spot+perp) é lixo proposital."""
    y, m, pnl = start[0], start[1], 0.0
    p_pnl, p_av = [], []
    for d in deltas:
        p_pnl.append([ms(y, m, 2), str(pnl)])
        pnl += d
        p_pnl.append([ms(y, m, 28), str(pnl)])
        p_av += [[ms(y, m, 2), str(av)], [ms(y, m, 28), str(av)]]
        m += 1
        if m > 12:
            y, m = y + 1, 1
    junk = {"accountValueHistory": [[ms(2025, 1, 2), "1"]], "pnlHistory": [[ms(2025, 1, 2), "-999999"]], "vlm": "0"}
    return [["allTime", junk], ["perpAllTime", {"accountValueHistory": p_av, "pnlHistory": p_pnl, "vlm": "1"}]]


NOW = ms(2026, 6, 15)
STEADY = [1000, 2000, 1000, -500, 1500, 1000, 800, -300, 1200, 900, 1100, 700, 1000, 600]


class Stage1Tests(unittest.TestCase):
    def test_prefilter_by_size_activity_and_alltime_pnl_ranked_by_pnl(self):
        rows = [lb("a", 50_000, 100_000, 1.0, 1_000_000, 500, 100_000),
                lb("b", 50_000, 300_000, 1.0, 10_000_000, 500, 100_000),
                lb("leviathan", 6_000_000, 900_000, 1.0, 1e8, 500, 1e7),   # > US$ 5M
                lb("lowpnl49k", 50_000, 49_000, 1.0, 1e6, 500, 1e5),       # allTime < 50k
                lb("dormant", 50_000, 100_000, 1.0, 1e6, 500, 20_000),      # giro 0,4 < 0,5
                lb("edge", 50_000, 100_000, 1.0, 1e6, 500, 25_000),         # giro 0,5 exato: entra
                lb("small", 20_000, 100_000, 1.0, 1e6, 500, 1e5),
                lb("huge_roi", 50_000, 100_000, 50, 1e6, 500, 1e5),         # v5 não corta por ROI do leaderboard
                lb("abandoned", 50_000, 100_000, 1.0, 1e6, 500, 0),
                lb("hft", 50_000, 100_000, 1.0, 1e6, 500, 5_000_000),
                lb("month_loss", 50_000, 100_000, 1.0, 1e6, -5, 1e5)]       # v5 não exige month PnL > 0
        perf, active = stage1(rows)
        self.assertEqual([p["address"] for p in perf], ["b", "a", "edge", "huge_roi", "month_loss"])
        self.assertNotIn("dormant", [p["address"] for p in active])
        self.assertNotIn("leviathan", [p["address"] for p in active])
        self.assertIn("lowpnl49k", [p["address"] for p in active])     # PnL mínimo só restringe o Principal
        self.assertNotIn("hft", [p["address"] for p in active])


class ConsistencyTests(unittest.TestCase):
    def test_monthly_returns_use_perp_only_and_drop_partial_months(self):
        rows = monthly_returns(portfolio(STEADY), NOW)
        self.assertEqual(len(rows), len(STEADY) - 1)                       # 1º mês parcial descartado
        self.assertEqual([r["month"] for r in rows][:2], ["2025-02", "2025-03"])
        self.assertAlmostEqual(rows[0]["ret"], 2000 / 100_000)
        self.assertAlmostEqual(rows[3]["ret"], 1500 / 100_000)              # mês 5 (índice 4 dos deltas)
        in_current = monthly_returns(portfolio(STEADY), ms(2026, 2, 15))    # último mês ainda em curso
        self.assertEqual(len(in_current), len(STEADY) - 2)

    def test_small_account_months_are_dropped(self):
        self.assertEqual(monthly_returns(portfolio(STEADY, av=5_000.0), NOW), [])

    def test_missing_perp_key_returns_empty(self):
        self.assertEqual(monthly_returns([["allTime", {"accountValueHistory": [], "pnlHistory": []}]], NOW), [])

    def test_steady_trader_passes_with_score(self):
        c = consistency(monthly_returns(portfolio(STEADY), NOW))
        self.assertTrue(c["passed"], c["reasons"])
        self.assertGreaterEqual(c["months"], 12)
        self.assertGreater(c["score"], 0)
        self.assertGreaterEqual(c["positive_fraction"], 0.6)

    def test_rejections(self):
        short = consistency(monthly_returns(portfolio(STEADY[:8]), NOW))
        self.assertIn("months", short["reasons"])
        losing = consistency(monthly_returns(portfolio([1000, -900, -800, 500, -700, -600, 400, -500, -300, -200, 300, -100, -400, -300]), NOW))
        self.assertIn("positive_fraction", losing["reasons"])
        lucky = consistency(monthly_returns(portfolio([100] * 7 + [-50] * 2 + [100] * 3 + [200_000] + [100]), NOW))
        self.assertIn("best_month_share", lucky["reasons"])               # um único mês domina os últimos 12
        self.assertFalse(lucky["passed"])
        flat = consistency(monthly_returns(portfolio([-1000] * 14), NOW))
        self.assertIn("lookback_pnl", flat["reasons"])
        self.assertFalse(flat["passed"])

    def test_more_regular_trader_scores_higher(self):
        regular = consistency(monthly_returns(portfolio([1000] * 14), NOW))
        wild = consistency(monthly_returns(portfolio([5000, -2000, 4000, -1000, 5000, -2000, 4000, 1000, 3000, -500, 4000, 1000, 2000, 3000]), NOW))
        self.assertTrue(regular["passed"] and wild["passed"], (regular["reasons"], wild["reasons"]))
        self.assertGreater(regular["score"], wild["score"])

    def test_mean_pairwise_corr(self):
        a = {f"m{i}": float(i) for i in range(8)}
        b = {f"m{i}": float(2 * i) for i in range(8)}
        c = {f"m{i}": float(-i) for i in range(8)}
        self.assertAlmostEqual(mean_pairwise_corr({"a": a, "b": b}), 1.0)
        self.assertAlmostEqual(mean_pairwise_corr({"a": a, "c": c}), -1.0)
        self.assertIsNone(mean_pairwise_corr({"a": a, "b": {"m0": 1.0, "m1": 2.0}}))   # sobreposição < mínimo
        self.assertIsNone(mean_pairwise_corr({"a": a}))


class HedgeOverlapTests(unittest.TestCase):
    def cyc(self, d, t0, t1, pre=False):
        return {"dir": d, "t_open": t0, "t_close": t1, "pre": pre}

    def test_overlap_fraction_of_active_time(self):
        cycles = [self.cyc(1, 0, 100), self.cyc(-1, 50, 150)]
        self.assertAlmostEqual(opposite_overlap(cycles, 0, 200), 50 / 150)

    def test_same_direction_and_isolated_cycles_have_zero(self):
        self.assertEqual(opposite_overlap([self.cyc(1, 0, 100), self.cyc(1, 50, 150)], 0, 200), 0.0)
        self.assertEqual(opposite_overlap([self.cyc(1, 0, 100), self.cyc(-1, 100, 150)], 0, 200), 0.0)
        self.assertEqual(opposite_overlap([], 0, 200), 0.0)

    def test_open_and_pre_cycles_use_window_bounds(self):
        cycles = [self.cyc(1, None, 80, pre=True), self.cyc(-1, 40, None)]
        self.assertAlmostEqual(opposite_overlap(cycles, 0, 100), 40 / 100)


class CopiabilityTests(unittest.TestCase):
    def swing(self, n=6, hold=5 * H, coin="BTC", gap=24 * H):
        out = []
        for i in range(n):
            t = i * gap
            out += [fill(t, "B", 1, 0, coin), fill(t + hold, "A", 1, 1, coin, pnl=5)]
        return out

    def test_swing_passes_and_excludes_hip3_from_native(self):
        fills = self.swing() + [fill(5, "B", 1, 0, coin="xyz:NVDA"), fill(9, "B", 1, 7, coin="xyz:NVDA")]  # salto HIP-3
        self.assertEqual({f["coin"] for f in native_fills(fills)}, {"BTC"})
        r = copiability(fills, True)
        self.assertTrue(r["passed"], r["reasons"])
        self.assertEqual(r["closed_cycles"], 6)
        self.assertEqual(r["opposite_overlap"], 0.0)

    def test_rejections(self):
        self.assertFalse(copiability(self.swing(n=4), True)["passed"])                  # < 5 ciclos
        self.assertTrue(copiability(self.swing(n=5), True)["passed"])
        self.assertIn("hft", copiability(self.swing(hold=H // 2), True)["reasons"])      # hold < 60 min
        self.assertIn("hft", copiability(self.swing(), False)["reasons"])                # paginação incompleta
        self.assertFalse(copiability(self.swing(hold=15 * 24 * H, gap=20 * 24 * H), True)["swing_ok"])   # hold > 14 dias
        busy = self.swing() + [fill(1000 + i, "B", 0, 0, coin="ETH") for i in range(3100)]
        self.assertIn("hft", copiability(busy, True)["reasons"])                         # > 100 fills/dia

    def test_unexplained_jump_rejects(self):
        fills = self.swing()
        fills.insert(2, fill(24 * H - 1, "B", 1, 3))  # startPosition 3 sem fill que leve a 3
        self.assertGreater(startposition_jumps(native_fills(fills)), 0)
        self.assertIn("jumps", copiability(fills, True)["reasons"])

    def test_same_ms_fill_chain_is_not_a_jump(self):
        f = [fill(5000, "A", 0.5, 0), fill(5000, "A", 1.0, -0.5)]
        f[0]["tid"], f[1]["tid"] = 900, 100
        self.assertEqual(startposition_jumps(native_fills(f)), 0)

    def test_max_three_open_positions(self):
        self.assertTrue(copiability(self.swing(), True, open_positions=3)["passed"])
        r = copiability(self.swing(), True, open_positions=4)
        self.assertFalse(r["passed"])
        self.assertIn("positions", r["reasons"])

    def test_long_short_open_now_rejects(self):
        self.assertTrue(copiability(self.swing(), True, open_szi=[1.0, 2.0])["passed"])
        r = copiability(self.swing(), True, open_szi=[1.0, -2.0])
        self.assertFalse(r["passed"])
        self.assertIn("long_short_now", r["reasons"])

    def test_historic_hedge_overlap_rejects(self):
        # perna short em ETH aberta durante quase todo o tempo em que há long em BTC
        fills = self.swing(n=6, hold=10 * H, gap=24 * H)
        fills += [fill(0, "A", 1, 0, "ETH"), fill(6 * 24 * H, "B", 1, -1, "ETH", pnl=1)]
        r = copiability(fills, True)
        self.assertGreater(r["opposite_overlap"], 0.10)
        self.assertIn("hedge_overlap", r["reasons"])
        self.assertFalse(r["passed"])

    def test_control_pool_is_disjoint_from_principal(self):
        active = [{"address": a} for a in "abcd"]
        self.assertEqual([p["address"] for p in control_pool(active, {"b", "d"})], ["a", "c"])

    def test_pick_control_pairs_by_account_value_band(self):
        pool = [{"address": "tiny", "account_value": 40_000.0}, {"address": "low", "account_value": 50_000.0},
                {"address": "same", "account_value": 100_000.0}, {"address": "high", "account_value": 200_000.0},
                {"address": "huge", "account_value": 210_000.0}, {"address": "used", "account_value": 90_000.0}]
        got = pick_control(pool, 100_000.0, {"used"})
        self.assertEqual([p["address"] for p in got], ["low", "same", "high"])   # [0,5x, 2x], sem repetir

    def test_sha_is_order_independent(self):
        self.assertEqual(sha_of({"a": 1, "b": 2}), sha_of({"b": 2, "a": 1}))


if __name__ == "__main__":
    unittest.main()
