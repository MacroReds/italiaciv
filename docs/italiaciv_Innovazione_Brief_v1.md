# Vista Innovazione: brief per la sessione di Claude Code

Versione 1, 4 dicembre 2026. Scritto in chat con Reds dopo aver letto il repo (commit del 4/12, lente `startups`).
Sono **proposte da verificare**, non ordini: per ogni punto vale la regola di sempre, prima la fonte e la licenza,
poi il codice. Dove una verifica dà esito diverso da quanto scritto qui, vince la verifica.

> **Stato al 4/12/2026** (commit `798216f`, online): **punto 1 fatto** (startup + PMI innovative + incubatori come
> conteggi; fonte e note legali in `docs/fonte_startup_verifica.md` §6) e **punto 2 fatto** (mappa per provincia, tasso
> del comune dai 10.000 abitanti; confronto dei numeri in §7). Nome scelto: «Innovazione». Due correzioni emerse dalla
> verifica: gli incubatori non si sommano (10 sono anche startup o PMI) e il passaggio startup → PMI non si vede dai
> file attuali (serve un elenco vecchio dallo storico). Restano i punti 3, 4 e 5.

## Perché questo brief

La lente Startup è online ed è fatta bene: solo conteggi, fonte citata, limiti scritti in `LIMITI.md`.
Il dubbio di Reds è se la direzione sia giusta. Risposta: giusta ma stretta, per due motivi.

1. **Misura uno status, non l'ecosistema.** "Startup innovativa" è un'iscrizione che dà agevolazioni e scade. Le
   imprese cresciute ne escono, quindi la lente mostra chi è nato da poco. Il totale inoltre cala per effetto della
   legge 193/2024 (requisiti più stretti per restare iscritti): circa 14.000 a inizio 2023, 11.582 al 30/11/2026.
   Un confronto nel tempo racconterebbe la norma più che l'economia.
2. **Numeri piccoli.** In `web/data/lenses.json` la lente ha 12.856 esagoni con dato, 6.467 a zero, massimo 27,03
   startup ogni 10.000 abitanti. Una sola startup in un comune piccolo supera Milano: la scala premia il caso.

## Proposte, in ordine di priorità

### 1. Allargare a "imprese innovative"

Lo stesso portale (startup.registroimprese.it) pubblica anche le **PMI innovative** (3.315 in Italia a dicembre 2026)
e gli **incubatori certificati**. Una startup può passare alla sezione PMI innovative: lì si ritrova una parte di
quelle cresciute.

- Da verificare: tracciato dei due file (stessi campi di `startup.csv`?), stesse condizioni d'uso, stesso scarico a mano.
- Se regge: `registro_startup` diventa una fonte con tre elenchi; conteggi separati e somma.
- Gli incubatori sono pochi: più adatti a simboli sulla mappa che a una lente.

**Uscita:** totali per regione uguali a quelli pubblicati sul portale per ciascun elenco; nessun nome d'impresa
in `data/interim` né in `web/data`.

### 2. Togliere il rumore dei numeri piccoli

Opzioni da confrontare sui dati, portando i numeri a Reds prima di scegliere:

- tasso calcolato per provincia e mostrato sugli esagoni della provincia;
- tasso per comune ma solo sopra una soglia minima di residenti o di imprese, `null` sotto soglia;
- presenza (sì/no o conteggio) come simbolo, tasso solo nei pannelli.

**Uscita:** la classifica dei primi 20 territori non contiene comuni entrati per una o due imprese; la regola è
scritta nella nota della lente e in `LIMITI.md`.

### 3. Un consigliere "Innovazione"

Una lente è una fra dodici. Un pannello dedicato, come gli altri consiglieri, con:

- classifiche per provincia e per regione (totale e per 10.000 abitanti);
- quota di imprese a prevalenza femminile e giovanile;
- grafico a dispersione collegato alla mappa.

### 4. Lo scarto fra talento e impresa

È il contenuto più interessante e il più vicino al mestiere di un venture studio: dove ci sono laureati ma poche
imprese innovative. I laureati per comune ci sono già (`istat_istruzione`, lente `bachelors`).

- Forma prudente: due colonne affiancate nell'esploratore e nel grafico a dispersione. Niente indice inventato,
  niente "startup attese": sarebbe una stima, e la regola è che le stime non entrano.
- Livello consigliato: provincia.

### 5. Specializzazione

Con le sezioni ATECO dell'elenco si può dare un distintivo alle città (software, ricerca, manifattura, energia),
con lo stesso meccanismo dei distretti. Confrontare **startup con startup** (quota della sezione nella provincia
contro quota nazionale fra le startup), così il passaggio ATECO 2007 → 2025 non crea problemi.

## Più avanti, solo se la fonte regge

- **Fondi pubblici:** Smart&Start (Invitalia) e OpenCoesione, già indicati in `docs/fonte_startup_verifica.md` come
  open data per comune. Da verificare licenza e chiave territoriale.
- **Brevetti e spin-off universitari:** direbbero dove nasce la tecnologia. Non è stato verificato se esistono dati
  aperti sotto il livello regionale.

## Fuori perimetro

- Venture capital privato (Crunchbase, Dealroom): dati a licenza.
- Elenco delle imprese, nomi, codici fiscali, siti: vietato dalle condizioni d'uso, già deciso.
- Serie storiche del numero di iscritte: fuorvianti finché la norma cambia il perimetro.

## Domande per Reds prima di partire

- Si parte dal punto 1 e 2 insieme, o si vuole prima il consigliere?
- Nome della vista: "Innovazione" o "Startup"?
- Il confronto laureati/imprese si pubblica, o resta prima in locale per guardarlo insieme?
