"""ISTAT boundaries: the region id rule."""

import unittest

from pipeline.sources.istat_confini import region_abbr

REGIONS = ["Piemonte", "Valle d'Aosta/Vallée d'Aoste", "Lombardia", "Trentino-Alto Adige/Südtirol", "Veneto",
           "Friuli-Venezia Giulia", "Liguria", "Emilia-Romagna", "Toscana", "Umbria", "Marche", "Lazio", "Abruzzo",
           "Molise", "Campania", "Puglia", "Basilicata", "Calabria", "Sicilia", "Sardegna"]


class RegionAbbrTest(unittest.TestCase):
    def test_rule(self):
        self.assertEqual(region_abbr("Lazio"), "LAZ")
        self.assertEqual(region_abbr("Valle d'Aosta/Vallée d'Aoste"), "VAL")
        self.assertEqual(region_abbr("Émilie"), "EMI")

    def test_twenty_distinct(self):
        self.assertEqual(len({region_abbr(n) for n in REGIONS}), 20)


if __name__ == "__main__":
    unittest.main()
