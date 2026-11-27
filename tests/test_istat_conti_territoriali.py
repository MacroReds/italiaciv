"""ISTAT conti territoriali: parsing of SDMX data, codelist hierarchy and the area → UTS join (no network)."""

import unittest

from pipeline.sources import istat_conti_territoriali as m

HEAD = "DATAFLOW,FREQ,REF_AREA,DATA_TYPE_AGGR,BRKDW_INDUSTRY_NACE_REV2,NONFIN_ASSETS,EXPEND_PURPOSE_COICOPCOFOG,VALUATION,ADJUSTMENT,PRICE,EDITION,TIME_PERIOD,OBS_VALUE,OBS_STATUS,UNIT_MEAS,UNIT_MULT"


def row(area, branch, val, ed="2025M12", year="2023", valuation="V", unit=("", "")):
    return f"X,A,{area},B1G,{branch},Z,Z,{valuation},N,B,{ed},{year},{val},,{unit[0]},{unit[1]}"


def csv_text(rows):
    return "\n".join([HEAD] + rows)


CODELIST = b"""<?xml version="1.0"?>
<message:Structure xmlns:message="http://www.sdmx.org/resources/sdmxml/schemas/v2_1/message"
 xmlns:structure="http://www.sdmx.org/resources/sdmxml/schemas/v2_1/structure"
 xmlns:common="http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common"><message:Structures><structure:Codelists>
<structure:Codelist id="CL_ITTER107"><structure:Code id="IT"><common:Name xml:lang="it">Italia</common:Name></structure:Code>
<structure:Code id="ITE4"><common:Name xml:lang="it">Lazio</common:Name><structure:Parent><Ref id="IT"/></structure:Parent></structure:Code>
<structure:Code id="ITE43"><common:Name xml:lang="it">Roma</common:Name><structure:Parent><Ref id="ITE4"/></structure:Parent></structure:Code>
<structure:Code id="058091"><common:Name xml:lang="it">Roma</common:Name><structure:Parent><Ref id="ITE43"/></structure:Parent></structure:Code>
</structure:Codelist></structure:Codelists></message:Structures></message:Structure>"""

ELENCO = (
    "Codice Regione;\"Codice dell'Unità territoriale sovracomunale \n(valida a fini statistici)\";Codice Provincia (Storico)(1);"
    "Progressivo del Comune (2);Codice Comune formato alfanumerico;Denominazione\n"
    "12;258;058;091;058091;Roma\n"
)


class DataTest(unittest.TestCase):
    def test_latest_edition_euro_and_null(self):
        provs = [f"IT{i:03d}" for i in range(m.N_PROVINCES)]
        rows = [row(p, "_T", "1.5", unit=("EURO", "6")) for p in provs]
        rows += [row("ITE43", "A", "", unit=("EURO", "6")), row("ITE43", "C", "0.4")]
        rows += [row("ITE43", "_T", "999", ed="2025M6")]  # older edition: ignored
        rows += [row("ITE43", "_T", "5", valuation="L_2020")]  # not current prices: ignored
        rows[0] = row("ITE43", "_T", "180828.0", unit=("EURO", "6"))
        d = m.parse_data(csv_text(rows))
        self.assertEqual((d["edition"], d["year"], d["mult"]), ("2025M12", 2023, 6))
        self.assertEqual(d["obs"][("ITE43", "_T")], 180_828_000_000)
        self.assertEqual(d["obs"][("ITE43", "C")], 400_000)
        self.assertIsNone(d["obs"][("ITE43", "A")])  # empty value = null, not 0

    def test_edition_order(self):
        self.assertGreater(m.edition_key("2025M12"), m.edition_key("2025M6"))

    def test_exact_conversion(self):
        self.assertEqual(m.to_euro("0.1", 6), 100_000)
        self.assertIsNone(m.to_euro(" ", 6))


class JoinTest(unittest.TestCase):
    def test_area_to_uts_by_comune_code(self):
        terr = m.parse_codelist(CODELIST)
        self.assertEqual(terr["ITE43"], {"name": "Roma", "parent": "ITE4"})
        comuni = m.parse_elenco(ELENCO)
        self.assertEqual(comuni, {"058091": ("258", "12")})
        uts, reg = m.build_area_maps(terr, comuni)
        self.assertEqual(uts["ITE43"], ["258"])
        self.assertEqual(reg["ITE4"], ["12"])
        self.assertEqual(uts["IT"], ["258"])

    def test_unknown_comune_fails(self):
        terr = m.parse_codelist(CODELIST)
        with self.assertRaises(ValueError):
            m.build_area_maps(terr, {"999999": ("001", "01")})


if __name__ == "__main__":
    unittest.main()
