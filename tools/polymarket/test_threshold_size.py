import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.polymarket import threshold_size as g


class Kind(unittest.TestCase):
    def test_kinds(self):
        for q, k in {
            "Will the price of Bitcoin be above $64,000 on July 6?": "acima",
            "Ethereum above 2,400 on October 22, 3PM ET?": "acima",
            "Will the price of Bitcoin be less than $115K on August 4?": "acima",
            "Will the price of Solana be between $140 and $150 on October 3?": "faixa",
            "Will Bitcoin reach $200K in August?": "tocar",
            "Will Ethereum dip to $1,500 in November?": "tocar",
            "Bitcoin all time high by December 31?": "tocar",
            "Bitcoin Up or Down - June 10, 9:45AM-9:50AM ET": "sobe-desce",
            "Will MicroStrategy announce holding 650k+ BTC by November 30?": "outro",
            "US national Solana reserve in 2025?": "outro",
            "Will XRP be above $2 on October 3?": None,
        }.items():
            self.assertEqual(g.kind(q), k, q)


class Judge(unittest.TestCase):
    def see(self, *v, one_day=None, done=g.MONTHS, cover=1.0):
        return g.judge({m: {"acima": {"volume": x * 1e6, "volume_1d": (x if one_day is None else one_day) * 1e6}} for m, x in zip(g.MONTHS, v)}, set(done), cover)

    def test_rule(self):
        self.assertEqual(self.see(2, 2, 2), "PASSA")
        self.assertEqual(self.see(1, 1, 3), "PARAR")                       # média de 1,67
        self.assertEqual(self.see(1, 5, 5), "INCONCLUSIVO")                # um mês abaixo
        self.assertEqual(self.see(9, 9, 9, one_day=1), "INCONCLUSIVO")     # só os de horas passam
        self.assertEqual(self.see(1, 1, 1, done=g.MONTHS[:2]), "INCONCLUSIVO")
        self.assertEqual(self.see(9, 9, 9, cover=.9), "INCONCLUSIVO")
        self.assertEqual(g.judge({}, set(g.MONTHS), 1.0), "PARAR")


class World(unittest.TestCase):
    def reply(self, url, params):
        if "/tags/" in url:
            return 200, json.dumps({"id": "7"})
        month, second = params["end_date_min"][:7], params["after_cursor"]
        m = lambda i, q, v: {"conditionId": f"{month}{i}{bool(second)}", "question": q, "startDate": f"{month}-02T00:00:00Z", "endDate": f"{month}-09T16:00:00Z", "volumeNum": v}
        return 200, json.dumps({"events": [{"title": "x", "markets": [m(1, "Bitcoin above 60,000 on day 9?", 1e6), m(2, "Will Bitcoin reach $90,000?", 5e6), m(3, "Will XRP be above $2?", 9e9)]}],
                                "next_cursor": None if second else "c"})

    def test_end_to_end(self):
        seen = {"2026-091False": {"question": "a"}, "2026-112True": {"question": "b"}}
        with tempfile.TemporaryDirectory() as d, mock.patch.object(g.pm.Client, "_fetch", lambda c, u, p: self.reply(u, p)), mock.patch.object(g.pm.time, "sleep"), mock.patch("builtins.print"):
            c = g.pm.Client(Path(d), cap=g.CAP)
            g.collect(Path(d), c)
            out = g.report(Path(d), seen)
        self.assertEqual(c.n, 2 + 4 * 2)
        self.assertEqual((out["verdict"], out["coverage"]), ("PASSA", 1))
        self.assertEqual(out["table"]["2026-10"]["acima"], {"contracts": 2, "volume": 2e6, "volume_1d": 2e6})
        self.assertEqual(out["table"]["2026-12"]["tocar"]["volume"], 1e7)

    def test_refusal_stops(self):
        for code in (401, 403, 429):
            with tempfile.TemporaryDirectory() as d, mock.patch.object(g.pm.Client, "_fetch", lambda c, u, p: (code, "")), mock.patch("builtins.print"), self.assertRaises(SystemExit):
                g.collect(Path(d), g.pm.Client(Path(d), cap=g.CAP))


if __name__ == "__main__":
    unittest.main()
