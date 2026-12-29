"""Comuni: una riga per comune della mappa, per la tabella dell'Explorer (a colonne).

I numeri sono quelli delle lenti (`lenses.comune_table`, stessa funzione: residenti, superficie, densità, età mediana,
crescita, reddito, laureati), più le quote di suolo medie sui punti di campionamento del comune (world.py
`county_samples`) e l'id della città (provincia) a cui il comune appartiene. In Italia `counties` = comuni e
`geoid` = PRO_COM_T a 6 cifre; l'id del campo resta quello del contratto (docs/PORTING.md).

Righe nell'ordine di world.json `counties`. Dato mancante = null, mai 0.
"""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

from ..core.geo import MapProjection
from ..core.hexgrid import HexGrid
from ..core.paths import WEB_DATA
from ..core.store import load_interim, write_web
from .cities import ring_centroid, ring_search
from .comuni import Comuni
from .growth import BASELINE_YEAR
from . import hightech, horizon, innovation
from .lenses import comune_table

REQUIRES = ["_world", "istat_confini", "istat_popolazione", "istat_asia", "istat_occupati_2021",
            "istat_istituzioni_pubbliche", "mef_redditi", "istat_codici", "istat_conti_territoriali", "istat_istruzione",
            "ade_omi", "istat_sezioni", "_omi", "istat_lavoro", "istat_stranieri", "registro_startup", "cordis_horizon", "cities.json"]
PRODUCES = ["counties.json"]

OMI_RANGES = {"home_value": (100, 20000), "rent": (0.5, 60)}  # €/m² e €/m² al mese: fuori da qui è un errore di dati

LAND = {  # chiave di output → (chiave pct di world, etichetta, descrizione)
    "forest": ("forest", "Boschi", "Quota della terra del comune coperta da alberi (ESA WorldCover 2021, classe 10)"),
    "crop": ("crop", "Coltivi", "Quota della terra del comune a coltivi (ESA WorldCover 2021, classe 40)"),
    "developed": ("developed", "Costruito",
                  "Quota della terra del comune a superficie costruita (ESA WorldCover 2021, classe 50)"),
}
LAND_NOTE = (", mediata sui punti di campionamento che cadono nel comune (la quota di ogni esagono si conta una volta "
             "per punto). Null per i comuni piccoli che nessun punto colpisce.")


def _field(key, label, fmt, unit, higher_is, source, description):
    return {"key": key, "label": label, "format": fmt, "unit": unit, "higher_is": higher_is,
            "source": source, "description": description}


def fields(C: Comuni, edu_year) -> list[dict]:
    out = [
        _field("geoid", "Codice", "text", None, "neutral", "istat_confini",
               "Codice ISTAT del comune a 6 cifre (PRO_COM_T, confini al 1° gennaio 2025)."),
        _field("name", "Comune", "text", None, "neutral", "istat_confini", "Denominazione ufficiale ISTAT del comune."),
        _field("state", "Regione", "text", None, "neutral", "istat_confini",
               "Sigla della regione (prime tre lettere del nome ISTAT, come in world.json)."),
        _field("population", "Residenti", "int", "abitanti", "neutral", "istat_popolazione",
               f"Popolazione residente al 1° gennaio {C.pop_year} (ISTAT)."),
        _field("land_km2", "Superficie", "km2", "km²", "neutral", "istat_confini",
               "Superficie del comune nei confini ISTAT al 1° gennaio 2025."),
        _field("density", "Densità", "float", "abitanti / km²", "neutral", "istat_popolazione",
               "Residenti per km²: popolazione ISTAT ÷ superficie del comune."),
        _field("income", "Reddito", "usd", "reddito medio per contribuente, €", "good", "mef_redditi",
               f"Reddito complessivo IRPEF medio per contribuente, anno d'imposta {C.mef_year} (MEF, Dipartimento "
               "delle Finanze), per comune di domicilio fiscale. Medio, non mediano: esclude i redditi esenti e "
               "quelli tassati a parte."),
        _field("poverty", "Redditi bassi", "pct", "contribuenti sotto 10.000 €", "bad", "mef_redditi",
               f"Quota dei contribuenti con un reddito complessivo dichiarato tra 0 e 10.000 €, anno d'imposta {C.mef_year} (MEF, Dipartimento delle Finanze), per comune di domicilio fiscale. NON è un tasso di povertà (in Italia non esiste per comune): conta il reddito IRPEF dichiarato di ogni contribuente, non quello della famiglia, ed esclude i redditi esenti, quelli tassati a parte e chi non dichiara. È alto anche dove molti lavorano all'estero (frontalieri in Svizzera) o part-time."),
        _field("unemployment", "Disoccupazione", "pct", "in cerca ÷ forze di lavoro", "bad", "istat_lavoro",
               f"Persone in cerca di occupazione ÷ forze di lavoro, residenti di 15 anni e più, {C.lavoro.year} (ISTAT, "
               "censimento permanente: stime, non conteggi). Nei comuni piccoli la stima è incerta."),
        _field("home_value", "Valore delle case", "usd", "€ al m²", "neutral", "ade_omi",
               f"Valore medio di compravendita delle abitazioni civili in stato normale, € per metro quadro "
               f"(Agenzia delle Entrate – OMI, {C.omi.year}/{C.omi.semester}): punto medio dell'intervallo di ogni zona "
               "OMI, media delle zone del comune pesata sui residenti del censimento 2021 che vivono in ciascuna. Non è "
               "una mediana né il prezzo di un'abitazione: indicazione di massima, non una perizia. Null se nessun "
               "residente vive in una zona con valore."),
        _field("rent", "Affitto", "float", "€ al m² al mese", "neutral", "ade_omi",
               f"Canone medio di locazione delle abitazioni civili in stato normale, € per metro quadro al mese "
               f"(Agenzia delle Entrate – OMI, {C.omi.year}/{C.omi.semester}), con lo stesso metodo di «Valore delle "
               "case». Non è una mediana né l'affitto di un'abitazione. Null se nessun residente vive in una zona con "
               "valore."),
        _field("omi_coverage", "Copertura OMI", "pct", "quota dei residenti", "good", "ade_omi",
               "Quota dei residenti del comune (censimento 2021) che vivono in una zona OMI con il valore di "
               "compravendita: dice quanto del comune è coperto dalla media «Valore delle case». Nei comuni dove le zone "
               "con valore sono poche o lontane dalla popolazione è bassa."),
        _field("median_age", "Età mediana", "years", "anni", "neutral", "istat_popolazione",
               f"Età mediana dei residenti al 1° gennaio {C.pop_year}, calcolata dalle età singole ISTAT."),
        _field("growth", "Crescita", "float", "%", "neutral", "istat_popolazione",
               f"Variazione dei residenti tra il 1° gennaio {BASELINE_YEAR} e il 1° gennaio {C.pop_year}, in punti "
               "percentuali, sui confini comunali del 2025. Null per Trapani e Misiliscemi (Misiliscemi nasce da "
               "Trapani nel 2021)."),
        _field("bachelors", "Laureati", "pct", "quota dei residenti di 25 anni e più", "good", "istat_istruzione",
               f"Residenti di 25 anni e più con un titolo terziario, sul totale dei residenti di 25 anni e più "
               f"(ISTAT, censimento permanente, {edu_year})."),
        _field("foreign_born", "Stranieri", "pct", "quota dei residenti", "neutral", "istat_stranieri",
               f"Residenti con cittadinanza straniera sul totale dei residenti al 1° gennaio {C.pop_year} (ISTAT). È la "
               "cittadinanza, non il paese di nascita: per comune l'ISTAT non pubblica i nati all'estero."),
        _field("startups_n", "Startup innovative", "int", "imprese", "neutral", "registro_startup",
               "Startup innovative con sede legale nel comune (startup.registroimprese.it, InfoCamere – MIMIT). Solo "
               "il conteggio: gli elenchi delle imprese non sono ridistribuiti."),
        _field("pmi_n", "PMI innovative", "int", "imprese", "neutral", "registro_startup",
               "PMI innovative con sede legale nel comune (stessa fonte)."),
        _field("incubators_n", "Incubatori certificati", "int", "imprese", "neutral", "registro_startup",
               "Incubatori certificati con sede legale nel comune (stessa fonte). Alcuni sono anche startup o PMI."),
        _field("innov", "Imprese innovative ogni 10.000 abitanti", "float", "imprese ogni 10.000 abitanti",
               "neutral", "registro_startup",
               f"Startup e PMI innovative del comune ogni 10.000 residenti. Null sotto i {innovation.RATE_MIN_POP} "
               "abitanti: con numeri così piccoli il tasso dipende da una o due imprese."),
        _field("hightech_n", "Addetti ad alta tecnologia", "float", "addetti", "neutral", "istat_asia",
               f"Addetti medi annui {C.asia_year} delle unità locali nelle divisioni Ateco ad alta tecnologia secondo "
               f"Eurostat ({', '.join(hightech.DIVISIONS)}). Solo imprese: università ed enti pubblici sono fuori da ASIA."),
        _field("asia_n", "Addetti delle imprese", "float", "addetti", "neutral", "istat_asia",
               f"Addetti medi annui {C.asia_year} di tutte le unità locali delle imprese nel comune (ISTAT ASIA)."),
        _field("hightech", "Quota di addetti ad alta tecnologia", "pct", "quota degli addetti", "neutral", "istat_asia",
               f"Addetti ad alta tecnologia ÷ addetti delle imprese. Null sotto i {innovation.RATE_MIN_POP} abitanti: "
               "un solo stabilimento la deciderebbe."),
        _field("horizon_n", "Partecipazioni a progetti Horizon", "int", "partecipazioni", "neutral", "cordis_horizon",
               "Coppie progetto–organizzazione finanziate in Horizon 2020 e Horizon Europe, per sede dell'organizzazione "
               f"(CORDIS, dati del {horizon.italian_date()}). Solo il conteggio, mai i nomi."),
        _field("horizon_eur", "Fondi europei per la ricerca", "usd", "€ in tutto", "neutral", "cordis_horizon",
               "Contributo UE netto di Horizon 2020 e Horizon Europe alle organizzazioni con sede nel comune (stessa fonte). "
               f"È collocato in un comune il {horizon.share_text()} dei fondi italiani."),
        _field("horizon_pc", "Fondi europei per abitante", "usd", "€ per abitante", "neutral", "cordis_horizon",
               f"Fondi europei per la ricerca ÷ residenti. Null sotto i {innovation.RATE_MIN_POP} abitanti: un solo "
               "progetto lo deciderebbe."),
    ]
    for key, (_, label, desc) in LAND.items():
        out.append(_field(key, label, "pct", "quota della terra", "neutral", "worldcover", desc + LAND_NOTE))
    out.append(_field("cbsa", "Città", "text", None, "neutral", "istat_confini",
                      "Id (cities.json) della provincia o città metropolitana del comune; ogni comune ne ha una."))
    out.append(_field("cell", "Esagono", "int", None, "neutral", "istat_confini",
                      "Esagono di terra italiana più vicino al centro del comune (centro del contorno più grande): "
                      "permette di trovare sulla mappa anche un comune più piccolo di un esagono."))
    return out


def nearest_land(grid: HexGrid, owner: list[int], cell: int, x: float, y: float, max_rings: int = 8) -> int:
    """L'esagono di terra italiana (owner >= 0) col centro più vicino a (x, y): il primo anello che ne ha uno, più
    uno. -1 se non ce n'è."""
    found, best = None, None
    for ring, c in ring_search(grid, cell, max_rings):
        if found is not None and ring > found + 1:
            break
        if owner[c] < 0:
            continue
        found = ring if found is None else found
        cx, cy = grid.center(*grid.col_row(c))
        d = math.hypot(cx - x, cy - y)
        if best is None or d < best[0]:
            best = (d, c)
    return best[1] if best else -1


def land_shares(world: dict) -> tuple[list[Counter], Counter]:
    """Per comune: somma delle quote (0..100) degli esagoni sui suoi punti di campionamento, e quanti punti."""
    sums = [Counter() for _ in world["counties"]]
    n: Counter = Counter()
    pct, cover, owner = world.get("pct"), world.get("cover"), world["owner"]
    if not pct or not cover:
        return sums, n
    for cell, s in enumerate(world["county_samples"]):
        if not s or not cover[cell] or owner[cell] < 0:
            continue
        for k in s:
            if k < 0:
                continue
            n[k] += 1
            for key, (pk, _, _) in LAND.items():
                sums[k][key] += pct[pk][cell]
    return sums, n


def build() -> None:
    world = load_interim("_world")
    conf = load_interim("istat_confini")
    C = Comuni()
    t = comune_table(C)
    city_of = {g: c["id"] for c in json.loads((WEB_DATA / "cities.json").read_text()) for g in c["counties"]}
    abbr = {s["fips"]: s["abbr"] for s in conf["states"]}
    rings = {c["geoid"]: c["rings"] for c in conf["counties"]}
    proj, grid, owner = MapProjection(**world["projection"]), HexGrid(**world["grid"]), world["owner"]
    sums, n = land_shares(world)

    fs = fields(C, t["_edu_year"])
    columns = [f["key"] for f in fs]
    rows, no_cell = [], []
    for k, g in enumerate(world["counties"]):
        x, y = proj(*ring_centroid(rings[g]))
        cell = nearest_land(grid, owner, max(grid.cell_at(x, y), 0), x, y)
        if cell < 0:
            no_cell.append(g)
        growth = t["growth"][g]
        row = {
            "geoid": g, "name": C.info[g]["name"], "state": abbr[C.info[g]["region"]],
            "population": t["population"][g], "land_km2": t["land_km2"][g], "density": t["density"][g],
            "income": t["income"][g], "poverty": t["poverty"][g], "unemployment": C.lavoro.rate([g]), "home_value": C.omi.value([g], "home"), "rent": C.omi.value([g], "rent"),
            "omi_coverage": C.omi.coverage([g], "home"), "median_age": t["median_age"][g],
            "growth": None if growth is None else round(100 * growth, 2),
            "bachelors": t["bachelors"][g],
            "foreign_born": t["foreign_born"][g],
            "startups_n": t["startups_n"][g], "pmi_n": t["pmi_n"][g], "incubators_n": t["incubators_n"][g],
            "innov": t["innov"][g],
            "hightech_n": t["hightech_n"][g], "asia_n": t["asia_n"][g], "hightech": t["hightech"][g],
            "horizon_n": t["horizon_n"][g], "horizon_eur": t["horizon_eur"][g], "horizon_pc": t["horizon_pc"][g],
            **{key: (round(sums[k][key] / n[k] / 100, 4) if n[k] else None) for key in LAND},
            "cbsa": city_of.get(g),
            "cell": cell if cell >= 0 else None,
        }
        rows.append([row[c] for c in columns])

    write_web("counties.json", {"vintage": f"ISTAT e MEF, {C.pop_year}", "fields": fs, "columns": columns, "rows": rows})
    nulls = {c: sum(1 for r in rows if r[i] is None) for i, c in enumerate(columns)}
    print(f"    {len(rows)} comuni, {len(columns)} colonne; senza esagono: {len(no_cell)}; "
          f"null per colonna: { {c: v for c, v in nulls.items() if v} }")


# --- check --------------------------------------------------------------------------------------------


def _load(web_dir, name):
    p = Path(web_dir) / name
    return json.loads(p.read_text()) if p.exists() else None


# the innovation chain: rate → what it is the rate of (counts that are always there, whatever the population)
CHAIN = {"innov": ("startups_n", "pmi_n", "incubators_n"), "hightech": ("hightech_n", "asia_n"),
         "horizon_pc": ("horizon_n", "horizon_eur")}


def chain_problems(doc: dict) -> list[str]:
    """Every municipality: no rate of its own under RATE_MIN_POP, a rate from there up, counts always present."""
    out = []
    ix = {c: i for i, c in enumerate(doc["columns"])}
    for r in doc["rows"]:
        g, pop = r[ix["geoid"]], r[ix["population"]]
        for key, counts in CHAIN.items():
            if key not in ix:
                continue
            missing = [c for c in counts if r[ix[c]] is None or r[ix[c]] < 0]
            if missing:
                out.append(f"{g}: conteggi mancanti o negativi {missing}")
            has, small = r[ix[key]] is not None, pop is None or pop < innovation.RATE_MIN_POP
            if has and small:
                out.append(f"{g}: {key} pubblicato con {pop} abitanti (soglia {innovation.RATE_MIN_POP})")
            elif not has and not small and not missing and not (key == "hightech" and not r[ix["asia_n"]]):
                out.append(f"{g}: {key} mancante con {pop} abitanti")
        if "hightech_n" in ix and None not in (r[ix["hightech_n"]], r[ix["asia_n"]]) and r[ix["hightech_n"]] > r[ix["asia_n"]] + 0.01:
            out.append(f"{g}: più addetti ad alta tecnologia che addetti")
    return out


def check(web_dir) -> list[tuple[str, str]]:
    doc = _load(web_dir, "counties.json")
    if doc is None:
        return [("NOTE", "counties.json non costruito (facoltativo)")]
    cols, rows = doc["columns"], doc["rows"]
    ix = {c: i for i, c in enumerate(cols)}
    out: list[tuple[str, str]] = []
    bad, warn = [], []
    expected = ["geoid", "name", "state", "population", "land_km2", "density", "income", "poverty", "unemployment", "home_value", "rent",
                "omi_coverage", "median_age", "growth", "bachelors", "foreign_born", "startups_n", "pmi_n", "incubators_n", "innov", "hightech_n", "asia_n", "hightech", "horizon_n", "horizon_eur", "horizon_pc", "forest", "crop", "developed", "cbsa", "cell"]
    if cols != expected:
        warn.append(f"colonne diverse da quelle di italiaciv {expected}")
    world = _load(web_dir, "world.json") or {}
    cities = _load(web_dir, "cities.json") or []
    if world.get("counties") and [r[ix["geoid"]] for r in rows] != [c["geoid"] for c in world["counties"]]:
        bad.append("le righe devono essere i comuni di world.json, nello stesso ordine")
    owner = world.get("owner") or []
    states = {s["abbr"] for s in world.get("states") or []}
    city_ids = {c["id"] for c in cities}
    for r in rows:
        rec = dict(zip(cols, r))
        g = rec.get("geoid")
        if rec.get("state") is not None and states and rec["state"] not in states:
            bad.append(f"{g}: regione {rec['state']!r} non in world.json")
        pop, area, dens = rec.get("population"), rec.get("land_km2"), rec.get("density")
        if pop is not None and area and dens is not None and abs(dens - pop / area) > 0.06 + 1e-9:
            warn.append(f"{g}: densità {dens} != residenti / superficie")
        for k in ("forest", "crop", "developed", "bachelors", "foreign_born", "omi_coverage", "unemployment", "poverty", "hightech"):
            if rec.get(k) is not None and not 0 <= rec[k] <= 1:
                bad.append(f"{g}: {k} fuori da 0..1")
        for k in ("population", "land_km2", "income", "median_age"):
            if rec.get(k) is not None and rec[k] <= 0:
                bad.append(f"{g}: {k} deve essere > 0 o null")
        for k, (lo, hi) in OMI_RANGES.items():
            if rec.get(k) is not None and not lo <= rec[k] <= hi:
                bad.append(f"{g}: {k}={rec[k]} fuori da {lo}..{hi} €/m²")
        if (rec.get("home_value") is not None) != bool(rec.get("omi_coverage")):
            bad.append(f"{g}: home_value c'è se e solo se omi_coverage > 0")
        if rec.get("cbsa") is not None and city_ids and rec["cbsa"] not in city_ids:
            bad.append(f"{g}: cbsa non in cities.json")
        c = rec.get("cell")
        if c is not None and owner and not (0 <= c < len(owner) and owner[c] >= 0):
            bad.append(f"{g}: cell non di terra italiana")
    if set(CHAIN) <= set(ix):
        bad += chain_problems(doc)
    # i comuni sommati danno le città e l'Italia
    pops = {r[ix["geoid"]]: r[ix["population"]] for r in rows} if "population" in ix and "geoid" in ix else {}
    wrong = [c["id"] for c in cities if all(pops.get(g) is not None for g in c["counties"])
             and sum(pops[g] for g in c["counties"]) != c.get("population")]
    if wrong:
        warn.append(f"la somma dei comuni non coincide con la popolazione di {len(wrong)} città, es. {wrong[:3]}")
    nation = (_load(web_dir, "nation.json") or {}).get("nation") or {}
    if pops and nation.get("population") is not None and all(v is not None for v in pops.values()) \
            and sum(pops.values()) != nation["population"]:
        warn.append(f"la somma dei comuni ({sum(pops.values())}) non coincide con nation.json ({nation['population']})")
    out += [("FAIL", f"counties.json: {m}") for m in bad[:10]]
    if len(bad) > 10:
        out.append(("FAIL", f"counties.json: … e altri {len(bad) - 10} problemi"))
    out += [("NOTE", f"counties.json: {m}") for m in warn[:10]]
    if not bad and not warn:
        out.append(("PASS", f"counties.json: {len(rows)} comuni × {len(cols)} colonne; le righe sommano alle città e all'Italia"))
    nulls = {c: sum(1 for r in rows if r[i] is None) for c, i in ix.items()}
    shown = {c: v for c, v in nulls.items() if v}
    out.append(("NOTE", f"counties.json: righe senza valore (null) per colonna: {shown or 'nessuna'}"))
    return out
