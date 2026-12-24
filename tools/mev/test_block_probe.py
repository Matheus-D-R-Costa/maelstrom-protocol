"""Testes unitários para tools/mev/block_probe.py (zero rede)."""
from __future__ import annotations

import unittest

from tools.mev import block_probe as bp


def _pad_addr(addr: str) -> str:
    return "0x" + addr.lower().replace("0x", "").zfill(64)


def _pad_int256(v: int) -> str:
    if v < 0:
        v = (1 << 256) + v
    return f"{v:064x}"


def _v3_swap_log(pool: str, block: int, log_idx: int, tx: str, amount0: int, tick: int) -> dict:
    data = "0x" + _pad_int256(amount0) + _pad_int256(-amount0) + _pad_int256(1) + _pad_int256(1) + _pad_int256(tick)
    return {
        "address": pool,
        "blockNumber": hex(block),
        "logIndex": hex(log_idx),
        "transactionHash": tx,
        "topics": [bp.TOPIC_SWAP_V3, _pad_addr("0x" + "1" * 40), _pad_addr("0x" + "2" * 40)],
        "data": data,
    }


def _v4_swap_log(mgr: str, pool_id: str, block: int, log_idx: int, tx: str, amount0: int, tick: int) -> dict:
    data = (
        "0x"
        + _pad_int256(amount0)
        + _pad_int256(-amount0)
        + _pad_int256(1)
        + _pad_int256(1)
        + _pad_int256(tick)
        + _pad_int256(3000)
    )
    return {
        "address": mgr,
        "blockNumber": hex(block),
        "logIndex": hex(log_idx),
        "transactionHash": tx,
        "topics": [bp.TOPIC_SWAP_V4, pool_id, _pad_addr("0x" + "1" * 40)],
        "data": data,
    }


def _transfer_log(token: str, src: str, dst: str, val: int) -> dict:
    return {
        "address": token,
        "topics": [bp.TOPIC_TRANSFER, _pad_addr(src), _pad_addr(dst)],
        "data": "0x" + _pad_int256(val),
    }


class TestBlockProbe(unittest.TestCase):
    def test_v4_distinct_pool_ids_on_singleton_manager(self):
        mgr = "0x" + "a" * 40
        l1 = _v4_swap_log(mgr, "0x" + "1" * 64, 100, 0, "0xtx1", 100, 10)
        l2 = _v4_swap_log(mgr, "0x" + "2" * 64, 100, 1, "0xtx1", -100, 20)
        single, multi = bp.split_single_and_multipool_txs(bp.group_swaps_by_tx([l1, l2]))
        self.assertEqual(single, [])
        self.assertEqual(multi, ["0xtx1"])

    def test_classify_cyclic_arb_positive_net_same_token(self):
        bot = "0x" + "b" * 40
        eoa = "0x" + "e" * 40
        pool1, pool2 = "0x" + "1" * 40, "0x" + "2" * 40
        usdc, weth = "0x" + "c" * 40, "0x" + "d" * 40
        rcpt = {
            "transactionHash": "0xarb",
            "blockNumber": hex(100),
            "transactionIndex": hex(2),
            "from": eoa,
            "to": bot,
            "status": "0x1",
            "gasUsed": hex(200_000),
            "effectiveGasPrice": hex(1_000_000_000),
            "logs": [
                _transfer_log(usdc, bot, pool1, 1000),
                _v3_swap_log(pool1, 100, 1, "0xarb", 1000, 10),
                _transfer_log(weth, pool1, pool2, 50),
                _v3_swap_log(pool2, 100, 3, "0xarb", -50, 10),
                _transfer_log(usdc, pool2, bot, 1025),
            ],
        }
        out = bp.classify_multipool_receipt(rcpt)
        self.assertEqual(out["kind"], "cyclic_arb")
        self.assertEqual(out["profit_tokens"][usdc], "25")

    def test_native_eth_deposit_multihop_user_swap_not_false_arb(self):
        router = "0x" + "r" * 40
        user = "0x" + "u" * 40
        pool1, pool2 = "0x" + "1" * 40, "0x" + "2" * 40
        weth, usdc, meme = "0x" + "d" * 40, "0x" + "c" * 40, "0x" + "f" * 40
        rcpt = {
            "transactionHash": "0xuser",
            "blockNumber": hex(100),
            "transactionIndex": hex(5),
            "from": user,
            "to": router,
            "status": "0x1",
            "gasUsed": hex(180_000),
            "effectiveGasPrice": hex(1_000_000_000),
            "logs": [
                {"address": weth, "topics": [bp.TOPIC_WETH_DEPOSIT, _pad_addr(router)], "data": "0x" + _pad_int256(100)},
                _transfer_log(weth, router, pool1, 100),
                _v3_swap_log(pool1, 100, 2, "0xuser", 100, 10),
                _transfer_log(usdc, pool1, pool2, 300),
                _v3_swap_log(pool2, 100, 4, "0xuser", 300, 10),
                _transfer_log(meme, pool2, user, 9999),
            ],
        }
        out = bp.classify_multipool_receipt(rcpt)
        self.assertEqual(out["kind"], "user_routed_swap")

    def test_erc721_transfer_with_empty_0x_data_does_not_crash(self):
        self.assertEqual(bp._hex_int("0x"), 0)
        nft = "0x" + "9" * 40
        bot = "0x" + "b" * 40
        pool1, pool2 = "0x" + "1" * 40, "0x" + "2" * 40
        usdc = "0x" + "c" * 40
        rcpt = {
            "transactionHash": "0xnft",
            "blockNumber": hex(100),
            "transactionIndex": hex(1),
            "from": bot,
            "to": bot,
            "status": "0x1",
            "gasUsed": hex(100_000),
            "effectiveGasPrice": hex(1_000_000_000),
            "logs": [
                {"address": nft, "topics": [bp.TOPIC_TRANSFER, _pad_addr(pool1), _pad_addr(bot), _pad_int256(42)], "data": "0x"},
                _transfer_log(usdc, bot, pool1, 500),
                _v3_swap_log(pool1, 100, 1, "0xnft", 500, 10),
                _v3_swap_log(pool2, 100, 2, "0xnft", -500, 10),
                _transfer_log(usdc, pool2, bot, 520),
            ],
        }
        out = bp.classify_multipool_receipt(rcpt)
        self.assertEqual(out["kind"], "cyclic_arb")
        self.assertEqual(out["profit_tokens"][usdc], "20")

    def test_v4_native_input_and_withdrawal_not_false_arb_or_double_counted(self):
        bot = "0x" + "b" * 40
        mgr = "0x" + "a" * 40
        pool2 = "0x" + "2" * 40
        wmon = "0x" + "3" * 40
        usdc = "0x" + "c" * 40
        rcpt = {
            "transactionHash": "0xv4nat",
            "blockNumber": hex(100),
            "transactionIndex": hex(1),
            "from": bot,
            "to": bot,
            "status": "0x1",
            "gasUsed": hex(100_000),
            "effectiveGasPrice": hex(1_000_000_000),
            "logs": [
                _v4_swap_log(mgr, "0x" + "1" * 64, 100, 0, "0xv4nat", 100, 10),
                _transfer_log(usdc, mgr, bot, 50),
                _transfer_log(usdc, bot, pool2, 50),
                _v3_swap_log(pool2, 100, 3, "0xv4nat", -50, 10),
                _transfer_log(wmon, pool2, bot, 100),
                {"address": wmon, "topics": [bp.TOPIC_WETH_WITHDRAWAL, _pad_addr(bot)], "data": "0x" + _pad_int256(100)},
            ],
        }
        out = bp.classify_multipool_receipt(rcpt)
        self.assertEqual(out["kind"], "native_v4_unverified")

    def test_post_shock_reversal_lag_calculation(self):
        p = "0x" + "1" * 40
        logs = [
            _v3_swap_log(p, 100, 0, "0x1", 10, 1000),
            _v3_swap_log(p, 101, 0, "0x2", 500, 1035),   # choque +35 ticks (dir +1)
            _v3_swap_log(p, 104, 0, "0x3", -400, 1010),  # reversão 3 blocos depois (dir -1)
        ]
        res = bp.compute_post_shock_reversal_lags(logs, shock_ticks=20)
        self.assertEqual(res["reversed"], 1)
        self.assertEqual(res["median_lag_blocks"], 3)
        self.assertEqual(res["same_block_share"], 0.0)

    def test_summarize_verdict_pass_and_stop_on_gas_war(self):
        pool1, pool2 = "0x" + "1" * 40, "0x" + "2" * 40
        usdc, weth = "0x" + "c" * 40, "0x" + "d" * 40
        bots = [f"0x{str(i) * 40}" for i in range(1, 5)]

        def make_arb(i: int, gas_gwei: int, tx_idx: int) -> dict:
            bot = bots[i % len(bots)]
            return {
                "transactionHash": f"0xarb{i}",
                "blockNumber": hex(1000 + i),
                "transactionIndex": hex(tx_idx),
                "from": bot,
                "to": bot,
                "status": "0x1",
                "gasUsed": hex(150_000),
                "effectiveGasPrice": hex(gas_gwei * 10**9),
                "logs": [
                    _transfer_log(usdc, bot, pool1, 1000),
                    _v3_swap_log(pool1, 1000 + i, 1, f"0xarb{i}", 1000, 10),
                    _transfer_log(weth, pool1, pool2, 50),
                    _v3_swap_log(pool2, 1000 + i, 2, f"0xarb{i}", -50, 10),
                    _transfer_log(usdc, pool2, bot, 1010),
                ],
            }

        ctrls = [{"effectiveGasPrice": hex(1 * 10**9)} for _ in range(10)]
        arbs_ok = [make_arb(i, gas_gwei=2, tx_idx=3) for i in range(12)]
        s_ok = bp.summarize_chain_probe("Ink", 57073, 1.0, 1000, [], arbs_ok, ctrls, 5000, [], 12)
        self.assertEqual(s_ok["verdict"], "PASSAR")

        arbs_pga = [make_arb(i, gas_gwei=10, tx_idx=0) for i in range(12)]
        s_stop = bp.summarize_chain_probe("Ink", 57073, 1.0, 1000, [], arbs_pga, ctrls, 5000, [], 12)
        self.assertEqual(s_stop["verdict"], "PARAR")


if __name__ == "__main__":
    unittest.main()
