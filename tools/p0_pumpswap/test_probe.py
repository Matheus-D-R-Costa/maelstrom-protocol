import base64
import gzip
import json
import struct
import tempfile
import unittest
from pathlib import Path

from tools.p0_pumpswap.probe import (
    account_keys,
    choose_evenly,
    b58encode,
    compare_order,
    compare_signatures,
    EVENT_DISCRIMINATORS,
    GzipJsonlSink,
    decode_pump_event_base64,
    event_record,
    find_invoked_program_signature_sequence,
    find_invoked_program_signatures,
    find_program_signatures,
    log_invokes_program,
    pump_program_data_logs,
    summarize_transaction,
)

PROGRAM = "pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA"


def instruction(program_index, data="abc", accounts=None, stack_height=1):
    return {
        "accounts": accounts or [0],
        "data": data,
        "programIdIndex": program_index,
        "stackHeight": stack_height,
    }


def transaction(signature="sig-1", err=None, inner=None, loaded_writable=None, loaded_readonly=None):
    return {
        "slot": 100,
        "blockTime": 1_700_000_000,
        "transaction": {
            "signatures": [signature],
            "message": {
                "accountKeys": ["signer", "system", PROGRAM],
                "instructions": [instruction(2)],
            },
        },
        "meta": {
            "err": err,
            "fee": 5000,
            "computeUnitsConsumed": 1000,
            "innerInstructions": inner or [],
            "loadedAddresses": {
                "writable": loaded_writable or [],
                "readonly": loaded_readonly or [],
            },
            "preBalances": [1, 2, 3],
            "postBalances": [1, 1, 3],
            "preTokenBalances": [],
            "postTokenBalances": [],
        },
    }


class AccountKeysTests(unittest.TestCase):
    def test_appends_loaded_addresses_in_index_order(self):
        tx = transaction(
            loaded_writable=["loaded-w"],
            loaded_readonly=["loaded-r"],
        )
        self.assertEqual(
            account_keys(tx),
            ["signer", "system", PROGRAM, "loaded-w", "loaded-r"],
        )

    def test_plain_get_transaction_shape_is_supported(self):
        tx = transaction()
        self.assertEqual(account_keys(tx), ["signer", "system", PROGRAM])


class ProgramSignatureTests(unittest.TestCase):
    def test_detects_top_level_program(self):
        block = {"transactions": [transaction("sig-top")]}
        self.assertEqual(find_program_signatures(block, PROGRAM), {"sig-top"})

    def test_detects_inner_program_through_alt(self):
        tx = transaction("sig-inner")
        tx["transaction"]["message"]["instructions"] = []
        tx["transaction"]["message"]["accountKeys"] = ["signer", "system"]
        tx["meta"]["loadedAddresses"]["writable"] = [PROGRAM]
        tx["meta"]["innerInstructions"] = [
            {"index": 0, "instructions": [instruction(2)]}
        ]
        block = {"transactions": [tx]}
        self.assertEqual(find_program_signatures(block, PROGRAM), {"sig-inner"})

    def test_ignores_transactions_without_program(self):
        tx = transaction("sig-other")
        tx["transaction"]["message"]["instructions"] = [instruction(1)]
        block = {"transactions": [tx]}
        self.assertEqual(find_program_signatures(block, PROGRAM), set())

    def test_failed_transaction_is_still_found(self):
        tx = transaction("sig-failed", err={"InstructionError": [0, "Custom"]})
        block = {"transactions": [tx]}
        self.assertEqual(find_program_signatures(block, PROGRAM), {"sig-failed"})

    def test_uses_first_signature_as_transaction_id(self):
        tx = transaction("first-signature")
        tx["transaction"]["signatures"].append("ephemeral-signature")
        block = {"transactions": [tx]}
        self.assertEqual(find_program_signatures(block, PROGRAM), {"first-signature"})


class ProgramDataContextTests(unittest.TestCase):
    def test_attributes_data_to_innermost_program(self):
        logs = [
            "Program outer invoke [1]",
            f"Program {PROGRAM} invoke [2]",
            "Program data: pump-event",
            f"Program {PROGRAM} success",
            "Program other invoke [2]",
            "Program data: other-event",
            "Program other success",
            "Program outer success",
        ]
        self.assertEqual(pump_program_data_logs(logs, PROGRAM), ["pump-event"])

    def test_pump_outer_does_not_own_inner_program_data(self):
        logs = [
            f"Program {PROGRAM} invoke [1]",
            "Program other invoke [2]",
            "Program data: other-event",
            "Program other success",
            "Program data: pump-event",
            f"Program {PROGRAM} success",
        ]
        self.assertEqual(pump_program_data_logs(logs, PROGRAM), ["pump-event"])


class LogInvocationTests(unittest.TestCase):
    def test_detects_top_level_and_inner_invocation(self):
        logs = [
            "Program ComputeBudget111111111111111111111111111111 invoke [1]",
            f"Program {PROGRAM} invoke [2]",
            f"Program {PROGRAM} success",
        ]
        self.assertTrue(log_invokes_program(logs, PROGRAM))

    def test_mention_without_invocation_is_not_an_event(self):
        logs = [
            "Program term9YPb9mzAsABaqN71A4xdbxHmpBNZavpBiQKZzN3 invoke [1]",
            "Program log: no pump invocation",
            "Program term9YPb9mzAsABaqN71A4xdbxHmpBNZavpBiQKZzN3 success",
        ]
        self.assertFalse(log_invokes_program(logs, PROGRAM))


class InvokedCoverageTests(unittest.TestCase):
    def test_program_in_message_but_skipped_after_error_is_not_counted(self):
        tx = transaction("sig-skipped", err={"InstructionError": [0, "Custom"]})
        tx["meta"]["logMessages"] = ["Program HRVSTrUkphaK1FDfE9znQKj1kDTHcnhwArcfHUsEkmff invoke [1]"]
        block = {"transactions": [tx]}
        self.assertEqual(find_invoked_program_signatures(block, PROGRAM), set())

    def test_program_actually_logged_is_counted(self):
        tx = transaction("sig-invoked")
        tx["meta"]["logMessages"] = [f"Program {PROGRAM} invoke [1]"]
        block = {"transactions": [tx]}
        self.assertEqual(find_invoked_program_signatures(block, PROGRAM), {"sig-invoked"})
        self.assertEqual(find_invoked_program_signature_sequence(block, PROGRAM), ["sig-invoked"])


class PumpEventDecodeTests(unittest.TestCase):
    @staticmethod
    def body_buy(base_amount=10, quote_amount=20):
        body = bytearray(384)
        struct.pack_into("<q", body, 0, 1_700_000_000)
        struct.pack_into("<Q", body, 8, base_amount)
        struct.pack_into("<Q", body, 16, 999)
        struct.pack_into("<Q", body, 40, 1_000_000)
        struct.pack_into("<Q", body, 48, 2_000_000)
        struct.pack_into("<Q", body, 56, quote_amount)
        body[112:144] = bytes([1]) * 32
        body[144:176] = bytes([2]) * 32
        body[176:208] = bytes([3]) * 32
        body[208:240] = bytes([4]) * 32
        return bytes(body)

    def test_decodes_buy_event(self):
        data = bytes([103, 244, 82, 31, 44, 245, 119, 119]) + self.body_buy()
        event = decode_pump_event_base64(base64.b64encode(data).decode())
        self.assertIsNotNone(event)
        self.assertEqual(event["event_type"], "buy")
        self.assertEqual(event["timestamp"], 1_700_000_000)
        self.assertEqual(event["base_amount"], 10)
        self.assertEqual(event["quote_amount"], 20)
        self.assertEqual(event["pool_base_reserves"], 1_000_000)
        self.assertEqual(event["pool_quote_reserves"], 2_000_000)
        self.assertEqual(event["pool"], b58encode(bytes([1]) * 32))
        self.assertEqual(event["user"], b58encode(bytes([2]) * 32))

    def test_rejects_unknown_discriminator(self):
        data = bytes([0] * 8) + self.body_buy()
        self.assertIsNone(decode_pump_event_base64(base64.b64encode(data).decode()))

    def test_rejects_short_buy_event(self):
        data = bytes([103, 244, 82, 31, 44, 245, 119, 119]) + bytes(100)
        self.assertIsNone(decode_pump_event_base64(base64.b64encode(data).decode()))

    def test_base58_zero_key(self):
        self.assertEqual(b58encode(bytes(32)), "1" * 32)


class EventSinkTests(unittest.TestCase):
    def test_event_record_keeps_context_and_event_fields(self):
        record = event_record(
            {"event_type": "buy", "base_amount": 10, "pool": "p", "user": "u"},
            signature="sig", slot=7, received_utc="now", err=False,
        )
        self.assertEqual(record["signature"], "sig")
        self.assertEqual(record["slot"], 7)
        self.assertEqual(record["event_type"], "buy")
        self.assertEqual(record["base_amount"], 10)

    def test_gzip_sink_writes_jsonl_and_respects_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl.gz"
            sink = GzipJsonlSink(path, max_records=2)
            sink.write({"n": 1})
            sink.write({"n": 2})
            sink.write({"n": 3})
            sink.close()
            with gzip.open(path, "rt", encoding="utf-8") as fh:
                rows = [json.loads(line) for line in fh]
            self.assertEqual(rows, [{"n": 1}, {"n": 2}])
            self.assertEqual(sink.records, 2)
            self.assertTrue(sink.truncated)
            self.assertGreater(path.stat().st_size, 0)


class EventCatalogTests(unittest.TestCase):
    def test_official_event_catalog_contains_buy_and_sell(self):
        self.assertEqual(EVENT_DISCRIMINATORS[bytes([103, 244, 82, 31, 44, 245, 119, 119])], "BuyEvent")
        self.assertEqual(EVENT_DISCRIMINATORS[bytes([62, 47, 55, 10, 165, 3, 220, 42])], "SellEvent")
        self.assertIn("DepositEvent", EVENT_DISCRIMINATORS.values())


class CoverageTests(unittest.TestCase):
    def test_missing_and_extra_are_reported(self):
        coverage = compare_signatures({"a", "b", "c"}, {"b", "c", "d"})
        self.assertEqual(coverage["missing"], ["a"])
        self.assertEqual(coverage["extra"], ["d"])
        self.assertEqual(coverage["matched"], 2)

    def test_even_sample_keeps_edges(self):
        values = list("abcdefghij")
        self.assertEqual(choose_evenly(values, 3), ["a", "e", "j"])
        self.assertEqual(choose_evenly(values, 1), ["e"])
        self.assertEqual(choose_evenly(values, 0), [])

    def test_order_mismatch_counts_inversions(self):
        result = compare_order(["a", "b", "c"], ["c", "b", "a"])
        self.assertFalse(result["exact"])
        self.assertEqual(result["common"], 3)
        self.assertEqual(result["inversions"], 3)
        self.assertEqual(result["first_mismatch_index"], 0)
        self.assertEqual(compare_order(["a", "b"], ["a", "b"])["inversions"], 0)


class SummaryTests(unittest.TestCase):
    def test_summary_exposes_alt_and_program_counts(self):
        tx = transaction("sig-1")
        tx["meta"]["loadedAddresses"]["readonly"] = [PROGRAM]
        summary = summarize_transaction(tx, PROGRAM)
        self.assertEqual(summary["signature"], "sig-1")
        self.assertEqual(summary["program_instruction_count"], 1)
        self.assertEqual(summary["loaded_readonly_count"], 1)
        self.assertEqual(summary["account_key_count"], 4)
        self.assertEqual(summary["err"], None)
        self.assertEqual(summary["fee"], 5000)
        self.assertEqual(summary["compute_units_consumed"], 1000)

    def test_summary_accepts_null_meta(self):
        tx = transaction("sig-null")
        tx["meta"] = None
        summary = summarize_transaction(tx, PROGRAM)
        self.assertEqual(summary["signature"], "sig-null")
        self.assertIsNone(summary["err"])
        self.assertEqual(summary["program_instruction_count"], 1)


if __name__ == "__main__":
    unittest.main()
