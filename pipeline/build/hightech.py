"""Employees in high-technology sectors (istat_asia), shared by the lenses, counties, cities and states builders.
Not a builder itself.

The sectors are Eurostat's "high-tech" ones at two digits of NACE Rev. 2 (= Ateco 2007): high-technology manufacturing
(21 pharmaceuticals, 26 computers, electronics and optics) and high-tech knowledge-intensive services (59 film, video
and music, 60 broadcasting, 61 telecommunications, 62 software, 63 information services, 72 research and development).
https://ec.europa.eu/eurostat/cache/metadata/Annexes/htec_esms_an_3.pdf

ASIA counts businesses where the local unit is. It leaves out public administration, so public universities and
research bodies (CNR) are not in division 72. A division with no row for a municipality is a zero, not a hidden value:
build/comuni.py and build/districts.py check on every build that the parts add up to the total.
"""

from __future__ import annotations

import functools

from ..core.store import load_interim

DIVISIONS = ("21", "26", "59", "60", "61", "62", "63", "72")


@functools.cache
def _counties() -> dict[str, dict]:
    return load_interim("istat_asia")["counties"]


def totals(members: list[str]) -> dict:
    """{hightech_n, asia_n, hightech} of a set of municipalities: the share is a ratio of sums, null with no employees."""
    high = total = 0.0
    for g in sorted(members):  # a fixed order: float sums must not change from one build to the next
        a = _counties()[g]["addetti"]
        if a.get("0010") is None:
            raise ValueError(f"istat_asia: no total for {g}")
        total += a["0010"]
        high += sum(a.get(d) or 0.0 for d in DIVISIONS)
    return {"hightech_n": round(high, 2), "asia_n": round(total, 2), "hightech": round(high / total, 4) if total else None}
