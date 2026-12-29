# Fondi europei per la ricerca (CORDIS): verifica della fonte (29 dicembre 2026)

Domanda: i fondi Horizon si possono mettere sulla mappa comune per comune? Risposta breve: **sì**. La quota che si
riesce a collocare è il 98,9% e il totale italiano torna con quello della Commissione a meno dell'1%.

## 1. Fonte e licenza

- Due archivi CSV di CORDIS, Horizon 2020 e Horizon Europe, file del 27/11/2026. Indirizzi e impronte in `FONTI.md`.
- Licenza: avviso di riuso della Commissione (Decisione 2011/833/UE), «© Unione europea, CORDIS». Non è una CC BY.
- Dal file escono solo somme e conteggi per comune. Nessun nome di organizzazione, partita IVA o indirizzo.

## 2. Quanto si riesce a collocare

| | Italia | In un comune | Quota |
|---|---:|---:|---:|
| Fondi, milioni di € | 10.978,4 | 10.860,2 | **98,92%** |
| Righe | 31.516 | 31.072 | 98,59% |

- Il file non ha il codice ISTAT: si abbina il **nome della città**. Sotto il 95% la pipeline si ferma.
- I 118,2 milioni non collocati restano nel totale Italia e in nessuna provincia o regione. Sono quasi tutti frazioni
  («Arcavacata di Rende», «Basovizza Trieste»), refusi e righe senza città: non si indovina.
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
- Un comune senza partecipazioni vale 0 ed è un dato vero, salvo le poche righe non collocate.
- Le partecipazioni contano una volta ogni coppia progetto e organizzazione, nei soli ruoli che ricevono fondi.
