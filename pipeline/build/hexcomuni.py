"""Quali comuni cadono in ogni esagono di terra, e quanti ettari ne occupa ciascuno.

`world.json` assegna a ogni esagono un solo comune (quello del centro, o il più frequente nei sette punti): qui c'è
l'elenco completo, per intersezione geometrica tra l'esagono e i confini ISTAT (versione generalizzata, 1/1/2025).
Nessun dato nuovo: solo geometria.

Regola di scelta (scritta anche nel file): un comune è elencato in un esagono se lì occupa almeno MIN_HA ettari, oppure
almeno MIN_SHARE del proprio territorio. Sotto, la differenza è dello stesso ordine della generalizzazione dei confini.

I pochi comuni che cadono solo in esagoni di mare o esteri (Atrani, Campione d'Italia…) non toccano esagoni cliccabili:
stanno in `vicini`, sotto l'esagono di terra italiana che counties.json già usa per mostrarli (`cell`), senza ettari.
"""

from __future__ import annotations

import json
from pathlib import Path

from ..core.geo import MapProjection
from ..core.hexgrid import SQRT3, HexGrid
from ..core.paths import WEB_DATA
from ..core.store import load_interim, write_web

REQUIRES = ["_world", "istat_confini", "counties.json"]
PRODUCES = ["hexcomuni.json"]

MIN_HA = 10
MIN_SHARE = 0.10
RULE = (f"Un comune è elencato in un esagono se vi occupa almeno {MIN_HA} ettari o almeno il {MIN_SHARE:.0%} della "
        "propria superficie; gli altri frammenti sono dell'ordine della generalizzazione dei confini ISTAT.")

Point = tuple[float, float]


def hex_corners(cx: float, cy: float, radius: float) -> list[Point]:
    """I sei vertici (punta in alto), in ordine."""
    w = SQRT3 * radius / 2
    h = radius / 2
    return [(cx, cy - radius), (cx + w, cy - h), (cx + w, cy + h), (cx, cy + radius), (cx - w, cy + h), (cx - w, cy - h)]


def clipped_area(ring: list[Point], convex: list[Point]) -> float:
    """Area con segno di ring ∩ convex (Sutherland–Hodgman). I lati degeneri che l'algoritmo lascia sui poligoni
    concavi non hanno area, quindi il totale è esatto; i buchi hanno segno opposto al contorno e si sottraggono."""
    pts = ring
    n = len(convex)
    for k in range(n):
        ax, ay = convex[k]
        bx, by = convex[(k + 1) % n]
        ex, ey = bx - ax, by - ay
        out: list[Point] = []
        px, py = pts[-1]
        pd = ex * (py - ay) - ey * (px - ax)
        for x, y in pts:
            d = ex * (y - ay) - ey * (x - ax)
            if (d >= 0) != (pd >= 0):
                t = pd / (pd - d)
                out.append((px + t * (x - px), py + t * (y - py)))
            if d >= 0:
                out.append((x, y))
            px, py, pd = x, y, d
        if not out:
            return 0.0
        pts = out
    return signed_area(pts)


def signed_area(ring: list[Point]) -> float:
    a = 0.0
    x0, y0 = ring[-1]
    for x, y in ring:
        a += x0 * y - x * y0
        x0, y0 = x, y
    return a / 2


def cells_touching(grid: HexGrid, ring: list[Point]):
    """Indici degli esagoni il cui rettangolo tocca quello dell'anello."""
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w, h = SQRT3 * grid.radius, 1.5 * grid.radius
    for row in range(max(0, int((y0 - grid.radius) // h)), min(grid.rows - 1, int((y1 + grid.radius) // h) + 1) + 1):
        if abs(row * h - (y0 + y1) / 2) > (y1 - y0) / 2 + grid.radius:
            continue
        off = 0.5 * (row & 1)
        for col in range(max(0, int((x0 - w / 2) / w - off)), min(grid.cols - 1, int((x1 + w / 2) / w - off) + 1) + 1):
            if abs(w * (col + off) - (x0 + x1) / 2) <= (x1 - x0) / 2 + w / 2:
                yield grid.index(col, row)


def comune_areas(grid: HexGrid, rings: list[list[Point]]) -> dict[int, float]:
    """Cella → area (unità mappa²) del comune nella cella. L'orientamento del file (contorno e buchi opposti) si
    conserva nella proiezione: basta il valore assoluto della somma."""
    out: dict[int, float] = {}
    for ring in rings:
        for cell in cells_touching(grid, ring):
            a = clipped_area(ring, hex_corners(*grid.center(*grid.col_row(cell)), grid.radius))
            if a:
                out[cell] = out.get(cell, 0.0) + a
    sign = -1 if sum(out.values()) < 0 else 1
    return {c: a * sign for c, a in out.items()}


def keep(ha: float, total_ha: float) -> bool:
    return ha >= MIN_HA or (total_ha > 0 and ha >= MIN_SHARE * total_ha)


def build() -> None:
    world = load_interim("_world")
    conf = load_interim("istat_confini")
    proj, grid, owner = MapProjection(**world["projection"]), HexGrid(**world["grid"]), world["owner"]
    by_geoid = {c["geoid"]: c for c in conf["counties"]}
    ct = json.loads((WEB_DATA / "counties.json").read_text(encoding="utf-8"))
    ig, ic = ct["columns"].index("geoid"), ct["columns"].index("cell")
    near_cell = {r[ig]: r[ic] for r in ct["rows"]}
    vicini: dict[str, list[int]] = {}
    to_ha = 100 / proj.scale ** 2
    cells: dict[int, list[tuple[int, int]]] = {}
    worst, fuori = (0.0, ""), []
    for k, g in enumerate(world["counties"]):
        c = by_geoid[g]
        areas = comune_areas(grid, [[proj(lon, lat) for lon, lat in r] for r in c["rings"]])
        total = sum(areas.values()) * to_ha
        err = abs(total / (100 * c["area_km2"]) - 1)
        if err > worst[0]:
            worst = (err, c["name"])
        listed = False
        for cell, a in areas.items():
            ha = a * to_ha
            if owner[cell] >= 0 and keep(ha, total):
                cells.setdefault(cell, []).append((k, max(1, round(ha))))
                listed = True
        if not listed:
            fuori.append(c["name"])
            if near_cell.get(g) is not None:
                vicini.setdefault(str(near_cell[g]), []).append(k)
    out = {}
    for cell in sorted(cells):
        out[str(cell)] = [v for pair in sorted(cells[cell], key=lambda p: (-p[1], p[0])) for v in pair]
    write_web("hexcomuni.json", {
        "vintage": f"Confini ISTAT, {conf['date']}",
        "source": "istat_confini", "rule": RULE, "unit": "ha", "cells": out,
        "vicini": vicini,
    })
    n = sum(len(v) // 2 for v in out.values())
    land = sum(1 for o in owner if o >= 0)
    print(f"    {len(out)} esagoni su {land} di terra, {n} coppie esagono–comune ({n / max(1, len(out)):.1f} a esagono); "
          f"scarto massimo di superficie {worst[0]:.2%} ({worst[1]}); comuni solo in esagoni di mare o esteri: {fuori}; "
          f"esagoni di terra senza comuni: {land - len(out)}")


# --- check --------------------------------------------------------------------------------------------


def check(web_dir) -> list[tuple[str, str]]:
    """Controlli su hexcomuni.json per `pipeline check`: (livello, messaggio)."""
    def load(name):
        p = Path(web_dir) / name
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    doc, w = load("hexcomuni.json"), load("world.json")
    if doc is None or w is None:
        return []
    out: list[tuple[str, str]] = []
    n_com, owner, county = len(w["counties"]), w["owner"], w["county"]
    grid, scale = w["grid"], w["projection"]["scale"]
    hex_ha = 1.5 * SQRT3 * grid["radius"] ** 2 / scale ** 2 * 100
    bad, over, seen, missing_main = [], [], set(), []
    for key, v in doc["cells"].items():
        cell = int(key)
        ids, ha = v[::2], v[1::2]
        if len(v) % 2 or not v or not 0 <= cell < len(owner) or owner[cell] < 0 or len(set(ids)) != len(ids) \
                or any(not 0 <= k < n_com for k in ids) or any(a <= 0 for a in ha) or ha != sorted(ha, reverse=True):
            bad.append(cell)
            continue
        if sum(ha) > hex_ha * 1.02:
            over.append(cell)
        seen.update(ids)
        if county[cell] >= 0 and county[cell] not in ids:
            missing_main.append(cell)
    for key, ids in doc["vicini"].items():
        if not 0 <= int(key) < len(owner) or owner[int(key)] < 0 or any(not 0 <= k < n_com or k in seen for k in ids):
            bad.append(int(key))
        seen.update(ids)
    land = sum(1 for o in owner if o >= 0)
    lost = [w["counties"][k]["name"] for k in range(n_com) if k not in seen]
    if bad:
        out.append(("FAIL", f"hexcomuni.json: celle malformate {bad[:5]}"))
    if over:
        out.append(("FAIL", f"hexcomuni.json: {len(over)} esagoni con più superficie comunale dell'esagono ({over[:5]})"))
    if lost:
        out.append(("FAIL", f"hexcomuni.json: {len(lost)} comuni in nessun esagono ({lost[:5]})"))
    if missing_main:
        out.append(("WARN" if len(missing_main) > 0.01 * land else "NOTE",
                    f"hexcomuni.json: in {len(missing_main)} esagoni il comune di world.json non è nell'elenco"))
    if not (bad or over or lost):
        out.append(("PASS", f"hexcomuni.json: {len(doc['cells'])} esagoni su {land} di terra, tutti i {n_com} comuni presenti"))
    return out
