# Feature Specification: Lente Innovazione come catena di misure affiancate

**Feature Branch**: `feature/lente-innovazione-speckit` (esistente; la cartella della specifica è `specs/001-lente-innovazione`)

**Created**: 2026-12-28

**Status**: Draft

**Input**: Descrizione di Reds (28/12/2026): la lente Innovazione diventa una *catena* dell'innovazione, con misure
affiancate da fonti aperte diverse, senza indice composto e senza stime. Testo completo nel diario dell'esperimento
(`SPECKIT_DIARIO.md`) e nel brief del 5/12 (`docs/italiaciv_Innovazione_Brief_v1.md`).

## Clarifications

### Session 2026-12-28

- Q: I fondi europei CORDIS entrano già in questa prima versione della lente? → A: Sì, come ultimo anello della
  catena (US4, P3), con l'abbinamento ai comuni misurato e dichiarato; se l'abbinamento non regge, la lente esce con
  le prime due misure e CORDIS resta un lavoro aperto.
- Q: Quale numero dei fondi europei colora la mappa quando si sceglie quella misura? → A: Il contributo UE in euro
  per abitante; il numero delle partecipazioni resta nella scheda e nel consigliere.
- Q: Horizon 2020 e Horizon Europe si sommano in un solo numero sulla mappa? → A: Sì, somma dei due programmi
  (2014 a oggi) sulla mappa; nella scheda la divisione per programma.

### Allineamenti dal piano (2026-12-29)

Correzioni nate provando i file veri; motivi in [research.md](./research.md).

- Licenza di CORDIS: «Commission reuse notice» (Decisione 2011/833/UE), non CC BY 4.0 (FR-006).
- Terzo gruppo di partecipanti, «altri», per fondazioni e associazioni (FR-005).
- ASIA copre solo le imprese: università ed enti pubblici sono fuori dall'alta tecnologia (Cosa NON misura, FR-014).
- Il controllo sugli zeri di ASIA esisteva già nel repo (FR-009).
- Testi della legenda accorciati: le prime bozze non stavano in tre righe su telefono (FR-014).
- L'id `startups` resta alla misura del Registro; la voce «Innovazione» apre `hightech` (Assumptions).

## Perché

Oggi la lente Innovazione colora la mappa con un solo numero: startup e PMI innovative iscritte al Registro delle
imprese ogni 10.000 abitanti **della provincia**, dipinto uguale su tutti gli esagoni della provincia. Ha tre difetti:

1. **Misura uno status che scade.** Chi cresce, compie gli anni previsti o supera le soglie esce dall'elenco: una
   provincia con imprese innovative mature può sembrare più povera di una con molte iscrizioni recenti.
2. **È gonfiata dove una regione ha finanziato bandi** riservati alle startup iscritte: Benevento è 2ª e Avellino 5ª
   in Italia.
3. **Non mostra nulla dentro la provincia**: il capoluogo e il paese di montagna hanno lo stesso colore.

Una sola fonte non può dire dove nasce l'innovazione. Più fonti indipendenti, affiancate, mostrano invece **dove la
catena si interrompe**: un territorio con molte imprese innovative iscritte ma pochi addetti nei settori ad alta
tecnologia e nessun progetto europeo racconta una storia diversa da uno in cui i tre anelli ci sono tutti.

## Cosa misura e cosa NON misura

**Misura**, per comune (sopra la soglia) e per provincia e regione:

| Anello | Misura | Fonte | Perché questa |
|---|---|---|---|
| Imprese innovative | Startup e PMI innovative iscritte ogni 10.000 abitanti | Registro delle imprese, sezione speciale (InfoCamere per il MIMIT), elenchi del 30/11/2026 | È l'unico elenco ufficiale delle imprese che lo Stato riconosce come innovative; è già nella mappa |
| Settori ad alta tecnologia | Quota degli addetti delle unità locali che lavorano nelle divisioni ad alta tecnologia | ISTAT, registro ASIA unità locali, anno 2024 | Conta tutte le imprese, anche quelle cresciute e uscite dal registro; conta dove si lavora (unità locale), non dove ha sede l'impresa |
| Fondi europei competitivi | Partecipazioni e contributo UE a progetti Horizon 2020 e Horizon Europe, divisi fra enti pubblici e di ricerca, imprese e, fra le imprese, PMI | CORDIS, Commissione europea | Sono fondi assegnati in gara europea per eccellenza, non distribuiti per territorio: misurano la capacità di competere |

Le divisioni ad alta tecnologia sono quelle della definizione Eurostat (*High-tech aggregation by NACE Rev.2*,
annesso 3 dei metadati `htec`, ec.europa.eu/eurostat/cache/metadata/Annexes/htec_esms_an_3.pdf, letto il
28/12/2026):

- manifattura ad alta tecnologia: **21** (farmaceutica) e **26** (computer, elettronica, ottica);
- servizi ad alta intensità di conoscenza e alta tecnologia: **59–63** (cinema e audio, radio-tv,
  telecomunicazioni, informatica, servizi d'informazione) e **72** (ricerca scientifica e sviluppo).

**Non misura:**

- l'innovazione in sé, né la qualità delle idee o dei prodotti;
- il successo delle imprese, il fatturato, la crescita, la sopravvivenza;
- il capitale di rischio privato (venture capital) e i brevetti;
- dove lavorano davvero le persone delle imprese innovative: il Registro conta la **sede legale**;
- dove si fa davvero la ricerca finanziata da CORDIS: conta la **sede del partecipante**, e un ente nazionale con
  sede legale a Roma porta a Roma anche i progetti dei suoi istituti sparsi in Italia;
- chi lavora nella ricerca pubblica: il registro ASIA conta solo le imprese, quindi università pubbliche ed enti come
  il CNR non sono fra gli addetti ad alta tecnologia;
- la ricerca e la produzione scientifica delle università (rinviata: vedi Non-obiettivi).

## Per chi

- **Chi visita italiaciv**, per tre su quattro da telefono: vuole capire in pochi secondi com'è messo il proprio
  comune e cosa vuol dire il colore.
- **Giornalisti locali e di dati**: vogliono numeri citabili, con fonte, data e limite, e il confronto con la
  provincia, la regione e l'Italia.
- **Amministratori locali e chi lavora nell'ecosistema dell'innovazione** (incubatori, università, associazioni):
  vogliono vedere quale anello della catena manca nel loro territorio.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Vedere la catena del proprio territorio (Priority: P1)

Una persona apre la lente Innovazione dal telefono, tocca il proprio comune e vede le misure della catena una
accanto all'altra, con il valore del comune (o della provincia, se il comune è sotto la soglia), quello della
regione e quello dell'Italia, e i conteggi da cui vengono.

**Why this priority**: è il cuore della richiesta: misure affiancate invece di un numero solo. Senza questo, la lente
resta quella di oggi.

**Independent Test**: aprire la scheda di Roma, Milano, Latina, Fiumefreddo Bruzio e Ruffrè-Mendola a 375 px di
larghezza e controllare che ogni misura abbia valore, conteggio, fonte e confronto, e che i numeri tornino con i
file delle fonti.

**Acceptance Scenarios**:

1. **Given** la lente Innovazione è attiva, **When** la persona tocca Latina (127.796 abitanti), **Then** vede le
   misure del comune di Latina, ognuna con il suo conteggio (imprese iscritte, addetti, partecipazioni), il valore
   della provincia, della regione e dell'Italia, e la fonte con la data.
2. **Given** la lente è attiva, **When** la persona tocca Fiumefreddo Bruzio (3.851 abitanti, sotto la soglia),
   **Then** vede scritto che i tassi sono quelli della provincia di Cosenza, perché il comune ha meno di 5.000
   abitanti, e vede comunque i conteggi del comune.
3. **Given** la lente è attiva, **When** la persona tocca Ruffrè-Mendola (406 abitanti), **Then** nessun tasso del
   comune appare, e il comune non compare in nessuna classifica per tasso.
4. **Given** uno schermo largo 375 px, **When** la scheda è aperta, **Then** tutto il testo si legge senza tagli e
   senza scorrere in orizzontale.

---

### User Story 2 - Colorare la mappa con una misura alla volta (Priority: P1)

La persona vede la mappa colorata con una misura predefinita e può passare alle altre; la legenda dice sempre quale
misura è in mappa, da quale fonte, con quale data e quale limite.

**Why this priority**: la mappa è la prima cosa che si vede; se il colore inganna, la scheda arriva troppo tardi.

**Independent Test**: attivare la lente, leggere la legenda, cambiare misura, verificare che colore e legenda
cambino insieme e che i comuni sotto la soglia prendano il colore della provincia.

**Acceptance Scenarios**:

1. **Given** la persona attiva la lente, **When** la mappa si disegna, **Then** è colorata con la misura
   predefinita (quota degli addetti nei settori ad alta tecnologia) e la legenda lo dice.
2. **Given** la mappa mostra una misura, **When** la persona sceglie un'altra misura della catena, **Then** la mappa
   e la legenda cambiano insieme, e la scelta sopravvive a un link condiviso.
3. **Given** un esagono copre comuni sopra e sotto la soglia, **When** è colorato, **Then** il suo colore viene dai
   tassi dei comuni sopra la soglia e da quelli provinciali per gli altri, pesati come nelle altre lenti.

---

### User Story 3 - Confrontare province e regioni nel consigliere (Priority: P2)

Nel consigliere Innovazione la persona vede le misure della catena affiancate per provincia e per regione, e può
ordinare per una misura alla volta, senza una classifica unica che le sommi.

**Why this priority**: serve a giornalisti e amministratori per il confronto; la mappa e la scheda bastano già a chi
visita.

**Independent Test**: aprire il consigliere, ordinare per ciascuna misura, controllare che Benevento e Avellino
compaiano alti solo nella misura del Registro e che nessuna colonna combini le misure.

**Acceptance Scenarios**:

1. **Given** il consigliere Innovazione è aperto, **When** la persona sceglie la vista per province, **Then** vede
   una riga per provincia con una colonna per misura, ognuna con il suo valore e il suo conteggio.
2. **Given** la vista per province, **When** la persona ordina per una misura, **Then** l'ordine segue solo quella
   misura e nessuna colonna somma o media le misure.

---

### User Story 4 - Fondi europei per tipo di soggetto (Priority: P3)

La persona vede quanti progetti europei e quanto contributo UE arrivano nel territorio, separando enti pubblici e di
ricerca, imprese e PMI, e sa quanta parte dei partecipanti italiani la mappa è riuscita a collocare in un comune.

**Why this priority**: fa parte di questa versione (deciso da Reds il 28/12), ma è l'anello nuovo che richiede una
fonte nuova e un abbinamento senza codice ISTAT, quindi si fa per ultimo. Se l'abbinamento non raggiunge SC-003, la
lente esce con le prime due misure e la catena dichiara il terzo anello come «in arrivo», senza numeri parziali.

**Independent Test**: confrontare il totale italiano di partecipazioni e contributo UE calcolato con quello
pubblicato dalla Commissione europea, e la quota abbinata a un comune con quella dichiarata.

**Acceptance Scenarios**:

1. **Given** i dati CORDIS caricati, **When** la persona apre la scheda di Milano, **Then** vede partecipazioni e
   contributo UE divisi per tipo di soggetto e per programma (Horizon 2020, Horizon Europe), con la data dei dati.
2. **Given** una parte dei partecipanti non si abbina a un comune, **When** la persona legge il limite, **Then**
   trova la quota abbinata e il motivo per cui il resto è fuori.

---

### Edge Cases

- **Comune sotto la soglia di 5.000 abitanti** (5.522 comuni su 7.896, il 70%): niente tasso del comune né
  classifica; si mostra il tasso della provincia, dichiarato come tale, più i conteggi del comune.
- **Comune con conteggio zero sopra la soglia**: il tasso è 0 e si mostra come 0, perché la fonte lo pubblica;
  è diverso da un dato mancante.
- **Dato non pubblicato dalla fonte**: resta vuoto, mai 0. Una divisione ASIA senza riga per un comune è invece
  verificata come zero addetti (vedi Requisiti, FR-009): a Fiumefreddo Bruzio, per esempio, delle otto divisioni ad
  alta tecnologia ne compare una sola (62, informatica, 1,83 addetti).
- **Ente con sede legale in un comune e attività altrove** (CNR, grandi imprese, ministeri): i numeri restano sulla
  sede; il limite lo dichiara con l'esempio di Roma.
- **Partecipante CORDIS non abbinabile a un comune** (città scritta in modo diverso, sede all'estero di un ente
  italiano): resta fuori dai comuni, entra nel totale Italia, e la quota fuori si dichiara.
- **Comune nato o fuso dopo la data di una fonte**: si riporta ai confini comunali usati dalla mappa (1° gennaio
  2025), come per le altre lenti; ciò che non si riporta si dichiara.
- **Province con pochissime imprese iscritte** (per esempio una sola provincia con una specializzazione su pochi
  casi): valgono le soglie già usate per i distintivi di specializzazione.

## Requirements *(mandatory)*

### Functional Requirements

**Misure e fonti**

- **FR-001**: La lente MUST mostrare tre misure affiancate: imprese innovative iscritte ogni 10.000 abitanti, quota
  degli addetti nelle divisioni ad alta tecnologia Eurostat (21, 26, 59–63, 72), partecipazioni e contributo UE a
  Horizon 2020 e Horizon Europe **sommati** (dal 2014 alla data di estrazione di CORDIS), con la divisione per
  programma visibile nella scheda.
- **FR-002**: La lente MUST NOT calcolare né mostrare un indice composto, una media delle misure o una classifica
  unica che le combini.
- **FR-003**: Ogni misura MUST indicare fonte, data dei dati e licenza nella legenda, nella scheda e nell'Almanacco.
- **FR-004**: Dal Registro delle imprese MUST essere pubblicati solo conteggi: mai nomi, codici fiscali, siti o
  elenchi di imprese.
- **FR-005**: La misura CORDIS MUST separare università, ricerca ed enti pubblici, imprese (e, fra le imprese, PMI)
  e altri soggetti, secondo la classificazione dei partecipanti pubblicata da CORDIS.
- **FR-006**: CORDIS entra solo dopo aver verificato sul file scaricato la licenza (riuso consentito
  citando la fonte, Decisione 2011/833/UE; attribuzione «© Unione europea, CORDIS»), i campi disponibili (città, codice postale, contributo, tipo di soggetto) e che il
  totale italiano calcolato coincida con quello pubblicato dalla Commissione europea, con lo scarto dichiarato.

**Comuni piccoli e dati mancanti**

- **FR-007**: Per ogni comune con almeno 5.000 abitanti la lente MUST mostrare il tasso del comune; per ogni comune
  sotto i 5.000 MUST mostrare il tasso della sua provincia, dichiarando che è quello della provincia e perché.
- **FR-008**: I conteggi del comune (imprese, addetti, partecipazioni) MUST essere visibili nella scheda anche sotto
  la soglia.
- **FR-009**: Un valore non pubblicato dalla fonte MUST restare vuoto, mai 0, mai stimato. Eccezione verificata:
  in ASIA una divisione senza riga per un comune vale **zero addetti**, perché in tutti i 7.896 comuni le divisioni
  sommate così danno esattamente il totale della loro sezione (C, J, M) e le sezioni il totale del comune (verifica
  del 28/12/2026, scarto massimo pari all'arrotondamento). La regola è già in `LIMITI.md` e la
  build già si ferma se un'edizione futura di ASIA la rompe; la misura nuova MUST usare la stessa regola, con un test.
- **FR-010**: Nessuna classifica per tasso MUST includere comuni sotto la soglia.

**Abbinamento ai comuni**

- **FR-011**: Ogni dato MUST essere riportato al codice ISTAT del comune sui confini del 1° gennaio 2025. Dove la
  fonte non ha il codice (Registro, CORDIS), l'abbinamento per nome e codice postale MUST misurare e dichiarare la
  quota abbinata e l'elenco dei casi non abbinati (senza nomi di imprese).

**Mappa, legenda, pannelli**

- **FR-012**: La mappa MUST colorare una misura alla volta. La misura predefinita è la **quota degli addetti nei
  settori ad alta tecnologia**, perché è l'unica delle tre che conta tutte le imprese (anche quelle uscite dal
  Registro), non dipende dai bandi regionali né dalla sede legale di un grande ente, e ha un valore per ogni comune.
- **FR-013**: La persona MUST poter scegliere le altre misure dalla lente, e la scelta MUST restare in un link
  condiviso. Per i fondi europei la mappa colora il **contributo UE in euro per abitante** (con la stessa soglia di
  5.000 abitanti di FR-007); il numero delle partecipazioni, diviso per tipo di soggetto, sta nella scheda e nel
  consigliere.
- **FR-014**: Accanto alla mappa la legenda MUST dichiarare, in al massimo tre righe su telefono, cosa misura, cosa
  non misura e la soglia. Testo di partenza, da rifinire con Reds:
  i tre testi, al massimo 200 caratteri l'uno, sono in [contracts/web-data.md](./contracts/web-data.md).
- **FR-015**: Il consigliere Innovazione MUST mostrare le misure affiancate per provincia e per regione, ordinabili
  per una misura alla volta.
- **FR-016**: La scheda del comune, la legenda e il consigliere MUST essere leggibili a 375 px di larghezza senza
  scorrimento orizzontale.
- **FR-017**: I limiti di ogni misura MUST essere scritti in `LIMITI.md` e le fonti in `FONTI.md` e
  `docs/LICENZE.md`.

**Perimetro**

- **FR-018**: Le altre lenti e i dati che non riguardano questa lente MUST restare invariati.
- **FR-019**: Il distintivo di specializzazione delle startup per provincia e regione e la vista città che già
  esistono MUST continuare a funzionare.

### Key Entities

- **Misura della catena**: un anello (imprese innovative, alta tecnologia, fondi europei) con nome, unità, fonte,
  data, licenza, testo del limite e direzione (più alto non vuol dire per forza meglio: la scala è neutra).
- **Valore territoriale**: per un comune, una provincia, una regione o l'Italia, il conteggio, il denominatore
  (abitanti o addetti), il tasso, e se il tasso è del comune o ripreso dalla provincia.
- **Partecipazione CORDIS**: un partecipante italiano a un progetto, con tipo di soggetto, contributo UE,
  programma (H2020 o Horizon Europe) e comune abbinato o «non abbinato».
- **Soglia**: 5.000 abitanti, unica per tutte le misure, scritta nei dati pubblicati.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Per i cinque comuni di verifica (Roma, Milano, Latina, Fiumefreddo Bruzio, Ruffrè-Mendola), ogni
  numero mostrato si ricalcola a mano dai file delle fonti e coincide.
- **SC-002**: Nessun comune sotto i 5.000 abitanti ha un tasso proprio, né compare in una classifica per tasso
  (verifica automatica su tutti i 7.896 comuni).
- **SC-003**: Il totale italiano di partecipazioni e contributo UE calcolato coincide con quello pubblicato
  dalla Commissione europea, o lo scarto è dichiarato con la causa; almeno il 95% del contributo UE ai partecipanti italiani è
  collocato in un comune, oppure la quota reale è dichiarata nel limite.
- **SC-004**: A 375 px, chi apre la lente legge cosa misura il colore e il suo limite senza toccare nulla.
- **SC-005**: Ogni misura ha fonte, data e licenza visibili, e ogni esclusione è in `LIMITI.md`.
- **SC-006**: Il cancello di qualità del progetto (`pipeline check`) passa senza FAIL e i test esistenti
  continuano a passare.
- **SC-007**: Benevento e Avellino non sono fra le prime dieci province nella misura predefinita, oppure la legenda
  spiega perché lo sono. (Serve a controllare che la misura predefinita non erediti l'effetto bandi.)

## Non-obiettivi

Fuori da questa versione, ognuno con il motivo:

1. **Produzione scientifica (OpenAlex)**: richiede una chiave d'accesso o lo scarico della copia completa, molto
   grande; la costituzione chiede dati scaricabili senza chiavi. Decisione rinviata a Reds.
2. **Italian Rainforest** (mappa degli abilitatori dell'ecosistema): nessun file scaricabile e licenza del database
   non confermata; i contenuti del sito sono dichiarati CC BY 4.0 ma la mappatura è partecipativa e senza metodo
   dichiarato.
3. **Brevetti (UIBM)**: dati per provincia di deposito, nessun dataset aperto per comune o per titolare.
4. **Spin-off universitari**: l'indagine Netval non pubblica un elenco aperto.
5. **Capitale di rischio privato**: i dati sono a pagamento o con licenza che non permette il riuso.
6. **OpenCoesione e fondi di coesione**: sono distribuiti per territorio e pesano verso il Sud per costruzione;
   affiancati ai fondi competitivi confonderebbero due cose diverse.
7. **Indice composto o classifica unica**: escluso per principio (costituzione, principio III).
8. **Dati da prodotti DotLink**: esclusi da questa lente.
9. **Serie storiche del Registro**: la lente usa un'edizione degli elenchi; l'andamento nel tempo è un lavoro a sé.
10. **Modifiche alle altre lenti**: fuori perimetro.

## Assumptions

- La soglia di 5.000 abitanti vale per tutte e tre le misure, anche per la quota di addetti, il cui denominatore
  sono gli addetti e non gli abitanti: una sola regola è più facile da spiegare.
- La misura CORDIS usa il contributo UE netto al partecipante come pubblicato da CORDIS, non il costo totale del
  progetto.
- Il Registro resta all'edizione del 30/11/2026 già nel repo; un aggiornamento degli elenchi non fa parte di questo
  lavoro.
- ISTAT ASIA 2024 è già nel repo per comune e divisione, sui confini del 1° gennaio 2025.
- Il comune sotto i 1.000 abitanti fra quelli di verifica è Ruffrè-Mendola, scelto da Claude perché è il caso che
  aveva rotto la prima classifica (Reds non ne aveva indicato uno).
- L'id `startups` resta alla misura del Registro, così i link condivisi mostrano ciò che mostravano; la voce
  «Innovazione» delle lenti apre la misura predefinita.
