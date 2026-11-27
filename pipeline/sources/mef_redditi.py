"""Redditi e principali variabili IRPEF su base comunale, anno d'imposta 2024 (MEF, Dipartimento delle Finanze).

Forma dell'interim (data/interim/mef_redditi.json):

    {"year": 2024, "unit": "euro",
     "municipalities": {PRO_COM_T (6 cifre, str): {
         "name": str,                      # denominazione come nel file MEF (solo per leggere, non per unire)
         "taxpayers": int|None,            # numero di contribuenti
         "total_income":   {"n": int|None, "amount": int|None},   # reddito complessivo
         "taxable_income": {"n": ..., "amount": ...},             # reddito imponibile
         "net_tax":        {"n": ..., "amount": ...},             # imposta netta
         "employee_income":{"n": ..., "amount": ...},             # reddito da lavoro dipendente e assimilati
         "pension_income": {"n": ..., "amount": ...},             # reddito da pensione
         "classes": {"le0": {"n", "amount"}, "0_10000": ..., "10000_15000": ..., "15000_26000": ...,
                     "26000_55000": ..., "55000_75000": ..., "75000_120000": ..., "gt120000": ...}}},
     "unassigned": {... stessa forma, senza "name"},   # riga "Mancante/errata" (codice comune 0): contribuenti
                                                         # che il MEF non riesce ad attribuire a un comune
     "national": {"sum_of_municipalities": {taxpayers, total_income_amount, ...}, "null_counts": {...}}}

Unità: "n" = numero di contribuenti (frequenza); "amount" = euro (interi, come pubblicati; il reddito
complessivo di una classe può essere negativo per la classe "<= 0"). Le cifre sono quelle del MEF, senza
arrotondamenti né stime.

null = cella vuota nel file del MEF, cioè valore oscurato (di norma per tutela del segreto statistico, comuni
con pochi contribuenti). Mai trasformato in 0. Uno 0 scritto nel file resta 0: è il valore pubblicato.
I totali nazionali sommano solo i valori presenti e dichiarano quanti comuni sono null: dove ci sono null
il totale è un minimo, non una stima.
"""

from __future__ import annotations

import csv
import io
import zipfile

from ..core.source import Source, SourceInfo

YEAR = 2024
URL = (
    "https://www1.finanze.gov.it/finanze/analisi_stat/public/v_4_0_0/contenuti/"
    "Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.zip?d=1615465800"
)
FILE = "Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.zip"
CSV_NAME = "Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.csv"
HOMEPAGE = "https://www1.finanze.gov.it/finanze/analisi_stat/public/index.php?opendata=yes"
UNASSIGNED_CODE = "0"
EXPECTED_COLUMNS = 53
EXPECTED_ROWS = 7896  # municipalities at 1 Jan 2025 (same as istat_confini)

# internal key -> prefix of the column header; the file has "<prefix> - Frequenza" and "<prefix> - Ammontare in euro"
BLOCKS = {
    "total_income": "Reddito complessivo",
    "taxable_income": "Reddito imponibile",
    "net_tax": "Imposta netta",
    "employee_income": "Reddito da lavoro dipendente e assimilati",
    "pension_income": "Reddito da pensione",
}
CLASSES = {
    "le0": "Reddito complessivo minore o uguale a zero euro",
    "0_10000": "Reddito complessivo da 0 a 10000 euro",
    "10000_15000": "Reddito complessivo da 10000 a 15000 euro",
    "15000_26000": "Reddito complessivo da 15000 a 26000 euro",
    "26000_55000": "Reddito complessivo da 26000 a 55000 euro",
    "55000_75000": "Reddito complessivo da 55000 a 75000 euro",
    "75000_120000": "Reddito complessivo da 75000 a 120000 euro",
    "gt120000": "Reddito complessivo oltre 120000 euro",
}
COL_CODE = "Codice Istat Comune"
COL_NAME = "Denominazione Comune"
COL_TAXPAYERS = "Numero contribuenti"


def _num(cell: str) -> int | None:
    """Empty cell = value withheld by the MEF → None. Never 0."""
    cell = cell.strip()
    if cell == "":
        return None
    return int(cell)


def _pair(row: dict, prefix: str) -> dict:
    return {"n": _num(row[f"{prefix} - Frequenza"]), "amount": _num(row[f"{prefix} - Ammontare in euro"])}


def parse_row(row: dict) -> dict:
    out = {"taxpayers": _num(row[COL_TAXPAYERS])}
    for key, prefix in BLOCKS.items():
        out[key] = _pair(row, prefix)
    out["classes"] = {key: _pair(row, prefix) for key, prefix in CLASSES.items()}
    return out


def parse_csv(text: str) -> tuple[dict, dict | None]:
    """CSV text → (municipalities by 6-digit code, the 'unassigned' row or None)."""
    reader = csv.DictReader(io.StringIO(text), delimiter=";")
    muni: dict[str, dict] = {}
    unassigned = None
    for row in reader:
        code = (row.get(COL_CODE) or "").strip()
        if not code:
            continue
        rec = parse_row(row)
        if code == UNASSIGNED_CODE:
            unassigned = rec
            continue
        if not (len(code) == 6 and code.isdigit()):
            raise ValueError(f"unexpected municipality code {code!r}")
        if code in muni:
            raise ValueError(f"duplicate municipality code {code}")
        muni[code] = {"name": row[COL_NAME].strip(), **rec}
    return muni, unassigned


def _flat(rec: dict) -> dict:
    flat = {"taxpayers": rec["taxpayers"]}
    for key in BLOCKS:
        flat[f"{key}_n"] = rec[key]["n"]
        flat[f"{key}_amount"] = rec[key]["amount"]
    for key in CLASSES:
        flat[f"class_{key}_n"] = rec["classes"][key]["n"]
        flat[f"class_{key}_amount"] = rec["classes"][key]["amount"]
    return flat


def national(muni: dict, unassigned: dict | None) -> dict:
    """Sum of the municipalities (present values only) and how many are null, per field."""
    sums: dict[str, int] = {}
    nulls: dict[str, int] = {}
    for rec in muni.values():
        for k, v in _flat(rec).items():
            if v is None:
                nulls[k] = nulls.get(k, 0) + 1
            else:
                sums[k] = sums.get(k, 0) + v
    out = {"sum_of_municipalities": sums, "null_counts": nulls}
    if unassigned is not None:
        out["sum_with_unassigned"] = {
            k: sums.get(k, 0) + (v or 0) for k, v in _flat(unassigned).items() if v is not None
        }
    return out


class MefRedditi(Source):
    info = SourceInfo(
        id="mef_redditi",
        title="Redditi e principali variabili IRPEF su base comunale, anno d'imposta 2024",
        publisher="Ministero dell'Economia e delle Finanze, Dipartimento delle Finanze",
        homepage=HOMEPAGE,
        license="CC BY 3.0 IT (indicata nel campo «Tipo licenza» della pagina open data del Dipartimento delle Finanze)",
        description="Dichiarazioni dei redditi delle persone fisiche presentate nel 2025 (anno d'imposta 2024), "
        "aggregate per comune di domicilio fiscale: numero di contribuenti, reddito complessivo, imponibile, "
        "imposta netta, redditi da lavoro dipendente e da pensione, e distribuzione per classi di reddito "
        "complessivo. I valori che il MEF oscura restano vuoti.",
        used_for=["Reddito medio dei contribuenti per comune", "Distribuzione del reddito (classi)"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force, expect_binary=True)

    def process(self):
        with zipfile.ZipFile(self.raw_dir / FILE) as z:
            text = z.read(CSV_NAME).decode("latin-1")
        header = next(csv.reader(io.StringIO(text), delimiter=";"))
        if len(header) != EXPECTED_COLUMNS:
            raise ValueError(f"expected {EXPECTED_COLUMNS} columns, got {len(header)}")
        muni, unassigned = parse_csv(text)
        if len(muni) != EXPECTED_ROWS:
            raise ValueError(f"expected {EXPECTED_ROWS} municipalities, got {len(muni)}")
        if unassigned is None:
            raise ValueError("the 'Mancante/errata' row (code 0) is missing")
        return {
            "vintage": f"MEF, redditi IRPEF anno d'imposta {YEAR}",
            "_files": [FILE],
            "year": YEAR,
            "unit": "euro",
            "municipalities": muni,
            "unassigned": unassigned,
            "national": national(muni, unassigned),
        }
