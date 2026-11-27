"""Census sections of the 2021 permanent census, with resident population and an interior point, all of Italy.

Source: ISTAT "Basi territoriali e variabili censuarie", 2021 edition, one archive per region
(``R01_21.zip`` ... ``R20_21.zip``, WGS84 / UTM 32N). The shapefile's attribute table already carries the census
variables of the section (``POP21`` residents, ``FAM21``, ``ABI21``, ``EDI21``), so the separate "variabili
censuarie" download (esploradati.istat.it, usually unreachable) is NOT needed: the population comes from the same
file as the geometry, and the two cannot disagree.

Purpose: weigh by population the OMI zones inside each municipality. Each section is assigned to the OMI zone that
contains its interior point (a later builder does that); so this interim keeps, per section, only what that needs.

Interim form (``data/interim/istat_sezioni.json``), compact (columns + rows)::

    "columns": ["sez", "com", "pop", "lon", "lat", "area_m2"],
    "rows": [["0900010000001", "090001", 293, 8.12345, 40.12345, 62042], ...]

* ``sez``: ``SEZ21_ID`` of ISTAT, 13 digits = the 2021 municipal code PRO_COM_T (6) + the section number (7).
  Unique over Italy (checked). Its first six digits are the municipality as published in 2021.
* ``com``: the municipality on 1 January 2025 (PRO_COM_T, 6 digits): the project's reference boundaries.
* ``pop``: residents at the census (``POP21``, persons). ``null`` when the file leaves it empty (never 0); a
  section with ``0`` published residents is 0.
* ``lon``, ``lat``: a point INSIDE the polygon, 5 decimals (~1 m). The centroid when it lies inside; otherwise the
  midpoint of the longest horizontal segment inside the polygon, cut at the mid-height of its bounding box (then,
  if that line misses the polygon, at other heights). Computed in UTM metres, then projected. ``null`` only if the
  file has no geometry for the section.
* ``area_m2``: ``SHAPE_Area`` of the shapefile (UTM 32N m², rounded to a whole square metre).

Codes. The sections carry the 2021 municipal codes; they are brought to the 2025 codes with the bridge of
``istat_codici`` (``transitions["2021"]``): a code absent from the table is unchanged; a code merged or recoded
moves whole to the 2025 code the table gives. For a SPLIT code (Trapani → Trapani + Misiliscemi: the 2025 codes
the table lists for it) the municipality cannot be known from the code, so each of its sections is located with a
point-in-polygon test on the 2025 boundaries of ``istat_confini`` (interim), among the 2025 codes the table gives
for that old code; if the generalised border leaves the point out of all of them, the nearest of them (distance to
the outline's vertices) is taken and the case is counted in ``coverage.nearest_fallback``. Only sections of split
codes are located this way; every other section is mapped by code alone.

Measured outcome: the only split code of the 2021 bridge is Trapani (081021). The 2021 section file is already
post-split (Misiliscemi 081025 has its own 290 sections), and all 1,140 sections coded 081021 fall inside Trapani:
the point-in-polygon test and the code agree, the test is a safeguard. 14 other old codes (mergers of 2022-2025)
move whole, 438 sections in all.

Checks in ``process`` (``ValueError`` on failure): section codes unique; shapefile and table have the same number of
records; every 2025 code of the table of codes exists in ``istat_confini``; the total of the published populations
is within 0.5% of the resident population of ISTAT's demographic balance at 31 December 2021 (= 1 January 2022,
``istat_popolazione.series["2022"]``: the census date); all 7,896 municipalities of 2025 have at least one section.
"""

from __future__ import annotations

import math
import zipfile

from ..core.geo import Shape, ShapeIndex, ring_contains, utm_to_lonlat
from ..core.paths import INTERIM
from ..core.shapefile import read_dbf, read_polygons
from ..core.source import Source, SourceInfo
from ..core.store import load_interim

BASE = "https://www.istat.it/storage/cartografia/basi_territoriali/2021"
REGIONS = [f"{n:02d}" for n in range(1, 21)]
TOLERANCE = 0.005  # total population vs ISTAT's: ±0.5%
EXPECTED_COMUNI = 7896
COLUMNS = ["sez", "com", "pop", "lon", "lat", "area_m2"]


def file_name(reg: str) -> str:
    return f"R{reg}_21.zip"


def url(reg: str) -> str:
    return f"{BASE}/{file_name(reg)}"


# ---------------------------------------------------------------------------------------------------- geometry

def _signed_area_centroid(rings: list[list[tuple[float, float]]]) -> tuple[float, tuple[float, float] | None]:
    """(sum of signed ring areas, centroid of the whole polygon). In ESRI shapefiles outer rings run clockwise
    and holes counter-clockwise, so the signed sum already subtracts the holes."""
    a_tot = cx = cy = 0.0
    for r in rings:
        a = sx = sy = 0.0
        for k in range(len(r) - 1):
            x0, y0 = r[k]
            x1, y1 = r[k + 1]
            cross = x0 * y1 - x1 * y0
            a += cross
            sx += (x0 + x1) * cross
            sy += (y0 + y1) * cross
        a_tot += a
        cx += sx
        cy += sy
    if abs(a_tot) < 1e-9:
        return 0.0, None
    return a_tot / 2, (cx / (3 * a_tot), cy / (3 * a_tot))


def _inside(rings: list[list[tuple[float, float]]], x: float, y: float) -> bool:
    """Even-odd rule over all the rings (holes included)."""
    inside = False
    for r in rings:
        if ring_contains(r, x, y):
            inside = not inside
    return inside


def _longest_chord(rings: list[list[tuple[float, float]]], y: float) -> tuple[float, float] | None:
    """(x_start, x_end) of the longest segment of the horizontal line at height `y` that lies inside the polygon."""
    xs = []
    for r in rings:
        for k in range(len(r) - 1):
            x0, y0 = r[k]
            x1, y1 = r[k + 1]
            if (y0 > y) != (y1 > y):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    xs.sort()
    best = None
    for k in range(0, len(xs) - 1, 2):
        if best is None or xs[k + 1] - xs[k] > best[1] - best[0]:
            best = (xs[k], xs[k + 1])
    return best


# heights of the scanline as fractions of the bounding box, tried in this order (the first is the mid-height)
SCAN_FRACTIONS = [0.5, 0.45, 0.55, 0.4, 0.6, 0.35, 0.65, 0.3, 0.7, 0.25, 0.75, 0.2, 0.8, 0.15, 0.85, 0.1, 0.9]


def interior_point(rings: list[list[tuple[float, float]]]) -> tuple[float, float] | None:
    """A point inside the polygon (planar coordinates): the centroid if it is inside, otherwise the midpoint of the
    longest inside segment of the horizontal line through the middle of the bounding box (other heights if that
    one finds nothing). None for an empty or degenerate geometry."""
    rings = [r for r in rings if len(r) >= 4]
    if not rings:
        return None
    _, c = _signed_area_centroid(rings)
    if c is not None and _inside(rings, *c):
        return c
    ys = [p[1] for r in rings for p in r]
    y0, y1 = min(ys), max(ys)
    for f in SCAN_FRACTIONS:
        chord = _longest_chord(rings, y0 + f * (y1 - y0))
        if chord and chord[1] > chord[0]:
            return ((chord[0] + chord[1]) / 2, y0 + f * (y1 - y0))
    return None


# ---------------------------------------------------------------------------------------------------- codes

class Raccordo:
    """Bring 2021 municipal codes to the 2025 ones (see the module docstring)."""

    def __init__(self, table: dict, shapes_2025: dict[str, Shape]):
        self.table = table
        self.shapes = shapes_2025
        self.nearest_fallback = 0
        self.located = 0

    def _nearest(self, candidates: list[str], lon: float, lat: float) -> str:
        def dist(code: str) -> float:
            return min(math.hypot(x - lon, y - lat) for r in self.shapes[code].rings for x, y in r)
        return min(candidates, key=dist)

    def com_2025(self, code: str, point: tuple[float, float] | None) -> str | None:
        """2025 code for a section of the 2021 municipality `code`; None when it cannot be told."""
        t = self.table.get(code)
        if t is None:
            return code
        if t["type"] == "unmapped":
            return None
        if t["type"] != "split":
            return t["to"][0][0]
        candidates = [c for c, _ in t["to"] if c in self.shapes]
        if point is None or not candidates:
            return None
        self.located += 1
        lon, lat = point
        for c in candidates:
            if self.shapes[c].contains(lon, lat):
                return c
        self.nearest_fallback += 1
        return self._nearest(candidates, lon, lat)


# ---------------------------------------------------------------------------------------------------- source

def _member(z: zipfile.ZipFile, ext: str) -> str:
    found = [n for n in z.namelist() if n.upper().endswith(f"_WGS84.{ext.upper()}") and "/SHP/" in "/" + n.upper()]
    if len(found) != 1:
        raise ValueError(f"expected one .{ext} in SHP/, found {found}")
    return found[0]


def read_region(path) -> tuple[list[dict], list[list[list[tuple[float, float]]]]]:
    """(dbf rows, polygons in UTM metres) of a regional archive."""
    with zipfile.ZipFile(path) as z:
        _, rows = read_dbf(z.read(_member(z, "dbf")))
        geos = list(read_polygons(z.read(_member(z, "shp"))))
    if len(rows) != len(geos):
        raise ValueError(f"{path}: {len(rows)} dbf records but {len(geos)} shapes")
    return rows, geos


def _int_or_none(raw: str) -> int | None:
    raw = (raw or "").strip()
    return int(float(raw)) if raw else None


def section_row(row: dict, geo, raccordo: Raccordo) -> tuple[list, str]:
    """One output row from a dbf record and its UTM rings. Returns (row, 2021 municipal code)."""
    com21 = row["PRO_COM"].zfill(6)
    sez = row["SEZ21_ID"].zfill(13)
    if sez[:6] != com21:
        raise ValueError(f"section {sez} does not belong to municipality {com21}")
    pt = interior_point(geo)
    lonlat = None
    if pt is not None:
        lon, lat = utm_to_lonlat(*pt)
        lonlat = (round(lon, 5), round(lat, 5))
    com = raccordo.com_2025(com21, lonlat)
    area = (row.get("SHAPE_Area") or "").strip()
    return [sez, com, _int_or_none(row["POP21"]), lonlat[0] if lonlat else None, lonlat[1] if lonlat else None,
            int(round(float(area))) if area else None], com21


class IstatSezioni(Source):
    info = SourceInfo(
        id="istat_sezioni",
        title="Sezioni di censimento 2021: popolazione residente e punto interno",
        publisher="ISTAT, Istituto nazionale di statistica",
        homepage="https://www.istat.it/notizia/basi-territoriali-e-variabili-censuarie/",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat; geometrie ridotte a un punto interno per sezione",
        description="Basi territoriali 2021 (sezioni di censimento, shapefile WGS84 / UTM 32N, una per regione) con la "
        "popolazione residente al censimento permanente (campo POP21). Per ogni sezione: codice, comune 2025, "
        "residenti, un punto dentro il poligono e l'area. Serve a pesare per popolazione le zone OMI di ogni comune.",
        used_for=["Pesi di popolazione per le zone OMI dentro ogni comune"],
    )

    def fetch(self, force=False):
        for reg in REGIONS:
            self.download(url(reg), file_name(reg), force=force, expect_binary=True)

    def process(self):
        codici = load_interim("istat_codici")["transitions"]["2021"]
        confini = load_interim("istat_confini")["counties"]
        codes_2025 = [c["geoid"] for c in confini]
        if len(codes_2025) != EXPECTED_COMUNI:
            raise ValueError(f"istat_confini has {len(codes_2025)} municipalities, expected {EXPECTED_COMUNI}")
        # the 2025 outlines are needed only for the municipalities a split code can land in
        split_targets = {c for t in codici.values() if t["type"] == "split" for c, _ in t["to"]}
        shapes = {c["geoid"]: Shape(c["rings"]) for c in confini if c["geoid"] in split_targets}
        raccordo = Raccordo(codici, shapes)
        bad_targets = sorted({c for t in codici.values() for c, _ in t["to"]} - set(codes_2025))
        if bad_targets:
            raise ValueError(f"istat_codici points to codes not in istat_confini: {bad_targets[:10]}")

        rows: list[list] = []
        for reg in REGIONS:
            dbf_rows, geos = read_region(self.raw_dir / file_name(reg))
            for r, g in zip(dbf_rows, geos):
                out, _ = section_row(r, g, raccordo)
                rows.append(out)
            print(f"    regione {reg}: {len(dbf_rows)} sezioni")
            del dbf_rows, geos

        codes = [r[0] for r in rows]
        if len(set(codes)) != len(codes):
            raise ValueError("duplicate section codes")
        no_com = [r[0] for r in rows if r[1] is None]
        if no_com:
            raise ValueError(f"{len(no_com)} sections without a 2025 municipality, e.g. {no_com[:5]}")
        unknown = sorted({r[1] for r in rows} - set(codes_2025))
        if unknown:
            raise ValueError(f"sections assigned to codes that are not 2025 municipalities: {unknown[:10]}")
        missing = sorted(set(codes_2025) - {r[1] for r in rows})
        if missing:
            raise ValueError(f"{len(missing)} municipalities of 2025 without any section, e.g. {missing[:10]}")

        pops = [r[2] for r in rows if r[2] is not None]
        total = sum(pops)
        ref = load_interim("istat_popolazione")["series"]["2022"]
        ref_total = sum(v for v in ref.values() if v is not None)
        deviation = total / ref_total - 1
        if abs(deviation) > TOLERANCE:
            raise ValueError(f"census population {total} vs ISTAT balance at 31 Dec 2021 {ref_total}: "
                             f"{deviation:+.3%}, beyond ±{TOLERANCE:.1%}")
        ref21 = load_interim("istat_popolazione")["series"]["2021"]
        ref21_total = sum(v for v in ref21.values() if v is not None)

        return {
            "vintage": "ISTAT, basi territoriali 2021 (sezioni di censimento), popolazione residente POP21",
            "_files": [file_name(r) for r in REGIONS],
            "year": 2021,
            "unit": "pop: residenti al censimento permanente 2021 (persone); area_m2: m² (UTM 32N)",
            "columns": COLUMNS,
            "rows": rows,
            "coverage": {
                "sections": len(rows),
                "municipalities_2025": len(set(r[1] for r in rows)),
                "population_total": total,
                "population_null_sections": len(rows) - len(pops),
                "population_zero_sections": sum(1 for p in pops if p == 0),
                "no_point_sections": sum(1 for r in rows if r[3] is None),
                "ref_total_31dec2021": ref_total,
                "ref_total_1jan2021": ref21_total,
                "deviation_vs_31dec2021": round(deviation, 6),
                "split_codes": sorted(c for c, t in codici.items() if t["type"] == "split"),
                "split_sections_located": raccordo.located,
                "nearest_fallback": raccordo.nearest_fallback,
            },
        }
