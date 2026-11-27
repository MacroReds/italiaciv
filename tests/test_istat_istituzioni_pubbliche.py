"""ISTAT public institutions: parsing, only the all-total legal form counts."""

import unittest

from pipeline.sources.istat_istituzioni_pubbliche import parse

HEAD = ("DATAFLOW,FREQ,REF_AREA,DATA_TYPE,ECON_ACTIVITY_NACE_2007,LEGAL_FORM,REAL_ESTATES_RIGHT_USE,"
        "SIZE_LOCAL_UNIT_CLASS,PROF_STAT_DETAILED,HUMAN_RESOURCE_CLASS,HUMAN_RESOURCE_SEX,TIME_PERIOD,OBS_VALUE\n")
T = "A,{a},LUAPISTF,{c},{lf},ALL,TOT,33,N1_GE,9,{y},{v}"
CSV = HEAD + "\n".join("X," + T.format(a=a, c=c, lf=lf, y=y, v=v) for a, c, lf, y, v in [
    ("058091", "R", "TOT", 2020, "5788"),
    ("058091", "R", "X1510_1520_16_17_18_23", 2020, "999"),  # a different aggregate: dropped
    ("058091", "0010", "TOT", 2020, "250000"),
    ("058091", "47", "TOT", 2020, "5"),                       # activity not kept
    ("IT108", "Q", "TOT", 2020, "9"),                         # aggregate: dropped
    ("001001", "Q", "TOT", 2020, ""),                         # empty: null
    ("001001", "P", "TOT", 2019, "7"),                        # other year
])


class ParseTest(unittest.TestCase):
    def test_parse(self):
        d = parse(CSV)
        self.assertEqual(d["058091"], {"R": 5788, "0010": 250000})
        self.assertEqual(d["001001"], {"Q": None})


if __name__ == "__main__":
    unittest.main()
