# Port di usaciv all'Italia: convenzioni

Questo repo nasce da usaciv di Andrej Karpathy (MIT). Il commit `39edc2d` è l'import intatto di
`https://karpathy.ai/usaciv/usaciv-source.zip` (SHA-256 `52b3b2c3…6314`, pubblicato il 26 novembre 2026).
L'obiettivo è una versione italiana 1:1: stesso frontend, stessi contratti dati (`docs/DATA_CONTRACTS.md`),
ogni numero preso da una fonte pubblica che la pipeline scarica da sola. La traccia seguita è il port
taiwanese (github.com/i-am-alvin/taiwanciv, `docs/PORTING.md`).

`git show 39edc2d:<percorso>` mostra qualsiasi file dell'originale.

## Unità della mappa

| usaciv | Italia | id nei file |
|---|---|---|
| state (48 + DC) | Regione (20) | `fips` = codice regione ISTAT a 2 cifre (`01` … `20`); `abbr` = sigla ISO 3166-2:IT (`21` Piemonte … oppure sigla breve, da fissare in fase 1); `name` = denominazione ISTAT |
| county (3.100+) | Comune (7.896 al 2024) | `geoid` = `PRO_COM_T`, codice comune ISTAT a 6 cifre come testo (`058091` Roma) |
| city / metro (CBSA) | Capoluogo maggiore (circa 25, regola in fase 2) | `id` = codice provincia o città metropolitana ISTAT (`COD_UTS`, 3 cifre); `counties` = i comuni di quella provincia o città metropolitana |
| nation | Italia, isole comprese | |

- **Si unisce per codice, mai per nome.** Se una fonte ha solo i nomi, si passa dall'interim dei confini ISTAT.
- **Una sola versione dei confini.** Tutti i dataset si riportano alla versione ISTAT scelta in fase 1. Fusioni e
  soppressioni di comuni tra versioni si risolvono con le tabelle di variazione ISTAT; `check` conta i non abbinati.
  Già visto in fase 0: il censimento permanente 2021 ha 7.904 codici comune, MEF 2024 e ASIA 2024 ne hanno 7.896.
- **Moneta**: euro, prezzi correnti. I campi e le unità che nell'originale dicono `usd` qui sono euro; il frontend
  li formatta in € (fase 5).
- **Nomi**: denominazioni ufficiali ISTAT, con la forma bilingue dove ISTAT la riporta (Bolzano/Bozen).

## Spazio della mappa

- `pipeline/core/geo.py`: proiezione Albers ad aree equivalenti centrata sull'Italia, ingrandita di un fattore
  `SCALE` (unità mappa per km reale), come nel port taiwanese. L'esagono resta di 25 unità mappa, quindi
  `HEX_KM = 25 / SCALE`.
- **Esagono di 3 km di raggio** (`SCALE` = 8,33), fissato in fase 1 misurando le due candidate:

  | | 3 km | 4 km |
  |---|---|---|
  | esagoni di terra italiana | 12.845 | 7.211 |
  | comuni con un esagono proprio | 5.642 (71%) | 4.343 (55%) |
  | comuni senza alcun punto di campionamento | 152 | 410 |
  | `world.json` (gzip) | 2,4 MB (336 kB) | 1,5 MB (238 kB) |
  | ridisegno completo, desktop | 96-124 ms (usaciv originale: 136-140 ms) | — |

  Il costo di disegno dipende dagli esagoni visibili, non da quelli totali; su telefono la mappa si naviga.
  `ITALIACIV_HEX_KM` permette di ricostruire con un'altra misura senza toccare il codice.
- Distanze e aree reali: lunghezze diviso `SCALE`, aree diviso `SCALE**2`.
- Sicilia, Sardegna e isole minori stanno nella finestra della mappa. `owner = -2` (terra estera) vale per Francia,
  Svizzera, Austria, Slovenia, San Marino, Città del Vaticano e la costa balcanica e nordafricana visibile.
- `pipeline/core/hexgrid.py` non si tocca.

## Sorgenti e builder

- Un modulo per fonte in `pipeline/sources/` (`fetch` + `process`, solo libreria standard). Ogni file grezzo passa da
  `self.download(...)` e finisce in `data/raw/<id>/` con URL e sha256 nel manifest.
- **Nessun numero scritto a mano.** Un elenco curato è ammesso solo per scegliere *quali* elementi mostrare, mai per i
  loro numeri o posizioni, e la regola di scelta va nel file di output. Se un dato non si può scaricare, il campo è
  `null` (mai `0`, mai una stima) oppure il livello si omette.
- I builder americani sono parcheggiati in `pipeline/build_us/` e i loro test in `tests_us/` (non girano: importano
  da `pipeline.build`). Per portarne uno: copiarlo in `pipeline/build/`, cambiare `REQUIRES` verso le fonti italiane,
  tenere il contratto di output, spostarne il test in `tests/`. In `pipeline/build/` restano `catalog`, `growth` e
  `yields`.
- Testi di regole e note (`rule`, `note`, `description`, Almanacco) descrivono quello che fa il codice italiano.
- Le fonti americane in `pipeline/sources/` si tolgono man mano che il loro builder viene sostituito.

## Rese

Decisione di Reds del 27 novembre 2026 (strada A, Oro dal valore aggiunto provinciale, fonti ISTAT preferite).
Fonti verificate scaricando i file lo stesso giorno, tutte dall'API SDMX di IstatData senza chiave.

| Resa | usaciv | Italia | Fonte |
|---|---|---|---|
| Cibo (`food`) | occupati in agricoltura, per residenza (ACS) | occupati sezione Ateco A, per residenza | ISTAT censimento permanente 2021, `DF_DCSS_EMPLP_2_COM` |
| Produzione (`production`) | occupati manifattura, costruzioni, estrazione | addetti sezioni B, C, F, per sede dell'unità locale | ISTAT registro ASIA unità locali 2024, `183_1163_DF_DICA_ASIAULP_TERRIFDATA_7` |
| Oro (`gold`) | PIL per contea (BEA) | valore aggiunto ai prezzi base, prezzi correnti, per provincia | ISTAT conti economici territoriali, `93_1227_DF_DCCN_TNA1_1` (2023, edizione dicembre 2025, 107 province) |
| Scienza (`science`) | occupati servizi professionali e informazione | addetti sezioni J e M | ASIA 2024 |
| Cultura (`culture`) | occupati arte, intrattenimento | addetti sezione R delle imprese (ASIA 2024) + personale in servizio sezione R delle istituzioni pubbliche | ISTAT registro istituzioni pubbliche 2020, `741_1099_DF_DICA_IPSTRULCOM_7` |

- **Oro**: l'Oro sta su città, regioni e nazione, e le città sono province, quindi basta il dato provinciale. Le
  branche del valore aggiunto (A … T) riempiono `gdp_by_industry`. È valore aggiunto, non PIL (ISTAT non pubblica il
  PIL per provincia): la differenza sono le imposte nette sui prodotti, e la `description` lo dice. I codici area sono
  NUTS3 nella versione ISTAT (`ITI43` Roma, `ITC45` Milano): la tabella di passaggio ai codici provincia si costruisce
  in fase 2 dalle tabelle ISTAT, con attenzione alla Sardegna.
- **Reddito MEF** (anno d'imposta 2024, per comune): diventa la lente reddito, non una resa.
- **Cultura**: ASIA conta solo le imprese, quindi lascia fuori musei statali e teatri pubblici. Il registro delle
  istituzioni pubbliche li aggiunge per comune e gruppo Ateco (90 arti, 91 musei e biblioteche, 93 sport). Pesa molto
  dove servono: Firenze 2.606 addetti ASIA nella sezione R + 2.261 pubblici (musei: 613 privati, 1.521 pubblici);
  Roma 21.247 + 5.788.

Limiti da dichiarare in legenda:

- ASIA esclude l'agricoltura (sezione A): per questo il Cibo viene dal censimento, che però raggruppa le altre
  sezioni in macrosettori (B-F, G+I, H+J, K-N, O-U) e non permette Scienza e Cultura.
- Le fonti contano in modo diverso: il censimento per residenza (2021), ASIA e istituzioni pubbliche per luogo di
  lavoro (2024 e 2020). Sulle città, che sono aggregati di provincia, la differenza tra residenza e lavoro si
  annulla quasi tutta; sulle lenti per singolo comune no.
- La parte pubblica della Cultura è del 2020: la rilevazione sulle istituzioni pubbliche non è annuale.

## Omessi di proposito

- **Livello militare** (`military.json`): omesso nella prima versione. Il frontend lo carica come `null` senza fare
  richieste: va aggiunta una lista `OMITTED_DATA` in `web/js/main.js` e `OMITTED` in `web/dev/trailer/stage.js`,
  come ha fatto il port taiwanese (in usaciv non esistono). Da fare in fase 4.

## Id tenuti, significato cambiato

`docs/DATA_CONTRACTS.md` descrive ancora il significato americano di alcuni campi. Gli id restano (il frontend ci si
collega); in Italia vogliono dire quanto segue. Ogni lente sostituita porta in lenses.json una `note` che lo dice.

| id | Significato in Italia | Fonte |
|---|---|---|
| `fips` (states) | codice regione ISTAT | `istat_confini` (fase 1) |
| `geoid` (counties) | `PRO_COM_T` | `istat_confini` (fase 1) |
| `cbsa` (counties) | codice della provincia o città metropolitana del comune, se è una città sulla mappa | |
| `gdp` / Oro | valore aggiunto ai prezzi base, prezzi correnti (euro), per provincia | `istat_conti_territoriali` (fase 2) |
| `gdp_by_industry` | valore aggiunto per branca Ateco | `istat_conti_territoriali` (fase 2) |
| `id` (cities) | codice ISTAT a 3 cifre della provincia, città metropolitana o libero consorzio (`COD_UTS`) | `istat_confini` |
| `metro` (cities) | `true` per le 14 città metropolitane (tipologia 3 dell'Elenco comuni ISTAT) | `istat_conti_territoriali` (elenco) |
| `capital` (cities) | la città di Roma | |
| `counties` (cities) | i comuni della provincia | `istat_confini` |
| `abbr` (states) | prime tre lettere del nome della regione (PIE, LOM…) | regola in `istat_confini.region_abbr` |
| `population` | residenti al 1° gennaio 2025 | `istat_popolazione` |
| `employed` | occupati residenti, censimento 2021 | `istat_occupati_2021` |
| `jobs` | addetti per settore: imprese ASIA 2024; agricoltura dal censimento 2021; istruzione, sanità, arte anche le istituzioni pubbliche 2020; pubblica amministrazione null | vedi `build/yields.py` |
| `median_income` | reddito complessivo IRPEF **medio** per contribuente (il MEF non pubblica la mediana) | `mef_redditi` |
| `home_value` (cities, states, nation; colonna di counties) | valore **medio** di compravendita delle abitazioni civili in stato normale, **€ per m²** (non un valore mediano, non il prezzo di un'abitazione). Punto medio dell'intervallo OMI di ogni zona, media delle zone pesata sui residenti 2021 delle sezioni di censimento che cadono in ciascuna; per provincia, regione e Italia stessa media sui residenti coperti. Null se nessun residente vive in una zona con valore | `ade_omi` + `istat_sezioni` (`build/omi.py`) |
| `median_rent` (cities, states, nation); `rent` (colonna di counties, id nuovo) | canone **medio** di locazione, **€ per m² al mese** (non una mediana, non l'affitto di un'abitazione); stesso metodo di `home_value`. In counties l'id è `rent` perché `median_rent` esiste solo nei profili economici | `ade_omi` + `istat_sezioni` |
| `omi_coverage` (colonna di counties, id nuovo) | quota 0..1 dei residenti del comune (censimento 2021) che vivono in una zona con il valore di compravendita | `build/omi.py` |
| `unemployment`, `rent_burden` | null: nessuna fonte comunale aperta e omogenea scelta | |
| `growth`, `pop_series` | residenti 2021 → 2025 sui confini 2025 | `istat_popolazione` + `istat_codici` |
| unità rese `eur` | l'Oro è in euro (l'originale `usd`) | |
| lente `income` | reddito complessivo IRPEF medio per contribuente, per comune (formato `usd` = moneta, mostrato in euro) | `mef_redditi` (fase 3) |
| lente `age` | età mediana dei residenti | `istat_popolazione` |
| lente `bachelors` | quota di laureati (titolo terziario) sui residenti di 25 anni e più, 2024 | `istat_istruzione` |
| lente `growth` (nuova) | variazione % dei residenti 2021 → 2025 (formato `float`, punti percentuali) | `istat_popolazione` |
| lenti `forest`, `farmland`, `developed` | quote WorldCover 2021 dell'esagono | `worldcover` |
| lente `home` | valore di compravendita OMI delle abitazioni civili, €/m² (formato `float`, unità `€/m²`, scala log) | `ade_omi` + `istat_sezioni` |
| lente e colonna `poverty` | **non un tasso di povertà**: quota dei contribuenti con reddito complessivo tra 0 e 10.000 € (MEF). Etichetta «Redditi bassi» | `mef_redditi` |
| famiglia di lenti `innovazione` (nuova) | in lenses.json `families`; le sue lenti (`hightech`, `startups`, `horizon`) portano `family`, `short`, `cite`: una voce sola nel menu, la misura si sceglie nella legenda. Mai sommate | `build/lenses.py`, `build/chain.py` |
| lente `startups` | **significato cambiato il 29/12/2026**: startup e PMI innovative ogni 10.000 residenti, del **comune** da 5.000 abitanti in su, della provincia sotto. Prima era sempre il tasso della provincia. I link `#lens=startups` restano validi | `registro_startup` |
| lente e campi `hightech`, `hightech_n`, `asia_n` (nuovi) | quota di addetti delle imprese nelle divisioni ad alta tecnologia di Eurostat, e i due conteggi | `istat_asia` (`build/hightech.py`) |
| lente `horizon`, campi `horizon_n`, `horizon_eur`, `horizon_pc`, `horizon_split` (nuovi) | partecipazioni, euro ed euro per residente di Horizon 2020 e Horizon Europe, e il dettaglio per programma e tipo di soggetto (formato `usd` = moneta, in euro) | `cordis_horizon` (`build/horizon.py`) |
| lenti americane assenti | `broadband`, `commute`, `homeownership`, `uninsured`, `faith`, `faith_tradition`, `amenities`, `disasters`, `veterans`: tolte (nessun equivalente scelto) | |

La tabella cresce fase per fase: ogni scelta su un id si registra qui nello stesso commit che la introduce.
