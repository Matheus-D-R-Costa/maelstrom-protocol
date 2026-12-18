import unittest

from tools.p0_pumpswap.accumulation_campaign import technical_gate


def telemetry(**kwargs):
    return {"gap_measurement": "subscription_interval_complement_v2", "connected_segments": 1,
            "gap_fraction": 0.0, "max_gap_seconds": 0.0, "max_delivery_silence_seconds": 1,
            "event_output": {"records": 100, "truncated": False, "error": None}, **kwargs}


class GateTests(unittest.TestCase):
    def test_accepts_clean_window(self):
        ok, _ = technical_gate(telemetry(connected_segments=2, gap_fraction=0.01, max_gap_seconds=3))
        self.assertTrue(ok)

    def test_accepts_zero_gap(self):
        ok, _ = technical_gate(telemetry())
        self.assertTrue(ok)

    def test_rejects_gap_fraction(self):
        ok, _ = technical_gate(telemetry(gap_fraction=0.06, max_gap_seconds=3))
        self.assertFalse(ok)

    def test_rejects_long_gap(self):
        ok, _ = technical_gate(telemetry(gap_fraction=0.01, max_gap_seconds=16))
        self.assertFalse(ok)

    def test_rejects_legacy_metrics(self):
        self.assertFalse(technical_gate({"connected_segments": 1, "gap_fraction": 0, "max_gap_seconds": 0})[0])

    def test_rejects_silence_and_nonfinite_or_missing_metrics(self):
        for change in ({"max_delivery_silence_seconds": 16}, {"gap_fraction": float("nan")},
                       {"max_gap_seconds": None}, {"gap_fraction": -1}):
            self.assertFalse(technical_gate(telemetry(**change))[0])

    def test_rejects_incomplete_event_file(self):
        for output in ({"records": 0}, {"records": 1, "truncated": True}, {"records": 1, "error": "disk full"}):
            self.assertFalse(technical_gate(telemetry(event_output=output))[0])


if __name__ == "__main__":
    unittest.main()
