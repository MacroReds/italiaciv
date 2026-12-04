"""registro_startup: list parsing, name matching and the rule that only counts leave the module."""

import io
import json
import unittest
import zipfile
from unittest import mock

from pipeline.sources import registro_startup as rs

HEADER = ("denominazione|nat.giuridica|codice fiscale |pv|comune|sezione attività|regione|prevalenza femminile |"
          "prevalenza giovanile |prevalenza straniera |")


def make_zip(rows: list[str], name="startup_30112026.csv") -> bytes:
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


def row(name, pv, comune, regione, sez="K TELECOMUNICAZIONI", fem="NO", gio="NO", stra="NO"):
    return f"{name}   |SRL|01234567890 |{pv}|{comune}    |{sez}|{regione}  |{fem}|{gio}|{stra}|"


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
    def test_only_counts_leave_the_module(self):
        rows = [row("SEGRETA ALFA S.R.L.", "MI", "MILANO", "LOMBARDIA", fem="Forte"),
                row("SEGRETA BETA S.R.L.", "MI", "MILANO", "LOMBARDIA", sez="N ATTIVITÀ PROFESSIONALI", gio="Esclusiva"),
                row("SEGRETA GAMMA S.R.L.", "BZ", "BOLZANO", "TRENTINO-ALTO ADIGE", stra="Maggioritaria")]
        src = rs.RegistroStartup()
        with mock.patch.object(rs, "load_interim", return_value=CONFINI), \
                mock.patch.object(type(src), "raw_dir", new_callable=mock.PropertyMock) as raw:
            raw.return_value = mock.MagicMock()
            path = raw.return_value / rs.ZIP_NAME
            path.exists.return_value = True
            path.read_bytes.return_value = make_zip(rows)
            out = src.process()
        self.assertEqual(out["comuni"]["015146"], {"total": 2, "sections": {"K": 1, "N": 1}, "female": 1, "young": 1,
                                                   "foreign": 0})
        self.assertEqual(out["comuni"]["021008"]["foreign"], 1)
        self.assertEqual(out["italia"]["total"], 3)
        text = json.dumps(out, default=str)
        self.assertNotIn("SEGRETA", text)
        self.assertNotIn("01234567890", text)


if __name__ == "__main__":
    unittest.main()
