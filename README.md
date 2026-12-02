# italiaciv: l'Italia come una mappa di strategia, costruita da dati veri

**Online: [italiaciv.marcoreds.com](https://italiaciv.marcoreds.com)**
· Porting italiano di **[usaciv](https://karpathy.ai/usaciv)** di Andrej Karpathy (licenza MIT).

![L'Italia disegnata come una mappa di strategia a turni: terreno a esagoni, rilievo, nomi delle regioni e i banner delle città](docs/images/hero.jpg)

> **🇬🇧 In English.** italiaciv draws the real Italy as a turn-based strategy map: 12,856 land hexes of 3 km,
> 20 regions, 107 provinces and 7,896 municipalities. Every number links to its public source, date and licence,
> from ISTAT, MEF, Agenzia delle Entrate (OMI property values), Eurostat and OpenStreetMap. It is an Italian port of
> Andrej Karpathy's [usaciv](https://karpathy.ai/usaciv): a static site (ES modules and Canvas 2D, no framework, no
> build) fed by a small standard-library Python pipeline. The interface is in Italian; the map speaks for itself.
> Listed on [EarthCiv](https://earthciv.org/?country=it). Try it at
> **[italiaciv.marcoreds.com](https://italiaciv.marcoreds.com)**; the full documentation below is in Italian.

Un visualizzatore, non un gioco. Disegna l'Italia **vera** come la mappa di un gioco di strategia a turni:

- il terreno a esagoni viene dalla quota e dalla copertura del suolo;
- le 107 città (province e città metropolitane) hanno le rese calcolate da addetti, occupati e valore aggiunto;
- sugli esagoni ci sono strade, ferrovie, porti, aeroporti, centrali elettriche, siti UNESCO, parchi nazionali e
  università;
- lenti, una Vista città e un consiglio di consiglieri servono a leggere i dati.

**Ogni numero rimanda alla sua fonte pubblica** nell'Almanacco dell'app (il libro in alto a destra).

È un sito statico: ES modules e Canvas 2D, senza framework, senza npm, senza build. I dati li prepara una piccola
pipeline Python che usa solo la libreria standard, da download pubblici che non chiedono chiavi. L'unica eccezione
è la fornitura OMI dell'Agenzia delle Entrate: si scarica a mano dall'area riservata, vedi sotto.

<table>
  <tr>
    <td><img src="docs/images/nord.jpg" alt="Il Nord a zoom medio: la pianura padana a coltivi, i laghi lombardi, le Prealpi e i banner di Torino, Milano, Bergamo, Brescia, Verona, Padova e Bologna"></td>
    <td><img src="docs/images/napoli.jpg" alt="Il golfo di Napoli da vicino: Napoli, Caserta, Salerno, Avellino, le isole del golfo, strade e ferrovie"></td>
  </tr>
  <tr>
    <td><img src="docs/images/alpi.jpg" alt="Le Alpi orientali: le Dolomiti innevate intorno a Bolzano e Trento, il lago di Garda e la pianura veneta"></td>
    <td><img src="docs/images/lente-case.jpg" alt="La lente Valore delle case: ogni esagono colorato dal valore delle abitazioni in euro al metro quadro"></td>
  </tr>
</table>

## Cosa c'è

- **La mappa.** 12.856 esagoni di terra da 3 km, con rilievo (ETOPO), coltivi, boschi, pascoli e costruito
  (ESA WorldCover), coste, laghi, fiumi, isole minori. I confini sono quelli ISTAT al 1° gennaio 2025: 20 regioni,
  107 province e città metropolitane, 7.896 comuni.
- **Le rese.** La barra in alto e i banner mostrano Cibo, Produzione, Oro, Scienza e Cultura:
  - **Cibo:** occupati in agricoltura (censimento 2021);
  - **Produzione:** addetti di industria e costruzioni (registro ASIA 2024);
  - **Oro:** valore aggiunto provinciale ISTAT in euro (il PIL provinciale non esiste);
  - **Scienza:** addetti di informatica, ricerca e servizi professionali;
  - **Cultura:** addetti di arte e spettacolo, più il personale pubblico del settore.
- **Infrastrutture.** Autostrade, strade principali e ferrovie, 55 porti (traffico ISTAT) e 43 aeroporti
  (passeggeri ISTAT). Si accendono e spengono dal menu **Mappa**.
- **Risorse e meraviglie.** 143 centrali elettriche sopra i 50 MW (OpenStreetMap), 61 siti UNESCO, 24 parchi
  nazionali e 20 università.
- **Lenti.** Colorano ogni esagono per densità, età, crescita, stranieri, reddito, redditi bassi, valore delle case,
  laureati, boschi, coltivi e costruito. La legenda è un istogramma su cui si può selezionare un intervallo, e
  dichiara i limiti del dato.
- **Vista città.** Si apre cliccando una città: i **cittadini** come figure (settore in cui lavorano, età, studi,
  cittadinanza), popolazione e sua serie, rese, settori in cui lavorano le persone,
  valore aggiunto, reddito, valore delle case, affitti, disoccupazione, i **distretti** (in cosa è
  specializzata davvero: Prato il tessile, Fermo le scarpe, Modena la ceramica) e i comuni della provincia.
- **Consiglieri.** Pannelli di analisi collegati alla mappa nei due sensi. L'**Esploratore** trasforma ogni colonna
  di regioni, città o comuni in una tabella e in un grafico a dispersione.
- **Condivisione.** Ogni vista ha il suo link (nell'hash dell'URL); `/` per cercare, `?` per l'aiuto. Funziona anche
  sul telefono.
- **Strumenti di sviluppo.**
  - `/dev/art.html` è la galleria di tutti gli elementi grafici.
  - `/dev/trailer.html` genera nel browser il trailer di 30 secondi in MP4.

## Avvio rapido

Serve [uv](https://docs.astral.sh/uv/). Python e le dipendenze sono solo la libreria standard.

```bash
uv run python -m pipeline all      # scarica, elabora, costruisce e controlla tutto
uv run python -m pipeline serve    # http://127.0.0.1:8765
```

Altri comandi:

```bash
uv run python -m pipeline fetch istat_popolazione       # scarica una fonte (in cache in data/raw/)
uv run python -m pipeline process istat_popolazione     # la riduce a JSON pulito in data/interim/
uv run python -m pipeline build cities lenses catalog   # costruisce i file di web/data/
uv run python -m pipeline check                         # il cancello: ogni FAIL esce con 1
uv run python -m pipeline.copertura                     # 20 regioni, 107 province, 7.896 comuni, tutte le fonti
uv run python -m unittest discover -s tests             # i test
```

**Le due fonti scaricate a mano.**

- **OMI** (`data/raw/ade_omi/omi_2026_1.zip`). Va chiesta dall'area riservata dell'Agenzia delle Entrate, voce
  "Forniture dati OMI": quotazioni Italia in CSV più i perimetri KML delle zone dello stesso semestre. Il nome del
  file scaricato contiene il codice fiscale di chi lo scarica: va rinominato.
- **Disoccupazione** (`data/raw/istat_lavoro/`). Il server ISTAT dei dati (esploradati) blocca un indirizzo dopo
  poche richieste ripetute: va scaricata con una richiesta sola, anche dal browser. L'URL esatto è nel manifest e in
  `pipeline/sources/istat_lavoro.py`.

**Certificati.** Su macOS Python non riconosce la radice del certificato di istat.it; la pipeline costruisce da sola
`.certs/roots.pem` dalle radici di sistema e lo usa.

## Come funziona

```
fonte (pipeline/sources) → data/raw/ → data/interim/*.json → builder (pipeline/build) → web/data/*.json → web/
```

- **Le fonti** non sanno nulla di esagoni o interfaccia: ognuna trasforma i file di un editore in JSON ordinato e
  registra URL, sha256, dimensione e data di ogni download in un manifest.
- **I builder** portano i dati sulla griglia di esagoni (proiezione equivalente di Albers centrata sull'Italia).
  Uniscono i dati **per codice ISTAT, mai per nome**. I codici comunali degli anni precedenti si riportano al 2025
  con `istat_codici`.
- **`catalog`** scrive `web/data/sources.json` dalle fonti e dai manifest: da lì nascono l'Almanacco e `FONTI.md`.
- **`check`** è il cancello: ogni riga è PASS, NOTE, WARN o FAIL, e un FAIL ferma tutto.

L'architettura è spiegata con un diagramma in [docs/italiaciv_Architettura_v1.html](docs/italiaciv_Architettura_v1.html).

## Fonti

Le principali (l'elenco completo, file per file con URL e data, è in [FONTI.md](FONTI.md)):

| Editore | Dati |
|---|---|
| ISTAT | confini 2025, popolazione 2021-2025, stranieri, istruzione, censimento permanente (occupati 2021, disoccupazione 2024), registro ASIA 2024, istituzioni pubbliche, conti territoriali, sezioni di censimento 2021, porti, aeroporti |
| MEF, Dipartimento delle Finanze | redditi IRPEF per comune, anno d'imposta 2024 |
| Agenzia delle Entrate, OMI | quotazioni immobiliari e perimetri delle zone, 1° semestre 2026 |
| MUR, Ufficio Statistica | atenei e iscritti |
| OpenStreetMap | strade, ferrovie, centrali elettriche |
| Wikidata | siti UNESCO, parchi nazionali, posizioni dei porti |
| OurAirports | posizioni degli aeroporti |
| NOAA ETOPO 2022, ESA WorldCover 2021, Natural Earth | rilievo, copertura del suolo, paesi vicini, laghi e fiumi |

Le licenze, verificate una per una, e le fonti escluse con il motivo sono in [docs/LICENZE.md](docs/LICENZE.md).

## Come leggere la mappa con onestà

- **Le rese sono nomi dati a numeri veri.** L'Oro è valore aggiunto in euro; Cibo, Produzione, Scienza e Cultura sono
  conteggi di persone che lavorano in quei settori. Non sono punteggi.
- **Le posizioni sono schematiche.** Un esagono copre circa 23 km² e mostra il territorio che copre. 152 comuni
  minuscoli non hanno un esagono tutto loro e stanno nell'esagono vicino.
- **Un dato che manca resta mancante:** è `null`, mai 0. Dove un editore oscura un valore, la mappa lo dice.
- **Alcuni nomi dell'originale americano hanno un significato diverso**, sempre dichiarato:
  - «reddito» è il reddito IRPEF **medio** per contribuente, non la mediana delle famiglie;
  - «valore delle case» e «affitto» sono **€ al m²** OMI, non prezzi per abitazione;
  - «redditi bassi» è la quota di contribuenti sotto 10.000 € dichiarati. **Non è un tasso di povertà**, che per
    comune in Italia non esiste, ed è alta anche nei comuni di frontalieri sul confine svizzero.
- **La disoccupazione è quella del censimento permanente**, l'unica fonte per ogni comune: è una stima, molto incerta
  nei comuni piccoli, e misura cosa diversa dal tasso ufficiale dell'indagine sulle forze di lavoro (6,5% nel 2024
  contro il 7,15% del censimento), che l'app mostra accanto.
- **Le scelte sono regole, non opinioni.** Città, meraviglie e centrali sono scelte con regole scritte nel codice.
- **Tutti i limiti sono scritti in [LIMITI.md](LIMITI.md)**, con il motivo: cosa manca, cosa è approssimato e cosa è
  stato escluso.

## Crediti e licenze

**Codice.** È un fork di [usaciv](https://karpathy.ai/usaciv) di **Andrej Karpathy**, rilasciato con licenza MIT (vedi
[LICENSE](LICENSE)); il porting italiano mantiene la stessa licenza, © 2026 Marco Rossi per le modifiche. La licenza riguarda solo il codice, non i dati.

**Dati.** Ogni fonte ha la sua licenza, elencata in [docs/LICENZE.md](docs/LICENZE.md).

- **CC BY.** I dati ISTAT, Agenzia delle Entrate (OMI) ed ESA WorldCover sono CC BY 4.0; quelli MEF CC BY 3.0 IT. Chi
  li riusa deve citarne la fonte: «Fonte: Istat», «Agenzia delle Entrate – OMI», «MEF - Dipartimento delle Finanze».
- **ODbL.** I file derivati da OpenStreetMap (`infrastructure.json`, `resources.json`) sono distribuiti con licenza
  ODbL 1.0: © OpenStreetMap contributors.
- **Liberi.** Wikidata, ETOPO, Natural Earth e OurAirports sono CC0 o pubblico dominio.

L'aspetto si ispira ai giochi di strategia a turni, ma ogni glifo, icona e texture è originale e disegnato in codice,
ereditato da usaciv. Il progetto non è affiliato né approvato da alcun editore di videogiochi.

## Idee

- Le lenti di DotLink: potenziale solare, mercato immobiliare, rischio naturale su tutta Italia.
- Il livello dell'originale non ancora portato: le rotte commerciali (vedi [LIMITI.md](LIMITI.md)).
- Un cursore del tempo: la popolazione annuale dal 2021 è già in `cities.json`.

Fork ed esperimenti sono benvenuti.
