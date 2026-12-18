import unittest
from datetime import datetime, timedelta, timezone

from tools.p0_pumpswap.accumulation_harness import (
    _round_trip_return,
    classify_minutes,
    build,
    metrics,
    RollingQuoteFlow,
)
from tools.p0_pumpswap.harness import WSOL, normalize_events, orient_events
from tools.p0_pumpswap.risk_scenarios import Policy, replay, window_trades


def event(seconds, event_type, quote, *, user="u", pool="p", base_reserve=1_000_000_000, quote_reserve=100_000_000_000, slot=None):
    return {
        "signature": f"s{seconds}-{event_type}-{user}",
        "slot": slot if slot is not None else seconds,
        "received_utc": (datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=seconds)).isoformat(),
        "tx_err": False,
        "event_type": event_type,
        "user": user,
        "pool": pool,
        "quote_amount": quote,
        "base_amount": 1,
        "pool_base_reserves": base_reserve,
        "pool_quote_reserves": quote_reserve,
        "lp_fee_basis_points": 20,
        "protocol_fee_basis_points": 5,
    }


class AccumulationTests(unittest.TestCase):
    def test_missing_exit_keeps_entry_depth_and_is_not_evaded_by_portfolio(self):
        events = normalize_events([event(t, "buy", 100_000_000) for t in (0, 1)])
        result = metrics(events, [events[0]], 300, .1, 50, 10)
        row = result["trades"][0]
        self.assertEqual(row["status"], "missing_exit")
        self.assertEqual(row["entry_quote_reserve_raw"], events[1]["pool_quote_reserves"])
        payload = {"analysis_version": "orientation-units-v2", "classes": {"A0": result}}
        policy = Policy(900, 0)
        trades = window_trades(payload, "A0", policy)
        self.assertTrue(trades[0]["depth_ok"])
        self.assertEqual(trades[0]["return"], -1)
        self.assertEqual(replay(trades, policy)["pnl_brl"], -50)

    def test_rolling_flow_keeps_boundary_and_expires_buys_and_sells(self):
        flow = RollingQuoteFlow(120)
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for second, kind, amount in ((0, "buy", 10), (1, "sell", 3), (120, "buy", 2)):
            flow.add(start + timedelta(seconds=second), kind, amount)
        self.assertEqual((flow.buy_count, flow.sell_count, flow.buy_quote, flow.net_quote), (2, 1, 12, 9))
        flow.add(start + timedelta(seconds=121), "buy", 5)
        self.assertEqual((flow.buy_count, flow.sell_count, flow.buy_quote, flow.net_quote), (2, 1, 7, 4))
        flow.add(start + timedelta(seconds=122), "buy", 1)
        self.assertEqual((flow.buy_count, flow.sell_count, flow.buy_quote, flow.net_quote), (3, 0, 8, 8))
        with self.assertRaises(ValueError):
            flow.add(start, "buy", 1)

    def test_native_sell_fee_is_charged_on_output(self):
        entry = event(1, "buy", 100, base_reserve=1000, quote_reserve=1000)
        exit_event = event(2, "sell", 100, base_reserve=1000, quote_reserve=1000)
        for e in (entry, exit_event):
            e.update(native_event_type="sell", lp_fee_basis_points=95, protocol_fee_basis_points=5)
        base_out = 1000 * 100 / 1100 * .99
        quote_out = 1000 * base_out / (1000 + base_out) * .99
        value = _round_trip_return(entry, exit_event, 100, 50)
        assert value is not None
        self.assertAlmostEqual(value, quote_out / 100 - 1)

    def test_missing_orientation_metadata_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "metadados"):
            build([], None, WSOL, 300, 300, 120, 2, .05, 10, .1, 50, 10)

    def test_canonical_and_inverted_pools_produce_same_signal_and_zero_fee_return(self):
        direct = [event(t, "buy", 2_000_000_000, slot=t) for t in (0, 1, 31, 32, 43, 60)]
        for e in direct:
            e.update(lp_fee_basis_points=0, protocol_fee_basis_points=0)
        inverted = [{**e, "event_type": "sell", "base_amount": e["quote_amount"],
                     "quote_amount": e["base_amount"],
                     "pool_base_reserves": e["pool_quote_reserves"],
                     "pool_quote_reserves": e["pool_base_reserves"]} for e in direct]
        args = (WSOL, 10, 10, 120, 2, 0.05, 10, 0.1, 50, 10)
        a = build(direct, {"p": {"base_mint": "TOKEN", "quote_mint": WSOL}}, *args)
        b = build(inverted, {"p": {"base_mint": WSOL, "quote_mint": "TOKEN"}}, *args)
        self.assertEqual(a["events_total"], len(direct))
        for arm in ("B0", "B1", "A0", "FLOW"):
            self.assertEqual(a["classes"][arm]["signals"], b["classes"][arm]["signals"])
            self.assertEqual(a["classes"][arm]["net_return"], b["classes"][arm]["net_return"])
        trade = a["classes"]["A0"]["trades"][0]
        self.assertEqual(trade["status"], "priced")
        self.assertGreater(trade["entry_slot"], trade["signal_slot"])
        self.assertEqual(trade["quote_mint"], WSOL)

    def test_missing_entry_is_exported_not_disappeared(self):
        events = normalize_events([event(0, "buy", 100)])
        result = metrics(events, events, 10, 0.1, 50, 10)
        self.assertEqual(result["missing_forward"], 1)
        self.assertEqual(result["trades"][0]["status"], "missing_entry")
        self.assertIsNone(result["trades"][0]["net_return"])

    def test_last_known_exit_is_explicit(self):
        events = normalize_events([event(t, "buy", 100) for t in (0, 1, 2)])
        result = metrics(events, [events[0]], 10, 0.1, 50, 10)
        self.assertEqual(result["last_known_exit"], 1)
        self.assertEqual(result["trades"][0]["status"], "last_known")
        self.assertLess(result["trades"][0]["exit_time"], result["trades"][0]["target_exit_time"])

    def test_a0_requires_two_buys_and_no_sell(self):
        events = [
            event(1, "buy", 2_000_000_000),
            event(30, "buy", 2_000_000_000),
            event(40, "buy", 2_000_000_000, user="other"),
        ]
        classes = classify_minutes(
            events, {"u"}, "2026-01-01T00:00:00+00:00", 120, 2, 0, 0,
        )
        self.assertEqual([e["received_utc"] for e in classes["A0"]], [events[1]["received_utc"]])
        self.assertEqual(len(classes["B0"]), 3)

    def test_a0_rejects_after_sell(self):
        events = [
            event(1, "buy", 2_000_000_000),
            event(20, "sell", 1_000_000_000),
            event(30, "buy", 2_000_000_000),
        ]
        classes = classify_minutes(
            events, {"u"}, "2026-01-01T00:00:00+00:00", 120, 2, 0, 0,
        )
        self.assertEqual(classes["A0"], [])

    def test_flow_control_does_not_need_wallet_identity(self):
        events = [
            event(1, "buy", 2_000_000_000, user="a"),
            event(2, "buy", 2_000_000_000, user="b"),
        ]
        classes = classify_minutes(
            events, set(), "2026-01-01T00:00:00+00:00", 120, 2, 0, 0,
        )
        self.assertEqual(len(classes["FLOW"]), 2)
        self.assertEqual(classes["A0"], [])

    def test_round_trip_includes_fees_and_impact(self):
        entry = event(1, "buy", 100_000_000, base_reserve=1_000_000_000, quote_reserve=100_000_000_000)
        exit_event = event(2, "sell", 100_000_000, base_reserve=1_000_000_000, quote_reserve=110_000_000_000)
        net = _round_trip_return(entry, exit_event, 100_000_000, 50)
        assert net is not None
        self.assertLess(net, 0.10)


if __name__ == "__main__":
    unittest.main()
