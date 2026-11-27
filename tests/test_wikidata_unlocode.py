"""Wikidata UN/LOCODE coordinate selection (port item beats locality); no network."""

import unittest

from pipeline.sources.wikidata_unlocode import parse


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


if __name__ == "__main__":
    unittest.main()
