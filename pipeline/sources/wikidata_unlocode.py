"""Coordinates of Italian UN/LOCODE places (ports) from Wikidata, keyed by the UN/LOCODE (property P1937)."""

from __future__ import annotations

import csv
import math
import urllib.parse

from ..core.source import Source, SourceInfo

ENDPOINT = "https://query.wikidata.org/sparql"
# Every item with a UN/LOCODE starting with IT (Italy) and a coordinate; `port` is true when the item is
# an instance (or subclass of an instance) of "port" (Q44782). The code is the only join key used.
QUERY = """SELECT ?item ?code ?lat ?lon ?lab ?port WHERE {
  ?item wdt:P1937 ?code . FILTER(STRSTARTS(?code,"IT"))
  ?item p:P625/psv:P625 ?c . ?c wikibase:geoLatitude ?lat ; wikibase:geoLongitude ?lon .
  OPTIONAL { ?item rdfs:label ?lab FILTER(LANG(?lab)="it") }
  BIND(EXISTS { ?item wdt:P31/wdt:P279* wd:Q44782 } AS ?port)
}"""
URL = ENDPOINT + "?" + urllib.parse.urlencode({"query": QUERY})
FILE = "wikidata_unlocode_it.csv"

# Second query: Italian port items (instance of a subclass of "port") with the municipality they are in (P131) and
# their number of Wikipedia articles (sitelinks). A UN/LOCODE place that is only a town point is moved to the port
# item of the same municipality: joined by the municipality's Wikidata id, never by name.
PORT_QUERY = """SELECT ?item ?lab ?lat ?lon ?adm ?sl (GROUP_CONCAT(DISTINCT ?c; separator=" ") AS ?cls) WHERE {
  ?item wdt:P31/wdt:P279* wd:Q44782 ; wdt:P17 wd:Q38 ; wdt:P131 ?adm ; wikibase:sitelinks ?sl .
  ?item p:P625/psv:P625 ?co . ?co wikibase:geoLatitude ?lat ; wikibase:geoLongitude ?lon .
  ?item wdt:P31 ?c .
  OPTIONAL { ?item rdfs:label ?lab FILTER(LANG(?lab)="it") }
} GROUP BY ?item ?lab ?lat ?lon ?adm ?sl"""
PORT_URL = ENDPOINT + "?" + urllib.parse.urlencode({"query": PORT_QUERY})
PORT_FILE = "wikidata_porti_it.csv"
# Not the commercial port: water-bus stops, arsenals, naval bases, and Q100355757 (a water-bus stop subtype)
NOT_A_PORT = {"Q16938673", "Q1745026", "Q1324633", "Q100355757"}
PORT_MAX_KM = 10.0     # a port item farther than this from the town point is not that town's port
PORT_MIN_SITELINKS = 1  # an item no Wikipedia describes (e.g. the archaeological Roman port of Bari) is not used


def parse(rows) -> dict:
    """code → {lat, lon, basis, qid, label, candidates}.

    Several items can carry one code (the municipality and its port). The item that is a port wins
    (`basis: "port"`); otherwise the municipality's own point is used (`basis: "locality"`, a town
    centre, which can be some km from the quay). Ties are broken by the lowest Wikidata number, and
    the number of competing items is kept in `candidates`."""
    by_code: dict[str, list[dict]] = {}
    for r in rows:
        code = (r["code"] or "").strip().upper().replace(" ", "")
        if not code.startswith("IT") or not r["lat"] or not r["lon"]:
            continue
        qid = r["item"].rsplit("/", 1)[-1]
        by_code.setdefault(code, []).append({
            "qid": qid, "label": r.get("lab") or None, "lat": round(float(r["lat"]), 5),
            "lon": round(float(r["lon"]), 5), "basis": "port" if r["port"] == "true" else "locality"})
    out = {}
    for code, items in sorted(by_code.items()):
        items.sort(key=lambda i: (i["basis"] != "port", int(i["qid"][1:])))
        out[code] = {**items[0], "candidates": len(items)}
    return out


def km(lat1, lon1, lat2, lon2) -> float:
    x = (lon2 - lon1) * math.cos(math.radians((lat1 + lat2) / 2)) * 111.32
    return math.hypot(x, (lat2 - lat1) * 110.57)


def port_items(rows) -> dict[str, list[dict]]:
    """municipality qid → its port items (excluding NOT_A_PORT classes)."""
    out: dict[str, list[dict]] = {}
    for r in rows:
        cls = {c.rsplit("/", 1)[-1] for c in (r.get("cls") or "").split()}
        if cls & NOT_A_PORT or not r.get("lat") or not r.get("lon"):
            continue
        out.setdefault(r["adm"].rsplit("/", 1)[-1], []).append({
            "qid": r["item"].rsplit("/", 1)[-1], "label": r.get("lab") or None, "lat": round(float(r["lat"]), 5),
            "lon": round(float(r["lon"]), 5), "sitelinks": int(r.get("sl") or 0)})
    return out


def move_to_ports(places: dict, items: dict[str, list[dict]]) -> int:
    """Move each `locality` place onto the port item of its municipality: within PORT_MAX_KM, with at least
    PORT_MIN_SITELINKS; the most described one wins, then the nearest. Keeps the town point in `locality_point`.
    Returns how many were moved."""
    moved = 0
    for p in places.values():
        if p["basis"] != "locality":
            continue
        cands = [(i["sitelinks"], -km(p["lat"], p["lon"], i["lat"], i["lon"]), i) for i in items.get(p["qid"], [])]
        cands = [c for c in cands if -c[1] <= PORT_MAX_KM and c[0] >= PORT_MIN_SITELINKS]
        if not cands:
            continue
        cands.sort(key=lambda c: (-c[0], -c[1], int(c[2]["qid"][1:])))
        best = cands[0][2]
        p["locality_point"] = {"lat": p["lat"], "lon": p["lon"]}
        p.update({"lat": best["lat"], "lon": best["lon"], "basis": "port_in_municipality", "port_qid": best["qid"],
                  "port_label": best["label"]})
        moved += 1
    return moved


class WikidataUnlocode(Source):
    info = SourceInfo(
        id="wikidata_unlocode",
        title="Wikidata: coordinate dei luoghi italiani con codice UN/LOCODE",
        publisher="Wikidata (Wikimedia Foundation)",
        homepage="https://www.wikidata.org/wiki/Wikidata:Licensing",
        license="CC0 1.0 (dati strutturati di Wikidata, pubblico dominio; wikidata.org/wiki/Wikidata:Licensing). "
        "Il codice UN/LOCODE è la chiave (P1937); la lista UNECE originale NON è usata perché la sua licenza è incerta",
        description="Per ogni voce Wikidata con UN/LOCODE italiano (ITxxx) e coordinate: posizione WGS84. Serve solo "
        "per piazzare i porti di cui ISTAT dà il traffico. Dove esiste una voce 'porto' con quel codice si usa quella; "
        "altrimenti la voce 'porto' dello stesso comune (P131) entro 10 km, la più citata da Wikipedia; solo se non "
        "c'è, il punto del comune/località (`basis`), che può distare qualche km dalla banchina. Due query SPARQL "
        "pubbliche, senza chiave; non versionate: fa fede lo sha256 del manifest.",
        used_for=["Posizione dei porti sulla mappa"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force, headers={"Accept": "text/csv"})
        self.download(PORT_URL, PORT_FILE, force=force, headers={"Accept": "text/csv"})

    def process(self):
        with open(self.raw_dir / FILE, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        if not rows or "code" not in rows[0]:
            raise ValueError("unexpected Wikidata response (no 'code' column)")
        places = parse(rows)
        with open(self.raw_dir / PORT_FILE, encoding="utf-8", newline="") as f:
            prow = list(csv.DictReader(f))
        if not prow or "adm" not in prow[0]:
            raise ValueError("unexpected Wikidata response for port items (no 'adm' column)")
        moved = move_to_ports(places, port_items(prow))
        n_port = sum(1 for p in places.values() if p["basis"] == "port")
        print(f"    {len(places)} Italian UN/LOCODEs with coordinates ({n_port} from a port item, {moved} moved to "
              "the port of their municipality)")
        return {"vintage": "Wikidata, interrogazione SPARQL (P1937 + P625; porti per comune P131)",
                "_files": [FILE, PORT_FILE], "places": places}
