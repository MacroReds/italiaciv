"""ISTAT census 2021 employed residents: parsing of the SDMX-CSV response."""

import unittest

from pipeline.sources.istat_occupati_2021 import parse

HEAD = "DATAFLOW,FREQ,REF_AREA,INDICATOR,GENDER,AGE_CLASS,EMPLOYMENT_STATUS,BRANCH_ECON_ACT,TIME_PERIOD,OBS_VALUE\n"
CSV = HEAD + "\n".join([
    "X,A,058091,EMPLP,T,Y_GE15,99,0010,2021,1149800",
    "X,A,058091,EMPLP,T,Y_GE15,99,A,2021,7712",
    "X,A,058091,EMPLP,T,Y_GE15,99,0011,2021,106919",
    "X,A,058091,EMPLP,F,Y_GE15,99,0010,2021,535235",    # women only: dropped
    "X,A,058091,EMPLP,T,Y15-64,99,0010,2021,1",          # other age class: dropped
    "X,A,058091,EMPLP,T,Y_GE15,99,0099,2021,1",          # unknown branch: dropped
    "X,A,IT,EMPLP,T,Y_GE15,99,0010,2021,24000000",       # aggregate: dropped
    "X,A,001001,EMPLP,T,Y_GE15,99,0010,2021,",           # empty: null
])


class ParseTest(unittest.TestCase):
    def test_parse(self):
        d = parse(CSV)
        self.assertEqual(d["058091"], {"0010": 1149800, "A": 7712, "0011": 106919})
        self.assertEqual(d["001001"], {"0010": None})


if __name__ == "__main__":
    unittest.main()
