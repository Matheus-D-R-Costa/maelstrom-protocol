import unittest
from datetime import datetime, timezone

from tools.hyperliquid.gate_v5b import (
    CUTOFFS, _next_ym, analyze, analyze_layer1, analyze_monthly, as_of_rows, assign_groups, cum_perp_pnl, forward_change, forward_rows,
    analyze_pit, cutoff_av, dead_split, _pit_sensitivity, layer1_groups, load_cache, permutation_p, save_cache, pilot_sample, spearman, strip_perp,
)


def ms(y, m, d):
    return int(datetime(y, m, d, tzinfo=timezone.utc).timestamp() * 1000)


def perp(deltas, av=100_000.0, start=(2024, 12)):
    """`perpAllTime` sintético: um ponto no dia 2 e outro no dia 28 de cada mês; PnL acumulado."""
    y, m, pnl = start[0], start[1], 0.0
    p_pnl, p_av = [], []
    for d in deltas:
        p_pnl.append([ms(y, m, 2), str(pnl)])
        pnl += d
        p_pnl.append([ms(y, m, 28), str(pnl)])
        a = av(y, m) if callable(av) else av
        p_av += [[ms(y, m, 2), str(a)], [ms(y, m, 28), str(a)]]
        m += 1
        if m > 12:
            y, m = y + 1, 1
    return {"accountValueHistory": p_av, "pnlHistory": p_pnl, "vlm": "1"}


# 24 meses: dez/2024 (parcial, base) .. nov/2026
STEADY = [0] + [1000, 2000, 1000, -500, 1500, 1000, 800, -300, 1200, 900, 1100, 700,
                1000, 600, 900, 1000, -200, 800, 700, 900, 1000, 500, 300]


class StripTests(unittest.TestCase):
    def test_keeps_only_perpalltime_and_marks_absent(self):
        resp = [["allTime", {"pnlHistory": [[1, "9"]]}], ["perpAllTime", perp(STEADY)]]
        self.assertEqual(strip_perp(resp)["pnlHistory"], perp(STEADY)["pnlHistory"])
        self.assertIsNone(strip_perp([["allTime", {"pnlHistory": []}]]))
        self.assertIsNone(strip_perp({"error": "x"}))


class AsOfTests(unittest.TestCase):
    def test_no_point_after_cutoff_changes_selection(self):
        base = perp(STEADY)
        poisoned = perp(STEADY[:16] + [-1e9] * 8)          # destrói tudo depois de fev/2026
        self.assertEqual(as_of_rows(base, "2026-02"), as_of_rows(poisoned, "2026-02"))
        self.assertEqual(as_of_rows(base, "2026-02")[-1]["month"], "2026-02")

    def test_forward_rows_are_exactly_the_window(self):
        rows = forward_rows(perp(STEADY), ["2026-03", "2026-04", "2026-05"])
        self.assertEqual([r["month"] for r in rows], ["2026-03", "2026-04", "2026-05"])
        self.assertEqual([r["pnl"] for r in rows], [900.0, 1000.0, -200.0])

    def test_forward_change_ignores_balance_floor(self):
        # saldo cai abaixo de US$ 10 mil depois do corte: a perda ainda deve aparecer
        av = lambda y, m: 50_000.0 if (y, m) <= (2026, 2) else 5_000.0
        p = perp(STEADY[:16] + [-40_000, 0, 0] + [0] * 5, av=av)
        self.assertEqual(forward_rows(p, ["2026-03", "2026-04", "2026-05"]), [])
        self.assertAlmostEqual(forward_change(p, "2026-02", "2026-05"), (900 - 40_000) / 50_000)


class GroupTests(unittest.TestCase):
    def test_eligible_passed_failed_absent_and_top10(self):
        good = perp(STEADY)
        bad = perp([0] + [-500] * 23)
        short = perp([0] + [1000] * 5, start=(2025, 10))      # < 12 meses no corte
        data = {"g": good, "b": bad, "s": short, "x": None}
        out = assign_groups(data, "2026-02")
        self.assertEqual(out["A"], ["g"])
        self.assertEqual(out["B"], ["b"])
        self.assertEqual(sorted(out["ineligible"]), ["s"])
        self.assertEqual(out["absent"], ["x"])
        self.assertEqual(out["C"], ["g"])

    def test_top10_ranked_by_score_and_sample_deterministic(self):
        data = {f"a{i:02d}": perp([0] + [1000 + 100 * i * (k % 2) for k in range(23)]) for i in range(15)}
        out = assign_groups(data, "2026-02")
        self.assertEqual(len(out["C"]), 10)
        self.assertEqual(out["D"], assign_groups(data, "2026-02")["D"])
        self.assertEqual(len(out["D"]), 10)


class StatsTests(unittest.TestCase):
    def test_permutation_detects_separation_and_not_noise(self):
        strata = [([5.0 + i for i in range(20)], [-5.0 - i for i in range(20)])]
        self.assertLess(permutation_p(strata, n=2000, seed=1)[1], 0.01)
        same = [([float(i) for i in range(20)], [float(i) for i in range(20)])]
        self.assertGreater(permutation_p(same, n=2000, seed=1)[1], 0.3)

    def test_spearman(self):
        self.assertAlmostEqual(spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)


def universe_case(a_forward):
    """40 contas consistentes (A) e 40 inconsistentes (B); `a_forward` define o PnL de A depois de fev/2026."""
    data = {}
    for i in range(40):
        data[f"a{i:02d}"] = perp([0] + [1000 + i] * 14 + [a_forward + i] * 9)
        data[f"b{i:02d}"] = perp([0] + [500 + i if k % 2 == 0 else -600 - i for k in range(23)])
    return data


class VerdictTests(unittest.TestCase):
    def test_passar_when_approved_keep_winning(self):
        data = universe_case(1000)
        self.assertEqual(analyze(data, len(data))["verdict"], "PASSAR")

    def test_parar_when_approved_start_losing(self):
        data = universe_case(-1000)
        self.assertEqual(analyze(data, len(data))["verdict"], "PARAR")

    def test_pilot_reports_coverage_only(self):
        data = universe_case(1000)
        out = analyze(data, 1970)
        self.assertNotIn("verdict", out)
        self.assertNotIn("median_A", out["cutoffs"][0])
        self.assertEqual(out["cutoffs"][0]["A_projected_full"], round(40 / 80 * 1970))


class Layer1Tests(unittest.TestCase):
    def test_group_uses_pnl_at_cutoff_not_today(self):
        late_winner = perp([0] + [100] * 14 + [100_000] * 9)     # só passa de US$ 50 mil depois do corte
        early = perp([0] + [5_000] * 14 + [-1_000] * 9)           # US$ 70 mil no corte
        young = perp([0] + [60_000] * 2, start=(2025, 12))        # < 3 meses completos em fev/2026
        g = layer1_groups({"late": late_winner, "early": early, "young": young, "x": None}, "2026-02")
        self.assertEqual(g["P"], ["early"])
        self.assertEqual(g["N"], ["late"])
        self.assertEqual(g["ineligible"], ["young"])
        self.assertEqual(g["absent"], ["x"])
        self.assertEqual(cum_perp_pnl(early, "2026-02"), 70_000.0)

    def _case(self, p_forward):
        data, flag = {}, {}
        for i in range(40):
            data[f"p{i:02d}"] = perp([0] + [5_000 + i] * 14 + [p_forward + i] * 9)
            data[f"n{i:02d}"] = perp([0] + [100 + i] * 14 + [500 + i] * 9)
            flag[f"p{i:02d}"], flag[f"n{i:02d}"] = True, False
        return data, flag

    def test_verdicts(self):
        self.assertEqual(analyze_layer1(*self._case(5_000))["verdict"], "PASSAR")
        self.assertEqual(analyze_layer1(*self._case(-5_000))["verdict"], "PARAR")


class MonthlyTests(unittest.TestCase):
    def test_next_month(self):
        self.assertEqual(_next_ym("2026-10"), "2026-11")
        self.assertEqual(_next_ym("2025-12"), "2026-01")

    def test_verdicts(self):
        for a_forward, verdict in ((1000, "PASSAR"), (-1000, "PARAR")):
            data = universe_case(a_forward)
            self.assertEqual(analyze_monthly(data, sorted(data))["verdict"], verdict)


class PitTests(unittest.TestCase):
    def test_eligibility_uses_cutoff_balance_and_blowup_counts(self):
        # dez/2024 é o mês 0; fev/2026 é o índice 14; jan..mai/2026 = índices 13..17
        rich_then_dead = perp([100] * 15 + [-60_000, 0, 0], av=lambda y, m: 50_000 if (y, m) <= (2026, 2) else 0)
        small_then = perp([100] * 18, av=lambda y, m: 5_000 if (y, m) <= (2026, 2) else 200_000)
        self.assertEqual(cutoff_av(rich_then_dead, "2026-02"), 50_000)
        out = analyze_pit({"dead": rich_then_dead, "small": small_then}, ["dead", "small", "missing"])
        row = out["cutoffs"][0]
        self.assertEqual(row["cutoff"], "2026-02")
        self.assertEqual(row["eligible"], 1)                       # só quem tinha saldo no corte
        self.assertEqual(row["all_eligible"]["median"], -1.0)      # quebra = perda total, não some
        self.assertEqual(row["dead_by_end_frac"], 1.0)
        self.assertEqual(row["dead_split"], {"broke": 1, "withdrew": 0, "unknown": 0})
        self.assertFalse(out["complete"])

    def test_sensitivity_caps_gain_and_flags_deposits(self):
        flat = perp([100] * 18, av=lambda y, m: 50_000)
        deposit = perp([100] * 18, av=lambda y, m: 50_000 if (y, m) <= (2026, 2) else 400_000)
        out = _pit_sensitivity({"f": flat, "d": deposit}, ["f", "d"], {"f": 0.0, "d": 5.0}, "2026-02", "2026-05")
        self.assertEqual(out["mean_gain_capped"], 0.5)          # +500% vira +100%
        self.assertEqual(out["frac_av_grew_3x"], 0.5)
        self.assertEqual(out["mean_without_av_grew_3x"], 0.0)

    def test_dead_without_loss_is_withdrawal(self):
        withdrew = perp([100] * 18, av=lambda y, m: 50_000 if (y, m) <= (2026, 2) else 0)
        self.assertEqual(dead_split(withdrew, "2026-02"), "withdrew")
        alive = perp([100] * 18, av=lambda y, m: 50_000)
        self.assertIsNone(dead_split(alive, "2026-02"))

    def test_save_cache_is_atomic(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "c.json.gz"
            save_cache({"a": None}, path)
            self.assertEqual(load_cache(path), {"a": None})
            self.assertFalse((Path(d) / "c.json.gz.tmp").exists())


class SampleTests(unittest.TestCase):
    def test_pilot_is_deterministic_and_sized(self):
        addrs = [f"0x{i:040x}" for i in range(500)]
        self.assertEqual(pilot_sample(addrs), pilot_sample(list(reversed(addrs))))
        self.assertEqual(len(pilot_sample(addrs)), 100)
        self.assertEqual([c[0] for c in CUTOFFS], ["2026-02", "2026-05", "2026-08"])


if __name__ == "__main__":
    unittest.main()
