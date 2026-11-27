# italiaciv

L'Italia vera disegnata come una mappa di strategia a esagoni, comune per comune, con ogni numero che rimanda
alla sua fonte pubblica. Port italiano di **usaciv** di Andrej Karpathy (licenza MIT).

Progetto di Venture Bottega, fatto per gioco: serve a far vedere cosa costruisce lo studio e come. Non è un
canale di vendita. Responsabile e revisore dei dati: Reds (Marco Rossi).

**Il piano completo, fase per fase, è in `docs/PIANO.md`. Leggilo prima di iniziare qualsiasi lavoro.**

## Decisioni prese (27 novembre 2026)

| Tema | Decisione |
|---|---|
| Nome | `italiaciv`, pubblicato su italiaciv.marcoreds.com (deciso il 27/11/2026; il piano prevedeva un sottodominio di dotlink.ai) |
| Lingua | Solo italiano. L'inglese si può aggiungere dopo il lancio |
| Città con banner | Capoluoghi maggiori. Regola proposta, da confermare con Reds: capoluoghi di regione più città metropolitane, circa 25 |
| Esagono | 3 o 4 km di raggio: si decide misurando in fase 1 |
| Livello militare | Omesso nella prima versione |
| Lenti DotLink | Gruppo aggiuntivo, firmato. Non sono sul percorso critico: la mappa esce anche senza |
| Lente rischio | Deve coprire tutta Italia prima del lancio |
| Repo | Questo repo: privato fino al lancio, poi pubblico con licenza MIT |
| Hosting | Sito statico su Vercel |

## Da dove si parte

- **Originale:** https://karpathy.ai/usaciv/ — sorgente in `usaciv-source.zip`, linkato dal `?` della mappa.
  Circa 14.000 righe di Python (pipeline, solo libreria standard) e 28.000 di JavaScript (ES modules e Canvas 2D,
  senza framework, senza npm, senza build).
- **Traccia per il port:** https://github.com/i-am-alvin/taiwanciv, in particolare `docs/PORTING.md`. È la ricetta
  già collaudata: stesso frontend, stessi formati dati, fonti sostituite.
- **Formati dati:** `docs/DATA_CONTRACTS.md` dell'originale. È il contratto tra pipeline e browser: si rispetta.

Il primo commit di questo repo è l'import intatto di usaciv, senza modifiche, come riferimento.

## Regole che non si discutono

1. **Dato mancante resta vuoto.** `null`, mai `0`, mai una stima. Dove una fonte non copre, la mappa lo dice.
2. **Nessun numero scritto a mano nel codice.** Ogni valore viene da un file scaricato dalla pipeline. Un elenco
   curato è ammesso solo per scegliere *quali* elementi mostrare (per esempio le meraviglie), mai per i loro numeri
   o posizioni, e la regola di scelta va scritta nel file di output.
3. **Si unisce per codice ISTAT, mai per nome.** Tutti i dataset si riportano a una sola versione dei confini.
4. **Niente codice dei repo privati qui dentro.** Da DotLink arrivano solo file di risultati, un valore per comune.
   Mai dati per singolo edificio.
5. **Ogni fonte ha licenza verificata** prima di entrare. Una fonte con licenza dubbia resta fuori.
6. **Si rispettano i contratti dati dell'originale.** Gli id dei campi restano, si cambia il significato e lo si
   documenta in `docs/PORTING.md`, come ha fatto il port taiwanese.
7. **Flusso unico:** fonte → `data/interim` → builder → `web/data`. Le fonti non sanno nulla di esagoni o interfaccia.
8. **`pipeline check` è il cancello.** Un FAIL blocca. Ogni modulo nuovo ha il suo test.
9. **Niente del marchio del gioco.** Grafica solo dal codice MIT, dichiarazione di non affiliazione mantenuta,
   crediti a Karpathy sempre visibili.

## Come lavorare

- Una fase alla volta, nell'ordine di `docs/PIANO.md`. Una fase si chiude solo quando il suo criterio di uscita è
  verificato eseguendo, non a occhio.
- A fine fase: fermati, riassumi a Reds cosa è stato fatto, cosa è stato verificato e come, cosa resta aperto.
  Aspetta il suo ok prima della fase successiva.
- Se una fonte non esiste al livello comunale o ha una licenza che non va, non improvvisare un sostituto: segnala
  e proponi alternative.
- Commit piccoli, uno per modulo. Messaggi in italiano.
- Aggiorna `docs/PORTING.md` e `docs/LICENZE.md` nello stesso commit in cui cambi una fonte.

## Comandi

```bash
uv run python -m pipeline serve              # http://127.0.0.1:8765
uv run python -m pipeline list               # fonti e builder, in ordine di build
uv run python -m pipeline fetch [fonte …]    # scarica i file grezzi (con cache)
uv run python -m pipeline process [fonte …]  # grezzi → data/interim/<fonte>.json
uv run python -m pipeline build [builder …]  # interim → web/data
uv run python -m pipeline check              # valida web/data, esce con 1 se c'è un FAIL
uv run python -m pipeline all                # tutto in sequenza
uv run python -m unittest discover -s tests  # test
```

## Struttura

```
pipeline/
  core/      download con manifest di provenienza, classe Source, proiezione (geo.py), griglia (hexgrid.py)
  sources/   un modulo per fonte: fetch() e process()
  build/     builder che portano le fonti sugli esagoni → web/data/*.json
  check.py   validazione e rapporto di qualità
tests/
web/
  js/        main.js, render/, ui/, app/, ext/ (scheda città, consiglieri, livelli)
  data/      i JSON che il browser carica
docs/        DATA_CONTRACTS.md, PORTING.md, LICENZE.md, PIANO.md
```

## Repo DotLink collegati

Sono su Venture-Bottega. Servono come fonte di dati già calcolati, non come codice da copiare.

| Repo | Visibilità | Cosa serve da lì |
|---|---|---|
| `solar-prospect` | Privato | Punteggi solari per comune, confini comunali |
| `UrbanProspect` | Privato | Prospect Score, prezzi OMI, infrastrutture per comune |
| `RiskAnalytics` | Pubblico | Punteggi di rischio, oggi solo 4 regioni |

In `solar-prospect` le modifiche passano dal flusso GSD descritto nel suo `CLAUDE.md`. I dettagli dei file e dei
campi sono in `docs/PIANO.md`, sezione "Dati DotLink".
