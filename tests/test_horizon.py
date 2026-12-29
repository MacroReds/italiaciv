"""build/horizon.py: sums of an area, the rate, Italy with the unmatched money, and the published numbers adding up."""

import json
import unittest
from pathlib import Path
from unittest import mock

from pipeline.build import horizon

WEB_DATA = Path(__file__).parent.parent / "web" / "data"
KINDS = ("public", "company", "sme", "other")


def part(**cells):
    return {p: {k: cells.get(f"{p}_{k}", [0, 0]) for k in KINDS} for p in ("h2020", "he")}


DATA = {
    "date": "2026-11-27",
    "comuni": {"A": part(h2020_public=[2, 100.4], he_sme=[1, 50.4]), "B": part(h2020_public=[1, 10.4])},
    "italia": part(h2020_public=[4, 1110.8], he_sme=[1, 50.4]),
    "coverage": {"eur_share": 0.1388, "rows_share": 0.8, "unmatched_eur": 1000.0},
}


class Horizon(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(horizon, "_data", return_value=DATA)
        p.start()
        self.addCleanup(p.stop)

    def test_an_area_is_the_sum_of_its_comuni(self):
        t = horizon.totals(["B", "A", "Z"], 10)
        self.assertEqual((t["horizon_n"], t["horizon_eur"], t["horizon_pc"]), (4, 161, 16.12))
        self.assertEqual(t["horizon_split"]["h2020"]["public"], [3, 111])
        self.assertEqual(t["horizon_split"]["he"]["sme"], [1, 50])

    def test_a_comune_without_funds_is_zero_not_null(self):
        t = horizon.totals(["Z"], 10)
        self.assertEqual((t["horizon_n"], t["horizon_eur"], t["horizon_pc"]), (0, 0, 0))

    def test_no_residents_no_rate(self):
        self.assertIsNone(horizon.totals(["A"], None)["horizon_pc"])

    def test_italy_includes_what_is_in_no_comune(self):
        t = horizon.italy(100)
        self.assertEqual((t["horizon_n"], t["horizon_eur"], t["horizon_pc"]), (5, 1161, 11.61))


@unittest.skipUnless((WEB_DATA / "horizon.json").exists(), "web/data non costruito")
class PublishedHorizon(unittest.TestCase):
    def test_everything_adds_up(self):
        load = lambda n: json.loads((WEB_DATA / n).read_text())
        doc, nation = load("counties.json"), load("nation.json")
        ix = {c: i for i, c in enumerate(doc["columns"])}
        rows = {r[0]: r for r in doc["rows"]}
        it, note = nation["nation"], nation["horizon_note"]
        for key in ("horizon_n", "horizon_eur"):
            comuni = sum(r[ix[key]] for r in doc["rows"])
            for areas in (load("cities.json"), load("states.json")):
                self.assertAlmostEqual(sum(a[key] for a in areas), comuni, delta=1200)  # euros rounded one by one
        self.assertAlmostEqual(it["horizon_eur"] - sum(r[ix["horizon_eur"]] for r in doc["rows"]),
                               note["coverage"]["unmatched_eur"], delta=1200)
        detail = load("horizon.json")["comuni"]
        self.assertEqual(set(detail), {g for g, r in rows.items() if r[ix["horizon_n"]] or r[ix["horizon_eur"]]})
        for g, d in detail.items():
            cells = [c for prog in d.values() for c in prog.values()]
            self.assertEqual(sum(c[0] for c in cells), rows[g][ix["horizon_n"]], g)
            self.assertAlmostEqual(sum(c[1] for c in cells), rows[g][ix["horizon_eur"]], delta=5, msg=g)


if __name__ == "__main__":
    unittest.main()
