"""Official unemployment rate of Italy from the labour force survey (RCFL), via Eurostat ``une_rt_a``.

The map's unemployment comes from the ISTAT permanent census (``istat_lavoro``), the only source down to the
municipality; the national rate everyone quotes is the labour force survey's, a different survey with a different
definition (ages 15-74, ILO criteria, yearly average). This source carries that one number per year so the interface
can show both side by side. Eurostat publishes ISTAT's survey harmonised (dataset ``une_rt_a``: unemployment by sex and
age, annual; age 15-74, both sexes, % of the active population) and, unlike esploradati.istat.it, does not ban an
address after a few requests.
"""

from __future__ import annotations

import json

from ..core.source import Source, SourceInfo

URL = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/une_rt_a"
       "?format=JSON&geo=IT&age=Y15-74&sex=T&unit=PC_ACT&sinceTimePeriod=2018&lang=EN")
FILE = "une_rt_a_IT.json"


def read_rates(doc: dict) -> dict[str, float]:
    """year → rate as a fraction (6.5 % → 0.065)."""
    index = doc["dimension"]["time"]["category"]["index"]
    values = doc["value"]
    out = {}
    for year, pos in index.items():
        v = values.get(str(pos))
        if v is not None:
            out[year] = round(v / 100, 4)
    return out


class EurostatDisoccupazione(Source):
    info = SourceInfo(
        id="eurostat_disoccupazione",
        title="Tasso di disoccupazione annuale dell'Italia, indagine sulle forze di lavoro (Eurostat une_rt_a)",
        publisher="Eurostat, su dati ISTAT (Rilevazione sulle forze di lavoro)",
        homepage="https://ec.europa.eu/eurostat/databrowser/view/une_rt_a/default/table",
        license="CC BY 4.0 (Decisione 2011/833/UE; ec.europa.eu/eurostat/help/copyright-notice): riuso libero "
                "citando la fonte. Fonte: Eurostat",
        description="Tasso di disoccupazione 15-74 anni, Italia, media annua dell'indagine sulle forze di lavoro. È "
        "il dato nazionale ufficiale: si mostra accanto a quello del censimento permanente usato sulla mappa, che è "
        "una misura diversa.",
        used_for=["Confronto nazionale accanto alla disoccupazione del censimento"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force)

    def process(self):
        doc = json.loads((self.raw_dir / FILE).read_text(encoding="utf-8"))
        rates = read_rates(doc)
        if not rates:
            raise ValueError("une_rt_a: nessun valore per l'Italia")
        return {
            "vintage": f"Eurostat une_rt_a (ISTAT, forze di lavoro), aggiornato {doc.get('updated', '')[:10]}",
            "_files": [FILE],
            "updated": doc.get("updated"),
            "rates": rates,
        }
