"""Shared helpers for the ISTAT SDMX web service (esploradati.istat.it, no key, CC BY 4.0)."""

from __future__ import annotations

import csv
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = "https://esploradati.istat.it/SDMXWS/rest"
CSV_HEADERS = {"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}
_NS = {"s": "http://www.sdmx.org/resources/sdmxml/schemas/v2_1/structure",
       "c": "http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common"}
_XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"


def data_url(flow: str, key: str) -> str:
    """CSV data URL of dataflow `flow` (version 1.0) for the dimension key `key` ('' = wildcard)."""
    return f"{BASE}/data/IT1,{flow},1.0/{key}"


def codelist_url(codelist: str) -> str:
    return f"{BASE}/codelist/IT1/{codelist}/latest"


def read_codelist(path: Path) -> dict[str, str]:
    """code → Italian name (falls back to the first name) from an SDMX-ML codelist file."""
    root = ET.parse(path).getroot()
    out = {}
    for code in root.iter(f"{{{_NS['s']}}}Code"):
        names = {n.get(_XML_LANG): (n.text or "").strip() for n in code.findall("c:Name", _NS)}
        out[code.get("id")] = names.get("it") or next(iter(names.values()), "")
    return out


def read_rows(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or "OBS_VALUE" not in rows[0]:
        raise ValueError(f"{path.name}: not an SDMX-CSV data file")
    return rows


def num(s) -> float | None:
    """Observation value → number; empty/missing → None (never 0)."""
    if s is None or str(s).strip() == "":
        return None
    return float(s)
