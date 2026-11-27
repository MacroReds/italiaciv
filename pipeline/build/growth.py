"""Population growth from ISTAT's resident population on 1 January, one consistent set of borders.

Helper module (no build()): used by cities.py and states.py through build/comuni.py.

growth = population(end) / population(BASELINE_YEAR) - 1, over growth_years = [BASELINE_YEAR, end], where `end` is
the latest 1 January in istat_popolazione (nation.json "year"). Both populations are summed over the same 2025
municipalities: earlier codes are brought onto the 2025 borders with istat_codici, so every area is compared like
for like (a merger between the two dates does not show up as growth).

growth is null (never a guess) when a population is missing or |growth| > MAX_GROWTH (a last sanity check: no Italian
province gained or lost a quarter of its residents in four years).
"""

from __future__ import annotations

MAX_GROWTH = 0.25
BASELINE_YEAR = 2021


def rate(latest: float | None, earlier: float | None) -> float | None:
    """latest / earlier - 1, rounded; None if either is missing or |rate| > MAX_GROWTH."""
    if not latest or not earlier:
        return None
    g = latest / earlier - 1
    return round(g, 4) if abs(g) <= MAX_GROWTH else None
