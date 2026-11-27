import unittest

from pipeline.build import citizens, districts


class CitizensTest(unittest.TestCase):
    def test_largest_remainder_adds_up(self):
        keys = ["a", "b", "c"]
        figs = citizens.largest_remainder({"a": 1, "b": 1, "c": 1}, keys, 10)
        self.assertEqual(sum(figs.values()), 10)
        self.assertEqual(sorted(figs.values()), [3, 3, 4])

    def test_largest_remainder_empty_is_zeros(self):
        self.assertEqual(citizens.largest_remainder({}, ["a"], 10), {"a": 0})

    def test_missing_category_makes_no_row(self):
        self.assertIsNone(citizens.make_row("nativity", {"italian": None, "foreign": 5}))

    def test_specialists_high_and_low(self):
        nat = {"nativity": {"_raw": {"italian": 0.9, "foreign": 0.1}}}
        row = {"nativity": {"_raw": {"italian": 0.8, "foreign": 0.2}}}
        s = citizens.specialists(row, nat)
        self.assertEqual([(x["key"], x["ratio"]) for x in s], [("foreign", 2.0)])


class DistrictsTest(unittest.TestCase):
    def _d(self, id_, lq, share=0.05, sub=None, sub_lq=None, strength=1000):
        return {"id": id_, "lq": lq, "share": share, "sub": sub, "sub_lq": sub_lq, "strength": strength}

    def test_badge_uses_speciality_label_when_strong(self):
        b = districts.badge([self._d("industrial_zone", 2.2, sub="13", sub_lq=24.8)], capital=False)
        self.assertEqual(b["label"], "Città del tessile")
        self.assertEqual(b["district"], "industrial_zone")

    def test_badge_generic_label_when_speciality_weak(self):
        b = districts.badge([self._d("industrial_zone", 1.4, sub="13", sub_lq=1.9)], capital=False)
        self.assertEqual(b["label"], "Città delle fabbriche")

    def test_badge_capital(self):
        b = districts.badge([self._d("government_plaza", 1.7)], capital=True)
        self.assertEqual(b["label"], "Capitale")

    def test_badge_extreme_district_wins(self):
        ds = [self._d("campus", 2.0, strength=5000), self._d("harbor", 8.0, share=0.04, strength=900)]
        self.assertEqual(districts.badge(ds, capital=False)["district"], "harbor")

    def test_no_districts_no_badge(self):
        self.assertIsNone(districts.badge([], capital=False))

    def test_catalog_divisions_have_titles(self):
        for c in districts.CATALOG:
            for d in c["naics"]:
                self.assertIn(d, districts.TITLES)
            for d in c["sub"]:
                self.assertIn(d, c["naics"] + c["public"])


if __name__ == "__main__":
    unittest.main()
