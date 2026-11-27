"""OSM power plants: capacity parsing and the 50 MW threshold, no network."""

import unittest

from pipeline.sources.osm_centrali import MIN_MW, build_plants, parse_mw, query_url, split_sources


class ParseMwTest(unittest.TestCase):
    def test_units(self):
        self.assertEqual(parse_mw("450 MW"), 450.0)
        self.assertEqual(parse_mw("1.2 GW"), 1200.0)
        self.assertEqual(parse_mw("1.225 GW"), 1225.0)
        self.assertEqual(parse_mw("20000 kW"), 20.0)
        self.assertEqual(parse_mw("60000000"), 60.0)  # no unit = watts
        self.assertEqual(parse_mw("3.5MW"), 3.5)

    def test_decimal_comma_one_or_two_digits(self):
        self.assertEqual(parse_mw("107,5 MW"), 107.5)

    def test_unreadable_is_none_not_zero(self):
        for v in ["yes", "no", "small_installation", "300 MW;200 MW", "100-200 MW", "1,122 MW", "11 MWp", "", None]:
            self.assertIsNone(parse_mw(v), v)

    def test_split_sources(self):
        self.assertEqual(split_sources("Gas; oil"), ["gas", "oil"])
        self.assertEqual(split_sources(None), [])

    def test_query_is_overpass_get(self):
        self.assertTrue(query_url().startswith("https://overpass-api.de/api/interpreter?data="))


class BuildPlantsTest(unittest.TestCase):
    def els(self):
        return [
            {"type": "way", "id": 1, "center": {"lat": 40.5, "lon": 18.0},
             "tags": {"name": "Big", "plant:output:electricity": "2640 MW", "plant:source": "coal"}},
            {"type": "node", "id": 2, "lat": 45.0, "lon": 9.0,
             "tags": {"plant:output:electricity": "50 MW", "plant:source": "hydro;solar"}},   # exactly at the threshold
            {"type": "node", "id": 3, "lat": 45.1, "lon": 9.1, "tags": {"plant:output:electricity": "49.9 MW"}},
            {"type": "node", "id": 4, "lat": 45.2, "lon": 9.2, "tags": {"plant:output:electricity": "yes"}},
            {"type": "node", "id": 5, "lat": 45.3, "lon": 9.3, "tags": {"plant:output:electricity": "ab MW"}},
            {"type": "relation", "id": 6, "tags": {"plant:output:electricity": "100 MW"}},      # no centre
        ]

    def test_threshold_and_counts(self):
        plants, dropped = build_plants(self.els())
        self.assertEqual([p["osm"] for p in plants], ["way/1", "node/2"])  # largest first
        self.assertEqual(dropped, {"output_yes": 1, "unreadable_output": 1, "below_threshold": 1, "no_position": 1})
        self.assertEqual(MIN_MW, 50.0)

    def test_fields(self):
        plants, _ = build_plants(self.els())
        big, small = plants
        self.assertEqual((big["lon"], big["lat"], big["output_mw"]), (18.0, 40.5, 2640.0))
        self.assertEqual(small["sources"], ["hydro", "solar"])
        self.assertIsNone(small["name"])  # missing name stays null


if __name__ == "__main__":
    unittest.main()
