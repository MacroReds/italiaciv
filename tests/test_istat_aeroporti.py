"""ISTAT air transport parsing and IATA join with OurAirports coordinates; no network."""

import unittest

from pipeline.sources.istat_aeroporti import parse
from pipeline.sources.ourairports import match_airports
from pipeline.sources.ourairports import parse as parse_coords

COLS = ["FREQ", "REF_AREA", "DATA_TYPE", "ARRIVING_DEPARTING", "AIRPORTS", "AIR_SERVICE_TYPE", "NATION_VECTOR",
        "COUNTRY_PREV_NEXT", "TIME_PERIOD", "OBS_VALUE"]


def row(dt, ap, year, val):
    return dict(zip(COLS, ["A", "IT", dt, "ALL", ap, "ALL", "WORLD", "WORLD", str(year), val]))


NAMES = {"TOTAL": "Totale", "FCO": "Roma-Fiumicino", "AOT": "Aosta", "TTB": "Tortolì"}
ROWS = [row("PASS", "TOTAL", 2025, "60"), row("PASS", "FCO", 2025, "50"), row("PASS", "FCO", 2024, "45"),
        row("T", "FCO", 2025, "7"), row("PASS", "TOTAL", 2024, "50"), row("PASS", "AOT", 2025, "")]

OA = [{"iso_country": "IT", "type": "large_airport", "iata_code": "FCO", "icao_code": "LIRF", "name": "Fiumicino",
       "latitude_deg": "41.8", "longitude_deg": "12.25", "scheduled_service": "yes", "municipality": "Roma"},
      {"iso_country": "IT", "type": "heliport", "iata_code": "AOT", "name": "x", "latitude_deg": "0",
       "longitude_deg": "0"},
      {"iso_country": "US", "type": "large_airport", "iata_code": "TTB", "name": "x", "latitude_deg": "1",
       "longitude_deg": "1"}]


class AirportsTest(unittest.TestCase):
    def test_parse_latest_year(self):
        out = parse(ROWS, NAMES)
        self.assertEqual(out["year"], 2025)
        by = {a["iata"]: a for a in out["airports"]}
        self.assertEqual(by["FCO"]["passengers"], 50)
        self.assertEqual(by["FCO"]["cargo_t"], 7)
        self.assertIsNone(by["FCO"]["flights"])
        self.assertIsNone(by["AOT"]["passengers"])       # empty value is null, not 0
        self.assertIsNone(by["TTB"]["passengers"])       # absent in the year
        self.assertEqual(out["airports"][0]["iata"], "FCO")
        self.assertNotIn("TOTAL", by)

    def test_unknown_code_fails(self):
        with self.assertRaises(ValueError):
            parse(ROWS + [row("PASS", "ZZZ", 2025, "1")], NAMES)

    def test_join_by_code_only(self):
        coords = parse_coords(OA)["airports"]
        self.assertEqual(list(coords), ["FCO"])           # heliport and foreign records dropped
        joined, missing = match_airports(parse(ROWS, NAMES)["airports"], coords)
        by = {a["iata"]: a for a in joined}
        self.assertEqual((by["FCO"]["lat"], by["FCO"]["icao"]), (41.8, "LIRF"))
        self.assertIsNone(by["AOT"]["lat"])
        self.assertEqual(set(missing), {"AOT", "TTB"})


if __name__ == "__main__":
    unittest.main()
