import unittest

from tools.hyperliquid.gate2_backtest import (
    CANDLE_MS,
    build_market,
    buy_and_hold,
    evaluate_gate2,
    future_signals,
    extra_pre_cycles,
    max_drawdown,
    perp_fills,
    position_cycles,
    run_portfolio,
    selection_stats,
    simulate_trade,
)

H = 3_600_000
START = 0
SPLIT = 15 * 24 * H
END = SPLIT + 10 * H


def fill(t, side, sz, start, px=100.0, coin="BTC", pnl=0.0, fee=0.0):
    return {"coin": coin, "side": side, "sz": str(sz), "startPosition": str(start), "time": t, "tid": t,
            "closedPnl": str(pnl), "fee": str(fee), "px": str(px)}


def flat_market(price=100.0, n=40, start=SPLIT - 2 * CANDLE_MS, rate=0.0):
    candles = [{"t": start + i * CANDLE_MS, "o": price, "h": price, "l": price, "c": price} for i in range(n)]
    funding = [{"time": start + i * H, "fundingRate": rate} for i in range(1, n // 4 + 1)]
    return build_market(candles, funding)


def sig(d=1, t_e=SPLIT + CANDLE_MS, px=100.0, t_close=SPLIT + 3 * CANDLE_MS, px_close=100.0, trader="a", coin="BTC"):
    return {"trader": trader, "coin": coin, "dir": d, "t_e": t_e, "px_e": px, "t_close": t_close, "px_close": px_close}


class SameMillisecondTests(unittest.TestCase):
    def batch(self):
        # Mesma ordem de 3 fills no mesmo ms; a API entrega encadeado, mas o tid é pseudo-aleatório
        # e o fill com startPosition == 0 tem o MAIOR tid.
        f = [fill(5000, "A", 0.03378, 0, px=100), fill(5000, "A", 1.02291, -0.03378, px=100),
             fill(5000, "A", 0.5, -1.05669, px=100)]
        for fl, tid in zip(f, (900, 500, 100)):
            fl["tid"] = tid
        return f

    def test_api_order_preserved_and_cycle_is_not_pre(self):
        self.assertEqual([x["startPosition"] for x in perp_fills(self.batch())], ["0", "-0.03378", "-1.05669"])
        close = fill(9000, "B", 1.55669, -1.55669, px=90, pnl=15.0)
        cycles = position_cycles(self.batch() + [close])
        self.assertEqual(len(cycles), 1)
        self.assertFalse(cycles[0]["pre"])
        self.assertEqual((cycles[0]["dir"], cycles[0]["px_open"], cycles[0]["t_open"]), (-1, 100.0, 5000))
        self.assertEqual(extra_pre_cycles(cycles), 0)

    def test_chain_repairs_shuffled_input_and_ambiguity_keeps_input_order(self):
        shuffled = [self.batch()[2], self.batch()[0], self.batch()[1]]
        self.assertEqual([x["startPosition"] for x in perp_fills(shuffled)], ["0", "-0.03378", "-1.05669"])
        a, b = fill(7, "B", 1, 0), fill(7, "B", 1, 0)  # ambíguo: dois heads
        self.assertEqual(perp_fills([a, b]), [a, b])

    def test_extra_pre_cycles_counts_only_beyond_one_per_coin(self):
        cyc = [{"coin": "BTC", "pre": True}, {"coin": "BTC", "pre": True}, {"coin": "ETH", "pre": True}]
        self.assertEqual(extra_pre_cycles(cyc), 1)


class CycleTests(unittest.TestCase):
    def test_spot_and_outcome_markets_are_not_perps(self):
        self.assertEqual(position_cycles([fill(1, "B", 1, 0, coin="#123"), fill(2, "B", 1, 0, coin="@5")]), [])

    def test_cycles_open_close_flip_and_preexisting(self):
        fills = [fill(1, "A", 1, 2, px=90),            # fecha posição pré-existente (long 2 -> 1)
                 fill(2, "A", 1, 1),                   # fecha de vez
                 fill(3, "B", 1, 0, px=100),           # abre long
                 fill(4, "A", 2, 1, px=110, pnl=10),   # vira: fecha long e abre short
                 fill(5, "B", 1, -1, px=105, pnl=5)]   # fecha short
        c = position_cycles(fills)
        self.assertEqual(len(c), 3)
        self.assertTrue(c[0]["pre"])
        self.assertEqual((c[1]["dir"], c[1]["t_open"], c[1]["t_close"], c[1]["pnl_net"]), (1, 3, 4, 10.0))
        self.assertEqual((c[2]["dir"], c[2]["px_open"], c[2]["px_close"]), (-1, 110.0, 105.0))

    def test_future_signals_ignore_old_and_preexisting_positions(self):
        fills = [fill(SPLIT - 10, "B", 1, 0), fill(SPLIT + 5, "A", 1, 1),          # aberta antes do split
                 fill(SPLIT + 10, "B", 1, 0, px=50), fill(SPLIT + 20, "A", 1, 1, px=60)]
        s = future_signals("x", fills, SPLIT, END)
        self.assertEqual(len(s), 1)
        self.assertEqual((s[0]["t_e"], s[0]["px_e"], s[0]["px_close"]), (SPLIT + 10, 50.0, 60.0))

    def test_open_position_at_end_has_no_close(self):
        s = future_signals("x", [fill(SPLIT + 10, "B", 1, 0)], SPLIT, END)
        self.assertIsNone(s[0]["t_close"])


class SelectionTests(unittest.TestCase):
    def test_selection_ignores_fills_after_split(self):
        base = []
        for i in range(6):  # 6 ciclos de 2h, lucrativos, 1 por dia
            t = i * 24 * H
            base += [fill(t, "B", 1, 0), fill(t + 2 * H, "A", 1, 1, pnl=10, fee=0.1)]
        future = [fill(SPLIT + 1, "B", 1, 0), fill(SPLIT + 2, "A", 1, 1, pnl=-9999)]
        a, b = selection_stats(base, SPLIT, START), selection_stats(base + future, SPLIT, START)
        self.assertEqual(a, b)
        self.assertTrue(a["passed_filters"] and a["rank_eligible"])
        self.assertAlmostEqual(a["net_pnl"], 6 * 9.9)

    def test_hft_and_short_hold_rejected(self):
        fills = []
        for i in range(10):
            fills += [fill(i * H, "B", 1, 0), fill(i * H + 60_000, "A", 1, 1, pnl=1)]
        s = selection_stats(fills, SPLIT, START)
        self.assertTrue(s["hft"] and not s["passed_filters"])

    def test_max_drawdown(self):
        self.assertEqual(max_drawdown([1, 3, 2, 0, 4, 1]), 3)


class SimTests(unittest.TestCase):
    def run_one(self, s, mk, scen="base", ex="mirror", lev=1.0, stop=0.10):
        return simulate_trade(s, mk, scenario=scen, exit_mode=ex, leverage=lev, stop_pct=stop, end_ms=END)

    def test_flat_price_costs_are_39_bps_round_trip(self):
        tr = self.run_one(sig(), flat_market())
        notional = 20.0
        # 15 bps de atraso por lado + 4,5 bps de taxa por lado = 39 bps
        self.assertAlmostEqual(tr["pnl"], -notional * 0.0039, delta=2e-3)
        tr2 = self.run_one(sig(d=-1), flat_market())
        self.assertAlmostEqual(tr2["pnl"], -notional * 0.0039, delta=2e-3)

    def test_leverage_2x_doubles_notional(self):
        a, b = self.run_one(sig(), flat_market()), self.run_one(sig(), flat_market(), lev=2.0)
        self.assertAlmostEqual(b["pnl"], 2 * a["pnl"], places=6)
        self.assertEqual(b["margin"], 20.0)

    def test_funding_long_pays_short_receives(self):
        mk = flat_market(rate=0.0001)
        free_long = self.run_one(sig(t_close=SPLIT + 2 * H), mk)
        free_short = self.run_one(sig(d=-1, t_close=SPLIT + 2 * H), mk)
        self.assertLess(free_long["funding"], 0)
        self.assertGreater(free_short["funding"], 0)
        self.assertAlmostEqual(free_long["funding"], -free_short["funding"], places=9)

    def test_stop_loss_triggers_and_pessimistic_is_worse(self):
        start = SPLIT - 2 * CANDLE_MS
        candles = [{"t": start + i * CANDLE_MS, "o": 100, "h": 100, "l": 100, "c": 100} for i in range(40)]
        candles[6] = {"t": candles[6]["t"], "o": 100, "h": 100, "l": 85, "c": 90}
        mk = build_market(candles, [])
        s = sig(t_close=SPLIT + 20 * CANDLE_MS)
        base, pess = self.run_one(s, mk), self.run_one(s, mk, scen="pess")
        self.assertEqual(base["reason"], "stop")
        self.assertLess(base["pnl"], -1.9)
        self.assertLess(pess["pnl"], base["pnl"])
        nostop = self.run_one(s, mk, stop=None)
        self.assertNotEqual(nostop["reason"], "stop")

    def test_gap_through_stop_uses_open_and_2x_gap_liquidates(self):
        start = SPLIT - 2 * CANDLE_MS
        candles = [{"t": start + i * CANDLE_MS, "o": 100, "h": 100, "l": 100, "c": 100} for i in range(40)]
        candles[6] = {"t": candles[6]["t"], "o": 40, "h": 40, "l": 40, "c": 40}  # gap -60%
        mk = build_market(candles, [])
        s = sig(t_close=SPLIT + 20 * CANDLE_MS)
        self.assertFalse(self.run_one(s, mk)["liquidated"])
        liq = self.run_one(s, mk, lev=2.0)
        self.assertTrue(liq["liquidated"])
        self.assertEqual(liq["pnl"], -20.0)

    def test_fixed_exit_and_no_data(self):
        mk = flat_market()
        tr = self.run_one(sig(t_close=None, px_close=None), mk, ex="4h")
        self.assertEqual(tr["reason"], "fixed")
        self.assertIsNone(self.run_one(sig(t_e=SPLIT + 10_000 * CANDLE_MS), mk))


class PortfolioTests(unittest.TestCase):
    def test_max_four_positions_and_chronology(self):
        mk = {"BTC": flat_market()}
        sigs = [sig(t_e=SPLIT + CANDLE_MS + i, t_close=SPLIT + 8 * CANDLE_MS, trader=f"t{i}") for i in range(6)]
        r = run_portfolio(sigs, mk, scenario="base", exit_mode="mirror", leverage=1.0, start_ms=SPLIT, end_ms=END)
        self.assertEqual(r["trades"], 4)
        self.assertEqual(r["skipped"]["max_positions"], 2)

    def test_slot_reused_after_close_and_missing_coin_skipped(self):
        mk = {"BTC": flat_market()}
        sigs = [sig(t_e=SPLIT + CANDLE_MS, t_close=SPLIT + 2 * CANDLE_MS), sig(t_e=SPLIT + 3 * CANDLE_MS),
                sig(coin="XXX")]
        r = run_portfolio(sigs, mk, scenario="base", exit_mode="mirror", leverage=1.0, start_ms=SPLIT, end_ms=END)
        self.assertEqual((r["trades"], r["skipped"]["no_data"]), (2, 1))
        self.assertAlmostEqual(r["net_usd"], sum(t["pnl"] for t in r["trades_list"]))
        self.assertGreaterEqual(r["max_dd_usd"], 0)

    def test_buy_and_hold_flat_costs(self):
        mk = {"BTC": flat_market(n=80)}
        r = buy_and_hold("BTC", mk, scenario="base", start_ms=SPLIT, end_ms=END)
        self.assertAlmostEqual(r["net_usd"], -100 * 0.0039, delta=0.01)

    def test_verdict_inconclusive_with_few_trades(self):
        cell = {k: {"net_usd": 1.0, "trades": 3} for k in ("top5", "top10", "pool")}
        cell.update({"random5": {"median_net_usd": 0.0}, "random10": {"median_net_usd": 0.0},
                     "bh": {"BTC": {"net_usd": 0.0}, "ETH": {"net_usd": 0.0}}})
        self.assertEqual(evaluate_gate2({"base|1x|mirror": cell, "pess|1x|mirror": cell})["verdict"], "INCONCLUSIVO")


if __name__ == "__main__":
    unittest.main()
