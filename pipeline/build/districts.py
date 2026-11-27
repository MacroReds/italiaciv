"""City districts: the real industry specialisation of each city (province), as strategy-game districts.

Writes web/data/districts.json (contract in docs/DATA_CONTRACTS.md, "districts.json"), read on demand by the City
View, the banners' city-type badge and the advisors.

Data:

* ISTAT ASIA 2024 (``istat_asia``): average employees of local units per municipality and two-digit Ateco 2007
  division. Rows ISTAT does not publish are zeros (divisions add up to the total in every municipality: checked).
* ISTAT public institutions 2020 (``istat_istituzioni_pubbliche``, through ``Comuni.ipub``): staff per local unit.
  ASIA leaves public administration out, so the Government plaza is public staff outside schools, health and
  culture (total − P − Q − R), and the Theater square adds public museums and arts (groups 90, 91).

Jobs are counted where the local unit is. The denominator of every location quotient is ASIA total + public staff,
for the city and for Italy alike: LQ = (city jobs in the district ÷ city jobs) ÷ (the same ratio for Italy).

The rule (also published in the file as ``rule.text``) is the original's: a district appears when its LQ ≥ 1.25 with
≥ 1,000 jobs or ≥ 1% of the city's jobs, or when one of its specialities has LQ ≥ 3 with ≥ 1,000 jobs; ranked by jobs
above the national norm; up to 5. A Harbor needs a footprint hex that is water or next to water.

ASIA publishes no pay, so ``avg_pay`` is null; the one-year change is null too (one year of data). Military is
omitted in this port, so there is no Encampment. The division titles are the Ateco 2007 classification's own.
"""

from __future__ import annotations

import json

from ..core.hexgrid import HexGrid
from ..core.paths import WEB_DATA
from ..core.store import load_interim, write_web
from .comuni import Comuni
from .world import LAND

REQUIRES = ["_world", "istat_asia", "istat_istituzioni_pubbliche", "istat_confini", "istat_codici",
            "istat_popolazione", "istat_occupati_2021", "istat_conti_territoriali", "mef_redditi", "cities.json"]
PRODUCES = ["districts.json"]

RULE = {"min_lq": 1.25, "min_jobs": 1000, "min_share": 0.01, "specialty_lq": 3.0, "specialty_jobs": 1000,
        "max_per_city": 5, "harbor_needs_water": True, "badge_lq": 6.0, "badge_share": 0.03, "top_min_jobs": 1000,
        "top_n": 8}
RULE["text"] = (
    "Un distretto compare quando i suoi settori, sommati, hanno un quoziente di localizzazione (QL) di almeno 1,25 "
    "e almeno 1.000 addetti o l'1% degli addetti della città; oppure quando una sua specializzazione da sola ha QL di "
    "almeno 3 e 1.000 addetti. QL = quota degli addetti della città in quei settori ÷ la stessa quota in Italia. "
    "I distretti si ordinano per addetti sopra la media nazionale (addetti − addetti ÷ QL), fino a 5. Il Porto "
    "richiede che la città tocchi l'acqua. Il distintivo è il distretto più forte; vince però un distretto con QL di "
    "almeno 6 e almeno il 3% degli addetti. Il nome del distintivo è quello della specializzazione quando ha QL di "
    "almeno 3.")
RULE["county_note"] = ("Per i comuni vale la stessa regola, senza il controllo dell'acqua per il Porto: nei comuni "
                       "piccoli bastano poche imprese per superarla.")

# id, name, colour, ASIA divisions, public-institution parts, specialities, badge, caveat
CATALOG = [
    {"id": "campus", "name": "Campus", "icon": "d-campus", "color": "#4a7bd0",
     "naics": ["72", "62", "63"], "public": [],
     "sub": {"72": "Ricerca e sviluppo", "62": "Software e informatica", "63": "Servizi d'informazione"},
     "badge": {"id": "scientific", "label": "Città della conoscenza",
               "labels": {"72": "Città della ricerca", "62": "Città del software"}},
     "description": "Ricerca scientifica, software e servizi informatici delle imprese.",
     "caveat": "Università ed enti di ricerca pubblici non sono nel registro ASIA: qui contano solo le imprese."},
    {"id": "commercial_hub", "name": "Centro finanziario", "icon": "d-commercial", "color": "#d0a030",
     "naics": ["64", "65", "66"], "public": [],
     "sub": {"64": "Banche e finanza", "65": "Assicurazioni", "66": "Servizi finanziari ausiliari"},
     "badge": {"id": "commercial", "label": "Città della finanza", "labels": {"65": "Città delle assicurazioni"}},
     "description": "Banche, assicurazioni e servizi finanziari.", "caveat": None},
    {"id": "industrial_zone", "name": "Zona industriale", "icon": "d-industrial", "color": "#c06a30",
     "naics": ["05", "06", "07", "08", "09", *[f"{d}" for d in range(10, 34)]], "public": [],
     "sub": {"29": "Automobili", "30": "Navi, aerei e treni", "26": "Elettronica", "21": "Farmaceutica",
             "19": "Raffinazione", "24": "Metallurgia", "06": "Petrolio e gas", "13": "Tessile",
             "14": "Abbigliamento", "15": "Pelle e calzature", "31": "Mobili", "23": "Ceramica e vetro",
             "10": "Alimentare", "11": "Bevande", "28": "Macchinari", "32": "Occhiali, gioielli e altro"},
     "badge": {"id": "industrial", "label": "Città delle fabbriche",
               "labels": {"29": "Città dell'auto", "30": "Città di navi e aerei", "26": "Città dell'elettronica",
                          "21": "Città del farmaco", "24": "Città dell'acciaio", "13": "Città del tessile",
                          "14": "Città della moda", "15": "Città della pelle", "31": "Città del mobile",
                          "23": "Città della ceramica", "11": "Città del vino", "10": "Città del cibo",
                          "28": "Città delle macchine", "32": "Città degli occhiali e dei gioielli",
                          "19": "Città delle raffinerie", "06": "Città del petrolio"}},
     "description": "Manifattura ed estrazione: le fabbriche e i distretti industriali.", "caveat": None},
    {"id": "harbor", "name": "Porto", "icon": "d-harbor", "color": "#2f8aa8",
     "naics": ["50"], "public": [], "sub": {"50": "Trasporto marittimo"},
     "badge": {"id": "maritime", "label": "Città di porto", "labels": {}},
     "description": "Trasporto per mare e per vie d'acqua.",
     "caveat": "I servizi portuali stanno nella divisione Ateco 52 con tutto il magazzinaggio, quindi non sono contati."},
    {"id": "theater_square", "name": "Piazza dei teatri", "icon": "d-theater", "color": "#a04aa0",
     "naics": ["90", "91", "59", "60"], "public": ["90", "91"],
     "sub": {"90": "Arti e spettacolo", "91": "Musei e biblioteche", "59": "Cinema, video e musica",
             "60": "Radio e televisione"},
     "badge": {"id": "cultural", "label": "Città delle arti",
               "labels": {"91": "Città dei musei", "59": "Città del cinema", "60": "Città della televisione"}},
     "description": "Arti, spettacolo, musei, cinema e televisione, imprese e personale pubblico.",
     "caveat": "Il personale pubblico è del 2020, le imprese del 2024."},
    {"id": "entertainment_complex", "name": "Polo turistico", "icon": "d-entertainment", "color": "#d05a7a",
     "naics": ["55", "93", "92"], "public": [],
     "sub": {"55": "Alberghi e alloggi", "93": "Sport e divertimento", "92": "Lotterie e scommesse"},
     "badge": {"id": "entertainment", "label": "Città turistica", "labels": {}},
     "description": "Alberghi e altri alloggi, sport, divertimento e giochi.", "caveat": None},
    {"id": "aerodrome", "name": "Aeroporto", "icon": "d-aerodrome", "color": "#6a8ab0",
     "naics": ["51"], "public": [], "sub": {"51": "Trasporto aereo"},
     "badge": {"id": "aviation", "label": "Snodo aereo", "labels": {}},
     "description": "Compagnie aeree e trasporto aereo.",
     "caveat": "I servizi aeroportuali stanno nella divisione Ateco 52 con tutto il magazzinaggio, quindi non sono contati."},
    {"id": "government_plaza", "name": "Palazzi del governo", "icon": "d-government", "color": "#7a6a5a",
     "naics": [], "public": ["PA"], "sub": {},
     "badge": {"id": "governmental", "label": "Città di governo", "labels": {}},
     "description": "Personale delle istituzioni pubbliche, escluse scuola, sanità e cultura.",
     "caveat": "Dati delle istituzioni pubbliche al 2020, contati dove ha sede l'unità locale."},
    {"id": "aqueduct", "name": "Acquedotto e centrali", "icon": "d-aqueduct", "color": "#3aa0c0",
     "naics": ["35", "36"], "public": [], "sub": {"35": "Energia elettrica e gas", "36": "Acqua"},
     "badge": {"id": "utility", "label": "Città dell'energia", "labels": {"36": "Città dell'acqua"}},
     "description": "Produzione e distribuzione di energia, gas e acqua.", "caveat": None},
]

# Ateco 2007 division titles (the classification's names, shortened where long)
TITLES = {
    "05": "Estrazione di carbone", "06": "Estrazione di petrolio e gas", "07": "Estrazione di minerali metalliferi",
    "08": "Altre attività estrattive", "09": "Servizi per l'estrazione", "10": "Industrie alimentari",
    "11": "Industria delle bevande", "12": "Industria del tabacco", "13": "Industrie tessili",
    "14": "Confezione di abbigliamento", "15": "Articoli in pelle e calzature", "16": "Legno e sughero",
    "17": "Carta", "18": "Stampa", "19": "Coke e raffinazione del petrolio", "20": "Prodotti chimici",
    "21": "Prodotti farmaceutici", "22": "Gomma e materie plastiche", "23": "Ceramica, vetro e cemento",
    "24": "Metallurgia", "25": "Prodotti in metallo", "26": "Computer ed elettronica",
    "27": "Apparecchiature elettriche", "28": "Macchinari", "29": "Autoveicoli", "30": "Altri mezzi di trasporto",
    "31": "Mobili", "32": "Altre manifatture (occhiali, gioielli, strumenti)", "33": "Riparazione e installazione di macchine",
    "35": "Energia elettrica e gas", "36": "Raccolta e distribuzione dell'acqua", "37": "Reti fognarie",
    "38": "Rifiuti", "39": "Risanamento", "41": "Costruzione di edifici", "42": "Ingegneria civile",
    "43": "Lavori di costruzione specializzati", "45": "Commercio e riparazione di veicoli",
    "46": "Commercio all'ingrosso", "47": "Commercio al dettaglio", "49": "Trasporto terrestre",
    "50": "Trasporto marittimo e per vie d'acqua", "51": "Trasporto aereo", "52": "Magazzinaggio e logistica",
    "53": "Servizi postali e corrieri", "55": "Alloggio", "56": "Ristorazione", "58": "Editoria",
    "59": "Cinema, video e musica", "60": "Radio e televisione", "61": "Telecomunicazioni",
    "62": "Software e consulenza informatica", "63": "Servizi d'informazione", "64": "Servizi finanziari",
    "65": "Assicurazioni", "66": "Attività ausiliarie della finanza", "68": "Attività immobiliari",
    "69": "Attività legali e contabilità", "70": "Direzione aziendale e consulenza", "71": "Studi di architettura e ingegneria",
    "72": "Ricerca scientifica e sviluppo", "73": "Pubblicità e ricerche di mercato", "74": "Altre attività professionali",
    "75": "Servizi veterinari", "77": "Noleggio e leasing", "78": "Ricerca e selezione del personale",
    "79": "Agenzie di viaggio e tour operator", "80": "Vigilanza e investigazione", "81": "Servizi per edifici e paesaggio",
    "82": "Servizi di supporto alle imprese", "85": "Istruzione (privata)", "86": "Assistenza sanitaria (privata)",
    "87": "Assistenza residenziale", "88": "Assistenza sociale non residenziale", "90": "Attività creative e di spettacolo",
    "91": "Biblioteche, archivi e musei", "92": "Lotterie e scommesse", "93": "Sport e divertimento",
    "95": "Riparazione di computer e beni personali", "96": "Altri servizi alla persona",
}


def _r(x, n=2):
    return None if x is None else round(x, n)


class Jobs:
    """Jobs per municipality: ASIA divisions + public staff, and their national totals."""

    def __init__(self, C: Comuni):
        asia = load_interim("istat_asia")
        self.divisions = [c for c in asia["activity_codes"] if c.isdigit() and len(c) == 2]
        missing = [d for c in CATALOG for d in c["naics"] if d not in self.divisions]
        if missing:
            raise ValueError(f"districts: Ateco divisions not in ASIA: {missing}")
        untitled = [d for d in self.divisions if d not in TITLES]
        if untitled:
            raise ValueError(f"districts: no title for Ateco divisions {untitled}")
        self.C = C
        self.asia = {c: asia["counties"][c]["addetti"] for c in C.codes}
        bad = [c for c, a in self.asia.items()
               if abs(sum(a.get(d) or 0 for d in self.divisions) - (a["0010"] or 0)) > 0.6]
        if bad:
            raise ValueError(f"istat_asia: divisions do not add up to the total in {bad[:5]}")
        self.ipub = C.ipub
        self.ipub_year = C.ipub_year

    def asia_div(self, members, d) -> float:
        return sum(self.asia[c].get(d) or 0 for c in members)

    def public(self, members, part) -> float | None:
        if part == "PA":
            parts = [self.ipub[k].total(members) for k in ("0010", "P", "Q", "R")]
            if any(v is None for v in parts):
                return None
            return max(0.0, parts[0] - parts[1] - parts[2] - parts[3])
        return self.ipub[part].total(members)

    def total(self, members) -> float | None:
        asia = sum(self.asia[c]["0010"] or 0 for c in members)
        pub = self.ipub["0010"].total(members)
        return None if pub is None else asia + pub

    def district(self, members, cat) -> tuple[float | None, dict[str, float | None]]:
        """(district jobs, {speciality: jobs}); a speciality is an ASIA division plus its public part if any."""
        subs = {}
        for d in cat["sub"]:
            v = self.asia_div(members, d)
            if d in cat["public"]:
                p = self.public(members, d)
                v = None if p is None else v + p
            subs[d] = v
        tot = sum(self.asia_div(members, d) for d in cat["naics"])
        for part in cat["public"]:
            p = self.public(members, part)
            if p is None:
                return None, subs
            tot += p
        return tot, subs


def evaluate(J: Jobs, members, nat, wet: bool | None):
    """Districts passing the rule for an area (strongest first) and its top divisions. nat = national figures."""
    emp = J.total(members)
    if not emp:
        return emp, [], []
    out = []
    for cat in CATALOG:
        jobs, subs = J.district(members, cat)
        if jobs is None:
            continue
        lq = (jobs / emp) / nat["share"][cat["id"]] if nat["share"][cat["id"]] else None
        best = None
        for d, v in subs.items():
            if v is None or v < RULE["top_min_jobs"] or not nat["sub"][d]:
                continue
            sl = (v / emp) / nat["sub"][d]
            if sl > 1 and (best is None or sl > best[1]):
                best = (d, sl, v)
        broad = lq is not None and lq >= RULE["min_lq"] and (jobs >= RULE["min_jobs"] or jobs / emp >= RULE["min_share"])
        special = best is not None and best[1] >= RULE["specialty_lq"] and best[2] >= RULE["specialty_jobs"]
        if not (broad or special):
            continue
        if cat["id"] == "harbor" and wet is False:
            continue
        strength = max(jobs - jobs / lq if lq else 0, (best[2] - best[2] / best[1]) if special else 0)
        out.append({
            "id": cat["id"], "lq": _r(lq), "emp": round(jobs), "share": round(jobs / emp, 4), "avg_pay": None,
            "sub": best[0] if best else None, "sub_lq": _r(best[1]) if best else None,
            "sub_emp": round(best[2]) if best else None, "sub_lower_bound": False,
            "via": "broad" if broad else "specialty", "strength": round(strength), "suppressed": 0,
            "lower_bound": False,
        })
    out.sort(key=lambda d: -d["strength"])
    out = out[:RULE["max_per_city"]]
    top = []
    for d in J.divisions:
        v = J.asia_div(members, d)
        if v < RULE["top_min_jobs"] or not nat["div"][d]:
            continue
        top.append({"naics": d, "emp": round(v), "lq": _r((v / emp) / nat["div"][d]), "avg_pay": None,
                    "oty_pct": None, "suppressed": 0, "lower_bound": False})
    top.sort(key=lambda t: -t["lq"])
    return emp, out, top[:RULE["top_n"]]


def badge(districts, capital: bool):
    if not districts:
        return None
    cats = {c["id"]: c for c in CATALOG}
    pick = next((d for d in districts if d["lq"] is not None and d["lq"] >= RULE["badge_lq"]
                 and d["share"] >= RULE["badge_share"]), districts[0])
    cat = cats[pick["id"]]
    sub = pick["sub"] if pick["sub_lq"] is not None and pick["sub_lq"] >= RULE["specialty_lq"] else None
    label = cat["badge"]["labels"].get(sub) if sub else None
    if pick["id"] == "government_plaza" and capital:
        label = "Capitale"
    label = label or cat["badge"]["label"]
    what, lq = (cat["sub"][sub], pick["sub_lq"]) if sub else (cat["name"], pick["lq"])
    return {"id": cat["badge"]["id"], "label": label, "district": pick["id"], "basis": "asia",
            "text": f"{what}: {str(lq).replace('.', ',')}× la quota nazionale di addetti"}


def build() -> None:
    C = Comuni()
    J = Jobs(C)
    world = load_interim("_world")
    grid = HexGrid(**world["grid"])
    water = world["water"]
    cities = json.loads((WEB_DATA / "cities.json").read_text(encoding="utf-8"))

    codes = C.codes
    nat_emp = J.total(codes)
    nat = {"share": {}, "sub": {}, "div": {}}
    for cat in CATALOG:
        jobs, subs = J.district(codes, cat)
        nat["share"][cat["id"]] = jobs / nat_emp
        for d, v in subs.items():
            nat["sub"][d] = None if v is None else v / nat_emp
    for d in J.divisions:
        nat["div"][d] = J.asia_div(codes, d) / nat_emp

    out_cities = {}
    for c in cities:
        feet = c["footprint"]
        wet = any(water[i] != LAND or any(water[j] != LAND for j in grid.neighbours(i)) for i in feet)
        emp, ds, top = evaluate(J, c["counties"], nat, wet)
        if not emp:
            out_cities[c["id"]] = None
            continue
        out_cities[c["id"]] = {"emp": round(emp), "avg_pay": None, "counties": [len(c["counties"]), len(c["counties"])],
                               "top": top, "districts": ds, "badge": badge(ds, c.get("capital", False))}

    out_comuni = {}
    for code in codes:
        emp, ds, _ = evaluate(J, [code], nat, None)
        if emp:
            out_comuni[code] = {"emp": round(emp), "districts": [[d["id"], d["lq"], d["emp"]] for d in ds]}

    write_web("districts.json", {
        "version": 1,
        "vintage": f"ISTAT, registro ASIA unità locali {load_interim('istat_asia')['year']} e istituzioni pubbliche "
                   f"{J.ipub_year}",
        "year": load_interim("istat_asia")["year"],
        "sources": ["istat_asia", "istat_istituzioni_pubbliche"],
        "rule": RULE,
        "catalog": [{k: v for k, v in c.items()} for c in CATALOG],
        "industries": {d: {"title": TITLES[d], "it_emp": round(J.asia_div(codes, d))} for d in J.divisions},
        "national": {"emp": round(nat_emp), "avg_pay": None},
        "cities": out_cities,
        "counties": out_comuni,
    })
    n = sum(1 for v in out_cities.values() if v and v["districts"])
    badges = {}
    for v in out_cities.values():
        if v and v["badge"]:
            badges[v["badge"]["label"]] = badges.get(v["badge"]["label"], 0) + 1
    print(f"    {n}/{len(cities)} cities with districts; badges: "
          + ", ".join(f"{k} {v}" for k, v in sorted(badges.items(), key=lambda kv: -kv[1])))



def check(web_dir) -> list[tuple[str, str]]:
    """Every city has a row; national shares are consistent; districts are known ids, at most 5, rule respected."""
    path = web_dir / "districts.json"
    if not path.exists():
        return [("NOTE", "districts.json non costruito (facoltativo)")]
    d = json.loads(path.read_text(encoding="utf-8"))
    cities = json.loads((web_dir / "cities.json").read_text(encoding="utf-8"))
    ids = {c["id"] for c in CATALOG}
    out = []
    missing = [c["name"] for c in cities if c["id"] not in d["cities"]]
    out.append(("FAIL" if missing else "PASS", f"districts.json: {len(cities) - len(missing)}/{len(cities)} città"
                + (f", mancano {missing[:5]}" if missing else "")))
    bad = []
    for cid, row in d["cities"].items():
        if row is None:
            continue
        ds = row["districts"]
        if len(ds) > RULE["max_per_city"] or any(x["id"] not in ids for x in ds):
            bad.append(cid)
        if row["badge"] and row["badge"]["district"] not in {x["id"] for x in ds}:
            bad.append(cid)
        for x in ds:
            if x["via"] == "broad" and not (x["lq"] >= RULE["min_lq"]):
                bad.append(cid)
    out.append(("FAIL" if bad else "PASS", f"districts.json: regola e distintivi coerenti{f' (errori: {bad[:5]})' if bad else ''}"))
    n_comuni = len(d["counties"])
    out.append(("PASS" if n_comuni >= 7800 else "WARN", f"districts.json: {n_comuni} comuni con addetti"))
    size = path.stat().st_size // 1024
    out.append(("PASS" if size < 1000 else "WARN", f"districts.json {size} kB (caricato su richiesta)"))
    return out
