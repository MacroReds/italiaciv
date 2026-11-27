"""Local units and employees of businesses by municipality and economic activity, ISTAT ASIA register 2024.

Dataflow ``183_1163_DF_DICA_ASIAULP_TERRIFDATA_7`` of IstatData (SDMX REST, no key). One request, filtered to
``A..LUEMPDAA+LU..TOTAL`` (annual, every municipality, the two measures below, all size classes together),
reference year 2024.

Measures kept:

* ``LUEMPDAA``: average annual employees ("addetti medi annui") of the local units, a decimal number
  (employees and self-employed together; part-year work counts pro rata).
* ``LU``: number of local units (unità locali, i.e. sites of a business), an integer.

Activity codes kept (NACE Rev. 2 / Ateco 2007), as ISTAT publishes them: ``0010`` (total of the register), the
letter sections ``B``..``S`` and the two-digit divisions (``10``, ``47``, ...). ASIA does not cover section A
(agriculture) nor public administration (section O), so those never appear.

Shape of ``data/interim/istat_asia.json``::

    {
      "vintage": "...", "_files": [...], "year": 2024,
      "unit": {"addetti": "addetti medi annui (numero, decimali)", "unita_locali": "numero di unità locali"},
      "activity_codes": ["0010", "B", "C", ..., "10", "11", ...],     # every code, same for every municipality
      "counties": {
        "<PRO_COM_T, 6 digits>": {
          "addetti":      {"<activity code>": float | null, ...},
          "unita_locali": {"<activity code>": int | null, ...}
        }, ...
      },
      "coverage": {...}   # how the codes compare with the 7,896 municipalities of 1 January 2025
    }

``null`` means the register publishes no value for that municipality and activity (no row, or a row with an
empty value, e.g. suppressed for statistical secrecy). It never means zero. Codes are published exactly as ISTAT
gives them (the 2024 register is on the 1 January 2025 municipalities, so they should all match; ``coverage``
verifies it).
"""

from __future__ import annotations

import csv
import io
import json

from ..core.paths import INTERIM
from ..core.source import Source, SourceInfo

DATAFLOW = "183_1163_DF_DICA_ASIAULP_TERRIFDATA_7"
YEAR = 2024
URL = (
    f"https://esploradati.istat.it/SDMXWS/rest/data/IT1,{DATAFLOW},1.0/A..LUEMPDAA+LU..TOTAL"
    f"?startPeriod={YEAR}&endPeriod={YEAR}"
)
FILE = f"asia_ul_addetti_{YEAR}.csv"
HEADERS = {"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}
MEASURES = {"LUEMPDAA": "addetti", "LU": "unita_locali"}


def keep_activity(code: str) -> bool:
    """Total, a letter section B..S, or a two-digit division."""
    return code == "0010" or (len(code) == 1 and "B" <= code <= "S") or (len(code) == 2 and code.isdigit())


def activity_sort_key(code: str):
    """Total first, then letters, then divisions."""
    return (0, code) if code == "0010" else (1, code) if code.isalpha() else (2, code)


def is_municipality(area: str) -> bool:
    """A municipality code is exactly six digits; REF_AREA also carries aggregates (IT, IT108, INH_GE250001, ...)."""
    return len(area) == 6 and area.isdigit()


def parse(text: str) -> dict[str, dict[str, dict[str, float | None]]]:
    """SDMX-CSV text → {geoid: {"addetti": {code: value}, "unita_locali": {code: value}}} (only rows present)."""
    out: dict[str, dict[str, dict[str, float | None]]] = {}
    for row in csv.DictReader(io.StringIO(text)):
        if not is_municipality(row["REF_AREA"]):  # skip province, region and size-band aggregates
            continue
        measure = MEASURES.get(row["DATA_TYPE"])
        code = row["ECON_ACTIVITY_NACE_2007"]
        if measure is None or row["PERS_EMPL_SIZE_CLASS"] != "TOTAL" or not keep_activity(code):
            continue
        if row["TIME_PERIOD"] != str(YEAR):
            continue
        raw = row["OBS_VALUE"].strip()
        value: float | None
        if raw == "":
            value = None
        else:
            value = round(float(raw), 2) if measure == "addetti" else int(float(raw))
        out.setdefault(row["REF_AREA"], {"addetti": {}, "unita_locali": {}})[measure][code] = value
    return out


def code_match(codes, reference) -> dict:
    """How many published codes are in the 2025 reference list, and which are not / missing."""
    codes, reference = set(codes), set(reference)
    extra, missing = sorted(codes - reference), sorted(reference - codes)
    return {
        "codes_in_source": len(codes), "match_2025": len(codes & reference), "not_in_2025": len(extra),
        "not_in_2025_examples": extra[:10], "2025_not_in_source": len(missing),
        "2025_not_in_source_examples": missing[:10],
    }


class IstatAsia(Source):
    info = SourceInfo(
        id="istat_asia",
        title="Registro statistico delle imprese attive (ASIA): unità locali e addetti per comune e attività, 2024",
        publisher="ISTAT, Istituto nazionale di statistica",
        homepage="https://www.istat.it/statistiche-per-temi/",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat",
        description="Addetti medi annui e numero di unità locali delle imprese per comune, nel 2024, per sezione e "
        "divisione Ateco 2007. Non copre agricoltura (sezione A) né pubblica amministrazione. Dà il peso "
        "dell'industria e dei servizi privati di ogni comune.",
        used_for=["Occupazione per settore", "Peso delle imprese di ogni comune"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force, headers=HEADERS)

    def process(self):
        data = parse((self.raw_dir / FILE).read_text(encoding="utf-8"))
        if not data:
            raise ValueError("no ASIA rows parsed")
        codes = sorted({c for d in data.values() for m in d.values() for c in m}, key=activity_sort_key)
        counties = {}
        for geoid in sorted(data):
            counties[geoid] = {
                m: {c: data[geoid][m].get(c) for c in codes} for m in ("addetti", "unita_locali")
            }
        ref = json.loads((INTERIM / "istat_confini.json").read_text())["data"]["counties"]
        coverage = code_match(counties, [c["geoid"] for c in ref])
        coverage["null_addetti_total"] = sum(1 for c in counties.values() if c["addetti"]["0010"] is None)
        coverage["national_addetti_total"] = round(sum(c["addetti"]["0010"] or 0 for c in counties.values()), 2)
        coverage["national_unita_locali_total"] = sum(c["unita_locali"]["0010"] or 0 for c in counties.values())
        return {
            "vintage": f"ISTAT ASIA, unità locali, anno {YEAR}",
            "_files": [FILE],
            "year": YEAR,
            "unit": {"addetti": "addetti medi annui (numero, decimali)", "unita_locali": "numero di unità locali"},
            "activity_codes": codes,
            "counties": counties,
            "coverage": coverage,
        }
