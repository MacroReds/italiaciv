"""Invarianti del codice del sito sui dati veri (tests/js/invariants.mjs, in Node).

Il cancello controlla i dati; questo controlla che il frontend li mostri con la scala giusta
(es. abitanti per esagono nella vista città: un errore di unità li gonfiava di 69 volte).
Senza Node il test viene saltato, e lo dice.
"""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent / "js" / "invariants.mjs"
WEB_DATA = Path(__file__).parent.parent / "web" / "data"


@unittest.skipUnless(shutil.which("node"), "Node non installato: invarianti del frontend non controllati")
@unittest.skipUnless((WEB_DATA / "world.json").exists(), "web/data non costruito")
class FrontendInvariantsTest(unittest.TestCase):
    def test_invariants(self):
        p = subprocess.run(["node", str(SCRIPT)], capture_output=True, text=True, timeout=300)
        lines = [l for l in p.stdout.splitlines() if l.startswith("{")]
        self.assertTrue(lines, f"nessun risultato da invariants.mjs:\n{p.stderr[-2000:]}")
        out = json.loads(lines[-1])
        failed = [f"{c['name']}: {c['detail']}" for c in out["checks"] if not c["ok"]]
        self.assertEqual(failed, [], "\n".join(failed))


if __name__ == "__main__":
    unittest.main()
