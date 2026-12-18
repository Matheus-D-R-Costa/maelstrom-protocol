import unittest

from tools.hyperliquid.shadow_select import control_pool, load_cache, copiability, native_fills, sha_of, stage1, startposition_jumps

H = 3_600_000


def fill(t, side, sz, start, coin="BTC", px=100.0, pnl=0.0):
    return {"coin": coin, "side": side, "sz": str(sz), "startPosition": str(start), "time": t, "tid": t,
            "closedPnl": str(pnl), "fee": "0", "px": str(px)}


def lb(addr, value, pnl_all, roi, vlm_all, pnl_m, vlm_m):
    return {"ethAddress": addr, "accountValue": str(value), "windowPerformances": [
        ["month", {"pnl": str(pnl_m), "roi": "0.1", "vlm": str(vlm_m)}],
        ["allTime", {"pnl": str(pnl_all), "roi": str(roi), "vlm": str(vlm_all)}]]}


class Stage1Tests(unittest.TestCase):
    def test_two_axis_filter_and_rank_by_alltime_pnl(self):
        rows = [lb("a", 50_000, 100_000, 1.0, 1_000_000, 500, 100_000),     # ok, pnl/vol 0.1
                lb("b", 50_000, 300_000, 1.0, 10_000_000, 500, 100_000),    # ok, maior PnL absoluto, pnl/vol 0.03
                lb("leviathan", 6_000_000, 900_000, 1.0, 1e8, 500, 1e7),   # > US$ 5M
                lb("lowpnl49k", 50_000, 49_000, 1.0, 1e6, 500, 1e5),       # allTime < 50k
                lb("dormant", 50_000, 100_000, 1.0, 1e6, 500, 20_000),      # giro 0,4 < 0,5
                lb("edge", 50_000, 100_000, 1.0, 1e6, 500, 25_000),         # giro 0,5 exato: entra
                lb("small", 20_000, 100_000, 1.0, 1e6, 500, 1e5),            # tamanho
                lb("lowpnl", 50_000, 10_000, 1.0, 1e6, 500, 1e5),           # allTime < 25k
                lb("neg_roi", 50_000, 100_000, -0.1, 1e6, 500, 1e5),
                lb("huge_roi", 50_000, 100_000, 50, 1e6, 500, 1e5),         # ROI distorcido
                lb("abandoned", 50_000, 100_000, 1.0, 1e6, 500, 0),         # sem volume no mês
                lb("hft", 50_000, 100_000, 1.0, 1e6, 500, 5_000_000),       # turnover 100x
                lb("month_loss", 50_000, 100_000, 1.0, 1e6, -5, 1e5)]
        perf, active = stage1(rows)
        self.assertEqual([p["address"] for p in perf], ["b", "a", "edge"])
        self.assertNotIn("dormant", [p["address"] for p in active])
        self.assertNotIn("leviathan", [p["address"] for p in active])  # faixa de tamanho vale para os dois grupos
        self.assertIn("lowpnl49k", [p["address"] for p in active])     # PnL mínimo só restringe o Principal
        self.assertIn("month_loss", [p["address"] for p in active])
        self.assertNotIn("hft", [p["address"] for p in active])


class CopiabilityTests(unittest.TestCase):
    def swing(self, n=4, hold=5 * H, coin="BTC", gap=24 * H):
        out = []
        for i in range(n):
            t = i * gap
            out += [fill(t, "B", 1, 0, coin), fill(t + hold, "A", 1, 1, coin, pnl=5)]
        return out

    def test_swing_passes_and_excludes_hip3_from_native(self):
        fills = self.swing() + [fill(5, "B", 1, 0, coin="xyz:NVDA"), fill(9, "B", 1, 7, coin="xyz:NVDA")]  # salto HIP-3
        self.assertEqual({f["coin"] for f in native_fills(fills)}, {"BTC"})
        r = copiability(fills, True)
        self.assertTrue(r["passed"], r["reasons"])
        self.assertEqual(r["closed_cycles"], 4)

    def test_rejections(self):
        self.assertFalse(copiability(self.swing(n=2), True)["passed"])                 # < 3 ciclos
        self.assertIn("hft", copiability(self.swing(hold=H // 2), True)["reasons"])     # hold < 60 min
        self.assertIn("hft", copiability(self.swing(), False)["reasons"])               # paginação incompleta
        self.assertFalse(copiability(self.swing(hold=15 * 24 * H, gap=20 * 24 * H), True)["swing_ok"])   # hold > 14 dias
        busy = self.swing() + [fill(1000 + i, "B", 0, 0, coin="ETH") for i in range(3100)]
        self.assertIn("hft", copiability(busy, True)["reasons"])                        # > 100 fills/dia

    def test_unexplained_jump_rejects(self):
        fills = self.swing()
        fills.insert(2, fill(24 * H - 1, "B", 1, 3))  # startPosition 3 sem fill que leve a 3
        self.assertGreater(startposition_jumps(native_fills(fills)), 0)
        self.assertIn("jumps", copiability(fills, True)["reasons"])

    def test_same_ms_fill_chain_is_not_a_jump(self):
        f = [fill(5000, "A", 0.5, 0), fill(5000, "A", 1.0, -0.5)]
        f[0]["tid"], f[1]["tid"] = 900, 100
        self.assertEqual(startposition_jumps(native_fills(f)), 0)

    def test_too_many_open_positions_rejected(self):
        self.assertTrue(copiability(self.swing(), True, open_positions=10)["passed"])
        r = copiability(self.swing(), True, open_positions=11)
        self.assertFalse(r["passed"])
        self.assertIn("positions", r["reasons"])

    def test_load_cache_reads_fills_and_complete_flag(self):
        import gzip, json, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            with gzip.open(Path(d) / "fills-30d.json.gz", "wt") as fh:
                json.dump({"0xa": [{"time": 1}], "0xb": []}, fh)
            (Path(d) / "candidates.json").write_text(json.dumps(
                {"candidates": [{"address": "0xa", "complete": True}], "control_tried": [{"address": "0xb", "complete": False}]}))
            cache = load_cache([Path(d), Path(d) / "inexistente"])
        self.assertEqual((cache["0xa"]["complete"], cache["0xb"]["complete"]), (True, False))

    def test_control_pool_is_disjoint_from_principal(self):
        active = [{"address": a} for a in "abcd"]
        self.assertEqual([p["address"] for p in control_pool(active, {"b", "d"})], ["a", "c"])

    def test_sha_is_order_independent(self):
        self.assertEqual(sha_of({"a": 1, "b": 2}), sha_of({"b": 2, "a": 1}))


if __name__ == "__main__":
    unittest.main()
