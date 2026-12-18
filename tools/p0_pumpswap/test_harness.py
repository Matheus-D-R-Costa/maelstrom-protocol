import unittest
from datetime import datetime, timedelta, timezone

from tools.p0_pumpswap.harness import (
    build_pool_timeline,
    classify,
    dedupe_signals,
    evaluate,
    forward_spot_return,
    orient_events,
    return_stats,
    select_wallets,
)


BASE = datetime(2026, 1, 1, tzinfo=timezone.utc)


def at(seconds):
    return (BASE + timedelta(seconds=seconds)).isoformat()


def event(sec, typ, user="U1", pool="P1", base=1_000_000, quote=1_000, err=False, sig=None, slot=None):
    return {
        "signature": sig or f"s{sec}-{typ}-{user}-{pool}",
        "slot": sec if slot is None else slot,
        "received_utc": at(sec),
        "tx_err": err,
        "event_type": typ,
        "user": user,
        "pool": pool,
        "pool_base_reserves": base,
        "pool_quote_reserves": quote,
        "base_amount": 100,
        "quote_amount": 10,
        "user_quote_amount": 10,
    }


class SelectionTests(unittest.TestCase):
    def test_wallets_are_selected_from_warmup_buys_only(self):
        events = [
            event(1, "buy", "A"),
            event(2, "buy", "A"),
            event(3, "buy", "B"),
            event(5, "buy", "B"),
        ]
        selected = select_wallets(events, warmup_end=at(4), min_buys=2)
        self.assertIn("A", selected)
        self.assertNotIn("B", selected)

    def test_sell_and_failed_do_not_select(self):
        events = [event(1, "sell", "A"), event(2, "buy", "A"), event(3, "buy", "A", err=True)]
        self.assertEqual(select_wallets(events, warmup_end=at(4), min_buys=2), set())


class TimelineTests(unittest.TestCase):
    def test_timeline_is_ordered_and_filters_failed(self):
        events = [event(1, "buy", "A"), event(2, "sell", "A", err=True), event(3, "buy", "A")]
        timeline = build_pool_timeline(events)
        self.assertEqual([item["received_utc"] for item in timeline["P1"]], [at(1), at(3)])

    def test_forward_return_uses_next_entry_and_horizon(self):
        events = [
            event(0, "buy", base=1_000_000, quote=1_000),
            event(1, "buy", base=1_000_000, quote=1_100),
            event(11, "sell", base=1_000_000, quote=1_210),
        ]
        result = forward_spot_return(events, signal_index=0, horizon_seconds=10)
        self.assertIsNotNone(result)
        self.assertAlmostEqual(result["entry_price"], 0.0011)
        self.assertAlmostEqual(result["exit_price"], 0.00121)
        self.assertAlmostEqual(result["gross_return"], 0.1)

    def test_missing_forward_event_is_censored(self):
        events = [event(0, "buy"), event(1, "buy")]
        self.assertIsNone(forward_spot_return(events, signal_index=0, horizon_seconds=10))


class ClassificationTests(unittest.TestCase):
    def test_b0_b1_b1b_classification(self):
        events = [
            event(1, "buy", "A", "P1"),
            event(3, "buy", "A", "P1"),
            event(5, "buy", "B", "P1"),
            event(10, "buy", "A", "P1"),  # signal: selected and accumulation
            event(12, "buy", "B", "P1"),  # signal: not selected
        ]
        selected = select_wallets(events, warmup_end=at(6), min_buys=2)
        result = classify(
            events,
            selected,
            warmup_end=at(6),
            accumulation_window=10,
            min_prior_buys=1,
        )
        self.assertEqual([e["signature"] for e in result["B0"]], ["s10-buy-A-P1", "s12-buy-B-P1"])
        self.assertEqual([e["signature"] for e in result["B1"]], ["s10-buy-A-P1"])
        self.assertEqual([e["signature"] for e in result["B1b"]], ["s10-buy-A-P1"])


class RobustStatsTests(unittest.TestCase):
    def test_single_outlier_does_not_define_trimmed_mean(self):
        stats = return_stats([0.01, 0.02, 0.03, 10.0])
        self.assertAlmostEqual(stats["mean"], 2.515)
        self.assertAlmostEqual(stats["trimmed_mean_1pct"], (0.02 + 0.03) / 2)
        self.assertAlmostEqual(stats["mean_excluding_top_1pct"], (0.01 + 0.02 + 0.03) / 3)
        self.assertEqual(stats["main_driver"], "outlier")


class EvaluationTests(unittest.TestCase):
    def test_evaluate_reports_counts_and_missing(self):
        events = [
            event(1, "buy", "A", "P1", base=1_000_000, quote=1_000),
            event(3, "buy", "A", "P1", base=1_000_000, quote=1_100),
            event(13, "buy", "A", "P1", base=1_000_000, quote=1_210),
            event(24, "buy", "A", "P1", base=1_000_000, quote=1_300),
        ]
        selected = {"A"}
        result = evaluate(events, selected, warmup_seconds=1.5, horizon_seconds=10, fee_bps=0)
        metrics = result["classes"]["B0"]
        self.assertGreaterEqual(metrics["signals"], 1)
        self.assertEqual(metrics["matched"], 1)
        self.assertIn("median", metrics["net_return"])
        self.assertTrue(result["limitations"])



class CorrectionTests(unittest.TestCase):
    def test_both_orientations_have_identical_units_and_returns(self):
        wsol = "So11111111111111111111111111111111111111112"
        canonical = {"pool": "P", "event_type": "buy", "base_amount": 7,
                     "quote_amount": 11, "pool_base_reserves": 100,
                     "pool_quote_reserves": 200}
        inverted = {**canonical, "event_type": "sell", "base_amount": 11,
                    "quote_amount": 7, "pool_base_reserves": 200,
                    "pool_quote_reserves": 100}
        direct, _ = orient_events([canonical], {"P": {"base_mint": "TOKEN", "quote_mint": wsol}})
        flipped, _ = orient_events([inverted], {"P": {"base_mint": wsol, "quote_mint": "TOKEN"}})
        for field in ("event_type", "base_mint", "quote_mint", "base_amount", "quote_amount",
                      "pool_base_reserves", "pool_quote_reserves"):
            self.assertEqual(direct[0][field], flipped[0][field], field)
        self.assertEqual(direct[0]["quote_mint"], wsol)
        self.assertEqual(inverted["quote_amount"], 7)

    def test_fee_is_round_trip_once(self):
        events = [
            event(0, "buy", base=1_000_000, quote=1_000),
            event(1, "buy", base=1_000_000, quote=1_100),
            event(2, "buy", base=1_000_000, quote=1_100),
            event(12, "sell", base=1_000_000, quote=1_210),
        ]
        result = evaluate(events, set(), warmup_seconds=0, horizon_seconds=10, fee_bps=100)
        self.assertAlmostEqual(result["classes"]["B0"]["net_return"]["mean"], 0.09)

    def test_entry_must_cross_to_later_slot(self):
        events = [
            event(0, "buy", slot=10, base=1_000_000, quote=1_000),
            event(0, "buy", slot=10, base=1_000_000, quote=1_100),
            event(1, "buy", slot=11, base=1_000_000, quote=1_200),
            event(11, "sell", slot=21, base=1_000_000, quote=1_320),
        ]
        result = forward_spot_return(events, 0, horizon_seconds=10, min_slot_gap=1)
        self.assertIsNotNone(result)
        self.assertEqual(result["entry_time"], at(1))
        self.assertAlmostEqual(result["entry_price"], 0.0012)

    def test_dedupe_keeps_one_signal_per_pool_window(self):
        signals = [
            event(0, "buy", pool="P1"),
            event(2, "buy", pool="P1"),
            event(3, "buy", pool="P2"),
            event(20, "buy", pool="P1"),
        ]
        self.assertEqual([e["slot"] for e in dedupe_signals(signals, 10)], [0, 3, 20])

    def test_orientation_flips_base_wsol_pool(self):
        events = [
            {"signature": "s", "slot": 1, "received_utc": at(1), "tx_err": False,
             "event_type": "buy", "pool": "P", "user": "U",
             "pool_base_reserves": 100, "pool_quote_reserves": 200},
        ]
        metadata = {"P": {"base_mint": "So11111111111111111111111111111111111111112", "quote_mint": "TOKEN"}}
        oriented, stats = orient_events(events, metadata)
        self.assertEqual(oriented[0]["event_type"], "sell")
        self.assertEqual(oriented[0]["pool_base_reserves"], 200)
        self.assertEqual(oriented[0]["pool_quote_reserves"], 100)
        self.assertEqual(stats["oriented"], 1)


if __name__ == "__main__":
    unittest.main()
