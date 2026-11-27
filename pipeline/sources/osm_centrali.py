"""Power plants in Italy from OpenStreetMap (ODbL): power=plant with a declared electrical output.

Terna and GSE data are excluded (docs/LICENZE.md); OpenStreetMap carries the plants with their capacity
(`plant:output:electricity`) and fuel (`plant:source`). One Overpass query, `out center tags`: nodes give their
own position, ways and relations the centre of their bounding box as computed by Overpass.

Only plants whose DECLARED output is at least MIN_MW are kept (the map draws large plants only). A value that
cannot be read as a single capacity (several values, a range, free text) is not guessed: the plant is dropped
and counted in `dropped`. Derived files are ODbL: "© OpenStreetMap contributors".
"""

from __future__ import annotations

import json
import re
import urllib.parse

from ..core.source import Source, SourceInfo

ENDPOINT = "https://overpass-api.de/api/interpreter?data="
QUERY = (
    '[out:json][timeout:600];'
    'area["ISO3166-1"="IT"][admin_level=2]->.it;'
    'nwr["power"="plant"]["plant:output:electricity"](area.it);'
    'out center tags;'
)
FILE = "power_plants_it.json"

MIN_MW = 50.0  # declared capacity threshold (documented in the interim file and in docs/LICENZE.md/PORTING)

# OSM wiki, plant:output:electricity: a number with an optional SI unit; no unit means watts.
_UNITS = {"w": 1e-6, "kw": 1e-3, "mw": 1.0, "gw": 1e3, "tw": 1e6}
_VALUE = re.compile(r"^\s*(\d+(?:\.\d+|,\d{1,2})?)\s*([kKmMgGtT]?[wW])?\s*$")
KEEP_TAGS = ("name", "operator", "plant:source", "plant:method", "plant:type", "plant:output:electricity",
             "wikidata", "start_date", "ref:EU:ENTSOE", "ref")


def query_url() -> str:
    return ENDPOINT + urllib.parse.quote(QUERY)


def parse_mw(value: str | None) -> float | None:
    """'1.2 GW' → 1200.0; '450 MW' → 450.0; '20000000' (watts) → 20.0. A decimal comma with one or two digits
    ('107,5 MW', Italian mappers) is read as a decimal point; three digits after a comma ('1,122 MW') are ambiguous.
    None when not a single plain value (lists with ';', ranges, 'yes', peak 'MWp', free text)."""
    m = _VALUE.match(value or "")
    if not m:
        return None
    unit = (m.group(2) or "W").lower()
    return float(m.group(1).replace(",", ".")) * _UNITS[unit]


def split_sources(value: str | None) -> list[str]:
    """'gas;oil' → ['gas', 'oil'] (OSM multi-value separator is ';')."""
    return [p.strip().lower() for p in (value or "").split(";") if p.strip()]


def element_point(el: dict) -> tuple[float, float] | None:
    if el.get("type") == "node":
        lat, lon = el.get("lat"), el.get("lon")
    else:
        c = el.get("center") or {}
        lat, lon = c.get("lat"), c.get("lon")
    if lat is None or lon is None:
        return None
    return round(lon, 6), round(lat, 6)


def build_plants(elements: list[dict], min_mw: float = MIN_MW) -> tuple[list[dict], dict]:
    """Keep plants with a readable declared output >= min_mw. Returns (plants, counts of what was dropped)."""
    plants = []
    dropped = {"output_yes": 0, "unreadable_output": 0, "below_threshold": 0, "no_position": 0}
    for el in elements:
        tags = el.get("tags") or {}
        mw = parse_mw(tags.get("plant:output:electricity"))
        if mw is None:
            # plant:output:electricity=yes means "it produces power, capacity not stated": no number to keep
            dropped["output_yes" if tags.get("plant:output:electricity") == "yes" else "unreadable_output"] += 1
            continue
        if mw < min_mw:
            dropped["below_threshold"] += 1
            continue
        pt = element_point(el)
        if pt is None:
            dropped["no_position"] += 1
            continue
        plants.append({
            "osm": f"{el['type']}/{el['id']}",
            "name": tags.get("name"),
            "operator": tags.get("operator"),
            "output_mw": round(mw, 3),
            "output_raw": tags["plant:output:electricity"],
            "sources": split_sources(tags.get("plant:source")),
            "plant_method": tags.get("plant:method"),
            "wikidata": tags.get("wikidata"),
            "lon": pt[0],
            "lat": pt[1],
        })
    plants.sort(key=lambda p: (-p["output_mw"], p["osm"]))
    return plants, dropped


class OsmCentrali(Source):
    info = SourceInfo(
        id="osm_centrali",
        title="Centrali elettriche in Italia (OpenStreetMap, power=plant, potenza dichiarata)",
        publisher="OpenStreetMap contributors",
        homepage="https://www.openstreetmap.org/copyright",
        license="ODbL 1.0 (© OpenStreetMap contributors, osm.org/copyright). I file derivati sono ODbL",
        description="Elementi OSM power=plant in Italia con plant:output:electricity (potenza dichiarata) e "
        f"plant:source (fonte). Si tengono solo le centrali con potenza dichiarata di almeno {MIN_MW:g} MW; "
        "posizione = punto (nodi) o centro (aree) calcolato da Overpass. Sostituisce Terna e GSE, esclusi per licenza.",
        used_for=["Risorse: centrali elettriche"],
    )

    def fetch(self, force=False):
        self.download(query_url(), FILE, force=force)

    def process(self):
        doc = json.loads((self.raw_dir / FILE).read_text())
        elements = doc.get("elements", [])
        if not elements:
            raise ValueError("Overpass returned no elements")
        plants, dropped = build_plants(elements)
        return {
            "vintage": "OpenStreetMap via Overpass, " + (doc.get("osm3s", {}).get("timestamp_osm_base") or "data di scarico"),
            "_files": [FILE],
            "min_mw": MIN_MW,
            "declared": len(elements),
            "kept": len(plants),
            "dropped": dropped,
            "plants": plants,
        }
