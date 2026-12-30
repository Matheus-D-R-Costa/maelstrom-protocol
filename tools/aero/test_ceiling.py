import itertools
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.aero import ceiling as t
from tools.aero.gate import Blocked
from tools.aero.test_gate import A, B, T0, T1, Fake, words

E18, S0 = 10**18, t.START
FLAT = t.Prices({f"base:{x}": {"decimals": 0, "prices": [[S0 + w * t.SPAN + t.DAY, 1.0] for w in range(-1, t.WINDOWS)]} for x in (T0, T1)})


def pool(gauge, usd, votes, maxi=0.0, chain="base"):
    """Pool com um registro por janela: `usd` por janela (número ou função), votos fixos, parte deles do Maxi (opção 1)."""
    get, acc, points = (usd if callable(usd) else lambda w: usd), 0, []
    for w in range(-1, t.WINDOWS + 1):
        points.append([S0 + w * t.SPAN, acc, 0, 0, 0, int(votes * E18)])
        acc += int(get(w) * 10**24 / (votes * E18)) if w < t.WINDOWS else 0
    return {"chain": chain, "gauge": gauge, "rewards": gauge, "tokens": [T0, T1], "points": points, "programs": [],
            "votes": {"1": [[S0 - t.SPAN, 0, 0, int(maxi * E18)]]} if maxi else {}}


class Money(unittest.TestCase):
    def test_slots_and_split(self):
        self.assertEqual([t.slot(S0), t.slot(S0 + 1), t.slot(S0 + t.SPAN), t.slot(t.END)], [-1, 0, 0, t.WINDOWS - 1])
        self.assertEqual(t.split(S0 - 10, S0 + t.SPAN + 5), [(-1, 10), (0, t.SPAN), (1, 5)])
        self.assertEqual(t.split(5, 5), [])

    def test_prices(self):
        p = t.Prices({"base:x": {"decimals": 6, "prices": [[S0 + t.DAY, 2.0]]}})
        self.assertEqual(p.value("base", "x", 0, 3e6), 6.0)
        self.assertEqual(p.value("base", "x", 5, 3e6), 0.0)      # preço velho demais
        self.assertEqual(p.value("ink", "x", 0, 3e6), 0.0)

    def test_fee_uses_votes_before_the_record(self):
        """10 votos geram 10 dólares; depois entram 1 milhão de votos. A renda continua 10 dólares."""
        row = {"chain": "base", "tokens": [T0, T1], "programs": [], "votes": {"1": [[S0, 0, 0, 5 * E18]]},
               "points": [[S0, 0, 0, 0, 0, 10 * E18], [S0 + 100, 10**6, 0, 0, 0, 10**6 * E18], [t.END, 10**6, 0, 0, 0, 0]]}
        income, votes = t.pieces(row, FLAT)
        self.assertEqual([(round(x, 6), s, b) for x, s, b in income[0]], [(10.0, 10.0, {1: 5.0})])
        self.assertAlmostEqual(votes[0][-1], (10 * 100 + 1e6 * (t.SPAN - 100)) / t.SPAN)
        self.assertAlmostEqual(votes[3][1], 5.0)

    def test_votes_decay(self):
        row = {"chain": "base", "tokens": [T0, T1], "programs": [], "votes": {}, "points": [[S0, 0, 0, 100 * E18, E18, 7 * E18], [S0 + 40, 10**6, 0, 0, 0, 0]]}
        self.assertEqual(t.pieces(row, FLAT)[0][0][0][1], 67.0)

    def test_incentive_split_by_window_and_tail(self):
        """Incentivo corre até depois do último registro, com os votos que ficaram."""
        row = {"chain": "base", "tokens": [T0, T1], "votes": {}, "points": [[S0 - 50, 0, 0, 0, 0, 4 * E18]],
               "programs": [[T1, 2 * E18, S0 - 20, S0 + t.SPAN + 30]]}
        income, _ = t.pieces(row, FLAT)
        self.assertEqual({w: x[0][:2] for w, x in income.items()}, {-1: (40.0, 4.0), 0: (2.0 * t.SPAN, 4.0), 1: (60.0, 4.0)})


class Choice(unittest.TestCase):
    def test_dilution(self):
        self.assertEqual(t.earn([(100.0, 300.0, {})], 100.0), 25.0)
        self.assertEqual(t.earn([(100.0, 0.0, {})], 0.0), 0.0)
        self.assertEqual(t.earn([(3.0, 1e-18, {})], 1e6), 3.0)   # quase ninguém no pool: levamos tudo, mas são só 3 dólares

    def test_best_matches_brute_force(self):
        pools = {"a": [(100.0, 50.0, {}), (20.0, 5.0, {})], "b": [(90.0, 10.0, {})], "c": [(5.0, 200.0, {})]}
        with mock.patch.object(t, "STEPS", 20):
            got = sum(t.earn(pools[n], v) for n, v in t.best(pools, 40.0).items())
        brute = max(sum(t.earn(pools[n], 2.0 * k) for n, k in zip(pools, (i, j, 20 - i - j)))
                    for i, j in itertools.product(range(21), repeat=2) if i + j <= 20)
        self.assertAlmostEqual(got, brute)
        self.assertAlmostEqual(sum(t.best(pools, 40.0).values()), 40.0)
        self.assertEqual(t.best({}, 40.0), {})

    def test_verdict(self):
        ok = dict(windows=28, covered=.95, ratio=1.0)
        self.assertEqual(t.verdict(.16, .15, .01, **ok)[0], "SEGUE")
        self.assertEqual(t.verdict(.149, .3, .1, **ok)[0], "PARAR")
        self.assertEqual(t.verdict(.4, .14, .1, **ok), ("PARAR", "o teto depende dos 5 melhores pools"))
        self.assertEqual(t.verdict(.4, .3, 0.0, **ok)[0], "INCONCLUSIVO")
        for bad in ({"windows": 23}, {"covered": .89}, {"ratio": 1.21}, {"ratio": .79}):
            self.assertEqual(t.verdict(.4, .3, .1, **(ok | bad))[0], "INCONCLUSIVO")
        self.assertEqual(t.verdict(.05, .05, .1, **ok, fee=.10)[0], "SEGUE")   # oficial com a mesma taxa exige só 3,5%


class Report(unittest.TestCase):
    def run_report(self, rows, ratio=1.0):
        total = sum(x for r in rows for w, i in t.pieces(r, FLAT)[0].items() if w >= 0 for x, _, _ in i)
        extra = {"names": {"1": "Autopilot USDC Maxi", "2": "Autopilot Internal 001"}, "prices": FLAT.table, "tokens": 2,
                 "power": {"1": [1e6 * 4] * 29}, "max_gauges": {"base": 30}, "requests": 1}
        return t.report(rows, extra, {"chains": {"base": total / ratio}}, 0.0)

    def test_even_market_has_no_edge(self):
        """Todos os pools pagam igual por voto: a previsão perfeita não ganha nada e a diluição ainda custa."""
        r = self.run_report([pool(f"p{k}", 1e6, 1e8, maxi=1e6) for k in range(20)])
        self.assertEqual(r["verdict"], "PARAR")
        self.assertTrue(-.1 < r["full"]["ceiling"] < 0)
        self.assertAlmostEqual(r["against_defillama"], 1.0, 6)
        self.assertAlmostEqual(r["our_votes"] / r["all_votes"], t.WEEKLY / 7e7, 5)
        self.assertEqual(r["full"]["windows"], t.WINDOWS)

    def test_persistent_edge_passes(self):
        """Metade dos pools paga sempre o dobro por voto e o Maxi se divide por igual: teto e regra simples ganham."""
        r = self.run_report([pool(f"p{k}", 2e6 if k % 2 else 1e6, 1e8, maxi=1e6) for k in range(40)])
        self.assertEqual(r["verdict"], "SEGUE")
        self.assertTrue(.2 < r["full"]["ceiling"] < 1 / 3 and abs(r["full"]["simple"] - r["full"]["ceiling"]) < 1e-6)

    def test_alternating_edge_fools_the_simple_rule(self):
        r = self.run_report([pool(f"p{k}", lambda w, k=k: 2e6 if (w + k) % 2 else 1e6, 1e8, maxi=1e6) for k in range(40)])
        self.assertEqual(r["verdict"], "INCONCLUSIVO")
        self.assertLess(r["full"]["simple"], 0)

    def test_edge_only_in_five_pools(self):
        r = self.run_report([pool(f"p{k:02}", 9e6 if k < 5 else 1e6, 1e8, maxi=1e6) for k in range(40)])
        self.assertEqual(r["top_pools"], [f"base:p{k:02}" for k in range(5)])
        self.assertEqual((r["verdict"], r["why"]), ("PARAR", "o teto depende dos 5 melhores pools"))

    def test_source_disagreement(self):
        self.assertEqual(self.run_report([pool(f"p{k}", 1e6, 1e8, maxi=1e6) for k in range(9)], ratio=1.5)["verdict"], "INCONCLUSIVO")


class Collection(unittest.TestCase):
    def answer(self, to, name, args):
        return {"gaugeFactories": lambda: words(32, 1, 1), "factoryToGauges": lambda: words(32, 1, int(A, 16)), "gaugeToRewards": lambda: words(int(B, 16)),
                "token0": lambda: words(int(T0, 16)), "token1": lambda: words(int(T1, 16)), "globalCheckpointIndex": lambda: words(4),
                "getPriorSupplyIndex": lambda: words(2 if args[0] < S0 else 3), "userRewardCheckpointIndex": lambda: words(1 if args[0] == 7 else 0),
                "incentiveCount": lambda: words(1), "feeRewardPerVotingPowerAt": lambda: words(args[0] * 10, args[0], 0, 0),
                "globalRewardPointHistory": lambda: words((1 << 256) - 5, 3, args[0], 9, 0), "userRewardPointHistory": lambda: words(0, 0, 2, 8),
                "incentive": lambda: words(int(T1, 16), 0, 6, 10, 20, 0)}[name]()

    def test_collect_and_resume(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "pools.jsonl"
            t.collect_chain(Fake(self.answer), "base", [7, 8], out, set())
            row = json.loads(out.read_text())
            self.assertEqual(row["points"], [[i, i * 10, i, -5, 3, 9] for i in (2, 3, 4)])
            self.assertEqual((row["votes"], row["programs"]), ({"7": [[2, 0, 0, 8]]}, [[T1, 6, 10, 20]]))
            t.collect_chain(Fake(self.answer), "base", [7, 8], out, {B})
            self.assertEqual(len(out.read_text().splitlines()), 1)

    def test_missing_answers_stop(self):
        with self.assertRaises(Blocked):
            t.must([b"x", None])
        c = mock.Mock()
        c.send.return_value = None
        with self.assertRaises(Blocked):
            t.series(c, {("base", T0)})

    def test_price_requests_fit_the_limit(self):
        c = mock.Mock()
        c.send.return_value = {"coins": {}}
        t.series(c, {("base", f"0x{k:040x}") for k in range(100)})
        sizes = [x.args[0].split("/chart/")[1].split("?")[0].count(",") + 1 for x in c.send.call_args_list]
        self.assertEqual(sum(sizes), 100)
        self.assertLessEqual(max(sizes) * (t.WINDOWS + 1), 500)

    def test_low_confidence_price_is_dropped(self):
        c = mock.Mock()
        c.send.return_value = {"coins": {f"base:{T0}": {"confidence": .5, "prices": [{"timestamp": 1, "price": 1}]},
                                         f"base:{T1}": {"confidence": .99, "decimals": 6, "prices": [{"timestamp": 1, "price": 2}]}}}
        self.assertEqual(t.series(c, {("base", T0), ("base", T1)}), {f"base:{T1}": {"decimals": 6, "prices": [[1, 2]]}})


if __name__ == "__main__":
    unittest.main()
