"""build/innovation.py: startups + SMEs per comune, the 5,000-resident threshold and the province rate."""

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
        inv._national_startup_sections.cache_clear()
        p = mock.patch.object(inv, "load_interim_payload", return_value=PAYLOAD)
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(inv._payload.cache_clear)
        self.addCleanup(inv.per_comune.cache_clear)
        self.addCleanup(inv._national_startup_sections.cache_clear)

    def test_innov_is_startups_plus_smes_without_incubators(self):
        self.assertEqual(inv.count("A"), 4)
        self.assertEqual(inv.count("B"), 1)
        self.assertEqual(inv.count("B", "incubatori"), 2)
        self.assertEqual(inv.count("Z"), 0)  # absent = 0, every comune is covered

    def test_comune_rate_only_from_threshold(self):
        self.assertIsNone(inv.comune_rate("A", 300))
        self.assertEqual(inv.comune_rate("A", 20_000), 2.0)
        self.assertIsNone(inv.comune_rate("A", 4_999))
        self.assertEqual(inv.comune_rate("A", 5_000), 8.0)

    def test_map_value_is_the_comune_or_its_province(self):
        self.assertEqual(inv.comune_or_province(8.0, 1.5, 5_000), 8.0)
        self.assertEqual(inv.comune_or_province(None, 1.5, 4_999), 1.5)
        self.assertEqual(inv.comune_or_province(0.0, 1.5, 5_000), 0.0)  # a real zero stays zero
        self.assertIsNone(inv.comune_or_province(None, 1.5, 5_000))  # no rate above the threshold: never the province's
        self.assertEqual(inv.comune_or_province(8.0, 1.5, None), 1.5)

    def test_totals_and_sections(self):
        t = inv.totals(["A", "B"], 50_000)
        self.assertEqual((t["innov"], t["startups"], t["pmi"], t["incubators"]), (5, 4, 1, 2))
        self.assertEqual(t["innov_per10k"], 1.0)
        self.assertEqual(t["innov_sections"], {"K": 3, "C": 1, "N": 1})  # incubators' sections not included
        self.assertEqual((t["innov_female"], t["innov_young"]), (2, 2))  # startup + PMI, incubators never
        self.assertEqual(t["startup_sections"], {"K": 3, "C": 1})  # startups alone, the PMI's N left out
        self.assertIsNone(t["startup_specialty"])  # Italy itself: every LQ is 1

    def test_specialty_rule(self):
        nat = {"K": 600, "C": 100, "N": 300}
        with mock.patch.object(inv, "_national_startup_sections", return_value=nat):
            # C: 20 of 100 = 20% vs 10% in Italy → LQ 2, 10 above the norm; N: 40% vs 30% → LQ 1.33, below 1.5
            b = inv.specialty({"K": 40, "C": 20, "N": 40})
            self.assertEqual((b["section"], b["n"], b["lq"], b["share"], b["nat_share"]), ("C", 20, 2.0, 0.2, 0.1))
            self.assertIsNone(inv.specialty({"K": 1, "C": 9}))  # LQ 9 but only 9 startups
            self.assertIsNone(inv.specialty({"K": 600, "N": 300, "C": 12}))  # 12 startups but under 5% of the province's
            self.assertIsNone(inv.specialty({}))

    def test_province_rate_is_shared_by_its_comuni(self):
        info = {"A": {"province": "p1"}, "B": {"province": "p1"}, "C": {"province": "p2"}}
        pop = {"A": 300, "B": 9_700, "C": 5_000}
        r = inv.province_rate(info, pop, ["A", "B", "C"])
        self.assertEqual(r, {"A": 5.0, "B": 5.0, "C": 0.0})


if __name__ == "__main__":
    unittest.main()
