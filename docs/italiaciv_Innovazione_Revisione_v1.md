# Consigliere Innovazione: revisione dell'interfaccia

Versione 1, 5 dicembre 2026. Scritto in chat con Reds dopo aver guardato
https://italiaciv.marcoreds.com/#advisor=innovation in Chrome, da desktop (finestra di circa 1.500 px).
Non provato da telefono, console non controllata.

Il contenuto è giusto e completo: i cinque punti di `italiaciv_Innovazione_Brief_v1.md` ci sono tutti e il blocco
«Da leggere con cautela» è la parte migliore. Le modifiche qui sotto riguardano ordine, ripetizioni e leggibilità.
Sono sette, in ordine di importanza. Come sempre: se guardando il codice una proposta non regge, segnalalo a Reds
invece di forzarla.

## Deciso da Reds

### 1. Togliere «Rilievo» dai pulsanti della mappa

Nel selettore «MAPPA» del pannello ci sono tre voci: Imprese innovative, Laureati, Rilievo. La terza spegne la lente
e mostra il terreno: dentro un pannello sull'innovazione confonde. Va tolta. Restano due voci.

**Uscita:** il selettore ha solo «Imprese innovative» e «Laureati»; si torna al terreno chiudendo il consigliere o
dalla barra dei livelli in basso, come nel resto dell'app.

## Proposte

### 2. Portare in alto laureati e imprese

Il grafico «Laureati e imprese innovative» e la tabella «i due posti» arrivano dopo tre schermate di classifiche.
Sono il contenuto che distingue questa vista da una classifica qualsiasi. Ordine proposto del pannello:

1. intestazione e i tre numeri;
2. selettore della mappa;
3. laureati e imprese: grafico, poi tabella dei due posti;
4. le classifiche;
5. in cosa sono specializzate;
6. donne e giovani;
7. da leggere con cautela, fonti.

### 3. Tabella dei due posti: una colonna con lo scarto

Oggi si apre ordinata per quota di laureati: Roma, Milano, Bologna, Trieste. Non sorprende nessuno. La storia è
più giù: Siena 10ª per laureati e 50ª per imprese, Firenze 5ª e 19ª, Pescara 6ª e 24ª.

- Aggiungere una colonna «scarto» = posto per imprese meno posto per laureati.
- Ordinamento iniziale per scarto, dal più alto.
- È una differenza fra due posti in classifica già pubblicati: un'aritmetica, non una stima. La nota deve dirlo, e
  ricordare il limite già scritto (i laureati sono contati dove vivono, le imprese dove hanno la sede legale).

**Uscita:** la tabella si apre sulle province con più laureati che imprese; le altre colonne restano ordinabili.

### 4. Una sola classifica principale

In «Le classifiche» le prime dodici province a barre sono seguite subito dalla tabella con gli stessi valori nello
stesso ordine. Tenerne una: la tabella, che ha la ricerca e tutte le 107 province, con la barra dentro la colonna
«ogni 10k» come già fa.

### 5. L'avvertenza sui bandi accanto alla classifica

Benevento seconda, Avellino quinta, Ascoli Piceno sesta: è la prima cosa che un visitatore fotografa. L'avvertenza
c'è, ma nella legenda in alto a destra e in fondo al pannello. Aggiungere una riga sotto il titolo della classifica,
per esempio: «Un tasso alto conta le iscrizioni al Registro: dove ci sono stati bandi regionali i numeri crescono
anche per questo.» Il testo definitivo lo sceglie Reds.

### 6. Grafico: togliere la terza variabile e segnare i punti giusti

- Il colore oggi indica la quota a prevalenza femminile. Non c'entra con la domanda del grafico e lo rende più
  difficile da leggere. Proposta: un colore solo, oppure tre colori per Nord, Centro e Mezzogiorno (ripartizioni
  ISTAT). La prevalenza femminile ha già la sua sezione.
- Dire in legenda cosa rappresenta la dimensione dei cerchi, se non è già scritto.
- Le etichette segnano i punti in alto (Milano, Benevento, Trieste, Avellino, Ascoli Piceno), mentre il testo invita
  a guardare in basso a destra. Etichettare anche i primi punti di quel quadrante: più laureati della media, meno
  imprese della media.

### 7. «Donne e giovani»: soglia più alta

Frosinone è prima con 16 imprese su 59, Teramo sesta con 10 su 52. Con la soglia a 50 imprese bastano due o tre
casi per cambiare la classifica: è lo stesso problema dei numeri piccoli già risolto per la mappa.

- Confrontare soglia 50, 100 e 150: quante province restano, e quanto cambia la testa della classifica.
- Portare i numeri a Reds prima di scegliere. In alternativa, classifica solo per regione.

## Dopo le modifiche

- `pipeline check` e test verdi.
- Prova da telefono del pannello, che è lungo.
- Aggiornare `STATO.md` e, se cambia una regola sui dati (soglia del punto 7, scarto del punto 3), `LIMITI.md`.
- Il sito si pubblica a mano: `cd web && vercel --prod`, solo con l'ok di Reds.
