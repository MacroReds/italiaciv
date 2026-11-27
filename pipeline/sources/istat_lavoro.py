"""Employed, unemployed and labour force (residents aged 15+) per municipality, ISTAT permanent census, 2024.

Dataflow ``DF_DCSS_ISTR_LAV_PEN_2_TV_3`` ("Popolazione residente di 15 anni e più per condizione professionale ed età -
comuni") on esploradati.istat.it, key ``A..RESPOP_AV.T.Y_GE15.TOTAL.ALL.<stato>.ALL.ALL`` with ``CUR_ACT_STAT``
1 = occupati, 12 = in cerca di occupazione, 22 = forze di lavoro. The permanent census counts the labour status from
sample surveys calibrated on the population register, so the figures are ISTAT ESTIMATES (unemployed are not whole
numbers): unemployment rate = in cerca ÷ forze di lavoro.

Download. esploradati sits behind a filter (node ``01a-filtro``) that bans an IP after a handful of slow requests; on
27 November 2026 the file was saved from a phone browser with the same URL as ``URL`` below and copied into
``data/raw/istat_lavoro/`` (``fetch`` records it in the manifest). With the file absent, ``fetch`` tries the URL once.

The 2024 file already uses the municipal codes of 1 January 2025: all 7,896 match ``istat_confini`` (checked in
``process``; no remapping). The national row ``IT`` must equal the sum of the municipalities (checked).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json

from ..core import fetch
from ..core.paths import INTERIM
from ..core.source import Source, SourceInfo
from ..core.store import atomic_write_text

DATAFLOW = "DF_DCSS_ISTR_LAV_PEN_2_TV_3"
YEAR = 2024
URL = (f"https://esploradati.istat.it/SDMXWS/rest/data/IT1,{DATAFLOW},1.0/A..RESPOP_AV.T.Y_GE15.TOTAL.ALL.1+12+22.ALL.ALL"
       f"?startPeriod={YEAR}&endPeriod={YEAR}&format=csv")
FILE = f"censimento_condizione_professionale_{YEAR}.csv"
HEADERS = {"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}
MANUAL_NOTE = "salvato dal browser di un telefono (esploradati blocca le richieste ripetute) il 2026-11-27"
MANUAL_DATE = "2026-11-27T00:00:00+00:00"
STATUS = {"1": "employed", "12": "unemployed", "22": "labour_force"}


def read_rows(text: str) -> dict[str, dict[str, float]]:
    """REF_AREA → {employed, unemployed, labour_force} for the year; refuses rows of other slices."""
    out: dict[str, dict[str, float]] = {}
    for r in csv.DictReader(io.StringIO(text.lstrip("﻿"))):
        if r["TIME_PERIOD"] != str(YEAR) or r["GENDER"] != "T" or r["AGE_NOCLASS"] != "Y_GE15":
            raise ValueError(f"riga inattesa: {r['REF_AREA']} {r['TIME_PERIOD']} {r['GENDER']} {r['AGE_NOCLASS']}")
        key = STATUS.get(r["CUR_ACT_STAT"])
        if key is None:
            raise ValueError(f"condizione professionale inattesa {r['CUR_ACT_STAT']!r}")
        v = r["OBS_VALUE"].strip()
        out.setdefault(r["REF_AREA"], {})[key] = float(v) if v not in ("", "NaN") else None
    return out


class IstatLavoro(Source):
    info = SourceInfo(
        id="istat_lavoro",
        title=f"Popolazione di 15 anni e più per condizione professionale, comuni, {YEAR} (censimento permanente)",
        publisher="ISTAT, Istituto nazionale di statistica",
        homepage="https://esploradati.istat.it/databrowser/",
        license="CC BY 4.0 (istat.it/note-legali). Fonte: Istat",
        description=f"Occupati, persone in cerca di occupazione e forze di lavoro residenti di 15 anni e più per "
        f"comune, {YEAR} (dataflow {DATAFLOW}). Stime del censimento permanente. Danno il tasso di disoccupazione = "
        "in cerca di occupazione ÷ forze di lavoro.",
        used_for=["Disoccupazione di comuni, città, regioni e Italia"],
    )

    def fetch(self, force=False):
        path = self.raw_dir / FILE
        manifest = fetch.read_manifest(self.id)
        if path.exists() and FILE not in manifest:
            data = path.read_bytes()
            manifest[FILE] = {"url": URL, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
                              "retrieved": MANUAL_DATE, "note": MANUAL_NOTE}
            atomic_write_text(fetch.manifest_path(self.id), json.dumps(manifest, indent=2, sort_keys=True))
            print(f"    registrato nel manifest: {FILE} ({MANUAL_NOTE})")
            return
        self.download(URL, FILE, force=force, headers=HEADERS)

    def process(self):
        rows = read_rows((self.raw_dir / FILE).read_text(encoding="utf-8"))
        comuni = {a: v for a, v in rows.items() if len(a) == 6 and a.isdigit()}
        conf = json.loads((INTERIM / "istat_confini.json").read_text(encoding="utf-8"))["data"]
        expected = {c["geoid"] for c in conf["counties"]}
        if set(comuni) != expected:
            raise ValueError(f"comuni diversi dai confini 2025: mancano {sorted(expected - set(comuni))[:10]}, "
                             f"in più {sorted(set(comuni) - expected)[:10]}")
        for c, v in comuni.items():
            if set(v) != set(STATUS.values()):
                raise ValueError(f"{c}: mancano condizioni {set(STATUS.values()) - set(v)}")
            if None not in v.values() and abs(v["employed"] + v["unemployed"] - v["labour_force"]) > 0.5:
                raise ValueError(f"{c}: occupati + in cerca != forze di lavoro ({v})")
        italia = rows.get("IT")
        for k in STATUS.values():
            s = sum(v[k] for v in comuni.values() if v[k] is not None)
            if italia is None or abs(s - italia[k]) > 1e-4 * italia[k]:
                raise ValueError(f"{k}: somma dei comuni {s:.0f} != riga IT {italia and italia[k]}")
        return {
            "vintage": f"ISTAT, censimento permanente {YEAR}: popolazione di 15 anni e più per condizione professionale",
            "_files": [FILE],
            "year": YEAR,
            "columns": ["employed", "unemployed", "labour_force"],
            "comuni": {c: [None if v[k] is None else round(v[k], 1) for k in STATUS.values()]
                       for c, v in sorted(comuni.items())},
            "italia": [round(italia[k], 1) for k in STATUS.values()],
        }
