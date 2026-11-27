"""Valore aggiunto ai prezzi base per provincia e per branca, ISTAT Conti economici territoriali.

Dataflow SDMX ``93_1227_DF_DCCN_TNA1_1`` («Principali aggregati territoriali di Contabilità Nazionale -
Valore aggiunto per branca di attività»): valore aggiunto ai prezzi base (B1G), valutazione ``V`` = prezzi
correnti, dati non corretti, annuali. Si prende l'edizione più recente presente nei dati scaricati.

Forma dell'interim (data/interim/istat_conti_territoriali.json):

    {"year": 2023, "edition": "2025M12", "unit": "euro", "valuation": "V",
     "areas":    {codice_area_ISTAT (es. "ITE43"): {"name": str, "total": euro|None,
                                                    "branches": {branca NACE Rev.2: euro|None}}},   # 107 province / città metropolitane
     "regions":  {codice_area (es. "ITE4"): {stessa forma}},        # livello NUTS 2 dell'ISTAT (21 aree: Bolzano e Trento separate)
     "national": {"code": "IT", "name": "Italia", "total": ..., "branches": {...}},
     "extra_regio": {...},                                           # codice ITZ, valore non attribuibile a un territorio
     "area_to_uts":    {codice_area: [COD_UTS a 3 cifre, ...]},     # province: da codici ufficiali (vedi sotto)
     "area_to_region": {codice_area_regionale: [COD_REG a 2 cifre, ...]},
     "branch_names": {codice: denominazione}, "checks": {...}}

Unità: euro (interi). ISTAT pubblica milioni di euro con una cifra decimale; il moltiplicatore (UNIT_MULT=6)
è letto dagli attributi delle osservazioni, non scritto qui. Le branche sono quelle del file: lettere NACE
(A, B, C, ...), sotto-branche di C e aggregati (BTE, GTI, KTN, OTQ, ...): gli aggregati si sovrappongono alle
branche, quindi NON si sommano tutte; il totale è ``total`` (branca ``_T``). A livello provinciale ISTAT
pubblica 16 voci; le dieci che si sommano al totale sono A, BTE, F, GTI, J, K, L, M_N, OTQ, RTU (C è una parte
di BTE, BTF = BTE + F, GTJ, GTU, KTN, OTU sono aggregati). Verificato su Roma: la somma delle dieci dà il totale.

null = osservazione assente nel file ISTAT per quella area e branca. Mai 0, mai stimato.

I codici area sono quelli della classificazione territoriale ISTAT ITTER107 (non i NUTS 2021/2024: per
esempio Roma è ``ITE43``, Milano ``ITC45``, e il Nord-est è ``ITD``). Il collegamento ai codici dei confini non
passa dai nomi: la codelist ufficiale CL_ITTER107 contiene anche i 7.896 comuni (codice PRO_COM_T) con la
loro area padre; il file «Elenco dei codici e delle denominazioni delle unità territoriali» dà per ogni
comune la sua provincia (COD_UTS) e regione (COD_REG). area_to_uts/area_to_region si costruiscono unendo i due
per codice comune. Il processo fallisce se una delle 107 aree provinciali non risulta una e una sola UTS.
"""

from __future__ import annotations

import csv
import io
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from decimal import Decimal

from ..core.source import Source, SourceInfo

FLOW = "93_1227_DF_DCCN_TNA1_1"
BASE = "https://esploradati.istat.it/SDMXWS/rest"
# FREQ.REF_AREA.DATA_TYPE_AGGR.BRKDW_INDUSTRY.NONFIN_ASSETS.EXPEND_PURPOSE.VALUATION.ADJUSTMENT.PRICE.EDITION
DATA_URL = f"{BASE}/data/IT1,{FLOW},1.0/A......V...?startPeriod=2023&endPeriod=2023"
DATA_FILE = "dccn_tna1_valore_aggiunto_V_2023.csv"
HEADERS = {"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}
TERR_URL = f"{BASE}/codelist/IT1/CL_ITTER107/latest"
TERR_FILE = "CL_ITTER107.xml"
BRANCH_URL = f"{BASE}/codelist/IT1/CL_BRANCA_ATTIVITAREV2/latest"
BRANCH_FILE = "CL_BRANCA_ATTIVITAREV2.xml"
ELENCO_URL = "https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.csv"
ELENCO_FILE = "Elenco-comuni-italiani.csv"

NATIONAL, EXTRA_REGIO = "IT", "ITZ"
N_PROVINCES = 107
VALUATION = "V"
TOTAL = "_T"
S = "{http://www.sdmx.org/resources/sdmxml/schemas/v2_1/structure}"
C = "{http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common}"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"


def edition_key(e: str) -> tuple[int, int]:
    """'2025M12' → (2025, 12)."""
    m = re.fullmatch(r"(\d{4})M(\d{1,2})", e)
    if not m:
        raise ValueError(f"unexpected edition {e!r}")
    return int(m[1]), int(m[2])


def to_euro(value: str, mult: int) -> int | None:
    """OBS_VALUE text × 10**mult → integer euro (exact, via Decimal). Empty → None, never 0."""
    value = value.strip()
    if value == "":
        return None
    return int(Decimal(value) * (Decimal(10) ** mult))


def parse_codelist(xml_bytes: bytes) -> dict[str, dict]:
    """SDMX codelist → {id: {"name": italian name, "parent": parent id or None}}."""
    out = {}
    for code in ET.fromstring(xml_bytes).iter(S + "Code"):
        names = {n.get(XML_LANG): n.text for n in code.findall(C + "Name")}
        parent = code.find(S + "Parent/Ref")
        out[code.get("id")] = {
            "name": names.get("it") or names.get("en"),
            "parent": parent.get("id") if parent is not None else None,
        }
    return out


def parse_elenco(text: str) -> dict[str, tuple[str, str]]:
    """Elenco comuni CSV → {PRO_COM_T: (COD_UTS 3 digits, COD_REG 2 digits)} (columns by position, header checked)."""
    rows = list(csv.reader(io.StringIO(text), delimiter=";"))
    head = [h.replace("\n", " ").strip() for h in rows[0]]
    if not (head[0].startswith("Codice Regione") and head[1].startswith("Codice dell'Unità territoriale")
            and head[4].startswith("Codice Comune formato alfanumerico")):
        raise ValueError(f"unexpected Elenco comuni header: {head[:5]}")
    out = {}
    for r in rows[1:]:
        if len(r) < 5 or not r[4].strip():
            continue
        code = r[4].strip()
        if code in out:
            raise ValueError(f"duplicate comune {code}")
        out[code] = (f"{int(r[1]):03d}", f"{int(r[0]):02d}")
    return out


# ISTAT's legend for the column "Tipologia di Unità territoriale sovracomunale" of the Elenco comuni.
UTS_KINDS = {1: "Provincia", 2: "Provincia autonoma", 3: "Città metropolitana", 4: "Libero consorzio di comuni",
             5: "Unità non amministrativa"}


def parse_elenco_extra(text: str) -> dict:
    """Elenco comuni CSV → {"capoluoghi": [PRO_COM_T flagged as capoluogo], "uts_kind": {COD_UTS: kind label}}.
    Columns by position (header checked): 13 = UTS type code, 14 = capoluogo flag (1 = yes)."""
    rows = list(csv.reader(io.StringIO(text), delimiter=";"))
    head = [h.replace("\n", " ").strip() for h in rows[0]]
    if not (head[12].startswith("Tipologia di Unità territoriale") and head[13].startswith("Flag Comune capoluogo")):
        raise ValueError(f"unexpected Elenco comuni header: {head[12:14]}")
    capoluoghi, kinds = [], {}
    for r in rows[1:]:
        if len(r) < 14 or not r[4].strip():
            continue
        uts = f"{int(r[1]):03d}"
        kind = UTS_KINDS.get(int(r[12]))
        if kind is None:
            raise ValueError(f"unknown UTS type {r[12]!r} for {r[4]}")
        if kinds.setdefault(uts, kind) != kind:
            raise ValueError(f"UTS {uts} has two types")
        if r[13].strip() == "1":
            capoluoghi.append(r[4].strip())
    return {"capoluoghi": sorted(capoluoghi), "uts_kind": dict(sorted(kinds.items()))}


def ancestors(terr: dict, code: str) -> list[str]:
    out, seen = [], set()
    cur = terr[code]["parent"]
    while cur is not None and cur not in seen:
        out.append(cur)
        seen.add(cur)
        cur = terr[cur]["parent"] if cur in terr else None
    return out


def build_area_maps(terr: dict, comuni: dict[str, tuple[str, str]]) -> tuple[dict, dict]:
    """area → sorted COD_UTS list and area → sorted COD_REG list, from the comuni under each area."""
    uts, reg = defaultdict(set), defaultdict(set)
    for com, (u, r) in comuni.items():
        if com not in terr:
            raise ValueError(f"comune {com} is not in CL_ITTER107")
        for a in ancestors(terr, com):
            uts[a].add(u)
            reg[a].add(r)
    return ({a: sorted(v) for a, v in uts.items()}, {a: sorted(v) for a, v in reg.items()})


def parse_data(text: str) -> dict:
    """SDMX-CSV → {"edition", "year", "mult", "obs": {(area, branch): euro}} for the latest edition,
    valuation V, with the latest year for which all rows exist."""
    rows = [r for r in csv.DictReader(io.StringIO(text)) if r["VALUATION"] == VALUATION]
    if not rows:
        raise ValueError("no rows with valuation V")
    mults = {int(r["UNIT_MULT"]) for r in rows if r["UNIT_MULT"].strip()}
    units = {r["UNIT_MEAS"] for r in rows if r["UNIT_MEAS"].strip()}
    if len(mults) != 1 or units != {"EURO"}:
        raise ValueError(f"cannot establish the unit from the data: UNIT_MEAS={units}, UNIT_MULT={mults}")
    mult = mults.pop()
    edition = max({r["EDITION"] for r in rows}, key=edition_key)
    rows = [r for r in rows if r["EDITION"] == edition]
    # the latest year with a full provincial table
    by_year = defaultdict(set)
    for r in rows:
        if len(r["REF_AREA"]) == 5 and r["BRKDW_INDUSTRY_NACE_REV2"] == TOTAL:
            by_year[r["TIME_PERIOD"]].add(r["REF_AREA"])
    full = [y for y, a in by_year.items() if len(a) >= N_PROVINCES]
    if not full:
        raise ValueError("no year with provincial data")
    year = max(full)
    obs = {}
    for r in rows:
        if r["TIME_PERIOD"] != year:
            continue
        key = (r["REF_AREA"], r["BRKDW_INDUSTRY_NACE_REV2"])
        if key in obs:
            raise ValueError(f"duplicate observation {key}")
        obs[key] = to_euro(r["OBS_VALUE"], mult)
    return {"edition": edition, "year": int(year), "mult": mult, "obs": obs}


def area_record(code: str, name: str | None, obs: dict, branch_codes: list[str]) -> dict:
    return {
        "name": name,
        "total": obs.get((code, TOTAL)),
        "branches": {b: obs.get((code, b)) for b in branch_codes},
    }


class IstatContiTerritoriali(Source):
    info = SourceInfo(
        id="istat_conti_territoriali",
        title="Conti economici territoriali: valore aggiunto ai prezzi base per branca di attività",
        publisher="ISTAT, Istituto nazionale di statistica (I.Stat / esploradati)",
        homepage="https://esploradati.istat.it/databrowser/#/it/dw/categories/IT1,Z1000CON,1.0/UNK_CONTI_TERR",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat",
        description="Valore aggiunto ai prezzi base, prezzi correnti, per provincia e per branca di attività economica "
        "(NACE Rev. 2), con i totali di regione e d'Italia. L'ultimo anno con la tavola provinciale completa e "
        "l'ultima edizione. I codici area ISTAT sono collegati ai codici provincia dei confini attraverso la "
        "codelist ufficiale CL_ITTER107 (che contiene i comuni) e l'Elenco dei comuni.",
        used_for=["Valore aggiunto per provincia", "Struttura economica per branca"],
    )

    def fetch(self, force=False):
        self.download(DATA_URL, DATA_FILE, force=force, headers=HEADERS)
        self.download(TERR_URL, TERR_FILE, force=force)
        self.download(BRANCH_URL, BRANCH_FILE, force=force)
        self.download(ELENCO_URL, ELENCO_FILE, force=force, expect_binary=True)

    def process(self):
        d = parse_data((self.raw_dir / DATA_FILE).read_text(encoding="utf-8"))
        terr = parse_codelist((self.raw_dir / TERR_FILE).read_bytes())
        branches = parse_codelist((self.raw_dir / BRANCH_FILE).read_bytes())
        elenco_text = (self.raw_dir / ELENCO_FILE).read_text(encoding="latin-1")
        comuni = parse_elenco(elenco_text)
        elenco = parse_elenco_extra(elenco_text)
        obs = d["obs"]

        area_uts, area_reg = build_area_maps(terr, comuni)
        areas_in_data = sorted({a for a, _ in obs})
        direct = {terr[c]["parent"] for c in comuni}  # areas that directly contain comuni = provinces
        prov = [a for a in areas_in_data if a in direct]
        if len(prov) != N_PROVINCES:
            raise ValueError(f"expected {N_PROVINCES} provincial areas, found {len(prov)}")
        bad = {a: area_uts[a] for a in prov if len(area_uts[a]) != 1}
        if bad:
            raise ValueError(f"provincial areas not matching exactly one UTS: {bad}")
        all_uts = [area_uts[a][0] for a in prov]
        if len(set(all_uts)) != N_PROVINCES:
            raise ValueError("two areas map to the same UTS")

        region_parents = {terr[p]["parent"] for p in prov}  # areas directly above the provinces = regions
        regions = [a for a in areas_in_data if a in region_parents]
        prov_b = sorted({b for (a, b) in obs if a in prov and b != TOTAL})
        reg_b = sorted({b for (a, b) in obs if a in regions and b != TOTAL})
        nat_b = sorted({b for (a, b) in obs if a == NATIONAL and b != TOTAL})

        def name(a):
            return terr[a]["name"] if a in terr else None

        areas = {a: area_record(a, name(a), obs, prov_b) for a in prov}
        regs = {a: area_record(a, name(a), obs, reg_b) for a in regions}
        nat = {"code": NATIONAL, **area_record(NATIONAL, name(NATIONAL), obs, nat_b)}
        extra = {"code": EXTRA_REGIO, **area_record(EXTRA_REGIO, name(EXTRA_REGIO), obs, nat_b)}

        def tot(group):
            vals = [v["total"] for v in group.values()]
            return None if any(v is None for v in vals) else sum(vals)

        checks = {
            "sum_provinces_total": tot(areas),
            "sum_regions_total": tot(regs),
            "national_total": nat["total"],
            "extra_regio_total": extra["total"],
            "national_minus_provinces_minus_extra_regio": (
                None if None in (nat["total"], tot(areas), extra["total"]) else nat["total"] - tot(areas) - extra["total"]
            ),
            "note": "ISTAT pubblica milioni di euro con una cifra decimale: la differenza residua è arrotondamento",
        }
        used_branches = sorted(set(prov_b) | set(reg_b) | set(nat_b))
        return {
            "elenco": elenco,
            "vintage": f"ISTAT, Conti economici territoriali, valore aggiunto, anno {d['year']}, edizione {d['edition']}",
            "_files": [DATA_FILE, TERR_FILE, BRANCH_FILE, ELENCO_FILE],
            "year": d["year"],
            "edition": d["edition"],
            "unit": "euro",
            "valuation": VALUATION,
            "areas": areas,
            "regions": regs,
            "national": nat,
            "extra_regio": extra,
            "area_to_uts": {a: area_uts[a] for a in prov},
            "area_to_region": {a: area_reg[a] for a in regions},
            "branch_names": {b: (branches[b]["name"] if b in branches else None) for b in used_branches},
            "checks": checks,
        }
