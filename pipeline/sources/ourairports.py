"""Coordinates of Italian airports from OurAirports (public domain), keyed by IATA code."""

from __future__ import annotations

import csv

from ..core.source import Source, SourceInfo

URL = "https://davidmegginson.github.io/ourairports-data/airports.csv"
FILE = "airports.csv"
KEEP_TYPES = ("large_airport", "medium_airport", "small_airport")
_RANK = {t: i for i, t in enumerate(KEEP_TYPES)}


def parse(text_rows) -> dict:
    """Italian, non-closed airports of the three fixed-wing types that have an IATA code → by IATA.

    A code used by two records keeps the one with scheduled service, then the larger type; the others
    are listed in `duplicates` so nothing is dropped silently."""
    best: dict[str, dict] = {}
    dups: list[dict] = []
    for r in text_rows:
        iata = (r.get("iata_code") or "").strip().upper()
        if r.get("iso_country") != "IT" or r.get("type") not in KEEP_TYPES or not iata:
            continue
        rec = {"iata": iata, "icao": (r.get("icao_code") or r.get("gps_code") or "").strip() or None,
               "name": r["name"], "municipality": r.get("municipality") or None, "type": r["type"],
               "scheduled_service": r.get("scheduled_service") == "yes",
               "lat": round(float(r["latitude_deg"]), 5), "lon": round(float(r["longitude_deg"]), 5)}
        old = best.get(iata)
        if old is None:
            best[iata] = rec
            continue
        keep, drop = sorted((old, rec), key=lambda x: (not x["scheduled_service"], _RANK[x["type"]]))
        best[iata] = keep
        dups.append({"iata": iata, "kept": keep["name"], "dropped": drop["name"]})
    return {"airports": dict(sorted(best.items())), "duplicates": dups}


def match_airports(traffic: list[dict], coords: dict[str, dict]) -> tuple[list[dict], list[str]]:
    """Join traffic records (key `iata`) with coordinates by IATA code only. Returns (records with
    lat/lon, null when unmatched; codes without coordinates)."""
    out, missing = [], []
    for a in traffic:
        c = coords.get(a["iata"])
        if c is None:
            missing.append(a["iata"])
        out.append({**a, "icao": c["icao"] if c else None, "lat": c["lat"] if c else None,
                    "lon": c["lon"] if c else None})
    return out, missing


class OurAirports(Source):
    info = SourceInfo(
        id="ourairports",
        title="OurAirports: elenco aeroporti con coordinate",
        publisher="OurAirports (David Megginson e collaboratori)",
        homepage="https://ourairports.com/data/",
        license="Pubblico dominio: Unlicense nel repository dei dati (github.com/davidmegginson/ourairports-data, "
        "file LICENSE); ourairports.com/data/ dichiara i dati di pubblico dominio, senza garanzie",
        description="Posizione (WGS84) degli aeroporti italiani con codice IATA. Serve solo per piazzare sulla mappa "
        "gli aeroporti di cui ISTAT dà il traffico; l'unione è per codice IATA, mai per nome. Le coordinate sono "
        "inserite dai volontari: precisione di qualche decina di metri, sufficiente per un esagono.",
        used_for=["Posizione degli aeroporti sulla mappa"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force)

    def process(self):
        with open(self.raw_dir / FILE, encoding="utf-8", newline="") as f:
            out = parse(csv.DictReader(f))
        print(f"    {len(out['airports'])} Italian airports with an IATA code, {len(out['duplicates'])} duplicate codes")
        return {"vintage": "OurAirports, dump giornaliero", "_files": [FILE], **out}
