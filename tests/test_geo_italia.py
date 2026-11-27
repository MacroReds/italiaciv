"""Italian projection, UTM conversion and the shapefile reader."""

import struct
import tempfile
import unittest
from pathlib import Path

from pipeline.core.geo import IT_ALBERS, SCALE, Albers, MapProjection, utm_to_lonlat
from pipeline.core.shapefile import read_dbf, read_polygons


class UtmTest(unittest.TestCase):
    def test_central_meridian(self):
        # On the central meridian (9 E for zone 32) northing = k0 × meridian arc; the WGS84 arc to 45 N is
        # 4,984,944.378 m, so 45 N lies at 0.9996 × that.
        lon, lat = utm_to_lonlat(500000.0, 0.9996 * 4984944.378)
        self.assertAlmostEqual(lon, 9.0, places=9)
        self.assertAlmostEqual(lat, 45.0, places=7)

    def test_symmetry_about_central_meridian(self):
        lon_e, lat_e = utm_to_lonlat(500000.0 + 250000.0, 4650000.0)
        lon_w, lat_w = utm_to_lonlat(500000.0 - 250000.0, 4650000.0)
        self.assertAlmostEqual(lon_e - 9.0, 9.0 - lon_w, places=9)
        self.assertAlmostEqual(lat_e, lat_w, places=9)

    def test_east_of_zone_lies_east(self):
        # Puglia and Sicily's east coast are outside zone 32 but ISTAT still uses it: the series stays valid.
        lon, lat = utm_to_lonlat(1250000.0, 4500000.0)
        self.assertTrue(17.0 < lon < 19.0, lon)
        self.assertTrue(39.0 < lat < 41.5, lat)


class ProjectionTest(unittest.TestCase):
    def test_albers_roundtrip(self):
        a = Albers(**IT_ALBERS)
        for lon, lat in [(12.5, 41.9), (7.0, 45.8), (15.6, 38.1), (12.6, 35.5), (18.5, 40.1)]:
            x, y = a(lon, lat)
            lon2, lat2 = a.inverse(x, y)
            self.assertAlmostEqual(lon, lon2, places=9)
            self.assertAlmostEqual(lat, lat2, places=9)

    def test_map_projection_scale_and_dict(self):
        p = MapProjection(min_x=-5000.0, max_y=4000.0, margin=200.0)
        self.assertEqual(p.scale, SCALE)
        q = MapProjection(**p.to_dict())
        self.assertEqual(p(12.5, 41.5), q(12.5, 41.5))
        # 1° of latitude near the centre is ~111 km real, so ~111 × SCALE map units.
        _, y0 = p(12.5, 41.0)
        _, y1 = p(12.5, 42.0)
        self.assertAlmostEqual(p.km(y0 - y1), 111.1, delta=0.5)

    def test_foreign_albers_rejected(self):
        with self.assertRaises(ValueError):
            MapProjection(0, 0, 0, albers={"lat1": 29.5, "lat2": 45.5, "lat0": 37.5, "lon0": -96.0})


def _write_tiny_shapefile(base: Path) -> None:
    """One square polygon with a hole, plus its dbf."""
    outer = [(0.0, 0.0), (0.0, 10.0), (10.0, 10.0), (10.0, 0.0), (0.0, 0.0)]
    hole = [(2.0, 2.0), (8.0, 2.0), (8.0, 8.0), (2.0, 8.0), (2.0, 2.0)]
    pts = outer + hole
    content = struct.pack("<i4dii", 5, 0.0, 0.0, 10.0, 10.0, 2, len(pts)) + struct.pack("<2i", 0, len(outer))
    content += b"".join(struct.pack("<2d", x, y) for x, y in pts)
    rec = struct.pack(">ii", 1, len(content) // 2) + content
    header = struct.pack(">i5ii", 9994, 0, 0, 0, 0, 0, (100 + len(rec)) // 2) + struct.pack("<ii4d4d", 1000, 5, 0, 0, 10, 10, 0, 0, 0, 0)
    base.with_suffix(".shp").write_bytes(header + rec)
    name = "PRO_COM_T".encode().ljust(11, b"\0")
    field = name + b"C" + b"\0" * 4 + bytes([6, 0]) + b"\0" * 14
    hdr = struct.pack("<BBBBIHH20x", 3, 126, 1, 1, 1, 32 + 32 + 1, 1 + 6) + field + b"\r"
    base.with_suffix(".dbf").write_bytes(hdr + b" " + "058091".encode() + b"\x1a")


class ShapefileTest(unittest.TestCase):
    def test_reads_polygon_with_hole_and_dbf(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "tiny"
            _write_tiny_shapefile(base)
            polys = list(read_polygons(base.with_suffix(".shp")))
            self.assertEqual(len(polys), 1)
            self.assertEqual(len(polys[0]), 2)
            self.assertEqual(polys[0][0][2], (10.0, 10.0))
            self.assertEqual(polys[0][1][0], (2.0, 2.0))
            fields, rows = read_dbf(base.with_suffix(".dbf"))
            self.assertEqual(fields, ["PRO_COM_T"])
            self.assertEqual(rows, [{"PRO_COM_T": "058091"}])



class BandedShapeTest(unittest.TestCase):
    def test_banded_matches_plain_ray_test(self):
        import math
        import random
        from pipeline.core.geo import Shape, ring_contains
        # A star with 400 vertices (banded path) plus a square hole, against the plain per-ring test.
        star = [(50 + (40 if k % 2 else 18) * math.cos(k * math.pi / 200), 50 + (40 if k % 2 else 18) * math.sin(k * math.pi / 200))
                for k in range(400)]
        hole = [(45.0, 45.0), (55.0, 45.0), (55.0, 55.0), (45.0, 55.0)]
        s = Shape([star, hole])
        rnd = random.Random(7)
        for _ in range(3000):
            x, y = rnd.uniform(0, 100), rnd.uniform(0, 100)
            want = ring_contains(star, x, y) != ring_contains(hole, x, y)
            self.assertEqual(s.contains(x, y), want, (x, y))


if __name__ == "__main__":
    unittest.main()
