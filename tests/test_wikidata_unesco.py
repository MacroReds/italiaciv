"""UNESCO sites from Wikidata: grouping of the SPARQL rows, no network."""

import unittest
from pathlib import Path

from pipeline.sources.wikidata_unesco import build_sites, parse_point, query_url, unesco_number

E = "http://www.wikidata.org/entity/"


def lit(v):
    return {"type": "literal", "value": v}


def uri(q):
    return {"type": "uri", "value": E + q}


class HelpersTest(unittest.TestCase):
    def test_unesco_number_strips_suffix(self):
        self.assertEqual(unesco_number("1024rev"), "1024")
        self.assertEqual(unesco_number("174quater"), "174")
        self.assertEqual(unesco_number("726bis"), "726")
        self.assertIsNone(unesco_number("abc"))

    def test_parse_point(self):
        self.assertEqual(parse_point("Point(12.5325 41.841389)"), (12.5325, 41.841389))
        self.assertIsNone(parse_point(None))
        self.assertIsNone(parse_point("Point(200 41)"))  # impossible longitude
        self.assertIsNone(parse_point("garbage"))

    def test_query_is_a_get_url(self):
        self.assertTrue(query_url("SELECT ?x WHERE { }").startswith("https://query.wikidata.org/sparql?format=json&query="))


class BuildSitesTest(unittest.TestCase):
    def setUp(self):
        self.sites = [
            # two items share UNESCO id 1708: the one with coordinates (higher Q number!) must win
            {"item": uri("Q129503044"), "unesco": lit("1708"), "it": lit("Via Appia. Regina Viarum")},
            {"item": uri("Q189417"), "unesco": lit("1708"), "coord": lit("Point(12.5325 41.841389)"), "it": lit("via Appia")},
            # serial site with a revision suffix and two coordinates
            {"item": uri("Q18649472"), "unesco": lit("1024rev"), "coord": lit("Point(15.0869 37.5022)"), "it": lit("Val di Noto")},
            {"item": uri("Q18649472"), "unesco": lit("1024rev"), "coord": lit("Point(14.5122 37.2397)"), "it": lit("Val di Noto")},
            # transnational site whose main point is abroad
            {"item": uri("Q156011"), "unesco": lit("1133ter"), "coord": lit("Point(15.0 49.0)"), "en": lit("Beech forests")},
            {"item": uri("Q156011"), "unesco": lit("1133"), "coord": lit("Point(15.0 49.0)"), "en": lit("Beech forests")},
        ]
        self.comuni = [
            {"item": uri("Q189417"), "code": lit("058091")},
            {"item": uri("Q189417"), "code": lit("074001")},
        ]
        self.components = [
            {"item": uri("Q156011"), "part": uri("Q999"), "coord": lit("Point(14.0 42.0)"), "it": lit("Faggeta"),
             "code": lit("066001")},
            {"item": uri("Q156011"), "part": uri("Q999"), "coord": lit("Point(14.0 42.0)"), "it": lit("Faggeta"),
             "code": lit("066001")},  # duplicate row from the join
        ]
        self.out = {s["unesco_id"]: s for s in build_sites(self.sites, self.comuni, self.components)}

    def test_one_record_per_unesco_number(self):
        self.assertEqual(sorted(self.out), ["1024", "1133", "1708"])

    def test_main_item_has_coordinates(self):
        s = self.out["1708"]
        self.assertEqual(s["qid"], "Q189417")
        self.assertEqual(s["wikidata_ids"], ["Q189417", "Q129503044"])
        self.assertEqual(s["points"], [{"lon": 12.5325, "lat": 41.841389}])
        self.assertEqual(s["istat"], ["058091", "074001"])

    def test_serial_site_keeps_every_point_and_raw_ids(self):
        s = self.out["1024"]
        self.assertEqual(len(s["points"]), 2)
        self.assertEqual(s["unesco_id_raw"], ["1024rev"])
        self.assertEqual(s["istat"], [])  # unknown stays empty, never guessed

    def test_components_deduplicated_and_attached(self):
        s = self.out["1133"]
        self.assertEqual(len(s["components"]), 1)
        c = s["components"][0]
        self.assertEqual((c["qid"], c["istat"], c["points"]), ("Q999", ["066001"], [{"lon": 14.0, "lat": 42.0}]))
        self.assertEqual(s["name"], "Beech forests")  # no Italian label: English fallback


class RawFilesTest(unittest.TestCase):
    def test_no_hand_typed_data_files(self):
        # the source module holds queries and rules only
        src = (Path(__file__).parent.parent / "pipeline/sources/wikidata_unesco.py").read_text()
        self.assertNotIn("Colosseo", src)


if __name__ == "__main__":
    unittest.main()
