# Ricerca fonti "cittadini" per provincia — workforce, commute, nativity

Data ricerca: 27 nov 2026. Metodo: solo ricerca web e pagine statiche di www.istat.it. **Nessuna richiesta a esploradati/sdmx/dati.istat.it.**
Tutto ciò che sta solo su esploradati è marcato "DA VERIFICARE (1 richiesta)". Niente qui è stato scaricato o validato su dati reali.

## Esito in una riga

| Riga | Esiste per provincia (107)? | Migliore candidato |
|---|---|---|
| workforce (9 gruppi CP2011) | **Non trovato** per il censimento permanente 2018-2024 | Fallback: Censimento 2011 (2011, provinciale, ma vecchio) oppure Eurostat census 2021 NUTS3 (ISCO-08, da verificare) |
| commute (mezzo di trasporto) | **No per il 2021** (la matrice 2021 non ha il mezzo) | Matrice pendolarismo 2011 (comunale, con mezzo, scaricabile) |
| nativity (stessa regione / altra regione / estero) | **Non trovato** come tavola diffusa; il dato (provincia/stato di nascita) esiste nel RBI ma non risulta pubblicato | Censimento 2011 (da verificare) oppure derivare "estero" dal paese di nascita |

## 1. workforce — occupati per grande gruppo professionale

| Campo | Contenuto |
|---|---|
| Fonte | Censimento permanente popolazione (ISTAT) |
| Anno | 2021 (e 2018-2024 per la banca dati censpop) |
| Livello | comune/provincia per variabili demografiche; **per la professione non confermato** |
| ID/URL | Banca dati: `https://esploradati.istat.it/databrowser/#/it/censpop` (agenzia IT1, categoria `Z1200CPA`). Dataset occupati (portale vecchio): `DCSS_EMPLP` |
| Categorie trovate | `DCSS_EMPLP` = occupati 15+ per **sesso e posizione nella professione** (dipendente/indipendente), per comune, 2021. **NON per professione.** |
| Mappatura | Non possibile: i 9 gruppi CP2011 non compaiono in nessuna tavola trovata del censimento permanente. Dal 2018 il censimento è basato su registri (RBI + archivi amministrativi): professione e settore non sono variabili diffuse per comune. |
| Licenza | ISTAT: CC BY 4.0 (politica generale ISTAT; la pagina specifica non la ripete) |
| Affidabilità | Alta che NON esista a livello provinciale nei dati permanenti (3 ricerche diverse, risultato negativo). Non provato in modo definitivo: l'esistenza si chiude solo guardando il catalogo esploradati. |

Alternative:

- **Rilevazione forze di lavoro (RFL)**: professione (CP2011) solo a livello regionale/ripartizione; per provincia solo settore e posizione. Campione: troppo piccolo per 9 gruppi x 107 province. Escludere.
- **Censimento 2011**: occupati per professione per provincia esistevano nelle tavole del 15° censimento (2011). Non verificato l'ID esatto. Dato di 15 anni fa, ma è l'unico con professione per provincia che mi risulti.
- **Eurostat Census 2021 Hub** (`cens_21*`): metadati dicono 12 tavole a livello NUTS3 e categorie ISCO-08 (major groups). In Italia NUTS3 = province (107 coincidono con i codici NUTS3 tranne eventuali differenze di sigla). **Da verificare** quale tavola incrocia occupazione x NUTS3; non ho trovato il codice. Licenza Eurostat CC BY 4.0. Contro: ISCO-08 1-9 + forze armate (0), mappabile 1:1 con CP2011 grandi gruppi ma i 9 gruppi del contratto (sanità, docenti, servizi...) sono raggruppamenti USA/SOC, non ISCO: servirebbe un ripiego a 9 gruppi ISCO.

Nota sulla mappatura (indipendentemente dalla fonte), CP2011 grandi gruppi:
1 dirigenti/imprenditori; 2 professioni intellettuali/scientifiche; 3 tecniche; 4 impiegati; 5 commercio e servizi; 6 artigiani/operai specializzati; 7 conduttori impianti; 8 non qualificate; 9 forze armate (in CP2011 il gruppo 6 è "artigiani, operai specializzati e agricoltori"). I gruppi del contratto (engineer, scholar, healer, farmer, builder, maker) richiedono il livello a 2 cifre, che a livello provinciale non c'è. Mappatura a 9 gruppi CP2011 grezzi è l'unica realistica: va rinegoziato il contratto (vedi raccomandazione).

## 2. commute — mezzo di trasporto per andare al lavoro

| Campo | Contenuto |
|---|---|
| Fonte A (2021) | Matrice di pendolarismo per lavoro, censimento permanente 2021 |
| Anno / livello | rif. 31/12/2021, pubblicata 2 ott 2025 (agg. 3 nov 2025); flussi origine-destinazione tra comuni (e intra-comune) |
| ID/URL | Pagina: `https://www.istat.it/notizia/matrice-di-pendolarismo-per-lavoro/`. Dati: esploradati, `censpop/categories/IT1,Z1200CPA,1.0/MATRICE_PEND`. Nota metodologica: `https://www.istat.it/wp-content/uploads/2025/10/Nota-metodologica-Pendolarismo-per-lavoro-2021_1.pdf` |
| Categorie | Conta persone occupate per origine/destinazione. **Nessun mezzo di trasporto**. Flussi **stimati con modelli** (non osservati: modello a effetti misti/Fay-Herriot su flussi provinciali, poi redistribuiti ai comuni), calibrati su dati amministrativi. |
| Mappatura | Utilizzabile solo per "lavora nel proprio comune / fuori comune" (proxy di `home`? NO: non è lavoro da casa). Non mappa su drove_alone/transit/walk. |
| Licenza | Pagina non la dichiara; default ISTAT CC BY 4.0 |
| Affidabilità | Alta sul contenuto, ma inutile per il mezzo. |

| Campo | Contenuto |
|---|---|
| Fonte B (2011) | Matrice del pendolarismo 2011 (censimento 2011) |
| Anno / livello | 2011; flussi comune-comune (si aggrega a provincia di residenza sommando) |
| ID/URL | `http://www.istat.it/storage/cartografia/matrici_pendolarismo/matrici_pendolarismo_2011.zip` (ZIP 34,3 MB, www.istat.it, scaricabile senza esploradati). Contiene README, tracciato record, codici comuni al 1/1/2011. Pagina: `https://www.istat.it/it/archivio/139381` |
| Categorie | motivo (lavoro/studio), sesso, **mezzo di trasporto**, fascia oraria, durata. Mezzo, orario e durata da indagine campionaria. |
| Mappatura | Mezzi ISTAT 2011 (treno, tram, metro, bus urbano, corriera, auto privata conducente / passeggero, moto, bici, a piedi, altro): auto conducente -> drove_alone, auto passeggero -> carpool, treno+bus+tram+metro -> transit, a piedi (+bici?) -> walk, moto/bici/altro -> other. Lavoro da casa: non presente (i pendolari sono per definizione chi si sposta; gli occupati che lavorano a casa non sono nella matrice: `home` va stimato come occupati - pendolari, serve la fonte occupati 2011). **Da verificare nel README: il formato e se i mezzi sono raggruppati.** |
| Licenza | Non dichiarata sulla pagina; ISTAT CC BY 4.0 generale. Da citare. |
| Affidabilità | Media: dato di 15 anni fa, ma l'unico pubblico con mezzo di trasporto e granularità comunale. Il campione per mezzo a livello comunale è piccolo: aggregare a provincia è ok. |

Altre fonti con il mezzo (nessuna provinciale, scartate):

- Censimento permanente 2018-2019 "spostamenti per studio/lavoro" (`spostamenti-sul-territorio_2019.pdf`): dati su Data Browser/Data Warehouse, mezzo presente (2019: 16,5 M auto/moto, ~3 M piedi/bici, mezzi pubblici ~4 M), ma solo ripartizione/regione in comunicato. Livello provinciale non confermato.
- Indagine Aspetti della vita quotidiana (ISTAT): regionale.

## 3. nativity — nati nella stessa regione / altra regione / estero

| Campo | Contenuto |
|---|---|
| Fonte | Censimento permanente (RBI) |
| Anno / livello | 31/12/2021-2024, livello comunale per sesso, età, cittadinanza, **paese di nascita** |
| ID/URL | `https://esploradati.istat.it/databrowser/#/it/censpop`; note tecniche: `https://www.istat.it/wp-content/uploads/2025/12/Nota-tecnica-Censimento-popolazione-2024.pdf` |
| Categorie | Il RBI contiene "provincia di nascita" e "stato di nascita" per ogni individuo (usati internamente: chi ha provincia di nascita è nato in Italia). **Non ho trovato una tavola diffusa** con regione/provincia di nascita incrociata con il comune di residenza. Esiste con certezza solo l'incrocio per **stato di nascita** (Italia/estero) e cittadinanza. |
| Mappatura | `native_abroad` + `foreign_born` -> "estero" (se si accetta di non distinguere cittadinanza). Non si ottiene "stessa regione vs altra regione" senza la tavola per provincia di nascita. |
| Licenza | CC BY 4.0 (ISTAT) |
| Affidabilità | Per "nato all'estero" per provincia: alta (esiste quasi certamente, da verificare con 1 richiesta). Per "altra regione": bassa. |

Possibili alternative per "altra regione":

- Censimento 2011: la tavola "popolazione residente per luogo di nascita" (in questo comune / altro comune stessa regione / altra regione / estero) esisteva nel 15° censimento; ID esatto non verificato.
- Tavola 2021 per "luogo di nascita" è annunciata nei risultati ISTAT come focus (video/comunicato 2022), non come tavola scaricabile confermata.

## Chiavi SDMX ipotizzate (DA VERIFICARE con UNA SOLA richiesta)

- Agenzia `IT1`, categoria censpop `Z1200CPA`.
- Matrice: `MATRICE_PEND` (nome del dataflow nella URL; l'ID SDMX completo non è noto, probabilmente `IT1,<n>_<m>_DF_DCSS_...`).
- Occupati (portale vecchio): `DCSS_EMPLP` (posizione nella professione, NON professione).
- Dati sub-comunali scaricabili come zip (NON provati; stanno su host esploradati, quindi stessa cautela): `https://esploradati.istat.it/databrowser/DWL/PERMPOP/SUBCOM/Dati_regionali_2021.zip`, `.../Dati_regionali_2023.zip`, `.../Comuni_2023.zip`. Variabili per sezione di censimento: sesso, età, cittadinanza, paese di nascita, titolo di studio, occupazione (condizione, non professione), famiglie, auto. **Niente professione, niente spostamenti.**
- Consiglio: una sola richiesta per scaricare `Dati_regionali_2021.zip` (o 2023) e leggere il tracciato per confermare (a) paese di nascita, (b) assenza di professione. Le sezioni si aggregano a provincia.

## Raccomandazione

1. **commute**: usare la matrice 2011 (ZIP statico su www.istat.it, nessun rischio ban) con mezzo di trasporto; dichiarare "ISTAT 2011" nel vintage. Per `home` stimare dai occupati 2011 o omettere la categoria. Non usare la matrice 2021: manca il mezzo ed è modellata.
2. **nativity**: ridurre a 3 categorie realistiche (nato in Italia / nato all'estero cittadino italiano / straniero?) oppure solo "estero vs Italia" dal paese di nascita del censimento permanente (una richiesta, zip sezioni). "Altra regione" solo se si trova la tavola 2011 per luogo di nascita; altrimenti rinunciare e dichiararlo.
3. **workforce**: non esiste per provincia nei dati correnti. Opzioni: (a) Eurostat Census Hub 2021 NUTS3 ISCO-08 (da verificare, licenza ok); (b) Censimento 2011 per provincia (CP2011 grandi gruppi, da verificare); (c) mostrare la riga solo a livello regionale (RFL) replicandola alle province, dichiarandolo nella UI. Adattare le 9 categorie del contratto ai grandi gruppi CP2011 (non sono 1:1 con i gruppi USA).
4. Prima di scrivere codice: UNA richiesta ad esploradati per elencare i dataflow censpop (catalogo) e confermare 3 cose: tavola occupati per professione, tavola luogo di nascita (regione/provincia), tavola spostamenti per mezzo.
5. Per tutte: citare "Fonte: ISTAT, CC BY 4.0".

## Fonti consultate

- https://www.istat.it/statistiche-per-temi/censimenti/popolazione-e-abitazioni/risultati/
- https://www.istat.it/it/archivio/spostamenti
- https://www.istat.it/notizia/matrice-di-pendolarismo-per-lavoro/
- https://www.istat.it/wp-content/uploads/2025/10/Nota-metodologica-Pendolarismo-per-lavoro-2021_1.pdf
- https://www.istat.it/it/archivio/139381 (matrice 2011)
- https://www.istat.it/it/files/2020/05/spostamenti-sul-territorio_2019.pdf
- https://www.istat.it/wp-content/uploads/2025/12/Nota-tecnica-Censimento-popolazione-2024.pdf
- https://www.istat.it/notizia/basi-territoriali-e-variabili-censuarie/
- https://www.istat.it/notizia/dati-per-sezioni-di-censimento/
- http://dati-censimentipermanenti.istat.it/Index.aspx?DataSetCode=DCSS_EMPLP (solo citato dai risultati di ricerca, non aperto)
- https://ec.europa.eu/eurostat/cache/metadata/en/cens_21_esms.htm (solo dai risultati di ricerca)

Limiti: contenuti di PDF e pagine letti tramite estrazione automatica; licenze non esplicitate sulle pagine, assunta la CC BY 4.0 generale ISTAT. Nessun dato numerico è stato scaricato né validato.
