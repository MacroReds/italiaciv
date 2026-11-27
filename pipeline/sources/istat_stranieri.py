"""Foreign residents by municipality on 1 January 2025, from ISTAT's STRASA bulk files (demo.istat.it).

Source files: https://demo.istat.it/data/strasa/STRASA_2025_it_<Comuni|Province|Regioni>.zip, one CSV inside each zip
("Popolazione straniera residente al 1° gennaio 2025 per età e sesso"): UTF-8 with BOM, separator ";", a title line,
the header ("Codice comune";"Comune";"Età";"Maschi";"Femmine"; "Codice provincia" / "Codice regione" in the other two),
then one row per unit and single year of age 0..100 (100 = "100 and over"), plus age 999 = unit total. Cells with no
foreign residents are written as 0 by ISTAT: they are published zeros, not gaps. Only the Comuni file is used for the
data; Province and Regioni are used to check it.

Interim: data/interim/istat_stranieri.json

    {
      "vintage": "...",
      "date": "2025-01-01",
      "comuni": {                    # PRO_COM_T as published, in file order, not remapped
        "001001": {"total": int | null, "male": int | null, "female": int | null}, ...
      },
      "italia": {"total": int, "male": int, "female": int},   # sum over the municipalities in the file
      "coverage": {"in_file": int, "match_2025_boundaries": int, "missing_from_file": [codes], "not_in_boundaries": [codes]},
      "reconciliation": {...}        # the same total from the Province and Regioni files, and the match count
    }

Unit: persons (foreign citizens resident in the municipality on 1 January 2025: citizens of a country other than Italy,
stateless included, registered in the population register). ``total`` is the age-999 row; ``male`` / ``female`` are
its two columns. null = the cell is empty in the file (none are, at present); never 0 or an estimate. Codes are NOT
remapped. The total share of the population is the builder's job (it divides by istat_popolazione, same date).
``process`` raises if a municipality's total differs from the sum of its single ages, if a code repeats, or if the
municipal sum differs from the Province or Regioni file.
"""

from __future__ import annotations

import csv
import io
import json
import re
import zipfile

from ..core.paths import INTERIM
from ..core.source import Source, SourceInfo

YEAR = 2025
TOTAL_AGE = "999"
URL = "https://demo.istat.it/data/strasa/STRASA_{year}_it_{unit}.zip"
UNITS = ["Comuni", "Province", "Regioni"]


def zip_file(unit: str) -> str:
    return f"STRASA_{YEAR}_it_{unit}.zip"


def read_units(zf_bytes: bytes) -> tuple[str, dict[str, dict]]:
    """STRASA zip → (title line, {code: {"name", "ages": {age: (male, female)}}}); empty cell = None."""
    with zipfile.ZipFile(io.BytesIO(zf_bytes)) as z:
        names = [n for n in z.namelist() if n.lower().endswith(".csv")]
        if len(names) != 1:
            raise ValueError(f"expected one CSV in the zip, found {names}")
        text = z.read(names[0]).decode("utf-8-sig")
    rows = csv.reader(io.StringIO(text), delimiter=";")
    title = next(rows)[0]
    header = next(rows)
    if header[2:] != ["Età", "Maschi", "Femmine"]:
        raise ValueError(f"unexpected header {header}")
    units: dict[str, dict] = {}
    for r in rows:
        if not r:
            continue
        code, name, age, male, female = r[0], r[1], r[2], r[3], r[4]
        u = units.setdefault(code, {"name": name, "ages": {}})
        if age in u["ages"]:
            raise ValueError(f"{code}: age {age} appears twice")
        u["ages"][age] = (int(male) if male.strip() else None, int(female) if female.strip() else None)
    return title, units


def totals(units: dict[str, dict]) -> dict[str, dict]:
    """Per unit: male / female / both from the age-999 row; checks that it equals the sum of ages 0..100."""
    out = {}
    for code, u in units.items():
        m, f = u["ages"].get(TOTAL_AGE, (None, None))
        singles = [v for a, v in u["ages"].items() if a != TOTAL_AGE]
        if m is not None and f is not None and all(x is not None for s in singles for x in s):
            if (sum(s[0] for s in singles), sum(s[1] for s in singles)) != (m, f):
                raise ValueError(f"{code}: total {(m, f)} differs from the sum of single ages")
        out[code] = {"male": m, "female": f, "foreign": m + f if m is not None and f is not None else None}
    return out


def year_of(title: str) -> int:
    m = re.search(r"1° gennaio (\d{4})", title)
    if not m:
        raise ValueError(f"no reference date in title {title!r}")
    return int(m.group(1))


class IstatStranieri(Source):
    info = SourceInfo(
        id="istat_stranieri",
        title="Popolazione straniera residente al 1° gennaio 2025 per età e sesso (comuni, province, regioni)",
        publisher="ISTAT, Istituto nazionale di statistica (Demo - Demografia in cifre, rilevazione STRASA)",
        homepage="https://demo.istat.it/app/?i=STR&l=it",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat",
        description="Cittadini stranieri iscritti in anagrafe al 1° gennaio 2025, per comune, età e sesso. Si usa il "
        "totale comunale (maschi + femmine) per la lente «residenti stranieri»; i file di province e regioni servono "
        "solo a verificare che i comuni sommino al totale pubblicato.",
        used_for=["Lente «residenti stranieri» (quota sulla popolazione residente)"],
    )

    def fetch(self, force=False):
        for unit in UNITS:
            self.download(URL.format(year=YEAR, unit=unit), zip_file(unit), force=force, expect_binary=True)

    def process(self):
        files = {unit: zip_file(unit) for unit in UNITS}
        parsed = {}
        for unit, name in files.items():
            title, units = read_units((self.raw_dir / name).read_bytes())
            if year_of(title) != YEAR:
                raise ValueError(f"{name}: reference year {year_of(title)}, expected {YEAR}")
            parsed[unit] = totals(units)

        com = parsed["Comuni"]
        comuni = {code: {"total": t["foreign"], "male": t["male"], "female": t["female"]} for code, t in com.items()}
        ref = {c["geoid"] for c in json.loads((INTERIM / "istat_confini.json").read_text())["data"]["counties"]}
        coverage = {
            "in_file": len(comuni),
            "match_2025_boundaries": len(ref & set(comuni)),
            "missing_from_file": sorted(ref - set(comuni)),  # reported, never filled with 0
            "not_in_boundaries": sorted(set(comuni) - ref),
        }

        def total(t: dict[str, dict]) -> int:
            return sum(v["foreign"] for v in t.values() if v["foreign"] is not None)

        italia = {k: sum(c[k] for c in comuni.values() if c[k] is not None) for k in ("total", "male", "female")}
        reconciliation = {
            "comuni_units": len(com),
            "province_units": len(parsed["Province"]),
            "regioni_units": len(parsed["Regioni"]),
            "total_comuni": total(com),
            "total_province": total(parsed["Province"]),
            "total_regioni": total(parsed["Regioni"]),
        }
        if not (reconciliation["total_comuni"] == reconciliation["total_province"] == reconciliation["total_regioni"]):
            raise ValueError(f"municipal sum differs from the province / region files: {reconciliation}")
        return {
            "vintage": f"ISTAT, popolazione straniera residente al 1° gennaio {YEAR} (STRASA)",
            "_files": list(files.values()),
            "date": f"{YEAR}-01-01",
            "comuni": comuni,
            "italia": italia,
            "coverage": coverage,
            "reconciliation": reconciliation,
        }
