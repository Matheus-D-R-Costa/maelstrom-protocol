import base64
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests

from tools.p0_pumpswap.partial_audit import merge_metadata, validate_pool, paired_summary, complete_metadata, reusable_analysis, CONFIG
from tools.p0_pumpswap.probe import PROGRAM_ID
from tools.p0_pumpswap.vault_check import POOL_DISCRIMINATOR


class PartialAuditTests(unittest.TestCase):
    def test_reuse_requires_full_config_including_outlier_limit(self):
        hashes = {"harness.py": "h", "accumulation_harness.py": "a"}
        payload = {"source_sha256": "s", "metadata_sha256": "m", "horizon_seconds": 300,
                   "audit_config": dict(CONFIG), "code_sha256": hashes}
        self.assertTrue(reusable_analysis(payload, "s", "m", 300, hashes))
        changed = {**payload, "audit_config": {**CONFIG, "max_abs_return": 50}}
        self.assertFalse(reusable_analysis(changed, "s", "m", 300, hashes))
        self.assertFalse(reusable_analysis(payload, "changed-source", "m", 300, hashes))

    def test_fetch_stops_on_error_and_cache_prevents_new_requests(self):
        session = MagicMock()
        session.post.side_effect = requests.HTTPError("429")
        with tempfile.TemporaryDirectory() as tmp, \
             patch("tools.p0_pumpswap.partial_audit.requests.Session") as factory:
            factory.return_value.__enter__.return_value = session
            out = Path(tmp)
            result = complete_metadata(out, {}, {str(i) for i in range(101)}, True)
            self.assertEqual(result["rpc_calls"], 1)
            self.assertIn("429", result["network_stop"])
            self.assertEqual(len(result["unqueried_after_stop"]), 101)
            self.assertEqual(complete_metadata(out, {}, set(), True), result)
            self.assertEqual(session.post.call_count, 1)

    def test_authorized_request_budget_is_checked_before_network(self):
        with tempfile.TemporaryDirectory() as tmp, \
             patch("tools.p0_pumpswap.partial_audit.requests.Session") as session:
            with self.assertRaisesRegex(ValueError, "49"):
                complete_metadata(Path(tmp), {}, {str(i) for i in range(4901)}, True)
            session.assert_not_called()

    def test_metadata_conflicts_are_not_silently_overwritten(self):
        existing = {"p": {"base_mint": "A", "quote_mint": "B"}}
        merge_metadata(existing, "p", {"base_mint": "A", "quote_mint": "B"}, "cache")
        with self.assertRaisesRegex(ValueError, "conflito"):
            merge_metadata(existing, "p", {"base_mint": "B", "quote_mint": "A"}, "rpc")

    def test_rpc_pool_requires_owner_and_context_slot(self):
        encoded = base64.b64encode(POOL_DISCRIMINATOR + bytes(236)).decode()
        account = {"owner": PROGRAM_ID, "executable": False, "data": [encoded, "base64"]}
        parsed = validate_pool(account, 123)
        self.assertEqual(parsed["source_slot"], 123)
        self.assertEqual(parsed["owner"], PROGRAM_ID)
        with self.assertRaises(ValueError):
            validate_pool({**account, "owner": "wrong"}, 123)
        with self.assertRaises(ValueError):
            validate_pool(account, None)

    def test_paired_summary_uses_windows_not_trades(self):
        rows = [{"A0": .1, "B0": .2}, {"A0": .3, "B0": .1}, {"A0": -.1, "B0": .1}]
        result = paired_summary(rows, "A0", "B0")
        self.assertEqual(result["windows"], 3)
        self.assertEqual(result["wins"], 1)
        self.assertAlmostEqual(result["median_delta"], -.1)
        self.assertEqual(len(result["leave_one_out_mean_deltas"]), 3)


if __name__ == "__main__":
    unittest.main()
