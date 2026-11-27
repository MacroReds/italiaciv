"""OMI property quotations of the Agenzia delle Entrate, 1st semester 2026: one zone = value ranges + outline.

Source: "Forniture dati OMI" (Osservatorio del Mercato Immobiliare), a hand-made delivery from the AdE reserved area:
``data/raw/ade_omi/omi_2026_1.zip`` with ``QI_20261_VALORI.csv`` (quotations per zone and building type),
``QI_20261_ZONE.csv`` (zone descriptions) and one ``<cadastral code>.kml`` per municipality (zone outlines). The file
has NO download URL, so ``fetch()`` only checks that it is there (and records it in the manifest the first time).
The archive keeps the name Marco gave it: the original name carries a tax code and is never written anywhere.

What is kept, per zone: only **Abitazioni civili** (``Cod_Tip`` 20) in **stato NORMALE**: purchase range (€/m²,
``Compr_min``/``Compr_max``) and rent range (€/m² per month, ``Loc_min``/``Loc_max``). A zone with no such row has
``null`` values (it keeps its outline: it still "owns" the area): no other building type or state is used instead. A
bound that is 0 or empty is ``null``, and a range with only one bound is ``null`` as a whole (the midpoint needs both).

Files and how they join. VALORI and ZONE.csv identify a zone by ``LinkZona`` (e.g. ``RM00000155``) and by the pair
(``Comune_amm`` = cadastral code, ``Zona`` = e.g. ``B1``). The KML has NO LinkZona (the field is empty): each
Placemark carries ``CODCOM`` (= ``Comune_amm``, also the file name) and ``CODZONA`` (= ``Zona``). The join KML ↔
tables is therefore (cadastral code, zone code), unique in the data (checked). ``Comune_ISTAT`` is the region number
(1-2 digits) glued to the 6-digit municipal code (1006003 = Piemonte + 006003 Alessandria): the municipal code is
what follows the region number (``com_omi()``; a few codes of the file lost a leading zero). It can differ from the 2025 code of the project (Sardinia was renumbered in 2026): the
2025 municipality of a zone is never taken from it, it comes from the census sections inside the zone (build/omi.py).

Interim form (``data/interim/ade_omi.json``)::

    "columns": ["id", "com_omi", "cat", "zona", "fascia", "home_min", "home_max", "rent_min", "rent_max", "rings"],
    "zones": [["RM00000155", "058091", "H501", "B1", "B", 4700.0, 6600.0, 15.0, 21.3, [[x0, y0, dx, dy, ...]]], ...]

* ``id``: LinkZona, or ``<cat>.<zona>`` for a zone that is in the KML but in no table (it has no values anyway).
* ``com_omi``: OMI municipal code (``Comune_ISTAT`` without the region number, 6 digits); ``null`` for a KML-only zone of a
  municipality that has no row in ZONE.csv.
* ``rings``: every ring of the zone (outer boundaries and holes, even-odd rule) in WGS84, 5 decimals, as one flat
  list of integers in units of 1e-5 degrees, DELTA-encoded: ``[x0, y0, dx1, dy1, dx2, dy2, ...]`` (x = lon, y = lat).
  ``decode_ring`` gives back the (lon, lat) tuples. Consecutive duplicate vertices are dropped (the only change to
  the geometry): without the delta coding the 16 million vertices would be a ~300 MB JSON.
* Values are €/m² (``home_*``, sale) and €/m² per month (``rent_*``); the midpoint is taken by the builder.

Zones that have values but no outline cannot take part (counted in ``coverage``).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone

from ..core import fetch
from ..core.source import Source, SourceInfo
from ..core.store import atomic_write_text

ZIP_NAME = "omi_2026_1.zip"
VALUES_CSV = "QI_20261_VALORI.csv"
ZONES_CSV = "QI_20261_ZONE.csv"
PAGE = "https://www.agenziaentrate.gov.it/portale/schede/fabbricatiterreni/omi/forniture-dati-omi"
DELIVERY_NOTE = "fornitura scaricata a mano dall'area riservata AdE il 2026-11-27"
DELIVERY_DATE = "2026-11-27T00:00:00+00:00"
HOUSING_TYPE = "20"  # Abitazioni civili
HOUSING_STATE = "NORMALE"
KML_NS = "{http://www.opengis.net/kml/2.2}"
COLUMNS = ["id", "com_omi", "cat", "zona", "fascia", "home_min", "home_max", "rent_min", "rent_max", "rings"]
LON_RANGE, LAT_RANGE = (6.0, 19.0), (35.0, 48.5)  # Italy with margin: a vertex outside is a corrupt file


# ---------------------------------------------------------------------------------------------------- parsing

def parse_number(raw: str | None) -> float | None:
    """A CSV number with the Italian decimal comma ("21,3", "4700"); empty, "0" or unreadable → None."""
    s = (raw or "").strip()
    if not s:
        return None
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        v = float(s)
    except ValueError:
        return None
    return v if v > 0 else None


def read_table(raw: bytes) -> list[dict]:
    """Rows of an OMI csv: ``;`` separated, first line is a title (skipped), then the header, UTF-8; every line ends
    with a ``;`` so the last column of the header is empty."""
    text = raw.decode("utf-8-sig")
    lines = text.splitlines()
    reader = csv.DictReader(io.StringIO("\n".join(lines[1:])), delimiter=";")
    out = []
    for r in reader:
        out.append({k.strip(): (v or "").strip() for k, v in r.items() if k is not None and k.strip()})
    return out


REGION_NUMBER = {"PIEMONTE": 1, "VALLE D'AOSTA": 2, "VALLE D'AOSTA/VALLE`E D'AOSTE": 2, "LOMBARDIA": 3, "TRENTINO-ALTO ADIGE": 4, "VENETO": 5,
                 "FRIULI-VENEZIA GIULIA": 6, "LIGURIA": 7, "EMILIA-ROMAGNA": 8, "TOSCANA": 9, "UMBRIA": 10, "MARCHE": 11,
                 "LAZIO": 12, "ABRUZZO": 13, "MOLISE": 14, "CAMPANIA": 15, "PUGLIA": 16, "BASILICATA": 17,
                 "CALABRIA": 18, "SICILIA": 19, "SARDEGNA": 20}


def com_omi(comune_istat: str, regione: str = "") -> str | None:
    """The OMI municipal code (PRO_COM, 6 digits) out of Comune_ISTAT, which is the region number glued to PRO_COM
    (1006003 = Piemonte 1 + 006003). The file is not uniform: about 15 municipalities lose a leading zero of
    PRO_COM (Cassano Spinola 16191 = 1 + 006191; Corigliano-Rossano 1878157 = 18 + 078157) or the region prefix
    (Terre del Reno 38028), and one (Ordona) is empty. Rule: drop the region number if the string starts with it,
    then pad to six digits with zeros (a longer rest: the last six). The result is only a cross-check (the project's
    municipality is found by geometry), so a wrong guess costs a line in the discordance report, not a wrong value.
    None when empty."""
    s = comune_istat.strip()
    if not s:
        return None
    if not s.isdigit():
        raise ValueError(f"unexpected Comune_ISTAT {comune_istat!r}")
    reg = str(REGION_NUMBER.get(regione.strip().upper(), ""))
    if reg and s.startswith(reg) and len(s) > len(reg):
        s = s[len(reg):]
    return s.zfill(6)[-6:]


def housing_range(row: dict, lo: str, hi: str) -> tuple[float | None, float | None]:
    """(min, max) of a range; both None unless both bounds are present."""
    a, b = parse_number(row.get(lo)), parse_number(row.get(hi))
    return (a, b) if a is not None and b is not None else (None, None)


def encode_ring(points: list[tuple[float, float]]) -> list[int] | None:
    """(lon, lat) points → [x0, y0, dx, dy, ...] in 1e-5 degrees, consecutive duplicates dropped; None if fewer than
    three distinct vertices are left."""
    pts: list[tuple[int, int]] = []
    for lon, lat in points:
        p = (round(lon * 1e5), round(lat * 1e5))
        if not pts or p != pts[-1]:
            pts.append(p)
    if len(pts) < 3:
        return None
    out = [pts[0][0], pts[0][1]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        out += [x1 - x0, y1 - y0]
    return out


def decode_ring(flat: list[int]) -> list[tuple[float, float]]:
    """Inverse of encode_ring: the ring as (lon, lat) tuples with 5 decimals."""
    x, y = flat[0], flat[1]
    pts = [(x / 1e5, y / 1e5)]
    for i in range(2, len(flat), 2):
        x += flat[i]
        y += flat[i + 1]
        pts.append((x / 1e5, y / 1e5))
    return pts


def read_kml(raw: bytes) -> tuple[list[tuple[str, str, list[list[int]]]], bool, list[tuple[str, str, int]]]:
    """([(CODCOM, CODZONA, rings)], repaired, dropped) of one municipality's KML. A few files carry an invalid byte
    in a name (e.g. "FIÈ" in latin-1 inside an UTF-8 file): those bytes are replaced and `repaired` is True; names
    are not used, only the extended data and the coordinates. A ring whose vertices ALL lie outside Italy (three
    zones of the 2026/1 delivery have a ring with a mistyped longitude/latitude: 2.9° instead of 12.9°…) is dropped
    and listed in `dropped` as (CODCOM, CODZONA, vertices): it is not "corrected". A ring that is only partly outside
    is an error."""
    repaired = False
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        repaired = True
        root = ET.fromstring(raw.decode("utf-8", "replace").encode("utf-8"))
    out, dropped = [], []
    for pm in root.iter(KML_NS + "Placemark"):
        data = {}
        for d in pm.iter(KML_NS + "Data"):
            v = d.find(KML_NS + "value")
            data[d.get("name")] = (v.text or "").strip() if v is not None else ""
        rings = []
        for coords in pm.iter(KML_NS + "coordinates"):
            pts = []
            for tok in (coords.text or "").split():
                parts = tok.split(",")
                pts.append((float(parts[0]), float(parts[1])))
            outside = sum(1 for lon, lat in pts if not (LON_RANGE[0] <= lon <= LON_RANGE[1]
                                                        and LAT_RANGE[0] <= lat <= LAT_RANGE[1]))
            if outside == len(pts) and pts:
                dropped.append((data.get("CODCOM", ""), data.get("CODZONA", ""), len(pts)))
                continue
            if outside:
                raise ValueError(f"zone {data.get('CODCOM')}/{data.get('CODZONA')}: a ring is partly outside Italy")
            ring = encode_ring(pts)
            if ring is not None:
                rings.append(ring)
        out.append((data.get("CODCOM", ""), data.get("CODZONA", ""), rings))
    return out, repaired, dropped


# ---------------------------------------------------------------------------------------------------- source

class AdeOmi(Source):
    info = SourceInfo(
        id="ade_omi",
        title="Quotazioni immobiliari OMI, 1° semestre 2026",
        publisher="Agenzia delle Entrate, Osservatorio del Mercato Immobiliare",
        homepage=PAGE,
        license="CC BY 4.0 (dichiarata sulla pagina Forniture dati OMI). Fonte: Agenzia delle Entrate – OMI; "
        "la media per comune è un'elaborazione di italiaciv",
        description="Quotazioni OMI per zona (valori di compravendita in €/m² e di locazione in €/m² al mese, minimo "
        "e massimo) e perimetri delle zone, 1° semestre 2026. Si usano solo le abitazioni civili in stato normale; "
        "la zona vale il punto medio dell'intervallo e il comune la media delle sue zone pesata sui residenti delle "
        "sezioni di censimento che cadono in ciascuna. Indicazioni di massima, non perizie.",
        used_for=["Valore delle case (€/m²) e affitto (€/m² al mese) per comune, città, regione e Italia"],
    )

    def fetch(self, force=False):
        path = self.raw_dir / ZIP_NAME
        if not path.exists():
            raise FileNotFoundError(
                f"{path} manca. La fornitura OMI non ha un URL: va scaricata a mano dall'area riservata dell'Agenzia "
                f"delle Entrate ({PAGE}), scegliendo 'Quotazioni immobiliari' per Italia (CSV) e i perimetri delle "
                f"zone (KML) dello stesso semestre in un solo zip, e va salvata come {path} (senza altri nomi: "
                f"quello originale contiene il codice fiscale di chi scarica).")
        manifest = fetch.read_manifest(self.id)
        if ZIP_NAME in manifest and not force:
            return
        digest, size = hashlib.sha256(), 0
        with open(path, "rb") as f:
            while chunk := f.read(1 << 20):
                digest.update(chunk)
                size += len(chunk)
        manifest[ZIP_NAME] = {"url": PAGE, "sha256": digest.hexdigest(), "bytes": size, "retrieved": DELIVERY_DATE,
                              "note": DELIVERY_NOTE}
        atomic_write_text(fetch.manifest_path(self.id), json.dumps(manifest, indent=2, sort_keys=True))
        print(f"    registrato nel manifest: {ZIP_NAME} ({size / 1e6:.1f} MB; {DELIVERY_NOTE})")

    def process(self):
        path = self.raw_dir / ZIP_NAME
        if not path.exists():
            self.fetch()  # raises with the instructions
        with zipfile.ZipFile(path) as z:
            values = read_table(z.read(VALUES_CSV))
            zones = read_table(z.read(ZONES_CSV))
            kml_names = sorted(n for n in z.namelist() if n.lower().endswith(".kml"))
            geometries: dict[tuple[str, str], list[list[int]]] = {}
            repaired, dropped = [], []
            for name in kml_names:
                placemarks, was_repaired, bad_rings = read_kml(z.read(name))
                dropped += bad_rings
                if was_repaired:
                    repaired.append(name)
                for cat, zona, rings in placemarks:
                    if cat != name[:-4].split("/")[-1]:
                        raise ValueError(f"{name}: zone of municipality {cat!r} inside the file")
                    if (cat, zona) in geometries:
                        raise ValueError(f"{name}: zone {cat}/{zona} appears twice")
                    geometries[(cat, zona)] = rings

        # --- the quotations: Abitazioni civili, stato NORMALE, one row per zone ---------------------------------
        civ: dict[tuple[str, str], dict] = {}
        n_civ_rows = 0
        anomalies = {"home_min_gt_max": 0, "rent_min_gt_max": 0, "home_half_range": 0, "rent_half_range": 0}
        for r in values:
            if r.get("Cod_Tip") != HOUSING_TYPE or r.get("Stato") != HOUSING_STATE:
                continue
            n_civ_rows += 1
            key = (r["Comune_amm"], r["Zona"])
            if key in civ:
                raise ValueError(f"{VALUES_CSV}: two rows of Abitazioni civili NORMALE for zone {key}")
            civ[key] = r
        # --- the zone list: ZONE.csv (all zones) + KML-only zones ----------------------------------------------
        zone_rows: dict[tuple[str, str], dict] = {}
        for r in zones:
            key = (r["Comune_amm"], r["Zona"])
            if key in zone_rows:
                raise ValueError(f"{ZONES_CSV}: zone {key} twice")
            zone_rows[key] = r
        valued_keys = {(r["Comune_amm"], r["Zona"]) for r in values}
        unknown = sorted(valued_keys - set(zone_rows))
        omi_of_cat = {k[0]: com_omi(r["Comune_ISTAT"], r.get("Regione", "")) for k, r in zone_rows.items()}

        out_zones: list[list] = []
        no_polygon = no_polygon_valued = 0
        for key, r in sorted(zone_rows.items()):
            v = civ.get(key)
            rings = geometries.get(key)
            home = housing_range(v, "Compr_min", "Compr_max") if v else (None, None)
            rent = housing_range(v, "Loc_min", "Loc_max") if v else (None, None)
            if v:
                for what, lo, hi, rng in (("home", "Compr_min", "Compr_max", home), ("rent", "Loc_min", "Loc_max", rent)):
                    a, b = parse_number(v.get(lo)), parse_number(v.get(hi))
                    if (a is None) != (b is None):
                        anomalies[f"{what}_half_range"] += 1
                    elif a is not None and a > b:
                        anomalies[f"{what}_min_gt_max"] += 1
            if not rings:
                no_polygon += 1
                no_polygon_valued += any(x is not None for x in home + rent)
                continue
            out_zones.append([r["LinkZona"], com_omi(r["Comune_ISTAT"], r.get("Regione", "")), key[0], key[1], r.get("Fascia", ""),
                              *home, *rent, rings])
        kml_only = sorted(set(geometries) - set(zone_rows))
        for key in kml_only:
            out_zones.append([f"{key[0]}.{key[1]}", omi_of_cat.get(key[0]), key[0], key[1], "", None, None, None, None,
                              geometries[key]])
        ids = [z[0] for z in out_zones]
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate zone ids")
        if not out_zones:
            raise ValueError("no zone with an outline")

        with_home = sum(1 for z in out_zones if z[5] is not None)
        with_rent = sum(1 for z in out_zones if z[7] is not None)
        civ_no_home = sum(1 for k, r in civ.items() if housing_range(r, "Compr_min", "Compr_max")[0] is None)
        return {
            "vintage": "Agenzia delle Entrate – OMI, quotazioni immobiliari, 1° semestre 2026",
            "_files": [ZIP_NAME],
            "year": 2026,
            "semester": 1,
            "unit": "home_*: €/m² (compravendita); rent_*: €/m² al mese (locazione); rings: delta interi in 1e-5 gradi",
            "housing": f"Cod_Tip {HOUSING_TYPE} Abitazioni civili, Stato {HOUSING_STATE}",
            "columns": COLUMNS,
            "zones": out_zones,
            "coverage": {
                "value_rows": len(values),
                "housing_normal_rows": n_civ_rows,
                "zones_in_zone_table": len(zone_rows),
                "zones_with_any_quotation": len(valued_keys),
                "zones_in_values_not_in_zone_table": len(unknown),
                "kml_files": len(kml_names),
                "kml_files_repaired": len(repaired),
                "rings_dropped_outside_italy": [{"cat": c, "zona": z_, "vertices": n} for c, z_, n in dropped],
                "kml_zones": len(geometries),
                "kml_zones_not_in_zone_table": len(kml_only),
                "zones_without_outline": no_polygon,
                "zones_without_istat_code": sum(1 for z in out_zones if z[1] is None),
                "zones_without_outline_with_values": no_polygon_valued,
                "zones_in_interim": len(out_zones),
                "zones_no_housing_normal": sum(1 for z in out_zones if (z[2], z[3]) not in civ),
                "zones_with_home_value": with_home,
                "zones_with_rent_value": with_rent,
                "housing_normal_without_home": civ_no_home,
                "vertices": sum(len(r) // 2 - 1 for z in out_zones for r in z[9]),
                "anomalies": anomalies,
                "municipalities_omi_codes": len({z[1] for z in out_zones if z[1]}),
            },
        }
