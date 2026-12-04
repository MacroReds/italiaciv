"""Cities = the 107 provinces, metropolitan cities and free consortia (ISTAT "unità territoriali sovracomunali").

ISTAT's value added (Gold) is published by province, so the province plays the role of a US metro area (decision in
LIMITI.md). Each city sits at its capoluogo (ISTAT Elenco comuni flag; the most populous one where a province has
several, e.g. Andria for Barletta-Andria-Trani; the most populous municipality if none is flagged): true position (x, y) = the centroid of that municipality's largest ring; banner cell = the hex there,
snapped onto the province's own land and nudged up to 2 rings away when a bigger city already holds it.
Metropolitan cities (Elenco comuni UTS type "Città metropolitana", 14) are `metro: true`. Adapted from the Taiwan port (MIT).

Every figure is a sum of the province's municipalities (build/comuni.py), except Gold (value added of the province).
"""

from __future__ import annotations

import functools

import math

from ..core.geo import MapProjection
from ..core.hexgrid import HexGrid
from ..core.store import load_interim, load_interim_payload, write_web
from .comuni import Comuni
from .growth import rate, BASELINE_YEAR
from .yields import GDP_BRANCHES, GDP_INDUSTRIES, INDUSTRIES, INDUSTRY_NOTE, YIELDS, yields_from

REQUIRES = ["_world", "istat_confini", "istat_popolazione", "istat_asia", "istat_occupati_2021",
            "istat_istituzioni_pubbliche", "mef_redditi", "istat_codici", "istat_conti_territoriali", "ade_omi",
            "istat_sezioni", "_omi", "istat_lavoro",
            "eurostat_disoccupazione", "registro_startup"]
PRODUCES = ["cities.json", "nation.json"]

CAPITAL_COMUNE = "058091"  # Roma, capital of the Republic (Constitution, art. 114)
FOOTPRINT_MAJORITY = 4  # of a cell's 7 municipality samples
PEERS = 5
RANK_KEYS = ["population", "gdp", "gdp_per_capita", "growth"] + [y["key"] for y in YIELDS]


def ring_search(grid: HexGrid, start: int, max_rings: int):
    seen = {start}
    frontier = [start]
    yield 0, start
    for ring in range(1, max_rings + 1):
        nxt = []
        for c in frontier:
            for n in grid.neighbours(c):
                if n not in seen:
                    seen.add(n)
                    nxt.append(n)
                    yield ring, n
        frontier = nxt


def nearest_own(grid, owner, county, own_counties: set[int], cell: int, x: float, y: float, max_rings=8):
    """Nearest land cell whose municipality is in the province, else any Italian land: the first ring with one."""
    found_ring, best = None, None
    for ring, c in ring_search(grid, cell, max_rings):
        if found_ring is not None and ring > found_ring + 1:
            break
        if owner[c] < 0:
            continue
        found_ring = ring if found_ring is None else found_ring
        cx, cy = grid.center(*grid.col_row(c))
        score = (county[c] not in own_counties, math.hypot(cx - x, cy - y))
        if best is None or score < best[0]:
            best = (score, c)
    return best[1] if best else -1


def free_cell(grid, owner, county, own_counties, taken: set, cell: int, x: float, y: float, max_rings=2):
    best = None
    for ring, c in ring_search(grid, cell, max_rings):
        if owner[c] < 0 or c in taken:
            continue
        cx, cy = grid.center(*grid.col_row(c))
        score = (county[c] not in own_counties, math.hypot(cx - x, cy - y))
        if best is None or score < best[0]:
            best = (score, c)
    return best[1] if best else None


def ring_centroid(rings):
    def area_c(r):
        a = cx = cy = 0.0
        for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]):
            f = x0 * y1 - x1 * y0
            a += f
            cx += (x0 + x1) * f
            cy += (y0 + y1) * f
        return a / 2, cx, cy
    best = max(rings, key=lambda r: abs(area_c(r)[0]))
    a, cx, cy = area_c(best)
    return best[0] if a == 0 else (cx / (6 * a), cy / (6 * a))


def footprints(world: dict, members: dict[str, list[str]]) -> dict[str, set[int]]:
    city_of = {g: code for code, geoids in members.items() for g in geoids}
    by_index = [city_of.get(g) for g in world["counties"]]
    out: dict[str, set[int]] = {}
    for cell, s in enumerate(world["county_samples"]):
        if not s or world["owner"][cell] < 0:
            continue
        votes: dict[str, int] = {}
        for k in s:
            code = by_index[k] if k >= 0 else None
            if code:
                votes[code] = votes.get(code, 0) + 1
        for code, n in votes.items():
            if n >= FOOTPRINT_MAJORITY:
                out.setdefault(code, set()).add(cell)
    return out


def add_ranks(cities: list[dict]) -> None:
    def value(c, key):
        if key == "gdp_per_capita":
            return c["gdp"] / c["population"] if c.get("gdp") is not None and c.get("population") else None
        if key in ("population", "gdp", "growth"):
            return c.get(key)
        return c["yields"].get(key)

    for c in cities:
        c["ranks"] = {}
    for key in RANK_KEYS:
        have = [c for c in cities if value(c, key) is not None]
        have.sort(key=lambda c: -value(c, key))
        for r, c in enumerate(have, 1):
            c["ranks"][key] = r
        for c in cities:
            c["ranks"].setdefault(key, None)
    for i, c in enumerate(cities):
        lp = math.log(c["population"])
        near = sorted((abs(math.log(o["population"]) - lp), j) for j, o in enumerate(cities) if j != i)
        c["peers"] = [cities[j]["id"] for _, j in near[:PEERS]]


def gdp_profile(area: dict | None) -> dict | None:
    if not area:
        return None
    b = area.get("branches") or {}
    return {key: b.get(code) for code, (key, _) in GDP_BRANCHES.items()}


@functools.cache
def startup_counts() -> dict[str, int]:
    """PRO_COM_T → innovative startups with their registered office there (registro_startup; absent = 0)."""
    return {g: c["total"] for g, c in load_interim("registro_startup")["comuni"].items()}


# ATECO 2025 sections of the startup list, short names (the file's own labels are cut at 64 characters)
STARTUP_SECTIONS = {
    "K": "Informatica e telecomunicazioni", "N": "Ricerca e professioni", "C": "Manifattura",
    "J": "Editoria e media", "G": "Commercio", "O": "Servizi alle imprese", "Q": "Istruzione", "F": "Costruzioni",
    "A": "Agricoltura", "R": "Sanità e assistenza", "S": "Arte, sport e svago", "D": "Energia", "I": "Alloggio e ristorazione",
    "H": "Trasporti e logistica", "E": "Acqua e rifiuti", "L": "Finanza e assicurazioni", "M": "Immobiliare",
    "P": "Pubblica amministrazione", "T": "Altri servizi",
}


@functools.cache
def startup_sections_by_comune() -> dict[str, dict[str, int]]:
    return {g: c["sections"] for g, c in load_interim("registro_startup")["comuni"].items()}


def startup_sections(members: list[str]) -> dict[str, int]:
    out: dict[str, int] = {}
    for g in members:
        for k, v in startup_sections_by_comune().get(g, {}).items():
            out[k] = out.get(k, 0) + v
    return dict(sorted(out.items(), key=lambda kv: (-kv[1], kv[0])))


def startups(members: list[str], pop: float | None) -> tuple[int, float | None]:
    n = sum(startup_counts().get(g, 0) for g in members)
    return n, (round(1e4 * n / pop, 2) if pop else None)


def economy(C: Comuni, members: list[str], gdp_area: dict | None, gdp_year: int) -> dict:
    """The economic profile of a set of municipalities (a province, a region, the nation)."""
    jobs = C.jobs(members)
    gdp = gdp_area.get("total") if gdp_area else None
    pop = C.population.total(members)
    series = C.pop_series(members)
    end = str(C.pop_year)
    # ÷ taxpayers WITH a total income (MEF's "valore medio" of reddito complessivo), not ÷ all taxpayers
    income, taxpayers = C.income.total(members), C.income_n.total(members)
    employed = C.occ["0010"].total(members)
    return {
        "population": None if pop is None else round(pop),
        "employed": None if employed is None else round(employed),
        "yields": yields_from(jobs, gdp),
        "jobs": jobs,
        # median_income: here the MEAN total income per taxpayer (MEF, tax year 2024); no median is published.
        "median_income": round(income / taxpayers) if income is not None and taxpayers else None,
        # home_value / median_rent: the OMI quotations of the Agenzia delle Entrate (1st semester 2026), Abitazioni
        # civili in stato normale, midpoint of each zone's range, weighted by the census-2021 residents of the
        # sections in each zone (build/omi.py). home_value = purchase value in EURO PER SQUARE METRE; median_rent =
        # rent in EURO PER SQUARE METRE PER MONTH. NOT medians and NOT a price per dwelling (the ids are those of the
        # original; see docs/PORTING.md). Null where no resident lives in a zone with the value.
        "median_rent": C.omi.value(members, "rent"), "home_value": C.omi.value(members, "home"),
        # unemployment: unemployed ÷ labour force, residents 15+, ISTAT permanent census 2024 (estimates).
        "unemployment": C.lavoro.rate(members), "rent_burden": None,
        "gdp": gdp, "gdp_year": gdp_year if gdp is not None else None,
        "gdp_by_industry": gdp_profile(gdp_area), "gdp_undisclosed": None, "gdp_estimated": None,
        "growth": rate(series.get(end), series.get(str(BASELINE_YEAR))),
        "growth_years": [BASELINE_YEAR, C.pop_year],
        # innovative startups (registro_startup): count with the registered office here, and per 10,000 residents
        "startups": startups(members, pop)[0], "startups_per10k": startups(members, pop)[1],
        "startup_sections": startup_sections(members),
        "pop_series": series,
    }


def build() -> None:
    world = load_interim("_world")
    conf = load_interim("istat_confini")
    conti = load_interim("istat_conti_territoriali")
    C = Comuni()
    proj = MapProjection(**world["projection"])
    grid = HexGrid(**world["grid"])
    owner, county = world["owner"], world["county"]
    county_index = {g: i for i, g in enumerate(world["counties"])}
    rings_of = {c["geoid"]: c["rings"] for c in conf["counties"]}
    abbr_of = {s["fips"]: s["abbr"] for s in conf["states"]}
    area_of_uts = {}
    for area, uts in conti["area_to_uts"].items():
        if len(uts) != 1:
            raise ValueError(f"conti territoriali area {area} maps to {uts}, expected one province")
        area_of_uts[uts[0]] = area

    elenco = conti["elenco"]
    capoluoghi = set(elenco["capoluoghi"])
    no_capital: list[str] = []
    cities = []
    for code, prov in sorted(C.provinces.items()):
        members = C.members(province=code)
        capitals = [g for g in members if g in capoluoghi]
        seat = max(capitals or members, key=lambda g: C.population.get(g) or 0)
        if not capitals:
            no_capital.append(prov["name"])
        kind = elenco["uts_kind"].get(code, prov["kind"])
        lon, lat = ring_centroid(rings_of[seat])
        x, y = proj(lon, lat)
        area = conti["areas"].get(area_of_uts.get(code))
        cities.append({
            "id": code,
            "name": prov["name"],
            "full": f"{kind} di {prov['name']}",
            "seat": C.info[seat]["name"],
            "seat_code": seat,
            "sigla": prov["sigla"],
            "kind": kind,
            "states": [abbr_of[prov["state_fips"]]],
            "metro": kind == "Città metropolitana",
            "capital": seat == CAPITAL_COMUNE,
            "x": round(x, 1), "y": round(y, 1),
            "cell": grid.cell_at(x, y),
            **economy(C, members, area, conti["year"]),
            # comuni of the province with at least one innovative startup, most first: [name, count] (counts only)
            "startup_comuni": sorted(([C.info[g]["name"], startup_counts()[g]] for g in members
                                      if startup_counts().get(g)), key=lambda x: (-x[1], x[0])),
            "counties": sorted(members),
        })
    cities.sort(key=lambda c: -(c["population"] or 0))

    taken: set[int] = set()
    snapped, moved, shared = [], [], []
    for c in cities:
        own = {county_index[g] for g in c["counties"]}
        cell = c["cell"]
        if cell < 0 or owner[cell] < 0 or county[cell] not in own:
            cell = nearest_own(grid, owner, county, own, max(cell, 0), c["x"], c["y"])
            snapped.append(c["name"])
        if cell in taken:
            alt = free_cell(grid, owner, county, own, taken, cell, c["x"], c["y"])
            if alt is None:
                shared.append(c["name"])
            else:
                cell = alt
                moved.append(c["name"])
        taken.add(cell)
        c["cell"] = cell

    feet = footprints(world, {c["id"]: c["counties"] for c in cities})
    for c in cities:
        cells = feet.get(c["id"], set()) | {c["cell"]}
        c["footprint"] = sorted(cells)
    add_ranks(cities)
    for label, items in (("without a flagged capoluogo (most populous used)", no_capital),
                         ("snapped onto their own land", snapped), ("moved to a free cell", moved),
                         ("still sharing a cell", shared)):
        if items:
            print(f"    {len(items)} {label}: {', '.join(items)}")
    print(f"    {len(cities)} cities; {sum(c['metro'] for c in cities)} metropolitan")

    nation = economy(C, C.codes, conti["national"], conti["year"])
    write_web("cities.json", cities)
    write_web("nation.json", {
        "vintage": f"Popolazione al 1° gennaio {C.pop_year}; addetti ASIA {C.asia_year}; occupati censimento "
                   f"{C.occ_year}; disoccupazione censimento {C.lavoro.year}; valore aggiunto {conti['year']}",
        "year": C.pop_year,
        "gdp_vintage": f"ISTAT, conti economici territoriali, valore aggiunto {conti['year']} (edizione {conti['edition']})",
        "nation": nation,
        "yields": YIELDS,
        "industries": {k: label for k, (_, label) in INDUSTRIES.items()},
        "industries_note": INDUSTRY_NOTE,
        "gdp_industries": GDP_INDUSTRIES,
        "income_year": C.mef_year,
        # The map's unemployment is the permanent census (every municipality); the official national rate is the labour
        # force survey's, a different measure: shown next to it so the two are never confused.
        "unemployment_note": {
            "measure": f"censimento permanente {C.lavoro.year}",
            "lfs_rate": load_interim("eurostat_disoccupazione")["rates"].get(str(C.lavoro.year)),
            "lfs_year": C.lavoro.year,
            "lfs_source": "eurostat_disoccupazione",
            "text": "Sulla mappa: censimento permanente ISTAT, l'unica fonte per ogni comune (stime, residenti 15+). Il "
                    "tasso nazionale ufficiale è quello dell'indagine sulle forze di lavoro (15-74 anni), una misura "
                    "diversa.",
        },
        "omi": {
            "vintage": f"Agenzia delle Entrate – OMI, quotazioni {C.omi.year}/{C.omi.semester}",
            "home_value": "€ per m², abitazioni civili in stato normale: punto medio dell'intervallo di ogni zona, "
                          "media delle zone pesata sui residenti (censimento 2021)",
            "median_rent": "€ per m² al mese, stesse zone e stessi pesi",
            "coverage_home": C.omi.coverage(C.codes, "home"),
            "coverage_rent": C.omi.coverage(C.codes, "rent"),
        },
        "startups_note": {
            "vintage": load_interim_payload("registro_startup")["vintage"],
            "sections": STARTUP_SECTIONS,
            "text": "Startup innovative iscritte alla sezione speciale del Registro delle imprese, contate nel comune "
                    "della sede legale. Solo i conteggi: l'elenco delle imprese non è ridistribuito.",
        },
        "currency": "EUR",
        "country": {"name": "Italia", "abbr": "IT"},
        "checks": C.checks,
    })
