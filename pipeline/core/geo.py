"""Small, dependency-free geometry helpers.

Everything on the map lives in "map units": an Albers equal-area projection
centred on Italy, magnified by SCALE (map units per real km) and shifted so the
top-left of the map is (0, 0) with y pointing *down* (like screen coordinates).
Both the hex grid and the browser use this space. The frontend was tuned for
25-unit hexes, so italiaciv keeps a 25-unit hex radius and SCALE sets its real
size (as the Taiwan port does); divide by SCALE (or SCALE**2) for real km (km²).
"""

from __future__ import annotations

import json
import math
import os
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass
from typing import IO, Iterable, Iterator

R_EARTH_KM = 6371.0088

# Albers equal-area for Italy: standard parallels at 1/6 and 5/6 of the latitude span (Lampedusa 35.5 N to the
# Vetta d'Italia 47.1 N), centred on the peninsula.
IT_ALBERS = {"lat1": 37.5, "lat2": 45.0, "lat0": 41.5, "lon0": 12.5}
HEX_RADIUS = 25.0  # map units; the frontend's zoom limits, margins and art are tuned for this
# Real circumradius of a hex in km. Chosen in phase 1 by measuring (docs/PORTING.md); the env var lets the
# measurement build other sizes without editing code.
HEX_KM = float(os.environ.get("ITALIACIV_HEX_KM", "3.0"))
SCALE = HEX_RADIUS / HEX_KM  # map units per real km


class Albers:
    """Albers equal-area conic, standard USGS parameters for the lower 48."""

    def __init__(self, lat1=29.5, lat2=45.5, lat0=37.5, lon0=-96.0):
        p1, p2, p0 = map(math.radians, (lat1, lat2, lat0))
        self.lon0 = math.radians(lon0)
        self.n = (math.sin(p1) + math.sin(p2)) / 2
        self.c = math.cos(p1) ** 2 + 2 * self.n * math.sin(p1)
        self.rho0 = R_EARTH_KM * math.sqrt(self.c - 2 * self.n * math.sin(p0)) / self.n

    def __call__(self, lon: float, lat: float) -> tuple[float, float]:
        rho = R_EARTH_KM * math.sqrt(self.c - 2 * self.n * math.sin(math.radians(lat))) / self.n
        theta = self.n * (math.radians(lon) - self.lon0)
        return rho * math.sin(theta), self.rho0 - rho * math.cos(theta)

    def inverse(self, x: float, y: float) -> tuple[float, float]:
        """Albers km → (lon, lat)."""
        dy = self.rho0 - y
        rho = math.hypot(x, dy)
        theta = math.atan2(x, dy)
        s = (self.c - (rho * self.n / R_EARTH_KM) ** 2) / (2 * self.n)
        return math.degrees(self.lon0 + theta / self.n), math.degrees(math.asin(max(-1.0, min(1.0, s))))


class AlbersEllipsoid:
    """Ellipsoidal Albers equal-area (Snyder 1987, eqs. 14-3..14-6), output in metres.

    Defaults are EPSG:5070 (NAD83 / Conus Albers): GRS80, lat0 23, lon0 -96,
    standard parallels 29.5 and 45.5. Used to look up rasters such as NLCD.
    """

    def __init__(self, lat1=29.5, lat2=45.5, lat0=23.0, lon0=-96.0, a=6378137.0, inv_f=298.257222101):
        f = 1 / inv_f
        self.a = a
        self.e2 = f * (2 - f)
        self.e = math.sqrt(self.e2)
        self.lon0 = math.radians(lon0)
        p1, p2, p0 = map(math.radians, (lat1, lat2, lat0))
        m1, m2 = self._m(p1), self._m(p2)
        q1, q2, q0 = self._q(p1), self._q(p2), self._q(p0)
        self.n = (m1 * m1 - m2 * m2) / (q2 - q1)
        self.c = m1 * m1 + self.n * q1
        self.rho0 = a * math.sqrt(self.c - self.n * q0) / self.n

    def _m(self, phi: float) -> float:
        s = math.sin(phi)
        return math.cos(phi) / math.sqrt(1 - self.e2 * s * s)

    def _q(self, phi: float) -> float:
        s, e = math.sin(phi), self.e
        return (1 - self.e2) * (s / (1 - self.e2 * s * s) - math.log((1 - e * s) / (1 + e * s)) / (2 * e))

    def __call__(self, lon: float, lat: float) -> tuple[float, float]:
        rho = self.a * math.sqrt(self.c - self.n * self._q(math.radians(lat))) / self.n
        theta = self.n * (math.radians(lon) - self.lon0)
        return rho * math.sin(theta), self.rho0 - rho * math.cos(theta)


class ScaledAlbers:
    """Italian Albers in map units (real km × SCALE), y up."""

    def __init__(self, scale: float = SCALE):
        self.scale = scale
        self._a = Albers(**IT_ALBERS)

    def __call__(self, lon: float, lat: float) -> tuple[float, float]:
        x, y = self._a(lon, lat)
        return x * self.scale, y * self.scale

    def inverse(self, x: float, y: float) -> tuple[float, float]:
        return self._a.inverse(x / self.scale, y / self.scale)


def utm_to_lonlat(easting: float, northing: float, zone: int = 32) -> tuple[float, float]:
    """WGS84 / UTM (northern hemisphere) → (lon, lat) in degrees, by the Krüger series (sub-millimetre in a zone).

    ISTAT publishes its boundaries in WGS84 / UTM zone 32N (EPSG:32632)."""
    a, f, k0 = 6378137.0, 1 / 298.257223563, 0.9996
    n = f / (2 - f)
    big_a = a / (1 + n) * (1 + n**2 / 4 + n**4 / 64)
    beta = (n / 2 - 2 * n**2 / 3 + 37 * n**3 / 96, n**2 / 48 + n**3 / 15, 17 * n**3 / 480)
    delta = (2 * n - 2 * n**2 / 3 - 2 * n**3, 7 * n**2 / 3 - 8 * n**3 / 5, 56 * n**3 / 15)
    xi = northing / (k0 * big_a)
    eta = (easting - 500000.0) / (k0 * big_a)
    xi_p = xi - sum(b * math.sin(2 * j * xi) * math.cosh(2 * j * eta) for j, b in enumerate(beta, 1))
    eta_p = eta - sum(b * math.cos(2 * j * xi) * math.sinh(2 * j * eta) for j, b in enumerate(beta, 1))
    chi = math.asin(math.sin(xi_p) / math.cosh(eta_p))
    lat = chi + sum(d * math.sin(2 * j * chi) for j, d in enumerate(delta, 1))
    lon0 = math.radians(6 * zone - 183)
    lon = lon0 + math.atan2(math.sinh(eta_p), math.cos(xi_p))
    return math.degrees(lon), math.degrees(lat)


@dataclass
class MapProjection:
    """lon/lat → map units (origin top-left, y down). `scale` = map units per real km."""

    min_x: float
    max_y: float
    margin: float
    scale: float = SCALE
    albers: dict | None = None  # written by to_dict for the frontend; must be IT_ALBERS when given

    def __post_init__(self):
        if self.albers is not None and self.albers != IT_ALBERS:
            raise ValueError(f"projection built with Albers {self.albers}, this code uses {IT_ALBERS}")
        self._albers = ScaledAlbers(self.scale)

    def __call__(self, lon: float, lat: float) -> tuple[float, float]:
        x, y = self._albers(lon, lat)
        return x - self.min_x + self.margin, self.max_y - y + self.margin

    def inverse(self, x: float, y: float) -> tuple[float, float]:
        """map units → (lon, lat)."""
        return self._albers.inverse(x + self.min_x - self.margin, self.max_y + self.margin - y)

    def km(self, units: float) -> float:
        """A map-unit length in real km."""
        return units / self.scale

    def to_dict(self) -> dict:
        return {"min_x": self.min_x, "max_y": self.max_y, "margin": self.margin, "scale": self.scale,
                "albers": IT_ALBERS}


def ring_contains(ring: list[tuple[float, float]], x: float, y: float) -> bool:
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


class Shape:
    """A (multi)polygon as a bag of rings; even-odd rule handles holes."""

    BAND_EDGES = 64  # rings with more edges than this get a per-band edge index (italiaciv: 1:10m outlines)

    def __init__(self, rings: Iterable[list[tuple[float, float]]]):
        self.rings = [r for r in rings if len(r) >= 3]
        xs = [p[0] for r in self.rings for p in r] or [0]
        ys = [p[1] for r in self.rings for p in r] or [0]
        self.bbox = (min(xs), min(ys), max(xs), max(ys))
        self._bands = None

    def _build_bands(self) -> None:
        """Bucket every edge of every ring by the horizontal bands it spans. Even-odd over all rings together has
        the same parity as XOR-ing each ring's ray test, so one pass over the band's edges answers contains()."""
        n_edges = sum(len(r) for r in self.rings)
        _, y0, _, y1 = self.bbox
        self._n = max(1, min(4096, n_edges // 8))
        self._h = (y1 - y0) / self._n or 1.0
        bands: list[list[tuple[float, float, float, float]]] = [[] for _ in range(self._n)]
        for r in self.rings:
            j = len(r) - 1
            for i in range(len(r)):
                xi, yi = r[i]
                xj, yj = r[j]
                j = i
                if yi == yj:
                    continue  # a horizontal edge never crosses the ray
                lo, hi = (yi, yj) if yi < yj else (yj, yi)
                b0 = max(0, int((lo - y0) / self._h))
                b1 = min(self._n - 1, int((hi - y0) / self._h))
                for b in range(b0, b1 + 1):
                    bands[b].append((xi, yi, xj, yj))
        self._bands = bands

    def contains(self, x: float, y: float) -> bool:
        x0, y0, x1, y1 = self.bbox
        if x < x0 or x > x1 or y < y0 or y > y1:
            return False
        if sum(len(r) for r in self.rings) <= self.BAND_EDGES:
            inside = False
            for r in self.rings:
                if ring_contains(r, x, y):
                    inside = not inside
            return inside
        if self._bands is None:
            self._build_bands()
        inside = False
        for xi, yi, xj, yj in self._bands[min(self._n - 1, int((y - y0) / self._h))]:
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                inside = not inside
        return inside


class ShapeIndex:
    """Bucket shapes by coarse grid square so point lookups only test a few shapes."""

    def __init__(self, shapes: list[Shape], cell_km: float = 100.0):
        self.shapes = shapes
        self.cell = cell_km
        self.buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
        for k, s in enumerate(shapes):
            x0, y0, x1, y1 = s.bbox
            for gx in range(int(x0 // cell_km), int(x1 // cell_km) + 1):
                for gy in range(int(y0 // cell_km), int(y1 // cell_km) + 1):
                    self.buckets[(gx, gy)].append(k)

    def locate(self, x: float, y: float) -> int:
        for k in self.buckets.get((int(x // self.cell), int(y // self.cell)), ()):
            if self.shapes[k].contains(x, y):
                return k
        return -1


# --- file formats -----------------------------------------------------------

KML_NS = "{http://www.opengis.net/kml/2.2}"


def read_kml_placemarks(fileobj: IO[bytes]) -> Iterator[tuple[dict, list[list[tuple[float, float]]]]]:
    """Yield (properties, rings) for each Placemark in a Census cartographic KML."""
    for _, el in ET.iterparse(fileobj):
        if el.tag != KML_NS + "Placemark":
            continue
        props = {sd.get("name"): (sd.text or "") for sd in el.iter(KML_NS + "SimpleData")}
        rings = []
        for coords in el.iter(KML_NS + "coordinates"):
            pts = []
            for tok in (coords.text or "").split():
                lon, lat = tok.split(",")[:2]
                pts.append((round(float(lon), 5), round(float(lat), 5)))
            rings.append(pts)
        yield props, rings
        el.clear()


def geojson_rings(geom: dict) -> list[list[tuple[float, float]]]:
    t, c = geom["type"], geom["coordinates"]
    polys = [c] if t == "Polygon" else c if t == "MultiPolygon" else []
    return [[(round(x, 5), round(y, 5)) for x, y, *_ in ring] for poly in polys for ring in poly]


def geojson_lines(geom: dict) -> list[list[tuple[float, float]]]:
    t, c = geom["type"], geom["coordinates"]
    lines = [c] if t == "LineString" else c if t == "MultiLineString" else []
    return [[(round(x, 5), round(y, 5)) for x, y, *_ in line] for line in lines]


def load_geojson(path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["features"]


def bbox_intersects(points: Iterable[tuple[float, float]], bbox: tuple[float, float, float, float]) -> bool:
    x0, y0, x1, y1 = bbox
    return any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in points)
