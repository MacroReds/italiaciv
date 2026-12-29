"""EU research funds by municipality: Italian participations in Horizon 2020 and Horizon Europe, from CORDIS.

Source: the two CSV archives of CORDIS (data.europa.eu datasets "CORDIS - EU research projects under Horizon 2020" and
"... Horizon Europe"), one ``organization.csv`` each: ``;`` separated, UTF-8 with BOM, decimal comma, one row per
organisation in a project. Licence: European Commission reuse notice (Decision 2011/833/EU), "© European Union,
CORDIS"; the CC BY 4.0 of cordis.europa.eu is for the site's editorial content. The beneficiaries' own texts
(project objectives) have other terms and are not read.

What is kept: ONLY COUNTS and sums per municipality. No organisation name, VAT number, address or website.

* money = ``netEcContribution`` (the EU contribution that stays with the participant, linked third parties taken out),
  every role. Anything that is not a number ≥ 0 stops the process.
* participations = distinct (project, organisation) with a funded role: coordinator, participant, thirdParty.
  ``partner`` and ``associatedPartner`` receive no EU funds by definition.
* kind: ``public`` = HES, REC, PUB (universities, research bodies, public bodies); ``sme`` = PRC with SME true;
  ``company`` = the other PRC; ``other`` = OTH or empty (foundations, associations).

Matching to a 2025 municipality: there is no ISTAT code, so by the NAME of the city, normalized as in
registro_startup, plus English names (Rome), a province code at the end ("GENOVA GE", "MEDA (MB)") or a province name
at the end. What is left (``Matcher.resolve``) is placed only inside the provinces its postcode belongs to, as learnt
from the rows matched by name, and only if ONE municipality fits: homonyms (Vignola / Vignola-Falesina), hamlets in
ISTAT's list of localities, a municipality named inside a longer text, one wrong letter. The rest stays unmatched: its
money is in Italy's total and in no municipality. The file's coordinates and NUTS codes are NOT used: many rows of
Genova, Milano, Napoli carry Rome's. For the rows matched by name the postcode is a check (``coverage.cap_disagree_*``).

The list of localities (2021 census, CC BY 4.0) is inside the archives of ``istat_sezioni``, already downloaded.

Interim: data/interim/cordis_horizon.json

    {
      "date": "2026-11-27",                         # the older of the two archives (date of organization.csv in the zip)
      "comuni": {"015146": {"h2020": {"public": [n, eur], "company": [...], "sme": [...], "other": [...]}, "he": {...}}},
      "italia": {...same shape, unmatched rows included...},
      "coverage": {"participations", "rows", "rows_matched", "rows_by_cap", "rows_share", "eur", "eur_matched", "eur_share", "unmatched_eur",
                   "cap_disagree_rows", "cap_disagree_share", "unmatched": {"<city as written>": rows, ...}}
    }
"""

from __future__ import annotations

import csv
import io
import math
import re
import zipfile
from collections import Counter, defaultdict

from ..core.paths import RAW
from ..core.source import Source, SourceInfo
from ..core.store import load_interim
from .registro_startup import Index, name_keys, norm

URL = "https://cordis.europa.eu/data/cordis-{}projects-csv.zip"
ARCHIVES = {"h2020": "h2020", "he": "HORIZON"}  # programme → its name in the address
KINDS = ("public", "company", "sme", "other")
FUNDED = {"coordinator", "participant", "thirdParty"}
UNFUNDED = {"partner", "associatedPartner", "internationalPartner"}
MIN_SHARE = 0.95  # of the euros, in a municipality: below it the measure is not published (decided by Reds)
ENGLISH = {"rome": "roma", "milan": "milano", "florence": "firenze", "naples": "napoli", "turin": "torino",
           "venice": "venezia", "genoa": "genova", "padua": "padova", "mantua": "mantova", "leghorn": "livorno",
           "syracuse": "siracusa"}


def read_rows(zf_bytes: bytes) -> tuple[list[dict], str]:
    """(rows of Italian organisations, ISO date of the file)."""
    csv.field_size_limit(10**9)
    with zipfile.ZipFile(io.BytesIO(zf_bytes)) as z:
        info = z.getinfo("organization.csv")
        with z.open(info) as f:
            rows = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""), delimiter=";")
            return [r for r in rows if r["country"] == "IT"], "{:04d}-{:02d}-{:02d}".format(*info.date_time[:3])


def kind(r: dict) -> str:
    t = r["activityType"]
    if t in ("HES", "REC", "PUB"):
        return "public"
    if t == "PRC":
        return "sme" if r["SME"].lower() == "true" else "company"
    if t in ("OTH", ""):
        return "other"
    raise ValueError(f"unknown activityType {t!r}")


def euros(r: dict) -> float:
    try:
        v = float(r["netEcContribution"].replace(",", "."))
    except ValueError:
        v = math.nan
    if not (math.isfinite(v) and v >= 0):
        raise ValueError(f"netEcContribution is not an amount: {r['netEcContribution']!r} (project {r['projectID']})")
    return v


def localities() -> list[tuple[str, str]]:
    """(municipality on 1 January 2025, name) of every ISTAT locality of the 2021 census."""
    moved = load_interim("istat_codici")["transitions"]["2021"]
    out = []
    for path in sorted((RAW / "istat_sezioni").glob("R??_21.zip")):
        with zipfile.ZipFile(path) as z:
            text = z.read(f"TAB/LOC_{path.stem}.csv").decode("utf-16")
        for r in csv.DictReader(io.StringIO(text, newline=""), delimiter="\t"):
            old = r["PRO_COM"].strip().zfill(6)
            to = moved[old]["to"] if old in moved else [[old, 1]]
            if len(to) == 1:  # a split municipality: the code does not say which part
                out.append((to[0][0], r["NOME"]))
    if len({g for g, _ in out}) < 7800:
        raise ValueError(f"istat_sezioni: località di soli {len({g for g, _ in out})} comuni")
    return out


def postcode(r: dict) -> str | None:
    m = re.match(r"^(?:IT?-)?\s*(\d{5})\b", r["postCode"].strip())
    return m[1] if m else None


def one_edit(a: str, b: str) -> bool:
    """One letter added, missing, changed, or two neighbours swapped."""
    if abs(len(a) - len(b)) > 1 or a == b:
        return False
    i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    if len(a) == len(b):
        return a[i + 1:] == b[i + 1:] or (a[i:i + 2] == b[i:i + 2][::-1] and a[i + 2:] == b[i + 2:])
    return a[i + 1:] == b[i:] if len(a) > len(b) else a[i:] == b[i + 1:]


class Matcher:
    """City as written in CORDIS → geoid: ``match`` by name only, ``place`` for a whole set of rows."""

    def __init__(self):
        self.idx = Index()
        conf = load_interim("istat_confini")
        self.sigla_of = {p["code"]: p["sigla"] for p in conf["provinces"]}
        self.province = {c["geoid"]: self.sigla_of[c["province"]] for c in conf["counties"]}
        self.siglas = set(self.sigla_of.values())
        self.by_province_name = {norm(p["name"]): p["sigla"] for p in conf["provinces"]}
        self.hamlets = defaultdict(set)
        for g, name in localities():
            if g in self.province:
                for key in name_keys(name, None):  # "Spicchio-Sovigliana"
                    self.hamlets[key].add(g)

    def _one(self, key: str, sigla: str | None = None) -> str | None:
        key = norm(ENGLISH.get(key, key))
        hits = self.idx.by_prov.get((sigla, key)) if sigla else self.idx.by_name.get(key)
        return next(iter(hits)) if hits and len(hits) == 1 else None

    def match(self, city: str) -> str | None:
        k = norm(city)
        if g := self._one(k):
            return g
        head, _, last = k.rpartition(" ")
        if head and last.upper() in self.siglas and (g := self._one(head, last.upper())):
            return g
        for name, sigla in self.by_province_name.items():
            if k.endswith(" " + name) and (g := self._one(k[: -len(name) - 1], sigla)):
                return g
        return None

    def place(self, rows: list[dict]) -> list[tuple[str | None, bool]]:
        """(geoid, found with the postcode) of each row."""
        by_name = [self.match(r["city"]) for r in rows]
        provinces, places = defaultdict(Counter), defaultdict(set)
        for r, g in zip(rows, by_name):
            if g and (cap := postcode(r)):
                provinces[cap[:2]][self.province[g]] += 1
                places[cap].add(g)
        out = []
        for r, g in zip(rows, by_name):
            cap = None if g else postcode(r)
            if cap:
                seen = provinces[cap[:2]]
                near = {p for p, n in seen.items() if n >= 0.02 * sum(seen.values())}
                out.append((self.resolve(r["city"], near, places[cap]), True))
            else:
                out.append((g, False))
        return out

    def resolve(self, city: str, near: set[str], here: set[str]) -> str | None:
        """A city that ``match`` does not know, inside the provinces ``near`` its postcode; ``here`` = the municipalities
        already seen with that very postcode. Each rule answers only if exactly one municipality fits."""
        only = lambda hits: next(iter(h)) if len(h := {g for g in hits if self.province[g] in near}) == 1 else None
        k = norm(city)
        texts = [k]  # also without a province at the end and without "frazione" at the start
        head, _, last = k.rpartition(" ")
        if head and last.upper() in self.siglas:
            texts.append(head)
        texts += [k[: -len(n) - 1] for n in self.by_province_name if k.endswith(" " + n)]
        texts += [t.split(" ", 1)[1] for t in texts if t.startswith(("frazione ", "hamlet ", "localita "))]
        for t in texts:
            if g := only(self.idx.by_name.get(t, ())):
                return g
        for t in texts:
            if g := only(self.hamlets.get(t, ())):
                return g
        words = k.split()
        inside = {" ".join(words[i:j]) for i in range(len(words)) for j in range(i + 1, len(words) + 1)}
        found = {t: g for t in inside if t in self.idx.by_name and (g := only(self.idx.by_name[t]))}
        found = {t: g for t, g in found.items() if not any(t != u and f" {t} " in f" {u} " for u in found)}
        # the name of a province is usually there to say where the place is, not which municipality
        if smaller := {g for t, g in found.items() if t not in self.by_province_name}:
            return next(iter(smaller)) if len(smaller) == 1 else None
        if len(set(found.values())) == 1 and (g := next(iter(found.values()))) in here:
            return g
        for t in texts:
            if len(t) >= 5 and (g := only({g for n, gs in self.idx.by_name.items() if one_edit(t, n) for g in gs})):
                return g
        return None


def cap_disagreement(rows: list[tuple[dict, str | None, float]], province: dict[str, str]) -> tuple[int, float]:
    """Matched rows whose postcode belongs elsewhere: the first two digits are used by the matched province in under 2%
    of the rows with those digits. Only for the rows matched by name, where the postcode had no say."""
    seen = defaultdict(Counter)
    keyed = []
    for r, g, eur in rows:
        if g and (cap := postcode(r)):
            seen[cap[:2]][province[g]] += 1
            keyed.append((cap[:2], province[g], eur))
    bad = [e for cap, p, e in keyed if seen[cap][p] < 0.02 * sum(seen[cap].values())]
    return len(bad), math.fsum(bad)


def count(programmes: dict[str, list[dict]], matcher: Matcher) -> dict:
    """{"h2020": rows, "he": rows} → counts and sums per municipality and for Italy, with the coverage."""
    n: Counter = Counter()  # (geoid | None, programme, kind) → participations
    money = defaultdict(list)
    seen, unmatched, checked, by_name = set(), Counter(), [], []
    placed = iter(matcher.place([r for rows in programmes.values() for r in rows]))
    for prog, rows in programmes.items():
        for r in rows:
            if r["role"] not in FUNDED | UNFUNDED:
                raise ValueError(f"unknown role {r['role']!r}")
            (g, by_cap), eur = next(placed), euros(r)
            key = (g, prog, kind(r))
            money[key].append(eur)
            checked.append((r, g, eur))
            if not by_cap:
                by_name.append((r, g, eur))
            if g is None:
                unmatched[r["city"].strip()] += 1
            who = (prog, r["projectID"], r["organisationID"])
            if r["role"] in FUNDED and who not in seen:
                seen.add(who)
                n[key] += 1

    def cell(g, p, k) -> list:
        return [n[g, p, k], round(math.fsum(money.get((g, p, k), ())), 2)]

    places = sorted({g for g, _, _ in money if g})
    per_comune = {g: {p: {k: cell(g, p, k) for k in KINDS} for p in programmes} for g in places}
    italia = {p: {k: [sum(n[g, p, k] for g in (*places, None)),
                      round(math.fsum(e for g in (*places, None) for e in money.get((g, p, k), ())), 2)]
                  for k in KINDS} for p in programmes}
    total = math.fsum(e for _, _, e in checked)
    matched = math.fsum(e for _, g, e in checked if g)
    rows_matched = sum(1 for _, g, _ in checked if g)
    cap_rows, cap_eur = cap_disagreement(by_name, matcher.province)
    return {
        "comuni": per_comune,
        "italia": italia,
        "coverage": {
            "participations": len(seen),
            "rows": len(checked), "rows_matched": rows_matched,
            "rows_by_cap": rows_matched - sum(1 for _, g, _ in by_name if g), "rows_share": round(rows_matched / len(checked), 4),
            "eur": round(total, 2), "eur_matched": round(matched, 2), "eur_share": round(matched / total, 4) if total else None,
            "unmatched_eur": round(total - matched, 2),
            "cap_disagree_rows": cap_rows, "cap_disagree_share": round(cap_eur / total, 5) if total else None,
            "unmatched": dict(sorted(unmatched.items())),
        },
    }


def verify(out: dict) -> None:
    """Stops the process if too little is placed in a municipality or if the cells do not add up to the totals."""
    c = out["coverage"]
    if not c["eur"] or c["eur_matched"] < MIN_SHARE * c["eur"]:
        raise ValueError(f"cordis_horizon: abbinato a un comune {c['eur_matched']:.0f} di {c['eur']:.0f} €, sotto il "
                         f"{MIN_SHARE:.0%} deciso nella specifica (SC-003): {list(c['unmatched'].items())[:20]}")
    cells = lambda part, i: math.fsum(v[i] for prog in part.values() for v in prog.values())
    for name, got, want in (("Italia", cells(out["italia"], 1), c["eur"]),
                            ("comuni", math.fsum(cells(m, 1) for m in out["comuni"].values()), c["eur_matched"])):
        if abs(got - want) > 0.01 + 0.005 * 8 * len(out["comuni"]):  # each of the 8 cells is rounded to a cent
            raise ValueError(f"cordis_horizon: {name}, la somma delle celle è {got:.2f} € e il totale {want:.2f} €")
    if cells(out["italia"], 0) != c["participations"]:
        raise ValueError(f"cordis_horizon: {cells(out['italia'], 0):.0f} partecipazioni nelle celle, {c['participations']} contate")


class CordisHorizon(Source):
    info = SourceInfo(
        id="cordis_horizon",
        title="CORDIS: partecipazioni italiane a Horizon 2020 e Horizon Europe",
        publisher="Commissione europea, CORDIS",
        homepage="https://data.europa.eu/data/datasets/cordis-eu-research-projects-under-horizon-europe-2021-2027",
        license="Riuso consentito citando la fonte (Decisione 2011/833/UE della Commissione). © Unione europea, CORDIS; "
        "la somma per comune è un'elaborazione di italiaciv",
        description="Un record per ogni organizzazione in ogni progetto finanziato, con città, tipo di soggetto e "
        "contributo UE netto. Si tengono solo conteggi e somme per comune, tipo di soggetto e programma, mai i nomi "
        "delle organizzazioni. L'abbinamento al comune è per nome della città e codice postale, con l'elenco ISTAT delle località per le "
        "frazioni: la quota abbinata è dichiarata.",
        used_for=["Fondi europei per la ricerca: euro per abitante sulla mappa; contributi e partecipazioni per "
                  "comune, provincia, regione e Italia"],
    )

    def fetch(self, force=False):
        for name in ARCHIVES.values():
            self.download(URL.format(name), f"cordis-{name}projects-csv.zip", force=force, expect_binary=True)

    def process(self):
        programmes, dates = {}, []
        files = {p: f"cordis-{name}projects-csv.zip" for p, name in ARCHIVES.items()}
        for prog, f in files.items():
            programmes[prog], date = read_rows((self.raw_dir / f).read_bytes())
            dates.append(date)
        date = min(dates)
        out = count(programmes, Matcher())
        verify(out)
        c = out["coverage"]
        print(f"    {c['rows']} righe italiane, {c['eur'] / 1e6:.1f} milioni di €; abbinato a un comune il "
              f"{c['eur_share']:.2%} dei fondi e il {c['rows_share']:.2%} delle righe; CAP discorde in "
              f"{c['cap_disagree_rows']} righe ({c['cap_disagree_share']:.2%} dei fondi)")
        return {"vintage": f"CORDIS, Horizon 2020 e Horizon Europe, dati del {date[8:]}/{date[5:7]}/{date[:4]}",
                "date": date, **out, "_files": list(files.values())}
