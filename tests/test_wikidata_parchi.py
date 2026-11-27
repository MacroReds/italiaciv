"""National parks from Wikidata: the area rule, no network."""

import unittest

from pipeline.sources.wikidata_parchi import build_parks, choose_area

E = "http://www.wikidata.org/entity/"
PREF = "http://wikiba.se/ontology#PreferredRank"
NORM = "http://wikiba.se/ontology#NormalRank"


def row(q, euap, m2=None, rank=NORM, t=None, coord="Point(10.0 44.0)", it="Parco"):
    r = {"item": {"value": E + q}, "euap": {"value": euap}, "it": {"value": it}, "coord": {"value": coord}}
    if m2 is not None:
        r["m2"] = {"value": str(m2)}
        r["rank"] = {"value": rank}
    if t:
        r["t"] = {"value": t}
    return r


class ChooseAreaTest(unittest.TestCase):
    def test_agreeing_statements_take_latest(self):
        a, c = choose_area([(697.0, False, ""), (697.22, False, "2020-01-01T00:00:00Z")])
        self.assertEqual((a, c), (697.22, [697.0, 697.22]))

    def test_preferred_rank_wins(self):
        a, _ = choose_area([(100.0, False, ""), (200.0, True, "")])
        self.assertEqual(a, 200.0)

    def test_conflict_is_null_with_candidates(self):
        a, c = choose_area([(597.41, False, ""), (1307.34, False, "")])
        self.assertIsNone(a)
        self.assertEqual(c, [597.41, 1307.34])

    def test_unit_error_is_null(self):
        a, c = choose_area([(0.17021, False, "")])
        self.assertIsNone(a)
        self.assertEqual(c, [0.17])  # candidates rounded to 3 decimals

    def test_no_statement_is_null_not_zero(self):
        self.assertEqual(choose_area([]), (None, []))


class BuildParksTest(unittest.TestCase):
    def test_rows_grouped_by_euap_code(self):
        rows = [row("Q1", "EUAP0001", 496_800_000), row("Q1", "EUAP0001", 496_800_000, rank=PREF),
                row("Q2", "EUAP0002"), row("Q3", "not-a-code", 1)]
        parks = {p["euap"]: p for p in build_parks(rows)}
        self.assertEqual(sorted(parks), ["EUAP0001", "EUAP0002"])  # the malformed code is not a join key
        self.assertEqual(parks["EUAP0001"]["area_km2"], 496.8)
        self.assertIsNone(parks["EUAP0002"]["area_km2"])
        self.assertEqual((parks["EUAP0001"]["lon"], parks["EUAP0001"]["lat"]), (10.0, 44.0))

    def test_missing_coordinate_is_null(self):
        r = row("Q9", "EUAP0009")
        del r["coord"]
        p = build_parks([r])[0]
        self.assertIsNone(p["lon"])
        self.assertIsNone(p["lat"])


if __name__ == "__main__":
    unittest.main()
