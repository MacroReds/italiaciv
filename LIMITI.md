# Limiti, esclusioni e scelte

Tutto quello che la mappa **non** fa, **non** copre o fa con un'approssimazione dichiarata, con il motivo.
Niente viene escluso in silenzio: se manca, è scritto qui. Le fonti escluse per licenza sono anche in
`docs/LICENZE.md`.

## Scelte prese in autonomia (confermate da Marco il 27/11/2026)

| Scelta | Motivo |
|---|---|
| Le città con banner sono le **107 province e città metropolitane** (non ~25 capoluoghi come proposto nel piano) | Il PIL ISTAT è provinciale; così ogni provincia è coperta e nessun elenco va scritto a mano. Le 14 città metropolitane sono `metro: true`, le altre si disegnano più piccole |
| Il banner sta sul **capoluogo** (flag dell'Elenco comuni ISTAT); dove una provincia ne ha più d'uno (Barletta-Andria-Trani, Pesaro e Urbino, Massa-Carrara, Forlì-Cesena…) sul più popoloso | Una posizione per provincia; la regola è nel codice di `cities.py` |
| Città metropolitane = tipologia 3 dell'Elenco comuni (14) | Lo shapefile ISTAT 2025 etichetta Genova come "Provincia": l'Elenco comuni la dà correttamente come città metropolitana |
| Sigle delle regioni = prime tre lettere del nome ISTAT (PIE, LOM, LAZ…) | ISTAT non ha sigle a lettere per le regioni; la regola dà 20 sigle distinte senza tabelle scritte a mano |
| Confini di riferimento: ISTAT **1° gennaio 2025** | Combaciano al 100% con MEF 2024 e ASIA 2024; la versione 2026 rinumera 377 comuni sardi |

## Dati

- **Raccordo dei codici comunali 2020 e 2021 → 2025** (`istat_codici`): ricavato confrontando le geometrie ufficiali
  ISTAT dei tre anni, non da un elenco ufficiale delle variazioni (ISTAT non lo pubblica in un file scaricabile; il
  servizio SITUAS richiede autenticazione). Un comune passa intero quando almeno il 75% dei punti campionati cade in un
  solo comune 2025 (i confini generalizzati di anni diversi non coincidono esattamente). Variazioni parziali di
  territorio sotto il 10-25% della superficie non si vedono. Copre solo i codici al 1° gennaio 2020 e 2021.
- **Trapani e Misiliscemi**: Misiliscemi è nato nel 2021 da uno scorporo di Trapani. I dati 2020-2021 (censimento,
  istituzioni pubbliche) non si possono dividere tra i due senza stimare: per questi due comuni quei valori sono
  `null`; a livello di provincia di Trapani il totale è completo.
- **Oro = valore aggiunto ISTAT 2023 per provincia** (`istat_conti_territoriali`), non PIL: ISTAT non pubblica il PIL
  provinciale. 861 milioni di euro di valore aggiunto "extra-regio" non sono attribuibili a nessuna provincia. A livello
  provinciale le branche B, D ed E esistono solo aggregate (BTE); il 2024 non è ancora pubblicato per le province.
- **Reddito medio per contribuente** = reddito complessivo ÷ contribuenti **con** reddito complessivo, come il «valore medio» del MEF (Italia 25.818 €). Fino al 27/11 si divideva per tutti i contribuenti (25.127 €): corretto dopo una revisione esterna.
- **Redditi MEF** (anno d'imposta 2024): 5.305 contribuenti con comune mancante o errato non sono in nessun comune.
  Il comune è quello del domicilio fiscale. Le classi di reddito alte dei comuni piccoli sono oscurate dal MEF:
  sono `null` (fino a 2.712 comuni per la classe oltre 120.000 euro), e i totali per classe che le includono sono
  minimi, non stime.
- **Porti** (`istat_porti`, anno 2025): 47 dei 55 porti sono sul porto vero: 23 con la voce Wikidata del porto che
  porta il codice UN/LOCODE, 24 con la voce «porto» dello stesso comune (P131, entro 10 km, la più citata da
  Wikipedia; esclusi arsenali, basi navali e fermate del vaporetto). **8 restano sul centro della località**, perché
  Wikidata non ha una voce adatta: Bari (c'è solo il porto romano), Falconara Marittima, Marina di Carrara, Fiumicino,
  Oristano, Formia, Positano, Porto Santo Stefano (`position: "località"` nel file). Rifiutate: OpenStreetMap
  (i porti commerciali italiani non sono mappati come aree portuali, vicino ai nostri ci sono solo marine da diporto)
  e NGA World Port Index (ancora non risponde, 503, il 27/11/2026); UN/LOCODE UNECE escluso per licenza ambigua.
  I traffici aggregati di Ischia, Elba, Egadi, Eolie e "altri porti" non hanno una posizione e non compaiono sulla
  mappa. Tre porti hanno dati riservati da ISTAT (es. Carloforte, Isola del Giglio): `null`. I passeggeri sono
  imbarcati + sbarcati.
- **Aeroporti** (`istat_aeroporti`, anno 2025): 40 aeroporti con passeggeri; Albenga, Aosta, Foggia, Grosseto e
  Tortolì non hanno dati nel 2025 e restano `null` (non si prende un anno diverso). Coordinate da OurAirports
  (pubblico dominio), scaricato dal mirror GitHub Pages perché il certificato di ourairports.com è scaduto.
- **ASIA 2024** (`istat_asia`): non copre l'agricoltura (sezione A) né la pubblica amministrazione; conta gli addetti
  delle imprese dove sta l'unità locale. Le righe che ISTAT non pubblica per un comune e un settore sono **zeri**, e
  non dati oscurati: in tutti i 7.896 comuni la somma delle sezioni pubblicate è esattamente il totale (verificato a
  ogni build).
- **Occupati del censimento 2021** (`istat_occupati_2021`): contati dove la persona abita; codici comunali 2021,
  riportati al 2025 con `istat_codici`.
- **Sezioni di censimento 2021** (`istat_sezioni`, ISTAT basi territoriali, CC BY 4.0; la licenza è ripetuta nel PDF
  "Descrizione dei dati" della pagina): 756.376 sezioni, 59.030.133 residenti (POP21 del file dei confini; coincide col
  bilancio demografico ISTAT al 31/12/2021). Per ogni sezione si tiene un solo punto interno (centroide, o il centro
  del segmento orizzontale più lungo se il centroide cade fuori) arrotondato a 5 decimali (~1 m): non è il confine, e per
  sezioni sottilissime l'arrotondamento potrebbe spostare il punto di un metro. Le sezioni a 0 residenti sono 305.076 e
  sono zeri pubblicati, non dati mancanti. Il file 2021 ha già Misiliscemi separato da Trapani, quindi qui le sezioni
  dei due comuni si dividono (a differenza dei dati per comune 2020-2021). Il punto di una sezione può cadere nel comune
  vicino per i confini generalizzati (circa l'1,4% in un campione di 60.000 punti). I file 2021 non contengono occupati
  né disoccupati per sezione (solo POP21, FAM21, ABI21, EDI21).
- **Valore delle case e affitto** (`ade_omi`, quotazioni OMI dell'Agenzia delle Entrate, 1° semestre 2026, CC BY 4.0;
  fornitura scaricata a mano il 27/11/2026, il file non ha un URL). Solo **abitazioni civili in stato normale**: una
  zona senza quella riga non ha valore e non si ripiega su altre tipologie (6.227 zone su 26.984). Ogni zona vale il
  **punto medio** dell'intervallo minimo-massimo; il comune è la media delle zone pesata sui **residenti 2021** delle
  sezioni di censimento il cui punto interno cade nella zona (sezioni a 0 residenti pesano zero); province, regioni e
  Italia sono la stessa media sui residenti coperti. Non sono mediane né prezzi di abitazioni: sono €/m² (casa) e €/m²
  al mese (affitto), indicazioni di massima e non perizie. Copertura: i residenti in zone con valore sono il 94,8%
  (casa) e il 90,5% (affitto); 227 comuni non hanno valore per la casa e 721 per l'affitto, perché nessuno dei loro
  residenti vive in una zona che lo abbia (comuni con poche transazioni o zone senza quotazione di abitazioni civili
  normali). La colonna `omi_coverage` di `counties.json` dice, comune per comune, che quota dei residenti entra nella
  media. 2.052 sezioni (31.676 residenti) cadono fuori da ogni zona, per i confini generalizzati: 1.894 sono date alla
  zona più vicina dello stesso comune se a meno di 500 m, 158 (1.165 residenti) restano senza zona. Dieci zone
  hanno valori ma non perimetro (sei con valori) e tre anelli con coordinate sbagliate nei KML (Gandellino R1,
  Grimacco R2, Guardialfiera R2) sono scartati. Il file usa codici comunali OMI diversi da quelli del 2025 (province
  vecchie come Monza, BAT, Fermo; la Sardegna ancora prima del riordino): per questo la zona si assegna **per
  geometria** e il codice OMI serve solo come controllo (26.762 sezioni, 1,83 milioni di residenti, cadono in una
  zona con un altro codice OMI; i numeri esatti sono in `data/interim/_omi.json`, campo `stats`). Il valore di un
  comune piccolo viene da poche zone e può essere molto lontano da quello di un'abitazione singola.
- **Istituzioni pubbliche 2020** (`istat_istituzioni_pubbliche`): ultimo anno pubblicato è il 2020; personale per sede
  dell'unità locale; il dataset non ha una riga nazionale con cui confrontare il totale (3.111.163).
- **Siti UNESCO** (`wikidata_unesco`, Wikidata CC0): 62 siti. I file UNESCO sono esclusi per licenza, quindi la lista
  viene da Wikidata e può differire di uno o due siti da quella ufficiale (per esempio estensioni italiane di siti
  esteri come Monte San Giorgio). Quattro siti seriali hanno il punto principale all'estero o assente: si usa un loro
  componente in Italia.
- **Parchi nazionali** (`wikidata_parchi`, Wikidata CC0): l'elenco EUAP del Ministero non è oggi scaricabile (solo WMS
  di consultazione), quindi 24 parchi da Wikidata agganciati per codice EUAP. Asinara e Pantelleria mancano perché
  Wikidata non ne riporta il codice EUAP. Solo il punto, non il confine. 7 superfici sono `null` perché Wikidata ha
  valori in conflitto (Pollino, Arcipelago Toscano, Maiella, Foreste Casentinesi, Stelvio, Appennino Tosco-Emiliano,
  Val Grande).
- **Università** (`mur_atenei`, a.a. 2025/26): 92 atenei, 2.054.821 iscritti. Il MUR non pubblica coordinate; ogni
  ateneo si aggancia alla provincia indicata dal suo codice MUR (che contiene il codice provincia ISTAT), non a un
  punto. 8 atenei hanno la sede in un comune diverso dal capoluogo o in un'altra provincia rispetto al codice (es.
  Università Vanvitelli: codice di Napoli, sede a Caserta): seguono il codice.
- **Centrali elettriche** (`osm_centrali`, OpenStreetMap ODbL): solo 143 impianti con potenza dichiarata ≥ 50 MW. La
  maggior parte degli impianti in OSM non dichiara la potenza (5.837 su 6.314): la mappa sottostima il parco
  elettrico e non va letta come censimento. Terna e GSE sono esclusi per licenza. Possibili doppioni (area + nodo).
- **Imprese innovative** (`registro_startup`, startup.registroimprese.it, elenchi del 30/11/2026): startup innovative
  (11.582), PMI innovative (3.315) e incubatori certificati (71). Gli elenchi vanno scaricati a mano (il portale chiede
  di dimostrare di essere umani) e le note legali ne vietano la distribuzione, quindi si pubblicano solo i conteggi per
  comune e i file grezzi restano fuori da git; gli incubatori sono un conteggio, non simboli con il nome. I file non
  hanno il codice ISTAT: il comune si abbina per sigla di provincia e nome (startup 11.572, PMI 3.314, incubatori 71;
  le 11 rimaste hanno la sede all'estero). La lente somma startup e PMI (le due sezioni si escludono). Conta la sede legale, non dove si lavora; dove una regione ha finanziato bandi (la Campania, per
  esempio) le iscrizioni crescono anche per questo. «Startup innovativa» è uno status che scade: chi cresce esce
  dall'elenco, e una parte si ritrova fra le PMI. Il registro non dice chi ha finanziato le imprese.
  Nel consigliere Innovazione le quote a prevalenza femminile e giovanile si confrontano **solo per regione**, e solo
  dove ci sono almeno 50 imprese innovative (19 regioni su 20): nelle province bastano due o tre imprese a cambiare la
  classifica (con la soglia a 50 Frosinone era prima con 16 imprese su 59). Lo **scarto** fra il posto per laureati e
  quello per imprese innovative è una differenza fra due classifiche, non una stima; i laureati sono contati dove
  vivono, le imprese dove hanno la sede legale. La tabella si apre sulle province con più laureati della media italiana.

- **La catena dell'innovazione** (lenti `hightech`, `startups`, `horizon`): tre misure affiancate, **mai un indice**. Nessuna
  misura l'innovazione in sé: insieme mostrano dove un territorio è forte e dove si ferma.
  - **Soglia di 5.000 abitanti.** Da lì in su il comune ha il suo tasso; sotto, mappa e scheda mostrano quello della
    provincia e lo dicono (5.522 comuni su 7.896). I conteggi ci sono sempre. La soglia toglie i casi estremi, non tutto
    il rumore: fra 5.000 e 10.000 abitanti, 104 comuni su 1.172 superano la media italiana di imprese innovative con
    una, due o tre imprese.
  - **Alta tecnologia** (`istat_asia` 2024): addetti nelle divisioni Ateco 21, 26, 59–63 e 72, l'elenco di Eurostat, su
    tutti gli addetti delle imprese. ASIA conta solo le imprese: università pubbliche ed enti come il CNR sono fuori. A
    due cifre una divisione è larga (la 59 comprende i cinema) e un solo stabilimento può decidere un comune.
  - **Fondi europei** (`cordis_horizon`, dati del 27/11/2026): contributo netto di Horizon 2020 e Horizon Europe, per
    **sede di chi lo riceve**. Il CNR porta a Roma anche i suoi istituti altrove. CORDIS non ha il codice ISTAT: si
    abbinano nome della città e CAP (più l'elenco ISTAT delle località, per le frazioni) e si colloca il 99,9% dei fondi.
    I 16 milioni restanti sono nel totale Italia e in nessuna provincia o regione: **qualche comune risulta più basso del
    vero, o a zero**, perché il file scrive solo una frazione o un nome che non si riconosce. L'elenco dei 37 nomi non
    abbinati è in `docs/fonte_cordis_verifica.md`. Coordinate
    e NUTS del file non si usano: sono spesso sbagliati. Horizon 2020 torna col dato della Commissione (−0,9%); per
    Horizon Europe non c'è un totale ufficiale con cui confrontarsi. Dettagli in `docs/fonte_cordis_verifica.md`.
  - **Restano fuori**: produzione scientifica (OpenAlex, chiave o copia enorme), brevetti UIBM (nessun dataset aperto per
    comune), spin-off universitari (nessun elenco aperto), venture capital (dati a licenza), OpenCoesione (pesa verso il Sud
    per costruzione), Italian Rainforest (nessun export, licenza del database da confermare).

## Livelli dell'originale non presenti

| File | Cosa mostrava in usaciv | Perché manca |
|---|---|---|
| `military.json` | basi e personale militare | Omesso per decisione (CLAUDE.md, "Livello militare: omesso nella prima versione"). Il frontend non lo richiede (`OMITTED_DATA`) |
| `trade.json` | rotte commerciali tra aree | Non fatto in questa versione. Esiste una fonte aperta (ISTAT, trasporto merci su strada, matrice origine-destinazione tra regioni, CC BY 4.0) ma è regionale, non provinciale: da valutare. Il frontend non lo richiede |
| `disasters.json` | calamità dichiarate | Nessuna fonte equivalente alle dichiarazioni FEMA scelta; il rischio arriverà con la lente DotLink (fase 3b, rischio su tutta Italia) |
- **Redditi bassi** (campo e lente `poverty`, `mef_redditi`, anno d'imposta 2024): in Italia non esiste un tasso di
  povertà per comune (ISTAT lo pubblica solo per ripartizione e regione). Al suo posto c'è la quota dei contribuenti
  con un reddito complessivo dichiarato tra 0 e 10.000 € sul totale dei contribuenti con reddito complessivo. Conta
  persone e non famiglie, solo il reddito IRPEF dichiarato (esclusi redditi esenti, tassati a parte e chi non
  dichiara), e la classe «≤ 0» resta fuori perché il MEF la oscura in 1.053 comuni. È alta dove molti lavorano
  all'estero: i valori più alti sono comuni di frontalieri sul confine svizzero (Cavargna, Val Rezzo, Gurro), non i
  più poveri. 4 comuni senza classe pubblicata (Salza di Pinerolo, Balmuccia, Caprauna, Poggio San Vicino) sono
  `null`. Città e regioni nel consigliere sono medie dei comuni pesate sui residenti, segnate «≈».
- **Distretti** (`districts.json`, ISTAT ASIA 2024 + istituzioni pubbliche 2020): la regola è quella dell'originale
  (quoziente di localizzazione ≥ 1,25 con ≥ 1.000 addetti o l'1%, oppure una specializzazione ≥ 3), sui settori Ateco a
  2 cifre invece dei NAICS. Differenze da sapere:
  - ASIA non pubblica retribuzioni, quindi niente «retribuzione media»; c'è un solo anno, quindi niente variazione annua.
  - **Università e ricerca pubbliche non ci sono**: il Campus conta solo le imprese (ricerca, software, informatica).
  - **Palazzi del governo** = personale pubblico esclusi scuola, sanità e cultura, anno **2020**. Nel Sud è il distretto
    più forte di molte province: è un dato vero, non un difetto.
  - Porto e Aeroporto contano solo il trasporto (Ateco 50 e 51): i servizi portuali e aeroportuali sono nella divisione
    52 con tutta la logistica. Il Porto richiede che la città tocchi l'acqua (mare o lago); i fiumi non contano.
  - L'**Accampamento** non c'è (livello militare omesso). La specializzazione «navi, aerei e treni» (Ateco 30) sta nella
    Zona industriale.
  - I nomi dei distintivi seguono i distretti industriali italiani (moda, pelle, mobile, ceramica…): sono etichette
    scritte nel codice (`pipeline/build/districts.py`), i numeri vengono tutti dal registro.
- **Cittadini** (`citizens.json`): le righe di figure della vista città sono rifatte con dati ISTAT recenti, perché
  per provincia l'ISTAT non pubblica dopo il 2011 né i **mestieri** né **come si va al lavoro** (verificato sulle 71
  tavole Eurostat del censimento 2021: professione solo per regione, pendolarismo assente):
  - **Lavoro** = occupati residenti per **settore** (censimento 2021, 6 settori), non per mestiere. Le figure riusano
    i disegni dell'originale per il settore più vicino (il contadino per l'agricoltura, l'operaio per l'industria…).
  - **Spostamenti**: riga tolta. La matrice del pendolarismo 2011 avrebbe il mezzo di trasporto, ma è di 15 anni fa.
  - **Origini** diventa **Cittadinanza** (italiani e stranieri al 1° gennaio 2025): il luogo di nascita per provincia
    esiste solo come Italia/estero (censimento 2021), la cittadinanza è più recente e per comune.
  - **Istruzione**: la categoria americana «qualche anno di università» non esiste; la laurea triennale (5%) è bassa
    perché i laureati del vecchio ordinamento contano come magistrale.
- **Disoccupazione** (`istat_lavoro`, censimento permanente 2024): in cerca di occupazione ÷ forze di lavoro,
  residenti di 15 anni e più. Sono **stime** ISTAT (il censimento permanente rileva la condizione professionale con
  indagini campionarie), non conteggi: nei comuni piccoli possono essere molto incerte e vanno lette con cautela
  (il valore più alto, Longobardi, è pubblicato così da ISTAT e non è corretto a mano). Province, regioni e Italia sono
  somme dei comuni; la somma nazionale coincide con la riga Italia del file (verificato a ogni `process`). Il file è
  stato salvato dal browser di un telefono perché esploradati.istat.it blocca un indirizzo dopo poche richieste
  ripetute; l'URL esatto è nel manifest. Non è il tasso dell'indagine sulle forze di lavoro (RCFL, 15-74 anni), il dato nazionale ufficiale (6,5% nel
  2024 contro il 7,15% del censimento): l'interfaccia scrive «censimento» in ogni etichetta e mostra il tasso RCFL
  accanto a quello nazionale (fonte `eurostat_disoccupazione`), senza mescolare le due misure sulla mappa.
- **Istruzione** (`istat_istruzione`, censimento permanente 2024, stime campionarie ISTAT): ISTAT omette dal file le
  celle a zero; 8.992 celle sono ricostruite **solo** quando i totali stampati nello stesso file le determinano
  esattamente (sono tutte zeri). Il dottorato non si separa dalla laurea magistrale per fascia d'età.
- **Stranieri** (`istat_stranieri`, 1° gennaio 2025): cittadinanza straniera, non luogo di nascita (l'originale usava
  i nati all'estero).
- **API ISTAT (SDMX)**: durante la costruzione il server `esploradati.istat.it` è stato irraggiungibile per decine di
  minuti; popolazione e stranieri vengono dai file di demo.istat.it, gli altri dataset ISTAT dall'API quando
  rispondeva. Rilanciare la pipeline può richiedere più tentativi.
- **Lenti DotLink** (potenziale solare, prospettiva urbana con prezzi OMI, rischio): non presenti. Il piano le prevede
  "solo se l'export è pronto": l'export per comune dai repo privati non esiste ancora, e il rischio copre oggi 4
  regioni su 20 (fase 3b da fare in RiskAnalytics). Vedi anche le licenze a monte in `docs/LICENZE.md`.
- **Isole minori**: con esagoni di 3 km un'isola sotto i ~20 km² non riempie la maggioranza di un esagono. Regola:
  un comune che nessun punto di campionamento raggiunge rende terra l'esagono di mare che contiene il suo centro, se
  quell'esagono ha al massimo un vicino di terra. Così compaiono Lampedusa e Linosa, Ponza, Ventotene, Ustica, le
  Tremiti, Capri, Procida, Salina. Effetto collaterale: anche le punte di Monte di Procida e Portofino guadagnano un
  esagono. I 152 piccoli comuni di terraferma senza esagono proprio contano comunque nelle lenti (al centro).
- **Meraviglie** (`wonders.json`): 61 siti UNESCO su 62 (la Ferrovia Retica ha su Wikidata solo punti in Svizzera);
  24 parchi nazionali senza confine; i 20 atenei non telematici con più iscritti, posti sulla città della provincia
  del codice MUR (Roma e Milano ne raccolgono diversi sulla stessa cella). Wikidata non distingue i siti UNESCO
  culturali da quelli naturali: tutti "landmark". Alcuni nomi UNESCO sono in inglese dove Wikidata non ha l'etichetta
  italiana. I disegni delle meraviglie sono generici per tipo (l'originale li sceglieva a mano per i siti USA).

## Interfaccia

- **Indirizzo del sito**: `https://italiaciv.marcoreds.com/` (in `web/index.html` e in `SITE_URL` di
  `web/js/app/share.js`), confermato il 27/11/2026.
- **Schede senza dati**: nella vista città le parti che dipendono dai livelli omessi (Accampamento militare)
  non compaiono; la riga «Spostamenti» dei cittadini non c'è (vedi sopra).
- **Testi dai dati in inglese**: titoli e descrizioni di alcune fonti internazionali (ETOPO, Natural Earth, WorldCover)
  nell'Almanacco restano in inglese, come li dà il registro delle fonti.
- **Disegni delle meraviglie** generici per tipo; le icone delle centrali a olio e a biomasse ricadono sull'emoji.
