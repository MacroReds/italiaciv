"""Resident population by educational attainment, per municipality, from ISTAT's permanent population census.

Dataflow ``DF_DCSS_ISTR_LAV_PEN_2_TV_1`` ("Popolazione residente di 9 anni e più per grado di istruzione ed età -
comuni"), indicator ``RESPOP_AV`` (resident population, absolute values), both sexes, all citizenships, reference
year 2024 (the latest the dataflow carries; it runs 2018-2024).

Interim form (``data/interim/istat_istruzione.json``):

* ``counties``: one record per municipality code the dataflow publishes, in file order, with
    - ``geoid``: PRO_COM_T as published (6 digits, not remapped);
    - ``pop_9plus``: residents aged 9+ (persons) = the ``Y_GE9`` / ``ALL`` cell;
    - ``titles_9plus``: persons aged 9+ by title, the codes of ``TITLES_9PLUS``;
    - ``pop_25plus``: residents aged 25+ (persons) = sum of the age classes 25-49, 50-64, 65+;
    - ``titles_25plus``: persons aged 25+ by title, the codes of ``TITLES_25PLUS`` (sum over the same three age
      classes); the dataflow splits second-level degree and doctorate, and illiterate / literate without
      title, only for the whole 9+ population, not by age;
    - ``tertiary_25plus``: persons aged 25+ with a tertiary title (``BL`` + ``ML_RDD``);
    - ``share_tertiary_25plus``: ``tertiary_25plus / pop_25plus`` (fraction 0-1, 6 decimals).
* ``titles_9plus`` / ``titles_25plus`` / ``age_classes`` give the code → Italian label of every title / age class.
* Null: a cell the file does not carry, carries empty, or flags with an observation status is ``null`` (never 0);
  every aggregate that needs it is ``null`` too. One exception, which is arithmetic and not an estimate: ISTAT
  leaves out of the file the cells that are zero, and each one can be recovered exactly from the totals printed in
  the same file (``ALL`` = the six main titles; ``NED`` = ``IL`` + ``LBNA``; ``ML_RDD`` = ``ML`` + ``RDD``, same
  age class). An absent cell is filled only when its group's printed total leaves a residual of zero (then 0) or
  exactly one cell is absent (then the residual); otherwise it stays ``null``. ``derived_cells`` in the output
  counts the cells filled this way.

The denominator of the "graduates" lens is ``pop_25plus``: the dataflow does give age, so the share is on 25+ and
not on the 9+ population. Values are ISTAT's estimates for the census year; a handful of cells come as floats
within 1e-6 of an integer and are rounded.
"""

from __future__ import annotations

import csv
import io

from ..core.source import Source, SourceInfo

DATAFLOW = "DF_DCSS_ISTR_LAV_PEN_2_TV_1"
YEAR = "2024"
SDMX = "https://esploradati.istat.it/SDMXWS/rest/data"
# FREQ.REF_AREA.INDICATOR.GENDER.AGE_NOCLASS.CITIZENSHIP.EDU_ATTAIN.CUR_ACT_STAT.LOC_DEST.REAS_COMMUTING
KEY = "A..RESPOP_AV.T..TOTAL...."
URL = f"{SDMX}/IT1,{DATAFLOW},1.0/{KEY}?startPeriod={YEAR}&endPeriod={YEAR}"
HEADERS = {"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}
FILE = f"istat_istruzione_{YEAR}_resid_totale.csv"

AGES_25PLUS = ["Y25-49", "Y50-64", "Y_GE65"]
AGE_CLASSES = {
    "Y9-24": "9-24 anni", "Y25-49": "25-49 anni", "Y50-64": "50-64 anni", "Y_GE65": "65 anni e più",
    "Y_GE9": "9 anni e più",
}
# Titles published by age class (ISTAT Italian labels of the codelist CL_TITOLO_STUDIO / the dataflow).
TITLES_25PLUS = {
    "NED": "nessun titolo di studio",
    "PSE": "licenza di scuola elementare",
    "LSE": "licenza di scuola media inferiore o di avviamento professionale",
    "USE_IF": "diploma di istruzione secondaria di II grado o di qualifica professionale (corso di 3-4 anni) compresi IFTS",
    "BL": "diploma di tecnico superiore ITS o titolo di studio terziario di primo livello",
    "ML_RDD": "titolo di studio terziario di secondo livello e dottorato di ricerca",
}
# Published for the whole 9+ population only: the finer split of the same titles.
TITLES_9PLUS = {
    **TITLES_25PLUS,
    "IL": "analfabeti",
    "LBNA": "alfabeti privi di titolo di studio",
    "ML": "titolo di studio terziario di secondo livello",
    "RDD": "dottorato di ricerca/diploma accademico di formazione alla ricerca",
}
TERTIARY = ["BL", "ML_RDD"]


def _value(row: dict) -> int | None:
    """OBS_VALUE as a whole number of persons, or None when empty or flagged by an observation status."""
    raw = (row.get("OBS_VALUE") or "").strip()
    if not raw or (row.get("OBS_STATUS") or "").strip() not in ("", "A", "P"):
        return None
    v = float(raw)
    if abs(v - round(v)) > 1e-6:
        raise ValueError(f"non-integer count {raw!r} for {row.get('REF_AREA')} {row.get('AGE_NOCLASS')} {row.get('EDU_ATTAIN')}")
    return int(round(v))


def _sum(values: list[int | None]) -> int | None:
    return None if any(v is None for v in values) else sum(values)


# (parent, children): the parent's printed value equals the sum of its children, in one age class
GROUPS = [("ALL", list(TITLES_25PLUS)), ("NED", ["IL", "LBNA"]), ("ML_RDD", ["ML", "RDD"])]


def complete(cell: dict[str, int | None], published: set[str] | None = None) -> int:
    """Fill, in place, the cells of one age class that the totals printed in the file determine exactly
    (see the module docstring). `published` limits the cells to the titles the dataflow carries for that age class.
    Returns how many were filled. Raises if a total is smaller than its parts."""
    filled = 0
    for _ in range(2):  # a filled parent (e.g. NED = 0) can settle its children
        for parent, children in GROUPS:
            total = cell.get(parent)
            if total is None:
                continue
            children = [c for c in children if published is None or c in published]
            present = [cell[c] for c in children if cell.get(c) is not None]
            absent = [c for c in children if cell.get(c) is None]
            residual = total - sum(present)
            if residual < 0:
                raise ValueError(f"{parent} {total} is smaller than the sum of its parts {sum(present)}")
            if absent and (residual == 0 or len(absent) == 1):
                for c in absent:
                    cell[c] = residual if len(absent) == 1 else 0
                    filled += 1
    return filled


def parse(text: str) -> tuple[list[dict], int]:
    """SDMX-CSV → (one record per municipality code (6 digits), number of cells derived), see the module docstring."""
    cells: dict[str, dict[tuple[str, str], int | None]] = {}
    order: list[str] = []
    for row in csv.DictReader(io.StringIO(text)):
        area = row["REF_AREA"]
        if not (len(area) == 6 and area.isdigit()):
            continue  # regions, provinces, macro-areas: not municipalities
        if row["TIME_PERIOD"] != YEAR or row["GENDER"] != "T" or row["CITIZENSHIP"] != "TOTAL":
            continue
        if area not in cells:
            cells[area] = {}
            order.append(area)
        cells[area][(row["AGE_NOCLASS"], row["EDU_ATTAIN"])] = _value(row)

    derived = 0
    ages = {a for c in cells.values() for a, _ in c}
    out = []
    for geoid in order:
        c = cells[geoid]
        for age in ages:
            cell = {t: v for (a, t), v in c.items() if a == age}
            if not cell:
                continue
            derived += complete(cell, set(TITLES_9PLUS if age == "Y_GE9" else TITLES_25PLUS))
            c.update({(age, t): v for t, v in cell.items()})
        titles_25 = {t: _sum([c.get((a, t)) for a in AGES_25PLUS]) for t in TITLES_25PLUS}
        pop_25 = _sum([c.get((a, "ALL")) for a in AGES_25PLUS])
        tertiary = _sum([titles_25[t] for t in TERTIARY])
        out.append({
            "geoid": geoid,
            "pop_9plus": c.get(("Y_GE9", "ALL")),
            "titles_9plus": {t: c.get(("Y_GE9", t)) for t in TITLES_9PLUS},
            "pop_25plus": pop_25,
            "titles_25plus": titles_25,
            "tertiary_25plus": tertiary,
            "share_tertiary_25plus": round(tertiary / pop_25, 6) if tertiary is not None and pop_25 else None,
        })
    return out, derived


class IstatIstruzione(Source):
    info = SourceInfo(
        id="istat_istruzione",
        title="Popolazione residente per grado di istruzione ed età, comuni (Censimento permanente, 2024)",
        publisher="ISTAT, Istituto nazionale di statistica (Censimento permanente della popolazione e delle abitazioni)",
        homepage="https://esploradati.istat.it/databrowser/#/it/dw/categories/IT1,POP,1.0/POP_CENSPERM",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat",
        description="Residenti per titolo di studio più elevato e classe di età, per comune, anno 2024, da "
        "I.Stat (dataflow DF_DCSS_ISTR_LAV_PEN_2_TV_1, indicatore RESPOP_AV, sesso totale, cittadinanza totale). "
        "Dà la quota di residenti di 25 anni e più con titolo terziario per la lente «laureati».",
        used_for=["Lente «laureati» (quota di residenti 25+ con titolo terziario)"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force, headers=HEADERS)

    def process(self):
        text = (self.raw_dir / FILE).read_text(encoding="utf-8-sig")
        counties, derived = parse(text)
        if not counties:
            raise ValueError(f"{FILE}: no municipality rows")
        geoids = [c["geoid"] for c in counties]
        if len(set(geoids)) != len(geoids):
            raise ValueError("duplicate municipality codes")
        return {
            "vintage": f"ISTAT, Censimento permanente della popolazione, residenti per titolo di studio, {YEAR}",
            "_files": [FILE],
            "year": int(YEAR),
            "denominator": "pop_25plus (residenti di 25 anni e più: classi 25-49, 50-64, 65+)",
            "age_classes": AGE_CLASSES,
            "titles_25plus": TITLES_25PLUS,
            "titles_9plus": TITLES_9PLUS,
            "tertiary_titles": TERTIARY,
            "derived_cells": derived,
            "counties": counties,
        }
