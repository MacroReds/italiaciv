# Costituzione di italiaciv

Questa costituzione fissa i principi con cui si lavora a italiaciv quando si usa Spec Kit. Non sostituisce le
regole del progetto: le **richiama**. Le fonti di verità restano:

- `CLAUDE.md`, in particolare le 9 «Regole che non si discutono»;
- `LIMITI.md`, che dichiara cosa ogni fonte non copre;
- `FONTI.md` e `docs/LICENZE.md`, per fonti, edizioni e licenze;
- `docs/DATA_CONTRACTS.md` e `docs/PORTING.md`, per i formati dei dati.

**In caso di conflitto fra questa costituzione e `CLAUDE.md`, vince `CLAUDE.md`.**

## Core Principles

### I. Dati pubblici con fonte, data e licenza

- Ogni numero mostrato sulla mappa o nei pannelli MUST rimandare a una fonte pubblica, alla sua edizione (data) e
  alla sua licenza, registrate in `FONTI.md` e `docs/LICENZE.md` e visibili nell'Almanacco.
- Una fonte entra solo con licenza verificata e compatibile col riuso in un repo MIT. Licenza dubbia = fonte fuori
  (Regola 5 di `CLAUDE.md`).
- Le condizioni d'uso della fonte MUST essere rispettate anche quando limitano ciò che si pubblica. Esempio: dal
  Registro delle imprese si pubblicano solo conteggi, mai elenchi, nomi, codici fiscali o siti delle imprese, e i
  file grezzi restano fuori da git.
- Nella lente Innovazione non entrano dati da prodotti DotLink.

*Perché:* italiaciv esiste per mostrare l'Italia vera con numeri che chiunque può ricontrollare.

### II. Trasparenza sui limiti

- Ogni lente MUST dichiarare, accanto alla mappa, cosa misura e cosa non misura, con la stessa franchezza della
  lente «Redditi bassi», che dice di non essere un tasso di povertà.
- Ciò che si esclude o non si copre MUST finire in `LIMITI.md`, con il motivo.
- Dato mancante = `null`, mai `0`, mai una stima (Regola 1 di `CLAUDE.md`). Dove una fonte non copre, la mappa lo
  mostra come vuoto.

*Perché:* un numero senza i suoi limiti viene letto come più forte di quanto sia; i limiti scritti fanno parte del
dato.

### III. Robustezza statistica sui comuni piccoli

- Nessun tasso MUST essere pubblicato dove il denominatore è troppo piccolo per reggerlo. Il caso di riferimento è
  Ruffrè-Mendola: 406 abitanti, prima in classifica con una sola impresa.
- Ogni tasso comunale ha una **soglia di abitanti dichiarata**. Sotto la soglia si mostra il valore del livello
  superiore (la provincia), e si scrive che è quello della provincia.
- Niente indici compositi e niente stime: più misure si mostrano **affiancate**, ognuna con la sua fonte.

*Perché:* in Italia il 45% dei comuni ha meno di 2.000 abitanti (3.545 su 7.896, ISTAT 2025); un tasso su pochi
casi è rumore che sembra una notizia.

### IV. Gratis e senza registrazione

- Il sito MUST restare statico, gratuito, senza account e senza cookie di profilazione.
- I dati MUST essere scaricabili dalla pipeline senza chiavi né registrazione. Le eccezioni sono documentate una
  per una (oggi: la fornitura OMI e gli elenchi del Registro, scaricati a mano).

*Perché:* chiunque deve poter aprire la mappa e rifare la pipeline senza chiedere permesso a nessuno.

### V. Mobile first

- Circa tre visite su quattro arrivano da telefono (72% dei visitatori dal 23/11 al 28/12/2026, Vercel Analytics).
- Ogni lente, legenda e pannello nuovo MUST essere provato a 375 px di larghezza prima di dirsi finito: niente
  testo tagliato, niente tabelle che escono dallo schermo, comandi toccabili col dito.

*Perché:* se una cosa funziona solo sul computer, per la maggior parte dei visitatori non esiste.

### VI. Verifica eseguendo

- `pipeline check` è il cancello: un FAIL blocca (Regola 8 di `CLAUDE.md`). Ogni modulo nuovo ha il suo test.
- Si unisce per codice ISTAT, mai per nome (Regola 3). Dove la fonte non ha il codice ISTAT, l'abbinamento per nome
  o CAP è ammesso solo misurando e dichiarando la quota abbinata e ciò che resta fuori.
- Prima di ogni commit, i numeri si ricontrollano su comuni noti a Reds: **Roma, Milano, Latina, Fiumefreddo
  Bruzio, Ruffrè-Mendola**.
- Uno strumento di misura nuovo (API, download, abbinamento) si prova prima su un caso di cui si conosce la
  risposta: uno zero può essere un errore dello strumento.

*Perché:* «sembra giusto» non è una verifica; un errore nei dati pubblicati costa più di un giorno di controlli.

## Vincoli del progetto

- **Stack:** pipeline in Python con la sola libreria standard; frontend in ES modules e Canvas 2D, senza framework,
  senza npm, senza build; sito statico su Vercel.
- **Flusso dei dati:** fonte → `data/interim` → builder → `web/data` (Regola 7). Le fonti non sanno nulla di
  esagoni o interfaccia.
- **Contratti:** gli id dei campi dell'originale restano; un significato nuovo si documenta in `docs/PORTING.md`
  (Regola 6).
- **Perimetro:** una funzionalità tocca solo ciò che le serve; le altre lenti e i dati che non la riguardano restano
  intatti.
- **Licenza del repo:** MIT, crediti a Karpathy visibili, nessun elemento del marchio del gioco (Regola 9).

## Flusso di lavoro e cancelli

- Si lavora per fasi. A fine fase ci si ferma, si riassume a Reds cosa è stato fatto e come è stato verificato, e
  si aspetta il suo ok prima della fase successiva.
- Commit piccoli con messaggi in italiano, uno per modulo o per task. `docs/PORTING.md` e `docs/LICENZE.md` si
  aggiornano nello stesso commit in cui cambia una fonte.
- Push, deploy e qualunque invio all'esterno solo con l'ok esplicito di Reds.
- Una funzionalità è finita quando: `pipeline check` passa, i test passano, i cinque comuni di verifica tornano, il
  pannello è provato a 375 px, e fonti e limiti sono scritti.

## Governance

- Questa costituzione si emenda solo con l'ok di Reds, che è responsabile e revisore dei dati.
- Versione semantica: MAJOR per un principio tolto o ridefinito, MINOR per un principio o una sezione nuova,
  PATCH per chiarimenti di forma.
- Ogni specifica, piano e lista di task prodotti con Spec Kit MUST essere coerente con questi principi; uno
  scostamento va giustificato per iscritto nel piano, alla voce dei controlli sulla costituzione.
- Per tutto ciò che qui non è scritto valgono `CLAUDE.md` e `docs/PIANO.md`.

**Version**: 1.0.0 | **Ratified**: 2026-12-28 | **Last Amended**: 2026-12-28
