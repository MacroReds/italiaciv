"""ISTAT maritime parsing (port codes, units, aggregates) on a small inline fixture; no network."""

import unittest

from pipeline.sources.istat_porti import parse

H = ("DATAFLOW,FREQ,REF_AREA,DATA_TYPE,NAVIGATION_TRTYPE,PORT_EMB_DISEMB,TYPE_OF_CARGO,GOODS_TRANSPORT_NSTR,"
     "GOODS_TRANSPORT_NST_2007,COUNTRY_PREV_NEXT,TIME_PERIOD,OBS_VALUE,OBS_STATUS")


def row(dt, port, year, val, nav="ALL", cargo="ALL", status=""):
    return dict(zip(H.split(","), ["x", "A", "IT", dt, nav, port, cargo, "ALL", "ALL", "WORLD", str(year), val, status]))


NAMES = {"ITGOA": "Genova", "ITNAP": "Napoli", "ITCLF": "Carloforte", "IT888_T": "Altri porti", "IT001": "Ischia",
         "ALL": "tutte le voci"}
CARGO = [row("GH", "ALL", 2025, "100"), row("GH", "ITGOA", 2025, "60"), row("GH", "ITGOA", 2024, "55"),
         row("GH", "IT888_T", 2025, "40"), row("GHL", "ITGOA", 2025, "20"), row("GHU", "ITGOA", 2025, "40"),
         row("GH", "ITGOA", 2025, "9", nav="INT"), row("GH", "ITGOA", 2025, "9", cargo="CTN")]  # other slices ignored
PAX = [row("PAX", "ALL", 2025, "50"), row("PAX", "ITNAP", 2025, "11"), row("PAX", "ITCLF", 2025, "", status="c"),
       row("PAX", "IT001", 2025, "5")]


class IstatPortiTest(unittest.TestCase):
    def setUp(self):
        self.out = parse(CARGO, PAX, NAMES)
        self.by = {p["code"]: p for p in self.out["ports"]}

    def test_latest_year_and_units(self):
        self.assertEqual(self.out["cargo_year"], 2025)
        self.assertEqual(self.by["ITGOA"]["cargo_t"], 60000)      # thousands -> units
        self.assertEqual(self.by["ITGOA"]["loaded_t"], 20000)
        self.assertEqual(self.by["ITNAP"]["passengers"], 11000)

    def test_missing_is_null_never_zero(self):
        self.assertIsNone(self.by["ITGOA"]["passengers"])
        self.assertIsNone(self.by["ITNAP"]["cargo_t"])
        self.assertIsNone(self.by["ITCLF"]["passengers"])         # confidential ('c') row

    def test_aggregates_are_not_ports(self):
        self.assertEqual(sorted(self.by), ["ITCLF", "ITGOA", "ITNAP"])
        self.assertEqual({a["code"] for a in self.out["aggregates"]}, {"IT888_T", "IT001"})

    def test_sorted_by_cargo_nulls_last(self):
        self.assertEqual(self.out["ports"][0]["code"], "ITGOA")

    def test_unknown_code_fails(self):
        with self.assertRaises(ValueError):
            parse(CARGO + [row("GH", "ITXXX", 2025, "1")], PAX, NAMES)


if __name__ == "__main__":
    unittest.main()
