# Research: lente Innovazione

Misure fatte il 29/12/2026 sui file veri, con script di prova fuori dal repo. Vanno rifatte dal codice definitivo.

## R1. Come si mostrano tre misure in una lente

- **Decisione**: tre lenti in `lenses.json` (`hightech`, `startups`, `horizon`) con `family: "innovazione"`. Nel menu
  delle lenti la famiglia è una voce sola, «Innovazione», che apre `hightech`; la legenda ha il selettore.
- **Perché**: colore, istogramma, suggerimento sulla mappa e link `#lens=` funzionano già per ogni lente. I vecchi
  link `#lens=startups` aprono la misura che mostravano.
- **Scartate**: una lente sola con più serie di valori (tocca mappa, minimappa e indirizzo); tre voci separate nel
  menu (la catena non si vedrebbe).

## R2. Abbinamento di CORDIS ai comuni

- **Decisione**: solo nome della città, normalizzato come per il Registro, più tre casi: nome inglese (Rome, Milan,
  Florence…), sigla in coda («GENOVA GE», «MEDA (MB)»), nome della provincia in coda. Quello che non si abbina resta
  fuori dai comuni e dentro il totale Italia.
- **Misura**: 98,9% dei fondi e 98,6% delle righe. SC-003 chiedeva il 95%.
- **Superato in revisione (T023)**: col solo nome alcuni comuni risultavano a zero a torto. Con nome, CAP e località ISTAT,
  come chiedeva FR-011, si colloca il 99,85% (`docs/fonte_cordis_verifica.md`).
- **Controllo indipendente**: il CAP contraddice il comune trovato in 21 righe, lo 0,05% dei fondi.
- **Scartate le coordinate e il NUTS del file**, che sembravano la via più comoda. Sono sbagliate in molte righe:
  oltre 1.400 righe di Genova, Milano, Napoli, L'Aquila e altre città hanno le coordinate di Roma. Usarle avrebbe spostato circa
  l'8,6% dei fondi in un'altra provincia.

## R3. Licenza di CORDIS

- **Decisione**: la fonte entra. Si scrive «Riuso consentito citando la fonte (Decisione 2011/833/UE della
  Commissione). © Unione europea, CORDIS».
- **Verifica**: il catalogo data.europa.eu assegna a tutti e due gli archivi CSV la licenza `COM_REUSE`, «European
  Commission reuse notice». Il CC BY 4.0 della pagina legale di CORDIS riguarda i **contenuti editoriali del sito** e
  non nomina i dataset. La specifica diceva CC BY 4.0: corretta.
- **Esclusi**: i testi dei beneficiari (obiettivi dei progetti), che hanno condizioni proprie. Non si leggono.

## R4. Quali numeri di CORDIS, e tornano?

- **Fondi**: `netEcContribution`, la quota che resta al partecipante tolta quella delle terze parti collegate. Somma
  di Horizon 2020 e Horizon Europe.
- **Partecipazioni**: coppie progetto–organizzazione distinte con ruolo `coordinator`, `participant` o `thirdParty`.
  Fuori `partner` e `associatedPartner`, che per definizione del file non ricevono fondi UE.
- **Tipo di soggetto**: HES, REC e PUB = università, ricerca ed enti pubblici; PRC = imprese, di cui PMI se
  `SME = true`; OTH e vuoto = **altri**, un terzo gruppo che la specifica non prevedeva (fondazioni, associazioni).
- **Confronto con il dato ufficiale** per Horizon 2020: Commissione europea, valutazione ex post, allegato VI, dati
  CORDA al 1° gennaio 2023, tabelle 22–25.

| Italia, Horizon 2020 | Ufficiale | Dal file CORDIS | Scarto |
|---|---:|---:|---:|
| Contributo UE, milioni di € | 5.699 | 5.649 | −0,9% |
| di cui università (HES) | 1.901 | 1.901 | 0,0% |
| di cui imprese (PRC) | 2.108 | 2.060 | −2,3% |
| di cui enti di ricerca (REC) | 1.363 | 1.359 | −0,3% |
| di cui enti pubblici (PUB) | 169 | 165 | −2,4% |
| Progetti con almeno un italiano | 7.893 | 7.900 | +0,1% |
| Partecipazioni, tutti i ruoli | 17.176 | 17.243 | +0,4% |

- Fatto in T018: gli stessi valori sono nell'originale, SWD(2024) 29 final/2, parte 2/2, allegato VI, depositato al
  Consiglio l'8/12/2025 con la rettifica (indirizzo in `docs/fonte_cordis_verifica.md`).
- **Horizon Europe**: 5.330 milioni nel file. Non ho trovato un totale ufficiale per l'Italia alla stessa data; si
  dichiara.
- **Edizione**: file del 27/11/2026, pubblicati il 4/12/2026.

## R5. Effetto della soglia a 5.000

- Da 5.000 abitanti in su ci sono 2.374 comuni. Con il Registro 946 hanno zero imprese; con CORDIS 1.572 hanno zero
  fondi. Lo zero è un dato vero e si mostra.
- Sul Registro, 104 comuni su 1.172 fra 5.000 e 10.000 abitanti superano la media italiana con una, due o tre
  imprese. I primi in classifica sono comunque solidi: Milano 20,6 ogni 10.000 (2.816 imprese), poi Fisciano 15,6
  (22 imprese, sede dell'università di Salerno).
- **Decisione**: si tiene 5.000 e si mostra sempre il conteggio accanto al tasso.

## R6. Alta tecnologia: numeri e limite che mancava

- Italia 4,5%. Roma 10,2%, Milano 10,6%, Latina 10,0%. Fiumefreddo Bruzio e Ruffrè-Mendola prendono la provincia.
- **SC-007 è già verificato**: Benevento è 63ª e Avellino 44ª. In testa Milano, Roma, Monza, Torino, Rieti e Latina.
- **ASIA copre solo le imprese.** Università pubbliche ed enti come il CNR non sono nella divisione 72. Il limite
  entra nella legenda.
- **Zeri di ASIA**: il repo li controllava già a ogni build, in `build/comuni.py` (sezioni) e `build/districts.py`
  (divisioni), e `LIMITI.md` lo dichiarava dal primo commit. Non serve un controllo nuovo nella pipeline.

## R7. Scale dei colori

- `hightech` e `startups` lineari, `horizon` logaritmica: Fiesole ha 5.026 € per abitante, la media è 186 €. Con la
  scala logaritmica gli zeri prendono il primo colore e si leggono come «0 €».
- Le tre lenti sono `neutral`: niente «più alto è meglio».

## R8. Testi della legenda

Sul telefono il riquadro del limite tiene circa 65 caratteri per riga (stima dal CSS, da misurare in T013). Le bozze della
specifica erano lunghe quasi 300 caratteri e non stavano nelle tre righe chieste da FR-014. Versioni nuove, sotto i
200, in [contracts/web-data.md](./contracts/web-data.md).
