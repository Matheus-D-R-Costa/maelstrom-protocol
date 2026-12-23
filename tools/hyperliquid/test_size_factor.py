import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.hyperliquid import size_factor as sf
from tools.hyperliquid.momentum_oos import DAY_MS, HOUR_MS

N = 70
DAYS = [sf.HOURLY_FROM_MS + i * DAY_MS for i in range(N)]
ALTS = [f"A{k:02d}" for k in range(73)]


def universe(price=None):
    """BTC e ETH com o maior volume, depois 73 altcoins em volume decrescente; preços constantes por padrão."""
    coins = ["BTC", "ETH"] + ALTS
    px = {c: [100.0] * N for c in coins}
    dvol = {c: [1e9 - k * 1e6] * N for k, c in enumerate(coins)}
    px.update(price or {})
    return px, dvol


class UniverseTests(unittest.TestCase):
    def test_band_is_positions_31_to_70_without_majors(self):
        rank = ["BTC", "ETH"] + ALTS
        self.assertEqual(sf.band(rank), ALTS[28:68])
        self.assertEqual(sf.band(["X"] * 30 + ["BTC"] + ALTS[:39]), ALTS[:39])

    def test_first_day_needs_70_eligible(self):
        px, dvol = universe()
        self.assertEqual(sf.first_day(px, dvol), 29)
        px, dvol = universe({c: [None] * 40 + [1.0] * 30 for c in ALTS[:10]})
        self.assertEqual(sf.first_day(px, dvol), 69)


class FundingTests(unittest.TestCase):
    def test_daily_by_utc_day_dedup_and_counts(self):
        d0 = DAYS[1]
        rows = [[d0 + h * HOUR_MS + 7, "0.001"] for h in range(1, 25)] + [[d0 + 3 * HOUR_MS + 7, "0.001"]]
        fund, hours = sf.daily(DAYS[:3], rows, {DAYS[1]})
        self.assertIsNone(fund[0])
        self.assertAlmostEqual(fund[1], 0.024)
        self.assertEqual(hours[1], 24)
        self.assertIsNone(fund[2])

    def test_old_cache_last_day_not_covered(self):
        with tempfile.TemporaryDirectory() as tmp:
            old, new = Path(tmp, "old"), Path(tmp, "new")
            for root in (old, new):
                (root / "funding").mkdir(parents=True)
            (old / "funding" / "X.json").write_text(json.dumps(
                {"coin": "X", "spans": [[DAYS[0], DAYS[3]]], "funding": []}))
            with mock.patch.object(sf, "OOS", old), mock.patch.object(sf, "OUT", new):
                self.assertEqual(sf._covered("X"), {DAYS[0], DAYS[1]})
                self.assertEqual(sf.missing({"X": {DAYS[1], DAYS[2]}}), {"X": {DAYS[2]}})
                (new / "funding" / "X.json").write_text(json.dumps(
                    {"coin": "X", "spans": [[DAYS[2], DAYS[3]]], "funding": []}))
                self.assertEqual(sf.missing({"X": {DAYS[1], DAYS[2]}}), {})


class StrategyTests(unittest.TestCase):
    def test_g1_weights_and_g2_funding_filter(self):
        px, dvol = universe()
        rank = sf.ranking(px, dvol, 40)
        fund = {c: [0.0] * N for c in px}
        fund[ALTS[30]] = [-0.001] * N                            # −36,5% a.a.: sai na G2
        fund[ALTS[31]] = [-0.0005] * N                           # −18,25% a.a.: fica
        g1 = sf.target("G1", 40, rank, px, fund, False)
        self.assertAlmostEqual(g1["BTC"] + g1["ETH"], 0.5)
        self.assertAlmostEqual(sum(v for v in g1.values() if v < 0), -0.5)
        self.assertEqual(len([v for v in g1.values() if v < 0]), 40)
        g2 = sf.target("G2", 40, rank, px, fund, False)
        self.assertNotIn(ALTS[30], g2)
        self.assertIn(ALTS[31], g2)
        self.assertAlmostEqual(g2[ALTS[31]], -0.5 / 39)

    def test_monthly_trades_delisting_and_short_funding(self):
        dead = ALTS[40]
        px, dvol = universe({dead: [100.0] * 45 + [None] * 25})
        fund = {c: [0.0] * N for c in px}
        fund[ALTS[41]] = [0.001] * N                             # vendido recebe
        hours = {c: [24] * N for c in px}
        sim = sf.simulate("G1", DAYS, px, dvol, fund, hours, (0.0, 0.0), start=29)
        # entrada 1,0; a delistada sai sem custo; no dia 59 entra uma altcoin nova (0,5/40) e os pesos voltam ao alvo
        self.assertAlmostEqual(sim["turnover"], 1.0 + 0.5 / 40, delta=0.001)
        self.assertEqual([d["coin"] for d in sim["delistings"]], [dead])
        self.assertGreater(sim["short_funding"], 0)
        self.assertEqual(sim["missing_funding"], 0)
        self.assertGreater(sim["legs"]["short"], 0)


def _m(cagr=0.2, sharpe=1.0, dd=0.2, years=(0.1, 0.1, 0.1, -0.1), halves=(0.1, 0.1), share=0.2):
    return {"cagr": cagr, "sharpe": sharpe, "max_drawdown": dd, "halves_cagr": list(halves), "max_coin_share": share,
            "years": {y: {"return": r} for y, r in zip(sf.YEARS, years)}}


class VerdictTests(unittest.TestCase):
    def test_pass_routes_and_stop(self):
        self.assertTrue(sf.passes(_m()))
        self.assertFalse(sf.passes(_m(dd=0.36)))
        self.assertTrue(sf.passes(_m(years=(0.1, 0.1, -0.1, -0.1))))           # metades positivas, moeda ≤ 30%
        self.assertFalse(sf.passes(_m(years=(0.1, 0.1, -0.1, -0.1), share=0.31)))
        self.assertEqual(sf.verdict(_m(), _m(cagr=0.0)), "PASSAR")
        self.assertEqual(sf.verdict(_m(cagr=0.09), _m(sharpe=0.5)), "PARAR")
        self.assertEqual(sf.verdict(_m(cagr=0.12, sharpe=0.7), _m(sharpe=0.5)), "INCONCLUSIVO")


if __name__ == "__main__":
    unittest.main()
