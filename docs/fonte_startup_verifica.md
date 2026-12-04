# Startup e PMI innovative: verifica della fonte (4 dicembre 2026)

Domanda di Marco: si possono mettere sulla mappa le startup e le PMI innovative del registro delle imprese?
Risposta breve: **sì, ma solo come conteggi** (per comune, provincia, settore), citando la fonte, e senza
pubblicare l'elenco delle imprese né il file grezzo nel repo.

## 1. La fonte nazionale: startup.registroimprese.it (InfoCamere per il MIMIT)

- Il portale dichiara **11.582 startup innovative** in Italia (conteggio per regione in home, dicembre 2026).
- **Elenco settimanale** (`/isin/report?fileId=startup.zip`, e `incubatori.zip`): il server risponde con una pagina
  «Identificazione del browser non riuscita… dimostrare di essere un umano». **Non si scarica in automatico** e non
  si aggira il controllo: va scaricato a mano da un browser (come la fornitura OMI), da Marco.
- **API** (stessi dati, via web service): si chiedono con un modulo firmato digitalmente e inviato via PEC a
  `startup@pec.infocamere.it`. Condizioni d'uso (`CondUso_v2.pdf`, salvato in `data/raw/registro_startup/`):
  - art. 2.1: il servizio dà i dati dichiarati dal legale rappresentante **più denominazione, comune e codice fiscale**;
  - art. **3.2: «è espressamente vietata la rivendita, la distribuzione, la riproduzione e la diffusione delle
    informazioni acquisite»**;
  - art. **3.3: «L'Utente può rappresentare i dati nel proprio sito solo citando espressamente la fonte
    startup.registroimprese.it»**.
- Per l'elenco settimanale scaricato dal sito **non ho trovato una licenza scritta** (nessuna CC BY, nessuna IODL).

**Lettura prudente** (non è un parere legale): rappresentare i dati sulla mappa, citando la fonte, è ammesso;
ridistribuire l'elenco no. Quindi:
- sul sito vanno **solo aggregati** (numero di startup per comune, per provincia, per settore ATECO, quote
  femminili/giovanili), non l'elenco impresa per impresa con nomi e codici fiscali;
- il file grezzo resta in `data/raw/` (già escluso da git) e **non va su GitHub**;
- nell'Almanacco: «Fonte: startup.registroimprese.it (InfoCamere – MIMIT), elenco del GG/MM/AAAA».
- Se si vuole la certezza, la si chiede a InfoCamere: è la strada pulita, e serve comunque per le API.

## 2. La fonte aperta ma parziale: Unioncamere open government (CC BY 4.0)

Su dati.gov.it alcune camere di commercio pubblicano il loro elenco in **CC BY 4.0**, già anonimizzato (niente
denominazione né codice fiscale): Catania-Ragusa-Siracusa (dicembre 2025), Alto Piemonte (maggio 2025),
Como-Lecco (2024); Milano-Monza-Lodi e Roma solo come conteggi per settore. **Non copre l'Italia**: utile come
campione e controllo, non come fonte della lente.

## 3. I campi (dal file CC BY di Catania-Ragusa, 167 startup, tracciato del registro)

`nat.giuridica; pv; Codice_Provincia_Istat; Codice_Comune_Istat; comune; data iscrizione alla sezione delle startup;
data iscrizione al Registro Imprese; data inizio dell'esercizio effettivo dell'attività; ateco 2007; settore;
attività; classe di produzione ultimo anno; classe di addetti ultimo anno; impresa a vocazione sociale; impresa ad
alto valore tecnologico in ambito energetico; classe di capitale; 1°/2°/3° req.; data dichiarazione; prevalenza
femminile; prevalenza giovanile; prevalenza straniera; data costituzione`

Verifiche sul campione:
- **codice comune ISTAT**: 161 su 167 combaciano coi confini 2025 della mappa; gli altri 6 per uno zero iniziale perso
  (`87004` = Acireale) o un codice vuoto (Ragalna): si recuperano col nome del comune;
- **settore e ATECO** ci sono sempre: J (informatica) 80, M (ricerca e professioni) 45, C (manifattura) 12…
  → si possono calcolare i «distretti delle startup» come per le imprese ASIA;
- **addetti e produzione** sono classi (A, B, C…), spesso vuote (addetti vuoti in 93 casi su 167): vanno bene per
  contare, non per sommare;
- **prevalenza femminile/giovanile/straniera** presente quasi sempre (vuota in 9 casi).

Il file nazionale dal portale ha in più **denominazione e codice fiscale**: per la mappa non servono.

## 4. Cosa manca: chi le ha finanziate

Il registro **non dice chi ha investito**. I fondi pubblici sì (Smart&Start Invitalia, OpenCoesione, in open
data per comune); il venture capital privato no (Crunchbase, Dealroom: a licenza).

## 5. Il file nazionale (scaricato a mano da Marco il 4/12/2026)

`data/raw/registro_startup/2026-12-04/`: `startup.zip` → `startup_30112026.csv` (elenco al **30/11/2026**, cp1252,
separatore `|`, campi con spazi di riempimento) + `startup.xls` + `startup.pdf`. Fuori da git.

- **11.582 righe**, una per startup: torna col totale del portale.
- Campi: `denominazione | nat.giuridica | codice fiscale | pv | comune | date iscrizione/inizio | ateco 2025 | settore |
  attività | sito internet | regione | sezione attività | classe addetti | classe val.prod. | alto valore tecnologico |
  vocazione sociale | classe cap.sociale | spese in ricerca e sviluppo | forza lavoro con titoli | possesso di brevetti |
  data dichiarazione | prevalenza femminile | prevalenza giovanile | prevalenza straniera`.
- **Niente codice comune ISTAT** (a differenza dei file Unioncamere): il comune si abbina per sigla di provincia +
  nome. Con le parti dei nomi bilingui (Bolzano/Bozen) e due alias (Reggio Emilia, Reggio Calabria) si abbinano
  **11.569 su 11.582 (99,9%)**, in 1.793 comuni. Restano 13: sedi all'estero scritte nel campo comune (Tallinn,
  Amsterdam, Boston, Parigi, Sofia), San Teodoro (NU, ora in Gallura), Savogna d'Isonzo (nome bilingue col trattino).
- **ATECO 2025**, non 2007: le sezioni cambiano lettera (l'informatica è **K**, non J; le professioni sono **N**).
  Per i distretti delle startup va usata una tavola di raccordo, o si confrontano solo startup con startup.
- Sezioni: informatica e telecomunicazioni (K) 6.761, professioni scientifiche e tecniche (N) 2.488, manifattura (C)
  1.081, editoria e media (J) 323, commercio 216.
- Classe addetti vuota in 7.407 casi su 11.582: le startup senza dipendenti sono la maggioranza.
- Prevalenza femminile (forte, esclusiva o maggioritaria) 1.519; giovanile 1.894; alto valore tecnologico in ambito
  energetico 1.761; sito internet indicato in 9.720.

Prime letture (da controllare prima di raccontarle):
- **startup ogni 10.000 abitanti**, province: Milano 7,3 (2.359), poi **Benevento 3,5, Trieste 3,2, Avellino 3,1**,
  Roma 3,0, Napoli 2,9, Catanzaro 2,7, Caserta 2,7. In fondo Alessandria 0,2, Vercelli, La Spezia, Belluno, Rieti 0,4.
- Comuni sopra i 20.000 abitanti: Milano 15,8, **Caserta 14,3**, Avellino 9,8, Bergamo 9,4, Rende 9,2 (l'Università
  della Calabria), Benevento 8,4.
- La Campania interna così alta va capita prima di scriverla: probabile effetto di bandi regionali per le startup
  (verificare), non solo di vivacità imprenditoriale. La mappa dovrà dirlo, come per i «redditi bassi».

## Prossimo passo

1. Marco scarica a mano l'elenco settimanale (startup.zip, e se vuole incubatori.zip e PMI innovative) dal portale e
   lo mette in `data/raw/registro_startup/`.
2. Si costruisce la pipeline che produce solo conteggi: lente «startup ogni 10.000 abitanti», distretti delle startup
   per provincia, riga nella scheda del comune, voce nell'Almanacco con fonte e data.
3. Facoltativo: chiedere conferma a InfoCamere sull'uso degli aggregati (o attivare le API).

## 6. PMI innovative e incubatori certificati (verificati il 4/12/2026)

Stesso portale, stessa sezione «Accesso ai dati», stesso scarico a mano (`pminnovative.zip`, `incubatori.zip`), elenchi
del **30/11/2026**, stesso formato (cp1252, separatore `|`, campi con spazi di riempimento).

- **PMI innovative: 3.315** righe; **incubatori certificati: 71**. I totali per regione dei file sono **identici**, regione
  per regione, a quelli pubblicati sul portale (controllo a mano: PMI Lombardia 917, Lazio 474, Campania 296…;
  incubatori Lombardia 15, Campania 12, Lazio 8…; Molise e Valle d'Aosta senza incubatori).
- Tracciato: gli stessi campi utili delle startup (pv, comune, regione, ATECO 2025, sezione, classi). Le PMI hanno le
  prevalenze e gli indicatori di innovazione (ricerca e sviluppo, personale qualificato, brevetti); gli incubatori no.
- Abbinamento al comune: PMI 3.314 su 3.315 (resta una sede a Bamako), incubatori 71 su 71.
- Sovrapposizioni (per codice fiscale, solo in memoria): startup ∩ PMI = **0** (le sezioni si escludono, la somma è
  corretta); 9 incubatori sono anche startup e 1 anche PMI (per questo restano a parte).
- Il passaggio startup → PMI non si vede da questi file (nessun campo «ex startup»): servirebbe un elenco startup
  vecchio dallo storico, confrontato per codice fiscale. Indizio: 1.599 PMI su 3.315 iscritte al Registro dal 2017.

**Note legali del portale** (informative.infocamere.it/startup-e-pmi-innovative, valgono per startup e PMI): i dati sono
«disponibili in formato aperto, secondo i termini e le condizioni di utilizzo stabilite dalla legge»; è vietata la
«distribuzione e/o vendita dei dati» ed estrarli «per via automatica e massiva» per «creare autonome banche dati».
La lettura prudente non cambia: solo conteggi, fonte citata, file grezzi fuori da git, scarico a mano.

## 7. Numeri piccoli: scelta del 4/12/2026

Confronto fatto su startup + PMI (14.886 imprese): col tasso per comune senza soglia 13 dei primi 20 comuni entrano con
una o due imprese (Ruffrè-Mendola 73,9 con 3 imprese su 406 abitanti). Scelta di Marco: **mappa per provincia**
(ogni esagono prende il tasso della sua provincia), **tasso del comune solo dai 10.000 abitanti** (primi: Milano 20,6,
Fisciano 15,6, Caserta 15,1, Rende 15,0), conteggio sempre. Una soglia sul comune avrebbe lasciato grigi circa metà
degli esagoni.
