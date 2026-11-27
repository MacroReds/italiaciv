"""MUR universities: join on the numeric code, latest academic year, no network."""

import unittest

from pipeline.sources.mur_atenei import build_atenei, code_parts, read_csv

ISCRITTI = (
    "AnnoA;AteneoNOME;AteneoCOD;SESSO;Iscritti\r\n"
    "2024/2025;Bologna;3701;F;10\r\n"
    "2025/2026;Bologna;3701;F;60\r\n"
    "2025/2026;Bologna;3701;M;40\r\n"
    "2025/2026;Aosta;701;F;5\r\n"
    "2025/2026;Aosta;701;9;1\r\n"
    "2025/2026;Casamassima \u2013 LUM;7203;F;7\r\n"
).encode("cp1252")
ATENEI = (
    "﻿COD_Ateneo;NomeEsteso;NomeOperativo;Status;Descrizione;StataleLibera;Indirizzo;CITTA;PROVINCIA;REGIONE;NOME_REGIONE_MACRO\r\n"
    "00701;Università della Valle d'Aosta;Aosta;A;Università;L;Strada Cappuccini, 2A;AOSTA;AOSTA;VALLE D'AOSTA;NORD-OVEST\r\n"
    "03701;Università di Bologna;Bologna;A;Università;S;Via Zamboni, 33;BOLOGNA;BOLOGNA;EMILIA-ROMAGNA;NORD-EST\r\n"
    "07203;LUM;Casamassima – LUM;A;Università;L;;CASAMASSIMA;BARI;PUGLIA;SUD\r\n"
    "99999;Ateneo senza iscritti;Vuoto;M;ISEF;L;;;ROMA;LAZIO;CENTRO\r\n"
).encode("utf-8")


class MurTest(unittest.TestCase):
    def test_code_parts(self):
        self.assertEqual(code_parts("3701"), ("037", "01"))
        self.assertEqual(code_parts(701), ("007", "01"))
        self.assertEqual(code_parts("00101"), ("001", "01"))

    def test_latest_year_and_join_by_code(self):
        year, rows = build_atenei(read_csv(ISCRITTI, "cp1252"), read_csv(ATENEI, "utf-8-sig"))
        self.assertEqual(year, "2025/2026")
        by = {r["code"]: r for r in rows}
        self.assertEqual(sorted(by), ["00701", "03701", "07203"])  # the ateneo without students is not listed
        self.assertEqual(by["03701"]["enrolled"], 100)  # the 2024/25 row is ignored
        self.assertEqual((by["03701"]["enrolled_f"], by["03701"]["enrolled_m"]), (60, 40))
        self.assertEqual(by["00701"]["enrolled_other"], 1)  # sex code "9"
        self.assertEqual(by["00701"]["enrolled"], 6)
        self.assertEqual(by["03701"]["province_istat"], "037")
        self.assertIs(by["03701"]["state"], True)
        self.assertIs(by["00701"]["state"], False)
        self.assertEqual(by["07203"]["short_name"], "Casamassima – LUM")

    def test_missing_address_is_null(self):
        _, rows = build_atenei(read_csv(ISCRITTI, "cp1252"), read_csv(ATENEI, "utf-8-sig"))
        self.assertIsNone({r["code"]: r for r in rows}["07203"]["address"])

    def test_students_without_registry_row_fail_loudly(self):
        iscritti = read_csv(b"AnnoA;AteneoNOME;AteneoCOD;SESSO;Iscritti\r\n2025/2026;X;4242;F;1\r\n", "cp1252")
        with self.assertRaises(ValueError):
            build_atenei(iscritti, read_csv(ATENEI, "utf-8-sig"))


if __name__ == "__main__":
    unittest.main()
