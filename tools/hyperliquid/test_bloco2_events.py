import random
import unittest

from tools.hyperliquid.bloco2_events import (
    COST_BPS, HOUR_MS, SIGMA_HOURS, btc_monthly, funding_extreme, group_verdict, shocks, stats, top_coins, trade,
    verdict,
)


def flat_with_noise(n, seed=1):
    rng = random.Random(seed)
    px, out = 100.0, []
    for i in range(n):
        o = px
        px *= 1 + rng.uniform(-0.001, 0.001)
        out.append((i * HOUR_MS, o, px))
    return out


def bump(candles, i, ret):
    """Choque na vela i; as seguintes continuam do novo nível."""
    out = list(candles[:i])
    prev = out[-1][2]
    scale = prev * (1 + ret) / candles[i][2]
    for t, o, c in candles[i:]:
        out.append((t, o * scale if t > candles[i][0] else prev, c * scale))
    return out


class ShockTests(unittest.TestCase):
    def test_detects_after_warmup_and_applies_cooldown(self):
        base = flat_with_noise(SIGMA_HOURS + 50)
        c = bump(base, SIGMA_HOURS + 10, -0.02)          # ~35σ
        c = bump(c, SIGMA_HOURS + 13, 0.02)              # 3 h depois: ignorado
        c = bump(c, SIGMA_HOURS + 30, 0.02)              # 20 h depois: conta
        self.assertEqual(shocks(c), [SIGMA_HOURS + 10, SIGMA_HOURS + 30])
        self.assertEqual(shocks(bump(base, 100, -0.05)), [])   # antes de 30 dias de histórico

    def test_trade_fades_shock_with_costs_and_funding(self):
        c = [(0, 100, 100), (HOUR_MS, 100, 90), (2 * HOUR_MS, 90, 91), (3 * HOUR_MS, 91, 99)]
        funding = {2 * HOUR_MS: 0.001, 3 * HOUR_MS: 0.001, 4 * HOUR_MS: 0.001, 9 * HOUR_MS: 1.0}
        t = trade(c, funding, 1, 2)                       # queda: compra a 90, sai a 99
        self.assertAlmostEqual(t["gross"], 0.10)
        self.assertAlmostEqual(t["funding"], -0.002)      # comprado paga 3h e 4h (2h é a entrada)
        self.assertAlmostEqual(t["net_base"], 0.10 - 0.002 - COST_BPS["base"] / 10_000)
        self.assertIsNone(trade(c, funding, 1, 3))
        up = [(0, 100, 100), (HOUR_MS, 100, 110), (2 * HOUR_MS, 110, 105)]
        self.assertAlmostEqual(trade(up, {}, 1, 1)["gross"], 1 - 105 / 110)   # vendido ganha a queda

    def test_funding_extreme_side(self):
        t = 1_000 * HOUR_MS
        f = {t - k * HOUR_MS: 0.0001 * ((k % 7) - 3) * 0.1 for k in range(SIGMA_HOURS + 20)}
        hot = dict(f) | {t - k * HOUR_MS: 0.01 for k in range(8)}
        self.assertTrue(funding_extreme(hot, t, down=True))
        self.assertFalse(funding_extreme(hot, t, down=False))
        cold = dict(f) | {t - k * HOUR_MS: -0.01 for k in range(8)}
        self.assertTrue(funding_extreme(cold, t, down=False))
        self.assertFalse(funding_extreme(f | {t: 0.0}, t - 5_000 * HOUR_MS, down=True))   # sem histórico


class VerdictTests(unittest.TestCase):
    def _evs(self, vals, start_day=0):
        return [{"day": start_day + i, "coin": f"c{i % 5}", "t": (start_day + i) * 24 * HOUR_MS,
                 "h24": {"gross": v + 0.0039, "funding": 0.0, "net_base": v, "net_pess": v - 0.007},
                 "h4": {"gross": v + 0.0039, "funding": 0.0, "net_base": v, "net_pess": v - 0.007}}
                for i, v in enumerate(vals)]

    def test_pass_stop_inconclusive(self):
        good = self._evs([0.02, 0.015, 0.01, 0.012] * 10)
        mid = 20 * 24 * HOUR_MS
        by_h = {h: stats(good, h, mid) for h in (4, 24)}
        self.assertEqual(group_verdict(by_h), "PASSAR")
        bad = self._evs([-0.01, 0.005] * 20)
        self.assertEqual(group_verdict({h: stats(bad, h, mid) for h in (4, 24)}), "PARAR")
        few = self._evs([0.02] * 10)
        self.assertEqual(group_verdict({h: stats(few, h, mid) for h in (4, 24)}), "INCONCLUSIVO")
        one_day = self._evs([0.001] * 39 + [1.0])        # um dia explica quase tudo
        self.assertEqual(group_verdict({h: stats(one_day, h, mid) for h in (4, 24)}), "PARAR")
        self.assertEqual(verdict({"B0": "PARAR", "B1": "PASSAR"}), "PASSAR")
        self.assertEqual(verdict({"B0": "PARAR", "B1": "PARAR"}), "PARAR")
        self.assertEqual(verdict({"B0": "PARAR", "B1": "INCONCLUSIVO"}), "INCONCLUSIVO")


class MiscTests(unittest.TestCase):
    def test_top_coins_and_btc_monthly(self):
        meta = {"universe": [{"name": "A"}, {"name": "B"}, {"name": "C", "isDelisted": True}]}
        ctxs = [{"dayNtlVlm": "5"}, {"dayNtlVlm": "9"}, {"dayNtlVlm": "99"}]
        self.assertEqual(top_coins([meta, ctxs], 2), ["B", "A"])
        day = 86_400_000
        candles = [{"t": 1704067200000, "c": "100"}, {"t": 1704067200000 + 31 * day, "c": "110"},
                   {"t": 1704067200000 + 60 * day, "c": "99"}]
        m = btc_monthly(candles)
        self.assertAlmostEqual(m["2024-02"], 0.10)
        self.assertAlmostEqual(m["2024-03"], -0.10)


if __name__ == "__main__":
    unittest.main()
