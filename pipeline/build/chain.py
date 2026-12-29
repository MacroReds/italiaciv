"""The innovation chain (specs/001-lente-innovazione): measures side by side, never one index. Not a builder itself.

One entry per measure, in the order of the chain: its lens, its source and the short citation shown wherever the
measure is (map legend, panels). lenses.py builds the lenses, cities.py publishes the list in nation.json.
"""

from __future__ import annotations

from ..core.store import load_interim
from . import horizon, innovation


def measures() -> list[dict]:
    return [
        {"lens": "hightech", "short": "Alta tecnologia", "source": "istat_asia",
         "cite": f"ISTAT, ASIA {load_interim('istat_asia')['year']} · CC BY 4.0"},
        {"lens": "startups", "short": "Imprese innovative", "source": "registro_startup",
         "cite": f"startup.registroimprese.it, {innovation.italian_date()} · uso con citazione della fonte"},
        {"lens": "horizon", "short": "Fondi europei", "source": "cordis_horizon",
         "cite": f"© Unione europea, CORDIS, {horizon.italian_date()} · riuso con citazione (2011/833/UE)"},
    ]
