"""Meraviglie: siti UNESCO, parchi nazionali e grandi atenei, scelti da regole pubblicate nel file.

* unesco: tutti i siti UNESCO italiani di Wikidata (`wikidata_unesco`). Posizione: il primo punto del sito
  (principale, poi i componenti nell'ordine del file) che cade su terra italiana; un punto in acqua si aggancia alla
  terra italiana entro 2 anelli, mai su terra estera. Un sito senza alcun punto italiano non compare (lo dice il build
  e LIMITI.md). Wikidata non distingue siti culturali e naturali: tutti `landmark`.
* national_park: i parchi nazionali di `wikidata_parchi` (codice EUAP del MASE). Posizione: il punto di Wikidata.
* research_university: i 20 atenei con più iscritti (`mur_atenei`), esclusi i telematici (tipologia MUR), sulla cella-banner della città della loro
  provincia: il codice MUR contiene il codice provincia ISTAT storico (COD_PROV), uguale alle prime tre cifre del
  PRO_COM_T del comune capoluogo della città. Nessun nome viene usato per unire.

Nessun elenco scritto a mano: le tre regole scelgono per criterio (tutti, tutti, i primi 20 per iscritti).
Scrive web/data/wonders.json (caricato subito; poche decine di kB).
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from ..core.hexgrid import HexGrid
from ..core.paths import WEB_DATA
from ..core.store import load_interim, load_interim_payload, write_web
from .resources import Placer, settle

REQUIRES = ["_world", "wikidata_unesco", "wikidata_parchi", "mur_atenei", "istat_confini", "cities.json"]
PRODUCES = ["wonders.json"]

N_UNIVERSITIES = 20
KINDS = {"natural", "recreation", "coastal", "monument", "university", "landmark"}
SOURCES = ["wikidata_unesco", "wikidata_parchi", "mur_atenei"]


def tidy(name: str | None) -> str:
    """Nome con gli spazi normalizzati e la prima lettera maiuscola (Wikidata scrive molte etichette in minuscolo)."""
    name = " ".join((name or "").split())
    return name[:1].upper() + name[1:]


_CUT = re.compile(r"\s*(?:[,:;(]|\s[-–]\s)")
MIN_HEAD = 14  # un nome breve più corto di così (es. «Cattedrale») non dice niente: si prosegue al taglio dopo


def short_name(name: str, limit: int = 34) -> str:
    """Nome breve per la mappa: fino al primo taglio (virgola, due punti, parentesi, trattino) che lascia almeno
    MIN_HEAD caratteri; se resta più lungo di `limit`, taglia sull'ultima parola intera."""
    head = name
    for m in _CUT.finditer(name):
        if m.start() >= MIN_HEAD:
            head = name[:m.start()].strip()
            break
    if len(head) <= limit:
        return head
    return head[:limit].rsplit(" ", 1)[0] + "…"


_PARK = re.compile(r"^Parco nazionale\s+(?:(?:dell'|d')|(?:del|dei|della|delle|di|degli|dello)\s+)?", re.I)


def park_short(name: str) -> str:
    """«Parco nazionale dei Monti Sibillini» → «Monti Sibillini» (nome breve per la mappa)."""
    return tidy(short_name(_PARK.sub("", name, count=1) or name))


def rules(unesco_n: int, parks_n: int, univ_year: str, unis_total: int) -> list[dict]:
    return [
        {"id": "unesco", "kind": "landmark", "kinds": ["landmark"], "year": None,
         "text": f"Tutti i {unesco_n} siti UNESCO del Patrimonio mondiale in Italia che Wikidata elenca (snapshot della "
                 "data di scarico; la lista UNESCO ufficiale non è usata per licenza). Ordinati per numero UNESCO. "
                 "Posizione: il punto principale del sito se cade su terra italiana, altrimenti il primo componente "
                 "su terra italiana; i siti seriali sono un solo simbolo. Wikidata non distingue siti culturali e "
                 "naturali, quindi tutti si disegnano come monumenti."},
        {"id": "national_park", "kind": "natural", "kinds": ["natural"], "year": None,
         "text": f"I {parks_n} parchi nazionali italiani che Wikidata riporta con il codice EUAP del Ministero "
                 "dell'Ambiente (MASE). Ordinati per superficie, dal più grande; i parchi senza superficie certa "
                 "(Wikidata ha valori in conflitto) vengono dopo, in ordine di codice EUAP. Solo il punto, non il confine."},
        {"id": "research_university", "kind": "university", "kinds": ["university"], "year": univ_year,
         "text": f"I {N_UNIVERSITIES} atenei con più iscritti nell'anno accademico {univ_year} (MUR, Ufficio Statistica; "
                 f"{unis_total} atenei in tutto; le università telematiche, senza un campus da mettere sulla mappa, non entrano "
                 "nella classifica). Ogni ateneo sta sulla cella-banner della città "
                 "(provincia) indicata dal codice MUR, che può non essere il comune della sede."},
    ]


def _pick_point(place: Placer, site: dict):
    """(x, y, cell, origine, codici ISTAT del punto) del primo punto del sito su terra italiana, o None."""
    cands = [(p, "principale", site.get("istat") or []) for p in site.get("points") or []]
    for c in site.get("components") or []:
        cands += [(p, "componente", c.get("istat") or []) for p in c.get("points") or []]
    for p, origin, istat in cands:
        x, y, cell = place(p["lon"], p["lat"])
        if cell >= 0:
            return x, y, cell, origin, istat
    return None


class Where:
    """Comune, regione e città di un punto, per codice."""

    def __init__(self, world: dict, conf: dict):
        self.world = world
        self.abbr = {s["fips"]: s["abbr"] for s in conf["states"]}
        self.region_of = {c["geoid"]: c["state_fips"] for c in conf["counties"]}
        self.city_of = {g: c["id"] for c in json.loads((WEB_DATA / "cities.json").read_text()) for g in c["counties"]}
        self.known = set(world["counties"])

    def of(self, cell: int, istat: list[str] | None = None) -> dict:
        """county: l'unico codice ISTAT del punto se è sulla mappa, altrimenti il comune al centro della cella."""
        w = self.world
        county = istat[0] if istat and len(istat) == 1 and istat[0] in self.known else None
        if county is None and w["county"][cell] >= 0:
            county = w["counties"][w["county"][cell]]
        if county is not None:
            state = self.abbr[self.region_of[county]]
        else:
            state = self.abbr[w["states"][w["owner"][cell]]]
        return {"county": county, "cbsa": self.city_of.get(county), "state": state}


def unesco_wonders(place: Placer, where: Where, data: dict):
    out, skipped = [], []
    sites = sorted(data["sites"], key=lambda s: int(s["unesco_id"]))
    for s in sites:
        pt = _pick_point(place, s)
        name = tidy(s.get("name") or s.get("name_en"))
        if pt is None:
            skipped.append(f"{s['unesco_id']} {name}")
            continue
        x, y, cell, origin, istat = pt
        x, y, _ = settle(x, y, cell, place.grid)
        out.append({"id": f"unesco-{s['unesco_id']}", "name": name, "short": short_name(name), "kind": "landmark",
                    "rule": "unesco", "rank": len(out) + 1,
                    "metrics": {"unesco_id": s["unesco_id"], "wikidata": s["qid"], "name_en": s.get("name_en"),
                                "point": origin},
                    "x": x, "y": y, "cell": cell, "cells": None, **where.of(cell, istat), "curated": False})
    return out, skipped


def park_wonders(place: Placer, where: Where, data: dict):
    parks = sorted(data["parks"], key=lambda p: (p["area_km2"] is None, -(p["area_km2"] or 0), p["euap"]))
    out, skipped = [], []
    for p in parks:
        x, y, cell = place(p["lon"], p["lat"])
        if cell < 0:
            skipped.append(f"{p['euap']} {p['name']}")
            continue
        x, y, _ = settle(x, y, cell, place.grid)
        name = tidy(p["name"])
        out.append({"id": f"euap-{p['euap']}", "name": name, "short": park_short(name),
                    "kind": "natural", "rule": "national_park", "rank": len(out) + 1,
                    "metrics": {"area_km2": p["area_km2"], "euap": p["euap"], "wikidata": p["qid"]},
                    "x": x, "y": y, "cell": cell, "cells": None, **where.of(cell), "curated": False})
    return out, skipped


def university_wonders(cities: list[dict], data: dict, n: int = N_UNIVERSITIES):
    """I primi `n` atenei per iscritti, sulla cella-banner della città il cui comune capoluogo inizia col COD_PROV."""
    by_prov: dict[str, list[dict]] = {}
    for c in cities:
        by_prov.setdefault(c["seat_code"][:3], []).append(c)
    # Telematic universities have no campus to put on the map (MUR "Universita Telematica"): left out of the rule.
    atenei = sorted((a for a in data["atenei"] if "telematic" not in (a.get("kind") or "").lower()),
                    key=lambda a: (-a["enrolled"], a["code"]))
    out, skipped = [], []
    for a in atenei:
        if len(out) == n:
            break
        cand = by_prov.get(a["province_istat"])
        if not cand:
            skipped.append(f"{a['code']} {a['name']}")
            continue
        city = max(cand, key=lambda c: c.get("population") or 0)
        name = tidy(a["name"])
        out.append({"id": f"ateneo-{a['code']}", "name": name, "short": tidy(a.get("short_name") or a["name"]),
                    "kind": "university", "rule": "research_university", "rank": len(out) + 1,
                    "metrics": {"enrolled": a["enrolled"], "year": data["academic_year"], "kind": a.get("kind"),
                                "state_run": a.get("state"), "seat_city": a.get("seat_city"),
                                "city_id": city["id"]},
                    "x": city["x"], "y": city["y"], "cell": city["cell"], "cells": None, "county": city["seat_code"],
                    "cbsa": city["id"], "state": city["states"][0], "curated": False})
    return out, skipped


def build() -> None:
    world = load_interim("_world")
    conf = load_interim("istat_confini")
    place = Placer(world)
    where = Where(world, conf)
    cities = json.loads((WEB_DATA / "cities.json").read_text())
    un_p, pk_p, mu_p = (load_interim_payload(n) for n in SOURCES)
    un, un_skip = unesco_wonders(place, where, un_p["data"])
    pk, pk_skip = park_wonders(place, where, pk_p["data"])
    uni, uni_skip = university_wonders(cities, mu_p["data"])
    mu = mu_p["data"]
    doc = {
        "version": 1,
        "vintage": {"unesco": un_p.get("vintage"), "parks": pk_p.get("vintage"), "universities": mu_p.get("vintage")},
        "sources": SOURCES,
        "rules": rules(len(un), len(pk), mu["academic_year"], mu["count"]),
        "national": {"unesco_sites": len(un_p["data"]["sites"]), "unesco_mapped": len(un), "national_parks": len(pk),
                     "universities": mu["count"], "enrolled_total": mu["enrolled_total"],
                     "academic_year": mu["academic_year"]},
        "wonders": un + pk + uni,
    }
    write_web("wonders.json", doc)
    print(f"    {len(doc['wonders'])} meraviglie: {dict(Counter(w['rule'] for w in doc['wonders']))}")
    for what, skipped in (("siti UNESCO senza punto su terra italiana", un_skip), ("parchi senza terra italiana", pk_skip),
                          ("atenei senza città per il loro codice provincia", uni_skip)):
        if skipped:
            print(f"    ! {len(skipped)} {what}: {skipped}")


# --- check --------------------------------------------------------------------------------------------


def _load(web_dir, name):
    p = Path(web_dir) / name
    return json.loads(p.read_text()) if p.exists() else None


def check(web_dir) -> list[tuple[str, str]]:
    path = Path(web_dir) / "wonders.json"
    if not path.exists():
        return [("NOTE", "wonders.json non costruito (facoltativo)")]
    d = json.loads(path.read_text())
    world = _load(web_dir, "world.json") or {}
    cities = _load(web_dir, "cities.json") or []
    g = world.get("grid") or {}
    n_cells = (g.get("cols") or 0) * (g.get("rows") or 0)
    owner = world.get("owner") or []
    counties = {c["geoid"] for c in world.get("counties") or []}
    city_ids = {c["id"] for c in cities}
    abbrs = {s["abbr"] for s in world.get("states") or []}

    def cell_ok(c):
        return isinstance(c, int) and not isinstance(c, bool) and (not n_cells or 0 <= c < n_cells) and \
            (not owner or (c < len(owner) and owner[c] >= 0))

    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)  # noqa: E731
    bad = []
    if d.get("version") != 1:
        bad.append("version deve essere 1")
    if not isinstance(d.get("sources"), list) or not d.get("sources"):
        bad.append("sources deve essere una lista non vuota")
    rl = {r.get("id"): r for r in d.get("rules") or []}
    if set(rl) != {"unesco", "national_park", "research_university"}:
        bad.append(f"regole attese unesco, national_park, research_university; trovate {sorted(rl, key=str)}")
    if not all(isinstance(r.get("text"), str) and r.get("kind") in KINDS and set(r.get("kinds") or [r.get("kind")]) <= KINDS
               for r in rl.values()):
        bad.append("ogni regola vuole id, kind (ed eventuali kinds) e text")
    if any(r.get("curated") for r in rl.values()):
        bad.append("nessuna regola può essere curata a mano")
    ids, ranks = set(), Counter()
    for x in d.get("wonders") or []:
        tag = f"meraviglia {x.get('id')!r}"
        if not isinstance(x.get("id"), str) or x["id"] in ids:
            bad.append(f"{tag}: id mancante o doppio")
        ids.add(x.get("id"))
        r = rl.get(x.get("rule"))
        if r is None or x.get("kind") not in (r.get("kinds") or [r.get("kind")]):
            bad.append(f"{tag}: regola sconosciuta o kind non ammesso")
        if not isinstance(x.get("rank"), int) or x["rank"] < 1:
            bad.append(f"{tag}: rank deve essere un intero >= 1")
        ranks[(x.get("rule"), x.get("rank"))] += 1
        if not isinstance(x.get("name"), str) or not x["name"] or not isinstance(x.get("short"), str) or not x["short"]:
            bad.append(f"{tag}: name/short mancanti")
        if not isinstance(x.get("metrics"), dict):
            bad.append(f"{tag}: metrics deve essere un oggetto")
        if not cell_ok(x.get("cell")) or not num(x.get("x")) or not num(x.get("y")):
            bad.append(f"{tag}: cell/x/y errati")
        if x.get("cells") is not None:
            bad.append(f"{tag}: cells deve essere null (nessun confine nei dati)")
        if x.get("county") is not None and counties and x["county"] not in counties:
            bad.append(f"{tag}: comune non in world.json")
        if x.get("cbsa") is not None and city_ids and x["cbsa"] not in city_ids:
            bad.append(f"{tag}: cbsa non in cities.json")
        if x.get("state") is not None and abbrs and x["state"] not in abbrs:
            bad.append(f"{tag}: regione non in world.json")
        if x.get("curated") is not False:
            bad.append(f"{tag}: curated deve essere false")
        m = x.get("metrics") or {}
        for k in ("area_km2", "enrolled"):
            if m.get(k) is not None and not (num(m[k]) and m[k] > 0):
                bad.append(f"{tag}: metrics.{k} deve essere > 0 o null")
    dup = [k for k, v in ranks.items() if v > 1]
    if dup:
        bad.append(f"rank doppi dentro una regola: {dup[:3]}")
    out = [("FAIL", f"wonders.json: {m}") for m in bad[:12]]
    if len(bad) > 12:
        out.append(("FAIL", f"wonders.json: … e altri {len(bad) - 12} problemi"))
    size = path.stat().st_size
    out.append(("WARN" if size > 300_000 else "PASS", f"wonders.json {size / 1e3:.0f} kB (budget eager ~300 kB)"))
    by_rule = Counter(x.get("rule") for x in d.get("wonders") or [])
    if not bad:
        out.append(("PASS", f"wonders.json: {sum(by_rule.values())} meraviglie ({', '.join(f'{v} {k}' for k, v in by_rule.items())})"))
    nat = d.get("national") or {}
    if nat.get("unesco_mapped") != by_rule.get("unesco") or nat.get("unesco_sites") != nat.get("unesco_mapped"):
        out.append(("NOTE", f"wonders.json: {nat.get('unesco_mapped')} siti UNESCO su {nat.get('unesco_sites')} "
                            "hanno un punto su terra italiana (gli altri sono in LIMITI.md)"))
    null_area = sum(1 for x in d.get("wonders") or [] if x.get("rule") == "national_park" and (x.get("metrics") or {}).get("area_km2") is None)
    if null_area:
        out.append(("NOTE", f"wonders.json: {null_area} parchi senza superficie (Wikidata ha valori in conflitto)"))
    return out
