# Tasks: Lente Innovazione come catena di misure affiancate

**Input**: documenti in `specs/001-lente-innovazione/` (plan.md, spec.md, research.md, data-model.md,
contracts/web-data.md, quickstart.md)

**Tests**: richiesti (costituzione, principio VI). In ogni task il test si scrive prima e deve fallire.

## Regola di chiusura, uguale per ogni task

1. Test e `pipeline check` passano, senza FAIL nuovi.
2. `uv run python tests/verifica_comuni.py` torna su Roma, Milano, Latina, Fiumefreddo Bruzio e Ruffrè-Mendola.
3. Se il task cambia ciò che si vede: prova nel browser a 375 px, con schermata.
4. Un commit con i soli file del task; casella spuntata nello stesso commit. Mai push né deploy.

Formato: `[ID] [P?] [Story] descrizione`. `[P]` = può procedere in parallelo, su file diversi.

## Phase 1: Setup

- [X] T001 Salvare in `tests/fixtures/chain_baseline.json` l'impronta di partenza (valori delle lenti diverse da `startups` e colonne esistenti di `counties.json` tranne `innov`) e scrivere in `tests/test_chain.py` il test che le confronta con `web/data` (FR-018)
- [X] T002 Scrivere `tests/verifica_comuni.py`: ricalcola dai file grezzi, senza importare `pipeline/build/`, imprese innovative dei cinque comuni e le confronta con `web/data/counties.json`; esce con 1 se un numero non torna (SC-001)

## Phase 2: Foundational

- [X] T003 Portare la soglia a 5.000 in `pipeline/build/innovation.py`, con la funzione comune `comune_or_province(rate, province_rate, population)` che sceglie il valore secondo `Territory.population` e `Territory.rate_source` di data-model.md, test in `tests/test_innovation.py`; rigenerare i dati e aggiornare i ripieghi `|| 10000` in `web/js/ui/comunePanel.js`, `web/js/ext/cityView/screen.js` e `web/js/ext/advisors/views/innovation.js` (FR-007, FR-010)
- [X] T004 Creare `pipeline/build/hightech.py` con `HighTech.hightech_n`, `HighTech.asia_n` e `HighTech.hightech` come da data-model.md, per comune e per insieme di comuni; test in `tests/test_hightech.py` con divisione assente = 0, denominatore 0 = null e rapporto fra somme (FR-001, FR-009)

**Checkpoint**: soglia e misura nuova calcolate, sito ancora uguale a prima tranne la soglia.

## Phase 3: User Story 1 - Vedere la catena del proprio territorio (P1) 🎯 MVP

**Goal**: la scheda mostra le misure affiancate, con conteggio, provenienza del tasso e confronti.

**Independent Test**: aprire i cinque comuni a 375 px e confrontare con quickstart.md.

- [X] T005 [US1] Pubblicare `hightech_n`, `asia_n`, `hightech` in `pipeline/build/counties.py`, `pipeline/build/cities.py` (province e Italia) e `pipeline/build/states.py`; estendere il controllo delle colonne in `counties.py` e aggiungere l'alta tecnologia a `tests/verifica_comuni.py`
- [X] T006 [US1] Aggiungere a `pipeline/build/counties.py` il controllo su tutti i 7.896 comuni: nessun tasso della catena sotto i 5.000 abitanti, conteggi sempre presenti; test in `tests/test_chain.py`, che controlla anche che in `web/data` non compaiano campi con nomi o codici fiscali di imprese (SC-002, FR-004, FR-008)
- [ ] T007 [US1] Creare `web/js/ui/chain.js` (una funzione che disegna le righe della catena: tasso, conteggio, provenienza, provincia, regione, Italia, fonte e data) e usarla in `web/js/ui/comunePanel.js`; invariante in `tests/js/invariants.mjs` sui cinque comuni; stile in `web/css/style.css` (FR-003, FR-016)
- [ ] T008 [US1] Usare `web/js/ui/chain.js` anche per province e regioni in `web/js/ui/infoPanel.js` e nella sezione Innovazione di `web/js/ext/cityView/screen.js`, senza togliere distintivo e settori (FR-019)

**Checkpoint**: la scheda funziona da sola, con due misure.

## Phase 4: User Story 2 - Colorare la mappa con una misura alla volta (P1)

**Goal**: mappa sull'alta tecnologia, altre misure dalla legenda, limite sempre leggibile.

**Independent Test**: prove 1, 2, 3 e 6 di quickstart.md.

- [ ] T009 [US2] Aggiungere la lente `hightech` e la famiglia `innovazione` in `pipeline/build/lenses.py`, e portare `startups` al valore «comune o provincia», con `ChainMeasure.lens`, `ChainMeasure.source`, `ChainMeasure.note` e `ChainMeasure.higher_is` di data-model.md e testi di contracts/web-data.md; test in `tests/test_chain.py` (FR-012, FR-014)
- [ ] T010 [US2] Controllare in `pipeline/check.py` famiglie (id, predefinita esistente) e lunghezza delle note della catena; test in `tests/test_check.py`
- [ ] T011 [US2] Mostrare in `web/js/ui/lenses.js` una sola voce «Innovazione» nel menu e nella barra rapida; la voce apre la misura predefinita (FR-012)
- [ ] T012 [US2] Aggiungere alla legenda in `web/js/ui/lenses.js` il selettore delle misure della famiglia, toccabile col dito e da tastiera, con «Fondi europei: in arrivo» finché la lente `horizon` manca; stile in `web/css/style.css`; indirizzo `#lens=` aggiornato e link vecchio `#lens=startups` provato (FR-013)
- [ ] T013 [US2] Provare la legenda a 375 px in `web/css/style.css`: limite in al massimo tre righe, fonte e data visibili; provare anche a consigliere aperto (SC-004, FR-016)
- [ ] T014 [US2] Aggiungere a `tests/test_chain.py` il controllo che Benevento e Avellino non siano fra le prime dieci province per `HighTech.hightech` (SC-007)

**Checkpoint**: la lente si può pubblicare con due misure.

## Phase 5: User Story 3 - Confrontare province e regioni (P2)

**Goal**: misure affiancate nel consigliere, ordinabili una alla volta.

**Independent Test**: prova 5 di quickstart.md.

- [ ] T015 [US3] Aggiungere i campi dell'alta tecnologia in `web/js/ext/advisors/core/data.js` e la tabella «La catena» (province e regioni, una colonna per misura con il suo conteggio) in cima a `web/js/ext/advisors/views/innovation.js`; il selettore mappa del pannello usa le stesse misure (FR-002, FR-015)
- [ ] T016 [US3] Rivedere in `web/js/ext/advisors/views/innovation.js` testi e tabelle esistenti che ripetono la catena o citano i 10.000 abitanti, e provare il pannello a 375 px (FR-016)

## Phase 6: User Story 4 - Fondi europei per tipo di soggetto (P3)

**Goal**: terzo anello, con quota abbinata dichiarata.

**Independent Test**: totale Horizon 2020 entro il 2% dal dato ufficiale; almeno il 95% dei fondi in un comune.

- [ ] T017 [US4] Creare `pipeline/sources/cordis_horizon.py`: scarica i due archivi, legge `organization.csv`, applica `Participation.programme`, `Participation.kind`, `Participation.eur`, `Participation.counted` e `Participation.comune` di data-model.md e salva solo conteggi per comune, mai nomi di organizzazioni; registrarla in `pipeline/sources/__init__.py`; test in `tests/test_cordis_horizon.py` con righe inventate (nome inglese, sigla in coda, ruolo senza fondi, doppione, coordinate sbagliate ignorate, valore non numerico)
- [ ] T018 [US4] Aggiungere a `pipeline/sources/cordis_horizon.py` i blocchi su quota abbinata sotto il 95% e somma delle celle diversa dal totale, e la discordanza col CAP fra i dati di copertura; confrontare Horizon 2020 col dato ufficiale di research.md R4 e scrivere l'esito in `docs/fonte_cordis_verifica.md` (FR-006, FR-011, SC-003)

**Cancello**: se la quota abbinata è sotto il 95%, fermarsi e chiedere a Reds. La lente esce con due misure e la voce
«in arrivo»; T019–T021 non si fanno.

- [ ] T019 [US4] Creare `pipeline/build/horizon.py` con `Horizon.horizon_eur`, `Horizon.horizon_n`, `Horizon.horizon_pc`, `Horizon.split` e `Horizon.coverage` di data-model.md, scrivere `web/data/horizon.json` e registrarlo in `pipeline/build/__init__.py`; pubblicare i campi in `counties.py`, `cities.py`, `states.py`; test in `tests/test_horizon.py`; fondi aggiunti a `tests/verifica_comuni.py`
- [ ] T020 [US4] Aggiungere la lente `horizon` in `pipeline/build/lenses.py` (scala logaritmica, quota abbinata presa dai dati) e la colonna dei fondi nel consigliere, in `web/js/ext/advisors/core/data.js` e `web/js/ext/advisors/views/innovation.js`
- [ ] T021 [US4] Mostrare in `web/js/ui/chain.js` la riga dei fondi con il dettaglio per tipo di soggetto e programma, caricando `web/data/horizon.json` solo all'apertura della scheda; prova a 375 px su Milano e Latina (FR-005)

## Phase 7: Polish

- [ ] T022 Completare `LIMITI.md`, `FONTI.md`, `docs/LICENZE.md`, `docs/PORTING.md` e `docs/DATA_CONTRACTS.md`: soglia, sede legale, zeri, università escluse da ASIA, licenza vera di CORDIS, citazione della fonte ufficiale dei totali (FR-017, SC-005)
- [ ] T023 Eseguire tutto `specs/001-lente-innovazione/quickstart.md`, misurare il peso di `web/data/lenses.json` compresso e far rivedere il diff del branch a un sub-agente a contesto fresco; correggere i soli difetti veri (SC-006)
- [ ] T024 Chiudere `SPECKIT_DIARIO.md` con il verdetto e aggiornare `STATO.md`, `TASKS.md` e `DECISIONS.md` se ci sono

Nota: le fonti si scrivono nello stesso commit in cui entrano (T017 aggiorna `FONTI.md` e `docs/LICENZE.md`, T003 e
T009 `docs/PORTING.md`); T022 ricontrolla l'insieme.

## Dependencies & Execution Order

- T001, T002 → T003, T004 → US1 e US2 → US3 → US4 → chiusura.
- US2 usa i calcoli di T003 e T004, non le schede di US1: le due storie sono indipendenti.
- US4 dipende da US1 (scheda) e US2 (famiglia di lenti). Dentro US4 l'ordine è obbligato.

### In parallelo

Il lavoro si fa un task alla volta, per scelta di Reds. In teoria T001 con T002 e T003 con T004 toccano file diversi,
ma ogni task finisce con dati rigenerati e un commit: non si marcano `[P]`.

## Implementation Strategy

1. **MVP**: T001–T008, la scheda con due misure.
2. **Prima versione pubblicabile**: fino a T014, mappa e legenda.
3. **Consigliere**: T015–T016.
4. **Fondi europei**: T017–T021, con il cancello dopo T018.
5. **Chiusura**: T022–T024.
