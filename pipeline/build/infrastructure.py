"""Miglioramenti del terreno: autostrade, strade principali e ferrovie su link tra esagoni, più porti e aeroporti.

Le linee non viaggiano mai come polilinee. Ogni linea Natural Earth 1:10m è campionata ogni SAMPLE_KM (in km reali,
moltiplicati per SCALE: le unità mappa non sono km), ogni campione va nel suo esagono, le ripetizioni si tolgono, una
cella che i vicini sulla linea già toccano si scarta (la linea ha solo sfiorato lo spigolo) e ogni passo tra due celle
diventa un link tra esagoni vicini (un passo che salta celle si riempie con una retta esagonale). Il browser disegna un
link come tratto di strada o di ferrovia da centro a centro.

Natural Earth non ha il campo `sov_a3` per le strade europee (vuoto per tutta l'Europa, verificato sulla v5.1.2): il
paese non si può filtrare alla fonte. Qui le strade e le ferrovie si tagliano alla terra italiana: un link vale solo se
nessuna delle due celle è terra straniera (owner == -2) e almeno una è terra italiana.

Porti: i porti ISTAT con traffico (UN/LOCODE) piazzati con le coordinate Wikidata. Aeroporti: gli aeroporti ISTAT con
traffico (IATA) piazzati con le coordinate OurAirports. `cell` è la cella di terra italiana nel punto, o la più vicina
entro SITE_RINGS esagoni (porti su baie e foci); x/y restano la posizione vera.
"""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from ..core.geo import SCALE, MapProjection, Shape, ShapeIndex
from ..core.hexgrid import HexGrid
from ..core.paths import WEB_DATA
from ..core.store import load_interim, load_interim_payload, write_web
from ..sources.ourairports import match_airports

REQUIRES = ["_world", "natural_earth_roads", "natural_earth", "istat_porti", "wikidata_unlocode", "istat_aeroporti",
            "ourairports", "cities.json"]
PRODUCES = ["infrastructure.json"]

SAMPLE_KM = 2.0                     # passo di campionamento delle linee, km reali
SAMPLE_UNITS = SAMPLE_KM * SCALE    # lo stesso in unità mappa
MOTORWAY_TYPES = {"Major Highway", "Beltway"}
MAJOR_MAX_SCALERANK = 8
RAIL_MAX_SCALERANK = 7
RAIL_MAIN_SCALERANK = 5
SITE_RINGS = 2
ROAD_CLASSES = [{"id": "autostrada", "name": "Autostrada"}, {"id": "principale", "name": "Strada principale"}]
RAIL_TIERS = [{"id": "main", "name": "Linea principale"}, {"id": "secondary", "name": "Linea secondaria"}]
HUBS: dict[str, str] = {}           # in Italia non esiste la classificazione degli hub FAA

RULES = {
    "roads": "Strade Natural Earth 1:10m nella finestra italiana, campionate ogni "
             f"{SAMPLE_KM:g} km e ridotte a link tra centri di esagono, tagliate alla terra italiana. Classe 0 "
             "(Autostrada): le strade che Natural Earth segna come superstrada (expressway) di tipo \"Major Highway\" o "
             f"\"Beltway\". Classe 1 (Strada principale): le altre strade di rango Natural Earth {MAJOR_MAX_SCALERANK} o "
             "meno, dove nessuna autostrada unisce già gli stessi due esagoni. Il nome è il numero di strada europea "
             "(E45, E35…) che Natural Earth riporta, non la sigla italiana (A1, SS1…): dove manca è null.",
    "rail": f"Ferrovie Natural Earth 1:10m di rango {RAIL_MAX_SCALERANK} o meno, campionate ogni {SAMPLE_KM:g} km e "
            f"ridotte a link tra centri di esagono; livello 0 (linea principale) di rango {RAIL_MAIN_SCALERANK} o meno. "
            "Le linee fuori dall'Italia sono tagliate. Natural Earth non ha gestore né traffico e non copre tutta la "
            "rete: è disegno di mappa, non statistica.",
    "ports": "I porti con traffico nel rilevamento ISTAT del trasporto marittimo (codice UN/LOCODE), piazzati con le "
             "coordinate Wikidata del porto (la voce con quel codice, o la voce porto dello stesso comune); per "
             "8 porti senza voce adatta, il punto della località (`position`: \"porto\" o \"località\"). Rango per merci movimentate in tonnellate "
             "metriche (`tons`); i porti senza dato di merci (riservato da ISTAT o solo passeggeri) seguono in ordine di "
             "passeggeri e hanno `tons` null. `passengers` = imbarcati + sbarcati. `domestic`, `foreign`, `imports` e "
             "`exports` sono null: ISTAT per porto dà solo merci caricate e scaricate (`loaded_t`, `unloaded_t`), che "
             "includono il traffico interno. Gli aggregati senza posizione (Eolie, Egadi, altri porti…) non compaiono.",
    "airports": "Gli aeroporti con traffico passeggeri nel rilevamento ISTAT del trasporto aereo (codice IATA), "
                "piazzati con le coordinate OurAirports. `enplanements` è il totale dei passeggeri ISTAT (arrivi + "
                "partenze), non i soli imbarcati; `enplanements_prev` è null. `hub` è null: la classificazione hub è "
                "americana (FAA) e in Italia non esiste. `cargo_t` è la merce e posta in tonnellate metriche (null dove ISTAT dà zero); "
                "`cargo_lbs` è null (unità americana).",
}


# ------------------------------------------------------------------ hex helpers


def _axial(grid: HexGrid, cell: int) -> tuple[int, int]:
    col, row = grid.col_row(cell)
    return col - (row - (row & 1)) // 2, row


def _from_axial(grid: HexGrid, q: int, r: int) -> int:
    col = q + (r - (r & 1)) // 2
    if 0 <= col < grid.cols and 0 <= r < grid.rows:
        return grid.index(col, r)
    return -1


def hex_distance(grid: HexGrid, a: int, b: int) -> int:
    (q1, r1), (q2, r2) = _axial(grid, a), _axial(grid, b)
    return (abs(q1 - q2) + abs(r1 - r2) + abs((q1 + r1) - (q2 + r2))) // 2


def hex_walk(grid: HexGrid, a: int, b: int) -> list[int]:
    """Cells on the hex line from a to b, both included (cube lerp with a tiny nudge to break ties)."""
    n = hex_distance(grid, a, b)
    if n <= 1:
        return [a, b] if a != b else [a]
    (q1, r1), (q2, r2) = _axial(grid, a), _axial(grid, b)
    out = []
    for i in range(n + 1):
        t = i / n
        x = q1 + (q2 - q1) * t + 1e-6
        z = r1 + (r2 - r1) * t + 1e-6
        y = -x - z
        rx, ry, rz = round(x), round(y), round(z)
        dx, dy, dz = abs(rx - x), abs(ry - y), abs(rz - z)
        if dx > dy and dx > dz:
            rx = -ry - rz
        elif dy <= dz:
            rz = -rx - ry
        c = _from_axial(grid, rx, rz)
        if c >= 0 and (not out or out[-1] != c):
            out.append(c)
    return out


def sample_cells(grid: HexGrid, pts: list[tuple[float, float]], keep=None) -> list[list[int]]:
    """Runs of distinct consecutive cells along a projected line, sampled every SAMPLE_UNITS. `keep(x, y)` False
    breaks the run (the sample is dropped)."""
    runs, run = [], []

    def add(x, y):
        nonlocal run
        if keep is not None and not keep(x, y):
            if len(run) > 1:
                runs.append(run)
            run = []
            return
        c = grid.cell_at(x, y)
        if c < 0:
            return
        if not run or run[-1] != c:
            run.append(c)

    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(1, math.ceil(math.hypot(x1 - x0, y1 - y0) / SAMPLE_UNITS))
        for i in range(steps):
            t = i / steps
            add(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
    if pts:
        add(*pts[-1])
    if len(run) > 1:
        runs.append(run)
    return runs


def straighten(grid: HexGrid, run: list[int]) -> list[int]:
    """Drop detour cells: where the cells before and after a cell are neighbours themselves, the line only clipped
    that cell's corner. Without this, a road running along a row boundary zigzags between two rows."""
    out = []
    for c in run:
        while len(out) >= 2 and c in grid.neighbours(out[-2]):
            out.pop()
        if not out or out[-1] != c:
            out.append(c)
    return out


def links_of(grid: HexGrid, run: list[int]) -> list[tuple[int, int]]:
    out = []
    run = straighten(grid, [c for path in ([run[0]], *(hex_walk(grid, a, b)[1:] for a, b in zip(run, run[1:])))
                            for c in path])
    for a, b in zip(run, run[1:]):
        path = hex_walk(grid, a, b)
        for u, v in zip(path, path[1:]):
            if u != v:
                out.append((u, v) if u < v else (v, u))
    return out


# ------------------------------------------------------------------ roads and rail


def _route_key(name: str) -> tuple:
    digits = "".join(ch for ch in name if ch.isdigit())
    return (len(digits) or 9, int(digits) if digits else 999, name)


def road_class(f) -> int | None:
    """0 autostrada, 1 strada principale, None scartata."""
    if f["expressway"] and f["type"] in MOTORWAY_TYPES:
        return 0
    sr = f["scalerank"] if f["scalerank"] is not None else 99
    return 1 if sr <= MAJOR_MAX_SCALERANK else None


def build_roads(grid, proj, owner, ne):
    cls_of = defaultdict(lambda: 9)
    names = defaultdict(Counter)
    for f in ne["roads"]:
        cls = road_class(f)
        if cls is None:
            continue
        name = f["name"]
        for line in f["lines"]:
            pts = [proj(lon, lat) for lon, lat in line]
            for run in sample_cells(grid, pts):
                for a, b in links_of(grid, run):
                    if owner[a] < 0 and owner[b] < 0:
                        continue
                    if owner[a] == -2 or owner[b] == -2:
                        continue  # verso terra straniera
                    if cls < cls_of[(a, b)]:
                        cls_of[(a, b)] = cls
                        names[(a, b)].clear()
                    if cls == cls_of[(a, b)] and name:
                        names[(a, b)][name] += 1
    roads = []
    for (a, b), cls in sorted(cls_of.items()):
        nm = min(names[(a, b)], key=_route_key) if names[(a, b)] else None
        roads.append([a, b, cls, nm])
    return roads


def build_rail(grid, proj, owner, ne, foreign_idx):
    tier_of = {}

    def keep(x, y):
        return foreign_idx.locate(x, y) < 0

    for f in ne["rail"]:
        sr = f["scalerank"] if f["scalerank"] is not None else 99
        if sr > RAIL_MAX_SCALERANK:
            continue
        tier = 0 if sr <= RAIL_MAIN_SCALERANK else 1
        for line in f["lines"]:
            pts = [proj(lon, lat) for lon, lat in line]
            for run in sample_cells(grid, pts, keep):
                for a, b in links_of(grid, run):
                    if owner[a] == -2 or owner[b] == -2 or (owner[a] < 0 and owner[b] < 0):
                        continue
                    tier_of[(a, b)] = min(tier, tier_of.get((a, b), 9))
    return [[a, b, t] for (a, b), t in sorted(tier_of.items())]


# ------------------------------------------------------------------ sites


class Locator:
    def __init__(self, world, grid, proj):
        self.grid, self.proj, self.world = grid, proj, world
        self.owner, self.county, self.geoids = world["owner"], world["county"], world["counties"]
        web_world = json.loads((WEB_DATA / "world.json").read_text())  # le sigle delle regioni stanno qui
        self.abbrs = [s["abbr"] for s in web_world["states"]]
        assert [s["fips"] for s in web_world["states"]] == world["states"], "regioni di world.json e _world diverse"
        cities = json.loads((WEB_DATA / "cities.json").read_text())
        self.city_of = {g: c["id"] for c in cities for g in c["counties"]}

    def land_cell(self, x, y, rings=SITE_RINGS) -> int:
        grid, owner = self.grid, self.owner
        cell = grid.cell_at(x, y)
        if cell < 0:
            return -1
        if owner[cell] >= 0:
            return cell
        seen, frontier = {cell}, [cell]
        for _ in range(rings):
            ring = [n for c in frontier for n in grid.neighbours(c) if n not in seen]
            ring = list(dict.fromkeys(ring))
            seen.update(ring)
            land = [n for n in ring if owner[n] >= 0]
            if land:
                return min(land, key=lambda n: math.dist(grid.center(*grid.col_row(n)), (x, y)))
            frontier = ring
        return -1

    def place(self, lon, lat) -> dict | None:
        if lon is None or lat is None:
            return None
        x, y = self.proj(lon, lat)
        cell = self.land_cell(x, y)
        if cell < 0:
            return None
        ci = self.county[cell]
        geoid = self.geoids[ci] if ci >= 0 else None
        return {"x": round(x, 1), "y": round(y, 1), "cell": cell, "county": geoid,
                "cbsa": self.city_of.get(geoid) if geoid else None, "state": self.abbrs[self.owner[cell]]}


def _int(v):
    return None if v is None else int(round(v))


def _pos(v):
    """Intero, o null se manca o se ISTAT dà zero (zero merce = nessun dato utile da mostrare: null, mai 0)."""
    v = _int(v)
    return v if v else None


def build_ports(loc: Locator, istat: dict, places: dict) -> tuple[list[dict], list[str]]:
    placed, dropped = [], []
    for p in istat["ports"]:
        pl = places.get(p["code"])
        at = loc.place(pl["lon"], pl["lat"]) if pl else None
        if at is None:
            dropped.append(f"{p['code']} {p['name']} ({'senza coordinate' if pl is None else 'fuori dalla terra italiana'})")
            continue
        placed.append({"id": p["code"], "name": p["name"], "type": "coastal", "tons": _int(p["cargo_t"]),
                       "loaded_t": _int(p["loaded_t"]), "unloaded_t": _int(p["unloaded_t"]),
                       "passengers": _int(p["passengers"]), "domestic": None, "foreign": None, "imports": None,
                       "exports": None, "year": istat["cargo_year"],
                       "position": {"locality": "località", None: None}.get(pl.get("basis"), "porto"), **at})
    placed.sort(key=lambda p: (p["tons"] is None, -(p["tons"] or 0), -(p["passengers"] or 0), p["id"]))
    for i, p in enumerate(placed, 1):
        p["rank"] = i
    order = ["id", "name", "type", "rank", "tons", "loaded_t", "unloaded_t", "passengers", "domestic", "foreign",
             "imports", "exports", "year", "position"]
    return [{**{k: p[k] for k in order}, **{k: p[k] for k in ("x", "y", "cell", "county", "cbsa", "state")}}
            for p in placed], dropped


def build_airports(loc: Locator, istat: dict, coords: dict) -> tuple[list[dict], list[str]]:
    recs, missing = match_airports(istat["airports"], coords)
    out, dropped = [], [f"{c} (senza coordinate)" for c in missing]
    for a in recs:
        if a["lat"] is None:
            continue
        at = loc.place(a["lon"], a["lat"])
        if at is None:
            dropped.append(f"{a['iata']} (fuori dalla terra italiana)")
            continue
        c = coords[a["iata"]]
        out.append({"id": a["iata"], "name": a["name"], "city": c.get("municipality"), "hub": None,
                    "enplanements": _int(a["passengers"]), "enplanements_prev": None, "cargo_lbs": None,
                    "cargo_t": _pos(a["cargo_t"]), "year": a["year"], **at})
    out.sort(key=lambda a: (-(a["enplanements"] or 0), a["id"]))
    return out, dropped


# ------------------------------------------------------------------ build


def build() -> None:
    world = load_interim("_world")
    grid, proj, owner = HexGrid(**world["grid"]), MapProjection(**world["projection"]), world["owner"]
    ne = load_interim("natural_earth_roads")
    foreign = load_interim("natural_earth")["countries"]
    foreign_idx = ShapeIndex([Shape([[proj(lon, lat) for lon, lat in r] for r in c["rings"]]) for c in foreign],
                             cell_km=100 * SCALE)
    roads = build_roads(grid, proj, owner, ne)
    rail = build_rail(grid, proj, owner, ne, foreign_idx)

    loc = Locator(world, grid, proj)
    porti = load_interim_payload("istat_porti")
    aerei = load_interim_payload("istat_aeroporti")
    ports, p_drop = build_ports(loc, porti["data"], load_interim("wikidata_unlocode")["places"])
    airports, a_drop = build_airports(loc, aerei["data"], load_interim("ourairports")["airports"])

    ne_vintage = load_interim_payload("natural_earth_roads")["vintage"]
    doc = {
        "version": 1,
        "vintage": {"roads": ne_vintage, "rail": ne_vintage,
                    "ports": f"ISTAT, trasporto marittimo, merci in tonnellate metriche {porti['data']['cargo_year']}, "
                             f"passeggeri {porti['data']['passengers_year']}; coordinate Wikidata",
                    "airports": f"ISTAT, trasporto aereo {aerei['data']['year']}, passeggeri totali e merce in "
                                "tonnellate; coordinate OurAirports"},
        "sources": ["natural_earth_roads", "istat_porti", "wikidata_unlocode", "istat_aeroporti", "ourairports"],
        "rules": RULES,
        "road_classes": ROAD_CLASSES,
        "rail_tiers": RAIL_TIERS,
        "hubs": HUBS,
        "roads": roads,
        "rail": rail,
        "ports": ports,
        "airports": airports,
    }
    write_web("infrastructure.json", doc)
    road_cells = {c for a, b, *_ in roads for c in (a, b) if owner[c] >= 0}
    rail_cells = {c for a, b, _ in rail for c in (a, b) if owner[c] >= 0}
    land = sum(1 for o in owner if o >= 0)
    n0 = sum(1 for r in roads if r[2] == 0)
    print(f"    strade: {n0} autostrade + {len(roads) - n0} principali su {len(road_cells)} di {land} esagoni di terra; "
          f"ferrovie: {len(rail)} link su {len(rail_cells)} esagoni; {len(ports)} porti, {len(airports)} aeroporti")
    for what, dropped in (("porti", p_drop), ("aeroporti", a_drop)):
        if dropped:
            print(f"    {what} scartati: {', '.join(dropped)}")


# ------------------------------------------------------------------ check


def check(web_dir: Path) -> list[tuple[str, str]]:
    path = Path(web_dir) / "infrastructure.json"
    if not path.exists():
        return [("NOTE", "infrastructure.json non costruito (facoltativo; esegui: build infrastructure --deps)")]
    out = []
    doc = json.loads(path.read_text())
    for k in ("version", "vintage", "sources", "road_classes", "roads", "rail", "ports", "airports"):
        if k not in doc:
            out.append(("FAIL", f"infrastructure.json manca di '{k}'"))
    if any(lv == "FAIL" for lv, _ in out):
        return out
    if doc["version"] != 1:
        out.append(("FAIL", f"infrastructure.json version {doc['version']!r} (atteso 1)"))
    wpath = Path(web_dir) / "world.json"
    world = json.loads(wpath.read_text()) if wpath.exists() else None
    if not world or "grid" not in world:
        return out + [("NOTE", "infrastructure.json: world.json non disponibile, controlli sulle celle saltati")]
    g = world["grid"]
    grid = HexGrid(g["radius"], g["cols"], g["rows"])
    owner = world.get("owner") or []
    n = grid.size
    county_ids = {c["geoid"] for c in world.get("counties", [])}
    abbrs = {s["abbr"] for s in world.get("states", [])}
    cpath = Path(web_dir) / "cities.json"
    city_ids = {c["id"] for c in json.loads(cpath.read_text())} if cpath.exists() else None
    spath = Path(web_dir) / "sources.json"
    if spath.exists():
        src = json.loads(spath.read_text())
        ids = {s["id"] for s in (src.get("sources", src) if isinstance(src, dict) else src) if isinstance(s, dict)}
        miss = [s for s in doc["sources"] if s not in ids]
        if ids and miss:
            out.append(("WARN", f"infrastructure.json cita fonti assenti da sources.json: {miss}"))

    def bad_link(link, ncls):
        if not isinstance(link, list) or len(link) < 3:
            return "forma"
        a, b, c = link[:3]
        if not all(isinstance(v, int) for v in (a, b, c)):
            return "tipi"
        if not (0 <= a < b < n):
            return "ordine/intervallo"
        if b not in grid.neighbours(a):
            return "non vicini"
        if len(owner) == n and (owner[a] < 0 and owner[b] < 0):
            return "nessun estremo su terra italiana"
        if len(owner) == n and (owner[a] == -2 or owner[b] == -2):
            return "estremo su terra straniera"
        if not 0 <= c < ncls:
            return "classe"
        return None

    for key, ncls in (("roads", len(doc["road_classes"])), ("rail", len(doc.get("rail_tiers") or [0, 1]))):
        links = doc[key]
        bad = [(l, why) for l in links if (why := bad_link(l, ncls))]
        pairs = [tuple(l[:2]) for l in links if isinstance(l, list)]
        dup = len(pairs) - len(set(pairs))
        if bad or dup:
            out.append(("FAIL", f"infrastructure.json {key}: {len(bad)} link errati (es. {bad[:2]}), {dup} doppioni"))
        elif not links:
            out.append(("FAIL", f"infrastructure.json {key}: nessun link"))
        else:
            cells = {c for l in links for c in l[:2]}
            out.append(("PASS", f"infrastructure.json {key}: {len(links)} link tra vicini su {len(cells)} esagoni"))
    if any(not (r[3] is None or isinstance(r[3], str)) for r in doc["roads"] if len(r) > 3):
        out.append(("FAIL", "infrastructure.json roads: il nome della strada deve essere stringa o null"))

    def check_sites(key, num_keys):
        probs = []
        for s in doc[key]:
            c = s.get("cell")
            if not isinstance(c, int) or not 0 <= c < n or (len(owner) == n and owner[c] < 0):
                probs.append(f"{s.get('id')}: cella {c!r} non è terra italiana")
                continue
            for k in num_keys:
                v = s.get(k)
                if v is not None and (not isinstance(v, (int, float)) or v < 0):
                    probs.append(f"{s.get('id')}: valore non numerico o negativo in {k}")
                if v == 0:
                    probs.append(f"{s.get('id')}: {k} è 0 (dato mancante = null)")
            cx, cy = grid.center(*grid.col_row(c))
            if not all(isinstance(s.get(k), (int, float)) for k in ("x", "y")) or \
                    math.dist((cx, cy), (s["x"], s["y"])) > (SITE_RINGS + 1) * g["radius"] * 2:
                probs.append(f"{s.get('id')}: x/y lontani dalla cella")
            if s.get("county") is not None and county_ids and s["county"] not in county_ids:
                probs.append(f"{s.get('id')}: comune sconosciuto {s['county']}")
            if s.get("cbsa") is not None and city_ids is not None and s["cbsa"] not in city_ids:
                probs.append(f"{s.get('id')}: città sconosciuta {s['cbsa']}")
            if s.get("state") not in abbrs:
                probs.append(f"{s.get('id')}: sigla regione sconosciuta {s.get('state')!r}")
        ids = [s.get("id") for s in doc[key]]
        if len(ids) != len(set(ids)):
            probs.append("id doppi")
        return probs

    for key, nums in (("ports", ("tons", "loaded_t", "unloaded_t", "passengers", "domestic", "foreign", "imports",
                                 "exports", "rank")),
                      ("airports", ("enplanements", "enplanements_prev", "cargo_lbs", "cargo_t"))):
        probs = check_sites(key, nums)
        if probs:
            out.append(("FAIL", f"infrastructure.json {key}: {len(probs)} problemi, es. {probs[:3]}"))
        elif not doc[key]:
            out.append(("FAIL", f"infrastructure.json {key}: nessun sito"))
        else:
            metro = sum(1 for s in doc[key] if s.get("cbsa"))
            out.append(("PASS", f"infrastructure.json {key}: {len(doc[key])} siti, {metro} in una città mappata"))
    ranks = [p.get("rank") for p in doc["ports"]]
    if ranks != list(range(1, len(ranks) + 1)):
        out.append(("FAIL", "infrastructure.json ports: il rango deve essere 1..n nell'ordine dell'elenco"))
    no_tons = sum(1 for p in doc["ports"] if p.get("tons") is None)
    out.append(("NOTE", f"infrastructure.json ports: {no_tons} porti senza dato di merci (riservato o solo passeggeri), "
                        "in coda; hub aeroporti null per tutti (classificazione FAA, non esiste in Italia)"))
    size = path.stat().st_size
    if size > 300_000:
        out.append(("WARN", f"infrastructure.json pesa {size / 1e3:.0f} kB (i file eager stanno sotto ~300 kB)"))
    return out
