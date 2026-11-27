"""Employed residents by municipality and branch of activity, ISTAT permanent population census, 2021.

Dataflow ``DF_DCSS_EMPLP_2_COM`` of IstatData (SDMX REST, no key). Request ``A..EMPLP.T...``: annual, every
municipality, indicator ``EMPLP`` (employed persons, counted where they LIVE, not where they work), both sexes
(GENDER ``T``), reference year 2021. The module keeps AGE_CLASS ``Y_GE15`` (15 and over) and EMPLOYMENT_STATUS
``99`` (all), the only combination published for the totals.

Branch codes (BRANCH_ECON_ACT), as ISTAT publishes them:

* ``0010`` total employed
* ``A``    agriculture, forestry and fishing
* ``0011`` industry in the broad sense (Ateco B-F: mining, manufacturing, energy, water, construction)
* ``0026`` trade, accommodation and food service (G + I)
* ``0091`` transport/storage and information/communication (H + J)
* ``0092`` finance, real estate, professional and support services (K-N)
* ``0093`` public administration, education, health, other services (O-U)

Shape of ``data/interim/istat_occupati_2021.json``::

    {
      "vintage": "...", "_files": [...], "year": 2021,
      "unit": "occupati residenti di 15 anni e più (persone)",
      "branches": {"0010": "...", ...},
      "counties": {"<municipality code, 6 digits>": {"0010": int | null, "A": int | null, "0011": ..., ...}},
      "coverage": {...}
    }

``null`` means no value is published for that municipality and branch (no row, or an empty value); it is never
zero. Codes are the 2021 municipalities (about 7,904), published as ISTAT gives them and NOT remapped to the
1 January 2025 set: ``coverage`` reports how many match the 7,896 of 2025 and which do not (mergers).
"""

from __future__ import annotations

import csv
import io
import json

from ..core.paths import INTERIM
from ..core.source import Source, SourceInfo

DATAFLOW = "DF_DCSS_EMPLP_2_COM"
YEAR = 2021
URL = f"https://esploradati.istat.it/SDMXWS/rest/data/IT1,{DATAFLOW},1.0/A..EMPLP.T...?startPeriod={YEAR}&endPeriod={YEAR}"
FILE = f"censimento_occupati_residenti_{YEAR}.csv"
HEADERS = {"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}
AGE, STATUS = "Y_GE15", "99"
BRANCHES = {
    "0010": "totale occupati",
    "A": "agricoltura, silvicoltura e pesca",
    "0011": "industria in senso stretto e costruzioni (Ateco B-F)",
    "0026": "commercio, alloggio e ristorazione (G+I)",
    "0091": "trasporti, magazzinaggio, informazione e comunicazione (H+J)",
    "0092": "attività finanziarie, immobiliari, professionali e servizi alle imprese (K-N)",
    "0093": "pubblica amministrazione, istruzione, sanità e altri servizi (O-U)",
}


def is_municipality(area: str) -> bool:
    """A municipality code is exactly six digits; REF_AREA also carries aggregates (IT, IT108, INH_GE250001, ...)."""
    return len(area) == 6 and area.isdigit()


def parse(text: str, keep=None) -> dict[str, dict[str, int | None]]:
    """SDMX-CSV text → {municipality code: {branch code: persons}} for the branches in BRANCHES."""
    out: dict[str, dict[str, int | None]] = {}
    for row in csv.DictReader(io.StringIO(text)):
        if not (keep or is_municipality)(row["REF_AREA"]):  # default: municipalities only
            continue
        code = row["BRANCH_ECON_ACT"]
        if (row["INDICATOR"] != "EMPLP" or row["GENDER"] != "T" or row["AGE_CLASS"] != AGE
                or row["EMPLOYMENT_STATUS"] != STATUS or code not in BRANCHES or row["TIME_PERIOD"] != str(YEAR)):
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


class IstatOccupati2021(Source):
    info = SourceInfo(
        id="istat_occupati_2021",
        title="Censimento permanente della popolazione 2021: occupati residenti per comune e settore",
        publisher="ISTAT, Istituto nazionale di statistica",
        homepage="https://www.istat.it/statistiche-per-temi/",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat",
        description="Occupati di 15 anni e più per comune di residenza e ramo di attività economica, 2021 "
        "(totale, agricoltura, industria, commercio e ristorazione, trasporti e comunicazione, servizi alle imprese, "
        "pubblica amministrazione e servizi). Copre anche agricoltura e pubblica amministrazione, che il registro "
        "ASIA non conta; conta le persone dove abitano, non dove lavorano.",
        used_for=["Occupazione per settore (agricoltura, PA)", "Confronto con gli addetti delle imprese"],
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
            raise ValueError("no census rows parsed")
        counties = {g: {b: data[g].get(b) for b in BRANCHES} for g in sorted(data)}
        ref = json.loads((INTERIM / "istat_confini.json").read_text())["data"]["counties"]
        coverage = code_match(counties, [c["geoid"] for c in ref])
        coverage["null_total"] = sum(1 for c in counties.values() if c["0010"] is None)
        coverage["national_total"] = sum(c["0010"] or 0 for c in counties.values())
        return {
            "vintage": f"ISTAT, Censimento permanente della popolazione {YEAR}, occupati residenti",
            "_files": [FILE],
            "year": YEAR,
            "unit": "occupati residenti di 15 anni e più (persone)",
            "branches": BRANCHES,
            "counties": counties,
            "coverage": coverage,
            "aggregates": {a: aggregates[a] for a in sorted(aggregates)},
        }
