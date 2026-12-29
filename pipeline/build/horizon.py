"""EU research funds (cordis_horizon): totals shared by the lenses, counties, cities and states builders, and
web/data/horizon.json, the detail by programme and kind of body that a municipality's panel loads when it opens.

Money in euros, Horizon 2020 + Horizon Europe together, by seat of the body that receives it. The files cover all of
Italy, so a municipality that is not in them is a 0, except for the few rows that match none (LIMITI.md). Money whose city matches no municipality is in Italy's total
and in no area: Italy is a little more than the sum of its regions (``coverage``).
"""

from __future__ import annotations

import functools
import math

from ..core.store import load_interim, load_interim_payload, write_web

REQUIRES = ["cordis_horizon"]
PRODUCES = ["horizon.json"]

PROGRAMMES = ("h2020", "he")
KINDS = ("public", "company", "sme", "other")


@functools.cache
def _data() -> dict:
    return load_interim("cordis_horizon")


def italian_date() -> str:
    y, m, d = _data()["date"].split("-")
    return f"{d}/{m}/{y}"


def share_text() -> str:
    """The share of the euros placed in a municipality, as shown to people: "98,9%"."""
    return f"{100 * _data()['coverage']['eur_share']:.1f}%".replace(".", ",")


def _sum(parts: list[dict], pop: float | None) -> dict:
    split = {p: {k: [sum(x[p][k][0] for x in parts), math.fsum(x[p][k][1] for x in parts)] for k in KINDS}
             for p in PROGRAMMES}
    cells = [c for prog in split.values() for c in prog.values()]
    eur = math.fsum(c[1] for c in cells)
    return {"horizon_n": sum(c[0] for c in cells), "horizon_eur": round(eur),
            "horizon_pc": round(eur / pop, 2) if pop else None,
            "horizon_split": {p: {k: [n, round(e)] for k, (n, e) in prog.items()} for p, prog in split.items()}}


def totals(members: list[str], pop: float | None) -> dict:
    """{horizon_n, horizon_eur, horizon_pc, horizon_split} of a set of municipalities."""
    comuni = _data()["comuni"]
    return _sum([comuni[g] for g in members if g in comuni], pop)


def italy(pop: float | None) -> dict:
    """The same for Italy, with the money that matches no municipality."""
    return _sum([_data()["italia"]], pop)


def note() -> dict:
    """nation.json ``horizon_note``."""
    c = _data()["coverage"]
    return {
        "vintage": load_interim_payload("cordis_horizon")["vintage"],
        "coverage": {k: c[k] for k in ("eur_share", "rows_share", "unmatched_eur")},
        "text": "Contributo UE netto a organizzazioni italiane in Horizon 2020 e Horizon Europe, contato dove ha sede "
                f"chi lo riceve. Collocato in un comune il {share_text()} dei fondi: il resto è nel totale Italia, non "
                "nelle regioni. Solo somme e conteggi, mai i nomi delle organizzazioni.",
    }


def build() -> None:
    # a municipality with only unfunded partners has nothing to show
    comuni = {g: t["horizon_split"] for g, d in _data()["comuni"].items()
              if (t := _sum([d], None))["horizon_n"] or t["horizon_eur"]}
    write_web("horizon.json", {"vintage": note()["vintage"], "comuni": comuni})
    print(f"    {len(comuni)} comuni con almeno una partecipazione")
