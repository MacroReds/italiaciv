import unittest

from pipeline.build.comuni import Lavoro
from pipeline.sources.istat_lavoro import read_rows

HEAD = "DATAFLOW,FREQ,REF_AREA,INDICATOR,GENDER,AGE_NOCLASS,CITIZENSHIP,EDU_ATTAIN,CUR_ACT_STAT,LOC_DEST,REAS_COMMUTING,TIME_PERIOD,OBS_VALUE\n"


def row(area, stat, value, year="2024", gender="T"):
    return f"X,A,{area},RESPOP_AV,{gender},Y_GE15,TOTAL,ALL,{stat},ALL,ALL,{year},{value}\n"


class ReadRows(unittest.TestCase):
    def test_reads_the_three_statuses(self):
        text = "﻿" + HEAD + row("001001", "1", "90") + row("001001", "12", "10.5") + row("001001", "22", "100.5")
        self.assertEqual(read_rows(text), {"001001": {"employed": 90.0, "unemployed": 10.5, "labour_force": 100.5}})

    def test_empty_value_is_null(self):
        self.assertIsNone(read_rows(HEAD + row("001001", "12", ""))["001001"]["unemployed"])

    def test_refuses_other_slices(self):
        for bad in (row("001001", "1", "9", year="2023"), row("001001", "1", "9", gender="F"), row("001001", "5", "9")):
            with self.assertRaises(ValueError):
                read_rows(HEAD + bad)


class Rate(unittest.TestCase):
    def setUp(self):
        self.l = Lavoro({"comuni": {"a": [90, 10, 100], "b": [270, 30, 300], "c": [5, None, None]}, "year": 2024})

    def test_rate_of_a_set_is_sum_over_sum(self):
        self.assertEqual(self.l.rate(["a"]), 0.1)
        self.assertEqual(self.l.rate(["a", "b"]), 0.1)

    def test_any_missing_member_gives_null(self):
        self.assertIsNone(self.l.rate(["a", "c"]))
        self.assertIsNone(self.l.rate(["zzz"]))


if __name__ == "__main__":
    unittest.main()
