"""build/innovation.py: startups + SMEs per comune, the 10,000-resident threshold and the province rate."""

import unittest
from unittest import mock

from pipeline.build import innovation as inv

PAYLOAD = {"vintage": "v", "data": {"date": "2026-11-30", "lists": {
    "startup": {"comuni": {"A": {"total": 3, "sections": {"K": 2, "C": 1}, "female": 1, "young": 2},
                           "B": {"total": 1, "sections": {"K": 1}, "female": 0, "young": 0}}},
    "pmi": {"comuni": {"A": {"total": 1, "sections": {"N": 1}, "female": 1, "young": 0}}},
    "incubatori": {"comuni": {"B": {"total": 2, "sections": {"N": 2}}}},
}}}


class Innovation(unittest.TestCase):
    def setUp(self):
        inv._payload.cache_clear()
        inv.per_comune.cache_clear()
        p = mock.patch.object(inv, "load_interim_payload", return_value=PAYLOAD)
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(inv._payload.cache_clear)
        self.addCleanup(inv.per_comune.cache_clear)

    def test_innov_is_startups_plus_smes_without_incubators(self):
        self.assertEqual(inv.count("A"), 4)
        self.assertEqual(inv.count("B"), 1)
        self.assertEqual(inv.count("B", "incubatori"), 2)
        self.assertEqual(inv.count("Z"), 0)  # absent = 0, every comune is covered

    def test_comune_rate_only_from_threshold(self):
        self.assertIsNone(inv.comune_rate("A", 300))
        self.assertEqual(inv.comune_rate("A", 20_000), 2.0)

    def test_totals_and_sections(self):
        t = inv.totals(["A", "B"], 50_000)
        self.assertEqual((t["innov"], t["startups"], t["pmi"], t["incubators"]), (5, 4, 1, 2))
        self.assertEqual(t["innov_per10k"], 1.0)
        self.assertEqual(t["innov_sections"], {"K": 3, "C": 1, "N": 1})  # incubators' sections not included
        self.assertEqual((t["innov_female"], t["innov_young"]), (2, 2))  # startup + PMI, incubators never

    def test_province_rate_is_shared_by_its_comuni(self):
        info = {"A": {"province": "p1"}, "B": {"province": "p1"}, "C": {"province": "p2"}}
        pop = {"A": 300, "B": 9_700, "C": 5_000}
        r = inv.province_rate(info, pop, ["A", "B", "C"])
        self.assertEqual(r, {"A": 5.0, "B": 5.0, "C": 0.0})


if __name__ == "__main__":
    unittest.main()
