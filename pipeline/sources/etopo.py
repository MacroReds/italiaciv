"""Land elevation and sea depth from NOAA's ETOPO 2022 (15 arc-second), read through ERDDAP every other point."""

from __future__ import annotations

import csv

from ..core.source import Source, SourceInfo

# The whole map rectangle at either candidate hex size (3 or 4 km), with a little to spare: Italy, Corsica, Malta,
# the Alps' far side and the seas around (computed from the Italian Albers window, docs/PORTING.md).
LAT, LON = (34.9, 47.6), (5.8, 19.9)
STRIDE = 2  # every other 15" point: 30" (~0.93 km north-south, ~0.7 km east-west at 42 N)
DATASET = "ETOPO_2022_v1_15s"
ERDDAP = f"https://coastwatch.pfeg.noaa.gov/erddap/griddap/{DATASET}.csv"


def bands() -> list[tuple[float, float]]:
    """1° latitude bands covering LAT, so each request stays small and is cached on its own."""
    out, lo = [], LAT[0]
    while lo < LAT[1] - 1e-9:
        hi = min(round(lo + 1.0, 4), LAT[1])
        out.append((lo, hi))
        lo = hi
    return out


def band_url(lo: float, hi: float) -> str:
    return f"{ERDDAP}?z%5B({lo}):{STRIDE}:({hi})%5D%5B({LON[0]}):{STRIDE}:({LON[1]})%5D"


def band_file(lo: float, hi: float) -> str:
    return f"etopo2022_15s_s{STRIDE}_lat{lo}_{hi}_lon{LON[0]}_{LON[1]}.csv"


class Etopo(Source):
    info = SourceInfo(
        id="etopo",
        title="ETOPO 2022 15 Arc-Second Global Relief Model",
        publisher="NOAA National Centers for Environmental Information (served by NOAA NMFS SWFSC ERDDAP)",
        homepage="https://www.ncei.noaa.gov/products/etopo-global-relief-model",
        license="CC0 1.0 (NOAA). Citation: NOAA NCEI 2022, ETOPO 2022 15 Arc-Second Global Relief Model, "
        "doi:10.25921/fd45-gt74",
        description="Land elevation and sea depth on the 15 arc-second grid, read every other point (30 arc-seconds, "
        "about 0.9 km). Each hex's relief (flat, hills, mountains, peaks) comes from the mean and spread of the land "
        "samples inside it (about 30 in a 3 km hex); sea hexes take the mean depth.",
        used_for=["Relief (hills, mountains, peaks)", "Hill-shading", "Sea depth"],
    )

    def fetch(self, force=False):
        for lo, hi in bands():
            self.download(band_url(lo, hi), band_file(lo, hi), force=force)

    def process(self):
        lats: set[float] = set()
        lons: set[float] = set()
        cells: list[tuple[float, float, int]] = []
        files = []
        for lo, hi in bands():
            name = band_file(lo, hi)
            files.append(name)
            with open(self.raw_dir / name, newline="") as f:
                rows = csv.reader(f)
                next(rows)  # header
                next(rows)  # units
                for la, lo_, z in rows:
                    if z == "NaN":
                        continue
                    la, lo_ = round(float(la), 5), round(float(lo_), 5)
                    lats.add(la)
                    lons.add(lo_)
                    cells.append((la, lo_, int(round(float(z)))))
        lat_list, lon_list = sorted(lats), sorted(lons)
        li = {v: k for k, v in enumerate(lat_list)}
        oi = {v: k for k, v in enumerate(lon_list)}
        grid: list[list[int | None]] = [[None] * len(lon_list) for _ in lat_list]
        for la, lo_, z in cells:
            grid[li[la]][oi[lo_]] = z
        return {
            "vintage": "ETOPO 2022 v1, 15 arc-second grid read every other point (30 arc-seconds)",
            "_files": files,
            # A regular lat/lon grid: row r is latitude lat0 + r*dlat (south to north), column c is lon0 + c*dlon.
            "lat0": lat_list[0], "dlat": (lat_list[-1] - lat_list[0]) / (len(lat_list) - 1),
            "lon0": lon_list[0], "dlon": (lon_list[-1] - lon_list[0]) / (len(lon_list) - 1),
            "alt": grid,
        }
