"""Coordinates of Italian UN/LOCODE places (ports) from Wikidata, keyed by the UN/LOCODE (property P1937)."""

from __future__ import annotations

import csv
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


class WikidataUnlocode(Source):
    info = SourceInfo(
        id="wikidata_unlocode",
        title="Wikidata: coordinate dei luoghi italiani con codice UN/LOCODE",
        publisher="Wikidata (Wikimedia Foundation)",
        homepage="https://www.wikidata.org/wiki/Wikidata:Licensing",
        license="CC0 1.0 (dati strutturati di Wikidata, pubblico dominio; wikidata.org/wiki/Wikidata:Licensing). "
        "Il codice UN/LOCODE è la chiave (P1937); la lista UNECE originale NON è usata perché la sua licenza è incerta",
        description="Per ogni voce Wikidata con UN/LOCODE italiano (ITxxx) e coordinate: posizione WGS84. Serve solo "
        "per piazzare i porti di cui ISTAT dà il traffico. Dove esiste una voce 'porto' si usa quella, altrimenti il "
        "punto del comune/località (`basis`), che può distare qualche km dalla banchina. Query SPARQL pubblica, "
        "senza chiave; non è versionata: fa fede lo sha256 del manifest.",
        used_for=["Posizione dei porti sulla mappa"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force, headers={"Accept": "text/csv"})

    def process(self):
        with open(self.raw_dir / FILE, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        if not rows or "code" not in rows[0]:
            raise ValueError("unexpected Wikidata response (no 'code' column)")
        places = parse(rows)
        n_port = sum(1 for p in places.values() if p["basis"] == "port")
        print(f"    {len(places)} Italian UN/LOCODEs with coordinates ({n_port} from a port item)")
        return {"vintage": "Wikidata, interrogazione SPARQL (P1937 + P625)", "_files": [FILE], "places": places}
