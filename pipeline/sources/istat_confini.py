"""Regions, provinces and municipalities from ISTAT's administrative boundaries (generalised, 1 January 2025)."""

from __future__ import annotations

import unicodedata
import zipfile

from ..core.geo import utm_to_lonlat
from ..core.shapefile import read_dbf, read_polygons
from ..core.source import Source, SourceInfo

# The reference version of the borders for the whole project (docs/PORTING.md). 1 January 2025 is the version
# the MEF 2024 income files and the ISTAT ASIA 2024 register use: all 7,896 municipal codes match both.
DATE = "01012025"
YEAR = "2025"
URL = f"https://www.istat.it/storage/cartografia/confini_amministrativi/generalizzati/{YEAR}/Limiti{DATE}_g.zip"
FILE = f"Limiti{DATE}_g.zip"
EXPECTED = {"regions": 20, "provinces": 107, "municipalities": 7896}


def _member(z: zipfile.ZipFile, prefix: str, ext: str) -> bytes:
    name = f"{prefix}{DATE}_g/{prefix}{DATE}_g_WGS84.{ext}"
    return z.read(name)


def _rings(utm_rings: list[list[tuple[float, float]]]) -> list[list[tuple[float, float]]]:
    """UTM 32N rings → lon/lat rings (5 decimals, ~1 m), consecutive duplicates dropped."""
    out = []
    for ring in utm_rings:
        pts: list[tuple[float, float]] = []
        for e, n in ring:
            lon, lat = utm_to_lonlat(e, n)
            p = (round(lon, 5), round(lat, 5))
            if not pts or p != pts[-1]:
                pts.append(p)
        if len(pts) >= 4:
            out.append(pts)
    return out


def region_abbr(name: str) -> str:
    """Short id of a region (the role a US postal code plays): the first three letters of the ISTAT name,
    upper case, accents removed. ISTAT publishes no letter code for regions; the rule gives 20 distinct ids."""
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    letters = "".join(ch for ch in ascii_name if ch.isalpha())
    return letters[:3].upper()


class IstatConfini(Source):
    info = SourceInfo(
        id="istat_confini",
        title="Confini delle unità amministrative a fini statistici al 1° gennaio 2025 (versione generalizzata)",
        publisher="ISTAT, Istituto nazionale di statistica",
        homepage="https://www.istat.it/notizia/confini-delle-unita-amministrative-a-fini-statistici-al-1-gennaio-2018-2/",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat; geometrie riproiettate da UTM 32N a WGS84",
        description="Regioni, province e città metropolitane, comuni al 1° gennaio 2025, versione generalizzata, "
        "in WGS84 / UTM 32N. Decidono a quale regione e a quale comune appartiene ogni esagono, e la linea di costa. "
        "È la versione dei confini a cui il progetto riporta tutti gli altri dati (codici PRO_COM_T).",
        used_for=["Regione e comune di ogni esagono", "Confini regionali", "Linea di costa e isole"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force, expect_binary=True)

    def process(self):
        with zipfile.ZipFile(self.raw_dir / FILE) as z:
            _, reg_rows = read_dbf(_member(z, "Reg", "dbf"))
            reg_geo = list(read_polygons(_member(z, "Reg", "shp")))
            _, prov_rows = read_dbf(_member(z, "ProvCM", "dbf"))
            _, com_rows = read_dbf(_member(z, "Com", "dbf"))
            com_geo = list(read_polygons(_member(z, "Com", "shp")))

        states = []
        for row, geo in zip(reg_rows, reg_geo):
            states.append({
                "fips": f"{int(row['COD_REG']):02d}",
                "abbr": region_abbr(row["DEN_REG"]),
                "name": row["DEN_REG"],
                "rings": _rings(geo),
            })
        abbrs = [s["abbr"] for s in states]
        if len(set(abbrs)) != len(abbrs):
            raise ValueError(f"region abbreviations collide: {sorted(abbrs)}")

        provinces = [{
            "code": f"{int(r['COD_UTS']):03d}",
            "name": r["DEN_UTS"],
            "sigla": r["SIGLA"],
            "kind": r["TIPO_UTS"],
            "state_fips": f"{int(r['COD_REG']):02d}",
        } for r in prov_rows]

        counties = []
        for row, geo in zip(com_rows, com_geo):
            counties.append({
                "geoid": row["PRO_COM_T"],
                "state_fips": f"{int(row['COD_REG']):02d}",
                "province": f"{int(row['COD_UTS']):03d}",
                "name": row["COMUNE"],
                "name_alt": row["COMUNE_A"] or None,
                "area_km2": round(float(row["Shape_Area"]) / 1e6, 3),  # ISTAT's own area (UTM 32N, m²)
                "rings": _rings(geo),
            })

        got = {"regions": len(states), "provinces": len(provinces), "municipalities": len(counties)}
        if got != EXPECTED:
            raise ValueError(f"expected {EXPECTED}, got {got}")
        if len({c["geoid"] for c in counties}) != len(counties):
            raise ValueError("duplicate PRO_COM_T codes")
        return {
            "vintage": "ISTAT, confini amministrativi al 1° gennaio 2025 (generalizzati)",
            "_files": [FILE],
            "date": "2025-01-01",
            "states": states,
            "provinces": provinces,
            "counties": counties,
        }
