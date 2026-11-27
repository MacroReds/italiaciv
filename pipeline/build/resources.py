"""Risorse sulla mappa: le centrali elettriche italiane di OpenStreetMap con potenza dichiarata, sugli esagoni.

Come le risorse strategiche di una tessera di Civ, ma solo i siti significativi: la soglia sta in
`osm_centrali` (potenza dichiarata, `plant:output:electricity`) e si legge nella descrizione di ogni tipo.
Il livello nasce da OpenStreetMap (© OpenStreetMap contributors, ODbL 1.0): il file è un database derivato e
resta ODbL. Terna e GSE sono esclusi per licenza (docs/LICENZE.md).

Regole:
* Il tipo è la **prima fonte** elencata in `plant:source` (l'ordine scritto dal mappatore: OSM non dà la potenza per
  fonte, quindi non si può scegliere "la fonte più grande"); le altre fonti restano nel dettaglio. Fonti idroelettriche
  con metodo `water-pumped-storage` sono "pumped_storage". Una fonte non riconosciuta scarta la centrale (e si stampa).
* Doppioni (lo stesso impianto mappato come area e come nodo): stesso nome e stessa cella → si tiene l'elemento con la
  potenza maggiore, mai la somma. I doppioni fusi si contano nella `summary.note`.
* Posizione: punto (nodi) o centro (aree) calcolato da Overpass. Se la cella cade in acqua (centrali costiere o sul
  lago) si cerca la terra italiana più vicina entro 2 anelli; mai su terra estera. Il punto si riporta al centro della
  cella quando l'arrotondamento lo porta fuori.
* `state` = sigla della regione che possiede la cella; `cbsa` = id della città (cities.json) che contiene il comune
  della cella, o null.

Le cifre della mappa sono le centrali sopra soglia, non il parco elettrico italiano: la maggior parte degli impianti
OSM non dichiara la potenza.
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

from ..core.geo import MapProjection
from ..core.hexgrid import HexGrid
from ..core.paths import WEB_DATA
from ..core.store import load_interim, load_interim_payload, write_web
from .cities import ring_search

REQUIRES = ["_world", "osm_centrali", "istat_confini", "cities.json"]
PRODUCES = ["resources.json"]

SRC = "osm_centrali"
LICENSE = "© OpenStreetMap contributors, ODbL 1.0"
SNAP_RINGS = 2  # anelli entro cui una centrale in acqua si aggancia alla terra italiana
FOREIGN = -2  # world owner di terra estera

# plant:source di OSM → id del tipo. Valori osservati nel file (compresi "petrolio" e "diesel", scritti in italiano).
SOURCE_TYPE = {
    "gas": "gas_plant", "coal": "coal_plant", "oil": "oil_plant", "petrolio": "oil_plant", "diesel": "oil_plant",
    "hydro": "hydro", "solar": "solar", "wind": "wind", "geothermal": "geothermal", "battery": "battery",
    "biomass": "biomass_plant", "waste": "biomass_plant",
}
SOURCE_IT = {
    "gas": "gas", "coal": "carbone", "oil": "petrolio", "petrolio": "petrolio", "diesel": "gasolio", "hydro": "acqua",
    "solar": "sole", "wind": "vento", "geothermal": "geotermia", "battery": "batterie", "biomass": "biomasse",
    "waste": "rifiuti", "hydrogen": "idrogeno",
}
PUMPED = "water-pumped-storage"


def _t(id, name, emoji, color, description):
    return {"id": id, "name": name, "category": "energy", "emoji": emoji, "icon": f"r-{id}", "color": color,
            "unit": "MW", "description": description, "source": SRC}


def types(min_mw: float) -> list[dict]:
    """Tipi in ordine di rango (i più rari/significativi per primi: il frontend ne disegna uno solo per cella)."""
    soglia = (f"Centrali con potenza dichiarata di almeno {min_mw:g} MW in OpenStreetMap "
              "(`plant:output:electricity`); il valore è la potenza dichiarata dell'impianto. ")
    tail = (" Il tipo è la prima fonte elencata in `plant:source`; le altre compaiono nel dettaglio. "
            f"Le centrali senza potenza dichiarata non ci sono. {LICENSE}.")
    return [
        _t("hydro", "Centrale idroelettrica", "💧", "#3fa7d6",
           soglia + "Impianti ad acqua fluente o a bacino (non a pompaggio)." + tail),
        _t("coal_plant", "Centrale a carbone", "🏭", "#5a5a5a", soglia + "Fonte carbone." + tail),
        _t("oil_plant", "Centrale a petrolio", "🛢️", "#3a2f2a",
           soglia + "Fonte petrolio, olio combustibile o gasolio (nel file anche scritti «petrolio», «diesel»)." + tail),
        _t("gas_plant", "Centrale a gas", "⚡", "#f08a24", soglia + "Fonte gas naturale." + tail),
        _t("biomass_plant", "Centrale a biomasse e rifiuti", "🌿", "#7a9a3c",
           soglia + "Fonte biomasse o rifiuti (termovalorizzatori)." + tail),
        _t("geothermal", "Centrale geotermica", "♨️", "#d9534f", soglia + "Fonte geotermica." + tail),
        _t("pumped_storage", "Idroelettrico a pompaggio", "🔄", "#2f7fb8",
           soglia + "Impianti idroelettrici con metodo `water-pumped-storage`: batterie di rete fatte di due bacini."
           + tail),
        _t("wind", "Parco eolico", "🌬️", "#9fd8cb", soglia + "Fonte vento." + tail),
        _t("solar", "Centrale solare", "☀️", "#ffc93c", soglia + "Fonte sole (fotovoltaico o termodinamico)." + tail),
        _t("battery", "Accumulo a batterie", "🔋", "#7bc96f", soglia + "Sistemi di accumulo a batterie." + tail),
    ]


def _fmt(n: float) -> str:
    return f"{n:,.0f}".replace(",", ".")


def plant_type(p: dict) -> str | None:
    """Id del tipo di una centrale OSM, o None se la prima fonte non è riconosciuta."""
    srcs = p.get("sources") or []
    if not srcs:
        return None
    t = SOURCE_TYPE.get(srcs[0])
    if t == "hydro" and p.get("plant_method") == PUMPED:
        return "pumped_storage"
    return t


def detail_of(p: dict) -> str:
    srcs = [SOURCE_IT.get(s, s) for s in p.get("sources") or []]
    op = p.get("operator") or "gestore non indicato in OSM"
    out = f"{op}; fonti: {', '.join(srcs)}; {_fmt(p['output_mw'])} MW dichiarati (OSM {p['osm']})"
    if p.get("plant_method"):
        out += f", metodo: {p['plant_method']}"
    return out


class Placer:
    """lon/lat → (x, y, cella di terra italiana). Un punto in acqua si aggancia alla terra italiana vicina."""

    def __init__(self, world):
        self.proj = MapProjection(**world["projection"])
        self.grid = HexGrid(**world["grid"])
        self.owner = world["owner"]

    def land_cell(self, x, y, rings: int = SNAP_RINGS) -> int:
        """La cella italiana in x/y; se è acqua, la più vicina entro `rings`; -1 se terra estera o niente."""
        cell = self.grid.cell_at(x, y)
        if cell < 0 or self.owner[cell] == FOREIGN:
            return -1
        if self.owner[cell] >= 0:
            return cell
        land = [(ring, c) for ring, c in ring_search(self.grid, cell, rings) if self.owner[c] >= 0]
        if not land:
            return -1
        first = min(r for r, _ in land)
        return min((c for r, c in land if r == first),
                   key=lambda c: math.hypot(*(a - b for a, b in zip(self.grid.center(*self.grid.col_row(c)), (x, y)))))

    def __call__(self, lon, lat, rings: int = SNAP_RINGS):
        x, y = self.proj(lon, lat)
        return x, y, self.land_cell(x, y, rings)


def settle(x: float, y: float, cell: int, grid: HexGrid) -> tuple[float, float, bool]:
    """x/y arrotondati; se il punto arrotondato non è nella sua cella (agganciato o fuori) va al centro della cella."""
    x, y = round(x, 1), round(y, 1)
    if grid.cell_at(x, y) != cell:
        x, y = (round(v, 1) for v in grid.center(*grid.col_row(cell)))
        return x, y, True
    return x, y, False


def dedupe(items: list[dict]) -> tuple[list[dict], list[tuple[str, int]]]:
    """Fonde gli elementi con lo stesso nome (senza distinguere maiuscole) nella stessa cella: resta la potenza maggiore.
    Gli elementi senza nome non si fondono mai. Ritorna (elementi, [(nome, elementi fusi)])."""
    groups: dict = defaultdict(list)
    keep: list[dict] = []
    for it in items:
        name = (it["name_raw"] or "").strip().casefold()
        if not name:
            keep.append(it)
            continue
        groups[(name, it["cell"])].append(it)
    merged = []
    for (name, _), g in groups.items():
        g.sort(key=lambda i: -(i["value"] or 0))
        keep.append(g[0])
        if len(g) > 1:
            merged.append((g[0]["name"], len(g) - 1))
    return keep, merged


def locate(items: list[dict], world: dict, abbr_of: dict[str, str]) -> None:
    """`state` (sigla della regione della cella) e `cbsa` (città che contiene il comune della cella, o null)."""
    abbrs = [abbr_of[f] for f in world["states"]]
    city_of = {g: c["id"] for c in json.loads((WEB_DATA / "cities.json").read_text()) for g in c["counties"]}
    owner, county, geoids = world["owner"], world["county"], world["counties"]
    for it in items:
        c = it["cell"]
        it["state"] = abbrs[owner[c]] if owner[c] >= 0 else None
        it["cbsa"] = city_of.get(geoids[county[c]]) if county[c] >= 0 else None


def summarize(items: list[dict], tps: list[dict], n_merged: int) -> dict:
    def blank(t):
        return {"count": 0, "value": 0, "unit": t["unit"]}

    by_id = {t["id"]: t for t in tps}
    national = {t["id"]: blank(t) for t in tps}
    states: dict[str, dict] = {}
    for it in items:
        t = by_id[it["type"]]
        rows = [national[t["id"]]]
        if it["state"]:
            rows.append(states.setdefault(it["state"], {}).setdefault(t["id"], blank(t)))
        for row in rows:
            row["count"] += 1
            if it["value"] is not None:
                row["value"] += it["value"]
    for row in [*national.values(), *(r for st in states.values() for r in st.values())]:
        row["value"] = round(row["value"])
    note = ("Totali delle sole centrali segnate sulla mappa: solo quelle con potenza dichiarata in OpenStreetMap sopra "
            "la soglia di ogni tipo, quindi non sono la potenza installata di una regione o dell'Italia. "
            f"Doppioni area+nodo (stesso nome, stessa cella) fusi tenendo la potenza maggiore: {n_merged}. {LICENSE}.")
    return {"note": note, "national": national, "states": dict(sorted(states.items()))}


def build() -> None:
    world = load_interim("_world")
    payload = load_interim_payload(SRC)
    data = payload["data"]
    conf = load_interim("istat_confini")
    abbr_of = {s["fips"]: s["abbr"] for s in conf["states"]}
    place = Placer(world)
    tps = types(data["min_mw"])
    rank = {t["id"]: i for i, t in enumerate(tps)}

    items, unknown, no_land = [], [], []
    for p in data["plants"]:
        t = plant_type(p)
        if t is None:
            unknown.append(f"{p['osm']} {p.get('sources')}")
            continue
        x, y, cell = place(p["lon"], p["lat"])
        if cell < 0:
            no_land.append(f"{p['osm']} {p.get('name')}")
            continue
        label = SOURCE_IT.get((p.get("sources") or ["?"])[0], "?")
        name = " ".join((p.get("name") or "").split()) or f"Centrale senza nome ({label}, OSM {p['osm']})"
        items.append({"type": t, "name": name, "name_raw": p.get("name"), "x": x, "y": y, "cell": cell,
                      "value": round(p["output_mw"]), "detail": detail_of(p)})
    items, merged = dedupe(items)
    items.sort(key=lambda it: (rank[it["type"]], -(it["value"] or 0), it["name"]))
    moved = 0
    for it in items:
        it["x"], it["y"], m = settle(it["x"], it["y"], it["cell"], place.grid)
        moved += m
        del it["name_raw"]
    locate(items, world, abbr_of)
    present = {it["type"] for it in items}
    tps = [t for t in tps if t["id"] in present]
    doc = {"license": LICENSE, "vintage": payload.get("vintage"), "sources": [SRC], "types": tps, "items": items,
           "summary": summarize(items, tps, sum(n for _, n in merged))}
    write_web("resources.json", doc)
    counts: dict[str, int] = defaultdict(int)
    mw: dict[str, int] = defaultdict(int)
    for it in items:
        counts[it["type"]] += 1
        mw[it["type"]] += it["value"] or 0
    print("    " + ", ".join(f"{t['id']} {counts[t['id']]} ({_fmt(mw[t['id']])} MW)" for t in tps))
    print(f"    {len(items)} centrali, {_fmt(sum(mw.values()))} MW; {moved} riportate al centro della loro cella; "
          f"doppioni fusi: {merged or 'nessuno'}")
    if unknown:
        print(f"    ! {len(unknown)} centrali con fonte non riconosciuta, scartate: {unknown[:5]}")
    if no_land:
        print(f"    ! {len(no_land)} centrali senza terra italiana entro {SNAP_RINGS} anelli, scartate: {no_land[:5]}")


# --- check --------------------------------------------------------------------------------------------


def _load(web_dir, name):
    p = Path(web_dir) / name
    return json.loads(p.read_text()) if p.exists() else None


def check(web_dir) -> list[tuple[str, str]]:
    doc = _load(web_dir, "resources.json")
    if doc is None:
        return [("NOTE", "resources.json non costruito (facoltativo)")]
    out: list[tuple[str, str]] = []
    world = _load(web_dir, "world.json") or {}
    owner = world.get("owner") or []
    types_ = {t["id"]: t for t in doc.get("types") or []}
    bad, warn = [], []
    if "ODbL" not in str(doc.get("license", "")):
        warn.append("manca il campo license ODbL a livello di file")
    for t in types_.values():
        if "ODbL" not in t.get("description", "") or "OpenStreetMap" not in t.get("description", ""):
            warn.append(f"tipo {t['id']}: la descrizione non cita OpenStreetMap e ODbL")
        if t.get("unit") != "MW" or t.get("source") != SRC:
            warn.append(f"tipo {t['id']}: unit MW e source {SRC} attesi per le centrali OSM")
    seen = set()
    for it in doc.get("items") or []:
        tag = f"{it.get('type')} {it.get('name')!r}"
        if it.get("type") not in types_:
            bad.append(f"{tag}: tipo sconosciuto")
        v = it.get("value")
        if v is not None and not isinstance(v, (int, float)):
            bad.append(f"{tag}: value deve essere un numero o null")
        elif v is not None and v <= 0:
            warn.append(f"{tag}: value <= 0 (dato mancante = null, mai 0)")
        c = it.get("cell")
        if owner and not (isinstance(c, int) and 0 <= c < len(owner) and owner[c] >= 0):
            bad.append(f"{tag}: cella non di terra italiana")
        if (it.get("name"), c) in seen and it.get("name"):
            warn.append(f"{tag}: doppione (stesso nome, stessa cella)")
        seen.add((it.get("name"), c))
    out += [("FAIL", f"resources.json: {m}") for m in bad[:10]]
    out += [("NOTE", f"resources.json: {m}") for m in warn[:10]]
    if not bad and not warn:
        per = defaultdict(lambda: [0, 0])
        for it in doc["items"]:
            per[it["type"]][0] += 1
            per[it["type"]][1] += it["value"] or 0
        out.append(("PASS", "resources.json (centrali OSM, ODbL): "
                    + ", ".join(f"{k} {n} ({_fmt(mw)} MW)" for k, (n, mw) in sorted(per.items(), key=lambda kv: -kv[1][1]))))
        out.append(("NOTE", f"resources.json: {len(doc['items'])} centrali con potenza dichiarata sopra soglia: non è il "
                            "parco elettrico italiano (la maggior parte degli impianti OSM non dichiara la potenza)"))
    return out
