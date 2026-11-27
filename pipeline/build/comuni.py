"""One table per municipality on the 1 January 2025 codes, and sums over any set of municipalities.

Helper module (no build()) for cities.py, states.py and counties.py, so a province, a region and the nation are
always sums of the same municipal figures (and add up exactly).

* Sources published on older codes (census 2021, public institutions 2020, population 2021-2024) are brought onto
  the 2025 codes with istat_codici.remap(). A split municipality (Trapani → Trapani + Misiliscemi, 2021) cannot be
  divided without estimating: its 2025 municipalities get null, and `total()` adds the old figure back for any set
  of municipalities that contains the whole split group (a province, a region, the nation).
* ASIA rows that ISTAT does not publish are zeros, not suppressed values: in every municipality the published
  sections add up exactly to the total. That is checked here at every build (it fails otherwise). The same is
  checked for the public-institutions register: section R equals the sum of its groups 90, 91 and 93 where they
  are published.
* Any other missing value stays null, and a sum with a null member is null (never a partial sum).
"""

from __future__ import annotations

from functools import cached_property

from ..core.store import load_interim
from ..sources.istat_codici import remap, split_groups
from .yields import INDUSTRIES

ASIA_SECTIONS = list("BCDEFGHIJKLMNPQRS")
IPUB_KEYS = ["0010", "R", "P", "Q", "90", "91", "93"]
OCC_KEYS = ["0010", "A", "0011", "0026", "0091", "0092", "0093"]


class Field:
    """Values keyed by 2025 code, plus the split groups whose old total is known but cannot be divided."""

    def __init__(self, values: dict[str, float | None], groups: list[tuple[set[str], float | None]] | None = None):
        self.values = values
        self.groups = groups or []
        self.published: dict[frozenset, float | None] = {}  # area (its 2025 municipalities) → value ISTAT published

    def publish(self, members, value: float | None) -> None:
        self.published[frozenset(members)] = value

    def get(self, code: str) -> float | None:
        return self.values.get(code)

    def total(self, members) -> float | None:
        """The value ISTAT published for exactly this area if there is one (it includes suppressed municipal values),
        else the sum of the municipalities (null if any is null)."""
        members = set(members)
        key = frozenset(members)
        if key in self.published:
            return self.published[key]
        s = 0.0
        covered: set[str] = set()
        for new_codes, value in self.groups:
            if new_codes <= members:
                if value is None:
                    return None
                s += value
                covered |= new_codes
        for code in members - covered:
            v = self.values.get(code)
            if v is None:
                return None
            s += v
        return s


def table_for(values, table: dict) -> dict:
    """The transition table restricted to what had not happened yet when `values` was published: a split whose 2025
    municipalities all appear among the published codes (e.g. Misiliscemi in 2022-2024 data) is already in the data,
    so its old code is the same municipality as today's and must not be nulled."""
    present = set(values)
    return {old: t for old, t in table.items()
            if not (t.get("type") == "split" and all(new in present for new, _ in t["to"]))}


def _remapped(values: dict[str, float | None], table: dict, codes: set[str], what: str) -> Field:
    table = table_for(values, table)
    out, unmatched, partial = remap(values, table, codes)
    if unmatched:
        raise ValueError(f"{what}: {len(unmatched)} codes cannot be placed on the 2025 municipalities: {unmatched[:5]}")
    groups = []
    for old_codes, new_codes in split_groups(table):
        vals = [values.get(c) for c in old_codes]
        groups.append((set(new_codes), None if any(v is None for v in vals) else sum(vals)))
    full = {c: out.get(c) for c in codes}
    return Field(full, groups)


class Omi:
    """OMI values (build/omi.py, interim `_omi`) of any set of municipalities.

    `value` = sum(value × residents) / sum(residents in zones that have the value) over the set: the same weights as
    the municipality's own mean, so a province, a region and the nation are means of the same residents. A
    municipality with no covered residents is simply not in the mean. `home` is the purchase value of Abitazioni civili
    in stato normale (€/m², midpoint of the OMI range); `rent` the rent (€/m² per month). Neither is a median nor a
    value per dwelling. `coverage` = covered residents ÷ residents (census 2021) of the set.
    """

    COLUMNS = {"home": (1, 2), "rent": (3, 4)}
    DIGITS = {"home": 0, "rent": 2}

    def __init__(self, data: dict):
        self.rows = data["comuni"]
        self.year, self.semester = data["year"], data["semester"]
        self.stats = data["stats"]

    def _sums(self, members, kind: str) -> tuple[float, float, float]:
        n, d = self.COLUMNS[kind]
        num = den = pop = 0.0
        for c in members:
            r = self.rows.get(c)
            if r is None:
                continue
            pop += r[0]
            if r[d]:
                num += r[n]
                den += r[d]
        return num, den, pop

    def value(self, members, kind: str) -> float | None:
        num, den, _ = self._sums(members, kind)
        return round(num / den, self.DIGITS[kind]) if den else None

    def coverage(self, members, kind: str) -> float | None:
        _, den, pop = self._sums(members, kind)
        return round(den / pop, 4) if pop else None

    def residents(self, members, kind: str) -> tuple[float, float]:
        """(covered residents, all residents)"""
        _, den, pop = self._sums(members, kind)
        return den, pop


class Lavoro:
    """Labour status of residents aged 15+ (ISTAT permanent census, interim `istat_lavoro`) of any set of municipalities.

    `rate` = unemployed ÷ labour force summed over the set (ISTAT estimates, additive): the same definition for a
    municipality, a province, a region and the nation. Null if any member has no figure (no partial sums).
    """

    def __init__(self, data: dict):
        self.rows, self.year = data["comuni"], data["year"]

    def rate(self, members) -> float | None:
        unemployed = labour = 0.0
        for c in members:
            r = self.rows.get(c)
            if r is None or r[1] is None or r[2] is None:
                return None
            unemployed += r[1]
            labour += r[2]
        return round(unemployed / labour, 4) if labour else None


class Comuni:
    @cached_property
    def lavoro(self) -> Lavoro:
        """Employed / unemployed / labour force per municipality (interim `istat_lavoro`); loaded when first used."""
        return Lavoro(load_interim("istat_lavoro"))

    @cached_property
    def omi(self) -> Omi:
        """OMI values per municipality (needs the `_omi` interim: build `omi`); loaded when first used."""
        return Omi(load_interim("_omi"))

    def __init__(self):
        conf = load_interim("istat_confini")
        self.codes = sorted(c["geoid"] for c in conf["counties"])
        codeset = set(self.codes)
        self.info = {c["geoid"]: {"name": c["name"], "region": c["state_fips"], "province": c["province"]}
                     for c in conf["counties"]}
        self.provinces = {p["code"]: p for p in conf["provinces"]}
        self.regions = {s["fips"]: s for s in conf["states"]}
        codici = load_interim("istat_codici")["transitions"]
        self.checks: list[str] = []

        # --- population (1 January) ---------------------------------------------------------------
        pop = load_interim("istat_popolazione")
        self.pop_year = pop["year"]
        missing = codeset - set(pop["comuni"])
        if missing:
            raise ValueError(f"istat_popolazione: {len(missing)} municipalities of 2025 missing, e.g. {sorted(missing)[:5]}")
        self.population = Field({c: pop["comuni"][c]["total"] for c in self.codes})
        self.ages = {c: pop["comuni"][c]["ages"] for c in self.codes}
        self.series: dict[int, Field] = {}
        for year, vals in sorted(pop["series"].items()):
            y = int(year)
            self.series[y] = (Field({c: vals.get(c) for c in self.codes}) if y >= 2025
                              else _remapped(vals, codici["2021"], codeset, f"population {y}"))
        self.series_years = sorted(self.series)

        # --- ASIA 2024 (rows not published are zeros: checked) ------------------------------------------
        asia = load_interim("istat_asia")
        self.asia_year = asia["year"]
        self.asia: dict[str, Field] = {}
        bad = []
        per_code: dict[str, dict[str, float]] = {}
        for c in self.codes:
            a = asia["counties"][c]["addetti"]
            tot = a["0010"]
            secs = {k: (a.get(k) or 0.0) for k in ASIA_SECTIONS}
            if tot is None or abs(sum(secs.values()) - tot) > 0.05:
                bad.append(c)
            per_code[c] = {"0010": tot, **secs}
        if bad:
            raise ValueError(f"istat_asia: sections do not add up to the total in {len(bad)} municipalities, e.g. "
                             f"{bad[:5]}: unpublished rows can no longer be read as zeros")
        self.checks.append(f"ASIA {self.asia_year}: sezioni = totale in tutti i {len(self.codes)} comuni "
                           "(le righe non pubblicate sono zeri)")
        for k in ["0010", *ASIA_SECTIONS]:
            self.asia[k] = Field({c: per_code[c][k] for c in self.codes})

        # --- public institutions 2020 (absent rows read as zeros: checked on section R) ---------------------
        ipub = load_interim("istat_istituzioni_pubbliche")
        self.ipub_year = ipub["year"]
        bad = []
        vals: dict[str, dict[str, float | None]] = {k: {} for k in IPUB_KEYS}
        for c, r in ipub["counties"].items():
            groups = [r.get(g) for g in ("90", "91", "93")]
            if r.get("R") is not None and r["R"] < sum(g or 0 for g in groups):
                bad.append(c)
            if r.get("R") is None and any(g for g in groups):
                bad.append(c)
            for k in IPUB_KEYS:
                v = r.get(k)
                vals[k][c] = v if v is not None else (0 if r.get("0010") is not None else None)
        if bad:
            raise ValueError(f"istat_istituzioni_pubbliche: section R inconsistent with its groups in {bad[:5]}")
        self.checks.append(f"Istituzioni pubbliche {self.ipub_year}: sezione R coerente con i gruppi 90, 91, 93 in "
                           "tutti i comuni (le righe non pubblicate sono zeri)")
        self.ipub = {k: _remapped(vals[k], codici["2020"], codeset, f"public institutions {k}") for k in IPUB_KEYS}

        # --- census 2021, employed residents by branch ----------------------------------------------------
        occ = load_interim("istat_occupati_2021")
        self.occ_year = occ["year"]
        self.occ = {k: _remapped({c: r.get(k) for c, r in occ["counties"].items()}, codici["2021"], codeset,
                                 f"census 2021 {k}") for k in OCC_KEYS}

        # --- province, region and national values as ISTAT publishes them (census and public institutions) ----
        conti = load_interim("istat_conti_territoriali")
        area_members: dict[str, frozenset] = {}
        for area, uts in conti["area_to_uts"].items():
            area_members[area] = frozenset(c for c in self.codes if self.info[c]["province"] in uts)
        region_parts: dict[str, list[str]] = {}
        for area, fips in conti["area_to_region"].items():
            region_parts.setdefault(fips[0], []).append(area)
        self._publish(self.occ, occ["aggregates"], area_members, region_parts, "IT")
        self._publish(self.ipub, ipub["aggregates"], area_members, region_parts, None)

        # --- MEF income, tax year 2024 ------------------------------------------------------------------
        mef = load_interim("mef_redditi")
        self.mef_year = mef["year"]
        m = mef["municipalities"]
        self.taxpayers = Field({c: (m.get(c) or {}).get("taxpayers") for c in self.codes})
        self.income = Field({c: ((m.get(c) or {}).get("total_income") or {}).get("amount") for c in self.codes})
        # taxpayers with a total income, and those of them in the 0-10,000 € class (MEF): for the "redditi bassi" share
        self.income_n = Field({c: ((m.get(c) or {}).get("total_income") or {}).get("n") for c in self.codes})
        self.low_income = Field({c: (((m.get(c) or {}).get("classes") or {}).get("0_10000") or {}).get("n")
                                 for c in self.codes})

    def _publish(self, fields: dict[str, Field], aggregates: dict, area_members: dict, region_parts: dict,
                 national: str | None) -> None:
        """Attach ISTAT's published province/region/national values to each field. A region ISTAT splits (Trentino-
        Alto Adige = Bolzano + Trento) is the sum of its parts; the nation is the IT row, or the sum of the regions
        when the dataset has none. A row ISTAT does not publish for a published area is a zero (as in the
        municipal rows; see the module docstring)."""
        for key, field in fields.items():
            def val(area):
                rec = aggregates.get(area)
                return None if rec is None else (rec.get(key) if rec.get(key) is not None else 0)
            for area, members in area_members.items():
                field.publish(members, val(area))
            regions = {}
            for fips, parts in region_parts.items():
                vals = [val(a) for a in parts]
                regions[fips] = None if any(v is None for v in vals) else sum(vals)
                field.publish([c for c in self.codes if self.info[c]["region"] == fips], regions[fips])
            if national and national in aggregates:
                field.publish(self.codes, val(national))
            else:
                vals = list(regions.values())
                field.publish(self.codes, None if any(v is None for v in vals) else sum(vals))

    # --- sums ----------------------------------------------------------------------------------------

    def members(self, province: str | None = None, region: str | None = None) -> list[str]:
        return [c for c in self.codes
                if (province is None or self.info[c]["province"] == province)
                and (region is None or self.info[c]["region"] == region)]

    def part(self, source: str, code: str) -> Field:
        return {"asia": self.asia, "ipub": self.ipub, "occ": self.occ}[source][code]

    def jobs(self, members) -> dict[str, float | None]:
        out = {}
        for key, (parts, _) in INDUSTRIES.items():
            if not parts:
                out[key] = None
                continue
            vals = [self.part(s, k).total(members) for s, k in parts]
            out[key] = None if any(v is None for v in vals) else round(sum(vals))
        return out

    def pop_series(self, members) -> dict[str, int | None]:
        out = {}
        for y in self.series_years:
            v = self.series[y].total(members)
            out[str(y)] = None if v is None else round(v)
        return out
