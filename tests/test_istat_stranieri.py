"""ISTAT foreign residents (STRASA): parsing and checks on a tiny in-memory zip, no network."""

import io
import unittest
import zipfile

from pipeline.sources.istat_stranieri import read_units, totals, year_of

TITLE = '"Popolazione straniera residente al 1° gennaio 2025 per età e sesso"'
HEADER = '"Codice comune";"Comune";"Età";"Maschi";"Femmine"'


def make_zip(lines: list[str]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("x.csv", "﻿" + "\n".join([TITLE, HEADER, *lines]) + "\n")
    return buf.getvalue()


class StranieriTest(unittest.TestCase):
    def test_totals_from_age_999(self):
        title, units = read_units(make_zip([
            '"001001";"Agliè";0;1;2', '"001001";"Agliè";1;3;0', '"001001";"Agliè";999;4;2',
            '"001002";"Airasca";0;0;0', '"001002";"Airasca";999;0;0',
        ]))
        t = totals(units)
        self.assertEqual(year_of(title), 2025)
        self.assertEqual(t["001001"], {"male": 4, "female": 2, "foreign": 6})
        self.assertEqual(t["001002"]["foreign"], 0)  # published zero, kept as 0

    def test_empty_cell_is_null_not_zero(self):
        _, units = read_units(make_zip(['"001001";"Agliè";0;1;', '"001001";"Agliè";999;1;']))
        t = totals(units)
        self.assertIsNone(t["001001"]["female"])
        self.assertIsNone(t["001001"]["foreign"])

    def test_missing_total_row_is_null(self):
        _, units = read_units(make_zip(['"001001";"Agliè";0;1;2']))
        self.assertIsNone(totals(units)["001001"]["foreign"])

    def test_total_must_match_ages(self):
        _, units = read_units(make_zip(['"001001";"Agliè";0;1;2', '"001001";"Agliè";999;9;9']))
        with self.assertRaises(ValueError):
            totals(units)

    def test_duplicate_age_and_bad_header(self):
        with self.assertRaises(ValueError):
            read_units(make_zip(['"001001";"Agliè";0;1;2', '"001001";"Agliè";0;1;2']))


if __name__ == "__main__":
    unittest.main()
