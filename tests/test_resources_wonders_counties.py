"""Risorse (centrali OSM), meraviglie (UNESCO, parchi, atenei) e tabella dei comuni: funzioni pure e check, senza rete."""

import json
import tempfile
import unittest
from pathlib import Path

from pipeline.build import counties, resources, wonders
from pipeline.core.hexgrid import HexGrid


def plant(osm, name, mw, sources, method=None, operator="Enel"):
    return {"osm": osm, "name": name, "operator": operator, "output_mw": mw, "sources": sources,
            "plant_method": method, "lon": 12.0, "lat": 42.0}


class ResourcesTest(unittest.TestCase):
    def test_type_is_first_source(self):
        self.assertEqual(resources.plant_type(plant("way/1", "A", 100, ["gas", "oil"])), "gas_plant")
        self.assertEqual(resources.plant_type(plant("way/2", "B", 100, ["oil", "gas"])), "oil_plant")
        self.assertEqual(resources.plant_type(plant("way/3", "C", 100, ["petrolio"])), "oil_plant")
        self.assertEqual(resources.plant_type(plant("way/4", "D", 100, ["diesel"])), "oil_plant")
        self.assertEqual(resources.plant_type(plant("way/5", "E", 100, ["waste"])), "biomass_plant")

    def test_pumped_storage_and_unknown(self):
        self.assertEqual(resources.plant_type(plant("w/1", "A", 100, ["hydro"], "water-storage")), "hydro")
        self.assertEqual(resources.plant_type(plant("w/2", "B", 100, ["hydro"], "water-pumped-storage")), "pumped_storage")
        self.assertIsNone(resources.plant_type(plant("w/3", "C", 100, ["uranio"])))
        self.assertIsNone(resources.plant_type(plant("w/4", "D", 100, [])))

    def test_dedupe_same_name_same_cell_keeps_largest(self):
        base = {"type": "gas_plant", "cell": 5}
        items = [dict(base, name="Centrale Zeta", name_raw="Centrale Zeta", value=100),
                 dict(base, name="centrale zeta", name_raw="centrale zeta", value=120),
                 dict(base, name="Centrale Zeta", name_raw="Centrale Zeta", value=80, cell=6),
                 dict(base, name="Senza nome (OSM way/9)", name_raw=None, value=60),
                 dict(base, name="Senza nome (OSM way/10)", name_raw=None, value=60)]
        kept, merged = resources.dedupe(items)
        self.assertEqual(sorted(i["value"] for i in kept), [60, 60, 80, 120])
        self.assertEqual(merged, [("centrale zeta", 1)])

    def test_types_carry_license_and_threshold(self):
        for t in resources.types(50.0):
            self.assertIn("ODbL", t["description"])
            self.assertIn("OpenStreetMap", t["description"])
            self.assertIn("50 MW", t["description"])
            self.assertEqual(t["unit"], "MW")
        ids = {t["id"] for t in resources.types(50.0)}
        self.assertFalse(ids & {"oil", "gas"}, "oil/gas are non-additive play ids in pipeline.check")

    def test_summary_sums_values(self):
        items = [{"type": "hydro", "value": 100, "state": "LAZ"}, {"type": "hydro", "value": 50, "state": "LAZ"},
                 {"type": "wind", "value": 70, "state": None}]
        tps = [t for t in resources.types(50.0) if t["id"] in {"hydro", "wind"}]
        s = resources.summarize(items, tps, 0)
        self.assertEqual(s["national"]["hydro"], {"count": 2, "value": 150, "unit": "MW"})
        self.assertEqual(s["states"], {"LAZ": {"hydro": {"count": 2, "value": 150, "unit": "MW"}}})

    def test_check_flags_missing_license(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc = {"license": "boh", "types": [{"id": "hydro", "description": "x", "unit": "MW", "source": "osm_centrali"}],
                   "items": [{"type": "hydro", "name": "A", "cell": 1, "value": 0}]}
            (Path(tmp) / "resources.json").write_text(json.dumps(doc))
            levels = [lv for lv, _ in resources.check(tmp)]
            self.assertIn("NOTE", levels)
            self.assertNotIn("FAIL", levels)
            doc["items"][0]["type"] = "unicorno"
            (Path(tmp) / "resources.json").write_text(json.dumps(doc))
            self.assertIn("FAIL", [lv for lv, _ in resources.check(tmp)])
            self.assertEqual(resources.check(Path(tmp) / "nope"), [("NOTE", "resources.json non costruito (facoltativo)")])


class WondersTest(unittest.TestCase):
    def test_tidy_and_short_names(self):
        self.assertEqual(wonders.tidy("  centro   storico di Roma "), "Centro storico di Roma")
        self.assertEqual(wonders.short_name("Centro storico di Roma, le proprietà della Santa Sede"), "Centro storico di Roma")
        self.assertEqual(wonders.short_name("Verona"), "Verona")
        self.assertTrue(wonders.short_name("Cattedrale, Torre Civica e Piazza Grande, Modena").startswith("Cattedrale, Torre"))
        self.assertLessEqual(len(wonders.short_name("Una denominazione davvero molto lunga senza alcuna virgola")), 35)
        self.assertEqual(wonders.park_short("Parco nazionale dei Monti Sibillini"), "Monti Sibillini")
        self.assertEqual(wonders.park_short("Parco nazionale d'Abruzzo, Lazio e Molise"), "Abruzzo, Lazio e Molise")
        self.assertEqual(wonders.park_short("Parco nazionale dell'Alta Murgia"), "Alta Murgia")

    def test_universities_use_province_code_of_the_city_seat(self):
        cities = [{"id": "258", "seat_code": "058091", "population": 10, "x": 1.0, "y": 2.0, "cell": 7, "states": ["LAZ"]},
                  {"id": "201", "seat_code": "001272", "population": 5, "x": 3.0, "y": 4.0, "cell": 9, "states": ["PIE"]}]
        atenei = [{"code": "05801", "province_istat": "058", "name": "università di roma", "short_name": "Roma", "enrolled": 100,
                   "kind": "Università", "state": True, "seat_city": "ROMA"},
                  {"code": "00101", "province_istat": "001", "name": "Università di Torino", "short_name": "Torino", "enrolled": 300,
                   "kind": "Università", "state": True, "seat_city": "TORINO"},
                  {"code": "09901", "province_istat": "099", "name": "Senza città", "short_name": "X", "enrolled": 900,
                   "kind": "Università", "state": True, "seat_city": "?"}]
        out, skipped = wonders.university_wonders(cities, {"atenei": atenei, "academic_year": "2025/2026"}, n=5)
        self.assertEqual([w["id"] for w in out], ["ateneo-00101", "ateneo-05801"])
        self.assertEqual([w["rank"] for w in out], [1, 2])
        self.assertEqual((out[0]["cell"], out[0]["county"], out[0]["cbsa"], out[0]["state"]), (9, "001272", "201", "PIE"))
        self.assertEqual(out[1]["name"], "Università di roma")
        self.assertEqual(len(skipped), 1)

    def test_unesco_point_skips_foreign_and_falls_back_to_components(self):
        class Fake:
            grid = None

            def __call__(self, lon, lat, rings=2):
                return 0.0, 0.0, (3 if lon < 10 else -1)

        site = {"points": [{"lon": 15.0, "lat": 49.0}], "istat": [],
                "components": [{"istat": ["058091"], "points": [{"lon": 12.0, "lat": 41.0}, {"lon": 8.0, "lat": 44.0}]}]}
        self.assertEqual(wonders._pick_point(Fake(), site)[2:], (3, "componente", ["058091"]))
        self.assertIsNone(wonders._pick_point(Fake(), {"points": [{"lon": 15.0, "lat": 49.0}], "components": []}))

    def test_check_rejects_curated_and_missing_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc = {"version": 1, "sources": ["a"], "rules": [{"id": "landmark", "kind": "landmark", "text": "x", "curated": True}],
                   "wonders": []}
            (Path(tmp) / "wonders.json").write_text(json.dumps(doc))
            self.assertTrue(any(lv == "FAIL" for lv, _ in wonders.check(tmp)))


class CountiesTest(unittest.TestCase):
    def test_nearest_land_is_the_closest_italian_hex(self):
        grid = HexGrid(radius=25.0, cols=6, rows=6)
        owner = [-1] * grid.size
        near, far = grid.index(2, 2), grid.index(4, 2)
        owner[near] = owner[far] = 3
        x, y = grid.center(2, 2)
        self.assertEqual(counties.nearest_land(grid, owner, grid.index(2, 3), x + 4, y + 4), near)
        self.assertEqual(counties.nearest_land(grid, [-1] * grid.size, 0, 0.0, 0.0), -1)

    def test_land_shares_average_over_samples_and_null_without_samples(self):
        world = {"counties": ["a", "b"], "owner": [0, 0, -1], "cover": [1, 1, 1],
                 "county_samples": [[0, 0, 1], [0], []],
                 "pct": {"forest": [60, 30, 99], "crop": [0, 0, 0], "developed": [10, 20, 30]}}
        sums, n = counties.land_shares(world)
        self.assertEqual((n[0], n[1]), (3, 1))
        self.assertAlmostEqual(sums[0]["forest"] / n[0] / 100, (60 * 2 + 30) / 300)
        self.assertEqual(n.get(2, 0), 0)

    def test_check_flags_bad_density_and_order(self):
        cols = ["geoid", "name", "state", "population", "land_km2", "density", "income", "median_age", "growth",
                "bachelors", "forest", "crop", "developed", "cbsa", "cell"]
        row = ["058091", "Roma", "LAZ", 1000, 10.0, 5.0, 1, 40.0, 0.1, 0.2, 0.1, 0.1, 0.1, None, None]
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "counties.json").write_text(json.dumps({"columns": cols, "rows": [row]}))
            msgs = [m for lv, m in counties.check(tmp) if lv == "NOTE"]
            self.assertTrue(any("densità" in m for m in msgs))
            row[5] = 100.0
            (Path(tmp) / "counties.json").write_text(json.dumps({"columns": cols, "rows": [row]}))
            self.assertFalse([1 for lv, m in counties.check(tmp) if lv == "NOTE" and "densità" in m])


if __name__ == "__main__":
    unittest.main()
