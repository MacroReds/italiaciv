"""build/hightech.py: employees in Eurostat's high-tech divisions, from ASIA."""

import unittest
from unittest import mock

from pipeline.build import hightech as ht

ASIA = {"year": 2024, "counties": {
    "A": {"addetti": {"0010": 100.0, "21": 10.0, "26": 5.25, "62": 4.75, "72": None, "47": 80.0}},
    "B": {"addetti": {"0010": 300.0, "47": 300.0}},          # no high-tech row at all = 0, not missing
    "C": {"addetti": {"0010": 0.0}},                         # nobody employed: no share
}}


class HighTech(unittest.TestCase):
    def setUp(self):
        ht._counties.cache_clear()
        p = mock.patch.object(ht, "load_interim", return_value=ASIA)
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(ht._counties.cache_clear)

    def test_divisions_are_eurostats(self):
        self.assertEqual(ht.DIVISIONS, ("21", "26", "59", "60", "61", "62", "63", "72"))

    def test_absent_division_is_zero(self):
        self.assertEqual(ht.totals(["A"]), {"hightech_n": 20.0, "asia_n": 100.0, "hightech": 0.2})
        self.assertEqual(ht.totals(["B"]), {"hightech_n": 0.0, "asia_n": 300.0, "hightech": 0.0})

    def test_no_employees_no_share(self):
        self.assertEqual(ht.totals(["C"]), {"hightech_n": 0.0, "asia_n": 0.0, "hightech": None})

    def test_area_is_a_ratio_of_sums(self):
        self.assertEqual(ht.totals(["A", "B", "C"])["hightech"], 0.05)  # 20 ÷ 400, not the mean of 20% and 0%

    def test_missing_total_is_an_error(self):
        with mock.patch.dict(ASIA["counties"], {"D": {"addetti": {"0010": None}}}):
            with self.assertRaises(ValueError):
                ht.totals(["D"])


if __name__ == "__main__":
    unittest.main()
