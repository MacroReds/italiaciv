"""ISTAT population (POSAS bulk CSV): parsing and consistency checks, no network."""

import unittest

from pipeline.sources import istat_popolazione as ip

HEAD = ('﻿"Popolazione residente per età, sesso e stato civile al 1° gennaio 2025"\n'
        '"Codice comune";"Comune";"Età";"Celibi";"Totale maschi";"Nubili";"Totale femmine";"Totale"\n')
ROWS = [
    '"001001";"Agliè";0;3;3;2;2;5',
    '"001001";"Agliè";1;1;1;;;',          # empty total cell -> None
    '"001001";"Agliè";100;0;0;1;1;1',
    '"001001";"Agliè";999;4;4;3;3;7',
    '1002;"Airasca";0;2;2;3;3;5',          # numeric code without leading zero
    '1002;"Airasca";999;2;2;3;3;5',
]
TEXT = HEAD + "\n".join(ROWS) + "\n"


class ParseTest(unittest.TestCase):
    def test_parse(self):
        c = ip.parse_csv(TEXT)
        self.assertEqual(set(c), {"001001", "001002"})
        a = c["001001"]
        self.assertEqual((a["total"], a["male"], a["female"]), (7, 4, 3))
        self.assertEqual(len(a["ages"]), 101)
        self.assertEqual((a["ages"][0], a["ages"][1], a["ages"][100], a["ages"][50]), (5, None, 1, None))

    def test_missing_header(self):
        with self.assertRaises(ValueError):
            ip.parse_csv('"titolo"\n"a";"b"\n')

    def test_problems(self):
        c = ip.parse_csv(TEXT)
        self.assertEqual(ip.problems(c), [])  # ages incomplete (None) -> sum not checked; male+female = total
        c["001002"]["male"] = 9
        self.assertEqual(len(ip.problems(c)), 1)
        full = {"X": {"total": 3, "male": 1, "female": 2, "ages": [1, 1, 1] + [0] * 98}}
        self.assertEqual(ip.problems(full), [])
        full["X"]["ages"][0] = 2
        self.assertEqual(len(ip.problems(full)), 1)

    def test_helpers(self):
        self.assertIsNone(ip.sum_known([None, None]))
        self.assertEqual(ip.sum_known([1, None, 2]), 3)
        self.assertTrue(ip.is_municipality("001001"))
        self.assertFalse(ip.is_municipality("1001"))
        m = ip.match_2025({"001001", "999999"}, {"001001", "001002"})
        self.assertEqual((m["match_2025"], m["not_in_2025"], m["missing_vs_2025"]), (1, 1, 1))


if __name__ == "__main__":
    unittest.main()
