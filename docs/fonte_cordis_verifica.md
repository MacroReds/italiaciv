# Fondi europei per la ricerca (CORDIS): verifica della fonte (29 dicembre 2026)

Domanda: i fondi Horizon si possono mettere sulla mappa comune per comune? Risposta breve: **sì**. La quota che si
riesce a collocare è il 99,9% e il totale italiano torna con quello della Commissione a meno dell'1%.

## 1. Fonte e licenza

- Due archivi CSV di CORDIS, Horizon 2020 e Horizon Europe, file del 27/11/2026. Indirizzi e impronte in `FONTI.md`.
- Licenza: avviso di riuso della Commissione (Decisione 2011/833/UE), «© Unione europea, CORDIS». Non è una CC BY.
- Dal file escono solo somme e conteggi per comune. Nessun nome di organizzazione, partita IVA o indirizzo.

## 2. Quanto si riesce a collocare

| | Italia | In un comune | Quota |
|---|---:|---:|---:|
| Fondi, milioni di € | 10.978,4 | 10.962,2 | **99,85%** |
| Righe | 31.516 | 31.426 | 99,71% |

- Il file non ha il codice ISTAT: si abbina il **nome della città** (31.072 righe). Le altre si collocano solo
  dentro le province del loro **CAP** e solo se resta **un** comune possibile (354 righe): omonimi, frazioni dell'elenco
  ISTAT delle località 2021, comune scritto dentro un testo più lungo, una lettera sbagliata. Sotto il 95% la pipeline si
  ferma.
- **Corretto in revisione.** La prima versione usava solo il nome e collocava il 98,9%. Lasciava a **zero** comuni che i
  fondi li hanno: Vignola (5,3 milioni, omonimo di Vignola-Falesina), San Biagio di Callalta, Assisi, Vinci.
- I 16,2 milioni non collocati restano nel totale Italia e in nessuna provincia o regione: non si indovina. Un comune può
  quindi risultare a zero se il file riporta solo una sua frazione non riconosciuta.
- Nomi non abbinati, come scritti nel file, con le righe: «(vuoto)» 32, «STRADARIO» 7, «SAN DONATO MI» 5, «Emilia» 4, «Dosso Ferrara» 3, «Ghiaroni» 3, «ORRIGIO» 3, «Badia A Settimo» 2, «Colloredo Monte Albano Ud» 2, «VENARIA» 2, «CADRIANO GRANAROLO EMILIA» 1, «CHIUSA SAN MICHELE» 1, «Casalnuovo» 1, «Castelnuovo Garfagnana» 1, «Castesano» 1, «Como-Tavernola» 1, «FONDOTOCE VB» 1, «Fiera Di Primiero» 1, «GE» 1, «GINEPRI» 1, «Lombardia» 1, «PALAZZO ALIPRANDI» 1, «POGLIANO MI» 1, «Pa» 1, «Pacienza» 1, «Paderno» 1, «Piobesi» 1, «S. Donato Milanese» 1, «SAN ROMANO» 1, «SESTO S. GIOVANNI» 1, «San Casciano Val Di Pesa» 1, «Stradario» 1, «Ugento Racale» 1, «VAL DI PESA FI» 1, «Venaria» 1, «Veneto» 1, «Vigarano» 1.
- **Controllo indipendente**: il CAP contraddice il comune trovato in 21 righe, lo 0,05% dei fondi.
- **Le coordinate del file non si usano**: oltre 1.400 righe di Genova, Milano, Napoli, L'Aquila e altre città hanno quelle di Roma.

## 3. Il totale torna?

| Italia, Horizon 2020 | Commissione | italiaciv | Scarto |
|---|---:|---:|---:|
| Contributo UE, milioni di € | 5.699 | 5.648,8 | −0,9% |
| università (HES) | 1.901 | 1.901 | 0,0% |
| imprese (PRC) | 2.108 | 2.059,5 | −2,3% |
| enti di ricerca (REC) | 1.363 | 1.359 | −0,3% |
| enti pubblici (PUB) | 169 | 165 | −2,4% |

Ufficiale: Commissione europea, SWD(2024) 29 final/2, parte 2/2, allegato VI, dati CORDA al 1° gennaio 2023, nella
[copia depositata al Consiglio l'8/12/2025](https://data.consilium.europa.eu/doc/document/ST-5941-2024-ADD-3-REV-1/en/pdf),
che contiene la rettifica. I nostri dati sono di quasi quattro anni dopo: progetti chiusi e contributi rivisti spiegano
uno scarto piccolo, ma la causa esatta non è stata verificata.

**Horizon Europe**: 5.329,6 milioni nel file. Non ho trovato un totale ufficiale per l'Italia alla stessa data: questa
metà non ha un confronto esterno.

## 4. Cosa ricordare leggendo la mappa

- Conta la **sede di chi riceve i fondi**. Il CNR ha sede a Roma: i fondi dei suoi istituti altrove risultano a Roma.
- Un comune senza partecipazioni vale 0 ed è un dato vero, salvo le poche righe non collocate elencate sopra.
- Le partecipazioni contano una volta ogni coppia progetto e organizzazione, nei soli ruoli che ricevono fondi.
