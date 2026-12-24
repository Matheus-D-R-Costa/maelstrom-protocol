import math
import unittest
from datetime import date, timedelta

from tools.hyperliquid import trend_diversified as t


def row(d, price, contract, fwd="", fwd_c=""):
    return {"DATETIME": d + " 23:00:00", "PRICE": price, "PRICE_CONTRACT": contract, "FORWARD": fwd, "FORWARD_CONTRACT": fwd_c}


def weekdays(start, n):
    d, out = date.fromisoformat(start), []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(1)
    return out


def wave(drift, n=1100, period=2):
    return {d: drift + (0.01 if i % period else -0.01 * (period - 1)) for i, d in enumerate(weekdays("2000-01-03", n))}


COST0 = {"drag_long": 0.0, "drag_short": 0.0, "side_bps": 0.0}


class TrendTest(unittest.TestCase):
    def test_roll_uses_new_contract_previous_price(self):
        out, missing = t.daily_returns([row("2020-01-01", "100", "A", "110", "B"), row("2020-01-02", "111.1", "B")])
        self.assertAlmostEqual(out["2020-01-02"], 0.01)
        self.assertEqual(missing, 0)

    def test_roll_without_price_and_negative_price_are_zero(self):
        out, missing = t.daily_returns([row("2020-01-01", "100", "A"), row("2020-01-02", "50", "B"),
                                        row("2020-01-03", "-5", "B"), row("2020-01-06", "20", "B")])
        self.assertEqual((out["2020-01-02"], out["2020-01-06"], missing), (0.0, 0.0, 2))

    def test_last_price_of_day_wins(self):
        rows = [row("2020-01-01", "100", "A"), row("2020-01-02", "90", "A"), row("2020-01-02", "105", "A")]
        self.assertAlmostEqual(t.daily_returns(rows)[0]["2020-01-02"], 0.05)

    def test_drags_only_charge_with_floor(self):
        lo, sh = t.drags(0.07, 0.04)
        self.assertAlmostEqual(lo, 0.03)
        self.assertEqual(sh, 0.01)
        lo, sh = t.drags(-0.08, 0.04)
        self.assertEqual(lo, 0.01)
        self.assertAlmostEqual(sh, 0.12)

    def test_signal_sign_and_history(self):
        r = wave(0.002)
        d = sorted(r)
        x = [r[k] for k in d]
        self.assertIsNone(t.signal(d, x, d[200]))
        self.assertGreater(t.signal(d, x, d[400]), 0)
        self.assertLess(t.signal(d, [-v for v in x], d[400]), 0)

    def test_no_lookahead(self):
        r = {"A": wave(0.002), "B": wave(-0.001, period=3)}
        d = sorted(r["A"])
        cut = d[700]
        changed = {m: {k: (v if k <= cut else -5 * v) for k, v in s.items()} for m, s in r.items()}
        costs = {"A": COST0, "B": COST0}
        a, b = t.backtest(r, costs)[0], t.backtest(changed, costs)[0]
        self.assertTrue(all(a[k] == b[k] for k in d if k <= cut))
        # e a decisão do fim do mês não ganha o retorno do dia da execução
        end = [k for k in t.month_ends(d) if t.backtest(r, costs)[1][d[d.index(k) + 2]] > 0][0]
        gross = t.backtest(r, costs)[1]
        self.assertEqual(gross[end], 0)

    def test_target_volatility_and_gross_cap(self):
        costs = {"A": COST0}
        pnl, gross = t.backtest({"A": wave(0.002)}, costs)
        last = [sum(v.values()) for v in list(pnl.values())[-250:]]
        self.assertAlmostEqual(t.st.stdev(last) * math.sqrt(252), 0.10, delta=0.01)
        self.assertLessEqual(max(gross.values()), t.MAX_GROSS + 1e-9)

    def test_costs_reduce_pnl(self):
        r = {"A": wave(0.002)}
        total = lambda c, k=1.0: sum(sum(v.values()) for v in t.backtest(r, {"A": c}, k)[0].values())
        paid = {"drag_long": 0.02, "drag_short": 0.02, "side_bps": 5}
        self.assertLess(total(paid), total(COST0))
        self.assertAlmostEqual(total(COST0) - total(paid, 2.0), 2 * (total(COST0) - total(paid)))

    def test_cash_share_only_changes_interest(self):
        days = weekdays("1991-01-01", 600)
        pnl, rf = {d: {"A": 0.001 if i % 2 else -0.0005} for i, d in enumerate(days)}, {d: 0.05 / 252 for d in days}
        a, b = t.summarize(pnl, rf, 0.7)[3], t.summarize(pnl, rf, 0.0)[3]
        self.assertAlmostEqual(a["excess_mean_annual"] - b["excess_mean_annual"], 0.035, delta=0.002)

    def test_drawdown_and_verdict(self):
        self.assertAlmostEqual(t.max_drawdown([0.1, -0.5, 0.2]), -0.5)
        self.assertEqual(t.verdict(True, True, True, True, False), "PASSAR")
        self.assertEqual(t.verdict(True, True, True, True, True), "INCONCLUSIVO")
        self.assertEqual(t.verdict(True, True, False, True, False), "INCONCLUSIVO")
        self.assertEqual(t.verdict(True, False, True, True, False), "PARAR")


if __name__ == "__main__":
    unittest.main()
