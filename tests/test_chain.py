"""La catena dell'innovazione sui dati pubblicati (specs/001-lente-innovazione).

Le altre lenti e le altre colonne non devono cambiare (FR-018): tests/fixtures/chain_baseline.json conserva la loro
impronta di prima del lavoro. L'impronta vale finché le fonti sono le stesse: se un file grezzo di un'altra fonte
cambia, il confronto non ha più senso e il test si salta da solo. Per rifarla:  python -m tests.test_chain --baseline
"""

import hashlib
import json
import sys
import unittest
from pathlib import Path

from pipeline.build import counties

ROOT = Path(__file__).parent.parent
WEB_DATA = ROOT / "web" / "data"
BASELINE = Path(__file__).parent / "fixtures" / "chain_baseline.json"
CHAIN_LENSES = {"hightech", "startups", "horizon"}
CHAIN_COLUMNS = {"innov", "hightech_n", "asia_n", "hightech", "horizon_n", "horizon_eur", "horizon_pc"}
CHAIN_SOURCES = {"registro_startup", "cordis_horizon"}
MIN_POP = 5_000


def load(name):
    return json.loads((WEB_DATA / name).read_text())


def digest(x) -> str:
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def fingerprint() -> dict:
    lenses, counties = load("lenses.json"), load("counties.json")
    return {
        "sources": digest(sorted([s["id"], f["file"], f["sha256"]] for s in load("sources.json")
                                 if s["id"] not in CHAIN_SOURCES for f in s["files"])),
        "lenses": {l["id"]: digest(l) for l in lenses["lenses"] if l["id"] not in CHAIN_LENSES},
        "columns": {c: digest([r[i] for r in counties["rows"]]) for i, c in enumerate(counties["columns"])
                    if c not in CHAIN_COLUMNS},
    }


@unittest.skipUnless((WEB_DATA / "lenses.json").exists(), "web/data non costruito")
class OtherDataUntouched(unittest.TestCase):
    def test_other_lenses_and_columns_are_the_same(self):
        base, now = json.loads(BASELINE.read_text()), fingerprint()
        if base["sources"] != now["sources"]:
            self.skipTest("le altre fonti sono state aggiornate: impronta di partenza non più confrontabile")
        self.assertEqual(now["lenses"], base["lenses"])
        self.assertEqual(now["columns"], base["columns"])


def comuni_doc(rows):
    """A counties.json with only what the chain check reads."""
    cols = ["geoid", "population", "startups_n", "pmi_n", "incubators_n", "innov", "hightech_n", "asia_n", "hightech",
            "horizon_n", "horizon_eur", "horizon_pc"]
    return {"columns": cols, "rows": rows}


class ChainCheck(unittest.TestCase):
    GOOD = [["000001", 4_999, 1, 0, 0, None, 2.0, 10.0, None, 1, 900, None],
            ["000002", 5_000, 0, 0, 0, 0.0, 2.0, 10.0, 0.2, 0, 0, 0.0]]

    def broken(self, row, col, value):
        rows = [list(r) for r in self.GOOD]
        doc = comuni_doc(rows)
        rows[row][doc["columns"].index(col)] = value
        return counties.chain_problems(doc)

    def test_good_rows_pass(self):
        self.assertEqual(counties.chain_problems(comuni_doc(self.GOOD)), [])

    def test_rate_below_the_threshold_fails(self):
        self.assertTrue(self.broken(0, "innov", 2.0))
        self.assertTrue(self.broken(0, "hightech", 0.0))
        self.assertTrue(self.broken(0, "horizon_pc", 0.18))

    def test_missing_count_or_rate_fails(self):
        self.assertTrue(self.broken(0, "hightech_n", None))
        self.assertTrue(self.broken(1, "innov", None))
        self.assertTrue(self.broken(1, "horizon_eur", None))

    def test_part_larger_than_the_whole_fails(self):
        self.assertTrue(self.broken(1, "hightech_n", 11.0))


@unittest.skipUnless((WEB_DATA / "counties.json").exists(), "web/data non costruito")
class Published(unittest.TestCase):
    def test_all_comuni_follow_the_threshold(self):
        doc = load("counties.json")
        self.assertEqual(len(doc["rows"]), 7896)
        self.assertEqual(counties.chain_problems(doc), [])

    def test_the_family_and_its_lenses(self):
        doc = load("lenses.json")
        fam = {f["id"]: f for f in doc["families"]}["innovazione"]
        self.assertEqual(fam["default"], "hightech")
        chain = [l for l in doc["lenses"] if l.get("family") == "innovazione"]
        self.assertEqual([l["id"] for l in chain], [m["lens"] for m in load("nation.json")["chain"]["measures"]])
        for l in chain:
            self.assertEqual(l["higher_is"], "neutral")
            self.assertTrue(l["short"] and l["cite"])
            self.assertLessEqual(len(l["note"]), 200, l["id"])
            self.assertIn("5.000 abitanti", l["note"])

    def test_the_map_paints_the_comune_or_its_province(self):
        """Hexes that belong to one municipality only: its own rate from the threshold up, else its province's."""
        doc, hexes = load("counties.json"), load("hexcomuni.json")["cells"]
        ix = {c: i for i, c in enumerate(doc["columns"])}
        prov = {c["id"]: c for c in load("cities.json")}
        lenses = {l["id"]: l["values"] for l in load("lenses.json")["lenses"]}
        for lens, own, area, tol in (("hightech", "hightech", "hightech", 1e-4), ("startups", "innov", "innov_per10k", 0.01)):
            same = seen = small = 0
            for cell, v in hexes.items():
                if len(v) != 2 or lenses[lens][int(cell)] is None:
                    continue
                r = doc["rows"][v[0]]
                big = r[ix["population"]] >= MIN_POP
                want = r[ix[own]] if big else prov[r[ix["cbsa"]]][area]
                seen += 1
                small += not big
                same += abs(lenses[lens][int(cell)] - want) <= tol
            self.assertGreater(small, 100)
            self.assertGreater(same / seen, 0.99, f"{lens}: {same}/{seen}")  # the rest: slivers of a neighbour under 10 ha

    def test_the_default_measure_does_not_follow_the_regional_grants(self):
        """SC-007: Benevento and Avellino, 2nd and 5th by registrations, are not in the top ten of the default measure."""
        cities = load("cities.json")
        top = lambda key: [c["name"] for c in sorted(cities, key=lambda c: -c[key])[:10]]
        self.assertIn("Benevento", top("innov_per10k"))  # the effect is there: this test would see it
        self.assertFalse({"Benevento", "Avellino"} & set(top("hightech")), top("hightech"))

    def test_only_counts_never_a_business(self):
        """FR-004: no name, tax code or site of a business (or beneficiary) in what the browser gets."""
        banned = {"denominazione", "ragione_sociale", "codice_fiscale", "cf", "sito", "url_impresa", "piva", "vat",
                  "vatnumber", "organisationid", "organisationurl"}

        def keys(x):
            if isinstance(x, dict):
                for k, v in x.items():
                    yield k.lower()
                    yield from keys(v)
            elif isinstance(x, list):
                for v in x:
                    if isinstance(v, (dict, list)):
                        yield from keys(v)

        for name in ("cities.json", "states.json", "nation.json", "counties.json", "horizon.json"):
            if (WEB_DATA / name).exists():
                doc = load(name)
                self.assertEqual(set(keys(doc)) & banned, set(), name)
                if name == "counties.json":
                    self.assertEqual(set(doc["columns"]) & banned, set())


if __name__ == "__main__":
    if "--baseline" in sys.argv:
        BASELINE.write_text(json.dumps(fingerprint(), indent=1) + "\n")
    else:
        unittest.main()
