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

ROOT = Path(__file__).parent.parent
WEB_DATA = ROOT / "web" / "data"
BASELINE = Path(__file__).parent / "fixtures" / "chain_baseline.json"
CHAIN_LENSES = {"hightech", "startups", "horizon"}
CHAIN_COLUMNS = {"innov", "hightech_n", "asia_n", "hightech", "horizon_n", "horizon_eur", "horizon_pc"}
CHAIN_SOURCES = {"registro_startup", "cordis_horizon"}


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


if __name__ == "__main__":
    if "--baseline" in sys.argv:
        BASELINE.write_text(json.dumps(fingerprint(), indent=1) + "\n")
    else:
        unittest.main()
