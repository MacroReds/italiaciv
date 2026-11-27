"""Resident population by municipality from ISTAT's POSAS bulk files (demo.istat.it), 1 January 2021-2025.

Source files: https://demo.istat.it/data/posas/POSAS_<year>_it_Comuni.zip, one CSV inside each zip
("Popolazione residente per età, sesso e stato civile al 1° gennaio <year>"): UTF-8 with BOM, separator ";",
a title line, then the header ("Codice comune";"Comune";"Età";...;"Totale maschi";...;"Totale femmine";"Totale"),
one row per municipality and single year of age 0..100 (100 = "100 and over"), plus age 999 = municipality total.

Interim: data/interim/istat_popolazione.json

    {
      "vintage": "...",
      "date":   "2025-01-01",        # reference date of "comuni"
      "year":   2025,
      "comuni": {                    # municipal code (PRO_COM_T, 6 digits, string) as ISTAT publishes it in `year`
        "001001": {
          "total":  int | null,      # residents, both sexes (persons), from the age-999 row
          "male":   int | null,
          "female": int | null,
          "ages":   [101 x int | null]   # residents by single year of age, both sexes; index 0..99 = age 0..99,
                                         # index 100 = "100 and over"
        }, ...
      },
      "series": {                    # total residents on 1 January of each year, both sexes
        "2021": {code: int | null, ...}, ..., "2025": {...}      # codes as published in each year
      },
      "italia": {"total": int, "male": int, "female": int, "ages": [101 x int], "series": {"2021": int, ...}},
                                     # sums over the published municipalities of that year
      "coverage": {...}              # how many codes match the 7,896 of the 1 January 2025 boundaries
    }

Unit: persons. null = the cell is empty in the file (or the code has no row for that item); never replaced by 0 or
an estimate. Codes are NOT remapped. `process` checks, for every municipality and year, that the age-999 total equals
the sum of the single ages and that males + females = total, and raises if not.
"""

from __future__ import annotations

import csv
import io
import json
import zipfile

from ..core.paths import INTERIM
from ..core.source import Source, SourceInfo

YEARS = [2021, 2022, 2023, 2024, 2025]
AGE_YEAR = 2025  # single-year-of-age detail kept for this 1 January (the boundaries' vintage)
NAGES = 101  # 0..99 and 100+
TOTAL_AGE = 999
URL = "https://demo.istat.it/data/posas/POSAS_{year}_it_Comuni.zip"


def zip_file(year: int) -> str:
    return f"POSAS_{year}_it_Comuni.zip"


def is_municipality(code: str) -> bool:
    return len(code) == 6 and code.isdigit()


def _int(cell: str) -> int | None:
    cell = (cell or "").strip()
    if not cell:
        return None
    return int(round(float(cell.replace(",", "."))))


def parse_csv(text: str) -> dict[str, dict]:
    """POSAS CSV text → {code: {"total","male","female","ages": [101]}}; empty cells → None.

    Skips the title line(s) before the header (the row whose first cell is "Codice comune"). Codes that come
    as numbers are zero-filled to 6 digits. Age 999 is the municipality total, ages 0..100 fill `ages`.
    """
    rows = csv.reader(io.StringIO(text.lstrip("\ufeff")), delimiter=";")
    header = None
    for row in rows:
        if row and row[0].strip() == "Codice comune":
            header = [c.strip() for c in row]
            break
    if header is None:
        raise ValueError("POSAS CSV: header row 'Codice comune' not found")
    col = {name: i for i, name in enumerate(header)}
    for need in ("Età", "Totale maschi", "Totale femmine", "Totale"):
        if need not in col:
            raise ValueError(f"POSAS CSV: column {need!r} missing (have {header[:4]}...)")
    out: dict[str, dict] = {}
    for row in rows:
        if len(row) < len(header) or not row[0].strip():
            continue
        code = row[0].strip().zfill(6)
        age = _int(row[col["Età"]])
        e = out.setdefault(code, {"total": None, "male": None, "female": None, "ages": [None] * NAGES})
        if age == TOTAL_AGE:
            e["total"] = _int(row[col["Totale"]])
            e["male"] = _int(row[col["Totale maschi"]])
            e["female"] = _int(row[col["Totale femmine"]])
        elif age is not None and 0 <= age < NAGES:
            e["ages"][age] = _int(row[col["Totale"]])
    return out


def problems(comuni: dict[str, dict]) -> list[str]:
    """Internal-consistency failures: total != sum of ages, male + female != total (only where all values exist)."""
    bad = []
    for code, e in comuni.items():
        if e["total"] is not None and None not in e["ages"] and sum(e["ages"]) != e["total"]:
            bad.append(f"{code}: total {e['total']} != somma età {sum(e['ages'])}")
        if None not in (e["total"], e["male"], e["female"]) and e["male"] + e["female"] != e["total"]:
            bad.append(f"{code}: maschi {e['male']} + femmine {e['female']} != totale {e['total']}")
    return bad


def sum_known(values) -> int | None:
    vals = [v for v in values if v is not None]
    return sum(vals) if vals else None


def match_2025(codes, reference: set[str]) -> dict:
    codes = set(codes)
    only_here = sorted(codes - reference)
    missing = sorted(reference - codes)
    return {
        "codes": len(codes),
        "match_2025": len(codes & reference),
        "not_in_2025": len(only_here),
        "not_in_2025_examples": only_here[:10],
        "missing_vs_2025": len(missing),
        "missing_vs_2025_examples": missing[:10],
    }


class IstatPopolazione(Source):
    info = SourceInfo(
        id="istat_popolazione",
        title="Popolazione residente per età, sesso e stato civile al 1° gennaio, per comune (POSAS)",
        publisher="ISTAT, Istituto nazionale di statistica (demo.istat.it)",
        homepage="https://demo.istat.it/app/?i=POS&l=it",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat",
        description="Popolazione residente per comune al 1° gennaio: totale, maschi e femmine, per età singola (0-99 e "
        "100 e più, i due sessi insieme). In più la serie dei totali comunali al 1° gennaio di ogni anno dal 2021 "
        "al 2025. I codici sono quelli pubblicati da ISTAT in ciascun anno: nessuna ricodifica.",
        used_for=["Popolazione di ogni comune e quindi degli esagoni", "Età mediana e classi d'età",
                  "Crescita demografica dal 2021"],
    )

    def fetch(self, force=False):
        for y in YEARS:
            self.download(URL.format(year=y), zip_file(y), force=force, expect_binary=True)

    def _read(self, year: int) -> dict[str, dict]:
        with zipfile.ZipFile(self.raw_dir / zip_file(year)) as z:
            names = [n for n in z.namelist() if n.lower().endswith(".csv")]
            if len(names) != 1:
                raise ValueError(f"{zip_file(year)}: expected one CSV, found {z.namelist()}")
            return parse_csv(z.read(names[0]).decode("utf-8-sig"))

    def process(self):
        interim = json.loads((INTERIM / "istat_confini.json").read_text())
        reference = {c["geoid"] for c in interim["data"]["counties"]}
        per_year = {y: {c: e for c, e in self._read(y).items() if is_municipality(c)} for y in YEARS}
        for y, comuni in per_year.items():
            bad = problems(comuni)
            if bad:
                raise ValueError(f"POSAS {y}: {len(bad)} controlli falliti, per esempio {bad[:5]}")

        series = {str(y): {c: e["total"] for c, e in per_year[y].items()} for y in YEARS}
        comuni = per_year[AGE_YEAR]
        italia = {
            "total": sum_known(e["total"] for e in comuni.values()),
            "male": sum_known(e["male"] for e in comuni.values()),
            "female": sum_known(e["female"] for e in comuni.values()),
            "ages": [sum_known(e["ages"][i] for e in comuni.values()) for i in range(NAGES)],
            "series": {y: sum_known(s.values()) for y, s in series.items()},
        }
        coverage = {"reference": "comuni al 1° gennaio 2025 (istat_confini)", "reference_codes": len(reference),
                    "comuni_year": match_2025(comuni, reference),
                    "series": {y: match_2025(s, reference) for y, s in series.items()},
                    "null_total": {y: sum(v is None for v in s.values()) for y, s in series.items()},
                    "null_male_female": sum(e["male"] is None or e["female"] is None for e in comuni.values()),
                    "comuni_with_null_age": sum(None in e["ages"] for e in comuni.values())}
        return {
            "vintage": f"ISTAT POSAS, popolazione residente al 1° gennaio {AGE_YEAR}; serie {YEARS[0]}-{YEARS[-1]}",
            "_files": [zip_file(y) for y in YEARS],
            "date": f"{AGE_YEAR}-01-01",
            "year": AGE_YEAR,
            "comuni": comuni,
            "series": series,
            "italia": italia,
            "coverage": coverage,
        }
