import unittest

from pipeline.sources.eurostat_disoccupazione import read_rates


class ReadRates(unittest.TestCase):
    def test_years_to_fractions_and_gaps_skipped(self):
        doc = {"dimension": {"time": {"category": {"index": {"2023": 0, "2024": 1, "2025": 2}}}},
               "value": {"0": 7.7, "1": 6.5}}
        self.assertEqual(read_rates(doc), {"2023": 0.077, "2024": 0.065})


if __name__ == "__main__":
    unittest.main()
