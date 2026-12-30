import math
import unittest
from unittest import mock

from tools.meteora import mechanics as x

NOV, H = x.NOV, 3600


def pos(i="a", at=NOV + H, minutes=10, dep=10.0, hi=1.0, **k):
    return {"id": str(i), "owner": "w", "pool": "p", "coin": "c", "opened": at, "closed": at + minutes * 60, "dep": dep, "pnl": .2, "fees": .1, "meme": 0.0, "w": 1.0,
            "lo": hi / 2, "hi": hi, "withdraw_sol": dep, "withdraw_meme_sol": 0.0, "withdraw_meme_amount": 0.0} | k


def fell(z, power, dep=10.0, **k):
    """Simula a faixa em 2.000 bins: o preço percorre a fração z e converte os bins acima dele."""
    n, r = 2000, math.log(2)
    ys = [(j + .5) / n for j in range(n)]
    ws = [y ** (power - 1) if power >= 1 else 1 - y for y in ys]
    total = sum(ws)
    spent = [dep * w / total for w in ws]
    amount = sum(s / math.exp(-y * r) for s, y in zip(spent, ys) if y < z)
    left = sum(s for s, y in zip(spent, ys) if y >= z)
    return pos(dep=dep, withdraw_sol=left, withdraw_meme_amount=amount, withdraw_meme_sol=amount * math.exp(-z * r), **k)


class ShapeTests(unittest.TestCase):
    def test_recovers_the_shape_from_simulated_bins(self):
        for z in (.25, .5, .8, 1.0, 1.3):
            self.assertEqual([x.shape(fell(z, a)) for a in (1, 2, 0)], ["Spot", "Bid-Ask", "Curve"], z)

    def test_not_measurable(self):
        self.assertIsNone(x.shape(pos()))                                  # saiu todo em SOL
        self.assertIsNone(x.shape(fell(.1, 1)))
        self.assertIsNone(x.shape(fell(.5, 1) | {"closed": None}))

    def test_habit_uses_only_october(self):
        old = [fell(.5, 1, i=i, at=NOV - 9 * H) for i in range(3)]
        self.assertEqual(x.habits(old), {"w": "Spot"})
        self.assertEqual(x.habits(old[:2] + [fell(.5, 1, i=9)]), {})
        self.assertEqual(x.habits(old + [fell(.5, 2, i=i, at=NOV - 9 * H) for i in (4, 5, 6)]), {})   # 50% não é hábito


class ChainTests(unittest.TestCase):
    def test_same_money_six_times_is_one_capital(self):
        ps = [pos(i, NOV + i * 660) for i in range(6)]                     # 10 minutos aberta, 1 de espera
        c, = x.chains(ps)
        self.assertEqual((c["legs"], c["base"], c["dep"]), (6, 10, 60))
        self.assertAlmostEqual(x.ratio([c], 0), 6 * (.2 - .005) / 10)

    def test_overlap_adds_capital_and_gap_breaks(self):
        a, b = pos("a", NOV), pos("b", NOV + 300, dep=5.0)
        self.assertEqual(x.chains([a, b])[0]["base"], 15)
        self.assertEqual(len(x.chains([a, pos("b", NOV + 901)])), 2)
        self.assertEqual(len(x.chains([a, pos("b", NOV + 900)])), 1)
        self.assertEqual(x.peak([a, pos("b", NOV + 600)]), 10)             # fecha e abre no mesmo segundo
        self.assertEqual(len(x.chains([a | {"closed": None}, pos("b", NOV + 9 * H)])), 1)

    def test_chain_belongs_to_the_month_it_started(self):
        c = x.chains([pos("a", NOV - 60), pos("b", NOV + 600)])
        self.assertEqual((len(x.month(c, "october")), len(x.month(c, "november"))), (1, 0))

    def test_situations(self):
        ps = [pos("first", NOV), pos("up", NOV + 610, hi=1.02), pos("down", NOV + 1220, hi=.9), pos("same", NOV + 1830, hi=.905), pos("over", NOV + 2400), pos("late", NOV + 9 * H)]
        ps[4]["opened"] = NOV + 2000                                       # "same" ainda aberta; nenhuma fechou há menos de 5 min
        s = x.situations(ps)
        self.assertEqual([s[k] for k in ("first", "up", "down", "same", "late")], ["primeira entrada", "após subida", "após queda", "mesma faixa", "primeira entrada"])
        self.assertEqual(x.situations([pos("a", NOV, minutes=60), pos("b", NOV + 600)])["b"], "outra aberta")


def result(low=.001, ours=400, ret=.002, adv=.001, ahead=.95, pair=.001, w5=.001, c5=.001):
    return {"return": ret, "advantage": adv, "paired": {"difference": pair}, "wallets": {"ahead": ahead}, "coins": {"ahead": ahead}, "low": low, "without_top5_wallets": w5, "without_top5_coins": c5, "ours": ours}


class RuleTests(unittest.TestCase):
    def setUp(self):
        for n in ("BOOT", "BOOT_DIAG"):
            p = mock.patch.object(x, n, 60)
            p.start()
            self.addCleanup(p.stop)

    def test_verdict(self):
        r = lambda worst, mod, **k: {"wallets": 30, "coins": 50, "levels": {"worst": worst, "moderate": mod}} | k
        good = result()
        for want, got in (("PASSA", r(good, good)), ("SINAL, FALTA MEDIR A DILUIÇÃO", r(result(ours=339), good)), ("PARAR", r(good, result(ret=0))), ("PARAR", r(good, result(adv=0))),
                          ("PARAR", r(good, result(ours=339))), ("INCONCLUSIVO", r(good, good, wallets=29)), ("INCONCLUSIVO", r(good, good, coins=49))):
            self.assertEqual(x.verdict(got), want)
        for bad in ({"low": 0}, {"ahead": .89}, {"pair": None}, {"pair": 0}, {"w5": 0}, {"c5": -1}):
            self.assertEqual(x.verdict(r(result(**bad), result(**bad))), "INCONCLUSIVO", bad)
        self.assertEqual(x.verdict(r(good, good), covered=False), "INCONCLUSIVO")

    def test_paired_compares_inside_the_same_coin_and_day(self):
        a = [x.leg(pos(pnl=.3)), x.leg(pos(pnl=9, coin="só dela"))]
        r = x.paired(a, [x.leg(pos(pnl=.1))], lambda v: v["pnl"], lambda v: v["base"])
        self.assertAlmostEqual(r["difference"], .02)
        self.assertEqual(r["covered"], .5)

    def market(self):
        """60 carteiras Spot que ganham e 60 Bid-Ask que perdem, nos dois meses, em 60 moedas."""
        rows = []
        for i in range(120):
            spot, base = i < 60, {"owner": f"w{i}", "pool": f"p{i % 60}", "coin": f"c{i % 60}"}
            for m, t in enumerate((NOV - 20 * 86400, NOV + 86400)):
                for j in range(5):
                    rows.append(fell(.5, 1 if spot else 2, at=t + j * 86400) | base | {"id": f"{i}-{m}-{j}", "pnl": .3 if spot else -.1, "meme": 0.0})
        return rows

    def test_october_chooses_and_november_tests_only_that(self):
        rows = self.market()
        o = x.october(rows, 1e6)
        self.assertTrue(o["coverage"]["ok"], o["coverage"])
        self.assertEqual(o["chosen"], {"shape": "Spot", "state": None})     # sem reaberturas, a situação não tem com o que comparar
        n = x.november(rows, 1e6, o["chosen"], True)
        self.assertEqual(n["verdicts"], {"shape": "PASSA", "state": "PARAR"})
        self.assertEqual((list(n["table"]["shape"]), n["table"]["state"]), (["Spot"], {}))
        self.assertEqual(n["diagnosis"]["everyone"]["winners"], 60)

    def test_no_shape_return_without_coverage(self):
        rows = [p for p in self.market() if int(p["owner"][1:]) >= 40]
        o = x.october(rows, 1e6)
        self.assertEqual((o["coverage"]["ok"], o["table"]["shape"], o["chosen"]["shape"]), (False, {}, None))
        self.assertEqual(x.november(rows, 1e6, o["chosen"], False)["verdicts"]["shape"], "INCONCLUSIVO")

    def test_our_share(self):
        rows = self.market()
        r = x.hypotheses(rows, "november", 3000)["shape"]["Spot"]["all_dilutions"]["none"]["ours"]
        # 3.000 por mês em média = 6.100 no período, metade em novembro; 10% nossos, todos como Spot (+0,295)
        self.assertAlmostEqual(r, .1 * 3000 * 61 / 30 / 2 * .295)

    def test_diagnosis_separates_time_from_efficiency(self):
        rows = []
        for i in range(24):
            win, base = i < 12, {"owner": f"w{i}", "pool": f"p{i}"}
            rows += [pos(f"{i}o{j}", NOV - 9 * H + j) | base | {"pnl": .2 if win else -.2} for j in range(5)]
            rows.append(pos(f"{i}n", NOV + H, minutes=60 if win else 30) | base | {"fees": .2 if win else .1})   # dobro da taxa no dobro do tempo
        r = x.diagnose(rows)["everyone"]
        self.assertAlmostEqual(r["fees_per_deposit"]["difference"], .01)
        self.assertAlmostEqual(r["fees_per_sol_hour"]["difference"], 0)
        self.assertEqual((r["winners"], x.diagnose(rows)["without_extremes"]["winners"]), (12, 7))

    def test_network_line(self):
        r = x.network([pos(i, NOV + i * 660) for i in range(6)], "november")
        self.assertAlmostEqual(r[">=6"]["at_0.002"] - r[">=6"]["at_0.005"], 6 * .003 / 10)


if __name__ == "__main__":
    unittest.main()
