"""ISTAT education by municipality: parsing on a tiny fixture, no network."""

import unittest
from pathlib import Path

from pipeline.sources.istat_istruzione import TITLES_9PLUS, TITLES_25PLUS, complete, parse

FIXTURE = Path(__file__).parent / "fixtures" / "istat_istruzione_mini.csv"


class ParseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows, cls.derived = parse(FIXTURE.read_text())
        cls.rows = {r["geoid"]: r for r in rows}

    def test_only_municipalities_year_and_totals(self):
        self.assertEqual(sorted(self.rows), ["001001", "001002", "001003"])  # ITC1 (macro-area) dropped
        self.assertEqual(self.rows["001001"]["pop_9plus"], 100)  # not the 2023 or the female row

    def test_age_aggregation(self):
        r = self.rows["001001"]
        self.assertEqual(r["pop_25plus"], 90)  # 40 (rounded) + 30 + 20
        self.assertEqual(r["titles_25plus"]["BL"], 9)
        self.assertEqual(r["titles_25plus"]["ML_RDD"], 12)
        self.assertEqual(r["tertiary_25plus"], 21)
        self.assertAlmostEqual(r["share_tertiary_25plus"], 21 / 90, places=6)

    def test_nine_plus_detail(self):
        r = self.rows["001001"]
        self.assertEqual(r["titles_9plus"]["ML"], 10)
        self.assertEqual(r["titles_9plus"]["RDD"], 2)
        self.assertEqual(r["titles_9plus"]["IL"], 1)
        self.assertIsNone(r["titles_9plus"]["NED"])  # absent cell is null, never 0

    def test_missing_cell_propagates_as_null(self):
        r = self.rows["001002"]
        self.assertIsNone(r["titles_25plus"]["BL"])  # one age class flagged missing
        self.assertIsNone(r["tertiary_25plus"])
        self.assertIsNone(r["share_tertiary_25plus"])
        self.assertEqual(r["pop_25plus"], 45)

    def test_zero_cells_recovered_from_printed_totals(self):
        r = self.rows["001003"]  # every 25+ class: only USE_IF printed, total printed => the rest are exactly 0
        self.assertEqual(r["titles_25plus"], {"NED": 0, "PSE": 0, "LSE": 0, "USE_IF": 30, "BL": 0, "ML_RDD": 0})
        self.assertEqual(r["tertiary_25plus"], 0)
        self.assertEqual(r["share_tertiary_25plus"], 0.0)
        self.assertEqual(r["titles_9plus"]["IL"], 0)  # NED = 0 settles IL and LBNA
        self.assertEqual(self.derived, 5 * 3 + 5 + 4)  # three 25+ classes, then 9+ with IL, LBNA, ML, RDD

    def test_complete(self):
        cell = {"ALL": 10, "NED": 1, "PSE": 2, "LSE": 3, "USE_IF": 4, "ML_RDD": 0}
        self.assertEqual(complete(cell, {"ALL", "NED", "PSE", "LSE", "USE_IF", "BL", "ML_RDD"}), 1)
        self.assertEqual(cell["BL"], 0)  # single absent cell: the residual
        cell = {"ALL": 10, "NED": 1, "PSE": 2}
        self.assertEqual(complete(cell), 0)  # four absent, residual 7: undetermined, stays absent
        self.assertNotIn("LSE", cell)
        with self.assertRaises(ValueError):
            complete({"ALL": 1, "NED": 5})

    def test_title_codes(self):
        self.assertEqual(set(TITLES_25PLUS) - set(TITLES_9PLUS), set())
        self.assertEqual(list(self.rows["001001"]["titles_25plus"]), list(TITLES_25PLUS))


if __name__ == "__main__":
    unittest.main()
