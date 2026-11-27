# italiaciv — piano di lavoro

Versione 1, 27 novembre 2026. Sette fasi in sequenza più un lavoro parallelo sul rischio. Le fasi 0-3 danno il
prototipo da far vedere a Reds, le fasi 4-6 lo rendono pubblicabile.

Ogni fase ha un **criterio di uscita** che si verifica eseguendo. A fine fase ci si ferma e si riferisce a Reds.

Le stime di durata sono ordini di grandezza: l'unico riferimento reale è il port taiwanese, fatto in circa un giorno.

---

## Corrispondenza usaciv → Italia

Si tengono gli id dei campi dell'originale e se ne cambia il significato, così il frontend non va riscritto.

| usaciv | Italia | Chiave |
|---|---|---|
| state (48) | Regione (20) | Codice regione ISTAT |
| county (3.100+) | Comune (circa 7.900) | Codice comune ISTAT a 6 cifre (`PRO_COM_T`) |
| city / metro (CBSA) | Capoluoghi maggiori (circa 25), con i dati della loro provincia o città metropolitana | Codice provincia ISTAT |
| nation | Italia, isole comprese | |
| Gold = PIL per contea | Reddito dichiarato per comune (MEF), da confermare in fase 0 | |
| Food, Production, Science, Culture = occupati per settore | Addetti per settore di attività (ISTAT), da confermare in fase 0 | |
| usd | Euro | |
| Alaska e Hawaii fuori mappa | Sicilia, Sardegna e isole minori dentro la mappa | |

**Spazio della mappa**

- Proiezione Albers ad aree equivalenti centrata sull'Italia, al posto di quella americana (`pipeline/core/geo.py`).
- L'esagono resta di 25 unità mappa e si ingrandisce la proiezione con un fattore di scala, come nel port taiwanese
  (`HEX_RADIUS`, `HEX_KM`, `SCALE`). Zoom, margini e grafica del frontend restano tarati senza ritocchi.
- `pipeline/core/hexgrid.py` non si tocca: nel port taiwanese è rimasto identico.
- Stima da verificare: circa 13.000 esagoni di terra a 3 km di raggio, circa 7.300 a 4 km. Taiwan ne ha 3.548.

---

## Dati DotLink

Coperture misurate sui file dei repo il 27 novembre 2026.

| Dato | File | Comuni | Campi |
|---|---|---|---|
| Punteggi solari | `solar-prospect/public/data/scores.json` → `comuni[]` | 7.899 (100%) | `pro_com_t`, `comune_name`, `provincia_name`, `regione_name`, `composite_score`, `irradiance_score`, `land_score`, `constraint_score`, `grid_score`, `irradiance_kwh_m2_yr`, `imperviousness_pct`, `constraint_index`, `grid_distance_km` |
| Confini comunali | `solar-prospect/public/data/geo/IT_comuni.json` (38 MB) e `IT_comuni_simplified.topojson` (2 MB) | Nazionale | |
| Prospect Score urbano | `UrbanProspect/urban-shift/public/italy_municipalities.json` | 7.896 (100%) | `id`, `name`, `region`, `prospectScore`, `indicators[]` (`imperviousnessDensity`, `treeCoverDensity`, `populationGrowth`, `accessibilityCity`), `infrastructure` (`hospitals`, `schools`, `railway_stations`) |
| Prezzi OMI | stesso file, campo `price` (`mid`, `min`, `max`, `zones`, `semester`) | 7.388 (93,6%) | 508 comuni senza prezzo |
| Rischio | `RiskAnalytics/data/processed/municipalities.geojson` | 1.048 (Toscana, Umbria, Lazio, Abruzzo) | `id`, `name`, `region_name`, `seismic_zone`, `seismic_score`, `flood_score`, `wildfire_score`, `vuln_score`, `infra_score`, `prospectScore` |

**Problemi noti**

- Solare e urban hanno 7.890 codici comune in comune: 15 non combaciano. Probabili fusioni di comuni tra versioni
  ISTAT diverse. Da risolvere in fase 3.
- Il file dei punteggi solari è del 6 giugno 2026.
- Il rischio copre 4 regioni su 20.

---

## Fonti

### Riusabili dal codice esistente

Moduli che lavorano su dati mondiali. Da verificare eseguendoli sull'area italiana.

| Serve per | Modulo di partenza |
|---|---|
| Paesi confinanti, laghi, fiumi | `natural_earth.py` (usaciv) |
| Rilievo e profondità del mare | `etopo.py` (usaciv) oppure `srtm15.py` (taiwanciv) |
| Copertura del suolo | `worldcover.py` (taiwanciv), ESA WorldCover |
| Strade e ferrovie | `osm_taiwan.py` (taiwanciv) come modello, OpenStreetMap |

### Da aggiungere

Sono **candidate**. Disponibilità a livello comunale e licenza si verificano in fase 0, prima di scrivere codice.

| Serve per | Fonte candidata |
|---|---|
| Confini di comuni, province, regioni | ISTAT, confini amministrativi |
| Popolazione ed età | ISTAT |
| Addetti per settore (le quattro rese) | ISTAT |
| Reddito (la resa oro) | MEF, dichiarazioni dei redditi per comune |
| Istruzione | ISTAT, censimento permanente |
| Centrali elettriche | OpenStreetMap; Terna e GSE da verificare |
| Porti e aeroporti con traffico | ISTAT, ENAC, autorità portuali |
| Università | MUR |
| Meraviglie | Siti UNESCO, parchi nazionali, musei più visitati |
| Rotte commerciali | ISTAT, trasporto merci tra regioni |

---

## Fase 0 — Preparazione

Stima: mezza giornata.

1. Scaricare `usaciv-source.zip` da karpathy.ai/usaciv e fare il primo commit con il contenuto intatto.
2. Farlo girare: `uv run python -m pipeline serve`, aprire la mappa USA nel browser.
3. Lanciare i test (`unittest discover -s tests`) e `pipeline check`. Annotare l'esito.
4. Leggere `docs/DATA_CONTRACTS.md` dell'originale e `docs/PORTING.md` di taiwanciv.
5. Creare `docs/PORTING.md` nostro, partendo dalla tabella di corrispondenza qui sopra.
6. Creare `docs/LICENZE.md`: per ogni fonte, candidata o già in uso, licenza, cosa consente, che attribuzione chiede.
   Attenzione particolare a OpenStreetMap (attribuzione e condivisione dei derivati) e ai prezzi OMI.
7. Confermare che reddito e addetti per settore esistono a livello comunale, con URL scaricabile senza chiave.
8. Guardare le versioni italiane già uscite (elenco in https://github.com/earthciv/earthciv): cosa fanno bene,
   cosa manca, a che livello di dettaglio arrivano.
9. Parcheggiare i builder americani in `pipeline/build_us/` come riferimento, come ha fatto il port taiwanese.

**Uscita:** la mappa USA gira in locale; test e check dell'originale passano; `LICENZE.md` non ha fonti con licenza
ignota; le fonti per le rese sono confermate oppure è scritto cosa le sostituisce.

---

## Fase 1 — Il mondo

1. `pipeline/core/geo.py`: proiezione Albers centrata sull'Italia, fattore di scala, finestra della mappa che
   include Sicilia, Sardegna e isole minori.
2. Fonte confini: comuni, province, regioni, con un'unica versione ISTAT di riferimento.
3. `build/world.py`: griglia, proprietà di ogni cella (regione, comune, mare, estero).
4. Rilievo e ombreggiatura, profondità del mare.
5. Copertura del suolo per esagono.
6. Coste, laghi, fiumi, paesi confinanti.
7. **Misura della dimensione dell'esagono.** Costruire la griglia a 3 km e a 4 km e confrontare: numero di esagoni
   di terra, quanti comuni restano senza un esagono proprio, peso di `world.json`, fluidità su telefono.
   Portare i numeri a Reds e fissare la scelta.

**Uscita:** l'Italia a esagoni con terreno, coste e isole si naviga nel browser; `pipeline check` passa su
`world.json`; la dimensione dell'esagono è fissata e scritta in `PORTING.md`.

---

## Fase 2 — Città e rese

1. Fonti: popolazione, addetti per settore, reddito.
2. Confermare con Reds la regola delle città (proposta: capoluoghi di regione più città metropolitane).
3. `build/cities.py`: una città per capoluogo scelto, con i comuni della sua provincia o città metropolitana.
4. `build/yields.py`: le cinque rese per città, regione e nazione.
5. `build/states.py` (regioni) e `nation.json`.
6. `build/counties.py`: i comuni, con i campi che servono alle lenti.
7. Banner delle città e barra in alto.

**Uscita:** ogni città ha banner con rese vere; i totali nazionali di popolazione, addetti e reddito coincidono con
il dato pubblicato dalla fonte, e il confronto è nel rapporto di `check`.

---

## Fase 3 — Lenti

1. Lenti di base da fonti pubbliche: densità, reddito, istruzione, crescita della popolazione, copertura del suolo.
   Per ogni lente: unità, scala, dominio, fonte, anno, nota di cautela.
2. Gli id delle lenti americane che non hanno un equivalente italiano si riusano con un significato nuovo oppure si
   tolgono. Ogni scelta va in `PORTING.md`.
3. Allineamento dei codici comune: portare tutti i dataset alla versione ISTAT di riferimento e risolvere i 15
   comuni che non combaciano. `check` deve contare i non abbinati.
4. Lenti DotLink, **solo se l'export è pronto**; altrimenti si rimandano a dopo il lancio:
   - nei repo privati, uno script che esporta un JSON per lente: codice comune, valore, anno, descrizione del metodo;
   - qui, un modulo fonte che legge quei file già pronti dalla cartella `data/dotlink/`;
   - gruppo di lenti dedicato, etichetta "Elaborazione DotLink su" seguita dalle fonti;
   - lenti previste: potenziale solare, prospettiva urbana con prezzo OMI, rischio.

**Uscita:** ogni lente ha fonte, anno e nota visibili in legenda; i vuoti si vedono come vuoti; nessun comune
abbinato per nome. **A questo punto c'è il prototipo: fermarsi e mostrarlo a Reds.**

---

## Fase 3b — Rischio su tutta Italia (in parallelo, nel repo RiskAnalytics)

Decisione di Reds: la lente rischio esce nazionale. Le fonti usate da RiskAnalytics sono già nazionali
(classificazione sismica, ISPRA, EFFIS, OpenStreetMap); la pipeline oggi è limitata a 4 regioni.

1. Leggere `RiskAnalytics/scripts/process_data.py` e capire dove è fissato il perimetro regionale.
2. Stimare il lavoro e dirlo a Reds prima di iniziare.
3. Estendere a 20 regioni, controllare la normalizzazione dei punteggi sul nuovo insieme.
4. Esportare il risultato per comune nel formato delle lenti DotLink.

**Uscita:** punteggi di rischio per tutti i comuni italiani, con la copertura misurata e dichiarata.

---

## Fase 4 — Infrastrutture e meraviglie

1. Strade principali e ferrovie.
2. Porti, ordinati per traffico. Aeroporti, ordinati per passeggeri.
3. Centrali elettriche come risorse sulla mappa.
4. Università.
5. Meraviglie, con una regola di scelta pubblicata nel file dati e mostrata nell'app.
6. Rotte commerciali, se esiste una fonte sui flussi di merci tra territori. Altrimenti il livello si omette.
7. `military.json` omesso: il frontend lo carica come `null` senza fare richieste, come nel port taiwanese.

**Uscita:** ogni simbolo sulla mappa rimanda a una fonte nell'Almanacco; nessun livello mostra dati americani.

---

## Fase 5 — Frontend

1. Traduzione di tutti i testi in italiano.
2. Euro al posto dei dollari, formati numerici italiani.
3. Regioni e comuni al posto di stati e contee in etichette, ricerca e pannelli.
4. Scheda città: cittadini, distretti, tipo di città, adattati ai dati disponibili.
5. Pannelli dei consiglieri: tenere quelli per cui ci sono dati, togliere gli altri.
6. Marchio: firma Venture Bottega, crediti a Karpathy con link all'originale, dichiarazione di non affiliazione.
7. Indirizzo del sito in `web/index.html`, in `SITE_URL` di `web/js/app/share.js` e nello storyboard del trailer.
8. Almanacco: bibliografia generata dai manifest, in italiano.
9. Prova su telefono.

**Uscita:** nessun testo o numero americano rimasto, verificato cercando nel codice e navigando ogni pannello; la
mappa si usa bene da telefono.

---

## Fase 6 — Qualità e lancio

1. `pipeline check` senza FAIL, test verdi.
2. Immagine di condivisione e scheda social.
3. Trailer da 30 secondi con inquadrature italiane (generatore in `web/dev/trailer.html`).
4. README in italiano: cos'è, come si lancia, fonti, come leggere la mappa con onestà, crediti e licenze.
5. Revisione dei dati da parte di Reds.
6. Repo reso pubblico, pubblicazione su Vercel, sottodominio di dotlink.ai.
7. Richiesta di inserimento nell'elenco EarthCiv.
8. Materiale per il lancio: post LinkedIn di Reds e della pagina Venture Bottega, risposta nel thread di Karpathy.

**Uscita:** sito online, repo pubblico, post pronti.

**Messaggio del lancio:** l'Italia vera disegnata come una mappa di strategia, comune per comune, con ogni numero
che rimanda alla sua fonte. Si racconta come è stata fatta e in quanti giorni. DotLink compare come firma delle sue
lenti, non come titolo.

---

## Rischi

| Rischio | Contromisura |
|---|---|
| Licenze dei dati in un repo pubblico | `LICENZE.md` in fase 0; una fonte dubbia resta fuori |
| Troppi esagoni, lentezza su telefono | Misura in fase 1 e scelta sui numeri |
| Codici comune disallineati | Una sola versione ISTAT; `check` conta i non abbinati |
| Dati solari di giugno 2026 | Anno del dato in legenda; rilancio della pipeline se serve |
| Marchio del gioco | Grafica solo dal codice MIT, dichiarazione di non affiliazione, niente nome del gioco nel dominio |
| Codice ereditato, mai letto per intero | Si tengono test e check dell'originale; ogni modulo nuovo ha il suo test |
| Finestra di attenzione che si chiude | Prototipo in pochi giorni; il lancio non aspetta le rifiniture della fase 4 |

## Domande ancora aperte per Reds

- La regola delle città: capoluoghi di regione più città metropolitane va bene?
- Quale sottodominio di dotlink.ai.
