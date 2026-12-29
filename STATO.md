# STATO — italiaciv

Aggiornato: 2026-12-29

## Dove siamo

Porting italiano di usaciv (karpathy.ai/usaciv, MIT): l'Italia come mappa di strategia a esagoni,
costruita solo da dati pubblici con licenza verificata. **Fasi 0-5 del piano (`docs/PIANO.md`) chiuse**,
**online** su https://italiaciv.marcoreds.com (Vercel, progetto `italiaciv`, scope marcoredsais-projects,
piano Hobby, €0; anche https://italiaciv.vercel.app). Repo **pubblico** https://github.com/MacroReds/italiaciv,
storia ripartita da un solo commit; la vecchia storia (31 commit) resta solo nel ramo locale `storia-locale`.

- Mappa: 12.856 esagoni di terra da 3 km, confini ISTAT al 1/1/2025, isole minori comprese.
- 107 città (province e città metropolitane) con le 5 rese; 20 regioni; nazione.
- 9 lenti, infrastrutture, porti, aeroporti, centrali, meraviglie, 7.896 comuni.
- Interfaccia in italiano, euro, numeri all'italiana.
- Gate: `pipeline check` 30/0/0, `python -m pipeline.copertura` 0 buchi, 161 test verdi.
- Architettura spiegata in `docs/italiaciv_Architettura_v1.html`.

## La catena dell'innovazione (29/12, solo sul branch `feature/lente-innovazione-speckit`)

La lente Innovazione mostra tre misure affiancate, mai sommate: addetti ad alta tecnologia (ISTAT ASIA, predefinita), imprese
innovative (Registro), fondi europei Horizon (CORDIS, fonte nuova). Dai 5.000 abitanti vale il comune, sotto la provincia, e
la scheda lo dice. Specifica e task in `specs/001-lente-innovazione/`, esperimento e verdetto in `SPECKIT_DIARIO.md`,
schema in `docs/italiaciv_CatenaInnovazione_v1.html`. 271 test, check 43/0/0, cinque comuni ricontati dai grezzi. **Non
pubblicato: push, unione e deploy aspettano l'ok di Marco.**

## Consigliere Innovazione, revisione (5/12, online dal 18/12)

Applicata `docs/italiaciv_Innovazione_Revisione_v1.md`: tolto «Rilievo» dal selettore della mappa; laureati e imprese
in cima al pannello; nella tabella dei due posti la colonna «scarto», aperta sulle province con più laureati della
media (pulsante «Tutte» per le 107); una sola classifica (la tabella) con l'avvertenza sui bandi sotto il titolo;
grafico colorato per ripartizione ISTAT (Nord, Centro, Mezzogiorno), legenda della grandezza dei cerchi, etichette anche
in basso a destra; «Donne e giovani» solo per regione. 233 test verdi, provato anche a 375 px (le intestazioni della tabella dei due posti si tagliano un po'). Da fare: commit e deploy
con l'ok di Reds.

## Comuni nell'esagono (2/12, pubblicato)

Suggerito da Antonio Caruso nei commenti LinkedIn. Versione discreta: cliccando un esagono il pannello della regione
ha una sola riga chiusa, "Comuni in questo esagono ›"; aprendola si vedono tutti i comuni che vi cadono, con quota e
abitanti, e ognuno apre la sua scheda (dove l'elenco resta aperto). I dati (`hexcomuni.json`, 187 kB compressi, più
counties.json) si scaricano solo alla prima apertura. Non c'è nei 107 esagoni delle città (lì si apre la vista città).

## Distretti e Cittadini (27/11, notte; solo in locale)

Portati due dei livelli mancanti dell'originale. `districts.json`: 100 province su 107 con almeno un distretto e un
distintivo (Prato «Città del tessile», Fermo «della pelle», Modena «della ceramica», Roma «Capitale»).
`citizens.json`: figure per settore di lavoro, età, titolo di studio e cittadinanza; totali identici a ISTAT. Restano
fuori militare (scelta), rotte commerciali e calamità. Gate: check 39/0/0, copertura 0 buchi, 212 test.
**Online dal 27/11 (commit 9d214ae, deploy verificato su italiaciv.marcoreds.com).**

## Pubblicazione (27/11, notte)

- Repo pubblico sul profilo personale MacroReds (copyright a nome di Marco). Scansione prima: niente segreti,
  email o codice fiscale. Le note interne sulle licenze DotLink (linea Terna, server demo OSRM) sono state
  tolte dal repo e spostate in `Mio VENTURE BOTTEGA/00_Studio/Strategia/DotLink_NoteLicenze_v1.md`.
- DNS: record A `italiaciv` → 76.76.21.21 nella zona GoDaddy di marcoreds.com (nameserver invariati: il sito
  principale resta su Lovable). Deploy a mano dalla cartella `web/` con `vercel --prod`.
- Trailer v2 e bozze post v2 con il nuovo indirizzo in `Mio VENTURE BOTTEGA/03_Marketing/LinkedIn/01_Posts_Marco/2026-11/`.
- Richiesta EarthCiv inviata: https://github.com/earthciv/earthciv/issues/49.
- Resta il post LinkedIn (solo LinkedIn, niente X), previsto il 28/11: serve l'ok di Marco.

## Revisione del frontend (28/11)

Corretti, tutti con origine usaciv: abitanti per esagono ×69 (scala), quote per settore sugli occupati residenti
(fino al 124%), soglie delle classifiche da metropoli USA, grafico stranieri vuoto, porti/aeroporti del Commercio,
pascoli, interruttori morti, «Oro: addetti». Nuovo controllo del frontend in Node nei test. Dettagli in DECISIONS.md.

## Revisione esterna (27/11, sera)

Corretto il reddito medio (÷ contribuenti con reddito complessivo, criterio MEF: Italia 25.818 €).
Disoccupazione: resta il censimento (opzione A), etichettato «censimento» ovunque, con accanto il tasso
ufficiale RCFL 2024 (6,5%) dalla nuova fonte `eurostat_disoccupazione`.

## Fase 6 (27/11)

Fatta la parte locale: README in italiano, `web/og-image.png` e `docs/images/` rifatti sull'Italia, trailer di 30 s
(storyboard italiano; MP4 in `Mio VENTURE BOTTEGA/03_Marketing/LinkedIn/01_Posts_Marco/2026-11/italiaciv_Trailer_v1.mp4`),
scheda di revisione `docs/italiaciv_Revisione_v1.md`, bozze dei post nella stessa cartella LinkedIn.
**Restano** (serve l'ok di Marco): revisione dati, repo pubblico, deploy, EarthCiv, post.

## Dati per comune aggiunti il 27/11

- `istat_sezioni`: 756.376 sezioni di censimento 2021 con residenti e punto interno (totali = ISTAT).
- `ade_omi`: quotazioni OMI 1° sem. 2026 (fornitura scaricata a mano da Marco, in `data/raw/ade_omi/`).
  Casa €/m² su 7.669 comuni (94,8% dei residenti), affitto €/m²/mese su 7.175 (90,5%).
  Italia 1.536 €/m², 6,0 €/m²/mese.
- `istat_lavoro`: disoccupazione del censimento permanente 2024 per tutti i 7.896 comuni
  (`DF_DCSS_ISTR_LAV_PEN_2_TV_3`). Italia 7,15%; Trentino-A.A. 3,0% … Sicilia 12,2%.
  File salvato dal browser del telefono: **esploradati.istat.it banna l'IP dopo poche richieste**
  (nodo `01a-filtro`); il blocco dura poco ma va evitato: una richiesta, poi basta.

## Ambiente

- I download da istat.it funzionano da soli: `pipeline/core/fetch.py` costruisce `.certs/roots.pem`
  (radici di macOS, fuori da git) e lo usa. Non serve più nessun `export`.
- uv 0.13.10; `uv.lock` resta stabile con `uv run` normale (`exclude-newer` in `pyproject.toml`).

## Dove guardare

`LIMITI.md` (cosa manca e perché) · `FONTI.md` (generato) · `docs/LICENZE.md` · `docs/PORTING.md` ·
`docs/DATA_CONTRACTS.md` · `CLAUDE.md` (regole del progetto).
