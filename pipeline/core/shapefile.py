"""Read ESRI shapefiles (polygons) and their dBASE tables with the standard library only.

Enough for ISTAT's administrative boundaries: shape type 5 (Polygon) or 15 (PolygonZ, z ignored), one record per
feature, attributes in the .dbf. Coordinates come back as stored (ISTAT: WGS84 / UTM 32N metres); the caller
projects them.
"""

from __future__ import annotations

import struct
from pathlib import Path
from typing import Iterator

POLYGON_TYPES = {5, 15}


def _bytes(src: Path | str | bytes) -> bytes:
    return src if isinstance(src, bytes) else Path(src).read_bytes()


def read_dbf(src: Path | str | bytes, encoding: str = "utf-8") -> tuple[list[str], list[dict[str, str]]]:
    """(field names, rows) of a dBASE III table (a path or its bytes). Values are stripped strings; deleted
    records are skipped."""
    b = _bytes(src)
    n_rec, header_len, rec_len = struct.unpack_from("<IHH", b, 4)
    fields = []
    o = 32
    while b[o] != 0x0D:
        name = b[o:o + 11].split(b"\0")[0].decode("ascii")
        fields.append((name, b[o + 16]))
        o += 32
    rows = []
    for k in range(n_rec):
        p = header_len + k * rec_len
        if b[p:p + 1] == b"*":
            continue
        p += 1
        row = {}
        for name, length in fields:
            row[name] = b[p:p + length].decode(encoding).strip()
            p += length
        rows.append(row)
    return [f[0] for f in fields], rows


def read_polygons(src: Path | str | bytes) -> Iterator[list[list[tuple[float, float]]]]:
    """Rings of each record of a polygon shapefile (a path or its bytes), in file order (a null shape yields [])."""
    b = _bytes(src)
    path = "shapefile"
    code, = struct.unpack_from(">i", b, 0)
    if code != 9994:
        raise ValueError(f"{path}: not a shapefile")
    shape_type, = struct.unpack_from("<i", b, 32)
    if shape_type not in POLYGON_TYPES:
        raise ValueError(f"{path}: shape type {shape_type}, expected polygons")
    o = 100
    while o < len(b):
        _num, length_words = struct.unpack_from(">ii", b, o)
        o += 8
        end = o + 2 * length_words
        st, = struct.unpack_from("<i", b, o)
        if st == 0:
            yield []
            o = end
            continue
        if st not in POLYGON_TYPES:
            raise ValueError(f"{path}: record of shape type {st}")
        n_parts, n_points = struct.unpack_from("<ii", b, o + 36)
        parts = list(struct.unpack_from(f"<{n_parts}i", b, o + 44))
        pts_at = o + 44 + 4 * n_parts
        coords = struct.unpack_from(f"<{2 * n_points}d", b, pts_at)
        bounds = parts + [n_points]
        yield [
            [(coords[2 * i], coords[2 * i + 1]) for i in range(bounds[k], bounds[k + 1])]
            for k in range(n_parts)
        ]
        o = end
