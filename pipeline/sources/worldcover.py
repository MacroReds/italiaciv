"""ESA WorldCover 2021 land cover, read from a reduced-resolution level of the cloud-optimised GeoTIFFs.

The 10 m tiles are 36000 × 36000 pixels. A Cloud Optimized GeoTIFF also stores overviews (half, quarter, …
resolution). We read only the 1/16 overview (2250 × 2250 per 3° tile, ~148 m pixels) with HTTP range requests:
the TIFF header and directories first, then the 1024 × 1024 deflate tiles of that level. Standard library only
(struct + zlib). Adapted from the Taiwan port (github.com/i-am-alvin/taiwanciv, MIT), generalised from a fixed 2×2
mosaic to the tiles ESA publishes over Italy.
"""

from __future__ import annotations

import json
import math
import struct
import zlib

from ..core.source import Source, SourceInfo

ROOT = "https://esa-worldcover.s3.eu-central-1.amazonaws.com"
BUCKET = f"{ROOT}/v200/2021/map"
GRID_URL = f"{ROOT}/esa_worldcover_grid.geojson"  # ESA's index of the 3° tiles that exist (land only)
GRID_FILE = "esa_worldcover_grid.geojson"
LEVEL = 4  # IFD index: 0 = full 10 m, 4 = 1/16 (2250 px per 3°)
HEADER_BYTES = 65536
# Italy's extent with a little to spare (Lampedusa 35.5 N … Vetta d'Italia 47.1 N, Monginevro 6.6 E … Otranto
# 18.5 E). Land cover is drawn on Italian hexes only, so the window does not need the map's whole rectangle.
WINDOW = (6.5, 35.4, 18.7, 47.2)  # lon0, lat0, lon1, lat1
KEEP_EVERY = 2  # keep every other overview pixel in each direction: ~296 m, ~260 samples in a 3 km hex

# WorldCover class code → one character, so the interim stores each raster row as a string.
LEGEND = {0: ".", 10: "t", 20: "s", 30: "g", 40: "c", 50: "b", 60: "r", 70: "i", 80: "w", 90: "f", 95: "v", 100: "m"}
CLASSES = {
    10: "Tree cover", 20: "Shrubland", 30: "Grassland", 40: "Cropland", 50: "Built-up", 60: "Bare / sparse vegetation",
    70: "Snow and ice", 80: "Permanent water bodies", 90: "Herbaceous wetland", 95: "Mangroves", 100: "Moss and lichen",
}


def url(tile: str) -> str:
    return f"{BUCKET}/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"


def tile_name(south: int, west: int) -> str:
    ns = f"N{south:02d}" if south >= 0 else f"S{-south:02d}"
    ew = f"E{west:03d}" if west >= 0 else f"W{-west:03d}"
    return ns + ew


def wanted_tiles(published: set[str]) -> list[str]:
    """Published 3° tiles that overlap WINDOW, in a fixed order."""
    lon0, lat0, lon1, lat1 = WINDOW
    out = []
    for south in range(3 * math.floor(lat0 / 3), math.ceil(lat1), 3):
        for west in range(3 * math.floor(lon0 / 3), math.ceil(lon1), 3):
            name = tile_name(south, west)
            if name in published:
                out.append(name)
    return out


def read_ifds(head: bytes) -> list[dict]:
    """Directories of a little-endian classic TIFF, as {tag: value or list}."""
    if head[:4] != b"II*\x00":
        raise ValueError("not a little-endian classic TIFF")
    sizes = {1: 1, 2: 1, 3: 2, 4: 4, 16: 8}
    fmt = {1: "B", 2: "c", 3: "H", 4: "I", 16: "Q"}
    off = struct.unpack_from("<I", head, 4)[0]
    out = []
    while off:
        if off + 2 > len(head):
            raise ValueError("TIFF directory beyond the downloaded header; raise HEADER_BYTES")
        n = struct.unpack_from("<H", head, off)[0]
        tags = {}
        for k in range(n):
            tag, typ, cnt = struct.unpack_from("<HHI", head, off + 2 + 12 * k)
            size = sizes.get(typ, 1) * cnt
            pos = off + 2 + 12 * k + 8 if size <= 4 else struct.unpack_from("<I", head, off + 2 + 12 * k + 8)[0]
            if typ in fmt and pos + size <= len(head):
                vals = struct.unpack_from(f"<{cnt}{fmt[typ]}", head, pos)
                tags[tag] = vals[0] if cnt == 1 else list(vals)
        out.append(tags)
        off = struct.unpack_from("<I", head, off + 2 + 12 * n)[0]
    return out


def _as_list(v) -> list:
    return v if isinstance(v, list) else [v]


class WorldCover(Source):
    info = SourceInfo(
        id="worldcover",
        title="ESA WorldCover 10 m 2021 v200",
        publisher="European Space Agency (ESA WorldCover consortium); hosted on the AWS Open Data Registry",
        homepage="https://esa-worldcover.org/en",
        license="CC BY 4.0. © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) "
        "processed by ESA WorldCover consortium",
        description="Global land cover from Sentinel-1 and Sentinel-2 at 10 m, read here from the 1/16 overview "
        "of the cloud-optimised GeoTIFFs (~148 m pixels), keeping every other pixel (~296 m). Each hex's biome "
        "(forest, farmland, grassland, wetland, built-up…) and its land-cover shares come from about 260 points "
        "sampled inside it.",
        used_for=["Hex land cover (biomes)", "Forest / cropland / built-up shares of each hex"],
    )

    def _published(self, force: bool) -> set[str]:
        p = self.download(GRID_URL, GRID_FILE, force=force)
        return {f["properties"]["ll_tile"] for f in json.loads(p.read_text())["features"]}

    def _header(self, tile: str, force: bool) -> list[dict]:
        p = self.download(url(tile), f"{tile}_header.bin", force=force,
                          headers={"Range": f"bytes=0-{HEADER_BYTES - 1}"}, expect_binary=True)
        return read_ifds(p.read_bytes())

    def fetch(self, force=False):
        for tile in wanted_tiles(self._published(force)):
            ifd = self._header(tile, force)[LEVEL]
            for k, (o, n) in enumerate(zip(_as_list(ifd[324]), _as_list(ifd[325]))):
                self.download(url(tile), f"{tile}_L{LEVEL}_t{k}.bin", force=force,
                              headers={"Range": f"bytes={o}-{o + n - 1}"}, expect_binary=True)

    def _tile_raster(self, tile: str, files: list[str]) -> tuple[bytes, int]:
        """The whole LEVEL overview of one 3° tile as row-major bytes, and its width (= height)."""
        ifd = read_ifds((self.raw_dir / f"{tile}_header.bin").read_bytes())[LEVEL]
        files.append(f"{tile}_header.bin")
        w, h, tw, th = ifd[256], ifd[257], ifd[322], ifd[323]
        if ifd.get(259) != 8 or ifd.get(258) != 8:
            raise ValueError(f"{tile}: expected 8-bit deflate tiles, got compression {ifd.get(259)}")
        if w != h:
            raise ValueError(f"{tile}: overview is {w}×{h}, expected square")
        across = -(-w // tw)
        buf = bytearray(w * h)
        for k in range(len(_as_list(ifd[324]))):
            name = f"{tile}_L{LEVEL}_t{k}.bin"
            files.append(name)
            data = zlib.decompress((self.raw_dir / name).read_bytes())
            ty, tx = divmod(k, across)
            for r in range(th):
                y = ty * th + r
                if y >= h:
                    break
                x0 = tx * tw
                n = min(tw, w - x0)
                buf[y * w + x0: y * w + x0 + n] = data[r * tw: r * tw + n]
        return bytes(buf), w

    def process(self):
        published = {f["properties"]["ll_tile"] for f in json.loads((self.raw_dir / GRID_FILE).read_text())["features"]}
        tiles = wanted_tiles(published)
        files = [GRID_FILE]
        mosaic: dict[tuple[int, int], bytes] = {}
        size = 0
        for tile in tiles:
            raster, size = self._tile_raster(tile, files)
            south = int(tile[1:3]) * (1 if tile[0] == "N" else -1)
            west = int(tile[4:7]) * (1 if tile[3] == "E" else -1)
            mosaic[(south, west)] = raster
        px = 3.0 / size * KEEP_EVERY
        lon0, lat0, lon1, lat1 = WINDOW
        nrow = round((lat1 - lat0) / px)
        ncol = round((lon1 - lon0) / px)
        native = 3.0 / size
        rows = []
        for r in range(nrow):
            lat = lat1 - (r + 0.5) * px
            south = 3 * math.floor(lat / 3)
            ty = min(int((south + 3 - lat) / native), size - 1)
            line = []
            for c in range(ncol):
                lon = lon0 + (c + 0.5) * px
                west = 3 * math.floor(lon / 3)
                tile = mosaic.get((south, west))
                if tile is None:  # no published tile: open sea
                    line.append(".")
                    continue
                tx = min(int((lon - west) / native), size - 1)
                line.append(LEGEND.get(tile[ty * size + tx], "."))
            rows.append("".join(line))
        return {
            "vintage": "ESA WorldCover 2021 v200, 1/16 overview (~148 m), every other pixel (~296 m)",
            "_files": files,
            "crs": "EPSG:4326",
            # Pixel centre of column 0 / row 0 and pixel size in degrees (rows go south).
            "lon0": lon0 + px / 2, "lat0": lat1 - px / 2, "px": px,
            "cols": ncol, "rows": rows,
            "tiles": tiles,
            "legend": {ch: code for code, ch in LEGEND.items()},
            "classes": CLASSES,
        }
