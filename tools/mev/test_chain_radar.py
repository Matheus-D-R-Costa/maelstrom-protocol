"""Testes unitários para tools/mev/chain_radar.py (zero rede)."""
from __future__ import annotations

import unittest

from tools.mev import chain_radar as cr


class TestChainRadar(unittest.TestCase):
    def test_is_evm_chain_filters_non_evm_and_missing_chain_id(self):
        self.assertTrue(cr.is_evm_chain({"name": "Sonic", "chainId": 146}))
        self.assertTrue(cr.is_evm_chain({"name": "HyperEVM", "chainId": "999"}))
        self.assertFalse(cr.is_evm_chain({"name": "Solana", "chainId": None}))
        self.assertFalse(cr.is_evm_chain({"name": "Sui", "chainId": ""}))
        self.assertFalse(cr.is_evm_chain({"name": "Hyperliquid L1", "chainId": 999}))
        self.assertTrue(cr.is_evm_chain({"name": "X Layer", "chainId": None}))

    def test_alias_resolution_joins_defillama_endpoints(self):
        canonical = {"robinhood chain": "Robinhood Chain", "x layer": "X Layer", "bsc": "BSC"}
        overview = {
            "protocols": [
                {"name": "Uni", "chains": ["robinhood", "xlayer"], "total24h": 5_000_000,
                 "breakdown24h": {"robinhood": {"v3": 3_000_000}, "xlayer": {"v3": 2_000_000}}},
            ]
        }
        vols, skipped = cr.extract_dex_volumes_by_chain(overview, canonical)
        self.assertEqual(skipped, 0)
        self.assertAlmostEqual(vols["Robinhood Chain"]["Uni"], 3_000_000.0)
        self.assertAlmostEqual(vols["X Layer"]["Uni"], 2_000_000.0)
        lending, _ = cr.extract_protocol_stats_by_chain(
            [{"name": "Venus", "category": "Lending", "chainTvls": {"Binance": 100_000_000}}],
            canonical,
        )
        self.assertAlmostEqual(lending["BSC"][0]["tvl"], 100_000_000.0)

    def test_extract_dex_volumes_uses_breakdown_and_avoids_multichain_double_count(self):
        canonical = {"sonic": "Sonic", "berachain": "Berachain"}
        overview = {
            "protocols": [
                {
                    "name": "MultiDex",
                    "chains": ["Sonic", "Berachain"],
                    "total24h": 5_000_000,
                    "breakdown24h": {
                        "sonic": {"v2": 1_000_000, "v3": 2_000_000},
                        "berachain": {"v3": 2_000_000},
                    },
                },
                {
                    "name": "SingleDex",
                    "chains": ["Sonic"],
                    "total24h": 800_000,
                },
                {
                    "name": "BrokenMulti",
                    "chains": ["Sonic", "Berachain"],
                    "total24h": 9_000_000,
                    # sem breakdown24h -> ignorado para não duplicar
                },
            ]
        }
        vols, skipped = cr.extract_dex_volumes_by_chain(overview, canonical)
        self.assertEqual(skipped, 1)
        self.assertAlmostEqual(vols["Sonic"]["MultiDex"], 3_000_000.0)
        self.assertAlmostEqual(vols["Sonic"]["SingleDex"], 800_000.0)
        self.assertAlmostEqual(vols["Berachain"]["MultiDex"], 2_000_000.0)
        self.assertNotIn("BrokenMulti", vols["Sonic"])

    def test_extract_protocol_stats_excludes_borrowed_and_tracks_forks(self):
        canonical = {"sonic": "Sonic"}
        protocols = [
            {
                "name": "SiloFork",
                "category": "Lending",
                "forkedFrom": ["Aave V3"],
                "chainTvls": {"Sonic": 12_000_000, "Sonic-borrowed": 5_000_000, "borrowed": 5_000_000},
            },
            {
                "name": "ShadowSwap",
                "category": "Dexs",
                "forkedFrom": ["Uniswap V3"],
                "chainTvls": {"Sonic": 20_000_000},
            },
        ]
        lending, forks = cr.extract_protocol_stats_by_chain(protocols, canonical)
        self.assertEqual(len(lending["Sonic"]), 1)
        self.assertEqual(lending["Sonic"][0]["name"], "SiloFork")
        self.assertAlmostEqual(lending["Sonic"][0]["tvl"], 12_000_000.0)
        self.assertEqual(forks["Sonic"]["ShadowSwap"], ["Uniswap V3"])

    def test_evaluate_chain_all_four_criteria_and_monopoly_rejection(self):
        ok = cr.evaluate_chain(
            name="Sonic",
            chain_id=146,
            tvl=150_000_000,
            dex_vols={"DexA": 4_000_000, "DexB": 2_000_000, "DexC": 1_000_000},
            lending_list=[{"name": "Lend1", "tvl": 10_000_000, "forks": ["Aave V3"]}],
            forks_map={"DexA": ["Uniswap V3"]},
        )
        self.assertTrue(ok["passed"])
        self.assertEqual(ok["fail_reasons"], [])
        self.assertAlmostEqual(ok["top_dex_share"], 4_000_000 / 7_000_000)

        monopoly = cr.evaluate_chain(
            name="MonoChain",
            chain_id=777,
            tvl=150_000_000,
            dex_vols={"DexA": 9_000_000, "DexB": 500_000, "DexC": 500_000},
            lending_list=[{"name": "Lend1", "tvl": 10_000_000, "forks": []}],
            forks_map={},
        )
        self.assertFalse(monopoly["passed"])
        self.assertIn("single_dex_monopoly", monopoly["fail_reasons"])

    def test_analyze_all_verdicts_and_saturated_separation(self):
        chains = [
            {"name": "Ethereum", "chainId": 1, "tvl": 50_000_000_000},
            {"name": "Solana", "chainId": None, "tvl": 8_000_000_000},
            {"name": "Chain1", "chainId": 101, "tvl": 100_000_000},
            {"name": "Chain2", "chainId": 102, "tvl": 200_000_000},
            {"name": "Chain3", "chainId": 103, "tvl": 300_000_000},
        ]
        protocols = [
            {"name": f"L{i}", "category": "Lending", "forkedFrom": ["Aave V3"], "chainTvls": {f"Chain{i}": 10_000_000}}
            for i in (1, 2, 3)
        ]
        dexs = {
            "protocols": [
                {
                    "name": f"D{i}_{j}",
                    "chains": [f"Chain{i}"],
                    "total24h": 2_000_000,
                }
                for i in (1, 2, 3)
                for j in (1, 2, 3)
            ]
        }
        res = cr.analyze_all(chains, protocols, dexs)
        self.assertEqual(res["verdict"], "PASSAR")
        self.assertEqual(res["counts"]["passed_count"], 3)
        self.assertEqual(len(res["saturated_reference"]), 1)
        self.assertEqual(len(res["non_evm_excluded_top10"]), 1)

        # Apenas 1 chain aprovada -> INCONCLUSIVO
        res_inc = cr.analyze_all(chains[:3], protocols[:1], dexs)
        self.assertEqual(res_inc["verdict"], "INCONCLUSIVO")

        # 0 chains aprovadas -> PARAR
        res_stop = cr.analyze_all(chains[:2], [], dexs)
        self.assertEqual(res_stop["verdict"], "PARAR")


if __name__ == "__main__":
    unittest.main()
