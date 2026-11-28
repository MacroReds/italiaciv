"""Wikidata UN/LOCODE coordinate selection (port item beats locality); no network."""

import unittest

from pipeline.sources.wikidata_unlocode import move_to_ports, parse, port_items


def r(q, code, lat, lon, port):
    return {"item": f"http://www.wikidata.org/entity/{q}", "code": code, "lat": lat, "lon": lon, "lab": q,
            "port": port}


class WikidataTest(unittest.TestCase):
    def test_port_item_wins(self):
        out = parse([r("Q1449", "ITGOA", "4.4407222222222E1", "8.9338888888889E0", "false"),
                     r("Q1515803", "ITGOA", "4.440416667E1", "8.90416667E0", "true")])
        self.assertEqual(out["ITGOA"]["qid"], "Q1515803")
        self.assertEqual(out["ITGOA"]["basis"], "port")
        self.assertEqual(out["ITGOA"]["candidates"], 2)
        self.assertAlmostEqual(out["ITGOA"]["lat"], 44.40417, places=5)

    def test_locality_fallback_and_filters(self):
        out = parse([r("Q9", "ITTRS", "4.5650277777778E1", "1.3770277777778E1", "false"),
                     r("Q8", "FRXXX", "1", "1", "false"), r("Q7", "ITNAP", "", "", "false")])
        self.assertEqual(list(out), ["ITTRS"])
        self.assertEqual(out["ITTRS"]["basis"], "locality")


    def test_locality_moves_to_most_described_port_of_its_municipality(self):
        places = {"ITVCE": {"qid": "Q641", "lat": 45.43972, "lon": 12.33194, "basis": "locality"},
                  "ITBRI": {"qid": "Q3519", "lat": 41.12528, "lon": 16.86667, "basis": "locality"}}
        e = "http://www.wikidata.org/entity/"
        rows = [
            {"item": e + "Q1", "lab": "porto di Venezia", "lat": "45.43", "lon": "12.31", "adm": e + "Q641", "sl": "8",
             "cls": e + "Q44782"},
            {"item": e + "Q2", "lab": "Porto Marghera", "lat": "45.45", "lon": "12.25", "adm": e + "Q641", "sl": "2",
             "cls": e + "Q44782"},
            {"item": e + "Q3", "lab": "fermata", "lat": "45.44", "lon": "12.33", "adm": e + "Q641", "sl": "20",
             "cls": e + "Q16938673"},
            {"item": e + "Q4", "lab": "porto romano di Bari", "lat": "41.13", "lon": "16.87", "adm": e + "Q3519",
             "sl": "0", "cls": e + "Q44782"},
        ]
        self.assertEqual(move_to_ports(places, port_items(rows)), 1)
        self.assertEqual(places["ITVCE"]["port_qid"], "Q1")
        self.assertEqual(places["ITVCE"]["basis"], "port_in_municipality")
        self.assertEqual(places["ITVCE"]["locality_point"], {"lat": 45.43972, "lon": 12.33194})
        self.assertEqual(places["ITBRI"]["basis"], "locality")  # no Wikipedia article: not used

    def test_far_port_is_not_the_towns(self):
        places = {"ITXXX": {"qid": "Q9", "lat": 40.0, "lon": 9.0, "basis": "locality"}}
        e = "http://www.wikidata.org/entity/"
        rows = [{"item": e + "Q5", "lab": "x", "lat": "40.2", "lon": "9.0", "adm": e + "Q9", "sl": "5", "cls": e + "Q44782"}]
        self.assertEqual(move_to_ports(places, port_items(rows)), 0)


if __name__ == "__main__":
    unittest.main()
