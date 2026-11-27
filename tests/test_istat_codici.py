"""istat_codici: remap, split_groups and build_table on tiny made-up data (no network)."""

import unittest

from pipeline.core.geo import Shape
from pipeline.sources.istat_codici import build_table, remap, split_groups


def square(x0, y0, x1, y1):
    return Shape([[(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]])


TABLE = {
    "000001": {"to": [["000009", 1]], "type": "merged"},
    "000002": {"to": [["000009", 1]], "type": "merged"},
    "000003": {"to": [["000008", 1]], "type": "recoded"},
    "000004": {"to": [["000004", None], ["000007", None]], "type": "split"},
    "000005": {"to": [["000006", 1]], "type": "merged"},
    "000010": {"to": [], "type": "unmapped"},
}


class RemapTest(unittest.TestCase):
    def test_sum_identity_and_recode(self):
        out, unmatched, partial = remap({"000001": 10.0, "000002": 5.0, "000003": 2.0, "000020": 7.0}, TABLE)
        self.assertEqual(out, {"000009": 15.0, "000008": 2.0, "000020": 7.0})
        self.assertEqual((unmatched, partial), ([], []))

    def test_null_propagates(self):
        out, _, _ = remap({"000001": 10.0, "000002": None}, TABLE)
        self.assertIsNone(out["000009"])
        out, _, _ = remap({"000002": None, "000001": 10.0}, TABLE)
        self.assertIsNone(out["000009"])

    def test_split_is_null_and_partial(self):
        out, unmatched, partial = remap({"000004": 100.0, "000007": 3.0, "000020": 1.0}, TABLE)
        self.assertEqual(partial, ["000004"])
        self.assertIsNone(out["000004"])
        self.assertIsNone(out["000007"])  # touched by the split, even though it had its own value
        self.assertEqual(out["000020"], 1.0)

    def test_unmatched(self):
        out, unmatched, _ = remap({"000010": 1.0, "000099": 2.0}, TABLE, codes_2025=["000020"])
        self.assertEqual(unmatched, ["000010", "000099"])
        self.assertEqual(out, {})


class SplitGroupsTest(unittest.TestCase):
    def test_groups(self):
        table = dict(TABLE)
        table["000011"] = {"to": [["000007", 1]], "type": "merged"}  # feeds a split-touched code
        self.assertEqual(split_groups(table), [(["000004", "000011"], ["000004", "000007"])])

    def test_none(self):
        self.assertEqual(split_groups({"000001": TABLE["000001"]}), [])


class BuildTableTest(unittest.TestCase):
    def test_merge_recode_split(self):
        # old: A and B side by side, C, D alone; new: A+B fused as N1, C recoded as N2, D kept and N3 carved out of it
        old = (["A", "B", "C", "D"],
               [square(0, 0, 10, 10), square(10, 0, 20, 10), square(30, 0, 40, 10), square(50, 0, 70, 10)],
               ["a", "b", "c", "d"])
        new = (["N1", "N2", "D", "N3"],
               [square(0, 0, 20, 10), square(30, 0, 40, 10), square(50, 0, 60, 10), square(60, 0, 70, 10)],
               ["n1", "n2", "d", "n3"])
        res = build_table(old, new)
        t = res["transitions"]
        self.assertEqual(t["A"]["to"], [["N1", 1]])
        self.assertEqual(t["A"]["type"], "merged")
        self.assertEqual(t["C"]["type"], "recoded")
        self.assertEqual(t["D"]["type"], "split")
        self.assertEqual({c for c, _ in t["D"]["to"]}, {"D", "N3"})
        self.assertTrue(all(q is None for _, q in t["D"]["to"]))
        self.assertEqual(res["summary"]["new_codes_without_origin"], [])
        self.assertEqual(res["summary"]["merged"], 2)


if __name__ == "__main__":
    unittest.main()
