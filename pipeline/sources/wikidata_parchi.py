"""Italian national parks from Wikidata (CC0), keyed by the official EUAP code.

The EUAP (MASE, CC BY 4.0) has no downloadable file today: dati.gov.it only links the ministry's WMS view service
(wms.pcn.minambiente.it, plain http, no bulk feature download) and the WFS path answers HTTP 500. Wikidata carries
the official code (P4800, "EUAP ID") for the parks, so the list is: items that are instances of "parco nazionale"
(Q46169, or Q108047890 for the Dolomiti Bellunesi) with country Italy and an EUAP code. Parks without a code in
Wikidata (Asinara, Pantelleria) cannot be matched by code and are left out.

Area: Wikidata often holds several, conflicting area statements for a park. The rule (documented, no values
typed in): a preferred-rank statement wins; otherwise, if all statements agree within AREA_TOLERANCE the most
recent one (point in time, then the largest) is taken; otherwise `area_km2` is null and every candidate is kept
in `area_candidates_km2`. Areas under MIN_PLAUSIBLE_KM2 are also dropped to null (a unit error: Val Grande is
filed as 0.17 km²).
"""

from __future__ import annotations

import json
import re
import urllib.parse

from ..core.source import Source, SourceInfo
from .wikidata_unesco import ENDPOINT, parse_point, qid

QUERY = """
SELECT ?item ?euap ?it ?en ?coord ?m2 ?rank ?t WHERE {
  VALUES ?cls { wd:Q46169 wd:Q108047890 }
  ?item wdt:P31 ?cls ; wdt:P17 wd:Q38 ; wdt:P4800 ?euap .
  OPTIONAL { ?item wdt:P625 ?coord }
  OPTIONAL { ?item rdfs:label ?it FILTER(LANG(?it) = "it") }
  OPTIONAL { ?item rdfs:label ?en FILTER(LANG(?en) = "en") }
  OPTIONAL {
    ?item p:P2046 ?st .
    ?st psn:P2046/wikibase:quantityAmount ?m2 ; wikibase:rank ?rank .
    OPTIONAL { ?st pq:P585 ?t }
  }
}
"""
FILE = "parchi_nazionali.json"
AREA_TOLERANCE = 0.02      # statements within 2 % of each other count as the same value
MIN_PLAUSIBLE_KM2 = 1.0    # below this a Wikidata "area" is a unit error, not a park
_EUAP = re.compile(r"^EUAP\d{4}$")


def query_url() -> str:
    return ENDPOINT + urllib.parse.quote(" ".join(QUERY.split()))


def choose_area(stmts: list[tuple[float, bool, str]]) -> tuple[float | None, list[float]]:
    """stmts: (km², preferred rank?, point-in-time ISO string or ''). Returns (area or None, sorted candidates)."""
    cands = sorted({round(a, 3) for a, _, _ in stmts})
    if not stmts:
        return None, cands
    pref = {round(a, 3) for a, p, _ in stmts if p}
    if len(pref) == 1:
        area = next(iter(pref))
    elif len(pref) > 1:
        return None, cands
    else:
        lo, hi = cands[0], cands[-1]
        if hi - lo > AREA_TOLERANCE * hi:
            return None, cands
        area = max((s for s in stmts), key=lambda s: (s[2], s[0]))[0]
        area = round(area, 3)
    if area < MIN_PLAUSIBLE_KM2:
        return None, cands
    return area, cands


def build_parks(rows: list[dict]) -> list[dict]:
    parks: dict[str, dict] = {}
    for r in rows:
        code = r["euap"]["value"]
        if not _EUAP.match(code):
            continue
        p = parks.setdefault(code, {"euap": code, "qid": qid(r["item"]["value"]), "name": None, "name_en": None,
                                    "points": set(), "stmts": set()})
        p["name"] = p["name"] or r.get("it", {}).get("value")
        p["name_en"] = p["name_en"] or r.get("en", {}).get("value")
        pt = parse_point(r.get("coord", {}).get("value"))
        if pt:
            p["points"].add(pt)
        if "m2" in r:
            p["stmts"].add((float(r["m2"]["value"]) / 1e6, r["rank"]["value"].endswith("PreferredRank"),
                            r.get("t", {}).get("value", "")))
    out = []
    for code in sorted(parks):
        p = parks[code]
        area, cands = choose_area(sorted(p["stmts"]))
        pts = sorted(p["points"])
        out.append({
            "euap": code,
            "qid": p["qid"],
            "name": p["name"] or p["name_en"],
            "lon": pts[0][0] if pts else None,
            "lat": pts[0][1] if pts else None,
            "area_km2": area,
            "area_candidates_km2": cands,
        })
    return out


class WikidataParchi(Source):
    info = SourceInfo(
        id="wikidata_parchi",
        title="Parchi nazionali italiani con codice EUAP (Wikidata)",
        publisher="Wikidata (Wikimedia Foundation)",
        homepage="https://www.wikidata.org/wiki/Property:P4800",
        license="CC0 1.0 (dati strutturati di Wikidata). Il codice EUAP è quello ufficiale del MASE (CC BY 4.0)",
        description="Istanze di «parco nazionale» con paese Italia e codice EUAP (P4800), coordinate (P625) e "
        "superficie (P2046, normalizzata in km²). Si usa Wikidata perché l'EUAP del MASE non ha un file scaricabile: "
        "dati.gov.it rimanda a un servizio WMS di sola consultazione.",
        used_for=["Meraviglie: parchi nazionali"],
    )

    def fetch(self, force=False):
        self.download(query_url(), FILE, force=force)

    def process(self):
        rows = json.loads((self.raw_dir / FILE).read_text())["results"]["bindings"]
        parks = build_parks(rows)
        if not parks:
            raise ValueError("no national parks found")
        return {
            "vintage": "Wikidata (query SPARQL, snapshot della data di scarico)",
            "_files": [FILE],
            "count": len(parks),
            "parks": parks,
        }
