"""UNESCO World Heritage Sites in Italy, from Wikidata (CC0).

The UNESCO World Heritage List files themselves are excluded (docs/LICENZE.md); Wikidata carries the same
facts as CC0: "heritage designation" (P1435) = World Heritage Site (Q9259), country (P17) Italy (Q38), the UNESCO
site id (P757), coordinates (P625) and the administrative containment chain (P131) whose ISTAT code (P635)
identifies the municipality.

Three SPARQL queries (plain GET URLs, so each answer is cached with a manifest entry):

* sites       - one row per (item, UNESCO id, coordinate): the main item of each site;
* comuni      - the municipalities (6-digit ISTAT code, PRO_COM_T) found by climbing P131 from the main item;
* components  - Italian parts (P361 / P527) of the site with their own coordinates and municipalities.

Transnational and serial sites make the main item's coordinate unreliable (the Primeval Beech Forests sit at
15 E 49 N, in Czechia; the Pile dwellings at the Swiss lake). The interim file therefore keeps every point
Wikidata gives (main item and Italian components); the builder picks the ones that fall on Italian land.
"""

from __future__ import annotations

import json
import re
import urllib.parse
from collections import defaultdict

from ..core.source import Source, SourceInfo

ENDPOINT = "https://query.wikidata.org/sparql?format=json&query="
ENTITY = "http://www.wikidata.org/entity/"

SITES_Q = """
SELECT ?item ?unesco ?coord ?it ?en WHERE {
  ?item wdt:P1435 wd:Q9259 ; wdt:P17 wd:Q38 ; wdt:P757 ?unesco .
  OPTIONAL { ?item wdt:P625 ?coord }
  OPTIONAL { ?item rdfs:label ?it FILTER(LANG(?it) = "it") }
  OPTIONAL { ?item rdfs:label ?en FILTER(LANG(?en) = "en") }
}
"""

COMUNI_Q = """
SELECT DISTINCT ?item ?code WHERE {
  ?item wdt:P1435 wd:Q9259 ; wdt:P17 wd:Q38 ; wdt:P757 ?unesco .
  ?item wdt:P131* ?c .
  ?c wdt:P635 ?code .
  FILTER(STRLEN(?code) = 6)
}
"""

COMPONENTS_Q = """
SELECT DISTINCT ?item ?part ?coord ?it ?en ?code WHERE {
  ?item wdt:P1435 wd:Q9259 ; wdt:P17 wd:Q38 ; wdt:P757 ?unesco .
  { ?part wdt:P361 ?item } UNION { ?item wdt:P527 ?part }
  ?part wdt:P17 wd:Q38 ; wdt:P625 ?coord .
  FILTER(?part != ?item)
  OPTIONAL { ?part rdfs:label ?it FILTER(LANG(?it) = "it") }
  OPTIONAL { ?part rdfs:label ?en FILTER(LANG(?en) = "en") }
  OPTIONAL { ?part wdt:P131* ?c . ?c wdt:P635 ?code . FILTER(STRLEN(?code) = 6) }
}
"""

QUERIES = {"sites": SITES_Q, "comuni": COMUNI_Q, "components": COMPONENTS_Q}
FILES = {k: f"{k}.json" for k in QUERIES}

_POINT = re.compile(r"^Point\(\s*(-?[\d.]+)\s+(-?[\d.]+)\s*\)$")
_UNESCO_ID = re.compile(r"^(\d+)")


def query_url(q: str) -> str:
    return ENDPOINT + urllib.parse.quote(" ".join(q.split()))


def parse_point(wkt: str | None) -> tuple[float, float] | None:
    """'Point(lon lat)' → (lon, lat), 6 decimals; None when absent or not a point."""
    m = _POINT.match(wkt or "")
    if not m:
        return None
    lon, lat = float(m.group(1)), float(m.group(2))
    if not (-180 <= lon <= 180 and -90 <= lat <= 90):
        return None
    return round(lon, 6), round(lat, 6)


def qid(uri: str) -> str:
    return uri.rsplit("/", 1)[-1]


def unesco_number(raw: str) -> str | None:
    """'1024rev' / '174quater' → '1024' / '174'. UNESCO's id is the leading number; the suffix marks an
    extension or a revision of the same site."""
    m = _UNESCO_ID.match(raw.strip())
    return m.group(1) if m else None


def _val(row: dict, key: str) -> str | None:
    return row[key]["value"] if key in row else None


def _rows(path) -> list[dict]:
    return json.loads(path.read_text())["results"]["bindings"]


def build_sites(sites: list[dict], comuni: list[dict], components: list[dict]) -> list[dict]:
    """Group the query rows into one record per UNESCO site number.

    Several Wikidata items can carry the same UNESCO id (the city and its historic centre, the Appian Way
    and its Italian article): the main one is the item that has coordinates, then the lowest Q number.
    Every item's id stays in `wikidata_ids`.
    """
    items: dict[str, dict] = {}
    for r in sites:
        q = qid(r["item"]["value"])
        it = items.setdefault(q, {"qid": q, "ids": set(), "raw_ids": set(), "points": set(), "name_it": None, "name_en": None})
        raw = _val(r, "unesco")
        num = unesco_number(raw) if raw else None
        if num:
            it["ids"].add(num)
            it["raw_ids"].add(raw)
        p = parse_point(_val(r, "coord"))
        if p:
            it["points"].add(p)
        it["name_it"] = it["name_it"] or _val(r, "it")
        it["name_en"] = it["name_en"] or _val(r, "en")

    codes: dict[str, set] = defaultdict(set)
    for r in comuni:
        codes[qid(r["item"]["value"])].add(r["code"]["value"])

    parts: dict[str, dict[str, dict]] = defaultdict(dict)
    for r in components:
        part_q = qid(r["part"]["value"])
        c = parts[qid(r["item"]["value"])].setdefault(
            part_q, {"qid": part_q, "points": set(), "istat": set(), "name": None})
        p = parse_point(_val(r, "coord"))
        if p:
            c["points"].add(p)
        if _val(r, "code"):
            c["istat"].add(r["code"]["value"])
        c["name"] = c["name"] or _val(r, "it") or _val(r, "en")

    by_id: dict[str, list[dict]] = defaultdict(list)
    for it in items.values():
        for num in it["ids"]:
            by_id[num].append(it)

    out = []
    for num, group in by_id.items():
        group.sort(key=lambda i: (not i["points"], int(i["qid"][1:])))
        main = group[0]
        comps: dict[str, dict] = {}
        for it in group:
            comps.update(parts.get(it["qid"], {}))
        comps.pop(main["qid"], None)
        out.append({
            "unesco_id": num,
            "unesco_id_raw": sorted({r for it in group for r in it["raw_ids"] if unesco_number(r) == num}),
            "qid": main["qid"],
            "wikidata_ids": sorted({it["qid"] for it in group}, key=lambda s: int(s[1:])),
            "name": main["name_it"] or main["name_en"] or (group[-1]["name_it"] or group[-1]["name_en"]),
            "name_en": main["name_en"],
            "points": [{"lon": p[0], "lat": p[1]} for p in sorted(main["points"])],
            "istat": sorted(set().union(*(codes.get(it["qid"], set()) for it in group))),
            "components": [
                {"qid": c["qid"], "name": c["name"], "istat": sorted(c["istat"]),
                 "points": [{"lon": p[0], "lat": p[1]} for p in sorted(c["points"])]}
                for c in sorted(comps.values(), key=lambda c: int(c["qid"][1:]))
            ],
        })
    out.sort(key=lambda s: int(s["unesco_id"]))
    return out


class WikidataUnesco(Source):
    info = SourceInfo(
        id="wikidata_unesco",
        title="Siti UNESCO Patrimonio dell'umanità in Italia (Wikidata)",
        publisher="Wikidata (Wikimedia Foundation)",
        homepage="https://www.wikidata.org/wiki/Q9259",
        license="CC0 1.0 (dati strutturati di Wikidata, wikidata.org/wiki/Wikidata:Licensing)",
        description="Elementi Wikidata con designazione «Patrimonio dell'umanità» (P1435 = Q9259), paese Italia (P17), "
        "identificativo UNESCO del sito (P757), coordinate (P625), comune di appartenenza risalendo P131 fino a un "
        "elemento con codice ISTAT (P635, 6 cifre). Si usa Wikidata e non il file della Lista UNESCO, la cui "
        "licenza non consente la ripubblicazione.",
        used_for=["Meraviglie: siti UNESCO"],
    )

    def fetch(self, force=False):
        for key, q in QUERIES.items():
            self.download(query_url(q), FILES[key], force=force)

    def process(self):
        sites = _rows(self.raw_dir / FILES["sites"])
        comuni = _rows(self.raw_dir / FILES["comuni"])
        components = _rows(self.raw_dir / FILES["components"])
        recs = build_sites(sites, comuni, components)
        if not recs:
            raise ValueError("no UNESCO sites found")
        return {
            "vintage": "Wikidata (query SPARQL, snapshot della data di scarico)",
            "_files": list(FILES.values()),
            "count": len(recs),
            "sites": recs,
        }
