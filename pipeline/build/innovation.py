"""Innovative businesses (registro_startup), shared by the lenses, counties and cities builders. Not a builder itself.

"Imprese innovative" = innovative startups + innovative SMEs (the two sections of the register exclude each other;
registro_startup checks it). Certified incubators are counted apart. Only counts: never a company.

The rate per 10,000 residents is noisy where few people live (one business in a village of 300 outranks Milan), so:
- for a MUNICIPALITY the rate is given only from ``RATE_MIN_POP`` residents up (null below), the count always;
- on the MAP a municipality has its own rate from there up, its PROVINCE's below (``comune_or_province``).
"""

from __future__ import annotations

import functools

from ..core.store import load_interim, load_interim_payload

RATE_MIN_POP = 5_000  # decided by Reds (28/12/2026); one threshold for every measure of the innovation chain

# ATECO 2025 sections, short names (the files' own labels are cut at 64 characters)
SECTIONS = {
    "K": "Informatica e telecomunicazioni", "N": "Ricerca e professioni", "C": "Manifattura",
    "J": "Editoria e media", "G": "Commercio", "O": "Servizi alle imprese", "Q": "Istruzione", "F": "Costruzioni",
    "A": "Agricoltura", "R": "Sanità e assistenza", "S": "Arte, sport e svago", "D": "Energia",
    "I": "Alloggio e ristorazione", "H": "Trasporti e logistica", "E": "Acqua e rifiuti", "L": "Finanza e assicurazioni",
    "M": "Immobiliare", "P": "Pubblica amministrazione", "T": "Altri servizi",
}

# The startups' specialisation badge, the districts' mechanism on a small scale: a section qualifies when it holds at
# least MIN_N of the area's startups, at least MIN_SHARE of them and LQ ≥ MIN_LQ, where LQ = the section's share of
# the area's startups ÷ its share of Italy's startups. Startups only, compared with startups (one list, one ATECO
# edition). The strongest = most startups above the national norm (n − n ÷ LQ), as for the districts.
SPECIALTY = {"min_n": 10, "min_share": 0.05, "min_lq": 1.5}
SPECIALTY["text"] = (
    "Un settore dà il distintivo a una provincia o regione quando vi conta almeno 10 startup, almeno il 5% di "
    "quelle dell'area e una quota almeno 1,5 volte quella italiana. Si confrontano solo startup con startup. Se più settori "
    "superano la soglia vince quello con più startup sopra la media italiana.")


@functools.cache
def _payload() -> dict:
    return load_interim_payload("registro_startup")


def date() -> str:
    return _payload()["data"]["date"]


def italian_date() -> str:
    y, m, d = date().split("-")
    return f"{d}/{m}/{y}"


def vintage() -> str:
    return _payload()["vintage"]


@functools.cache
def per_comune() -> dict[str, dict]:
    """PRO_COM_T → {"startup", "pmi", "incubatori", "innov" (= startup + pmi), "sections" (startup + pmi),
    "startup_sections" (startups alone), "female", "young" (startup + pmi mostly owned by women / under-35s: "Forte", "Esclusiva" or "Maggioritaria")}."""
    lists = _payload()["data"]["lists"]
    out: dict[str, dict] = {}
    for key in ("startup", "pmi", "incubatori"):
        for g, c in lists[key]["comuni"].items():
            row = out.setdefault(g, {"startup": 0, "pmi": 0, "incubatori": 0, "innov": 0, "female": 0, "young": 0,
                                     "sections": {}, "startup_sections": {}})
            row[key] = c["total"]
            if key != "incubatori":
                row["innov"] += c["total"]
                row["female"] += c.get("female", 0)
                row["young"] += c.get("young", 0)
                for s, v in c["sections"].items():
                    row["sections"][s] = row["sections"].get(s, 0) + v
            if key == "startup":
                row["startup_sections"] = dict(c["sections"])
    return out


def count(g: str, key: str = "innov") -> int:
    """Businesses of one list in a municipality: 0 when absent (every municipality is covered by the lists)."""
    return per_comune().get(g, {}).get(key, 0)


def rate(n: int, pop: float | None) -> float | None:
    return round(1e4 * n / pop, 2) if pop else None


def comune_rate(g: str, pop: float | None) -> float | None:
    """Rate of a municipality, only from RATE_MIN_POP residents up."""
    return rate(count(g), pop) if pop and pop >= RATE_MIN_POP else None


def comune_or_province(own: float | None, province: float | None, pop: float | None) -> float | None:
    """What the map paints for a municipality: its own value from RATE_MIN_POP residents up, else its province's."""
    return own if pop and pop >= RATE_MIN_POP else province


def _sum_sections(members, field: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for g in members:
        for s, v in per_comune().get(g, {}).get(field, {}).items():
            out[s] = out.get(s, 0) + v
    return out


@functools.cache
def _national_startup_sections() -> dict[str, int]:
    return _sum_sections(per_comune(), "startup_sections")


def specialty(sections: dict[str, int]) -> dict | None:
    """The startups' badge for an area from its startups per section: {section, n, share, nat_share, lq} or None."""
    nat = _national_startup_sections()
    tot, ntot = sum(sections.values()), sum(nat.values())
    best, best_excess = None, 0.0
    for s, n in sorted(sections.items()):  # ties go to the first letter
        if not tot or not nat.get(s) or n < SPECIALTY["min_n"] or n / tot < SPECIALTY["min_share"]:
            continue
        lq = (n / tot) / (nat[s] / ntot)
        if lq < SPECIALTY["min_lq"]:
            continue
        excess = n - n / lq
        if excess > best_excess:
            best, best_excess = {"section": s, "n": n, "share": round(n / tot, 4),
                                 "nat_share": round(nat[s] / ntot, 4), "lq": round(lq, 2)}, excess
    return best


def totals(members: list[str], pop: float | None) -> dict:
    """Counts and rate for a set of municipalities (a province, a region, Italy)."""
    sec = _sum_sections(members, "sections")
    ssec = _sum_sections(members, "startup_sections")
    t = {k: sum(count(g, k) for g in members) for k in ("startup", "pmi", "incubatori", "innov", "female", "young")}
    return {
        "innov": t["innov"], "innov_per10k": rate(t["innov"], pop),
        "startups": t["startup"], "pmi": t["pmi"], "incubators": t["incubatori"],
        # startups + SMEs whose owners are mostly women / under 35 (counts; the share is computed where it is shown)
        "innov_female": t["female"], "innov_young": t["young"],
        "innov_sections": dict(sorted(sec.items(), key=lambda kv: (-kv[1], kv[0]))),
        # startups alone per section, and their specialisation badge (SPECIALTY)
        "startup_sections": dict(sorted(ssec.items(), key=lambda kv: (-kv[1], kv[0]))),
        "startup_specialty": specialty(ssec),
    }


def province_rate(info: dict, population, codes: list[str]) -> dict[str, float | None]:
    """PRO_COM_T → innovative businesses per 10,000 residents of the comune's PROVINCE (what the map paints)."""
    n: dict[str, int] = {}
    p: dict[str, float] = {}
    for g in codes:
        prov = info[g]["province"]
        n[prov] = n.get(prov, 0) + count(g)
        p[prov] = p.get(prov, 0) + (population.get(g) or 0)
    return {g: rate(n[info[g]["province"]], p[info[g]["province"]]) for g in codes}
