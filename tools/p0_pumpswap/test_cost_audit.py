import unittest

from tools.p0_pumpswap.cost_audit import summarize_samples


def document(*rows):
    return {"enrichment": {"samples": list(rows)}}


def row(sig, fee, err=None):
    return {"signature": sig, "fee": fee, "err": err, "program_instruction_count": 1}


class CostTests(unittest.TestCase):
    def test_unknown_execution_status_is_not_success(self):
        sample = row("a", 5000)
        del sample["err"]
        result = summarize_samples([document(sample)])
        self.assertEqual(result["excluded_rows"], 1)
        self.assertEqual(result["successful_transactions"]["transactions"], 0)

    def test_success_failure_and_missing_are_not_conflated(self):
        result = summarize_samples([document(row("a", 5000), row("b", 10000),
                                             row("c", 7000, {"err": "failed"}), row("d", None))])
        self.assertEqual(result["successful_transactions"]["median_lamports"], 7500)
        self.assertEqual(result["failed_transactions"]["median_lamports"], 7000)
        self.assertEqual(result["unavailable_rows"], 1)

    def test_deduplicates_and_rejects_conflicting_signatures(self):
        result = summarize_samples([document(row("a", 5000)), document(row("a", 5000))])
        self.assertEqual(result["successful_transactions"]["transactions"], 1)
        with self.assertRaises(ValueError):
            summarize_samples([document(row("a", 5000), row("a", 6000))])

    def test_zero_fee_is_observed_but_negative_or_fractional_fee_is_invalid(self):
        self.assertEqual(summarize_samples([document(row("a", 0))])["successful_transactions"]["median_lamports"], 0)
        for fee in (-1, 2.5, True):
            with self.assertRaises(ValueError):
                summarize_samples([document(row("a", fee))])


if __name__ == "__main__":
    unittest.main()
