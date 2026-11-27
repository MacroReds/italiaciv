"""MEF redditi: parsing of the CSV (withheld cells stay null, unassigned row kept apart)."""

import unittest

from pipeline.sources import mef_redditi as m

COLS = ["Anno di imposta", "Codice catastale", "Codice Istat Comune", "Denominazione Comune", "Sigla Provincia",
        "Regione", "Codice Istat Regione", m.COL_TAXPAYERS]
for p in list(m.BLOCKS.values()) + list(m.CLASSES.values()):
    COLS += [f"{p} - Frequenza", f"{p} - Ammontare in euro"]


def line(code, name, taxpayers, values=None):
    values = values or {}
    cells = ["2024", "X", code, name, "RM", "Lazio", "12", taxpayers]
    for p in list(m.BLOCKS.values()) + list(m.CLASSES.values()):
        cells += [values.get(f"{p} - Frequenza", "1"), values.get(f"{p} - Ammontare in euro", "100")]
    return ";".join(cells)


class ParseTest(unittest.TestCase):
    def test_parse(self):
        text = "\n".join([
            ";".join(COLS),
            line("058091", "ROMA", "10"),
            line("001001", "PICCOLO", "3", {f"{m.BLOCKS['pension_income']} - Ammontare in euro": ""}),
            line("0", "0", "5"),
        ])
        muni, un = m.parse_csv(text)
        self.assertEqual(set(muni), {"058091", "001001"})
        self.assertIsNone(muni["001001"]["pension_income"]["amount"])  # withheld → null, not 0
        self.assertEqual(muni["001001"]["pension_income"]["n"], 1)
        self.assertEqual(muni["058091"]["total_income"], {"n": 1, "amount": 100})
        self.assertEqual(un["taxpayers"], 5)
        nat = m.national(muni, un)
        self.assertEqual(nat["sum_of_municipalities"]["taxpayers"], 13)
        self.assertEqual(nat["null_counts"]["pension_income_amount"], 1)
        self.assertEqual(nat["sum_with_unassigned"]["taxpayers"], 18)

    def test_bad_code(self):
        with self.assertRaises(ValueError):
            m.parse_csv("\n".join([";".join(COLS), line("12", "X", "1")]))


if __name__ == "__main__":
    unittest.main()
