"""The map itself: hex grid, land/water, relief, land cover, regions, municipalities, rivers.

Also saves interim "_world" (grid + projection + per-cell region/municipality/water/cover) so the other builders
can drop their data onto the same hexes. Adapted from the Taiwan port (github.com/i-am-alvin/taiwanciv, MIT),
itself adapted from usaciv: ISTAT boundaries decide Italian land, ETOPO 2022 the relief, WorldCover the land cover.
"""

from __future__ import annotations

import math
from collections import Counter

from ..core.geo import HEX_KM, HEX_RADIUS, SCALE, MapProjection, Shape, ShapeIndex
from ..core.hexgrid import SQRT3, HexGrid
from ..core.store import load_interim, save_interim, write_web

REQUIRES = ["istat_confini", "natural_earth", "etopo", "worldcover"]
PRODUCES = ["_world", "world.json"]

MARGIN = 200.0  # map units around Italy's extent (24 km at 3 km hexes)
RIVER_MAX_RANK = 12  # Natural Earth scalerank; the European supplement's Italian rivers sit at 10-12

WATER, FOREIGN = -1, -2  # cell owner codes besides region index >= 0

LAND, OCEAN, COAST, LAKE = range(4)
TIDAL_SEA_SHARE = 0.5  # share of ETOPO samples below 0 m that keeps a sea-centred hex as water
ISLAND_MAX_LAND_NEIGHBOURS = 1  # a sea hex with more land around it is a coast, not a small island
COAST_DEPTH_M = -200
WATER_TABLE = [
    {"id": LAND, "name": "Terra", "rule": "Almeno 4 dei 7 punti di campionamento dell'esagono (centro + 6) cadono in un "
     "comune ISTAT o in un paese di Natural Earth; ma se il centro è in mare e la quota media ETOPO non supera il livello "
     "del mare, o almeno metà dei campioni ETOPO è sotto il livello del mare, l'esagono resta acqua (lagune, golfi stretti)."},
    {"id": OCEAN, "name": "Mare aperto", "color": "#1b4266", "rule": "Mare più profondo di 200 m e non vicino a terra."},
    {"id": COAST, "name": "Mare costiero", "color": "#2d6d97", "rule": "Mare accanto a un esagono di terra, o meno profondo di "
     "200 m (media ETOPO)."},
    {"id": LAKE, "name": "Lago", "color": "#3a80b0", "rule": "Esagono d'acqua (la maggioranza dei 7 punti non è terra) con più "
     "punti nei laghi Natural Earth 1:10m che in mare, oppure sopra il livello del mare."},
]
WATER_NOTE = (
    "I confini ISTAT (generalizzati) e i confini Natural Earth 1:10m dei paesi vicini non combaciano esattamente. Un "
    "esagono d'acqua con quota media ETOPO sopra il livello del mare (e meno di metà dei campioni sotto) diventa terra se "
    "almeno 4 dei 6 vicini sono terra, o se tocca sia l'Italia sia terra estera; prende il proprietario più frequente tra "
    "i vicini. Un comune che nessun punto di campionamento raggiunge (isole piccole come Lampedusa, Capri, Ponza) "
    "rende terra l'esagono di mare che contiene il suo centro, se quell'esagono ha al massimo 1 vicino di terra (un'isola, "
    "non un comune di costa o di lago). I confini comunali ISTAT comprendono i laghi: un esagono è lago solo se i laghi Natural Earth lo dicono. "
    "La quota di un esagono di mare è la media dei campioni ETOPO sotto il livello del mare (la profondità)."
)

FLAT, HILLS, MOUNTAINS, PEAKS = range(4)
LAND_MIN_ALT_M = -100  # ETOPO samples below this inside a land hex are treated as sea floor
NORTH_REGIONS = {"01", "02", "03", "04", "05", "06", "07", "08"}  # ISTAT ripartizioni Nord-ovest and Nord-est
MOUNTAIN_MIN_NORTH_M, MOUNTAIN_MIN_SOUTH_M = 600, 700  # ISTAT zone altimetriche: montagna
PEAKS_MIN_M = 2000  # alpine belt above the tree line
RELIEF_TABLE = [
    {"id": FLAT, "name": "Pianura", "rule": "Né collina né montagna: pianure, e altipiani alti ma piatti (scarto di quota sotto i 30 m)."},
    {"id": HILLS, "name": "Collina", "rule": "Deviazione standard della quota nell'esagono ≥ 85 m, oppure quota media ≥ 100 m con "
     "deviazione standard ≥ 30 m."},
    {"id": MOUNTAINS, "name": "Montagna", "rule": f"Quota media ≥ {MOUNTAIN_MIN_NORTH_M} m al Nord e ≥ {MOUNTAIN_MIN_SOUTH_M} m al "
     "Centro-Sud (le soglie delle zone altimetriche ISTAT), oppure deviazione standard della quota ≥ 260 m."},
    {"id": PEAKS, "name": "Alta montagna", "rule": f"Quota media ≥ {PEAKS_MIN_M:,} m: la fascia alpina sopra il limite del bosco."},
]
RELIEF_NOTE = (
    "Dai campioni ETOPO 2022 (30 secondi d'arco, circa 0,9 km; circa "
    f"{round(2.598 * HEX_KM**2 / (0.93 * 0.69))} per esagono), solo quelli con quota ≥ -100 m: golfi e fondali non contano; "
    "se nessun campione è valido si usano tutti. Gli esagoni d'acqua sono sempre pianura. Un esagono collinare o montano "
    "la cui parte bassa (60% dei campioni) è pianura piatta sotto i 400 m scende di una classe (fondovalle)."
)

URBAN_MIN_PCT = 30
BROADLEAF_MAX_M, MIXED_MAX_M = 1000, 1600  # Italian forest belts: broadleaf (Castanetum, low Fagetum), mixed, conifers
COVER = [
    (1, "forest_deciduous", "Bosco di latifoglie", "#4f7a35", [10], f"Copertura arborea (10) prevalente e quota media sotto "
     f"{BROADLEAF_MAX_M:,} m: querceti, castagneti, faggete basse, macchia."),
    (2, "forest_evergreen", "Bosco di conifere", "#2f5a3a", [10], f"Copertura arborea prevalente e quota media ≥ {MIXED_MAX_M:,} m: "
     "abetine, peccete, lariceti."),
    (3, "forest_mixed", "Bosco misto", "#43703f", [10], f"Copertura arborea prevalente e quota media tra {BROADLEAF_MAX_M:,} e "
     f"{MIXED_MAX_M:,} m: faggete e boschi misti di montagna."),
    (4, "scrub", "Arbusteto", "#c9b07a", [20], "Arbusti (20) prevalenti: macchia bassa e garighe."),
    (5, "grassland", "Prateria", "#a9b35a", [30], "Prati e pascoli (30) prevalenti, compresi i pascoli d'alta quota."),
    (6, "pasture", "Pascolo", "#8fb04e", [], "Non disegnato: WorldCover non distingue i pascoli (stanno in prateria o in coltivi)."),
    (7, "cropland", "Coltivi", "#c2b84e", [40], "Coltivi (40) prevalenti: seminativi, risaie, vigneti, frutteti, oliveti."),
    (8, "wetland", "Zona umida", "#4f8a6e", [90, 95], "Zone umide erbacee (90) prevalenti: delta del Po, lagune, paludi."),
    (9, "urban", "Città", "#8a8378", [50], f"Superficie costruita (50) ≥ {URBAN_MIN_PCT}% della terra dell'esagono, qualunque sia "
     "il resto."),
    (10, "barren", "Suolo nudo", "#bfae95", [60, 100], "Suolo nudo o vegetazione rada (60) più muschi e licheni (100) "
     "prevalenti: rocce, ghiaioni, greti, crateri."),
    (11, "ice", "Ghiacciaio", "#e8eef2", [70], "Neve e ghiaccio permanenti (70) prevalenti."),
]
COVER_NOTE = (
    "Da ESA WorldCover 2021 (10 m, letto dalla panoramica 1/16 tenendo un pixel su due: circa 296 m), campionato su un "
    "reticolo dentro ogni esagono italiano. Acqua permanente (80) e pixel senza dato non contano; le quote sono calcolate "
    "sui punti di terra restanti e arrotondate all'intero; la soglia di città si applica alla quota arrotondata. "
    "WorldCover ha una sola classe di bosco, quindi il tipo di bosco segue le fasce altitudinali della vegetazione italiana "
    f"in base alla quota media dell'esagono (latifoglie sotto {BROADLEAF_MAX_M:,} m, misto fino a {MIXED_MAX_M:,} m, conifere "
    "sopra). WorldCover non ha la classe pascolo, quindi il pascolo vale 0 ovunque. La terra estera ha copertura 0 (nessuna)."
)
GROUPS = {
    "forest": (10,), "scrub": (20,), "grassland": (30,), "cropland": (40,),
    "wetland": (90, 95), "barren": (60, 100), "ice": (70,),
}
GROUP_ID = {"scrub": 4, "grassland": 5, "cropland": 7, "wetland": 8, "barren": 10, "ice": 11}
URBAN_ID = 9
PCT = {
    "forest": (10,), "crop": (40,), "pasture": (), "grass": (30,), "shrub": (20,),
    "wetland": (90, 95), "developed": (50,),
}
WC_STEP_KM = 0.296  # one WorldCover sample per kept pixel


def mountain_min(region_fips: str) -> int:
    return MOUNTAIN_MIN_NORTH_M if region_fips in NORTH_REGIONS else MOUNTAIN_MIN_SOUTH_M


def classify_relief(mean: float, std: float, mountain_m: int = MOUNTAIN_MIN_SOUTH_M) -> int:
    if mean >= PEAKS_MIN_M:
        return PEAKS
    if std >= 260 or mean >= mountain_m:
        return MOUNTAINS
    if std >= 85 or (mean >= 100 and std >= 30):
        return HILLS
    return FLAT


def is_valley_floor(samples: list) -> bool:
    """True when the lower 60% of a hex's land samples is flat lowland (within 60 m, under 400 m)."""
    if len(samples) < 6:
        return False
    v = sorted(samples)
    lo = v[: max(3, int(len(v) * 0.6))]
    return lo[-1] < 400 and lo[-1] - lo[0] < 60


def forest_id(elev_m: float) -> int:
    if elev_m < BROADLEAF_MAX_M:
        return 1
    return 3 if elev_m < MIXED_MAX_M else 2


def dominant_cover(counts: Counter, land: int, elev_m: float = 0.0) -> int:
    """Cover id for a hex from its WorldCover class counts (land = points that are not water or no-data)."""
    if not land:
        return 0
    if round(100 * counts[50] / land) >= URBAN_MIN_PCT:
        return URBAN_ID
    best, best_n = None, 0
    for g, codes in GROUPS.items():
        n = sum(counts[c] for c in codes)
        if n > best_n:
            best, best_n = g, n
    if best is None:
        return 0
    if best == "forest":
        return forest_id(elev_m)
    return GROUP_ID[best]


def simplify(points, min_d):
    out = [points[0]]
    for p in points[1:-1]:
        if math.dist(p, out[-1]) >= min_d:
            out.append(p)
    out.append(points[-1])
    return out


def clip_segment(p, q, w, h):
    """Liang–Barsky: the part of segment p→q inside [0,w]×[0,h], or None."""
    (x0, y0), (x1, y1) = p, q
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for pk, qk in ((-dx, x0), (dx, w - x0), (-dy, y0), (dy, h - y0)):
        if pk == 0:
            if qk < 0:
                return None
            continue
        t = qk / pk
        if pk < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return None
    return (x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy)


def clip_polyline(pts, w, h):
    pieces, cur = [], []
    for p, q in zip(pts, pts[1:]):
        seg = clip_segment(p, q, w, h)
        if seg is None:
            if len(cur) >= 2:
                pieces.append(cur)
            cur = []
            continue
        a, b = seg
        if cur and math.dist(cur[-1], a) < 1e-9:
            cur.append(b)
        else:
            if len(cur) >= 2:
                pieces.append(cur)
            cur = [a, b]
        if b != q:
            pieces.append(cur)
            cur = []
    if len(cur) >= 2:
        pieces.append(cur)
    return pieces


def land_runs(pts, is_land, step):
    runs, cur = [], []
    for k, (p, q) in enumerate(zip(pts, pts[1:])):
        n = max(1, math.ceil(math.dist(p, q) / step))
        for j in range(0 if k == 0 else 1, n + 1):
            t = j / n
            pt = (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))
            if is_land(pt):
                cur.append(pt)
            else:
                if len(cur) >= 2:
                    runs.append(cur)
                cur = []
    if len(cur) >= 2:
        runs.append(cur)
    return runs


def join_lines(lines, tol):
    lines = [list(l) for l in lines]
    joined = True
    while joined:
        joined = False
        for a in range(len(lines)):
            for b in range(len(lines)):
                if a == b or not lines[a] or not lines[b]:
                    continue
                la, lb = lines[a], lines[b]
                for la2, lb2 in ((la, lb), (la, lb[::-1]), (la[::-1], lb), (la[::-1], lb[::-1])):
                    if math.dist(la2[-1], lb2[0]) <= tol:
                        lines[a] = la2 + lb2[1:]
                        lines[b] = []
                        joined = True
                        break
        lines = [l for l in lines if l]
    return lines


def hex_lattice(radius: float, step: float) -> list[tuple[float, float]]:
    """Offsets of a square lattice (spacing `step`) that fall inside a pointy-top hex."""
    half_w = SQRT3 / 2 * radius
    n = int(radius // step) + 1
    out = []
    for iy in range(-n, n + 1):
        for ix in range(-n, n + 1):
            x, y = (ix + 0.5) * step, (iy + 0.5) * step
            if abs(x) <= half_w and abs(y) <= radius - abs(x) / SQRT3:
                out.append((x, y))
    return out


def island_centre(rings) -> tuple[float, float]:
    """Area-weighted centroid (lon, lat) of a municipality's largest ring."""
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


def majority(values: list, centre):
    counts = Counter(values)
    top = max(counts.values())
    tied = [v for v in counts if counts[v] == top]
    return centre if centre in tied else tied[0]


def build() -> None:
    bounds = load_interim("istat_confini")
    ne = load_interim("natural_earth")
    etopo = load_interim("etopo")
    wc = load_interim("worldcover")

    states = sorted(bounds["states"], key=lambda s: s["fips"])
    counties = sorted(bounds["counties"], key=lambda c: c["geoid"])
    state_index = {s["fips"]: k for k, s in enumerate(states)}
    county_state = [state_index[c["state_fips"]] for c in counties]

    # Projection: fit Italy with a margin.
    probe = MapProjection(0, 0, 0)
    xs, ys = [], []
    for s in states:
        for ring in s["rings"]:
            for lon, lat in ring:
                x, y = probe._albers(lon, lat)
                xs.append(x)
                ys.append(y)
    proj = MapProjection(min(xs), max(ys), MARGIN)
    width = max(xs) - min(xs) + 2 * MARGIN
    height = max(ys) - min(ys) + 2 * MARGIN
    grid = HexGrid.covering(width, height, HEX_RADIUS)
    print(f"    grid {grid.cols}×{grid.rows} = {grid.size} hexes of {HEX_KM:g} km ({HEX_RADIUS:g} map units, SCALE {SCALE:.3f})")

    def shape(rings):
        return Shape([[proj(lon, lat) for lon, lat in r] for r in rings])

    county_idx = ShapeIndex([shape(c["rings"]) for c in counties], cell_km=8 * SCALE)
    foreign_idx = ShapeIndex([shape(c["rings"]) for c in ne["countries"]], cell_km=50 * SCALE)
    lake_idx = ShapeIndex([shape(l["rings"]) for l in ne["lakes"]], cell_km=20 * SCALE)

    # --- elevation statistics per hex --------------------------------------------------------------
    stats_all = [[0, 0.0, 0.0] for _ in range(grid.size)]
    stats_land = [[0, 0.0, 0.0] for _ in range(grid.size)]
    samples_land = [[] for _ in range(grid.size)]
    below_sea = [0] * grid.size
    below_sum = [0.0] * grid.size
    for r, row in enumerate(etopo["alt"]):
        lat = etopo["lat0"] + r * etopo["dlat"]
        for c, alt in enumerate(row):
            if alt is None:
                continue
            i = grid.cell_at(*proj(etopo["lon0"] + c * etopo["dlon"], lat))
            if i < 0:
                continue
            if alt < 0:
                below_sea[i] += 1
                below_sum[i] += alt
            for st in (stats_all[i], stats_land[i]) if alt >= LAND_MIN_ALT_M else (stats_all[i],):
                st[0] += 1
                st[1] += alt
                st[2] += alt * alt
            if alt >= LAND_MIN_ALT_M:
                samples_land[i].append(alt)

    def sea_share(i):
        return below_sea[i] / stats_all[i][0] if stats_all[i][0] else 0.0

    def mean_std(st):
        n, s1, s2 = st
        if not n:
            return None, None
        m = s1 / n
        return m, math.sqrt(max(0.0, s2 / n - m * m))

    # --- ownership: majority of 7 sample points ---------------------------------------------------
    offsets = [(0.0, 0.0)] + [
        (0.6 * HEX_RADIUS * math.cos(math.radians(60 * k - 30)), 0.6 * HEX_RADIUS * math.sin(math.radians(60 * k - 30)))
        for k in range(6)
    ]
    owner = [WATER] * grid.size
    water = [OCEAN] * grid.size
    county_samples: list[list[int]] = [[] for _ in range(grid.size)]
    for i in range(grid.size):
        cx, cy = grid.center(*grid.col_row(i))
        kinds, comuni = [], []
        for dx, dy in offsets:
            x, y = cx + dx, cy + dy
            if lake_idx.locate(x, y) >= 0:
                kinds.append("lake")
                comuni.append(county_idx.locate(x, y))
            elif (k := county_idx.locate(x, y)) >= 0:
                kinds.append(county_state[k])
                comuni.append(k)
            elif foreign_idx.locate(x, y) >= 0:
                kinds.append(FOREIGN)
                comuni.append(-1)
            else:
                kinds.append("sea")
                comuni.append(-1)
        land = [k for k in kinds if not isinstance(k, str)]
        m_all, _ = mean_std(stats_all[i])
        tidal = kinds[0] == "sea" and m_all is not None and (m_all <= 0 or sea_share(i) >= TIDAL_SEA_SHARE)
        if len(land) * 2 > len(kinds) and not tidal:
            it = [k for k in land if k >= 0]
            n_foreign = len(land) - len(it)
            if len(it) > n_foreign or (len(it) == n_foreign and kinds[0] != FOREIGN):
                owner[i] = majority(it, kinds[0])
                county_samples[i] = comuni
            else:
                owner[i] = FOREIGN
            water[i] = LAND
        else:
            wet = [k for k in kinds if isinstance(k, str)]
            above_sea = m_all is not None and m_all > 0
            lakeish = "lake" in wet and (above_sea or majority(wet, kinds[0] if kinds[0] in wet else "lake") == "lake")
            water[i] = LAKE if lakeish else OCEAN

    # Sliver fix between the ISTAT and Natural Earth outlines.
    slivers = []
    for i in range(grid.size):
        if water[i] != OCEAN:
            continue
        m, _ = mean_std(stats_all[i])
        land_nb = [owner[j] for j in grid.neighbours(i) if water[j] == LAND]
        border = FOREIGN in land_nb and any(o >= 0 for o in land_nb)
        if m is not None and m > 0 and sea_share(i) < TIDAL_SEA_SHARE and (len(land_nb) >= 4 or border):
            slivers.append((i, Counter(land_nb).most_common(1)[0][0]))
    for i, o in slivers:
        owner[i], water[i] = o, LAND
        if o >= 0:
            cx, cy = grid.center(*grid.col_row(i))
            county_samples[i] = [county_idx.locate(cx + dx, cy + dy) for dx, dy in offsets]
    print(f"    {len(slivers)} sliver water hexes turned into land")

    # Small islands: a municipality that no sample point hits (Lampedusa, Capri, Ponza… are smaller than the 4-of-7
    # majority of a hex) turns the SEA hex holding its centre into its own land when that hex has at most
    # ISLAND_MAX_LAND_NEIGHBOURS land neighbours (an island, not a coastal town or a lake shore), so every inhabited
    # small island is on the map. No municipality takes a hex from another. The largest first.
    hit = {k for s in county_samples for k in s if k >= 0}
    islands = []
    for k in sorted((k for k in range(len(counties)) if k not in hit), key=lambda k: -sum(len(r) for r in counties[k]["rings"])):
        lon, lat = island_centre(counties[k]["rings"])
        i = grid.cell_at(*proj(lon, lat))
        if i < 0 or water[i] != OCEAN:  # land already, or a lake (lake shores are not islands)
            continue
        if sum(1 for j in grid.neighbours(i) if water[j] == LAND) > ISLAND_MAX_LAND_NEIGHBOURS:
            continue  # a coastal municipality: keep the coastline as it is
        owner[i], water[i] = county_state[k], LAND
        county_samples[i] = [k] * len(offsets)
        islands.append(counties[k]["name"])
    print(f"    {len(islands)} island municipalities given the water hex at their centre: {', '.join(islands)}")

    # --- municipality of each Italian hex ------------------------------------------------------------
    county = [-1] * grid.size
    borrowed = 0
    for i in range(grid.size):
        smp = county_samples[i]
        if owner[i] >= 0 and (not smp or max(smp) < 0):
            nb = [k for j in grid.neighbours(i) if owner[j] == owner[i] for k in county_samples[j] if k >= 0]
            if nb:
                county_samples[i] = smp = (smp or [-1] * 7)
                smp[0] = Counter(nb).most_common(1)[0][0]
                borrowed += 1
    off_region = 0
    for i, smp in enumerate(county_samples):
        if owner[i] < 0:
            county_samples[i] = []
            continue
        valid = [k for k in smp if k >= 0]
        if not valid:
            continue
        same = [k for k in valid if county_state[k] == owner[i]]
        pool = same or valid
        county[i] = smp[0] if smp[0] in pool else Counter(pool).most_common(1)[0][0]
        off_region += not same
    print(f"    {borrowed} hexes borrowed a neighbour's municipality; {off_region} have none in their own region")

    # --- elevation, water depth classes and relief ----------------------------------------------------
    elev = [0] * grid.size
    relief = [FLAT] * grid.size
    elev_max = [0] * grid.size
    valley_floor = no_elev = 0
    for i in range(grid.size):
        if water[i] == LAND:
            m, sd = mean_std(stats_land[i])
            if m is None:
                m, sd = mean_std(stats_all[i])
                m = None if m is None else max(m, 0.0)
            if m is None:
                no_elev += 1
                continue
            elev[i] = round(m)
            mm = mountain_min(states[owner[i]]["fips"]) if owner[i] >= 0 else MOUNTAIN_MIN_SOUTH_M
            relief[i] = classify_relief(max(m, 0.0), sd, mm)
            if relief[i] in (HILLS, MOUNTAINS) and is_valley_floor(samples_land[i]):
                relief[i] -= 1
                valley_floor += 1
            if samples_land[i]:
                elev_max[i] = max(0, round(max(samples_land[i])))
        else:
            m, _ = mean_std(stats_all[i])
            if m is None:
                no_elev += 1
                elev[i] = -4000
            elif water[i] != LAKE and below_sea[i]:
                elev[i] = round(below_sum[i] / below_sea[i])
            else:
                elev[i] = min(round(m), 0)
            if water[i] == OCEAN:
                near_land = any(water[j] == LAND for j in grid.neighbours(i))
                water[i] = COAST if near_land or elev[i] > COAST_DEPTH_M else OCEAN
    print(f"    {no_elev} hexes without elevation samples; {valley_floor} valley-floor hexes eased one relief class")

    # --- land cover from WorldCover ------------------------------------------------------------------
    rows, legend = wc["rows"], wc["legend"]
    lon0, lat0, px, ncols, nrows = wc["lon0"], wc["lat0"], wc["px"], wc["cols"], len(rows)
    lattice = hex_lattice(HEX_RADIUS, WC_STEP_KM * SCALE)
    cover = [0] * grid.size
    pct = {k: [0] * grid.size for k in PCT}
    no_cover = 0
    for i in range(grid.size):
        if owner[i] < 0:
            continue
        cx, cy = grid.center(*grid.col_row(i))
        counts: Counter = Counter()
        for ox, oy in lattice:
            lon, lat = proj.inverse(cx + ox, cy + oy)
            c, r = round((lon - lon0) / px), round((lat0 - lat) / px)
            if 0 <= c < ncols and 0 <= r < nrows:
                counts[rows[r][c]] += 1
        counts = Counter({legend[ch]: n for ch, n in counts.items()})
        land = sum(n for code, n in counts.items() if code not in (0, 80))
        cover[i] = dominant_cover(counts, land, elev[i])
        if not land:
            no_cover += 1
            continue
        for k, codes in PCT.items():
            pct[k][i] = round(100 * sum(counts[c] for c in codes) / land)
    print(f"    {len(lattice)} WorldCover points per hex; {no_cover} Italian hexes without land-cover samples")

    # --- rivers ------------------------------------------------------------------------------------
    def on_land(pt):
        c = grid.cell_at(*pt)
        return c >= 0 and water[c] == LAND

    by_river: dict[tuple, list] = {}
    for r in ne["rivers"]:
        rank = int(r["rank"] or 10)
        if rank > RIVER_MAX_RANK:
            continue
        line = [proj(lon, lat) for lon, lat in r["line"]]
        if (r.get("featurecla") or "").startswith("Lake Centerline"):
            parts = [run for p in clip_polyline(line, width, height) for run in land_runs(p, on_land, 2.0 * SCALE)]
        else:
            parts = clip_polyline(line, width, height)
        by_river.setdefault((r["name"] or "", rank), []).extend(parts)
    rivers = []
    for (name, rank), parts in by_river.items():
        for piece in join_lines(parts, 0.5 * SCALE):
            if sum(math.dist(a, b) for a, b in zip(piece, piece[1:])) < 1.0 * SCALE:
                continue
            pts = simplify(piece, 4.0 * SCALE / 3)
            if len(pts) >= 2:
                rivers.append({"name": name or None, "rank": rank, "pts": [round(v, 1) for p in pts for v in p]})

    cover_table = [{"id": 0, "key": "none", "name": "Nessuna", "rule": "Acqua, terra estera, o nessun pixel di terra WorldCover."}] + [
        {"id": cid, "key": key, "name": name, "color": color, "worldcover": codes, "rule": rule}
        for cid, key, name, color, codes, rule in COVER
    ]
    tables = {
        "water": WATER_TABLE, "relief": RELIEF_TABLE, "cover": cover_table,
        "notes": {"water": WATER_NOTE, "relief": RELIEF_NOTE, "cover": COVER_NOTE},
    }
    write_web("world.json", {
        "version": 2,
        "grid": grid.to_dict(),
        "width": round(width, 1),
        "height": round(height, 1),
        "margin": MARGIN,
        "projection": proj.to_dict(),
        "owner": owner, "county": county, "elev": elev, "elev_max": elev_max, "water": water,
        "relief": relief, "cover": cover, "pct": pct, "tables": tables,
        "states": [{"fips": s["fips"], "abbr": s["abbr"], "name": s["name"]} for s in states],
        "counties": [{"geoid": c["geoid"], "name": c["name"], **({"name_alt": c["name_alt"]} if c.get("name_alt") else {})}
                     for c in counties],
        "rivers": rivers,
    })
    save_interim("_world", {
        "grid": grid.to_dict(),
        "projection": proj.to_dict(),
        "owner": owner,
        "county": county,
        "county_samples": county_samples,
        "states": [s["fips"] for s in states],
        "counties": [c["geoid"] for c in counties],
        "water": water,
        "cover": cover,
        "pct": pct,
    })
