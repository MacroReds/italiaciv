"""Ricalcola dai file grezzi i numeri della catena per cinque comuni noti e li confronta con web/data (SC-001).

    uv run python tests/verifica_comuni.py        esce con 1 se un numero non torna

Non usa nulla di pipeline/: è un secondo conto, scritto a parte. Serve data/raw (fuori da git).
"""

import csv
import io
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent.parent
RAW, WEB = ROOT / "data" / "raw", ROOT / "web" / "data"
MIN_POP = 5_000  # abitanti: sotto, niente tasso del comune
#         codice    nome                  sigla  come lo scrive il Registro
COMUNI = [("058091", "Roma", "RM", "ROMA"), ("015146", "Milano", "MI", "MILANO"), ("059011", "Latina", "LT", "LATINA"),
          ("078055", "Fiumefreddo Bruzio", "CS", "FIUMEFREDDO BRUZIO"),
          ("022162", "Ruffrè-Mendola", "TN", "RUFFRE'-MENDOLA")]


def registro() -> dict[str, dict]:
    """codice → {"startups_n", "pmi_n"}: righe degli elenchi con quella sigla e quel comune."""
    out = {c[0]: {} for c in COMUNI}
    for file, key in (("startup.zip", "startups_n"), ("pminnovative.zip", "pmi_n")):
        with zipfile.ZipFile(RAW / "registro_startup" / file) as z:
            name = next(n for n in z.namelist() if n.endswith(".csv"))
            rows = list(csv.reader(io.StringIO(z.read(name).decode("latin-1"), newline=""), delimiter="|"))
        head = [h.strip() for h in rows[0]]
        pv, comune = head.index("pv"), head.index("comune")
        seen = [(r[pv].strip(), r[comune].strip()) for r in rows[1:] if len(r) > comune]
        for code, _, sigla, label in COMUNI:
            out[code][key] = seen.count((sigla, label))
    return out


HIGH_TECH = {"21", "26", "59", "60", "61", "62", "63", "72"}  # Eurostat, htec_esms_an_3.pdf


def asia() -> dict[str, dict]:
    """codice → {"hightech_n", "asia_n"}: addetti (LUEMPDAA) nelle divisioni ad alta tecnologia e in tutte."""
    out = {c[0]: {"hightech_n": 0.0, "asia_n": 0.0} for c in COMUNI}
    with open(RAW / "istat_asia" / "asia_ul_addetti_2024.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["REF_AREA"] in out and r["DATA_TYPE"] == "LUEMPDAA" and r["PERS_EMPL_SIZE_CLASS"] == "TOTAL" and r["OBS_VALUE"]:
                code, v = r["ECON_ACTIVITY_NACE_2007"], float(r["OBS_VALUE"])
                if code == "0010":
                    out[r["REF_AREA"]]["asia_n"] += v
                elif code in HIGH_TECH:
                    out[r["REF_AREA"]]["hightech_n"] += v
    return {g: {k: round(v, 2) for k, v in d.items()} for g, d in out.items()}


def main() -> int:
    doc = json.loads((WEB / "counties.json").read_text())
    pub = {r[0]: dict(zip(doc["columns"], r)) for r in doc["rows"]}
    reg, emp = registro(), asia()
    bad = 0

    def compare(code, name, key, want):
        nonlocal bad
        got = pub[code].get(key)
        ok = got == want or (got is not None and want is not None and abs(got - want) < 1e-9)
        bad += not ok
        print(f"  {'ok ' if ok else 'NO '} {name:20} {key:12} grezzi {want}  pubblicato {got}")

    for code, name, _, _ in COMUNI:
        pop = pub[code]["population"]
        big = pop >= MIN_POP
        for k, v in reg[code].items():
            compare(code, name, k, v)
        n = reg[code]["startups_n"] + reg[code]["pmi_n"]
        compare(code, name, "innov", round(1e4 * n / pop, 2) if big else None)
        for k, v in emp[code].items():
            compare(code, name, k, v)
        compare(code, name, "hightech", round(emp[code]["hightech_n"] / emp[code]["asia_n"], 4) if big else None)
    print("tutto torna" if not bad else f"{bad} numeri non tornano")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
