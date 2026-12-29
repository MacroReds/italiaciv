"""Innovative businesses by municipality: the three weekly lists of the Registro delle imprese (InfoCamere for the MIMIT).

Source: startup.registroimprese.it, "Accesso ai dati": the weekly lists of **innovative startups** (``startup.zip``),
**innovative SMEs** (``pminnovative.zip``) and **certified incubators** (``incubatori.zip``), ``/isin/report?fileId=…``.
The portal asks the browser to prove it is human, so the files are NOT downloaded by the pipeline: Marco downloads
them by hand and saves them in ``data/raw/registro_startup/`` (same pattern as ade_omi). Inside each zip: one
``<list>_DDMMYYYY.csv`` (the list date; prefixes ``startup_``, ``pmi_``, ``incubatori_``) and an ``.xls`` with the same
rows. CSV: cp1252, separator ``|``, a header line, fields padded with spaces, one row per business. The three layouts
share the fields used here (pv = province code, comune, regione, sezione attività; startups and SMEs also have the
prevalenza femminile/giovanile/straniera). There is NO ISTAT municipal code.

Terms. The portal's legal notes (informative.infocamere.it/startup-e-pmi-innovative) forbid distributing the data and
extracting them "per via automatica e massiva" to build separate databases; the API terms (CondUso_v2.pdf, art.
3.2-3.3) forbid redistributing them and allow representing them citing startup.registroimprese.it. So this module
keeps ONLY COUNTS: the interim and everything built from it never contain a company name, tax code, website or any
row of the lists. Tax codes are read only in memory, to count the businesses that are on two lists. The raw files stay
in data/raw (git-ignored) and are never published.

Matching a row to a 2025 municipality: province code (``pv``) + normalized name, where a name is indexed whole and by
each part of a bilingual ISTAT name ("Bolzano/Bozen", "Savogna d'Isonzo-Sovodnje ob Soči"), plus a few aliases. If
that fails: the name alone if it is unique in the row's region (San Teodoro is listed under NU, now in Gallura), then
in Italy. Rows that still do not match (seats abroad written in the comune field) are counted in ``coverage``.

Interim: data/interim/registro_startup.json

    {
      "date": "2026-11-30",                       # date of the lists (from the CSV file names; all three must agree)
      "lists": {
        "startup": {
          "comuni": {"015146": {"total": int, "sections": {"K": int, ...}, "female": int, "young": int,
                                "foreign": int}, ...},   # only municipalities with at least one business
          "italia": {...same shape...},
          "regioni": {"LOMBARDIA": int, ...},     # rows per region as written in the file (check against the portal)
          "coverage": {"rows": int, "matched": int, "unmatched": {"<pv> <comune>": n, ...}}
        },
        "pmi": {...}, "incubatori": {...}
      },
      "sections": {"K": "TELECOMUNICAZIONI, ...", ...},   # ATECO 2025 section letter → label in the files
      "overlap": {"startup_pmi": int, "incubatori_startup": int, "incubatori_pmi": int}
    }

"Innovative businesses" (the lens) = startups + SMEs: the two sections exclude each other (``overlap.startup_pmi`` is
checked to be 0). Incubators are counted apart: some of them are also startups or SMEs. ``female`` / ``young`` /
``foreign``: prevalence "Maggioritaria", "Forte" or "Esclusiva" (incubators have no such field: 0). Sections are ATECO
**2025** (ICT is K, not J as in ATECO 2007).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import unicodedata
import zipfile
from collections import Counter, defaultdict

from ..core import fetch
from ..core.source import Source, SourceInfo
from ..core.store import atomic_write_text, load_interim

PAGE = "https://startup.registroimprese.it/isin/home"
LISTS = {  # id → (zip name, CSV prefix, label)
    "startup": ("startup.zip", "startup_", "startup innovative"),
    "pmi": ("pminnovative.zip", "pmi_", "PMI innovative"),
    "incubatori": ("incubatori.zip", "incubatori_", "incubatori certificati"),
}
ZIP_NAME = LISTS["startup"][0]
ALIAS = {"reggio emilia": "reggio nell emilia", "reggio calabria": "reggio di calabria"}
PREVALENCE = {"maggioritaria", "forte", "esclusiva"}


def norm(name: str) -> str:
    s = unicodedata.normalize("NFD", name).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return ALIAS.get(s, s)


def name_keys(name: str, alt: str | None) -> set[str]:
    keys = {norm(name)}
    for part in name.split("/") + re.split(r"[/-]", name) + ([alt] if alt else []):
        if part and part.strip():
            keys.add(norm(part))
    return keys


class Index:
    """(sigla, name) → geoid, and name → geoids per region and in Italy, from the 2025 boundaries."""

    def __init__(self):
        conf = load_interim("istat_confini")
        sigla = {p["code"]: p["sigla"] for p in conf["provinces"]}
        region = {s["fips"]: norm(s["name"]) for s in conf["states"]}
        self.by_prov: dict[tuple[str, str], set[str]] = defaultdict(set)
        self.by_region: dict[tuple[str, str], set[str]] = defaultdict(set)
        self.by_name: dict[str, set[str]] = defaultdict(set)
        for c in conf["counties"]:
            for k in name_keys(c["name"], c.get("name_alt")):
                self.by_prov[(sigla[c["province"]], k)].add(c["geoid"])
                self.by_region[(region[c["state_fips"]], k)].add(c["geoid"])
                self.by_name[k].add(c["geoid"])

    def match(self, pv: str, comune: str, regione: str) -> str | None:
        k = norm(comune)
        for hits in (self.by_prov.get((pv, k)), self.by_region.get((norm(regione), k)), self.by_name.get(k)):
            if hits and len(hits) == 1:
                return next(iter(hits))
        return None


def read_list(zf_bytes: bytes, prefix: str = "startup_") -> tuple[str, list[dict]]:
    """A list zip → (ISO date of the list, rows as {header: stripped value})."""
    with zipfile.ZipFile(io.BytesIO(zf_bytes)) as z:
        names = [n for n in z.namelist() if re.fullmatch(re.escape(prefix) + r"\d{8}\.csv", n.rsplit("/", 1)[-1])]
        if len(names) != 1:
            raise ValueError(f"expected one {prefix}DDMMYYYY.csv in the zip, found {z.namelist()}")
        text = z.read(names[0]).decode("cp1252")
    d = re.search(r"(\d{2})(\d{2})(\d{4})\.csv$", names[0])
    date = f"{d[3]}-{d[2]}-{d[1]}"
    rows = csv.reader(io.StringIO(text, newline=""), delimiter="|")
    header = [h.strip() for h in next(rows)]
    out = []
    for r in rows:
        if not any(x.strip() for x in r):
            continue
        if len(r) != len(header):
            raise ValueError(f"row with {len(r)} fields, header has {len(header)}")
        out.append({h: v.strip() for h, v in zip(header, r)})
    return date, out


def empty() -> dict:
    return {"total": 0, "sections": Counter(), "female": 0, "young": 0, "foreign": 0}


def add(acc: dict, row: dict) -> None:
    acc["total"] += 1
    sec = row.get("sezione attività", "")[:1]
    if sec:
        acc["sections"][sec] += 1
    for key, col in (("female", "prevalenza femminile"), ("young", "prevalenza giovanile"),
                     ("foreign", "prevalenza straniera")):
        if row.get(col, "").lower() in PREVALENCE:
            acc[key] += 1


def plain(a: dict) -> dict:
    return {**a, "sections": dict(sorted(a["sections"].items()))}


def count_list(rows: list[dict], idx: Index, labels: dict[str, str]) -> dict:
    """Rows of one list → counts per municipality, for Italy and per region (as written in the file)."""
    comuni: dict[str, dict] = defaultdict(empty)
    italia = empty()
    regioni: Counter = Counter()
    unmatched: Counter = Counter()
    for r in rows:
        add(italia, r)
        regioni[r["regione"]] += 1
        sec = r.get("sezione attività", "")
        if sec:
            labels.setdefault(sec[:1], sec[1:].strip())
        geoid = idx.match(r["pv"], r["comune"], r["regione"])
        if geoid is None:
            unmatched[f"{r['pv']} {r['comune']}"] += 1
            continue
        add(comuni[geoid], r)
    matched = sum(c["total"] for c in comuni.values())
    if matched + sum(unmatched.values()) != len(rows) or italia["total"] != len(rows):
        raise ValueError("counts do not add up")
    if matched < 0.995 * len(rows):
        raise ValueError(f"only {matched}/{len(rows)} businesses matched a municipality: {unmatched.most_common(20)}")
    return {
        "comuni": {g: plain(comuni[g]) for g in sorted(comuni)},
        "italia": plain(italia),
        "regioni": dict(sorted(regioni.items())),
        "coverage": {"rows": len(rows), "matched": matched, "unmatched": dict(sorted(unmatched.items()))},
    }


class RegistroStartup(Source):
    info = SourceInfo(
        id="registro_startup",
        title="Startup e PMI innovative, incubatori certificati (Registro delle imprese, sezioni speciali)",
        publisher="InfoCamere per il Ministero delle Imprese e del Made in Italy",
        homepage=PAGE,
        license="Dati rappresentati citando la fonte startup.registroimprese.it; gli elenchi non sono ridistribuiti: "
        "italiaciv pubblica solo i conteggi per comune",
        description="Elenchi settimanali delle startup innovative, delle PMI innovative e degli incubatori certificati "
        "iscritti alle sezioni speciali del Registro delle imprese, scaricati a mano dal portale. Ogni impresa è "
        "contata nel comune della sede legale; si tengono solo i conteggi per comune, per sezione ATECO 2025 e per "
        "prevalenza femminile, giovanile e straniera, mai i nomi delle imprese.",
        used_for=["Imprese innovative (startup e PMI) ogni 10.000 abitanti, sulla mappa per comune (sotto i 5.000 abitanti il tasso della provincia); conteggi per "
                  "comune, città, regione e Italia; incubatori certificati per provincia e regione"],
    )

    def fetch(self, force=False):
        missing = [z for z, _, _ in LISTS.values() if not (self.raw_dir / z).exists()]
        if missing:
            raise FileNotFoundError(
                f"mancano {', '.join(missing)} in {self.raw_dir}. Il portale {PAGE} chiede di dimostrare di essere "
                "umani: gli elenchi settimanali (menu «Accesso ai dati», icona verde XLS/zip di startup, PMI e "
                f"incubatori) vanno scaricati a mano da un browser e salvati in {self.raw_dir} con questi nomi. "
                "Restano fuori da git: le condizioni d'uso vietano di ridistribuirli.")
        manifest = fetch.read_manifest(self.id)
        changed = False
        for zip_name, prefix, _ in LISTS.values():
            if zip_name in manifest and not force:
                continue
            data = (self.raw_dir / zip_name).read_bytes()
            date, _ = read_list(data, prefix)
            manifest[zip_name] = {"url": PAGE, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
                                  "retrieved": date, "note": "scaricato a mano dal portale (captcha)"}
            changed = True
            print(f"    registrato nel manifest: {zip_name} (elenco del {date})")
        if changed:
            atomic_write_text(fetch.manifest_path(self.id), json.dumps(manifest, indent=2, sort_keys=True))

    def process(self):
        if any(not (self.raw_dir / z).exists() for z, _, _ in LISTS.values()):
            self.fetch()  # raises with the instructions
        idx = Index()
        labels: dict[str, str] = {}
        lists, dates, tax_codes = {}, set(), {}
        for key, (zip_name, prefix, label) in LISTS.items():
            date, rows = read_list((self.raw_dir / zip_name).read_bytes(), prefix)
            dates.add(date)
            tax_codes[key] = {r["codice fiscale"] for r in rows}  # in memory only, for the overlaps below
            lists[key] = count_list(rows, idx, labels)
            cov = lists[key]["coverage"]
            print(f"    {label}, elenco del {date}: {cov['rows']}, abbinate {cov['matched']}; "
                  f"non abbinate: {cov['unmatched']}")
        if len(dates) != 1:
            raise ValueError(f"the three lists have different dates: {sorted(dates)}; download them the same week")
        date = dates.pop()
        overlap = {"startup_pmi": len(tax_codes["startup"] & tax_codes["pmi"]),
                   "incubatori_startup": len(tax_codes["incubatori"] & tax_codes["startup"]),
                   "incubatori_pmi": len(tax_codes["incubatori"] & tax_codes["pmi"])}
        if overlap["startup_pmi"]:
            raise ValueError(f"{overlap['startup_pmi']} businesses are both startup and SME: the sum would count "
                             "them twice")
        return {
            "vintage": f"startup.registroimprese.it (InfoCamere – MIMIT), elenchi del {date[8:]}/{date[5:7]}/{date[:4]}",
            "date": date,
            "lists": lists,
            "sections": dict(sorted(labels.items())),
            "overlap": overlap,
            "_files": [z for z, _, _ in LISTS.values()],
        }
