import base64
import struct
import unittest

from tools.p0_pumpswap.vault_check import (
    decode_pool_account,
    select_single_event_signatures,
    vault_balances_from_transaction,
)
from tools.p0_pumpswap.probe import b58encode

POOL_DISCRIMINATOR = bytes([241, 154, 109, 4, 17, 177, 109, 188])


def pub(byte):
    return bytes([byte]) * 32


def pool_data():
    data = bytearray(301)
    data[0:8] = POOL_DISCRIMINATOR
    data[8] = 255
    struct.pack_into("<H", data, 9, 0)
    data[11:43] = pub(1)
    data[43:75] = pub(2)
    data[75:107] = pub(3)
    data[107:139] = pub(4)
    data[139:171] = pub(5)
    data[171:203] = pub(6)
    struct.pack_into("<Q", data, 203, 1234)
    data[211:243] = pub(7)
    return bytes(data)


class PoolDecodeTests(unittest.TestCase):
    def test_decodes_vault_addresses(self):
        pool = decode_pool_account(base64.b64encode(pool_data()).decode())
        self.assertEqual(pool["base_mint"], b58encode(pub(2)))
        self.assertEqual(pool["quote_mint"], b58encode(pub(3)))
        self.assertEqual(pool["pool_base_token_account"], b58encode(pub(5)))
        self.assertEqual(pool["pool_quote_token_account"], b58encode(pub(6)))
        self.assertEqual(pool["lp_supply"], 1234)

    def test_rejects_wrong_discriminator(self):
        data = bytearray(pool_data())
        data[0] = 0
        self.assertIsNone(decode_pool_account(base64.b64encode(data).decode()))


class VaultBalanceTests(unittest.TestCase):
    def test_maps_vault_balances_by_account_index(self):
        tx = {
            "transaction": {"message": {"accountKeys": ["a", "b", "vault-base", "vault-quote"]}},
            "meta": {
                "loadedAddresses": {"writable": [], "readonly": []},
                "preTokenBalances": [
                    {"accountIndex": 2, "uiTokenAmount": {"amount": "1000"}},
                    {"accountIndex": 3, "uiTokenAmount": {"amount": "2000"}},
                ],
            },
        }
        balances = vault_balances_from_transaction(tx, "vault-base", "vault-quote")
        self.assertEqual(balances, {"base": 1000, "quote": 2000})

    def test_missing_vault_balance_is_none(self):
        tx = {
            "transaction": {"message": {"accountKeys": ["vault-base"]}},
            "meta": {"loadedAddresses": {}, "preTokenBalances": []},
        }
        self.assertEqual(vault_balances_from_transaction(tx, "vault-base", "vault-quote"), {"base": None, "quote": None})


class SelectionTests(unittest.TestCase):
    def test_selects_requested_event_types(self):
        events = [
            {"signature": "w", "event_type": "withdraw", "tx_err": False, "pool": "P1"},
            {"signature": "b", "event_type": "buy", "tx_err": False, "pool": "P2"},
        ]
        selected = select_single_event_signatures(events, limit=2, event_types={"withdraw"})
        self.assertEqual([item["signature"] for item in selected], ["w"])

    def test_selects_only_single_event_successes(self):
        events = [
            {"signature": "one", "event_type": "buy", "tx_err": False, "pool": "P1"},
            {"signature": "two", "event_type": "buy", "tx_err": False, "pool": "P1"},
            {"signature": "three", "event_type": "sell", "tx_err": False, "pool": "P2"},
            {"signature": "failed", "event_type": "buy", "tx_err": True, "pool": "P3"},
        ]
        selected = select_single_event_signatures(events, limit=5)
        self.assertEqual([item["signature"] for item in selected], ["one", "three"])


if __name__ == "__main__":
    unittest.main()
