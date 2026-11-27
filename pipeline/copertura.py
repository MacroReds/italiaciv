"""Coverage report: is every region, province, municipality and planned source really in the published data?

    uv run python -m pipeline.copertura     # prints the report, exits 1 on any gap not declared in LIMITI.md

Checks, on web/data and the interims:
* regions: all 20 ISTAT regions own hexes in world.json and have population and every yield in states.json;
* provinces: all 107 ISTAT provinces/metropolitan cities are cities in cities.json, with population, every yield,
  a banner cell on their own land and a footprint;
* municipalities: all 7,896 are in world.json and counties.json (when built), and each lens has a value on the hexes
  of every region;
* sources: every source the plan expects is in sources.json with at least one downloaded file;
* layers: every optional layer the plan expects exists, or is declared omitted in LIMITI.md.
"""

from __future__ import annotations

import json
import sys

from .core.paths import INTERIM, ROOT, WEB_DATA

EXPECTED_SOURCES = [
    "istat_confini", "etopo", "worldcover", "natural_earth", "natural_earth_roads", "istat_popolazione",
    "istat_asia", "istat_occupati_2021", "istat_istituzioni_pubbliche", "istat_conti_territoriali", "mef_redditi",
    "istat_codici", "istat_istruzione", "istat_stranieri", "istat_porti", "istat_aeroporti", "ourairports", "wikidata_unlocode",
    "wikidata_unesco", "wikidata_parchi", "mur_atenei", "osm_centrali", "istat_sezioni", "ade_omi", "istat_lavoro", "eurostat_disoccupazione",
]
EXPECTED_LAYERS = ["infrastructure", "resources", "wonders", "counties"]
OMITTED_LAYERS = {"military": "livello militare", "trade": "rotte commerciali", "citizens": "cittadini",
                  "districts": "distretti", "disasters": "disastri"}


def load(name: str):
    p = WEB_DATA / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def main() -> int:
    gaps: list[str] = []
    lines: list[str] = []
    limiti = (ROOT / "LIMITI.md").read_text(encoding="utf-8") if (ROOT / "LIMITI.md").exists() else ""
    conf = json.loads((INTERIM / "istat_confini.json").read_text(encoding="utf-8"))["data"]
    regions = {s["fips"]: s for s in conf["states"]}
    provinces = {p["code"]: p for p in conf["provinces"]}
    comuni = {c["geoid"]: c for c in conf["counties"]}

    def ok(cond: bool, msg: str, gap: str | None = None):
        lines.append(("  ok   " if cond else "  GAP  ") + msg)
        if not cond:
            gaps.append(gap or msg)

    world = load("world")
    owner = world["owner"]
    hexes = {k: 0 for k in range(len(world["states"]))}
    for o in owner:
        if o >= 0:
            hexes[o] += 1
    lines.append("Regioni")
    ok(len(world["states"]) == 20 and {s["fips"] for s in world["states"]} == set(regions),
       f"world.json ha le 20 regioni ISTAT ({len(world['states'])})")
    ok(all(n > 0 for n in hexes.values()), f"ogni regione ha esagoni (minimo {min(hexes.values())})")
    states = load("states")
    for s in states:
        missing = [k for k, v in (s.get("yields") or {}).items() if v is None]
        ok(s.get("population") is not None and not missing, f"{s['abbr']} {s['name']}: popolazione e rese",
           f"regione {s['name']}: mancano {missing or 'popolazione'}")
    ok(len(states) == 20, f"states.json ha 20 regioni ({len(states)})")

    lines.append("Province e città metropolitane")
    cities = load("cities")
    by_id = {c["id"]: c for c in cities}
    ok(set(by_id) == set(provinces), f"cities.json ha tutte le {len(provinces)} province ({len(by_id)})")
    for code, p in sorted(provinces.items()):
        c = by_id.get(code)
        if c is None:
            ok(False, f"{code} {p['name']}: assente")
            continue
        missing = [k for k, v in c["yields"].items() if v is None]
        cell_ok = 0 <= c["cell"] < len(owner) and owner[c["cell"]] >= 0
        if missing or c.get("population") is None or not cell_ok or not c.get("footprint"):
            ok(False, f"{code} {p['name']}: mancano {missing}, cella {cell_ok}, impronta {len(c.get('footprint') or [])}")
    lines.append(f"  ok   tutte le {len(provinces)} province controllate (rese, popolazione, cella, impronta)"
                 if not any(g.startswith(tuple(provinces)) for g in gaps) else "")

    lines.append("Comuni")
    ok({c["geoid"] for c in world["counties"]} == set(comuni), f"world.json ha i {len(comuni)} comuni ISTAT")
    counties = load("counties")
    if counties is not None:
        geo = {r[0] for r in counties["rows"]}
        ok(geo == set(comuni), f"counties.json ha i {len(comuni)} comuni ({len(geo)})")
    lenses = load("lenses")
    for lens in lenses["lenses"]:
        v = lens["values"]
        empty = [world["states"][k]["abbr"] for k in hexes if not any(v[i] is not None for i, o in enumerate(owner) if o == k)]
        nulls = sum(1 for i, o in enumerate(owner) if o >= 0 and v[i] is None)
        ok(not empty, f"lente {lens['id']}: valori in tutte le regioni ({nulls} esagoni italiani senza valore)",
           f"lente {lens['id']}: nessun valore in {empty}")

    lines.append("Fonti")
    srcs = {s["id"]: s for s in load("sources")}
    for sid in EXPECTED_SOURCES:
        s = srcs.get(sid)
        ok(bool(s and s.get("files")), f"{sid}: {len(s['files']) if s else 0} file, licenza: {(s or {}).get('license', '—')[:60]}")
    extra = sorted(set(srcs) - set(EXPECTED_SOURCES))
    ok(not extra, f"nessuna fonte fuori piano in sources.json {extra or ''}")

    lines.append("Livelli")
    for name in EXPECTED_LAYERS:
        ok(load(name) is not None, f"{name}.json presente")
    for name, label in OMITTED_LAYERS.items():
        declared = f"`{name}.json`" in limiti
        ok(load(name) is None and declared, f"{name}.json omesso e dichiarato in LIMITI.md",
           f"{name}: {'presente ma non previsto' if load(name) is not None else 'omissione non dichiarata in LIMITI.md'}")

    print("\n".join(l for l in lines if l))
    print(f"\ncopertura: {len(gaps)} buchi" + ("" if not gaps else ":\n  - " + "\n  - ".join(gaps)))
    return 1 if gaps else 0


if __name__ == "__main__":
    sys.exit(main())
