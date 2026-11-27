from ..core.geo import bbox_intersects, geojson_lines, geojson_rings, load_geojson
from ..core.source import Source, SourceInfo

# Pinned to a release tag so the content (and sha256) cannot change under the same URL.
TAG = "v5.1.2"
BASE = f"https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{TAG}/geojson"
BBOX = (5.8, 34.9, 19.9, 47.6)  # lon/lat window around Italy and the map margin (same as the etopo source)


class NaturalEarth(Source):
    info = SourceInfo(
        id="natural_earth",
        title="Natural Earth 1:10m (countries, lakes, rivers)",
        publisher="Natural Earth",
        homepage="https://www.naturalearthdata.com/",
        license="Public domain",
        description="Neighbouring countries (France, Switzerland, Austria, Slovenia, the Balkan and North African "
        "coasts, Corsica, Malta, San Marino and the Vatican; shown fogged), lakes and rivers, at 1:10m with the "
        "European supplements for lakes and rivers. Italy itself comes from the ISTAT boundaries. "
        f"Files are pinned to the natural-earth-vector release {TAG}.",
        used_for=["Foreign land around Italy", "Lakes", "Rivers"],
    )

    COUNTRIES = "ne_10m_admin_0_countries"
    LAKES = ["ne_10m_lakes", "ne_10m_lakes_europe"]
    RIVERS = ["ne_10m_rivers_lake_centerlines", "ne_10m_rivers_europe"]
    FILES = [COUNTRIES, *LAKES, *RIVERS]

    def _path(self, name):
        return f"{TAG}/{name}.geojson"

    def fetch(self, force=False):
        for name in self.FILES:
            self.download(f"{BASE}/{name}.geojson", self._path(name), force=force)

    def _features(self, name):
        return load_geojson(self.raw_dir / self._path(name))

    def process(self):
        # Every country other than Italy with land in the window, keeping only its rings there, so foreign coasts
        # inside the map are land rather than sea. San Marino and the Vatican are separate countries here, as in
        # the ISTAT outlines (which leave them out).
        countries = []
        for f in self._features(self.COUNTRIES):
            if f["properties"].get("ADM0_A3") == "ITA":
                continue
            rings = [r for r in geojson_rings(f["geometry"]) if bbox_intersects(r, BBOX)]
            if rings:
                countries.append({"name": f["properties"]["ADMIN"], "rings": rings})
        lakes = []
        for name in self.LAKES:
            for f in self._features(name):
                rings = geojson_rings(f["geometry"])
                if rings and bbox_intersects(rings[0], BBOX):
                    lakes.append({"name": f["properties"].get("name"), "rings": rings})
        rivers = []
        for name in self.RIVERS:
            for f in self._features(name):
                p = f["properties"]
                for line in geojson_lines(f["geometry"]):
                    if bbox_intersects(line, BBOX):
                        rivers.append({"name": p.get("name"), "rank": p.get("scalerank", 10),
                                       "featurecla": p.get("featurecla"), "line": line})
        return {
            "vintage": f"Natural Earth {TAG} (1:10m, with the European lake and river supplements)",
            "_files": [self._path(n) for n in self.FILES],
            "countries": countries,
            "lakes": lakes,
            "rivers": rivers,
        }


class NaturalEarthRoads(Source):
    """Natural Earth 1:10m roads and railroads (tile improvements). A separate source from the 1:50m set so the
    map's land and water (which the `world` builder reads) do not depend on these two ~45 MB files."""

    info = SourceInfo(
        id="natural_earth_roads",
        title="Natural Earth 1:10m roads and railroads",
        publisher="Natural Earth",
        homepage="https://www.naturalearthdata.com/",
        license="Public domain",
        description="Motorways and main roads (with their European E-road number where Natural Earth has one) and main railroads in the Italian map window, as 1:10m line work. "
        "Shown as map art (roads and rail between hex centres), not as statistics: the road alignment dates from "
        "Natural Earth's older releases, carries no traffic or owner data, and the rail layer holds about half of the "
        f"real Italian rail network. Files are pinned to the natural-earth-vector release {TAG}.",
        used_for=["Motorways and main roads on the map", "Railroads on the map"],
    )

    FILES = ["ne_10m_roads", "ne_10m_railroads"]

    def _path(self, name):
        return f"{TAG}/{name}.geojson"

    def fetch(self, force=False):
        for name in self.FILES:
            self.download(f"{BASE}/{name}.geojson", self._path(name), force=force)

    def process(self):
        roads, rail, types = [], [], {}
        for f in load_geojson(self.raw_dir / self._path("ne_10m_roads")):
            p = f["properties"]
            # In Europe the NE road layer has no sov_a3 (empty for every European feature, checked on v5.1.2), so
            # the country cannot be filtered here: the window keeps foreign roads too and the builder clips them to
            # Italian land.
            if p.get("featurecla") == "Ferry":
                continue
            if p.get("type") == "Ferry Route":
                continue
            lines = [ln for ln in geojson_lines(f["geometry"]) if bbox_intersects(ln, BBOX)]
            if not lines:
                continue
            types[p.get("type")] = types.get(p.get("type"), 0) + 1
            roads.append({
                "level": p.get("level") or None,          # "E" (European E-road) or None in Europe
                "type": p.get("type") or None,            # Major Highway, Secondary Highway, Beltway, ...
                "name": (str(p.get("label")).strip() or None) if p.get("label") not in (None, "") else None,  # E45 ...
                "expressway": 1 if p.get("expressway") == 1 else 0,
                "scalerank": p.get("scalerank"),
                "lines": [[(round(x, 4), round(y, 4)) for x, y in ln] for ln in lines],
            })
        for f in load_geojson(self.raw_dir / self._path("ne_10m_railroads")):
            p = f["properties"]
            # No country field: the bbox keeps French, Swiss, Austrian and other foreign lines too; the builder clips to Italian land.
            lines = [ln for ln in geojson_lines(f["geometry"]) if bbox_intersects(ln, BBOX)]
            if lines:
                rail.append({"scalerank": p.get("scalerank"), "category": p.get("category"),
                             "lines": [[(round(x, 4), round(y, 4)) for x, y in ln] for ln in lines]})
        print(f"    {len(roads)} road features in the map window ({types}), {len(rail)} rail features in the map window")
        return {
            "vintage": f"Natural Earth {TAG} (1:10m)",
            "_files": [self._path(n) for n in self.FILES],
            "roads": roads,
            "rail": rail,
        }
