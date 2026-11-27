"""The game-concept → real-data mapping, in one place.

Helper module (no build()). Each yield and industry is defined once here and exported to the browser (nation.json),
so the UI and the Almanac describe exactly what was computed. Decisions in docs/PORTING.md ("Rese"):

* Cibo      = occupati nell'agricoltura (sezione Ateco A), per comune di residenza, censimento permanente 2021.
* Produzione = addetti delle imprese nelle sezioni B, C, F (ASIA 2024), per sede dell'unità locale.
* Oro       = valore aggiunto ai prezzi base, prezzi correnti, per provincia (conti economici territoriali 2023).
* Scienza   = addetti delle imprese nelle sezioni J e M (ASIA 2024).
* Cultura   = addetti delle imprese nella sezione R (ASIA 2024) + personale in servizio delle istituzioni pubbliche
              nella sezione R (registro istituzioni pubbliche 2020): musei, teatri, biblioteche pubblici.

Industry keys are the original's, so the frontend's icons and colours carry over. Each industry is a sum of
(source, code) parts read by build/comuni.py.
"""

from __future__ import annotations

ASIA = "addetti delle imprese, ISTAT registro ASIA unità locali 2024, per sede dell'unità locale"
IPUB = "personale in servizio delle istituzioni pubbliche, ISTAT 2020"
CENS = "occupati residenti, ISTAT censimento permanente 2021, per comune di residenza"

# key → (parts, label). A part is (source, code): source "asia" (ASIA 2024 section), "ipub" (public institutions
# 2020), "occ" (census 2021 branch). An industry with no parts has no Italian source and stays null.
INDUSTRIES: dict[str, tuple[list[tuple[str, str]], str]] = {
    "agriculture": ([("occ", "A")], "Agricoltura, silvicoltura e pesca"),
    "mining": ([("asia", "B")], "Estrazione di minerali"),
    "manufacturing": ([("asia", "C")], "Attività manifatturiere"),
    "utilities": ([("asia", "D"), ("asia", "E")], "Energia, acqua e rifiuti"),
    "construction": ([("asia", "F")], "Costruzioni"),
    "retail": ([("asia", "G")], "Commercio all'ingrosso e al dettaglio"),
    "transportation": ([("asia", "H")], "Trasporto e magazzinaggio"),
    "accommodation": ([("asia", "I")], "Alloggio e ristorazione"),
    "information": ([("asia", "J")], "Informazione e comunicazione"),
    "finance": ([("asia", "K")], "Attività finanziarie e assicurative"),
    "real_estate": ([("asia", "L")], "Attività immobiliari"),
    "professional": ([("asia", "M")], "Attività professionali, scientifiche e tecniche"),
    "admin": ([("asia", "N")], "Noleggio, agenzie di viaggio, servizi di supporto"),
    "public_admin": ([], "Pubblica amministrazione e difesa"),
    "education": ([("asia", "P"), ("ipub", "P")], "Istruzione (privata e pubblica)"),
    "health": ([("asia", "Q"), ("ipub", "Q")], "Sanità e assistenza sociale (privata e pubblica)"),
    "arts": ([("asia", "R"), ("ipub", "R")], "Arte, intrattenimento e divertimento (privati e pubblici)"),
    "other": ([("asia", "S")], "Altre attività di servizi"),
}
INDUSTRY_NOTE = (
    "Agricoltura: " + CENS + ". Pubblica amministrazione: nessuna fonte comunale (null). Istruzione, sanità e arte: "
    + ASIA + ", più " + IPUB + ". Altri settori: " + ASIA + "."
)

# Value added by branch (conti economici territoriali): the ten provincial branches that add up to the total.
GDP_BRANCHES = {
    "A": ("agriculture", "Agricoltura, silvicoltura e pesca"),
    "BTE": ("industry", "Industria in senso stretto (estrazione, manifattura, energia, acqua e rifiuti)"),
    "F": ("construction", "Costruzioni"),
    "GTI": ("trade", "Commercio, trasporti, alloggio e ristorazione"),
    "J": ("information", "Informazione e comunicazione"),
    "K": ("finance", "Attività finanziarie e assicurative"),
    "L": ("real_estate", "Attività immobiliari"),
    "M_N": ("professional", "Attività professionali, scientifiche, tecniche e di supporto"),
    "OTQ": ("public", "Pubblica amministrazione, difesa, istruzione e sanità"),
    "RTU": ("arts_other", "Arte, intrattenimento e altri servizi"),
}
GDP_INDUSTRIES = {key: label for key, label in GDP_BRANCHES.values()}

YIELDS = [
    {
        "key": "food", "icon": "y-food", "emoji": "🌾", "label": "Cibo", "color": "#7fbf3f", "unit": "workers",
        "industries": ["agriculture"],
        "description": "Occupati in agricoltura, silvicoltura e pesca (sezione Ateco A), contati dove abitano: ISTAT, "
        "censimento permanente della popolazione 2021. È l'unica fonte comunale che conta l'agricoltura (il registro "
        "ASIA delle imprese la esclude).",
    },
    {
        "key": "production", "icon": "y-production", "emoji": "⚙️", "label": "Produzione", "color": "#d9823b",
        "unit": "workers", "industries": ["manufacturing", "construction", "mining"],
        "description": "Addetti delle imprese nella manifattura, nelle costruzioni e nell'estrazione di minerali "
        "(sezioni Ateco C, F, B), contati dove sta l'unità locale: ISTAT, registro ASIA 2024, addetti medi annui.",
    },
    {
        "key": "gold", "icon": "y-gold", "emoji": "💰", "label": "Oro", "color": "#f2c94c", "unit": "eur",
        "industries": [],
        "description": "Valore aggiunto ai prezzi base, a prezzi correnti, in euro: ISTAT, conti economici "
        "territoriali, anno 2023 (edizione dicembre 2025). ISTAT non pubblica il PIL per provincia: il valore aggiunto "
        "è il PIL meno le imposte nette sui prodotti. Per le città è il dato della provincia o città metropolitana.",
    },
    {
        "key": "science", "icon": "y-science", "emoji": "🔬", "label": "Scienza", "color": "#4fa3e0", "unit": "workers",
        "industries": ["professional", "information"],
        "description": "Addetti delle imprese nelle attività professionali, scientifiche e tecniche e "
        "nell'informazione e comunicazione (sezioni Ateco M e J): ISTAT, registro ASIA 2024.",
    },
    {
        "key": "culture", "icon": "y-culture", "emoji": "🎭", "label": "Cultura", "color": "#b07ce0", "unit": "workers",
        "industries": ["arts"],
        "description": "Addetti delle imprese nella sezione Ateco R (arte, intrattenimento, divertimento: ISTAT, "
        "registro ASIA 2024) più il personale in servizio delle istituzioni pubbliche nella stessa sezione (musei, "
        "biblioteche, teatri e impianti pubblici: ISTAT, registro delle istituzioni pubbliche 2020, l'ultimo pubblicato).",
    },
]


def yields_from(jobs: dict[str, float | None], gdp: float | None) -> dict[str, float | None]:
    out = {}
    for y in YIELDS:
        if y["key"] == "gold":
            out["gold"] = gdp
            continue
        vals = [jobs.get(k) for k in y["industries"]]
        out[y["key"]] = None if any(v is None for v in vals) else round(sum(vals))
    return out
