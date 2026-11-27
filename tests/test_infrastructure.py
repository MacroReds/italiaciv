import json
import unittest

from pipeline.build import infrastructure as inf
from pipeline.core.paths import WEB_DATA


class FakeLoc:
    def place(self, lon, lat):
        return {"x": 0.0, "y": 0.0, "cell": 1, "county": "058091", "cbsa": "258", "state": "LAZ"}


class InfrastructureTests(unittest.TestCase):
    def test_road_class(self):
        self.assertEqual(inf.road_class({"expressway": 1, "type": "Major Highway", "scalerank": 9}), 0)
        self.assertEqual(inf.road_class({"expressway": 0, "type": "Secondary Highway", "scalerank": 4}), 1)
        self.assertIsNone(inf.road_class({"expressway": 0, "type": "Road", "scalerank": 9}))

    def test_ports_ranked_by_cargo_then_passengers(self):
        istat = {"cargo_year": 2025, "ports": [
            {"code": "A", "name": "a", "cargo_t": None, "loaded_t": None, "unloaded_t": None, "passengers": 9.0},
            {"code": "B", "name": "b", "cargo_t": 5.0, "loaded_t": 2.0, "unloaded_t": 3.0, "passengers": None},
            {"code": "C", "name": "c", "cargo_t": None, "loaded_t": None, "unloaded_t": None, "passengers": 50.0},
            {"code": "D", "name": "d", "cargo_t": 1.0, "loaded_t": 1.0, "unloaded_t": None, "passengers": None}]}
        places = {c: {"lat": 41.0, "lon": 12.0} for c in "ABC"}
        ports, dropped = inf.build_ports(FakeLoc(), istat, places)
        self.assertEqual([p["id"] for p in ports], ["B", "C", "A"])
        self.assertEqual([p["rank"] for p in ports], [1, 2, 3])
        self.assertEqual(len(dropped), 1)  # D senza coordinate
        self.assertIsNone(ports[1]["tons"])

    def test_published_file(self):
        path = WEB_DATA / "infrastructure.json"
        if not path.exists():
            self.skipTest("infrastructure.json non costruito")
        self.assertEqual([lv for lv, _ in inf.check(WEB_DATA) if lv == "FAIL"], [])
        doc = json.loads(path.read_text())
        self.assertTrue(all(a["cargo_lbs"] is None and a["hub"] is None for a in doc["airports"]))


if __name__ == "__main__":
    unittest.main()
