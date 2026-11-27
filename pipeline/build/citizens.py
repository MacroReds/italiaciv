"""City citizens: the people of each city (province) as rows of small figures, for the City View.

Writes web/data/citizens.json (contract in docs/DATA_CONTRACTS.md, "citizens.json"; Italian rows below).

The original draws five rows from the American Community Survey. Italy publishes none of the same tables by province
with recent data (occupations and the way people get to work stop at the 2011 census: see LIMITI.md), so the rows
are rebuilt from recent ISTAT data already in the pipeline, by municipality and summed per city:

* workforce: employed residents aged 15+ by branch (census 2021, ``istat_occupati_2021``, six branches). The figure
  keys are the original's drawings reused for the nearest branch; the labels in the file say what each one counts.
* age: residents on 1 January 2025 by single year of age (``istat_popolazione``): under 18, 18-34, 35-64, 65+.
* education: residents aged 25+ by highest title (census 2024, ``istat_istruzione``). Italy has no "some college".
* nativity → citizenship: Italian and foreign citizens on 1 January 2025 (``istat_stranieri``). Place of birth by
  province exists only as born in Italy / abroad in the 2021 census, so citizenship (current, by municipality) is used.
* commute: no row (no source after 2011).

Figures use largest-remainder rounding (each row's figures add up exactly). Specialists: categories whose share is
≥ 1.5× or ≤ 0.67× Italy's (shares under 1% both in the city and nationally are skipped).
"""

from __future__ import annotations

import json

from ..core.paths import WEB_DATA
from ..core.store import load_interim, write_web
from .comuni import Comuni
from .lenses import median_age

REQUIRES = ["istat_occupati_2021", "istat_popolazione", "istat_istruzione", "istat_stranieri", "istat_confini",
            "istat_codici", "istat_asia", "istat_istituzioni_pubbliche", "istat_conti_territoriali", "mef_redditi",
            "cities.json"]
PRODUCES = ["citizens.json"]

FIGURES = {"workforce": 20, "age": 10}
RULE = {"specialist_high": 1.5, "specialist_low": 0.67, "min_share": 0.01, "max_high": 4, "max_low": 2}
RULE["text"] = ("▲ una categoria pesa almeno 1,5 volte la sua quota in Italia, ▼ al massimo 0,67 volte (fino a 4 ▲ e "
                "2 ▼ per città; le categorie sotto l'1% sia qui sia in Italia non contano).")

# key (a figure the City View can draw), label, short legend label, [singular, plural] read-out phrase, source parts
GROUPS = {
    "workforce": [
        {"key": "farmer", "label": "Agricoltura, silvicoltura e pesca (Ateco A)", "short": "Agricoltura",
         "phrase": ["lavora nei campi, nei boschi o nella pesca", "lavorano nei campi, nei boschi o nella pesca"],
         "parts": ["A"]},
        {"key": "maker", "label": "Industria e costruzioni (Ateco B-F)", "short": "Industria ed edilizia",
         "phrase": ["lavora nell'industria o nelle costruzioni", "lavorano nell'industria o nelle costruzioni"],
         "parts": ["0011"]},
        {"key": "service", "label": "Commercio, alberghi e ristoranti (Ateco G, I)", "short": "Commercio e turismo",
         "phrase": ["lavora nel commercio, negli alberghi o nei ristoranti",
                    "lavorano nel commercio, negli alberghi o nei ristoranti"], "parts": ["0026"]},
        {"key": "engineer", "label": "Trasporti, logistica, informazione e comunicazione (Ateco H, J)",
         "short": "Trasporti e comunicazioni",
         "phrase": ["lavora nei trasporti, nella logistica o nelle comunicazioni",
                    "lavorano nei trasporti, nella logistica o nelle comunicazioni"], "parts": ["0091"]},
        {"key": "clerk", "label": "Finanza, immobiliare, professioni e servizi alle imprese (Ateco K-N)",
         "short": "Uffici e professioni",
         "phrase": ["lavora in banca, in uno studio professionale o nei servizi alle imprese",
                    "lavorano in banca, negli studi professionali o nei servizi alle imprese"], "parts": ["0092"]},
        {"key": "scholar", "label": "Pubblica amministrazione, istruzione, sanità e altri servizi (Ateco O-U)",
         "short": "Pubblico, scuola e sanità",
         "phrase": ["lavora nel pubblico, nella scuola, nella sanità o nei servizi alla persona",
                    "lavorano nel pubblico, nella scuola, nella sanità o nei servizi alla persona"], "parts": ["0093"]},
    ],
    "age": [
        {"key": "child", "label": "Sotto i 18 anni", "short": "Sotto i 18", "ages": (0, 17)},
        {"key": "young", "label": "Da 18 a 34 anni", "short": "18–34", "ages": (18, 34)},
        {"key": "midlife", "label": "Da 35 a 64 anni", "short": "35–64", "ages": (35, 64)},
        {"key": "elder", "label": "65 anni e più", "short": "65+", "ages": (65, None)},
    ],
    "education": [
        {"key": "less_than_hs", "label": "Al massimo la licenza media", "short": "Fino alla terza media",
         "phrase": ["ha al massimo la licenza media", "hanno al massimo la licenza media"], "parts": ["NED", "PSE", "LSE"]},
        {"key": "high_school", "label": "Diploma o qualifica professionale", "short": "Diploma",
         "phrase": ["ha un diploma o una qualifica", "hanno un diploma o una qualifica"], "parts": ["USE_IF"]},
        {"key": "bachelors", "label": "Laurea triennale o diploma ITS", "short": "Laurea triennale o ITS",
         "phrase": ["ha una laurea triennale o un diploma ITS", "hanno una laurea triennale o un diploma ITS"],
         "parts": ["BL"]},
        {"key": "graduate", "label": "Laurea magistrale o dottorato", "short": "Magistrale o dottorato",
         "phrase": ["ha una laurea magistrale o un dottorato", "hanno una laurea magistrale o un dottorato"],
         "parts": ["ML_RDD"]},
    ],
    "nativity": [
        {"key": "italian", "label": "Cittadini italiani", "short": "Italiani",
         "phrase": ["è cittadino italiano", "sono cittadini italiani"]},
        {"key": "foreign", "label": "Cittadini stranieri", "short": "Stranieri",
         "phrase": ["ha una cittadinanza straniera", "hanno una cittadinanza straniera"]},
    ],
}
ROWS = {
    "workforce": "Occupati residenti di 15 anni e più per settore (censimento permanente 2021)",
    "age": "Residenti per età al 1° gennaio 2025",
    "education": "Residenti di 25 anni e più per titolo di studio (censimento permanente 2024)",
    "nativity": "Residenti per cittadinanza al 1° gennaio 2025",
}


def largest_remainder(counts: dict[str, float], keys: list[str], n: int) -> dict[str, int]:
    total = sum(counts.get(k, 0) for k in keys)
    if total <= 0:
        return {k: 0 for k in keys}
    raw = {k: counts.get(k, 0) / total * n for k in keys}
    out = {k: int(v) for k, v in raw.items()}
    left = n - sum(out.values())
    for k in sorted(keys, key=lambda k: -(raw[k] - out[k]))[:left]:
        out[k] += 1
    return out


def make_row(row_id: str, counts: dict[str, float | None], extra: dict | None = None) -> dict | None:
    keys = [g["key"] for g in GROUPS[row_id]]
    if any(counts.get(k) is None for k in keys):
        return None
    total = sum(counts[k] for k in keys)
    if total <= 0:
        return None
    row = {"total": round(total), "counts": {k: round(counts[k]) for k in keys},
           "shares": {k: round(counts[k] / total, 3) for k in keys}}
    if row_id in FIGURES:
        row["figures"] = largest_remainder(counts, keys, FIGURES[row_id])
    row["_raw"] = {k: counts[k] / total for k in keys}
    if extra:
        row.update(extra)
    return row


class People:
    def __init__(self, C: Comuni):
        self.C = C
        edu = load_interim("istat_istruzione")
        self.edu_year = edu["year"]
        self.edu = {r["geoid"]: r for r in edu["counties"]}
        st = load_interim("istat_stranieri")
        self.foreign = {c: v.get("total") for c, v in st["comuni"].items()}
        self.foreign_date = st["date"]
        missing = [c for c in C.codes if c not in self.edu or c not in self.foreign]
        if missing:
            raise ValueError(f"citizens: municipalities without education or citizenship data: {missing[:5]}")

    def row(self, members) -> dict:
        C = self.C
        out = {}
        wf = {}
        for g in GROUPS["workforce"]:
            vals = [C.occ[p].total(members) for p in g["parts"]]
            wf[g["key"]] = None if any(v is None for v in vals) else sum(vals)
        out["workforce"] = make_row("workforce", wf)

        ages = [0] * 101
        for c in members:
            for i, v in enumerate(C.ages[c]):
                ages[min(i, 100)] += v or 0
        ag = {}
        for g in GROUPS["age"]:
            lo, hi = g["ages"]
            ag[g["key"]] = sum(ages[lo:(hi + 1 if hi is not None else len(ages))])
        out["age"] = make_row("age", ag, {"median": median_age(ages)})

        ed = {}
        for g in GROUPS["education"]:
            ed[g["key"]] = sum(sum(self.edu[c]["titles_25plus"].get(p) or 0 for p in g["parts"]) for c in members)
        row = make_row("education", ed)
        if row:
            row["bachelors_plus"] = round(row["shares"]["bachelors"] + row["shares"]["graduate"], 3)
        out["education"] = row

        pop = C.population.total(members)
        fo = sum(self.foreign[c] or 0 for c in members)
        row = make_row("nativity", {"italian": None if pop is None else pop - fo, "foreign": fo})
        if row:
            row["foreign_born"] = row["shares"]["foreign"]
        out["nativity"] = row
        out["commute"] = None
        return out


def specialists(row: dict, nat: dict) -> list[dict]:
    hi, lo = [], []
    for rid in GROUPS:
        r, n = row.get(rid), nat.get(rid)
        if not r or not n:
            continue
        for k, s in r["_raw"].items():
            ns = n["_raw"][k]
            if ns <= 0 or (s < RULE["min_share"] and ns < RULE["min_share"]):
                continue
            ratio = s / ns
            item = {"row": rid, "key": k, "share": round(s, 3), "national": round(ns, 3), "ratio": round(ratio, 2)}
            if ratio >= RULE["specialist_high"]:
                hi.append(item)
            elif ratio <= RULE["specialist_low"]:
                lo.append(item)
    hi.sort(key=lambda x: -x["ratio"])
    lo.sort(key=lambda x: x["ratio"])
    return hi[:RULE["max_high"]] + lo[:RULE["max_low"]]


def _strip(row: dict) -> dict:
    return {rid: ({k: v for k, v in r.items() if k != "_raw"} if isinstance(r, dict) else r) for rid, r in row.items()}


def build() -> None:
    C = Comuni()
    P = People(C)
    cities = json.loads((WEB_DATA / "cities.json").read_text(encoding="utf-8"))
    nat = P.row(C.codes)
    out = {}
    for c in cities:
        row = P.row(c["counties"])
        row["specialists"] = specialists(row, nat)
        row["reliable"] = True
        out[c["id"]] = _strip(row)
    national = _strip(nat)
    national["specialists"] = []
    groups = {rid: [{k: v for k, v in g.items() if k not in ("parts", "ages")} for g in gs] for rid, gs in GROUPS.items()}
    write_web("citizens.json", {
        "version": 1,
        "vintage": f"censimento permanente (occupati {C.occ_year}, titoli di studio {P.edu_year}), "
                   f"popolazione e cittadinanza al 1° gennaio {C.pop_year}",
        "year": C.pop_year,
        "sources": ["istat_occupati_2021", "istat_popolazione", "istat_istruzione", "istat_stranieri"],
        "figures": FIGURES,
        "rows": ROWS,
        "groups": groups,
        "rule": RULE,
        "national": national,
        "cities": out,
    })
    top = {}
    for cid, r in out.items():
        for s in r["specialists"][:1]:
            top[f"{s['row']}:{s['key']}"] = top.get(f"{s['row']}:{s['key']}", 0) + 1
    print(f"    {len(out)} cities; strongest specialist: " + ", ".join(f"{k} {v}" for k, v in sorted(top.items(), key=lambda kv: -kv[1])))


def check(web_dir) -> list[tuple[str, str]]:
    """Every city has its rows; figures add up; national totals match the sources."""
    path = web_dir / "citizens.json"
    if not path.exists():
        return [("NOTE", "citizens.json non costruito (facoltativo)")]
    d = json.loads(path.read_text(encoding="utf-8"))
    cities = json.loads((web_dir / "cities.json").read_text(encoding="utf-8"))
    out = []
    bad = []
    for c in cities:
        r = d["cities"].get(c["id"])
        if not r:
            bad.append(c["name"])
            continue
        for rid, n in FIGURES.items():
            if not r.get(rid) or sum(r[rid]["figures"].values()) != n:
                bad.append(f"{c['name']}:{rid}")
        for rid in GROUPS:
            if not r.get(rid) or abs(sum(r[rid]["shares"].values()) - 1) > 0.01:
                bad.append(f"{c['name']}:{rid}")
    out.append(("FAIL" if bad else "PASS", f"citizens.json: {len(cities)} città, tutte le righe e le figure tornano"
                + (f" (errori: {bad[:5]})" if bad else "")))
    nat = d["national"]
    pop = sum(c["population"] or 0 for c in cities)
    ok = nat["age"]["total"] == pop and nat["nativity"]["total"] == pop
    out.append(("PASS" if ok else "FAIL", f"citizens.json: residenti per età e cittadinanza = popolazione ({pop})"))
    tot = sum(d["cities"][c["id"]]["workforce"]["total"] for c in cities)
    out.append(("PASS" if abs(tot - nat["workforce"]["total"]) <= len(cities) else "WARN",
                f"citizens.json: occupati delle città {tot} contro Italia {nat['workforce']['total']}"))
    return out
