"""Comuni per esagono: area dell'intersezione, regola di scelta e check, senza rete."""

import json
import tempfile
import unittest
from pathlib import Path

from pipeline.build import hexcomuni as H
from pipeline.core.hexgrid import SQRT3, HexGrid


class TestHexComuni(unittest.TestCase):
    def test_corners_have_the_hex_area(self):
        self.assertAlmostEqual(H.signed_area(H.hex_corners(5, 7, 2)), 1.5 * SQRT3 * 4)

    def test_concave_ring_and_hole(self):
        sq = [(-10, -10), (10, -10), (10, 10), (-10, 10)]
        # una U: la tacca dall'alto taglia x in (-1, 1), y > 0
        u = [(-3, -3), (3, -3), (3, 3), (1, 3), (1, 0), (-1, 0), (-1, 3), (-3, 3)]
        self.assertAlmostEqual(H.clipped_area(u, sq), 36 - 6)
        self.assertAlmostEqual(H.clipped_area(u, [(-5, 1), (5, 1), (5, 2), (-5, 2)]), 4)  # due pezzi separati
        hole = [(-1, -1), (-1, 1), (1, 1), (1, -1)]
        self.assertAlmostEqual(H.clipped_area(hole, sq), -4)
        self.assertEqual(H.clipped_area([(20, 20), (21, 20), (21, 21)], sq), 0.0)

    def test_areas_over_the_grid_sum_to_the_ring(self):
        grid = HexGrid(5.0, 12, 12)
        ring = [(12, 11), (70, 14), (64, 60), (40, 35), (15, 62)]
        for r in (ring, ring[::-1]):
            a = H.comune_areas(grid, [r])
            self.assertAlmostEqual(sum(a.values()), abs(H.signed_area(ring)))
            self.assertTrue(all(v > 0 for v in a.values()))

    def test_keep_rule(self):
        self.assertTrue(H.keep(H.MIN_HA, 10_000))
        self.assertFalse(H.keep(H.MIN_HA - 1, 10_000))
        self.assertTrue(H.keep(2, 12))  # un comune minuscolo conta lo stesso

    def test_check_flags_a_lost_comune_and_too_much_area(self):
        world = {"owner": [0, -1], "county": [0, -1], "counties": [{"geoid": "a", "name": "A"}, {"geoid": "b", "name": "B"}],
                 "grid": {"radius": 25.0}, "projection": {"scale": 25 / 3}}
        def levels(doc):
            with tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / "world.json").write_text(json.dumps(world))
                (Path(tmp) / "hexcomuni.json").write_text(json.dumps(doc))
                return [lv for lv, _ in H.check(tmp)]
        self.assertEqual(levels({"cells": {"0": [0, 900, 1, 30]}, "vicini": {}}), ["PASS"])
        self.assertEqual(levels({"cells": {"0": [0, 900]}, "vicini": {"0": [1]}}), ["PASS"])
        self.assertEqual(levels({"cells": {"0": [0, 900]}, "vicini": {}}), ["FAIL"])
        self.assertEqual(levels({"cells": {"0": [0, 9000, 1, 30]}, "vicini": {}}), ["FAIL"])
        self.assertEqual(levels({"cells": {"1": [0, 900, 1, 30]}, "vicini": {}})[0], "FAIL")


if __name__ == "__main__":
    unittest.main()
