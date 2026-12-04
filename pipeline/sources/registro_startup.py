"""Innovative startups by municipality, from the weekly list of the Registro delle imprese (InfoCamere for the MIMIT).

Source: startup.registroimprese.it, "Elenco delle startup innovative" (``/isin/report?fileId=startup.zip``). The page
asks the browser to prove it is human, so the file is NOT downloaded by the pipeline: Marco downloads it by hand and
saves it as ``data/raw/registro_startup/startup.zip`` (same pattern as ade_omi). Inside: ``startup_DDMMYYYY.csv``
(the list date) and ``startup.xls`` (same rows). CSV: cp1252, separator ``|``, a header line, fields padded with
spaces, one row per startup, 27 fields (denominazione, codice fiscale, pv = province code, comune, ateco 2025,
sezione attività, prevalenza femminile/giovanile/straniera, ...). There is NO ISTAT municipal code.

Terms. The API terms of the same service (CondUso_v2.pdf, art. 3.2) forbid redistributing the information; art. 3.3
lets a site *represent* the data citing startup.registroimprese.it. So this module keeps ONLY COUNTS: the interim and
everything built from it never contain a company name, tax code, website or any row of the list. The raw file stays
in data/raw (git-ignored) and is never published.

Matching a row to a 2025 municipality: province code (``pv``) + normalized name, where a name is indexed whole and by
each part of a bilingual ISTAT name ("Bolzano/Bozen", "Savogna d'Isonzo-Sovodnje ob Soči"), plus a few aliases. If
that fails: the name alone if it is unique in the row's region (San Teodoro is listed under NU, now in Gallura), then
in Italy. Rows that still do not match (seats abroad written in the comune field) are counted in ``coverage``.

Interim: data/interim/registro_startup.json

    {
      "date": "2026-11-30",                       # date of the list (from the CSV file name)
      "comuni": {"015146": {"total": int, "sections": {"K": int, ...}, "female": int, "young": int,
                            "foreign": int}, ...},   # only municipalities with at least one startup
      "sections": {"K": "TELECOMUNICAZIONI, ...", ...},   # ATECO 2025 section letter → label in the file
      "italia": {"total": int, ...},
      "coverage": {"rows": int, "matched": int, "unmatched": {"<pv> <comune>": n, ...}}
    }

``female`` / ``young`` / ``foreign``: startups whose declared prevalence (female, under-35, foreign) is "Maggioritaria",
"Forte" or "Esclusiva". Sections are ATECO **2025** (ICT is K, not J as in ATECO 2007).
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
ZIP_NAME = "startup.zip"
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


def read_list(zf_bytes: bytes) -> tuple[str, list[dict]]:
    """startup.zip → (ISO date of the list, rows as {header: stripped value})."""
    with zipfile.ZipFile(io.BytesIO(zf_bytes)) as z:
        names = [n for n in z.namelist() if re.fullmatch(r"startup_\d{8}\.csv", n.rsplit("/", 1)[-1])]
        if len(names) != 1:
            raise ValueError(f"expected one startup_DDMMYYYY.csv in the zip, found {z.namelist()}")
        text = z.read(names[0]).decode("cp1252")
    d = re.search(r"(\d{2})(\d{2})(\d{4})", names[0].rsplit("/", 1)[-1])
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
    sec = row["sezione attività"][:1]
    if sec:
        acc["sections"][sec] += 1
    for key, col in (("female", "prevalenza femminile"), ("young", "prevalenza giovanile"),
                     ("foreign", "prevalenza straniera")):
        if row[col].lower() in PREVALENCE:
            acc[key] += 1


class RegistroStartup(Source):
    info = SourceInfo(
        id="registro_startup",
        title="Startup innovative (Registro delle imprese, sezione speciale)",
        publisher="InfoCamere per il Ministero delle Imprese e del Made in Italy",
        homepage=PAGE,
        license="Dati rappresentati citando la fonte startup.registroimprese.it; l'elenco non è ridistribuito: "
        "italiaciv pubblica solo i conteggi per comune",
        description="Elenco settimanale delle startup innovative iscritte alla sezione speciale del Registro delle "
        "imprese (art. 25 DL 179/2012), scaricato a mano dal portale. Ogni startup è contata nel comune della sede "
        "legale; si tengono solo i conteggi per comune, per sezione ATECO 2025 e per prevalenza femminile, "
        "giovanile e straniera, mai i nomi delle imprese.",
        used_for=["Startup innovative ogni 10.000 abitanti, per comune, città, regione e Italia"],
    )

    def fetch(self, force=False):
        path = self.raw_dir / ZIP_NAME
        if not path.exists():
            raise FileNotFoundError(
                f"{path} manca. Il portale {PAGE} chiede di dimostrare di essere umani: l'elenco delle startup "
                f"innovative (icona CSV, startup.zip) va scaricato a mano da un browser e salvato come {path}. "
                "Resta fuori da git: le condizioni d'uso vietano di ridistribuirlo.")
        manifest = fetch.read_manifest(self.id)
        if ZIP_NAME in manifest and not force:
            return
        data = path.read_bytes()
        date, _ = read_list(data)
        manifest[ZIP_NAME] = {"url": PAGE, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
                              "retrieved": date, "note": "scaricato a mano dal portale (captcha)"}
        atomic_write_text(fetch.manifest_path(self.id), json.dumps(manifest, indent=2, sort_keys=True))
        print(f"    registrato nel manifest: {ZIP_NAME} (elenco del {date})")

    def process(self):
        path = self.raw_dir / ZIP_NAME
        if not path.exists():
            self.fetch()  # raises with the instructions
        date, rows = read_list(path.read_bytes())
        idx = Index()
        comuni: dict[str, dict] = defaultdict(empty)
        italia = empty()
        labels: dict[str, str] = {}
        unmatched: Counter = Counter()
        for r in rows:
            add(italia, r)
            sec = r["sezione attività"]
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
            raise ValueError(f"only {matched}/{len(rows)} startups matched a municipality: {unmatched.most_common(20)}")

        def plain(a: dict) -> dict:
            return {**a, "sections": dict(sorted(a["sections"].items()))}

        print(f"    elenco del {date}: {len(rows)} startup, {matched} abbinate a {len(comuni)} comuni; "
              f"non abbinate: {dict(unmatched)}")
        return {
            "vintage": f"startup.registroimprese.it (InfoCamere – MIMIT), elenco del {date[8:]}/{date[5:7]}/{date[:4]}",
            "date": date,
            "comuni": {g: plain(comuni[g]) for g in sorted(comuni)},
            "sections": dict(sorted(labels.items())),
            "italia": plain(italia),
            "coverage": {"rows": len(rows), "matched": matched, "unmatched": dict(sorted(unmatched.items()))},
            "_files": [ZIP_NAME],
        }
