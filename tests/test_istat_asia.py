"""ISTAT ASIA: parsing of the SDMX-CSV response."""

import unittest

from pipeline.sources.istat_asia import code_match, keep_activity, parse

HEAD = "DATAFLOW,FREQ,REF_AREA,DATA_TYPE,ECON_ACTIVITY_NACE_2007,PERS_EMPL_SIZE_CLASS,TIME_PERIOD,OBS_VALUE,OBS_STATUS\n"
CSV = HEAD + "\n".join([
    "X,A,058091,LU,0010,TOTAL,2024,310504,",
    "X,A,058091,LUEMPDAA,0010,TOTAL,2024,1129669.1,",
    "X,A,058091,LUEMPDAA,10,TOTAL,2024,6435.214,",
    "X,A,058091,LUEMPDAA,C,TOTAL,2024,49760.51,",
    "X,A,058091,LUEMPDAA,101,TOTAL,2024,99,",   # three digits: dropped
    "X,A,001001,LUEMPDAA,0010,TOTAL,2024,,",     # suppressed: null
    "X,A,001001,LUEMPDAA,0010,TOTAL,2023,5,",    # other year: dropped
    "X,A,001001,LUEMPDAA,0010,CL_1,2024,5,",     # other size class: dropped
    "X,A,IT,LUEMPDAA,0010,TOTAL,2024,15000000,",  # national aggregate: dropped
    "X,A,IT108,LUEMPDAA,0010,TOTAL,2024,9,",      # province aggregate: dropped
])


class ParseTest(unittest.TestCase):
    def test_parse(self):
        d = parse(CSV)
        self.assertEqual(d["058091"]["unita_locali"], {"0010": 310504})
        self.assertEqual(d["058091"]["addetti"], {"0010": 1129669.1, "10": 6435.21, "C": 49760.51})
        self.assertIsNone(d["001001"]["addetti"]["0010"])  # missing stays null, never 0
        self.assertEqual(set(d), {"058091", "001001"})

    def test_keep(self):
        self.assertTrue(all(keep_activity(c) for c in ("0010", "B", "S", "47")))
        self.assertFalse(any(keep_activity(c) for c in ("A", "101", "T", "")))

    def test_code_match(self):
        m = code_match(["1", "2", "9"], ["1", "2", "3"])
        self.assertEqual((m["match_2025"], m["not_in_2025"], m["2025_not_in_source"]), (2, 1, 1))


if __name__ == "__main__":
    unittest.main()
