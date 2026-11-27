"""istat_sezioni: interior point, 2021 → 2025 code bridge and the row of one section, on tiny made-up data."""

import unittest

from pipeline.core.geo import Shape
from pipeline.sources.istat_sezioni import Raccordo, interior_point, section_row, _inside


def ring(*pts):
    return list(pts) + [pts[0]]


# ESRI convention: outer rings clockwise, holes counter-clockwise
SQUARE = [ring((0, 0), (0, 10), (10, 10), (10, 0))]
# a "C": the centroid (around x=2.9) falls in the notch, outside the polygon
C_SHAPE = [ring((0, 0), (0, 10), (10, 10), (10, 8), (2, 8), (2, 2), (10, 2), (10, 0))]
# a square with a big hole that contains the centroid
DONUT = [ring((0, 0), (0, 10), (10, 10), (10, 0)), ring((1, 1), (9, 1), (9, 9), (1, 9))]
# two separate pieces: the centroid is in the empty space between them
TWO_PIECES = [ring((0, 0), (0, 4), (4, 4), (4, 0)), ring((20, 0), (20, 4), (24, 4), (24, 0))]


class InteriorPointTest(unittest.TestCase):
    def test_centroid_when_inside(self):
        self.assertEqual(interior_point(SQUARE), (5.0, 5.0))

    def test_c_shape_centroid_outside_gives_inside_point(self):
        p = interior_point(C_SHAPE)
        self.assertTrue(_inside(C_SHAPE, *p))
        # the longest chord at mid-height (y=5) runs x 0..2: its middle
        self.assertEqual(p, (1.0, 5.0))

    def test_hole_is_avoided(self):
        p = interior_point(DONUT)
        self.assertTrue(_inside(DONUT, *p))
        self.assertFalse(1 < p[0] < 9 and 1 < p[1] < 9)

    def test_two_pieces_picks_a_piece(self):
        p = interior_point(TWO_PIECES)
        self.assertTrue(_inside(TWO_PIECES, *p))

    def test_scanline_retries_other_heights(self):
        # two bars with a gap exactly at mid-height: the centroid (2, 5) is in the gap and the line y=5 finds nothing
        shape = [ring((0, 0), (0, 4), (4, 4), (4, 0)), ring((0, 6), (0, 10), (4, 10), (4, 6))]
        p = interior_point(shape)
        self.assertTrue(_inside(shape, *p))
        self.assertNotEqual(p[1], 5.0)

    def test_empty_or_degenerate(self):
        self.assertIsNone(interior_point([]))
        self.assertIsNone(interior_point([ring((0, 0), (1, 1))]))
        self.assertIsNone(interior_point([ring((0, 0), (5, 0), (10, 0))]))  # zero-area sliver


def sq(x0, y0, x1, y1):
    return Shape([ring((x0, y0), (x0, y1), (x1, y1), (x1, y0))])


TABLE = {
    "000001": {"to": [["000009", 1]], "type": "merged"},
    "000003": {"to": [["000008", 1]], "type": "recoded"},
    "000004": {"to": [["000004", None], ["000007", None]], "type": "split"},
    "000010": {"to": [], "type": "unmapped"},
}
SHAPES = {"000004": sq(0, 0, 10, 10), "000007": sq(10, 0, 20, 10)}  # lon/lat boxes of the two 2025 municipalities


class RaccordoTest(unittest.TestCase):
    def setUp(self):
        self.r = Raccordo(TABLE, SHAPES)

    def test_identity_for_codes_absent_from_the_table(self):
        self.assertEqual(self.r.com_2025("000020", (1, 1)), "000020")
        self.assertEqual(self.r.com_2025("000020", None), "000020")  # no point needed

    def test_whole_moves(self):
        self.assertEqual(self.r.com_2025("000001", None), "000009")
        self.assertEqual(self.r.com_2025("000003", (1, 1)), "000008")

    def test_split_uses_the_point(self):
        self.assertEqual(self.r.com_2025("000004", (5, 5)), "000004")
        self.assertEqual(self.r.com_2025("000004", (15, 5)), "000007")
        self.assertEqual((self.r.located, self.r.nearest_fallback), (2, 0))

    def test_split_point_just_outside_takes_the_nearest(self):
        self.assertEqual(self.r.com_2025("000004", (21.0, 5)), "000007")
        self.assertEqual(self.r.com_2025("000004", (-1.0, 5)), "000004")
        self.assertEqual(self.r.nearest_fallback, 2)

    def test_split_without_point_cannot_be_told(self):
        self.assertIsNone(self.r.com_2025("000004", None))

    def test_unmapped_cannot_be_told(self):
        self.assertIsNone(self.r.com_2025("000010", (1, 1)))


def dbf_row(com="1001", sez="10010000001", pop="293", area="6.20422619213e+04"):
    return {"PRO_COM": com, "SEZ21_ID": sez, "POP21": pop, "SHAPE_Area": area}


# UTM 32N metres near Torino-ish; a 100 m square
UTM_SQUARE = [ring((390000, 4990000), (390000, 4990100), (390100, 4990100), (390100, 4990000))]


class SectionRowTest(unittest.TestCase):
    def setUp(self):
        self.r = Raccordo({}, {})

    def test_row_shape_and_padding(self):
        row, com21 = section_row(dbf_row(), UTM_SQUARE, self.r)
        self.assertEqual(com21, "001001")
        self.assertEqual(row[:3], ["0010010000001", "001001", 293])  # leading zeros restored: 6 + 7 digits
        self.assertEqual(row[5], 62042)
        lon, lat = row[3], row[4]
        self.assertEqual((lon, lat), (round(lon, 5), round(lat, 5)))
        self.assertTrue(7.0 < lon < 8.5 and 44.5 < lat < 46.0)

    def test_missing_population_is_null_zero_is_zero(self):
        self.assertIsNone(section_row(dbf_row(pop=""), UTM_SQUARE, self.r)[0][2])
        self.assertEqual(section_row(dbf_row(pop="0"), UTM_SQUARE, self.r)[0][2], 0)

    def test_no_geometry_gives_null_point(self):
        row, _ = section_row(dbf_row(), [], self.r)
        self.assertEqual((row[3], row[4]), (None, None))
        self.assertEqual(row[1], "001001")  # still mapped by code

    def test_section_of_another_municipality_is_rejected(self):
        with self.assertRaises(ValueError):
            section_row(dbf_row(sez="20010000001"), UTM_SQUARE, self.r)


if __name__ == "__main__":
    unittest.main()
