"""cordis_horizon: matching by name, kinds, what counts as a participation, and that no organisation leaves the module."""

import io
import json
import unittest
import zipfile
from unittest import mock

from pipeline.sources import cordis_horizon as ch
from pipeline.sources import registro_startup as rs

COLUMNS = ["projectID", "organisationID", "name", "SME", "activityType", "postCode", "city", "country", "geolocation",
           "role", "netEcContribution"]
CONFINI = {
    "provinces": [{"code": "010", "sigla": "GE", "name": "Genova"}, {"code": "015", "sigla": "MI", "name": "Milano"},
                  {"code": "058", "sigla": "RM", "name": "Roma"}, {"code": "108", "sigla": "MB", "name": "Monza e della Brianza"},
                  {"code": "022", "sigla": "TN", "name": "Trento"}, {"code": "016", "sigla": "BG", "name": "Bergamo"},
                  {"code": "036", "sigla": "MO", "name": "Modena"}],
    "states": [{"fips": "03", "name": "Lombardia"}, {"fips": "07", "name": "Liguria"}, {"fips": "12", "name": "Lazio"},
               {"fips": "04", "name": "Trentino-Alto Adige/Südtirol"}],
    "counties": [
        {"geoid": g, "name": n, "name_alt": None, "province": p, "state_fips": s} for g, n, p, s in (
            ("010025", "Genova", "010", "07"), ("015146", "Milano", "015", "03"), ("058091", "Roma", "058", "12"),
            ("108030", "Meda", "108", "03"), ("022001", "Calliano", "022", "04"), ("016001", "Calliano", "016", "03"),
            ("036046", "Vignola", "036", "03"), ("022216", "Vignola-Falesina", "022", "04"), ("036023", "Modena", "036", "03"),
            ("036036", "San Biagio", "036", "03"))],
}


def row(project="1", org="A", city="Milano", eur="100,5", role="participant", kind="PRC", sme="false", cap="20100",
        country="IT", geo="(41.9,12.5)"):
    return dict(zip(COLUMNS, [project, org, "ACME SPA", sme, kind, cap, city, country, geo, role, eur]))


def make_zip(rows):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        lines = [";".join(COLUMNS)] + [";".join(r[c] for c in COLUMNS) for r in rows]
        z.writestr(zipfile.ZipInfo("organization.csv", (2026, 11, 27, 0, 0, 0)), "\ufeff" + "\r\n".join(lines) + "\r\n")
    return buf.getvalue()


class CordisHorizon(unittest.TestCase):
    def setUp(self):
        for mod in (rs, ch):
            p = mock.patch.object(mod, "load_interim", return_value=CONFINI)
            p.start()
            self.addCleanup(p.stop)
        # ISTAT localities: (municipality 2025, name)
        p = mock.patch.object(ch, "localities", return_value=[("036036", "Rivotorto"), ("036023", "Borgo"), ("036046", "Borgo"),
                                                              ("036036", "Dosso"), ("036036", "Spicchio-Sovigliana")])
        p.start()
        self.addCleanup(p.stop)

    def match(self, city):
        return ch.Matcher().match(city)

    def count(self, *rows, he=()):
        return ch.count({"h2020": list(rows), "he": list(he)}, ch.Matcher())

    def test_names(self):
        self.assertEqual(self.match("ROMA"), "058091")
        self.assertEqual(self.match("Rome"), "058091")
        self.assertEqual(self.match("GENOVA GE"), "010025")
        self.assertEqual(self.match("MEDA (MB)"), "108030")
        self.assertEqual(self.match("Meda, Monza e della Brianza"), "108030")
        self.assertEqual(self.match("Genoa GE"), "010025")

    def test_ambiguous_or_unknown_names_stay_out(self):
        self.assertIsNone(self.match("Calliano"))
        self.assertEqual(self.match("Calliano TN"), "022001")
        self.assertIsNone(self.match("Paris"))
        self.assertIsNone(self.match("Genova MI"))
        self.assertIsNone(self.match(""))

    def test_wrong_coordinates_are_ignored(self):
        self.assertEqual(list(self.count(row(city="Genova", cap="16100", geo="(41.9,12.5)"))["comuni"]), ["010025"])

    def place(self, city, cap):
        """Where a row goes when enough rows of Modena tell that postcodes 41xxx are of that province."""
        known = [row(org=str(i), city="Modena", cap="41121", eur="0") for i in range(60)]
        d = self.count(*known, row(city=city, cap=cap, org="X", eur="9"))
        return next((g for g, m in d["comuni"].items() if m["h2020"]["company"][1]), None)

    def test_the_postcode_tells_homonyms_apart(self):
        self.assertEqual(self.place("Vignola", "41058"), "036046")  # not Vignola-Falesina (TN)
        self.assertIsNone(self.place("Vignola", ""))
        self.assertIsNone(self.place("Vignola", "99058"))

    def test_hamlets_by_the_istat_list(self):
        self.assertEqual(self.place("Frazione Rivotorto", "41030"), "036036")
        self.assertEqual(self.place("RIVOTORTO MO", "41030"), "036036")
        self.assertEqual(self.place("Sovigliana", "41030"), "036036")
        self.assertIsNone(self.place("Borgo", "41030"))  # two municipalities have one
        self.assertIsNone(self.place("Rivotorto", "20100"))  # postcode of another province

    def test_municipality_written_inside_a_longer_text(self):
        self.assertEqual(self.place("Zona Industriale di Vignola", "41058"), "036046")
        self.assertEqual(self.place("Dosso Modena", "41030"), "036036")  # the hamlet, not the province's capital
        self.assertIsNone(self.place("Ignoto Modena", "41030"))  # the capital's name, a postcode never seen there
        self.assertEqual(self.place("Quartiere Ignoto Modena", "41121"), "036023")

    def test_one_wrong_letter(self):
        self.assertEqual(self.place("San Bagio", "41030"), "036036")
        self.assertEqual(self.place("Vingola MO", "41058"), "036046")
        self.assertIsNone(self.place("San Baggo", "41030"))

    def test_kinds_and_programmes(self):
        d = self.count(row(org="A", kind="HES"), row(org="B", kind="REC"), row(org="C", kind="PUB"),
                       row(org="D", kind="PRC", sme="true"), row(org="E", kind="PRC"), row(org="F", kind="OTH"),
                       row(org="G", kind=""), he=[row(org="A", kind="HES", eur="7")])
        m = d["comuni"]["015146"]
        self.assertEqual(m["h2020"], {"public": [3, 301.5], "company": [1, 100.5], "sme": [1, 100.5], "other": [2, 201.0]})
        self.assertEqual(m["he"]["public"], [1, 7.0])
        self.assertEqual(d["italia"], m)

    def test_unknown_kind_or_role_stops(self):
        with self.assertRaises(ValueError):
            self.count(row(kind="XYZ"))
        with self.assertRaises(ValueError):
            self.count(row(role="sponsor"))

    def test_participations_once_per_project_and_only_funded_roles(self):
        d = self.count(row(), row(eur="50"), row(role="associatedPartner", org="B", eur="10"), row(role="coordinator", project="2"))
        self.assertEqual(d["italia"]["h2020"]["company"], [2, 261.0])  # money of every row, participations once

    def test_not_a_number_stops(self):
        for bad in ("", "n.d.", "nan", "-5"):
            with self.assertRaises(ValueError, msg=bad):
                self.count(row(eur=bad))

    def test_only_italy_is_read(self):
        rows, date = ch.read_rows(make_zip([row(), row(country="FR", city="Paris")]))
        self.assertEqual((len(rows), date), (1, "2026-11-27"))

    def test_blocks_when_too_little_is_matched(self):
        ch.verify(self.count(row(eur="95"), row(city="Paris", org="B", eur="5")))
        with self.assertRaisesRegex(ValueError, "95%"):
            ch.verify(self.count(row(eur="94"), row(city="Paris", org="B", eur="6")))

    def test_blocks_when_the_cells_do_not_add_up(self):
        d = self.count(row(), row(city="Genova", cap="16100", org="B"))
        ch.verify(d)
        d["comuni"]["010025"]["h2020"]["company"][1] += 1
        with self.assertRaisesRegex(ValueError, "somma"):
            ch.verify(d)
        d = self.count(row())
        d["italia"]["he"]["public"][0] += 1
        with self.assertRaisesRegex(ValueError, "partecipazioni"):
            ch.verify(d)

    def test_postcode_disagreement_is_declared(self):
        rows = [row(org=str(i), city="Roma", cap="00185") for i in range(99)] + [row(org="X", city="Milano", cap="00100")]
        self.assertEqual(self.count(*rows)["coverage"]["cap_disagree_rows"], 1)

    def test_no_organisation_leaves_the_module(self):
        self.assertNotIn("ACME", json.dumps(self.count(row(), row(city="Paris", org="Z", eur="1"))))


if __name__ == "__main__":
    unittest.main()
