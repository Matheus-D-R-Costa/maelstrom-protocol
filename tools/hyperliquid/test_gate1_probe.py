import unittest
from unittest import mock

from tools.hyperliquid.gate1_probe import (
    ProbeClient,
    _fetch_candles,
    account_metrics,
    classify_account,
    estimate_hold_minutes,
    evaluate_verdict,
    fetch_user_history,
    select_accounts,
)


def fill(t, side, sz, start, coin="BTC", tid=None, closed_pnl="0", fee="0", px="100"):
    return {
        "coin": coin, "side": side, "sz": str(sz), "startPosition": str(start),
        "time": t, "tid": tid if tid is not None else int(t), "closedPnl": str(closed_pnl),
        "fee": str(fee), "px": px,
    }


class SelectionTests(unittest.TestCase):
    def test_stratified_selection_is_seeded_and_skips_inactive(self):
        rows = []
        for i in range(60):
            pnl = (i % 3 - 1) * 100
            rows.append({"ethAddress": f"0x{i:040x}", "accountValue": "2000",
                         "windowPerformances": [["month", {"pnl": str(pnl), "vlm": "100", "roi": "0.1"}]]})
        rows.append({"ethAddress": "0xsmall", "accountValue": "10",
                     "windowPerformances": [["month", {"pnl": "10", "vlm": "100", "roi": "1"}]]})
        rows.append({"ethAddress": "0xinactive", "accountValue": "5000",
                     "windowPerformances": [["month", {"pnl": "10", "vlm": "0", "roi": "0"}]]})
        first = select_accounts(rows, 12, 7)
        second = select_accounts(rows, 12, 7)
        self.assertEqual(first, second)
        self.assertEqual(len(first), 12)
        self.assertNotIn("0xsmall", {r["ethAddress"] for r in first})
        self.assertNotIn("0xinactive", {r["ethAddress"] for r in first})
        self.assertEqual({r["bucket"] for r in first}, {"positive", "neutral", "negative"})


class FillMetricsTests(unittest.TestCase):
    def test_hold_uses_position_lots_fifo(self):
        fills = [
            fill(0, "B", 1, 0, "BTC"),
            fill(60 * 60 * 1000, "A", 1, 1, "BTC"),
            fill(0, "B", 2, 0, "ETH"),
            fill(30 * 60 * 1000, "A", 2, 2, "ETH"),
        ]
        self.assertEqual(estimate_hold_minutes(fills), 30)

    def test_flags_known_unknown_and_unfilled_accounts(self):
        clean = classify_account({"fills": [], "complete_30d": True, "hit_2000": False,
                                  "error": None, "fills_per_day": 0, "median_hold_minutes": None,
                                  "median_order_notional": 0, "martingale": False,
                                  "hedger_funding_proxy": False})
        self.assertFalse(clean["clean_30d"])
        self.assertFalse(clean["passed"])
        hft = classify_account({"fills": [], "complete_30d": True, "hit_2000": False,
                                "error": None, "fills_per_day": 201, "median_hold_minutes": 60,
                                "median_order_notional": 100, "martingale": False,
                                "hedger_funding_proxy": False})
        self.assertTrue(hft["hft"])


class HistoryPaginationTests(unittest.TestCase):
    def test_account_metrics_requires_observed_span(self):
        base = [fill(0, "B", 1, 0, tid=1), fill(1000, "A", 1, 1, tid=2)]
        short = account_metrics(base, True, 1, False, None)
        self.assertFalse(short["clean_30d"])
        long = account_metrics(
            [fill(0, "B", 1, 0, tid=1), fill(29 * 86400 * 1000, "A", 1, 1, tid=2)],
            True, 1, False, None,
        )
        self.assertTrue(long["clean_30d"])

    def test_candle_pagination_walks_backwards(self):
        class Client:
            def __init__(self):
                self.calls = 0
            def info(self, payload, label):
                self.calls += 1
                end = payload["req"]["endTime"]
                if self.calls == 1:
                    return [{"t": end - i * 300_000} for i in range(5000)], None
                start = payload["req"]["startTime"]
                return [{"t": start + i * 300_000} for i in range(100)], None
        client = Client()
        result = _fetch_candles(client, "BTC", "5m", 0, 30 * 86400 * 1000, max_pages=2)
        self.assertEqual(result["pages"], 2)
        self.assertTrue(result["covers_30d"])


    def test_three_pages_stop_when_under_cap(self):
        class Client:
            def __init__(self):
                self.n = 0
            def info(self, payload, label):
                self.n += 1
                size = 2000 if self.n < 3 else 500
                start = payload["startTime"]
                return [fill(start + i, "B", 1, i, tid=start + i) for i in range(size)], None
        history = fetch_user_history(Client(), "0xabc", 0, 10**13, max_pages=3)
        self.assertEqual(history["pages"], 3)
        self.assertFalse(history["incomplete"])
        self.assertEqual(history["fills_count"], 4500)

    def test_three_full_pages_mark_incomplete(self):
        class Client:
            def info(self, payload, label):
                start = payload["startTime"]
                return [fill(start + i, "B", 1, i, tid=start + i) for i in range(2000)], None
        history = fetch_user_history(Client(), "0xabc", 0, 10**13, max_pages=3)
        self.assertTrue(history["incomplete"])
        self.assertFalse(history["complete_30d"])

    def test_error_is_not_a_clean_history(self):
        class Client:
            def info(self, payload, label):
                return None, "HTTP 429"
        history = fetch_user_history(Client(), "0xabc", 0, 10**13, max_pages=3)
        self.assertFalse(history["complete_30d"])
        self.assertFalse(history["incomplete"])


class VerdictTests(unittest.TestCase):
    def test_gate1_boundaries(self):
        self.assertEqual(evaluate_verdict(30, 10, True, 50), "PASSAR")
        self.assertEqual(evaluate_verdict(29, 10, True, 50), "PARAR")
        self.assertEqual(evaluate_verdict(30, 9, True, 50), "PARAR")
        self.assertEqual(evaluate_verdict(30, 10, False, 50), "INCONCLUSIVO")
        self.assertEqual(evaluate_verdict(30, 10, True, 49), "INCONCLUSIVO")

    def test_probe_client_respects_custom_weight_budget(self):
        sess = mock.MagicMock()
        resp = mock.MagicMock(status_code=200)
        resp.json.return_value = {}
        sess.post.return_value = resp
        client = ProbeClient(sess, max_info_calls=10, max_weight_per_minute=140, min_pause=0.0)
        slept = []
        t = [100.0]

        def fake_mono():
            return t[0]

        def fake_sleep(s):
            slept.append(s)
            t[0] += s

        with mock.patch("tools.hyperliquid.gate1_probe.time.monotonic", side_effect=fake_mono), \
             mock.patch("tools.hyperliquid.gate1_probe.time.sleep", side_effect=fake_sleep):
            client.info({"type": "portfolio", "user": "0x1"}, "p1")  # peso 20; used=20, 20+120 <= 140
            client.info({"type": "portfolio", "user": "0x2"}, "p2")  # used=20 -> ok; depois used=40 > 20
            client.info({"type": "portfolio", "user": "0x3"}, "p3")  # precisa aguardar janela de 60s
        self.assertTrue(any(s >= 59.0 for s in slept))


if __name__ == "__main__":
    unittest.main()
