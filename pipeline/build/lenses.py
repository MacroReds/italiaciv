"""Lenses = per-hex map overlays built from municipal (comune) statistics.

Each Italian land hex is sampled at 7 points (world.py). A municipality's residents are spread over the hexes in
proportion to how many of all its sample points fall in each hex, so every resident is counted exactly once. The
small municipalities that no sample point hits are added in full to the hex holding the centre of their outline (or
to the nearest Italian land hex). Density = residents ÷ the hex's Italian land area (the hex area × the share of its 7
samples that fall in an Italian municipality). Every other people lens is the mean of the municipalities in the hex
weighted by their residents there; the land lenses come straight from the hex's WorldCover shares.

`comune_table()` computes one value per municipality and metric; counties.json publishes the same numbers.
Adapted from usaciv and the Taiwan port (MIT).
"""

from __future__ import annotations

import math
from collections import deque

from ..core.geo import MapProjection
from ..core.hexgrid import HexGrid
from ..core.store import load_interim, write_web
from ..sources.istat_codici import remap
from .cities import ring_centroid
from .comuni import Comuni, table_for
from . import chain, hightech, horizon, innovation
from .growth import BASELINE_YEAR, rate

REQUIRES = ["_world", "istat_confini", "istat_popolazione", "istat_asia", "istat_occupati_2021",
            "istat_istituzioni_pubbliche", "mef_redditi", "istat_codici", "istat_conti_territoriali", "istat_istruzione",
            "istat_stranieri", "ade_omi", "istat_sezioni", "_omi", "registro_startup", "cordis_horizon"]
PRODUCES = ["lenses.json"]

GROUPS = [
    {"id": "people", "name": "Persone"},
    {"id": "prosperity", "name": "Benessere"},
    {"id": "knowledge", "name": "Conoscenza"},
    {"id": "land", "name": "Territorio"},
]
DOMAIN_NOTE = " La scala dei colori va dal 2° al 98° percentile degli esagoni; i valori oltre prendono i colori estremi."


def nice(v: float, up: bool) -> float:
    if v == 0:
        return 0
    mag = 10 ** (math.floor(math.log10(abs(v))) - 1)
    return round((math.ceil if up else math.floor)(v / mag) * mag, 10)


def percentile_domain(values: list, log: bool) -> list[float] | None:
    vals = sorted(v for v in values if v is not None and (v > 0 or not log))
    if not vals:
        return None
    lo, hi = vals[int(0.02 * (len(vals) - 1))], vals[int(0.98 * (len(vals) - 1))]
    lo, hi = nice(lo, False), nice(hi, True)
    return [lo, hi] if hi > lo else [lo, nice(vals[-1], True) if vals[-1] > lo else lo + 1]


def median_age(ages: list) -> float | None:
    """Median of single years of age 0..99 and the open class 100+, interpolated within the median year."""
    if not ages or any(a is None for a in ages):
        return None
    total = sum(ages)
    if not total:
        return None
    half, acc = total / 2, 0.0
    for age, n in enumerate(ages):
        if acc + n >= half:
            return round(age + (half - acc) / n, 1) if n else float(age)
        acc += n
    return float(len(ages) - 1)


def comune_table(C: Comuni) -> dict[str, dict[str, float | None]]:
    """metric → {PRO_COM_T: value}. null = no data (never 0)."""
    conf = load_interim("istat_confini")
    area = {c["geoid"]: c["area_km2"] for c in conf["counties"]}
    t: dict[str, dict] = {}
    t["population"] = {c: C.population.get(c) for c in C.codes}
    t["land_km2"] = {c: area[c] for c in C.codes}
    t["density"] = {c: (round(C.population.get(c) / area[c], 1) if area[c] else None) for c in C.codes}
    t["median_age"] = {c: median_age(C.ages[c]) for c in C.codes}
    t["growth"] = {c: rate(C.series[C.pop_year].get(c), C.series[BASELINE_YEAR].get(c)) for c in C.codes}
    # mean total income = amount ÷ number of taxpayers WITH a total income (MEF's own "valore medio"), not ÷ all taxpayers
    t["income"] = {c: (round(C.income.get(c) / C.income_n.get(c)) if C.income.get(c) is not None
                       and C.income_n.get(c) else None) for c in C.codes}
    t["home_value"] = {c: C.omi.value([c], "home") for c in C.codes}
    # poverty: NOT a poverty rate (no municipal one exists in Italy) but the share of taxpayers declaring a total
    # income between 0 and 10,000 € (MEF, class "0-10.000" ÷ taxpayers with a total income). See LIMITI.md.
    t["poverty"] = {c: (round(C.low_income.get(c) / C.income_n.get(c), 4) if C.low_income.get(c) is not None
                        and C.income_n.get(c) else None) for c in C.codes}
    edu = load_interim("istat_istruzione")
    codici = load_interim("istat_codici")["transitions"]["2021"]
    codes = set(C.codes)
    tv = {r["geoid"]: r.get("tertiary_25plus") for r in edu["counties"]}
    pv = {r["geoid"]: r.get("pop_25plus") for r in edu["counties"]}
    tert, _, _ = remap(tv, table_for(tv, codici), codes)
    pop25, _, _ = remap(pv, table_for(pv, codici), codes)
    t["bachelors"] = {c: (round(tert[c] / pop25[c], 4) if tert.get(c) is not None and pop25.get(c) else None)
                      for c in C.codes}
    t["_edu_year"] = edu.get("year") or "2024"
    stra = load_interim("istat_stranieri")
    foreign = {code: r.get("total") for code, r in stra["comuni"].items()}
    t["foreign_born"] = {c: (round(foreign[c] / C.population.get(c), 4) if foreign.get(c) is not None
                             and C.population.get(c) else None) for c in C.codes}
    # imprese innovative (startup + PMI): ogni comune è negli elenchi nazionali, quindi un comune assente ne ha 0. Il
    # tasso del comune c'è solo da RATE_MIN_POP residenti in su; sotto, la mappa usa quello della provincia (innovation.py).
    for key, lst in (("startups_n", "startup"), ("pmi_n", "pmi"), ("incubators_n", "incubatori")):
        t[key] = {c: innovation.count(c, lst) for c in C.codes}
    t["innov"] = {c: innovation.comune_rate(c, C.population.get(c)) for c in C.codes}
    t["innov_map"] = chain_map(C, t["innov"], innovation.province_rate(C.info, C.population, C.codes))
    # addetti ad alta tecnologia (ASIA): conteggi sempre, quota del comune solo dalla stessa soglia
    own = {c: hightech.totals([c]) for c in C.codes}
    for key in ("hightech_n", "asia_n"):
        t[key] = {c: own[c][key] for c in C.codes}
    t["hightech"] = {c: innovation.comune_or_province(own[c]["hightech"], None, C.population.get(c)) for c in C.codes}
    # fondi Horizon (CORDIS): stessa regola
    eu = {c: horizon.totals([c], C.population.get(c)) for c in C.codes}
    for key in ("horizon_n", "horizon_eur"):
        t[key] = {c: eu[c][key] for c in C.codes}
    t["horizon_pc"] = {c: innovation.comune_or_province(eu[c]["horizon_pc"], None, C.population.get(c)) for c in C.codes}
    members: dict[str, list[str]] = {}
    for c in C.codes:
        members.setdefault(C.info[c]["province"], []).append(c)
    area = {p: hightech.totals(m)["hightech"] for p, m in members.items()}
    t["hightech_map"] = chain_map(C, t["hightech"], {c: area[C.info[c]["province"]] for c in C.codes})
    area_eu = {p: horizon.totals(m, C.population.total(m))["horizon_pc"] for p, m in members.items()}
    t["horizon_map"] = chain_map(C, t["horizon_pc"], {c: area_eu[C.info[c]["province"]] for c in C.codes})
    return t


def chain_map(C: Comuni, own: dict, province: dict) -> dict:
    """What the map paints for a measure of the innovation chain: the municipality's rate, or its province's."""
    return {c: innovation.comune_or_province(own[c], province[c], C.population.get(c)) for c in C.codes}


def hex_weights(world: dict, C: Comuni, proj: MapProjection, grid: HexGrid):
    """Per hex [(comune index, share of that comune's residents in the hex)], and the unsampled comuni placed."""
    n = len(world["counties"])
    hits = [0] * n
    for s in world["county_samples"]:
        for k in s:
            if k >= 0:
                hits[k] += 1
    weights: list[list[tuple[int, float]]] = [[] for _ in range(grid.size)]
    for i, s in enumerate(world["county_samples"]):
        counts: dict[int, int] = {}
        for k in s:
            if k >= 0:
                counts[k] = counts.get(k, 0) + 1
        weights[i] = [(k, m / hits[k]) for k, m in counts.items()]
    owner = world["owner"]
    conf = load_interim("istat_confini")
    rings = {c["geoid"]: c["rings"] for c in conf["counties"]}
    placed = []
    for k, g in enumerate(world["counties"]):
        if hits[k]:
            continue
        lon, lat = ring_centroid(rings[g])
        cell = grid.cell_at(*proj(lon, lat))
        if cell < 0 or owner[cell] < 0:
            seen, q, found = {max(cell, 0)}, deque([max(cell, 0)]), None
            while q and found is None:
                c = q.popleft()
                if owner[c] >= 0:
                    found = c
                    break
                for nb in grid.neighbours(c):
                    if nb not in seen:
                        seen.add(nb)
                        q.append(nb)
            cell = found
        if cell is not None:
            weights[cell].append((k, 1.0))
            placed.append(g)
    return weights, placed


def spread(weights, people_k: list, values_k: list, digits: int) -> list:
    """Resident-weighted mean of the municipal values over each hex's parts (None where no part has a value)."""
    out = [None] * len(weights)
    for i, parts in enumerate(weights):
        num = den = 0.0
        for k, share in parts:
            v, p = values_k[k], people_k[k]
            if v is None or not p:
                continue
            w = p * share
            num += v * w
            den += w
        if den:
            out[i] = round(num / den, digits)
    return out


def lens(id_, group, name, icon, emoji, unit, fmt, scale, ramp, higher_is, source, description, values, note=None,
         domain=None):
    out = {"id": id_, "group": group, "name": name, "icon": icon, "emoji": emoji, "unit": unit, "format": fmt,
           "scale": scale, "domain": domain or percentile_domain(values, scale == "log"), "ramp": ramp,
           "higher_is": higher_is, "source": source, "description": description, "values": values}
    if note:
        out["note"] = note
    return out


# The innovation chain (specs/001-lente-innovazione): one family in the picker, one lens per measure, never one index.
FAMILIES = [{"id": "innovazione", "name": "Innovazione", "icon": "l-startups", "emoji": "🚀", "group": "knowledge",
             "default": "hightech"}]
_MIN = f"{innovation.RATE_MIN_POP:,}".replace(",", ".")
CHAIN_RULE = (f"Un comune con almeno {_MIN} abitanti ha il suo valore, uno più piccolo quello della sua provincia; poi "
              "media sui comuni dell'esagono pesando i residenti.")
CHAIN_SMALL = f"Sotto {_MIN} abitanti: valore provinciale."


def chain_lens(id_, name, unit, fmt, ramp, description, values, note, scale="linear"):
    m = next(x for x in chain.measures() if x["lens"] == id_)
    return {**lens(id_, "knowledge", name, "l-startups", "🚀", unit, fmt, scale, ramp, "neutral", m["source"],
                   description, values, note),
            "family": "innovazione", "short": m["short"], "cite": m["cite"]}


def build() -> None:
    world = load_interim("_world")
    C = Comuni()
    proj = MapProjection(**world["projection"])
    grid = HexGrid(**world["grid"])
    owner = world["owner"]
    geoids = world["counties"]
    t = comune_table(C)
    weights, placed = hex_weights(world, C, proj, grid)
    people_k = [t["population"][g] for g in geoids]

    hex_area = 1.5 * math.sqrt(3) * (grid.radius / proj.scale) ** 2  # km²
    density = [None] * grid.size
    for i, parts in enumerate(weights):
        if owner[i] < 0:
            continue
        people = sum(people_k[k] * share for k, share in parts if people_k[k])
        italian = sum(1 for k in world["county_samples"][i] if k >= 0) or 1
        density[i] = round(people / (hex_area * italian / 7), 1)

    def col(metric, digits):
        return spread(weights, people_k, [t[metric][g] for g in geoids], digits)

    def mask(values):
        return [v if owner[i] >= 0 else None for i, v in enumerate(values)]

    pct = world["pct"]
    land = {k: mask([round(pct[k][i] / 100, 3) for i in range(grid.size)]) for k in ("forest", "crop", "developed")}
    farmland = mask([round((pct["crop"][i] + pct["pasture"][i]) / 100, 3) for i in range(grid.size)])

    lenses = [
        lens("density", "people", "Densità", "l-people", "👥", "abitanti / km²", "float", "log",
             ["#1b1035", "#4b2377", "#9a3b8a", "#e0645e", "#f9b24a", "#fff3a8"], "neutral", "istat_popolazione",
             f"Residenti al 1° gennaio {C.pop_year} (ISTAT) per km² di terra dell'esagono. Ogni comune distribuisce i "
             "suoi residenti sugli esagoni in proporzione ai suoi punti di campionamento." + DOMAIN_NOTE,
             mask(density)),
        lens("age", "people", "Età mediana", "l-age", "🎂", "anni", "years", "linear",
             ["#00224e", "#35456c", "#666970", "#948e77", "#c8b866", "#fee838"], "neutral", "istat_popolazione",
             f"Età mediana dei residenti al 1° gennaio {C.pop_year}, calcolata per comune dalle età singole ISTAT e "
             "mediata sui comuni dell'esagono, pesando i residenti." + DOMAIN_NOTE, mask(col("median_age", 1))),
        lens("growth", "people", "Crescita", "l-growth", "📈", "% di variazione dei residenti", "float", "linear",
             ["#03051a", "#4c1d4b", "#a11a5b", "#e83f3f", "#f69c73", "#faebdd"], "neutral", "istat_popolazione",
             f"Variazione dei residenti tra il 1° gennaio {BASELINE_YEAR} e il 1° gennaio {C.pop_year}, sui confini "
             f"comunali del {C.pop_year} (i comuni fusi nel frattempo sono sommati)." + DOMAIN_NOTE,
             mask([None if v is None else round(100 * v, 2) for v in col("growth", 4)]),
             note=f"Trapani e Misiliscemi non hanno un valore: Misiliscemi nasce da Trapani nel 2021."),
        lens("foreign_born", "people", "Stranieri", "l-foreign-born", "🌍", "quota dei residenti", "pct", "linear",
             ["#0b0405", "#382a54", "#395d9c", "#3497a9", "#60ceac", "#def5e5"], "neutral", "istat_stranieri",
             f"Residenti con cittadinanza straniera sul totale dei residenti, 1° gennaio {C.pop_year} (ISTAT, "
             "bilancio demografico e popolazione straniera per età e sesso)." + DOMAIN_NOTE,
             mask(col("foreign_born", 4)),
             note="Conta la cittadinanza, non il luogo di nascita: chi è nato all'estero ed è diventato italiano non "
                  "è contato, i figli di stranieri nati in Italia sì."),
        lens("income", "prosperity", "Reddito", "l-income", "💶", "reddito medio per contribuente, €", "usd",
             "linear", ["#3a1c0b", "#7a4413", "#b8781f", "#e3b23c", "#f6e27f", "#fffbe0"], "good", "mef_redditi",
             f"Reddito complessivo IRPEF medio per contribuente, anno d'imposta {C.mef_year} (MEF, Dipartimento delle "
             "Finanze), per comune di domicilio fiscale, mediato sui comuni dell'esagono pesando i residenti."
             + DOMAIN_NOTE, mask(col("income", 0)),
             note="Reddito dichiarato ai fini IRPEF, medio (non mediano): esclude i redditi esenti e quelli tassati a "
                  "parte, e un contribuente non è una famiglia."),
        lens("poverty", "prosperity", "Redditi bassi", "l-poverty", "🪙", "contribuenti sotto 10.000 €", "pct",
             "linear", ["#1a0b2e", "#4a1650", "#8a2160", "#c84a4f", "#ec8c4f", "#fbd38d"], "bad", "mef_redditi",
             f"Quota dei contribuenti con un reddito complessivo dichiarato tra 0 e 10.000 €, anno d'imposta "
             f"{C.mef_year} (MEF), per comune di domicilio fiscale, mediata sui comuni dell'esagono pesando i "
             "residenti." + DOMAIN_NOTE, mask(col("poverty", 4)),
             note="Non è un tasso di povertà: conta il reddito IRPEF dichiarato di ogni contribuente, non della "
                  "famiglia. È alto anche dove molti lavorano in Svizzera (frontalieri) o part-time."),
        lens("home", "prosperity", "Valore delle case", "l-home", "🏠", "€/m²", "float", "log",
             ["#1d0f2e", "#3f1f5c", "#7a3b7f", "#c0607a", "#ee9a6c", "#fde4b0"], "neutral", "ade_omi",
             f"Valore di compravendita delle abitazioni civili in stato normale, € per m² (Agenzia delle Entrate – OMI, "
             f"{C.omi.year}/{C.omi.semester}): punto medio dell'intervallo di ogni zona OMI, media delle zone del comune "
             "pesata sui residenti, poi mediata sui comuni dell'esagono pesando i residenti." + DOMAIN_NOTE,
             mask(col("home_value", 0)),
             note="Quotazioni OMI: indicazioni di massima, non perizie. Senza colore i comuni dove nessun residente vive "
                  "in una zona OMI con il valore delle abitazioni civili."),
        lens("bachelors", "knowledge", "Laureati", "l-degrees", "🎓", "quota dei residenti di 25 anni e più", "pct",
             "linear", ["#08203e", "#0f4c81", "#2a7fc1", "#5fa8e0", "#a6d1f2", "#eaf5ff"], "good", "istat_istruzione",
             f"Residenti di 25 anni e più con un titolo terziario (laurea di primo o secondo livello, dottorato), "
             f"sul totale dei residenti di 25 anni e più: ISTAT, censimento permanente, {t['_edu_year']}." + DOMAIN_NOTE,
             mask(col("bachelors", 4))),
        chain_lens("hightech", "Innovazione: alta tecnologia", "quota degli addetti delle imprese", "pct",
                   ["#241a3a", "#46307a", "#6a4fc0", "#8f7fe6", "#bdb3f7", "#efeaff"],
                   "Addetti delle unità locali delle imprese nelle divisioni Ateco che Eurostat classifica ad alta "
                   f"tecnologia ({', '.join(hightech.DIVISIONS)}: farmaceutica, elettronica, media, telecomunicazioni, "
                   f"informatica, ricerca e sviluppo), sul totale degli addetti: ISTAT, ASIA {C.asia_year}. "
                   + CHAIN_RULE + DOMAIN_NOTE, mask(col("hightech_map", 4)),
                   "Addetti in farmaceutica, elettronica, digitale, media e ricerca, senza università ed enti pubblici. "
                   "Non misura l'innovazione. " + CHAIN_SMALL),
        chain_lens("startups", "Innovazione: imprese innovative", "imprese innovative ogni 10.000 abitanti", "float",
                   ["#2b3a40", "#1f5560", "#14797f", "#13a39a", "#4fd8b4", "#d9fbe8"],
                   "Startup e PMI innovative iscritte alle sezioni speciali del Registro delle imprese, contate nel "
                   "comune della sede legale, ogni 10.000 residenti (fonte: startup.registroimprese.it, InfoCamere – "
                   f"MIMIT, elenchi del {innovation.italian_date()}). " + CHAIN_RULE + DOMAIN_NOTE,
                   mask(col("innov_map", 2)),
                   "Startup e PMI iscritte al Registro, per sede legale. Chi cresce esce dall'elenco; i bandi "
                   "regionali alzano il numero. " + CHAIN_SMALL),
        chain_lens("horizon", "Innovazione: fondi europei", "€ per abitante", "usd",
                   ["#2f1b28", "#66304a", "#a34a6c", "#d47c93", "#f0b4be", "#fff0ef"],
                   "Contributo UE netto di Horizon 2020 e Horizon Europe (dal 2014) alle organizzazioni con sede nel "
                   "comune, per residente: università, enti di ricerca, imprese e altri (fonte: CORDIS, dati del "
                   f"{horizon.italian_date()}). Il comune si riconosce dal nome della città: è collocato il "
                   f"{horizon.share_text()} dei fondi italiani. Chi non ha avuto fondi vale 0 e prende il colore più "
                   "scuro. " + CHAIN_RULE + DOMAIN_NOTE, mask(col("horizon_map", 2)),
                   "Fondi Horizon dal 2014, per sede di chi li riceve: il CNR porta a Roma anche gli istituti altrove. "
                   f"Collocato il {horizon.share_text()} dei fondi. " + CHAIN_SMALL, scale="log"),
        lens("forest", "land", "Boschi", "l-forest", "🌲", "quota della terra dell'esagono", "pct", "linear",
             ["#0b1f0f", "#14401c", "#1f6b2b", "#3a9443", "#7fc07a", "#d5efcd"], "neutral", "worldcover",
             "Quota della terra dell'esagono coperta da alberi (ESA WorldCover 2021, classe 10).",
             land["forest"], domain=[0, 1]),
        lens("farmland", "land", "Coltivi", "l-farmland", "🚜", "quota della terra dell'esagono", "pct", "linear",
             ["#141d05", "#2f4510", "#557019", "#84a02a", "#b8cf55", "#eef7b8"], "neutral", "worldcover",
             "Quota della terra dell'esagono a coltivi (ESA WorldCover 2021, classe 40; WorldCover non distingue i "
             "pascoli).", farmland, domain=[0, 1]),
        lens("developed", "land", "Costruito", "l-developed", "🏙️", "quota della terra dell'esagono", "pct", "linear",
             ["#121218", "#2c2c3c", "#4b4b66", "#727294", "#a3a3c2", "#e2e2f0"], "neutral", "worldcover",
             "Quota della terra dell'esagono a superficie costruita (ESA WorldCover 2021, classe 50).",
             land["developed"], domain=[0, 1]),
    ]
    write_web("lenses.json", {"vintage": f"ISTAT, MEF, OMI, Registro delle imprese e CORDIS, {C.pop_year}", "groups": GROUPS, "families": FAMILIES, "lenses": lenses})
    print(f"    {len(lenses)} lenses; {len(placed)} municipalities without a sample point placed at their centre")
