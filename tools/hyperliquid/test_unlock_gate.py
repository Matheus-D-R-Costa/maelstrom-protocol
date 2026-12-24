import json
import unittest

from tools.hyperliquid import unlock_gate as ug

D = ug.day(2025, 6)


def cliff(d, n, who="Team", **kw):
    return {"description": "A cliff of {tokens[0]} tokens was unlocked from " + who + " on {timestamp}",
            "timestamp": d * 86400, "noOfTokens": [n], **kw}


def page(*projects):
    return ('<script id="__NEXT_DATA__" type="application/json">'
            + json.dumps({"props": {"pageProps": {"data": list(projects)}}}) + "</script>")


def proj(sym, events, circ=1000.0):
    return {"tSymbol": sym, "name": sym, "circSupply": circ, "events": events, "tPrice": 9}


class GateTests(unittest.TestCase):
    def test_parse_filters(self):
        linear = {"description": "Linear unlock was increased", "timestamp": D * 86400, "noOfTokens": [0, 5]}
        p = ug.parse(page(proj("abc", [cliff(D, 10), linear, cliff(D, 99, "Treasury", category="noncirculating")]),
                          proj("DUP", []), proj("dup", [])))
        self.assertEqual(p, {"ABC": {"name": "abc", "circ": 1000.0, "events": [(D, 10.0, True)]}})
        self.assertIsNone(ug.parse("<html>cortado"))
        self.assertIsNone(ug.parse(page(proj("ABC", []))))

    def test_merge_and_ticker(self):
        self.assertEqual(ug.merged([(D, 10, True), (D + 3, 15, False), (D + 9, 5, True)], 1000), [(D, .025), (D + 9, .005)])
        self.assertEqual((ug.norm("kPEPE"), ug.norm("BTC")), ("PEPE", "BTC"))

    def test_only_known_before_and_listed(self):
        perps = {"ABC": set(range(D - 60, D + 200))}
        early = {"ABC": {"name": "a", "circ": 1000.0, "events": [(D, 50.0, True), (D + 40, 50.0, True)]}}
        late = {"ABC": {"name": "a", "circ": 1000.0, "events": [(D, 50.0, True), (D + 25, 50.0, False), (D + 40, 10.0, True)]}}
        ev = ug.count({D - 30: early, D + 20: late}, perps)
        self.assertEqual([e["day"] for e in ev], [D])          # D+25 só soube 5 dias antes; D+40 encolheu para 1%
        self.assertEqual(ug.count({D - 5: early}, perps)[0]["day"], D + 40)
        self.assertEqual(ug.count({D - 30: early}, {"ABC": set(range(D - 5, D + 9))}), [])

    def test_independent_and_coverage(self):
        self.assertEqual(ug.independent([{"sym": "A", "day": d} for d in (0, 10, 30, 70)]), 3)
        self.assertEqual(ug.coverage(list(range(ug.START - 30, ug.END, 60))), [])
        self.assertIn("2025-06", ug.coverage([ug.START - 5]))


if __name__ == "__main__":
    unittest.main()
