import unittest
from tools.lending import debt_map as d


class DebtMap(unittest.TestCase):
    def test_only_lending_borrowed_on_evm(self):
        ps = [{"name": "A", "slug": "a", "category": "Lending", "chainTvls": {"BSC": 9, "BSC-borrowed": 5, "borrowed": 7, "Solana-borrowed": 3}},
              {"name": "B", "slug": "b", "category": "CDP", "chainTvls": {"BSC-borrowed": 4}}]
        self.assertEqual(d.by_chain(ps, {"BSC"}), {"BSC": [(5, "A", "a")]})

    def test_universe_skips_covered_and_keeps_hyperevm(self):
        x = {c: [(v, "p", "p")] for c, v in {"Ethereum": 9e9, "Hyperliquid L1": 5e6, "BSC": 8e8, "Mini": 5e7}.items()}
        self.assertEqual(d.universe(x)[0], ["Hyperliquid L1", "BSC"])

    def test_verdicts(self):
        self.assertEqual([d.verdict_debt(x) for x in (3e8, 2e8, 9e7)], ["PASSAR", "INCONCLUSIVO", "PARAR"])
        self.assertEqual(d.verdict_share(1e9, 1, .2)[1], "PASSAR")
        self.assertEqual(d.verdict_share(1e9, 1, .6)[1], "INCONCLUSIVO")   # uma semana domina
        self.assertEqual(d.verdict_share(5e8, 1, .2)[1], "INCONCLUSIVO")
        self.assertEqual(d.verdict_share(1e8, 1, .2)[1], "PARAR")
        self.assertEqual(d.verdict_share(1e8, .5, .2)[1], "INCONCLUSIVO")  # cobertura baixa não mata
        self.assertEqual(d.verdict_share(0, 1, 0)[1], "PARAR")


if __name__ == "__main__":
    unittest.main()
