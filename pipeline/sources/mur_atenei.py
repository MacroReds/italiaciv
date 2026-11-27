"""Italian universities (atenei) with enrolled students, from MUR / USTAT open data.

Two files from dati-ustat.mur.gov.it (MUR, Ufficio di Statistica e Studi):

* `02_iscrittixateneo.csv` (dataset "Iscritti", public domain per dati.gov.it): students enrolled per ateneo,
  academic year and sex, 2000/01 to the latest year. Windows-1252 text, ';' separated, codes without the
  leading zeros of the registry (``3701``).
* `01_atenei.csv` (dataset "Metadati", IODL 2.0): the ateneo registry: official name, state/non-state, type,
  seat address, city and province as text. UTF-8 with BOM, 5-digit codes (``03701``).

The MUR ateneo code is the historic ISTAT province code (COD_PROV, the first three digits of the municipal
PRO_COM_T; NOT ISTAT's COD_UTS, which is 200+COD_PROV for metropolitan cities) followed by a 2-digit progressive
(Bologna 037|01, Politecnico di Bari 072|02). It is the only geographic key MUR publishes as a code, and it is the
province of the registry, not always of the seat (Napoli Vanvitelli is filed under 063 with seat Caserta). The seat
municipality exists only as text (CITTA); no coordinates, and Wikidata has no property for the MUR code, so
turning the seat into a point is left to the builder (see docs). Nothing here is joined by name: the two MUR
files join on the numeric code.
"""

from __future__ import annotations

import csv
import io

from ..core.source import Source, SourceInfo

BASE = "https://dati-ustat.mur.gov.it/dataset"
ISCRITTI_URL = (BASE + "/3dd9ca7f-9cc9-4a1a-915c-e569b181dbd5/resource/32d26e28-a0b5-45f3-9152-6072164f3e63"
                "/download/02_iscrittixateneo.csv")
ATENEI_URL = (BASE + "/bed0c71e-9f86-4a0f-a266-963b6f7bbbd2/resource/820aefe6-0662-4656-84ec-d8859a2a3b7e"
              "/download/01_atenei.csv")
ISCRITTI_FILE = "02_iscrittixateneo.csv"
ATENEI_FILE = "01_atenei.csv"

TIPO_STATALE = {"S": True, "L": False}  # StataleLibera: S = statale, L = libera (non statale)


def code_parts(code: int | str) -> tuple[str, str]:
    """MUR ateneo code → (ISTAT province code, 3 digits; progressive, 2 digits). '3701' → ('037', '01')."""
    s = f"{int(code):05d}"
    return s[:3], s[3:]


def read_csv(raw: bytes, encoding: str) -> list[dict]:
    text = raw.decode(encoding)
    return list(csv.DictReader(io.StringIO(text), delimiter=";"))


def build_atenei(iscritti_rows: list[dict], atenei_rows: list[dict]) -> tuple[str, list[dict]]:
    """Latest academic year in the enrolment file, joined to the registry by numeric code.

    Raises when an ateneo with students has no registry row (a silent drop would hide a gap).
    """
    year = max(r["AnnoA"] for r in iscritti_rows)
    tot: dict[int, dict] = {}
    for r in iscritti_rows:
        if r["AnnoA"] != year:
            continue
        c = int(r["AteneoCOD"])
        t = tot.setdefault(c, {"total": 0, "F": 0, "M": 0, "other": 0})
        n = int(r["Iscritti"])
        t["total"] += n
        t[r["SESSO"] if r["SESSO"] in ("F", "M") else "other"] += n
    reg = {int(r["COD_Ateneo"]): r for r in atenei_rows}
    missing = sorted(set(tot) - set(reg))
    if missing:
        raise ValueError(f"ateneo codes with students but not in the registry: {missing}")
    out = []
    for c in sorted(tot):
        r = reg[c]
        prov, prog = code_parts(c)
        out.append({
            "code": f"{c:05d}",
            "province_istat": prov,
            "name": r["NomeEsteso"].strip(),
            "short_name": r["NomeOperativo"].strip(),
            "state": TIPO_STATALE.get(r["StataleLibera"].strip()),
            "kind": r["Descrizione"].strip() or None,
            "registry_status": r["Status"].strip() or None,
            "address": r["Indirizzo"].strip() or None,
            "seat_city": r["CITTA"].strip() or None,
            "seat_province": r["PROVINCIA"].strip() or None,
            "enrolled": tot[c]["total"],
            "enrolled_f": tot[c]["F"],
            "enrolled_m": tot[c]["M"],
            "enrolled_other": tot[c]["other"],
        })
    return year, out


class MurAtenei(Source):
    info = SourceInfo(
        id="mur_atenei",
        title="Atenei italiani e iscritti per ateneo (MUR, USTAT)",
        publisher="MUR, Ufficio di Statistica e Studi (dati-ustat.mur.gov.it)",
        homepage="https://dati-ustat.mur.gov.it/dataset/iscritti",
        license="Pubblico dominio (dataset «Iscritti» su dati.gov.it) e IODL 2.0 (anagrafica atenei). "
        "Fonte: MUR, Ufficio Statistica e Studi",
        description="Iscritti per ateneo all'ultimo anno accademico pubblicato (totale e per sesso) e anagrafica "
        "degli atenei (nome, statale o libero, tipo, indirizzo, città e provincia della sede), uniti per codice "
        "ateneo MUR. Il codice contiene il codice ISTAT della provincia della sede.",
        used_for=["Meraviglie: università"],
    )

    def fetch(self, force=False):
        self.download(ISCRITTI_URL, ISCRITTI_FILE, force=force, expect_binary=True)
        self.download(ATENEI_URL, ATENEI_FILE, force=force, expect_binary=True)

    def process(self):
        iscritti = read_csv((self.raw_dir / ISCRITTI_FILE).read_bytes(), "cp1252")
        atenei = read_csv((self.raw_dir / ATENEI_FILE).read_bytes(), "utf-8-sig")
        year, rows = build_atenei(iscritti, atenei)
        return {
            "vintage": f"MUR USTAT, iscritti a.a. {year}",
            "_files": [ISCRITTI_FILE, ATENEI_FILE],
            "academic_year": year,
            "count": len(rows),
            "enrolled_total": sum(r["enrolled"] for r in rows),
            "atenei": rows,
        }
