"""Bridge from old municipal codes (1 Jan 2020 and 1 Jan 2021) to the 1 Jan 2025 codes, derived from ISTAT's
official generalised boundaries of each year.

Data published with the codes of an earlier year (census 2021, the 2020 public-institutions register, the
2021-2024 population series) is brought onto the 2025 municipalities with this table. No hand-written numbers:
everything comes from the geometries.

Method. For every old code that no longer exists in 2025, a fine grid of points is laid inside its old polygon and
located in the 2025 municipalities. If 75% or more of the located points land in ONE 2025 municipality, the old
municipality moved whole into it (quota 1). Otherwise it was split: the 2025 municipalities touched are listed with
a null quota (never estimated); the share of points is kept only as an informative "area_share". The opposite
direction is checked too: a NEW 2025 code (absent in the old year) that takes points from an old code that still
exists (e.g. Misiliscemi out of Trapani) turns that old code into a split as well.

Types in the table: "merged" (whole into a municipality that also receives other codes, or that kept its own code),
"recoded" (1 -> 1 change of code), "split" (null quota), "unmapped" (no point located: should not happen).
Codes that exist in both years are "unchanged": they are left out of the table and ABSENCE MEANS IDENTITY.
"""

from __future__ import annotations

import math
import zipfile
from collections import Counter, defaultdict

from ..core.geo import Shape, ShapeIndex
from ..core.shapefile import read_dbf, read_polygons
from ..core.source import Source, SourceInfo

BASE = "https://www.istat.it/storage/cartografia/confini_amministrativi/generalizzati"
# ISTAT's URL scheme changed: the 2020 and 2021 archives sit directly under /generalizzati/, 2025 has its year folder.
REF_YEAR = 2025
OLD_YEARS = [2020, 2021]
EXPECTED_COUNTS = {2020: 7904, 2021: 7903, 2025: 7896}
# The generalised outlines of different years do not coincide: municipalities that did not change at all have only
# 79-100% of their sample points inside their own 2025 polygon (5th percentile 95%, 0.1th percentile 86%, measured
# on the 7,887 unchanged codes of 2020). The thresholds sit above that noise: a real split is far from them.
WHOLE = 0.75  # share of located points in one 2025 municipality for the move to count as "whole"
MIN_SHARE = 0.10  # a municipality touched by a split below this share is generalisation noise: left out
GIVES_MIN = 0.25  # a NEW 2025 code taking at least this share of its area from a surviving old code splits it
MIN_POINTS = 300
CELL = 20000.0  # ShapeIndex cell, metres (UTM)


def file_name(year: int) -> str:
    return f"Limiti0101{year}_g.zip"


def url(year: int) -> str:
    sub = f"{year}/" if year == REF_YEAR else ""
    return f"{BASE}/{sub}Limiti0101{year}_g.zip"


def read_zip(path) -> tuple[list[str], list[Shape], list[str]]:
    """(codes PRO_COM_T, shapes in UTM metres, names) of the municipalities in an ISTAT boundaries archive."""
    with zipfile.ZipFile(path) as z:
        def member(ext: str) -> str:
            found = [n for n in z.namelist()
                     if n.endswith(f"_WGS84.{ext}") and n.rsplit("/", 1)[-1].startswith("Com")]
            if len(found) != 1:
                raise ValueError(f"{path}: expected one municipal .{ext}, found {found}")
            return found[0]
        _, rows = read_dbf(z.read(member("dbf")))
        geos = list(read_polygons(z.read(member("shp"))))
    if len(rows) != len(geos):
        raise ValueError(f"{path}: {len(rows)} records but {len(geos)} shapes")
    codes = [r["PRO_COM_T"].zfill(6) for r in rows]
    if len(set(codes)) != len(codes):
        raise ValueError(f"{path}: duplicate PRO_COM_T")
    return codes, [Shape(g) for g in geos], [r["COMUNE"] for r in rows]


def sample_points(shape: Shape, n_min: int = MIN_POINTS) -> list[tuple[float, float]]:
    """Regular grid of points inside the shape, refined until there are at least `n_min` of them."""
    x0, y0, x1, y1 = shape.bbox
    step = math.sqrt(max((x1 - x0) * (y1 - y0), 1.0) / (5 * n_min))
    for _ in range(12):
        pts = []
        y = y0 + step / 2
        while y < y1:
            x = x0 + step / 2
            while x < x1:
                if shape.contains(x, y):
                    pts.append((x, y))
                x += step
            y += step
        if len(pts) >= n_min:
            return pts
        step *= 0.7
    return pts


def locate_shares(shape: Shape, index: ShapeIndex, codes: list[str]) -> dict[str, float]:
    """Share of the located sample points of `shape` falling in each municipality of `index` (outside → ignored)."""
    hits = Counter()
    for x, y in sample_points(shape):
        k = index.locate(x, y)
        if k >= 0:
            hits[codes[k]] += 1
    total = sum(hits.values())
    return {c: n / total for c, n in hits.items()} if total else {}


def build_table(old: tuple[list[str], list[Shape], list[str]], new: tuple[list[str], list[Shape], list[str]]) -> dict:
    """Transitions old → new for one old year (see the module docstring), plus a summary."""
    ocodes, oshapes, onames = old
    ncodes, nshapes, nnames = new
    oset, nset = set(ocodes), set(ncodes)
    nindex = ShapeIndex(nshapes, CELL)
    oindex = ShapeIndex(oshapes, CELL)
    trans: dict[str, dict] = {}

    for code, shape, name in zip(ocodes, oshapes, onames):
        if code in nset:
            continue
        shares = locate_shares(shape, nindex, ncodes)
        if not shares:
            trans[code] = {"to": [], "type": "unmapped", "area_share": {}, "name": name}
            continue
        top, top_share = max(shares.items(), key=lambda kv: kv[1])
        if top_share >= WHOLE:
            trans[code] = {"to": [[top, 1]], "type": "whole", "area_share": {top: round(top_share, 4)}, "name": name}
        else:
            touched = {c: s for c, s in shares.items() if s >= MIN_SHARE}
            trans[code] = {"to": [[c, None] for c in sorted(touched)], "type": "split", "name": name,
                           "area_share": {c: round(s, 4) for c, s in sorted(touched.items())}}

    # opposite direction: new codes taking territory from an old code that still exists
    for code, shape, name in zip(ncodes, nshapes, nnames):
        if code in oset:
            continue
        for oc, s in locate_shares(shape, oindex, ocodes).items():
            if oc in nset and s >= GIVES_MIN:
                ent = trans.setdefault(oc, {"to": [[oc, None]], "type": "split", "area_share": {},
                                            "name": onames[ocodes.index(oc)]})
                if all(t[0] != code for t in ent["to"]):
                    ent["to"].append([code, None])
                ent.setdefault("gives", {})[code] = round(s, 4)

    # classify the whole moves: "recoded" when the target is a new code fed by exactly one old code
    feeders = Counter(t["to"][0][0] for t in trans.values() if t["type"] == "whole")
    for t in trans.values():
        if t["type"] == "whole":
            target = t["to"][0][0]
            t["type"] = "recoded" if (target not in oset and feeders[target] == 1) else "merged"

    reached = {c for t in trans.values() for c, _ in t["to"]}
    no_origin = sorted(c for c in ncodes if c not in oset and c not in reached)
    counts = Counter(t["type"] for t in trans.values())
    summary = {
        "old_codes": len(ocodes),
        "new_codes_2025": len(ncodes),
        "unchanged": len(oset & nset) - sum(1 for c, t in trans.items() if c in nset),
        "merged": counts["merged"], "recoded": counts["recoded"], "split": counts["split"],
        "unmapped": counts["unmapped"],
        "old_codes_gone": len(oset - nset),
        "new_codes_not_in_old_year": len(nset - oset),
        "new_codes_without_origin": no_origin,
        "mapped_whole": len(oset & nset) - sum(1 for c, t in trans.items() if c in nset) + counts["merged"]
                        + counts["recoded"],
    }
    return {"transitions": dict(sorted(trans.items())), "summary": summary}


def split_groups(year_table: dict) -> list[tuple[list[str], list[str]]]:
    """Groups (old codes, 2025 codes) whose values can only be summed together: the connected components of the
    split transitions, plus the old codes that moved whole into a 2025 code of the group. A builder working by
    province can add up a group when all its 2025 codes lie in the same province."""
    parent: dict[str, str] = {}

    def find(a: str) -> str:
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: str, b: str) -> None:
        parent[find(a)] = find(b)

    for old_code, t in year_table.items():
        if t["type"] == "split":
            for new_code, _ in t["to"]:
                union("o" + old_code, "n" + new_code)
    for old_code, t in year_table.items():  # whole moves feeding a split-touched 2025 code
        if t["type"] != "split" and t["to"] and "n" + t["to"][0][0] in parent:
            union("o" + old_code, "n" + t["to"][0][0])
    comps: dict[str, tuple[set, set]] = defaultdict(lambda: (set(), set()))
    for key in list(parent):
        comps[find(key)][0 if key[0] == "o" else 1].add(key[1:])
    return sorted((sorted(o), sorted(n)) for o, n in comps.values())


def remap(values: dict[str, float | None], year_table: dict, codes_2025=None):
    """Bring values keyed by old municipal code onto 2025 codes.

    Returns (dict_2025, unmatched, partial):
    * dict_2025 – the sum of the old codes that moved into each 2025 code; null if any of them is null;
      codes absent from `year_table` are unchanged (identity). The 2025 codes touched by a split are null.
    * unmatched – old codes that cannot be placed (type "unmapped", or not in `codes_2025` when given).
    * partial – old codes involved in a split (their value cannot be divided; see split_groups).
    """
    out: dict[str, float | None] = {}
    unmatched: list[str] = []
    partial: list[str] = []
    split_new: set[str] = set()
    valid = set(codes_2025) if codes_2025 is not None else None
    for code, v in values.items():
        t = year_table.get(code)
        if t is None:
            targets = [code]
        elif t["type"] == "unmapped":
            unmatched.append(code)
            continue
        elif t["type"] == "split":
            partial.append(code)
            split_new.update(c for c, _ in t["to"])
            continue
        else:
            targets = [t["to"][0][0]]
        new = targets[0]
        if valid is not None and new not in valid:
            unmatched.append(code)
            continue
        if new in out and (out[new] is None or v is None):
            out[new] = None
        elif new in out:
            out[new] = out[new] + v
        else:
            out[new] = v
    for c in split_new:
        out[c] = None
    return out, sorted(unmatched), sorted(partial)


class IstatCodici(Source):
    info = SourceInfo(
        id="istat_codici",
        title="Raccordo dei codici comunali 2020 e 2021 con i codici al 1° gennaio 2025",
        publisher="ISTAT, Istituto nazionale di statistica",
        homepage="https://www.istat.it/notizia/confini-delle-unita-amministrative-a-fini-statistici-al-1-gennaio-2018-2/",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat; tabella di passaggio ricavata dalle geometrie",
        description="Confini comunali generalizzati al 1° gennaio 2020, 2021 e 2025, confrontati per ricavare, per "
        "ogni codice PRO_COM_T sparito, in quale comune del 2025 è confluito (quota 1) o, per scorpori e variazioni "
        "parziali, quali comuni tocca (quota nulla, mai stimata). Serve a riportare ai codici 2025 i dati "
        "pubblicati con codici di anni passati.",
        used_for=["Riporto dei dati del censimento 2021, del registro 2020 e delle serie di popolazione ai "
                  "codici comunali 2025"],
    )

    def fetch(self, force=False):
        for y in OLD_YEARS + [REF_YEAR]:
            self.download(url(y), file_name(y), force=force, expect_binary=True)

    def process(self):
        new = read_zip(self.raw_dir / file_name(REF_YEAR))
        tables, summary = {}, {}
        for y in OLD_YEARS:
            old = read_zip(self.raw_dir / file_name(y))
            res = build_table(old, new)
            tables[str(y)] = res["transitions"]
            summary[str(y)] = res["summary"]
        counts = {y: s["old_codes"] for y, s in summary.items()}
        counts["2025"] = len(new[0])
        for y, n in counts.items():
            if n != EXPECTED_COUNTS[int(y)]:
                raise ValueError(f"municipalities in {y}: expected {EXPECTED_COUNTS[int(y)]}, got {n}")
        return {
            "vintage": "ISTAT, confini generalizzati al 1° gennaio 2020, 2021 e 2025",
            "_files": [file_name(y) for y in OLD_YEARS + [REF_YEAR]],
            "date": "2025-01-01",
            "years": OLD_YEARS,
            "note": "Codes of an old year absent from its table are unchanged (identity). Quota null = split, "
                    "never estimated; area_share is informative only.",
            "transitions": tables,
            "summary": summary,
        }
