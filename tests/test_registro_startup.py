"""registro_startup: list parsing, name matching and the rule that only counts leave the module."""

import io
import json
import unittest
import zipfile
from unittest import mock

from pipeline.sources import registro_startup as rs

HEADER = ("denominazione|nat.giuridica|codice fiscale |pv|comune|sezione attività|regione|prevalenza femminile |"
          "prevalenza giovanile |prevalenza straniera |")


def make_zip(rows: list[str], name="startup_30112026.csv") -> bytes:  # noqa: D103
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(name, ("\r\n".join([HEADER] + rows) + "\r\n").encode("cp1252"))
        z.writestr("startup.xls", b"")
    return buf.getvalue()


CONFINI = {
    "provinces": [{"code": "015", "sigla": "MI"}, {"code": "021", "sigla": "BZ"}, {"code": "031", "sigla": "GO"},
                  {"code": "283", "sigla": "SS"}, {"code": "083", "sigla": "ME"}],
    "states": [{"fips": "03", "name": "Lombardia"}, {"fips": "04", "name": "Trentino-Alto Adige/Südtirol"},
               {"fips": "06", "name": "Friuli-Venezia Giulia"}, {"fips": "19", "name": "Sicilia"},
               {"fips": "20", "name": "Sardegna"}],
    "counties": [
        {"geoid": "015146", "name": "Milano", "name_alt": None, "province": "015", "state_fips": "03"},
        {"geoid": "021008", "name": "Bolzano/Bozen", "name_alt": "Bozen", "province": "021", "state_fips": "04"},
        {"geoid": "021056", "name": "Naz-Sciaves/Natz-Schabs", "name_alt": "Natz-Schabs", "province": "021",
         "state_fips": "04"},
        {"geoid": "031022", "name": "Savogna d'Isonzo-Sovodnje ob Soči", "name_alt": None, "province": "031",
         "state_fips": "06"},
        {"geoid": "090090", "name": "San Teodoro", "name_alt": None, "province": "283", "state_fips": "20"},
        {"geoid": "083090", "name": "San Teodoro", "name_alt": None, "province": "083", "state_fips": "19"},
    ],
}


def row(name, pv, comune, regione, sez="K TELECOMUNICAZIONI", fem="NO", gio="NO", stra="NO", cf="01234567890"):
    return f"{name}   |SRL|{cf} |{pv}|{comune}    |{sez}|{regione}  |{fem}|{gio}|{stra}|"


class ReadList(unittest.TestCase):
    def test_date_and_padding(self):
        date, rows = rs.read_list(make_zip([row("ACME S.R.L.", "MI", "MILANO", "LOMBARDIA")]))
        self.assertEqual(date, "2026-11-30")
        self.assertEqual(rows[0]["comune"], "MILANO")
        self.assertEqual(rows[0]["pv"], "MI")

    def test_needs_the_dated_csv(self):
        with self.assertRaises(ValueError):
            rs.read_list(make_zip([], name="altro.csv"))


class Match(unittest.TestCase):
    def setUp(self):
        with mock.patch.object(rs, "load_interim", return_value=CONFINI):
            self.idx = rs.Index()

    def test_names(self):
        self.assertEqual(self.idx.match("MI", "MILANO", "LOMBARDIA"), "015146")
        self.assertEqual(self.idx.match("BZ", "BOLZANO", "TRENTINO-ALTO ADIGE"), "021008")
        self.assertEqual(self.idx.match("BZ", "NAZ-SCIAVES", "TRENTINO-ALTO ADIGE"), "021056")
        self.assertEqual(self.idx.match("GO", "SAVOGNA D'ISONZO", "FRIULI-VENEZIA GIULIA"), "031022")

    def test_moved_province_falls_back_to_the_region(self):
        # San Teodoro is listed under NU but is in Gallura (SS) since 2025; a namesake exists in Sicily
        self.assertEqual(self.idx.match("NU", "SAN TEODORO", "SARDEGNA"), "090090")

    def test_abroad_does_not_match(self):
        self.assertIsNone(self.idx.match("MI", "TALLINN", "LOMBARDIA"))


class Process(unittest.TestCase):
    def run_process(self, lists):
        """lists: {zip name: bytes}."""
        src = rs.RegistroStartup()
        files = {name: mock.MagicMock() for name in lists}
        for name, f in files.items():
            f.exists.return_value = True
            f.read_bytes.return_value = lists[name]
        raw = mock.MagicMock()
        raw.__truediv__.side_effect = lambda name: files[name]
        with mock.patch.object(rs, "load_interim", return_value=CONFINI), \
                mock.patch.object(type(src), "raw_dir", new_callable=mock.PropertyMock, return_value=raw):
            return src.process()

    def three(self, startup_rows, pmi_rows=None, inc_rows=None):
        return {"startup.zip": make_zip(startup_rows),
                "pminnovative.zip": make_zip(pmi_rows or [row("PMI SEGRETA", "MI", "MILANO", "LOMBARDIA", cf="99")],
                                             name="pmi_30112026.csv"),
                "incubatori.zip": make_zip(inc_rows or [row("INCUBA SEGRETO", "BZ", "BOLZANO", "TRENTINO", cf="77")],
                                           name="incubatori_30112026.csv")}

    def test_only_counts_leave_the_module(self):
        rows = [row("SEGRETA ALFA S.R.L.", "MI", "MILANO", "LOMBARDIA", fem="Forte"),
                row("SEGRETA BETA S.R.L.", "MI", "MILANO", "LOMBARDIA", sez="N ATTIVITÀ PROFESSIONALI", gio="Esclusiva",
                    cf="02"),
                row("SEGRETA GAMMA S.R.L.", "BZ", "BOLZANO", "TRENTINO-ALTO ADIGE", stra="Maggioritaria", cf="03")]
        out = self.run_process(self.three(rows))
        st = out["lists"]["startup"]
        self.assertEqual(st["comuni"]["015146"], {"total": 2, "sections": {"K": 1, "N": 1}, "female": 1, "young": 1,
                                                  "foreign": 0})
        self.assertEqual(st["comuni"]["021008"]["foreign"], 1)
        self.assertEqual(st["regioni"], {"LOMBARDIA": 2, "TRENTINO-ALTO ADIGE": 1})
        self.assertEqual(out["lists"]["pmi"]["comuni"]["015146"]["total"], 1)
        self.assertEqual(out["lists"]["incubatori"]["comuni"]["021008"]["total"], 1)
        self.assertEqual(out["date"], "2026-11-30")
        text = json.dumps(out, default=str)
        for secret in ("SEGRETA", "SEGRETO", "01234567890", "PMI SEGRETA"):
            self.assertNotIn(secret, text)

    def test_overlaps_are_counted_and_startup_pmi_refused(self):
        same = row("DOPPIA", "MI", "MILANO", "LOMBARDIA", cf="55")
        out = self.run_process(self.three([same], inc_rows=[row("INC", "MI", "MILANO", "LOMBARDIA", cf="55")]))
        self.assertEqual(out["overlap"], {"startup_pmi": 0, "incubatori_startup": 1, "incubatori_pmi": 0})
        with self.assertRaises(ValueError):
            self.run_process(self.three([same], pmi_rows=[same]))

    def test_lists_of_different_weeks_are_refused(self):
        lists = self.three([row("A", "MI", "MILANO", "LOMBARDIA")])
        lists["incubatori.zip"] = make_zip([row("I", "MI", "MILANO", "LOMBARDIA", cf="8")],
                                           name="incubatori_23112026.csv")
        with self.assertRaises(ValueError):
            self.run_process(lists)


if __name__ == "__main__":
    unittest.main()
