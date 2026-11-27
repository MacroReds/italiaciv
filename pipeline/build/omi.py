"""OMI values per municipality: zones weighted by the residents of the census sections inside them.

Reads the OMI zones (``ade_omi``: outline + purchase and rent ranges for Abitazioni civili in stato normale) and the
2021 census sections (``istat_sezioni``: residents and an interior point, on the 2025 municipal codes) and writes the
interim ``_omi`` that the economy of cities, regions and nation and counties.json read (``comuni.Comuni.omi``).

1. A section belongs to the zone that contains its interior point. The municipality of the section stays the 2025
   code of ISTAT; the OMI municipal code is never used to join, only to cross-check (Sardinia was renumbered in 2026).
   If several zones contain the point, in this order: a zone whose own municipality is the section's, a zone with a
   value, the zone with the smaller bounding box. The "own municipality" of a zone is the 2025 code most of its
   sections have (the OMI code itself if no section falls inside).
2. A section that falls in no zone (the outlines are generalised, and in some municipalities they cover only the
   town) goes to the nearest zone of its own municipality if that is closer than NEAREST_M metres; otherwise it has no
   zone. Residents of such sections are counted and reported, and are NOT covered.
3. A zone is worth the midpoint of its range: (min + max) / 2, for purchase (€/m²) and rent (€/m² per month) apart.
   A zone with no value (no abitazioni civili normali, or an empty/zero bound) gives no value, and is never replaced
   by another zone's.
4. A municipality is worth the mean of its zones' values weighted by the residents (census 2021) of the sections
   assigned to them: sum(value × residents) / sum(residents in zones that have the value). Sections with 0 or unknown
   residents weigh nothing. Residents only in zones without value → ``null``. Coverage = residents in zones with
   the value ÷ all residents of the municipality.
5. Provinces, regions and the nation: sum(value × residents) / sum(covered residents) over their municipalities,
   i.e. the same weights, municipalities without any covered resident simply not in the mean (see comuni.Omi).

Interim form (``data/interim/_omi.json``): ``comuni[code] = [residents, home_num, home_den, rent_num, rent_den]``:
residents of the municipality (sum of the sections that have a figure), and for purchase and rent the numerator
sum(midpoint × residents) and denominator sum(residents) over the covered sections. ``null`` num/den when no zone of
the municipality has the value at all.
"""

from __future__ import annotations

import math
import time
from collections import Counter, defaultdict

from ..core.geo import Shape
from ..core.store import load_interim, save_interim
from ..sources.ade_omi import decode_ring

REQUIRES = ["ade_omi", "istat_sezioni", "istat_confini"]
PRODUCES = ["_omi"]

CELL = 0.01  # degrees (~1 km) of the grid that buckets the sections
NEAREST_M = 500.0  # a section outside every zone is given to the nearest zone of its municipality within this distance
M_PER_DEG = 111_195.0  # metres per degree of latitude (and of longitude at the equator): spherical Earth, 6,371 km


def midpoint(lo, hi):
    return None if lo is None or hi is None else (lo + hi) / 2


def dist_to_rings_m(lon: float, lat: float, rings: list[list[tuple[float, float]]]) -> float:
    """Distance in metres from a point to the outline of a zone (nearest point of any ring's segments), on a local
    plane (east-west degrees scaled by cos(latitude)). inf for no rings."""
    k = math.cos(math.radians(lat))
    best = math.inf
    for r in rings:
        for (ax, ay), (bx, by) in zip(r, r[1:]):
            dx, dy = (bx - ax) * k, by - ay
            px, py = (lon - ax) * k, lat - ay
            seg = dx * dx + dy * dy
            t = 0.0 if seg == 0 else max(0.0, min(1.0, (px * dx + py * dy) / seg))
            d = (px - t * dx) ** 2 + (py - t * dy) ** 2
            if d < best:
                best = d
    return math.sqrt(best) * M_PER_DEG


def assign_sections(shapes, pts: list[tuple[float, float]]) -> list[list[int]]:
    """For each point, the indexes of the shapes that contain it. `shapes` is an iterable of Shape (consumed one at
    a time: the 16 million vertices of the OMI zones are never all in memory)."""
    grid: dict[tuple[int, int], list[int]] = defaultdict(list)
    for i, (lon, lat) in enumerate(pts):
        grid[(math.floor(lon / CELL), math.floor(lat / CELL))].append(i)
    hits: list[list[int]] = [[] for _ in pts]
    for zi, shape in enumerate(shapes):
        x0, y0, x1, y1 = shape.bbox
        for gx in range(math.floor(x0 / CELL), math.floor(x1 / CELL) + 1):
            for gy in range(math.floor(y0 / CELL), math.floor(y1 / CELL) + 1):
                for i in grid.get((gx, gy), ()):
                    lon, lat = pts[i]
                    if x0 <= lon <= x1 and y0 <= lat <= y1 and shape.contains(lon, lat):
                        hits[i].append(zi)
    return hits


def weighted(values_and_weights) -> tuple[float, float] | None:
    """(sum of value × weight, sum of weight) over the pairs with a value and a weight > 0; None if no weight."""
    num = den = 0.0
    for v, w in values_and_weights:
        if v is not None and w:
            num += v * w
            den += w
    return (num, den) if den else None


def build() -> None:
    t0 = time.time()
    omi = load_interim("ade_omi")
    sez = load_interim("istat_sezioni")
    codes_2025 = {c["geoid"] for c in load_interim("istat_confini")["counties"]}
    col = {c: i for i, c in enumerate(omi["columns"])}
    scol = {c: i for i, c in enumerate(sez["columns"])}

    rows = sez["rows"]
    n_sez = len(rows)
    com_of = [r[scol["com"]] for r in rows]
    pop_of = [r[scol["pop"]] for r in rows]
    has_point = [r[scol["lon"]] is not None for r in rows]
    idx = [i for i in range(n_sez) if has_point[i]]
    pts = [(rows[i][scol["lon"]], rows[i][scol["lat"]]) for i in idx]

    raw_zones = omi["zones"]

    def shape_of(zi: int) -> Shape:
        return Shape([decode_ring(r) for r in raw_zones[zi][col["rings"]]])

    zones = []

    def shapes():
        for zi, z in enumerate(raw_zones):
            shape = shape_of(zi)
            x0, y0, x1, y1 = shape.bbox
            zones.append({
                "id": z[col["id"]], "omi": z[col["com_omi"]],
                "home": midpoint(z[col["home_min"]], z[col["home_max"]]),
                "rent": midpoint(z[col["rent_min"]], z[col["rent_max"]]),
                "bbox": shape.bbox, "area": (x1 - x0) * (y1 - y0),
            })
            yield shape

    print(f"    {len(raw_zones)} zone OMI, {n_sez} sezioni ({len(pts)} con punto): assegnazione per geometria …")
    hits = assign_sections(shapes(), pts)
    print(f"    punti assegnati in {time.time() - t0:.0f}s")

    # --- the municipality of each zone: the 2025 code most of its sections have --------------------------------
    votes: list[Counter] = [Counter() for _ in zones]
    for h, i in zip(hits, idx):
        for zi in h:
            votes[zi][com_of[i]] += 1
    for zi, z in enumerate(zones):
        if votes[zi]:
            z["com"] = votes[zi].most_common(1)[0][0]
        else:
            z["com"] = z["omi"] if z["omi"] in codes_2025 else None

    # --- each section: its zone (or none) ------------------------------------------------------------------------
    zone_of: dict[int, int] = {}
    unassigned: list[int] = []
    for h, i in zip(hits, idx):
        if not h:
            unassigned.append(i)
            continue
        com = com_of[i]
        zone_of[i] = min(h, key=lambda zi: (zones[zi]["com"] != com, zones[zi]["home"] is None
                                            and zones[zi]["rent"] is None, zones[zi]["area"], zi))
    contained = len(zone_of)

    by_com: dict[str, list[int]] = defaultdict(list)
    for zi, z in enumerate(zones):
        if z["com"]:
            by_com[z["com"]].append(zi)
    near_assigned = 0
    still_out: list[int] = []
    ring_cache: dict[int, list] = {}
    cache_com = None
    for i in sorted(unassigned, key=lambda i: com_of[i]):
        if com_of[i] != cache_com:  # outlines are decoded again, one municipality at a time
            ring_cache, cache_com = {}, com_of[i]
        lon, lat = rows[i][scol["lon"]], rows[i][scol["lat"]]
        kx = math.cos(math.radians(lat))
        pad_y = NEAREST_M / M_PER_DEG
        pad_x = pad_y / kx
        best = None
        for zi in by_com.get(com_of[i], ()):
            x0, y0, x1, y1 = zones[zi]["bbox"]
            if not (x0 - pad_x <= lon <= x1 + pad_x and y0 - pad_y <= lat <= y1 + pad_y):
                continue
            if zi not in ring_cache:
                ring_cache[zi] = shape_of(zi).rings
            d = dist_to_rings_m(lon, lat, ring_cache[zi])
            if d <= NEAREST_M and (best is None or d < best[0]):
                best = (d, zi)
        if best:
            zone_of[i] = best[1]
            near_assigned += 1
        else:
            still_out.append(i)
    print(f"    sezioni fuori zona: {len(unassigned)}; al più vicino entro {NEAREST_M:.0f} m: {near_assigned}; "
          f"senza zona: {len(still_out)} ({time.time() - t0:.0f}s)")

    # --- cross-check with the OMI municipal codes ------------------------------------------------------------------
    disc_sez = disc_pop = 0
    disc_pairs: Counter = Counter()
    for i, zi in zone_of.items():
        o = zones[zi]["omi"]
        if o is not None and o != com_of[i]:
            disc_sez += 1
            disc_pop += pop_of[i] or 0
            disc_pairs[(o, com_of[i])] += 1
    cross = [i for i, zi in zone_of.items() if zones[zi]["com"] != com_of[i]]
    omi_codes = {z["omi"] for z in zones if z["omi"]}
    omi_not_2025 = sorted(omi_codes - codes_2025)
    codes_2025_without_omi = sorted(codes_2025 - omi_codes)
    zone_com_differs = sum(1 for z in zones if z["com"] and z["omi"] and z["com"] != z["omi"])
    # OMI code → the 2025 codes its zones landed in, for the renumbered ones (codes absent in 2025)
    renumbered = defaultdict(Counter)
    for z in zones:
        if z["omi"] in omi_not_2025 and z["com"]:
            renumbered[z["omi"]][z["com"]] += 1

    # --- weighted means per municipality ----------------------------------------------------------------------------
    total_pop: Counter = Counter()
    num = {"home": Counter(), "rent": Counter()}
    den = {"home": Counter(), "rent": Counter()}
    seen_val = {"home": set(), "rent": set()}
    for i in range(n_sez):
        p = pop_of[i]
        if p is None:
            continue
        total_pop[com_of[i]] += p
        zi = zone_of.get(i)
        if zi is None:
            continue
        for k in ("home", "rent"):
            v = zones[zi][k]
            if v is not None:
                seen_val[k].add(com_of[i])
                if p:
                    num[k][com_of[i]] += v * p
                    den[k][com_of[i]] += p
    comuni = {}
    for c in sorted(codes_2025):
        comuni[c] = [total_pop.get(c, 0)] + [x for k in ("home", "rent") for x in (
            (round(num[k][c], 3), den[k][c]) if c in seen_val[k] else (None, None))]
    pop_all = sum(total_pop.values())

    def covered(k):
        return sum(den[k].values())

    def with_value(k):
        return sum(1 for c in codes_2025 if den[k][c] > 0)

    def no_zone_pop(lst):
        return sum(pop_of[i] or 0 for i in lst)

    out_zone = [i for i in range(n_sez) if i not in zone_of]
    stats = {
        "zones": len(zones),
        "zones_with_home": sum(1 for z in zones if z["home"] is not None),
        "zones_with_rent": sum(1 for z in zones if z["rent"] is not None),
        "sections": n_sez,
        "sections_without_point": n_sez - len(pts),
        "residents_census_2021": pop_all,
        "sections_in_a_zone": contained,
        "sections_outside_zones": len(unassigned),
        "sections_outside_zones_residents": no_zone_pop(unassigned),
        "sections_to_nearest_zone": near_assigned,
        "sections_to_nearest_zone_residents": no_zone_pop([i for i in unassigned if i in zone_of]),
        "sections_without_zone": len(out_zone),
        "sections_without_zone_residents": no_zone_pop(out_zone),
        "residents_covered_home": covered("home"),
        "residents_covered_rent": covered("rent"),
        "coverage_home": round(covered("home") / pop_all, 4),
        "coverage_rent": round(covered("rent") / pop_all, 4),
        "municipalities": len(codes_2025),
        "municipalities_with_home": with_value("home"),
        "municipalities_with_rent": with_value("rent"),
        "sections_in_zone_of_other_municipality": len(cross),
        "residents_in_zone_of_other_municipality": no_zone_pop(cross),
        "sections_in_zone_of_other_omi_code": disc_sez,
        "residents_in_zone_of_other_omi_code": disc_pop,
        "omi_codes_not_in_2025": omi_not_2025,
        "omi_codes_not_in_2025_count": len(omi_not_2025),
        "municipalities_2025_without_omi_code": len(codes_2025_without_omi),
        "zones_whose_municipality_differs_from_omi_code": zone_com_differs,
        "top_code_pairs_omi_vs_2025": [[o, c, n] for (o, c), n in disc_pairs.most_common(10)],
        "seconds": round(time.time() - t0),
    }
    save_interim("_omi", {"comuni": comuni, "stats": stats, "columns": ["residents", "home_num", "home_den", "rent_num",
                                                                       "rent_den"],
                          "year": omi["year"], "semester": omi["semester"]}, vintage=omi.get("vintage"))
    print(f"    {stats['municipalities_with_home']}/{len(codes_2025)} comuni con valore case, "
          f"{stats['municipalities_with_rent']} con affitto; residenti coperti: casa {stats['coverage_home']:.1%}, "
          f"affitto {stats['coverage_rent']:.1%}; discordanze di codice: {disc_sez} sezioni, "
          f"{len(omi_not_2025)} codici OMI non nel 2025")
