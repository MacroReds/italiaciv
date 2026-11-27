"""Cargo (tonnes) and passengers per Italian port from ISTAT "Trasporto marittimo"."""

from __future__ import annotations

import re

from ..core.source import Source, SourceInfo
from ._istat_sdmx import CSV_HEADERS, codelist_url, data_url, num, read_codelist, read_rows

CARGO_FLOW = "121_393_DF_DCSC_TRAMAR_3"   # goods by port, cargo type and NST 2007
PAX_FLOW = "121_393_DF_DCSC_TRAMAR_2"     # passengers by port
# FREQ.REF_AREA.DATA_TYPE.NAVIGATION_TRTYPE.PORT_EMB_DISEMB.TYPE_OF_CARGO.NSTR.NST2007.COUNTRY.MAR_LOADING.MAR_UNLOADING
CARGO_KEY = "A.IT.GH+GHL+GHU.ALL..ALL.ALL.ALL.WORLD.IT.IT"
PAX_KEY = "A.IT.PAX+PDI+PEM.ALL..ALL.ALL.ALL.WORLD.IT.IT"
CARGO_FILE, PAX_FILE, CODELIST_FILE = "tramar_3_merci.csv", "tramar_2_passeggeri.csv", "CL_PORTI.xml"
# Codelist units (CL_TIPO_DATO7): thousands of tonnes / thousands of passengers.
MULT = 1000
CARGO = {"GH": "cargo_t", "GHL": "loaded_t", "GHU": "unloaded_t"}
PAX = {"PAX": "passengers", "PEM": "embarked", "PDI": "disembarked"}
LOCODE = re.compile(r"IT[A-Z]{3}")
TOTAL = "ALL"


def _is_port(code: str) -> bool:
    """A real port has a UN/LOCODE-shaped code (IT + 3 letters). ISTAT's pseudo-codes for island groups
    (IT001..IT004), 'other ports' (IT888*), platforms (IT88P/Q/M) and the total ('ALL') are not ports."""
    return bool(LOCODE.fullmatch(code)) and not code.startswith(("IT888", "IT88"))


def _series(rows, measures: dict[str, str], extra: dict) -> tuple[int, dict[str, dict], dict | None]:
    """Latest year with a national total → ({port code → {measure: value × 1000 or None}}, total)."""
    sel = [r for r in rows if r["DATA_TYPE"] in measures and r["FREQ"] == "A"
           and all(r[k] == v for k, v in extra.items())]
    first = next(iter(measures))
    years = {int(r["TIME_PERIOD"]) for r in sel
             if r["PORT_EMB_DISEMB"] == TOTAL and r["DATA_TYPE"] == first and num(r["OBS_VALUE"]) is not None}
    if not years:
        raise ValueError("no national total in the ISTAT maritime file")
    year = max(years)
    table: dict[str, dict] = {}
    for r in sel:
        if int(r["TIME_PERIOD"]) != year:
            continue
        v = num(r["OBS_VALUE"])
        rec = table.setdefault(r["PORT_EMB_DISEMB"], {m: None for m in measures.values()})
        rec[measures[r["DATA_TYPE"]]] = None if v is None else v * MULT
    return year, table, table.pop(TOTAL, None)


def parse(cargo_rows, pax_rows, names: dict[str, str]) -> dict:
    """Join the cargo and passenger tables by ISTAT port code (a UN/LOCODE for real ports)."""
    cy, cargo, ctot = _series(cargo_rows, CARGO, {"NAVIGATION_TRTYPE": "ALL", "TYPE_OF_CARGO": "ALL",
                                                  "GOODS_TRANSPORT_NST_2007": "ALL", "COUNTRY_PREV_NEXT": "WORLD"})
    py, pax, ptot = _series(pax_rows, PAX, {"NAVIGATION_TRTYPE": "ALL", "COUNTRY_PREV_NEXT": "WORLD"})
    unknown = sorted((set(cargo) | set(pax)) - set(names))
    if unknown:
        raise ValueError(f"port codes not in CL_PORTI: {unknown}")
    ports, aggregates = [], []
    for code in sorted(set(cargo) | set(pax)):
        rec = {"code": code, "name": names[code],
               **{k: None for k in (*CARGO.values(), *PAX.values())},
               **cargo.get(code, {}), **pax.get(code, {})}
        (ports if _is_port(code) else aggregates).append(rec)
    key = lambda p: (p["cargo_t"] is None, -(p["cargo_t"] or 0))
    ports.sort(key=key)
    aggregates.sort(key=key)
    return {"cargo_year": cy, "passengers_year": py, "ports": ports, "aggregates": aggregates,
            "total": {"cargo": ctot, "passengers": ptot}}


class IstatPorti(Source):
    info = SourceInfo(
        id="istat_porti",
        title="Trasporto marittimo: merci e passeggeri per porto",
        publisher="ISTAT, Istituto nazionale di statistica",
        homepage="https://esploradati.istat.it/databrowser/#/it/dw/categories/IT1,Z0810TRA,1.0/DCSC_TRAMAR",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat",
        description="Merci movimentate (imbarcate e sbarcate, tonnellate) e passeggeri (imbarcati e sbarcati) per porto, "
        "ultimo anno con totale nazionale. ISTAT identifica il porto con un codice di tipo UN/LOCODE (ITxxx) nella "
        "codelist CL_PORTI; i valori sono pubblicati in migliaia e qui riportati in unità (precisione: migliaia). "
        "Le voci aggregate (Altri porti, gruppi di isole, piattaforme) sono tenute a parte, senza posizione.",
        used_for=["Porti sulla mappa (simboli ordinati per traffico)"],
    )

    def fetch(self, force=False):
        self.download(data_url(CARGO_FLOW, CARGO_KEY), CARGO_FILE, force=force, headers=CSV_HEADERS)
        self.download(data_url(PAX_FLOW, PAX_KEY), PAX_FILE, force=force, headers=CSV_HEADERS)
        self.download(codelist_url("CL_PORTI"), CODELIST_FILE, force=force)

    def process(self):
        out = parse(read_rows(self.raw_dir / CARGO_FILE), read_rows(self.raw_dir / PAX_FILE),
                    read_codelist(self.raw_dir / CODELIST_FILE))
        c = sum(1 for p in out["ports"] if p["cargo_t"] is not None)
        n = sum(1 for p in out["ports"] if p["passengers"] is not None)
        print(f"    {len(out['ports'])} ports ({c} with cargo {out['cargo_year']}, {n} with passengers "
              f"{out['passengers_year']}), {len(out['aggregates'])} aggregate rows")
        return {"vintage": f"ISTAT, trasporto marittimo, merci {out['cargo_year']}, passeggeri {out['passengers_year']}",
                "_files": [CARGO_FILE, PAX_FILE, CODELIST_FILE],
                "units": {"cargo_t": "tonnellate (migliaia × 1000)", "passengers": "passeggeri (migliaia × 1000)"},
                **out}
