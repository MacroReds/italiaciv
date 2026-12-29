# DECISIONS — italiaciv

Perché abbiamo scelto così. Solo le decisioni che costerebbe ri-litigare. Le scelte di dettaglio
sui dati sono in `LIMITI.md`; le licenze in `docs/LICENZE.md`.

---

### 2026-11-27 · Revisione delle scelte: confermate tutte

Marco ha confermato le scelte della scheda `docs/italiaciv_Revisione_v1.md`: 107 città (province e città
metropolitane), indirizzo **italiaciv.marcoreds.com** (dopo un primo sì a italiaciv.dotlink.ai: con repo e copyright a nome di Marco e senza ancora lenti DotLink, il dominio personale è più coerente), lancio senza i livelli non portati (rotte, cittadini, distretti,
calamità restano idee), e le scelte tecniche (banner sul capoluogo, sigle a tre lettere, confini 2025, esagono 3 km,
telematiche escluse, «Redditi bassi», €/m², lenti DotLink rimandate).

### 2026-11-27 · Copyright del porting a nome di Marco Rossi

La licenza MIT obbliga solo a conservare l'avviso originale: «© 2026 Andrej Karpathy» resta, e sotto c'è
«© 2026 Marco Rossi (porting italiano: italiaciv)» per il lavoro nuovo. A titolo personale come l'originale, non
di Venture Bottega; DotLink è un marchio e compare come firma nel sito, non nella licenza.

### 2026-11-27 · Rese: strada A, Oro dal valore aggiunto provinciale ISTAT

Le rese vengono dagli addetti per settore (strada A), non da indici costruiti a mano. Cibo = occupati
in agricoltura del censimento 2021; Produzione = ASIA B+C+F; Scienza = ASIA J+M; Cultura = ASIA R più
il personale delle istituzioni pubbliche di settore R (IPSTRULCOM 2020). Oro = valore aggiunto ISTAT
2023 per provincia, in euro: il PIL provinciale non esiste. A parità di copertura, **si preferisce ISTAT**.

### 2026-11-27 · Le città sono le 107 province

Il dato economico (valore aggiunto) è provinciale: con 107 città ogni euro ha una casa e nessun elenco
è scritto a mano. Il piano ne prevedeva ~25: **da confermare con Reds**.

### 2026-11-27 · Confini di riferimento al 1° gennaio 2025

Combaciano al 100% con MEF 2024 e ASIA 2024. La versione 2026 rinumera 377 comuni sardi.
I codici 2020-2021 si riportano al 2025 per geometria (SITUAS richiede autenticazione).

### 2026-11-27 · Esagono da 3 km

Misurato contro 4 km: a 3 km il disegno resta più veloce dell'originale USA (96-124 ms contro
136-140) e i comuni piccoli si vedono meglio.

### 2026-11-27 · Certificati: la pipeline si arrangia

istat.it chiude la catena su HARICA 2021, presente nel portachiavi di macOS ma non in
`/etc/ssl/cert.pem`, che è il file letto da Python. Invece di chiedere un `export` a ogni sessione,
`fetch.py` costruisce `.certs/roots.pem` dalle radici di sistema e lo usa; un `SSL_CERT_FILE` già
impostato vince.

### 2026-11-27 · Pubblicazione: profilo personale, storia nuova, marcoreds.com

Repo su MacroReds e non sull'org Venture-Bottega, coerente con il copyright a nome di Marco Rossi. Storia
ripartita da un commit pulito perché i commit di lavoro citavano prodotti DotLink e note riservate; la vecchia
resta nel ramo locale `storia-locale`, mai pushato. Indirizzo italiaciv.marcoreds.com invece di
italiaciv.dotlink.ai: è un progetto personale, non un prodotto DotLink. Basta un record A su GoDaddy, i
nameserver restano dove sono per non spegnere marcoreds.com su Lovable. Deploy da CLI su Vercel Hobby (€0,
uso non commerciale), senza collegamento Git: si pubblica solo quando lo decide Marco.

### 2026-11-27 · Distretti e Cittadini con dati ISTAT recenti

**Distretti**: stessa regola dell'originale (QL ≥ 1,25 o specializzazione ≥ 3, fino a 5, distintivo), su ASIA 2024
per divisione Ateco più istituzioni pubbliche 2020 per i Palazzi del governo. Le specializzazioni della Zona
industriale seguono i distretti italiani (tessile, pelle, mobile, ceramica, occhiali e gioielli…), perché sono
quello che rende riconoscibile una provincia (Prato, Fermo, Pesaro, Modena, Belluno).
**Cittadini**: verificato che per provincia, dopo il 2011, non esistono né i mestieri né il mezzo per andare al lavoro
(71 tavole Eurostat del censimento 2021, ricerca in `docs/ricerca_cittadini_fonti.md`). Marco ha scelto la strada
«solo dati recenti»: lavoro per settore (censimento 2021), età 2025, titoli 2024, cittadinanza 2025; niente
pendolarismo, invece di dati del 2011.

### 2026-11-28 · Revisione del codice del sito: le ipotesi americane rimaste

Dopo l'errore degli abitanti per esagono (scala della mappa presa per chilometri, ×69) una revisione del frontend
cercando le ipotesi di usaciv sopravvissute. Scelte:
- **Quote per settore e QL sul totale dei posti di lavoro**, non sugli occupati residenti: `jobs` sono addetti ASIA
  dove sta l'impresa (agricoltura dal censimento, dove si abita), e divisi per i residenti occupati davano fino al 124%
  (Milano, pendolari) o il 66% (Rieti). Una funzione sola, `web/js/jobs.js`. L'agricoltura nel rapporto «Cibo»
  resta sugli occupati residenti, perché è contata dove si abita.
- **Soglie delle classifiche a misura di province**: 100mila abitanti (106 province su 107) invece di 250mila,
  250mila per la disoccupazione (79 su 107) invece di 500mila. Le soglie di usaciv erano per metropoli americane.
- **Stranieri per comune in counties.json** (stesso dato della lente), così il grafico età-immigrazione non è vuoto;
  detto «stranieri», non «nati all'estero».
- **Commercio**: porti divisi in merci imbarcate e sbarcate (l'unico dettaglio ISTAT per porto), aeroporti con
  passeggeri totali e merci in tonnellate, tutti sulla mappa (la classe «hub» è americana).
- Tolti: classe «pascoli» (WorldCover non ce l'ha), interruttori Militare e Rotte (dati assenti), «Oro: addetti»
  nell'Esploratore (era il valore aggiunto in euro).
- **Controllo automatico del frontend** (`tests/js/invariants.mjs`, lanciato dai test): abitanti degli esagoni ≈
  residenti di ogni provincia, area dell'esagono in km², quote per settore che sommano al 100%. Rimettendo apposta
  i due errori, il controllo li segnala.

### 2026-12-29 · Innovazione: una catena di misure, mai un indice

- **Tre misure affiancate** (alta tecnologia, imprese innovative, fondi Horizon): un punteggio unico nasconderebbe dove la
  catena si interrompe e chiederebbe pesi inventati.
- **Predefinita l'alta tecnologia:** conta tutte le imprese e non dipende da bandi regionali né dalla sede di un grande ente.
- **Soglia unica a 5.000 abitanti:** sopra il tasso del comune, sotto quello della provincia, dichiarato. Conteggi sempre.
- **CORDIS si abbina con nome, CAP e località ISTAT,** mai con le coordinate del file, spesso sbagliate. Solo se resta un
  comune possibile; il resto sta nel totale Italia. Col solo nome Vignola risultava a zero con 5,3 milioni.
- **Spec Kit:** si tiene la specifica corta con requisiti numerati, non tutto l'apparato. Motivi in `SPECKIT_DIARIO.md`.
