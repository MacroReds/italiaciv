"""Passengers, cargo and movements per Italian airport from ISTAT "Trasporto aereo" (annual, by airport)."""

from __future__ import annotations

from ..core.source import Source
from ..core.source import SourceInfo
from ._istat_sdmx import CSV_HEADERS, codelist_url, data_url, num, read_codelist, read_rows

FLOW = "121_331_DF_DCSC_INDTRAEREO_1"
# FREQ.REF_AREA.DATA_TYPE.ARRIVING_DEPARTING.AIRPORTS.AIR_SERVICE_TYPE.NATION_VECTOR.COUNTRY_PREV_NEXT
KEY = "A.IT..ALL..ALL.."
DATA_FILE = "indtraereo_1.csv"
CODELIST_FILE = "CL_AEROPORTI.xml"
# DATA_TYPE codes of CL_TIPO_DATO7 (units checked in the codelist): passengers carried, goods+mail in tonnes,
# commercial movements, direct-transit passengers.
MEASURES = {"PASS": "passengers", "T": "cargo_t", "FLIGHT": "flights", "PATR": "transit_passengers"}
TOTAL = "TOTAL"


def parse(rows: list[dict], names: dict[str, str]) -> dict:
    """Latest year with national totals → one record per airport (IATA code, as ISTAT's CL_AEROPORTI uses)."""
    sel = [r for r in rows if r["DATA_TYPE"] in MEASURES and r["ARRIVING_DEPARTING"] == "ALL"
           and r["AIR_SERVICE_TYPE"] == "ALL" and r["NATION_VECTOR"] == "WORLD" and r["COUNTRY_PREV_NEXT"] == "WORLD"
           and r["FREQ"] == "A"]
    years = {int(r["TIME_PERIOD"]) for r in sel if r["AIRPORTS"] == TOTAL and r["DATA_TYPE"] == "PASS"
             and num(r["OBS_VALUE"]) is not None}
    if not years:
        raise ValueError("no national passenger total in the ISTAT air transport file")
    year = max(years)
    table: dict[str, dict] = {}
    for r in sel:
        if int(r["TIME_PERIOD"]) != year:
            continue
        rec = table.setdefault(r["AIRPORTS"], {m: None for m in MEASURES.values()})
        rec[MEASURES[r["DATA_TYPE"]]] = num(r["OBS_VALUE"])
    total = table.pop(TOTAL, None)
    airports = []
    for code in sorted(names):
        if code == TOTAL:
            continue
        rec = table.get(code, {m: None for m in MEASURES.values()})
        airports.append({"iata": code, "name": names[code], **rec, "year": year})
    unknown = sorted(set(table) - set(names))
    if unknown:
        raise ValueError(f"airport codes not in CL_AEROPORTI: {unknown}")
    airports.sort(key=lambda a: (a["passengers"] is None, -(a["passengers"] or 0)))
    return {"year": year, "airports": airports, "total": total}


class IstatAeroporti(Source):
    info = SourceInfo(
        id="istat_aeroporti",
        title="Trasporto aereo: passeggeri, merci e movimenti per aeroporto",
        publisher="ISTAT, Istituto nazionale di statistica",
        homepage="https://esploradati.istat.it/databrowser/#/it/dw/categories/IT1,Z0810TRA,1.0/DCSC_INDTRAEREO",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat",
        description="Per ciascuno dei 45 aeroporti della codelist ISTAT (chiave: codice IATA): passeggeri trasportati, "
        "merce e posta in tonnellate, movimenti commerciali e passeggeri in transito diretto, ultimo anno con totale "
        "nazionale. Un aeroporto senza dato nell'anno ha valori null.",
        used_for=["Aeroporti sulla mappa (simboli ordinati per traffico)"],
    )

    def fetch(self, force=False):
        self.download(data_url(FLOW, KEY), DATA_FILE, force=force, headers=CSV_HEADERS)
        self.download(codelist_url("CL_AEROPORTI"), CODELIST_FILE, force=force)

    def process(self):
        out = parse(read_rows(self.raw_dir / DATA_FILE), read_codelist(self.raw_dir / CODELIST_FILE))
        have = sum(1 for a in out["airports"] if a["passengers"] is not None)
        print(f"    {len(out['airports'])} airports in the codelist, {have} with passengers in {out['year']}")
        return {"vintage": f"ISTAT, trasporto aereo, dato annuale {out['year']}",
                "_files": [DATA_FILE, CODELIST_FILE], "units": {
                    "passengers": "passeggeri", "cargo_t": "tonnellate di merce e posta",
                    "flights": "movimenti commerciali", "transit_passengers": "passeggeri in transito diretto"},
                **out}
