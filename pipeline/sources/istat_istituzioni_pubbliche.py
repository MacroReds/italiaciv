"""Staff of public institutions by municipality and activity, ISTAT register of public institutions, 2020.

Dataflow ``741_1099_DF_DICA_IPSTRULCOM_7`` of IstatData (SDMX REST, no key), latest year 2020. Measure
``LUAPISTF`` / PROF_STAT_DETAILED ``33``: staff actually in service ("personale effettivo in servizio") of the
local units of public institutions, counted in the municipality where the local unit (the SITE) is, not where
the person lives. All other dimensions are at their total values: LEGAL_FORM ``TOT`` (every legal form together;
codes such as ``X1510_1520_16_17_18_23`` are different aggregates and are never used), REAL_ESTATES_RIGHT_USE
``ALL``, SIZE_LOCAL_UNIT_CLASS ``TOT``, HUMAN_RESOURCE_CLASS ``N1_GE``, HUMAN_RESOURCE_SEX ``9`` (both sexes).

Activity codes kept (Ateco 2007): ``0010`` total, section ``R`` (arts, sport, entertainment), groups ``90``
(creative, arts and entertainment), ``91`` (libraries, archives, museums, cultural), ``93`` (sport, amusement and
recreation), section ``P`` (education), section ``Q`` (health and social work). Section ``R`` for Rome
(058091) is 5788 people.

Shape of ``data/interim/istat_istituzioni_pubbliche.json``::

    {
      "vintage": "...", "_files": [...], "year": 2020,
      "unit": "personale effettivo in servizio delle istituzioni pubbliche, per sede dell'unità locale (persone)",
      "activities": {"0010": "...", "R": "...", ...},
      "counties": {"<municipality code, 6 digits>": {"0010": int | null, "R": int | null, "90": ..., ...}},
      "coverage": {...}
    }

``null`` means the register publishes no value for that municipality and activity (no row, or an empty value).
Absence of a row is NOT read as zero. Codes are published exactly as ISTAT gives them (municipalities at 2020,
not remapped); ``coverage`` reports how many match the 7,896 of 1 January 2025.
"""

from __future__ import annotations

import csv
import io
import json

from ..core.paths import INTERIM
from ..core.source import Source, SourceInfo

DATAFLOW = "741_1099_DF_DICA_IPSTRULCOM_7"
YEAR = 2020
ACTIVITIES = {
    "0010": "totale",
    "R": "attività artistiche, sportive, di intrattenimento e divertimento",
    "90": "attività creative, artistiche e di intrattenimento",
    "91": "biblioteche, archivi, musei e altre attività culturali",
    "93": "attività sportive, di intrattenimento e di divertimento",
    "P": "istruzione",
    "Q": "sanità e assistenza sociale",
}
# FREQ . REF_AREA . DATA_TYPE . ECON_ACTIVITY . LEGAL_FORM . REAL_ESTATES . SIZE . PROF_STAT . HR_CLASS . HR_SEX
URL = (
    f"https://esploradati.istat.it/SDMXWS/rest/data/IT1,{DATAFLOW},1.0/"
    f"A..LUAPISTF.{'+'.join(ACTIVITIES)}.TOT.ALL.TOT.33.N1_GE.9?startPeriod={YEAR}&endPeriod={YEAR}"
)
FILE = f"istituzioni_pubbliche_personale_{YEAR}.csv"
HEADERS = {"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}
FIXED = {
    "DATA_TYPE": "LUAPISTF", "LEGAL_FORM": "TOT", "REAL_ESTATES_RIGHT_USE": "ALL", "SIZE_LOCAL_UNIT_CLASS": "TOT",
    "PROF_STAT_DETAILED": "33", "HUMAN_RESOURCE_CLASS": "N1_GE", "HUMAN_RESOURCE_SEX": "9",
}


def is_municipality(area: str) -> bool:
    """A municipality code is exactly six digits; REF_AREA also carries aggregates (IT, IT108, INH_GE250001, ...)."""
    return len(area) == 6 and area.isdigit()


def parse(text: str, keep=None) -> dict[str, dict[str, int | None]]:
    """SDMX-CSV text → {municipality code: {activity code: staff}}; only rows at all-total dimensions."""
    out: dict[str, dict[str, int | None]] = {}
    for row in csv.DictReader(io.StringIO(text)):
        if not (keep or is_municipality)(row["REF_AREA"]):  # default: municipalities only
            continue
        code = row["ECON_ACTIVITY_NACE_2007"]
        if code not in ACTIVITIES or row["TIME_PERIOD"] != str(YEAR):
            continue
        if any(row[k] != v for k, v in FIXED.items()):
            continue
        raw = row["OBS_VALUE"].strip()
        out.setdefault(row["REF_AREA"], {})[code] = int(float(raw)) if raw else None
    return out


def code_match(codes, reference) -> dict:
    codes, reference = set(codes), set(reference)
    extra, missing = sorted(codes - reference), sorted(reference - codes)
    return {
        "codes_in_source": len(codes), "match_2025": len(codes & reference), "not_in_2025": len(extra),
        "not_in_2025_examples": extra[:10], "2025_not_in_source": len(missing),
        "2025_not_in_source_examples": missing[:10],
    }


class IstatIstituzioniPubbliche(Source):
    info = SourceInfo(
        id="istat_istituzioni_pubbliche",
        title="Registro statistico delle istituzioni pubbliche: personale in servizio per comune e attività, 2020",
        publisher="ISTAT, Istituto nazionale di statistica",
        homepage="https://www.istat.it/statistiche-per-temi/",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat",
        description="Personale effettivo in servizio delle istituzioni pubbliche per comune della sede e gruppo "
        "Ateco, 2020 (totale, cultura, sport, istruzione, sanità). Completa il registro ASIA, che non conta la "
        "pubblica amministrazione. Conta chi lavora nel comune, non chi vi abita.",
        used_for=["Occupazione pubblica per comune", "Cultura, istruzione e sanità pubbliche"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force, headers=HEADERS)

    def process(self):
        text = (self.raw_dir / FILE).read_text(encoding="utf-8")
        data = parse(text)
        # Province (ITTER107, e.g. ITC11), region (ITC1) and national (IT) rows as ISTAT publishes them: they include
        # municipal values ISTAT suppresses, so a province total is complete where a sum of municipalities is not.
        aggregates = parse(text, keep=lambda a: not is_municipality(a))
        if not data:
            raise ValueError("no public-institution rows parsed")
        counties = {g: {a: data[g].get(a) for a in ACTIVITIES} for g in sorted(data)}
        ref = json.loads((INTERIM / "istat_confini.json").read_text())["data"]["counties"]
        coverage = code_match(counties, [c["geoid"] for c in ref])
        coverage["null_total"] = sum(1 for c in counties.values() if c["0010"] is None)
        coverage["national_total"] = sum(c["0010"] or 0 for c in counties.values())
        return {
            "vintage": f"ISTAT, registro delle istituzioni pubbliche, anno {YEAR}",
            "_files": [FILE],
            "year": YEAR,
            "unit": "personale effettivo in servizio delle istituzioni pubbliche, per sede dell'unità locale (persone)",
            "activities": ACTIVITIES,
            "counties": counties,
            "coverage": coverage,
            "aggregates": {a: aggregates[a] for a in sorted(aggregates)},
        }
