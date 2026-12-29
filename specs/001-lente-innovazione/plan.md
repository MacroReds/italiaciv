# Implementation Plan: Lente Innovazione come catena di misure affiancate

**Branch**: `feature/lente-innovazione-speckit` | **Date**: 2026-12-29 | **Spec**: [spec.md](./spec.md)

## Summary

La lente Innovazione passa da un numero solo a tre misure affiancate: addetti ad alta tecnologia (ISTAT ASIA,
predefinita), imprese innovative (Registro) e fondi europei Horizon (CORDIS). Sopra i 5.000 abitanti vale il tasso
del comune, sotto quello della provincia.

Si riusa quasi tutto: le tre misure sono tre lenti normali di `lenses.json`, legate da una **famiglia**; il link
condiviso usa la chiave `lens=` che c'è già. Di nuovo ci sono una fonte (`cordis_horizon`), un modulo di calcolo per
l'alta tecnologia, un file piccolo per il dettaglio dei fondi per comune e il selettore nella legenda.

## Technical Context

**Language/Version**: Python 3 con sola libreria standard (via `uv`); JavaScript ES modules

**Primary Dependencies**: nessuna, per regola del progetto

**Storage**: file. `data/raw` e `data/interim` (fuori da git), `web/data/*.json` (pubblicati)

**Testing**: `unittest` per la pipeline, `tests/js/invariants.mjs` per il frontend, `pipeline check` come cancello

**Target Platform**: sito statico su Vercel, browser di telefono e computer

**Project Type**: pipeline di dati più sito statico, un solo repo

**Performance Goals**: `lenses.json` compresso cresce al massimo di 80 KB (oggi 293 KB); il dettaglio CORDIS per
comune si carica solo quando si apre una scheda

**Constraints**: 375 px senza scorrimento orizzontale; limite della misura leggibile in tre righe; nessuna chiave;
altre lenti invariate

**Scale/Scope**: 7.896 comuni (2.374 da 5.000 abitanti in su), 107 province, 20 regioni, 31.516 righe CORDIS italiane

Nessun punto resta da chiarire: le scelte e le misure fatte sui file veri sono in [research.md](./research.md).

## Constitution Check

| Principio | Esito | Come |
|---|---|---|
| I. Fonte, data, licenza | Passa, con una precisazione | CORDIS: i metadati ufficiali dicono «Commission reuse notice» (Decisione 2011/833/UE), non CC BY 4.0. Riuso consentito citando la fonte: si scrive la licenza vera ([R3](./research.md#r3-licenza-di-cordis)) |
| II. Limiti dichiarati | Passa | Il limite sta in `note`, l'unico testo della legenda visibile sul telefono (`desc` lì è nascosto) |
| III. Comuni piccoli | Passa | Una sola soglia nel codice, 5.000; sotto, provincia. Nessun indice composto |
| IV. Gratis, senza chiavi | Passa | I due archivi CORDIS si scaricano senza registrazione |
| V. Mobile first | Passa | Ogni task di interfaccia si chiude con la prova a 375 px |
| VI. Verifica eseguendo | Passa, con un'eccezione prevista | CORDIS non ha il codice ISTAT: abbinamento per nome, quota misurata 98,9% dei fondi |

Ricontrollo dopo il disegno: nessuna violazione da giustificare.

## Project Structure

### Documentation (this feature)

```text
specs/001-lente-innovazione/
├── spec.md
├── plan.md
├── research.md                      # scelte e misure fatte sui file veri
├── data-model.md                    # campi, denominatori, regole
├── contracts/web-data.md            # cosa cambia nei JSON pubblicati e nell'indirizzo
├── quickstart.md                    # come si verifica
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
pipeline/
  sources/cordis_horizon.py          # NUOVO: scarica e conta, per comune
  sources/registro_startup.py        # solo lettura: si riusano norm() e Index
  build/innovation.py                # soglia a 5.000, valore «comune o provincia»
  build/hightech.py                  # NUOVO: addetti ad alta tecnologia
  build/horizon.py                   # NUOVO: fondi per territorio e horizon.json
  build/lenses.py                    # tre lenti e la famiglia «innovazione»
  build/counties.py, cities.py, states.py   # campi nuovi
  check.py                           # controlli della catena
tests/
  test_hightech.py, test_cordis_horizon.py, test_horizon.py, test_chain.py   # NUOVI
  test_innovation.py, js/invariants.mjs                                      # estesi
  verifica_comuni.py                 # NUOVO: ricalcola i cinque comuni dai file grezzi
web/
  js/ui/chain.js                     # NUOVO: le righe della catena, usate da tutte le schede
  js/ui/lenses.js                    # una voce per famiglia, selettore nella legenda
  js/ui/comunePanel.js, infoPanel.js
  js/ext/cityView/screen.js, js/ext/advisors/views/innovation.js, js/ext/advisors/core/data.js
  css/style.css
  data/                              # rigenerati; horizon.json NUOVO
LIMITI.md, FONTI.md, docs/LICENZE.md, docs/PORTING.md, docs/DATA_CONTRACTS.md
```

**Structure Decision**: struttura esistente. La fonte non sa nulla di esagoni; i calcoli per territorio stanno in un
modulo per misura; una sola funzione disegna la catena in tutte le schede.

## Rischi

1. **Soglia a 5.000 e Registro.** 104 comuni su 1.172 fra 5.000 e 10.000 abitanti superano la media italiana con una,
   due o tre imprese. La soglia resta quella decisa da Reds; i conteggi accanto al tasso lo rendono visibile
   ([R5](./research.md#r5-effetto-della-soglia-a-5000)).
2. **Una fabbrica può fare un comune.** Sovicille ha il 48% di addetti ad alta tecnologia. È un dato vero, e il
   limite lo dice.
3. **CORDIS aggiorna i file allo stesso indirizzo.** L'edizione si legge dalla data dentro l'archivio, e il manifest
   conserva l'impronta.
4. **Altre sessioni lavorano nella stessa cartella.** Si committano solo i file del task.

## Complexity Tracking

Nessuna violazione.
