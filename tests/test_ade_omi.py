"""ade_omi (OMI quotations) and build/omi.py: parsing, geometry assignment, weighted means, nulls, on made-up data."""

import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from pipeline.build.comuni import Omi
from pipeline.build.omi import assign_sections, dist_to_rings_m, midpoint, weighted
from pipeline.core.geo import Shape
from pipeline.sources import ade_omi
from pipeline.sources.ade_omi import (AdeOmi, com_omi, decode_ring, encode_ring, housing_range, parse_number,
                                      read_kml, read_table)

VALUES = (
    "Quotazioni Immobiliari : Valori di Mercato - Semestre 2026/1 - elaborazione del 15-OTT-26\n"
    "Area_territoriale;Regione;Prov;Comune_ISTAT;Comune_cat;Sez;Comune_amm;Comune_descrizione;Fascia;Zona;LinkZona;"
    "Cod_Tip;Descr_Tipologia;Stato;Stato_prev;Compr_min;Compr_max;Sup_NL_compr;Loc_min;Loc_max;Sup_NL_loc;\n"
    "NORD-OVEST;PIEMONTE;AL;1006003;A2AA; ;A182;ALESSANDRIA;B;B1;AL00000001;20;Abitazioni civili;NORMALE;P;540;810;L;4,9;7,3;L;\n"
    "NORD-OVEST;PIEMONTE;AL;1006003;A2AA; ;A182;ALESSANDRIA;B;B1;AL00000001;13;Box;NORMALE;P;600;900;L;4,4;6,6;L;\n"
    "NORD-OVEST;PIEMONTE;AL;1006003;A2AA; ;A182;ALESSANDRIA;B;B1;AL00000001;20;Abitazioni civili;OTTIMO;P;900;1200;L;7;9;L;\n"
    "NORD-OVEST;PIEMONTE;AL;1006003;A2AA; ;A182;ALESSANDRIA;C;C1;AL00000003;20;Abitazioni civili;NORMALE;P;400;0;L;;;L;\n"
    "NORD-OVEST;PIEMONTE;AL;1006003;A2AA; ;A182;ALESSANDRIA;D;D1;AL00000004;21;Abitazioni di tipo economico;NORMALE;P;300;500;L;2;3;L;\n"
)
ZONES = (
    "Quotazioni Immobiliari : Informazioni di Zona OMI - Semestre 2026/1 - elaborazione del 15-OTT-26\n"
    "Area_territoriale;Regione;Prov;Comune_ISTAT;Comune_cat;Sez;Comune_amm;Comune_descrizione;Fascia;Zona_Descr;Zona;LinkZona;"
    "Cod_tip_prev;Descr_tip_prev;Stato_prev;Microzona;\n"
    "NORD-OVEST;PIEMONTE;AL;1006003;A2AA; ;A182;ALESSANDRIA;B;'CENTRO';B1;AL00000001;20;Abitazioni civili;N;0;\n"
    "NORD-OVEST;PIEMONTE;AL;1006003;A2AA; ;A182;ALESSANDRIA;C;'ESPANSIONE';C1;AL00000003;20;Abitazioni civili;N;0;\n"
    "NORD-OVEST;PIEMONTE;AL;1006003;A2AA; ;A182;ALESSANDRIA;D;'INDUSTRIA';D1;AL00000004;20;Abitazioni civili;N;0;\n"
)


def placemark(cat, zona, *rings):
    body = "".join(
        "<Polygon><outerBoundaryIs><LinearRing><coordinates>"
        + " ".join(f"{x},{y},0" for x, y in r) + "</coordinates></LinearRing></outerBoundaryIs></Polygon>" for r in rings)
    return (f"<Placemark><name>X - Zona OMI {zona}</name><ExtendedData><Data name=\"LINKZONA\"><value></value></Data>"
            f"<Data name=\"CODCOM\"><value>{cat}</value></Data><Data name=\"CODZONA\"><value>{zona}</value></Data>"
            f"</ExtendedData><MultiGeometry>{body}</MultiGeometry></Placemark>")


def kml(*placemarks):
    return ('<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document>'
            + "".join(placemarks) + "</Document></kml>").encode()


def square(x0, y0, x1, y1):
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0), (x0, y0)]


class ParsingTest(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual(parse_number("4,9"), 4.9)
        self.assertEqual(parse_number("4700"), 4700.0)
        self.assertEqual(parse_number("1.234,5"), 1234.5)
        for empty in ("", " ", "0", "0,0", None, "n.d."):
            self.assertIsNone(parse_number(empty))

    def test_table_skips_the_title_and_the_trailing_semicolon(self):
        rows = read_table(VALUES.encode())
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0]["Zona"], "B1")
        self.assertEqual(rows[0]["Loc_min"], "4,9")
        self.assertNotIn("", rows[0])  # the empty last column of "...;L;" is dropped

    def test_range_needs_both_bounds(self):
        rows = read_table(VALUES.encode())
        self.assertEqual(housing_range(rows[0], "Compr_min", "Compr_max"), (540.0, 810.0))
        self.assertEqual(housing_range(rows[0], "Loc_min", "Loc_max"), (4.9, 7.3))
        self.assertEqual(housing_range(rows[3], "Compr_min", "Compr_max"), (None, None))  # max is 0
        self.assertEqual(housing_range(rows[3], "Loc_min", "Loc_max"), (None, None))

    def test_municipal_code_of_the_odd_rows(self):
        self.assertEqual(com_omi("1006003", "PIEMONTE"), "006003")
        self.assertEqual(com_omi("12058091", "LAZIO"), "058091")
        self.assertEqual(com_omi("20092009", "SARDEGNA"), "092009")
        self.assertEqual(com_omi("16191", "PIEMONTE"), "006191")  # lost zeros
        self.assertEqual(com_omi("1878157", "CALABRIA"), "078157")
        self.assertEqual(com_omi("38028", "EMILIA-ROMAGNA"), "038028")  # lost the region
        self.assertIsNone(com_omi("", "PUGLIA"))

    def test_ring_roundtrip_drops_only_duplicates(self):
        pts = [(12.12345, 41.5), (12.12345, 41.5), (12.12355, 41.5001), (12.1, 41.49999), (12.12345, 41.5)]
        flat = encode_ring(pts)
        self.assertEqual(decode_ring(flat), [(12.12345, 41.5), (12.12355, 41.5001), (12.1, 41.49999), (12.12345, 41.5)])
        self.assertIsNone(encode_ring([(12.0, 41.0), (12.0, 41.0), (12.1, 41.0)]))

    def test_kml_zone_ids_and_rings(self):
        outer, hole = square(10, 40, 11, 41), square(10.4, 40.4, 10.6, 40.6)
        data = kml(placemark("A182", "B1", outer, hole), placemark("A182", "C1", square(11, 40, 12, 41)))
        zs, repaired, dropped = read_kml(data)
        self.assertFalse(repaired)
        self.assertEqual([(c, z, len(r)) for c, z, r in zs], [("A182", "B1", 2), ("A182", "C1", 1)])
        self.assertEqual(decode_ring(zs[0][2][1])[0], (10.4, 40.4))
        self.assertEqual(dropped, [])

    def test_kml_with_an_invalid_byte_is_repaired(self):
        data = kml(placemark("A182", "B1", square(10, 40, 11, 41))).replace(b"X - Zona", b"FI\xbf - Zona")
        zs, repaired, _ = read_kml(data)
        self.assertTrue(repaired)
        self.assertEqual(zs[0][1], "B1")

    def test_ring_entirely_outside_italy_is_dropped_and_reported(self):
        data = kml(placemark("D903", "R1", square(2.9, 30.7, 2.95, 30.8), square(10, 40, 11, 41)))
        zs, _, dropped = read_kml(data)
        self.assertEqual(dropped, [("D903", "R1", 5)])
        self.assertEqual(len(zs[0][2]), 1)

    def test_ring_partly_outside_is_an_error(self):
        with self.assertRaises(ValueError):
            read_kml(kml(placemark("D903", "R1", [(10, 40), (2.9, 40), (11, 41), (10, 40)])))


class ProcessTest(unittest.TestCase):
    def make(self, tmp, values=VALUES, zones=ZONES, kmls=None):
        kmls = kmls if kmls is not None else {"A182": kml(
            placemark("A182", "B1", square(8, 44, 9, 45)), placemark("A182", "C1", square(9, 44, 10, 45)),
            placemark("A182", "D1", square(10, 44, 11, 45)), placemark("A182", "Z9", square(11, 44, 12, 45)))}
        path = Path(tmp) / ade_omi.ZIP_NAME
        with zipfile.ZipFile(path, "w") as z:
            z.writestr(ade_omi.VALUES_CSV, values)
            z.writestr(ade_omi.ZONES_CSV, zones)
            for k, v in kmls.items():
                z.writestr(f"{k}.kml", v)

        class Tmp(AdeOmi):
            raw_dir = Path(tmp)
        return Tmp()

    def test_only_normal_civil_housing_and_nulls(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.make(tmp).process()
        z = {r[0]: r for r in out["zones"]}
        col = {c: i for i, c in enumerate(out["columns"])}
        b1 = z["AL00000001"]
        self.assertEqual([b1[col[k]] for k in ("home_min", "home_max", "rent_min", "rent_max")], [540.0, 810.0, 4.9, 7.3])
        self.assertEqual(b1[col["com_omi"]], "006003")
        c1 = z["AL00000003"]  # purchase max is 0, no rent: nothing, not a half range
        self.assertEqual([c1[col[k]] for k in ("home_min", "home_max", "rent_min", "rent_max")], [None] * 4)
        d1 = z["AL00000004"]  # only "Abitazioni di tipo economico": no fallback to other types
        self.assertEqual([d1[col[k]] for k in ("home_min", "rent_min")], [None, None])
        z9 = z["A182.Z9"]  # in the KML only
        self.assertEqual(z9[col["home_min"]], None)
        cov = out["coverage"]
        self.assertEqual((cov["zones_in_interim"], cov["zones_with_home_value"], cov["zones_with_rent_value"]), (4, 1, 1))
        self.assertEqual(cov["kml_zones_not_in_zone_table"], 1)
        self.assertEqual(cov["zones_no_housing_normal"], 2)  # D1 (only another type) and the KML-only Z9
        self.assertEqual(cov["anomalies"]["home_half_range"], 1)

    def test_two_normal_rows_for_one_zone_fail(self):
        dup = VALUES + VALUES.splitlines()[2] + "\n"
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                self.make(tmp, values=dup).process()

    def test_missing_file_explains_how_to_get_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            class Tmp(AdeOmi):
                raw_dir = Path(tmp)
            with self.assertRaises(FileNotFoundError) as cm:
                Tmp().fetch()
            self.assertIn("area riservata", str(cm.exception))
            self.assertIn(ade_omi.ZIP_NAME, str(cm.exception))


class AssignmentTest(unittest.TestCase):
    def test_points_go_to_the_zone_that_contains_them(self):
        shapes = [Shape([square(0, 0, 1, 1)]), Shape([square(1, 0, 2, 1)]),
                  Shape([square(0, 0, 2, 1), square(0.4, 0.4, 0.6, 0.6)])]  # third has a hole
        hits = assign_sections(iter(shapes), [(0.5, 0.5), (1.5, 0.5), (0.1, 0.1), (5, 5)])
        self.assertEqual(hits, [[0], [1, 2], [0, 2], []])  # (0.5, 0.5) is in the hole of zone 2

    def test_distance_to_an_outline_in_metres(self):
        ring = square(10.0, 45.0, 10.01, 45.01)
        d = dist_to_rings_m(10.0, 45.0005, [ring])
        self.assertAlmostEqual(d, 0.0, places=3)
        d = dist_to_rings_m(9.999, 45.005, [ring])  # 0.001° of longitude at 45° ≈ 78.6 m
        self.assertAlmostEqual(d, 78.6, delta=1.0)
        self.assertEqual(dist_to_rings_m(10.0, 45.0, []), float("inf"))

    def test_midpoint_and_weighted_mean(self):
        self.assertEqual(midpoint(540.0, 810.0), 675.0)
        self.assertIsNone(midpoint(None, 810.0))
        # zone A 1000 €/m² with 30 residents, zone B 2000 with 10, zone C without value with 60: C weighs nothing
        self.assertEqual(weighted([(1000, 30), (2000, 10), (None, 60), (3000, 0)]), (50000.0, 40))
        self.assertIsNone(weighted([(None, 60), (1000, 0)]))


class OmiTest(unittest.TestCase):
    # [residents, home_num, home_den, rent_num, rent_den]
    DATA = {"year": 2026, "semester": 1, "stats": {}, "comuni": {
        "a": [100, 150000.0, 100, 900.0, 100],   # 1500 €/m², 9 €/m²/month, all residents covered
        "b": [300, 100000.0, 50, None, None],    # 2000 €/m² on 50 of 300 residents; no rent at all
        "c": [40, None, None, None, None],       # residents only in zones without value
    }}

    def setUp(self):
        self.omi = Omi(self.DATA)

    def test_municipality(self):
        self.assertEqual(self.omi.value(["a"], "home"), 1500)
        self.assertEqual(self.omi.value(["a"], "rent"), 9.0)
        self.assertEqual(self.omi.coverage(["b"], "home"), round(50 / 300, 4))

    def test_null_never_zero(self):
        self.assertIsNone(self.omi.value(["c"], "home"))
        self.assertIsNone(self.omi.value(["b"], "rent"))
        self.assertEqual(self.omi.coverage(["c"], "home"), 0.0)  # 0% covered is a measure, not a missing value
        self.assertIsNone(self.omi.value(["zzz"], "home"))

    def test_province_weights_by_covered_residents(self):
        # (150000 + 100000) / (100 + 50): the null municipality c is simply not in the mean
        self.assertEqual(self.omi.value(["a", "b", "c"], "home"), round(250000 / 150))
        self.assertEqual(self.omi.value(["a", "b", "c"], "rent"), 9.0)
        self.assertEqual(self.omi.residents(["a", "b", "c"], "home"), (150, 440))


class CheckTest(unittest.TestCase):
    def test_counties_check_flags_values_outside_the_omi_range(self):
        import json
        from pipeline.build import counties
        cols = ["geoid", "name", "state", "population", "home_value", "rent", "omi_coverage"]
        with tempfile.TemporaryDirectory() as tmp:
            def run(home, rent, cov):
                (Path(tmp) / "counties.json").write_text(json.dumps(
                    {"columns": cols, "rows": [["058091", "Roma", "LAZ", 1000, home, rent, cov]]}))
                return [m for lv, m in counties.check(tmp) if lv == "FAIL"]
            self.assertEqual(run(2500.0, 9.5, 0.97), [])
            self.assertEqual(run(None, None, 0.0), [])
            self.assertTrue(any("home_value" in m for m in run(250000.0, 9.5, 0.97)))  # a US-style price per house
            self.assertTrue(any("rent" in m for m in run(2500.0, 1200.0, 0.97)))  # a monthly rent per dwelling
            self.assertTrue(any("omi_coverage" in m for m in run(2500.0, 9.5, 0.0)))  # a value with no residents behind


if __name__ == "__main__":
    unittest.main()
