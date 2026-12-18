import base64
import gzip
import json
import struct
import tempfile
import unittest
from pathlib import Path

from tools.p0_pumpswap.adapter import (
    decode_create_pool,
    decode_deposit,
    decode_withdraw,
    reconstruct,
)
from tools.p0_pumpswap.probe import b58encode


def pub(byte):
    return bytes([byte]) * 32


def deposit_body():
    body = bytearray(248)
    struct.pack_into("<q", body, 0, 1_700_000_000)
    struct.pack_into("<Q", body, 8, 10)       # lp out
    struct.pack_into("<Q", body, 16, 100)
    struct.pack_into("<Q", body, 24, 200)
    struct.pack_into("<Q", body, 32, 1_000)
    struct.pack_into("<Q", body, 40, 2_000)
    struct.pack_into("<Q", body, 48, 3_000)
    struct.pack_into("<Q", body, 56, 4_000)
    struct.pack_into("<Q", body, 64, 50)
    struct.pack_into("<Q", body, 72, 60)
    struct.pack_into("<Q", body, 80, 70)
    body[88:120] = pub(1)
    body[120:152] = pub(2)
    body[152:184] = pub(3)
    body[184:216] = pub(4)
    body[216:248] = pub(5)
    return bytes(body)


def withdraw_body():
    body = bytearray(248)
    struct.pack_into("<q", body, 0, 1_700_000_000)
    struct.pack_into("<Q", body, 8, 10)
    struct.pack_into("<Q", body, 16, 1)
    struct.pack_into("<Q", body, 24, 2)
    struct.pack_into("<Q", body, 32, 1_000)
    struct.pack_into("<Q", body, 40, 2_000)
    struct.pack_into("<Q", body, 48, 3_000)
    struct.pack_into("<Q", body, 56, 4_000)
    struct.pack_into("<Q", body, 64, 50)
    struct.pack_into("<Q", body, 72, 60)
    struct.pack_into("<Q", body, 80, 70)
    body[88:120] = pub(1)
    body[120:152] = pub(2)
    body[152:184] = pub(3)
    body[184:216] = pub(4)
    body[216:248] = pub(5)
    return bytes(body)


def create_body():
    body = bytearray(325)
    struct.pack_into("<q", body, 0, 1_700_000_000)
    struct.pack_into("<H", body, 8, 7)
    body[10:42] = pub(9)
    body[42:74] = pub(10)
    body[74:106] = pub(11)
    body[106] = 6
    body[107] = 9
    struct.pack_into("<Q", body, 108, 100)
    struct.pack_into("<Q", body, 116, 200)
    struct.pack_into("<Q", body, 124, 300)
    struct.pack_into("<Q", body, 132, 400)
    struct.pack_into("<Q", body, 140, 1)
    struct.pack_into("<Q", body, 148, 2)
    struct.pack_into("<Q", body, 156, 3)
    body[164] = 1
    body[165:197] = pub(12)
    body[197:229] = pub(13)
    body[229:261] = pub(14)
    body[261:293] = pub(15)
    body[293:325] = pub(16)
    return bytes(body)


DISCRIMINATORS = {
    "DepositEvent": bytes([120, 248, 61, 83, 31, 142, 107, 144]),
    "WithdrawEvent": bytes([22, 9, 133, 26, 160, 44, 71, 192]),
    "CreatePoolEvent": bytes([177, 49, 12, 210, 160, 118, 167, 116]),
}


class EventLayoutTests(unittest.TestCase):
    def test_deposit_layout(self):
        event = decode_deposit(deposit_body())
        self.assertEqual(event["event_type"], "deposit")
        self.assertEqual(event["lp_amount"], 10)
        self.assertEqual(event["base_amount"], 50)
        self.assertEqual(event["quote_amount"], 60)
        self.assertEqual(event["pool_base_reserves"], 3_000)
        self.assertEqual(event["pool_quote_reserves"], 4_000)
        self.assertEqual(event["pool"], b58encode(pub(1)))

    def test_withdraw_layout(self):
        event = decode_withdraw(withdraw_body())
        self.assertEqual(event["event_type"], "withdraw")
        self.assertEqual(event["base_amount"], 50)
        self.assertEqual(event["quote_amount"], 60)

    def test_create_pool_layout(self):
        event = decode_create_pool(create_body())
        self.assertEqual(event["event_type"], "create_pool")
        self.assertEqual(event["index"], 7)
        self.assertEqual(event["base_mint_decimals"], 6)
        self.assertEqual(event["quote_mint_decimals"], 9)
        self.assertEqual(event["pool_base_reserves"], 300)
        self.assertEqual(event["pool_quote_reserves"], 400)


class ReconstructionTests(unittest.TestCase):
    def test_reconstructs_pool_and_wallet_flows(self):
        events = [
            {
                "signature": "s1", "slot": 1, "received_utc": "t1", "tx_err": False,
                "event_type": "buy", "base_amount": 10, "quote_amount": 20,
                "pool_base_reserves": 1_000, "pool_quote_reserves": 2_000,
                "pool": "P", "user": "U",
            },
            {
                "signature": "s2", "slot": 2, "received_utc": "t2", "tx_err": False,
                "event_type": "sell", "base_amount": 4, "quote_amount": 9,
                "pool_base_reserves": 990, "pool_quote_reserves": 2_020,
                "pool": "P", "user": "U",
            },
        ]
        result = reconstruct(events)
        self.assertEqual(result["pools"]["P"]["base_reserves"], 990)
        self.assertEqual(result["pools"]["P"]["quote_reserves"], 2_020)
        self.assertEqual(result["wallets"]["U:P"]["base_bought"], 10)
        self.assertEqual(result["wallets"]["U:P"]["base_sold"], 4)
        self.assertEqual(result["pools"]["P"]["direction_checks"], 1)
        self.assertEqual(result["pools"]["P"]["direction_mismatches"], 0)

    def test_reconstructs_raw_deposit_record(self):
        raw = base64.b64encode(DISCRIMINATORS["DepositEvent"] + deposit_body()).decode()
        record = {
            "signature": "s1", "slot": 1, "received_utc": "t1", "tx_err": False,
            "event_type": "DepositEvent", "raw_program_data_b64": raw,
        }
        result = reconstruct([record])
        self.assertEqual(result["decoded_by_type"]["deposit"], 1)
        pool = next(iter(result["pools"]))
        self.assertEqual(result["pools"][pool]["base_reserves"], 3_000)


if __name__ == "__main__":
    unittest.main()
