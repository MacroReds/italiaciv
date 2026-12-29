# Fonti dei dati

Generato da `uv run python -m pipeline.fonti` a partire da `web/data/sources.json` (registro delle fonti più i manifest dei download). Non modificare a mano: rigenerare dopo ogni `pipeline fetch`/`process`.

28 fonti usate, 315 file scaricati.

## Quotazioni immobiliari OMI, 1° semestre 2026 (`ade_omi`)

- **Editore:** Agenzia delle Entrate, Osservatorio del Mercato Immobiliare
- **Pagina:** https://www.agenziaentrate.gov.it/portale/schede/fabbricatiterreni/omi/forniture-dati-omi
- **Licenza:** CC BY 4.0 (dichiarata sulla pagina Forniture dati OMI). Fonte: Agenzia delle Entrate – OMI; la media per comune è un'elaborazione di italiaciv
- **Edizione:** Agenzia delle Entrate – OMI, quotazioni immobiliari, 1° semestre 2026
- **Serve per:** Valore delle case (€/m²) e affitto (€/m² al mese) per comune, città, regione e Italia

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `omi_2026_1.zip` | https://www.agenziaentrate.gov.it/portale/schede/fabbricatiterreni/omi/forniture-dati-omi | 2026-11-27 | 112.260.213 |

## CORDIS: partecipazioni italiane a Horizon 2020 e Horizon Europe (`cordis_horizon`)

- **Editore:** Commissione europea, CORDIS
- **Pagina:** https://data.europa.eu/data/datasets/cordis-eu-research-projects-under-horizon-europe-2021-2027
- **Licenza:** Riuso consentito citando la fonte (Decisione 2011/833/UE della Commissione). © Unione europea, CORDIS; la somma per comune è un'elaborazione di italiaciv
- **Edizione:** CORDIS, Horizon 2020 e Horizon Europe, dati del 27/11/2026
- **Serve per:** Fondi europei per la ricerca: euro per abitante sulla mappa; contributi e partecipazioni per comune, provincia, regione e Italia

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `cordis-HORIZONprojects-csv.zip` | https://cordis.europa.eu/data/cordis-HORIZONprojects-csv.zip | 2026-12-29 | 38.637.598 |
| `cordis-h2020projects-csv.zip` | https://cordis.europa.eu/data/cordis-h2020projects-csv.zip | 2026-12-29 | 55.311.377 |

## ETOPO 2022 15 Arc-Second Global Relief Model (`etopo`)

- **Editore:** NOAA National Centers for Environmental Information (served by NOAA NMFS SWFSC ERDDAP)
- **Pagina:** https://www.ncei.noaa.gov/products/etopo-global-relief-model
- **Licenza:** CC0 1.0 (NOAA). Citation: NOAA NCEI 2022, ETOPO 2022 15 Arc-Second Global Relief Model, doi:10.25921/fd45-gt74
- **Edizione:** ETOPO 2022 v1, 15 arc-second grid read every other point (30 arc-seconds)
- **Serve per:** Relief (hills, mountains, peaks); Hill-shading; Sea depth

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `etopo2022_15s_s2_lat34.9_35.9_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(34.9):2:(35.9)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 7.963.717 |
| `etopo2022_15s_s2_lat35.9_36.9_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(35.9):2:(36.9)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 8.005.858 |
| `etopo2022_15s_s2_lat36.9_37.9_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(36.9):2:(37.9)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 7.924.505 |
| `etopo2022_15s_s2_lat37.9_38.9_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(37.9):2:(38.9)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 7.929.967 |
| `etopo2022_15s_s2_lat38.9_39.9_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(38.9):2:(39.9)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 7.940.842 |
| `etopo2022_15s_s2_lat39.9_40.9_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(39.9):2:(40.9)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 7.977.967 |
| `etopo2022_15s_s2_lat40.9_41.9_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(40.9):2:(41.9)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 7.947.382 |
| `etopo2022_15s_s2_lat41.9_42.9_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(41.9):2:(42.9)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 7.956.950 |
| `etopo2022_15s_s2_lat42.9_43.9_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(42.9):2:(43.9)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 8.026.537 |
| `etopo2022_15s_s2_lat43.9_44.9_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(43.9):2:(44.9)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 8.110.703 |
| `etopo2022_15s_s2_lat44.9_45.9_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(44.9):2:(45.9)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 8.211.689 |
| `etopo2022_15s_s2_lat45.9_46.9_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(45.9):2:(46.9)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 8.286.217 |
| `etopo2022_15s_s2_lat46.9_47.6_lon5.8_19.9.csv` | https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.csv?z%5B(46.9):2:(47.6)%5D%5B(5.8):2:(19.9)%5D | 2026-11-27 | 5.819.339 |

## Tasso di disoccupazione annuale dell'Italia, indagine sulle forze di lavoro (Eurostat une_rt_a) (`eurostat_disoccupazione`)

- **Editore:** Eurostat, su dati ISTAT (Rilevazione sulle forze di lavoro)
- **Pagina:** https://ec.europa.eu/eurostat/databrowser/view/une_rt_a/default/table
- **Licenza:** CC BY 4.0 (Decisione 2011/833/UE; ec.europa.eu/eurostat/help/copyright-notice): riuso libero citando la fonte. Fonte: Eurostat
- **Edizione:** Eurostat une_rt_a (ISTAT, forze di lavoro), aggiornato 2026-11-06
- **Serve per:** Confronto nazionale accanto alla disoccupazione del censimento

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `une_rt_a_IT.json` | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/une_rt_a?format=JSON&geo=IT&age=Y15-74&sex=T&unit=PC_ACT&sinceTimePeriod=2018&lang=EN | 2026-11-27 | 3.512 |

## Trasporto aereo: passeggeri, merci e movimenti per aeroporto (`istat_aeroporti`)

- **Editore:** ISTAT, Istituto nazionale di statistica
- **Pagina:** https://esploradati.istat.it/databrowser/#/it/dw/categories/IT1,Z0810TRA,1.0/DCSC_INDTRAEREO
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat
- **Edizione:** ISTAT, trasporto aereo, dato annuale 2025
- **Serve per:** Aeroporti sulla mappa (simboli ordinati per traffico)

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `CL_AEROPORTI.xml` | https://esploradati.istat.it/SDMXWS/rest/codelist/IT1/CL_AEROPORTI/latest | 2026-11-27 | 10.353 |
| `indtraereo_1.csv` | https://esploradati.istat.it/SDMXWS/rest/data/IT1.121_331_DF_DCSC_INDTRAEREO_1.1.0/A.IT..ALL..ALL.. | 2026-11-27 | 459.395 |

## Registro statistico delle imprese attive (ASIA): unità locali e addetti per comune e attività, 2024 (`istat_asia`)

- **Editore:** ISTAT, Istituto nazionale di statistica
- **Pagina:** https://www.istat.it/statistiche-per-temi/
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat
- **Edizione:** ISTAT ASIA, unità locali, anno 2024
- **Serve per:** Occupazione per settore; Peso delle imprese di ogni comune

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `asia_ul_addetti_2024.csv` | https://esploradati.istat.it/SDMXWS/rest/data/IT1.183_1163_DF_DICA_ASIAULP_TERRIFDATA_7.1.0/A..LUEMPDAA+LU..TOTAL?startPeriod=2024&endPeriod=2024 | 2026-11-27 | 82.868.844 |

## Raccordo dei codici comunali 2020 e 2021 con i codici al 1° gennaio 2025 (`istat_codici`)

- **Editore:** ISTAT, Istituto nazionale di statistica
- **Pagina:** https://www.istat.it/notizia/confini-delle-unita-amministrative-a-fini-statistici-al-1-gennaio-2018-2/
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat; tabella di passaggio ricavata dalle geometrie
- **Edizione:** ISTAT, confini generalizzati al 1° gennaio 2020, 2021 e 2025
- **Serve per:** Riporto dei dati del censimento 2021, del registro 2020 e delle serie di popolazione ai codici comunali 2025

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `Limiti01012020_g.zip` | https://www.istat.it/storage/cartografia/confini_amministrativi/generalizzati/Limiti01012020_g.zip | 2026-11-27 | 12.604.908 |
| `Limiti01012021_g.zip` | https://www.istat.it/storage/cartografia/confini_amministrativi/generalizzati/Limiti01012021_g.zip | 2026-11-27 | 11.602.224 |
| `Limiti01012025_g.zip` | https://www.istat.it/storage/cartografia/confini_amministrativi/generalizzati/2025/Limiti01012025_g.zip | 2026-11-27 | 10.410.520 |

## Confini delle unità amministrative a fini statistici al 1° gennaio 2025 (versione generalizzata) (`istat_confini`)

- **Editore:** ISTAT, Istituto nazionale di statistica
- **Pagina:** https://www.istat.it/notizia/confini-delle-unita-amministrative-a-fini-statistici-al-1-gennaio-2018-2/
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat; geometrie riproiettate da UTM 32N a WGS84
- **Edizione:** ISTAT, confini amministrativi al 1° gennaio 2025 (generalizzati)
- **Serve per:** Regione e comune di ogni esagono; Confini regionali; Linea di costa e isole

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `Limiti01012025_g.zip` | https://www.istat.it/storage/cartografia/confini_amministrativi/generalizzati/2025/Limiti01012025_g.zip | 2026-11-27 | 10.410.520 |

## Conti economici territoriali: valore aggiunto ai prezzi base per branca di attività (`istat_conti_territoriali`)

- **Editore:** ISTAT, Istituto nazionale di statistica (I.Stat / esploradati)
- **Pagina:** https://esploradati.istat.it/databrowser/#/it/dw/categories/IT1,Z1000CON,1.0/UNK_CONTI_TERR
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat
- **Edizione:** ISTAT, Conti economici territoriali, valore aggiunto, anno 2023, edizione 2025M12
- **Serve per:** Valore aggiunto per provincia; Struttura economica per branca

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `CL_BRANCA_ATTIVITAREV2.xml` | https://esploradati.istat.it/SDMXWS/rest/codelist/IT1/CL_BRANCA_ATTIVITAREV2/latest | 2026-11-27 | 198.706 |
| `CL_ITTER107.xml` | https://esploradati.istat.it/SDMXWS/rest/codelist/IT1/CL_ITTER107/latest | 2026-11-27 | 9.142.322 |
| `Elenco-comuni-italiani.csv` | https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.csv | 2026-11-27 | 1.126.843 |
| `dccn_tna1_valore_aggiunto_V_2023.csv` | https://esploradati.istat.it/SDMXWS/rest/data/IT1.93_1227_DF_DCCN_TNA1_1.1.0/A......V...?startPeriod=2023&endPeriod=2023 | 2026-11-27 | 417.935 |

## Registro statistico delle istituzioni pubbliche: personale in servizio per comune e attività, 2020 (`istat_istituzioni_pubbliche`)

- **Editore:** ISTAT, Istituto nazionale di statistica
- **Pagina:** https://www.istat.it/statistiche-per-temi/
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat
- **Edizione:** ISTAT, registro delle istituzioni pubbliche, anno 2020
- **Serve per:** Occupazione pubblica per comune; Cultura, istruzione e sanità pubbliche

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `istituzioni_pubbliche_personale_2020.csv` | https://esploradati.istat.it/SDMXWS/rest/data/IT1.741_1099_DF_DICA_IPSTRULCOM_7.1.0/A..LUAPISTF.0010+R+90+91+93+P+Q.TOT.ALL.TOT.33.N1_GE.9?startPeriod=2020&endPeriod=2020 | 2026-11-27 | 2.535.213 |

## Popolazione residente per grado di istruzione ed età, comuni (Censimento permanente, 2024) (`istat_istruzione`)

- **Editore:** ISTAT, Istituto nazionale di statistica (Censimento permanente della popolazione e delle abitazioni)
- **Pagina:** https://esploradati.istat.it/databrowser/#/it/dw/categories/IT1,POP,1.0/POP_CENSPERM
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat
- **Edizione:** ISTAT, Censimento permanente della popolazione, residenti per titolo di studio, 2024
- **Serve per:** Lente «laureati» (quota di residenti 25+ con titolo terziario)

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `istat_istruzione_2024_resid_totale.csv` | https://esploradati.istat.it/SDMXWS/rest/data/IT1.DF_DCSS_ISTR_LAV_PEN_2_TV_1.1.0/A..RESPOP_AV.T..TOTAL....?startPeriod=2024&endPeriod=2024 | 2026-11-27 | 36.622.421 |

## Popolazione di 15 anni e più per condizione professionale, comuni, 2024 (censimento permanente) (`istat_lavoro`)

- **Editore:** ISTAT, Istituto nazionale di statistica
- **Pagina:** https://esploradati.istat.it/databrowser/
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat
- **Edizione:** ISTAT, censimento permanente 2024: popolazione di 15 anni e più per condizione professionale
- **Serve per:** Disoccupazione di comuni, città, regioni e Italia

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `censimento_condizione_professionale_2024.csv` | https://esploradati.istat.it/SDMXWS/rest/data/IT1.DF_DCSS_ISTR_LAV_PEN_2_TV_3.1.0/A..RESPOP_AV.T.Y_GE15.TOTAL.ALL.1+12+22.ALL.ALL?startPeriod=2024&endPeriod=2024&format=csv | 2026-11-27 | 3.047.502 |

## Censimento permanente della popolazione 2021: occupati residenti per comune e settore (`istat_occupati_2021`)

- **Editore:** ISTAT, Istituto nazionale di statistica
- **Pagina:** https://www.istat.it/statistiche-per-temi/
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat
- **Edizione:** ISTAT, Censimento permanente della popolazione 2021, occupati residenti
- **Serve per:** Occupazione per settore (agricoltura, PA); Confronto con gli addetti delle imprese

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `censimento_occupati_residenti_2021.csv` | https://esploradati.istat.it/SDMXWS/rest/data/IT1.DF_DCSS_EMPLP_2_COM.1.0/A..EMPLP.T...?startPeriod=2021&endPeriod=2021 | 2026-11-27 | 4.629.208 |

## Popolazione residente per età, sesso e stato civile al 1° gennaio, per comune (POSAS) (`istat_popolazione`)

- **Editore:** ISTAT, Istituto nazionale di statistica (demo.istat.it)
- **Pagina:** https://demo.istat.it/app/?i=POS&l=it
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat
- **Edizione:** ISTAT POSAS, popolazione residente al 1° gennaio 2025; serie 2021-2025
- **Serve per:** Popolazione di ogni comune e quindi degli esagoni; Età mediana e classi d'età; Crescita demografica dal 2021

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `POSAS_2021_it_Comuni.zip` | https://demo.istat.it/data/posas/POSAS_2021_it_Comuni.zip | 2026-11-27 | 8.484.828 |
| `POSAS_2022_it_Comuni.zip` | https://demo.istat.it/data/posas/POSAS_2022_it_Comuni.zip | 2026-11-27 | 8.494.380 |
| `POSAS_2023_it_Comuni.zip` | https://demo.istat.it/data/posas/POSAS_2023_it_Comuni.zip | 2026-11-27 | 8.508.089 |
| `POSAS_2024_it_Comuni.zip` | https://demo.istat.it/data/posas/POSAS_2024_it_Comuni.zip | 2026-11-27 | 8.517.397 |
| `POSAS_2025_it_Comuni.zip` | https://demo.istat.it/data/posas/POSAS_2025_it_Comuni.zip | 2026-11-27 | 8.522.158 |

## Trasporto marittimo: merci e passeggeri per porto (`istat_porti`)

- **Editore:** ISTAT, Istituto nazionale di statistica
- **Pagina:** https://esploradati.istat.it/databrowser/#/it/dw/categories/IT1,Z0810TRA,1.0/DCSC_TRAMAR
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat
- **Edizione:** ISTAT, trasporto marittimo, merci 2025, passeggeri 2025
- **Serve per:** Porti sulla mappa (simboli ordinati per traffico)

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `CL_PORTI.xml` | https://esploradati.istat.it/SDMXWS/rest/codelist/IT1/CL_PORTI/latest | 2026-11-27 | 28.389 |
| `tramar_2_passeggeri.csv` | https://esploradati.istat.it/SDMXWS/rest/data/IT1.121_393_DF_DCSC_TRAMAR_2.1.0/A.IT.PAX+PDI+PEM.ALL..ALL.ALL.ALL.WORLD.IT.IT | 2026-11-27 | 165.230 |
| `tramar_3_merci.csv` | https://esploradati.istat.it/SDMXWS/rest/data/IT1.121_393_DF_DCSC_TRAMAR_3.1.0/A.IT.GH+GHL+GHU.ALL..ALL.ALL.ALL.WORLD.IT.IT | 2026-11-27 | 220.325 |

## Sezioni di censimento 2021: popolazione residente e punto interno (`istat_sezioni`)

- **Editore:** ISTAT, Istituto nazionale di statistica
- **Pagina:** https://www.istat.it/notizia/basi-territoriali-e-variabili-censuarie/
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat; geometrie ridotte a un punto interno per sezione
- **Edizione:** ISTAT, basi territoriali 2021 (sezioni di censimento), popolazione residente POP21
- **Serve per:** Pesi di popolazione per le zone OMI dentro ogni comune

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `R01_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R01_21.zip | 2026-11-27 | 77.280.408 |
| `R02_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R02_21.zip | 2026-11-27 | 3.897.595 |
| `R03_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R03_21.zip | 2026-11-27 | 61.888.278 |
| `R04_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R04_21.zip | 2026-11-27 | 41.110.806 |
| `R05_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R05_21.zip | 2026-11-27 | 71.387.605 |
| `R06_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R06_21.zip | 2026-11-27 | 16.274.305 |
| `R07_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R07_21.zip | 2026-11-27 | 18.951.603 |
| `R08_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R08_21.zip | 2026-11-27 | 40.701.699 |
| `R09_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R09_21.zip | 2026-11-27 | 64.680.099 |
| `R10_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R10_21.zip | 2026-11-27 | 14.560.682 |
| `R11_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R11_21.zip | 2026-11-27 | 18.479.600 |
| `R12_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R12_21.zip | 2026-11-27 | 50.215.299 |
| `R13_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R13_21.zip | 2026-11-27 | 19.138.272 |
| `R14_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R14_21.zip | 2026-11-27 | 8.604.062 |
| `R15_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R15_21.zip | 2026-11-27 | 37.338.682 |
| `R16_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R16_21.zip | 2026-11-27 | 30.918.528 |
| `R17_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R17_21.zip | 2026-11-27 | 9.209.105 |
| `R18_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R18_21.zip | 2026-11-27 | 33.874.230 |
| `R19_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R19_21.zip | 2026-11-27 | 62.748.926 |
| `R20_21.zip` | https://www.istat.it/storage/cartografia/basi_territoriali/2021/R20_21.zip | 2026-11-27 | 48.013.499 |

## Popolazione straniera residente al 1° gennaio 2025 per età e sesso (comuni, province, regioni) (`istat_stranieri`)

- **Editore:** ISTAT, Istituto nazionale di statistica (Demo - Demografia in cifre, rilevazione STRASA)
- **Pagina:** https://demo.istat.it/app/?i=STR&l=it
- **Licenza:** CC BY 4.0 (istat.it/note-legali). Fonte: Istat
- **Edizione:** ISTAT, popolazione straniera residente al 1° gennaio 2025 (STRASA)
- **Serve per:** Lente «residenti stranieri» (quota sulla popolazione residente)

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `STRASA_2025_it_Comuni.zip` | https://demo.istat.it/data/strasa/STRASA_2025_it_Comuni.zip | 2026-11-27 | 2.836.604 |
| `STRASA_2025_it_Province.zip` | https://demo.istat.it/data/strasa/STRASA_2025_it_Province.zip | 2026-11-27 | 65.708 |
| `STRASA_2025_it_Regioni.zip` | https://demo.istat.it/data/strasa/STRASA_2025_it_Regioni.zip | 2026-11-27 | 14.574 |

## Redditi e principali variabili IRPEF su base comunale, anno d'imposta 2024 (`mef_redditi`)

- **Editore:** Ministero dell'Economia e delle Finanze, Dipartimento delle Finanze
- **Pagina:** https://www1.finanze.gov.it/finanze/analisi_stat/public/index.php?opendata=yes
- **Licenza:** CC BY 3.0 IT (indicata nel campo «Tipo licenza» della pagina open data del Dipartimento delle Finanze)
- **Edizione:** MEF, redditi IRPEF anno d'imposta 2024
- **Serve per:** Reddito medio dei contribuenti per comune; Distribuzione del reddito (classi)

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.zip` | https://www1.finanze.gov.it/finanze/analisi_stat/public/v_4_0_0/contenuti/Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.zip?d=1615465800 | 2026-11-27 | 1.028.668 |

## Atenei italiani e iscritti per ateneo (MUR, USTAT) (`mur_atenei`)

- **Editore:** MUR, Ufficio di Statistica e Studi (dati-ustat.mur.gov.it)
- **Pagina:** https://dati-ustat.mur.gov.it/dataset/iscritti
- **Licenza:** Pubblico dominio (dataset «Iscritti» su dati.gov.it) e IODL 2.0 (anagrafica atenei). Fonte: MUR, Ufficio Statistica e Studi
- **Edizione:** MUR USTAT, iscritti a.a. 2025/2026
- **Serve per:** Meraviglie: università

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `01_atenei.csv` | https://dati-ustat.mur.gov.it/dataset/bed0c71e-9f86-4a0f-a266-963b6f7bbbd2/resource/820aefe6-0662-4656-84ec-d8859a2a3b7e/download/01_atenei.csv | 2026-11-27 | 15.498 |
| `02_iscrittixateneo.csv` | https://dati-ustat.mur.gov.it/dataset/3dd9ca7f-9cc9-4a1a-915c-e569b181dbd5/resource/32d26e28-a0b5-45f3-9152-6072164f3e63/download/02_iscrittixateneo.csv | 2026-11-27 | 161.727 |

## Natural Earth 1:10m (countries, lakes, rivers) (`natural_earth`)

- **Editore:** Natural Earth
- **Pagina:** https://www.naturalearthdata.com/
- **Licenza:** Public domain
- **Edizione:** Natural Earth v5.1.2 (1:10m, with the European lake and river supplements)
- **Serve per:** Foreign land around Italy; Lakes; Rivers

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `v5.1.2/ne_10m_admin_0_countries.geojson` | https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_admin_0_countries.geojson | 2026-11-27 | 13.287.234 |
| `v5.1.2/ne_10m_lakes.geojson` | https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_lakes.geojson | 2026-11-27 | 5.043.554 |
| `v5.1.2/ne_10m_lakes_europe.geojson` | https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_lakes_europe.geojson | 2026-11-27 | 1.008.063 |
| `v5.1.2/ne_10m_rivers_europe.geojson` | https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_rivers_europe.geojson | 2026-11-27 | 2.534.505 |
| `v5.1.2/ne_10m_rivers_lake_centerlines.geojson` | https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_rivers_lake_centerlines.geojson | 2026-11-27 | 7.307.743 |

## Natural Earth 1:10m roads and railroads (`natural_earth_roads`)

- **Editore:** Natural Earth
- **Pagina:** https://www.naturalearthdata.com/
- **Licenza:** Public domain
- **Edizione:** Natural Earth v5.1.2 (1:10m)
- **Serve per:** Motorways and main roads on the map; Railroads on the map

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `v5.1.2/ne_10m_railroads.geojson` | https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_railroads.geojson | 2026-11-27 | 39.598.080 |
| `v5.1.2/ne_10m_roads.geojson` | https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_roads.geojson | 2026-11-27 | 50.474.096 |

## Centrali elettriche in Italia (OpenStreetMap, power=plant, potenza dichiarata) (`osm_centrali`)

- **Editore:** OpenStreetMap contributors
- **Pagina:** https://www.openstreetmap.org/copyright
- **Licenza:** ODbL 1.0 (© OpenStreetMap contributors, osm.org/copyright). I file derivati sono ODbL
- **Edizione:** OpenStreetMap via Overpass, 2026-11-27T12:12:36Z
- **Serve per:** Risorse: centrali elettriche

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `power_plants_it.json` | https://overpass-api.de/api/interpreter?data=%5Bout%3Ajson%5D%5Btimeout%3A600%5D%3Barea%5B%22ISO3166-1%22%3D%22IT%22%5D%5Badmin_level%3D2%5D-%3E.it%3Bnwr%5B%22power%22%3D%22plant%22%5D%5B%22plant%3Aoutput%3Aelectricity%22%5D%28area.it%29%3Bout%20center%20tags%3B | 2026-11-27 | 1.820.586 |

## OurAirports: elenco aeroporti con coordinate (`ourairports`)

- **Editore:** OurAirports (David Megginson e collaboratori)
- **Pagina:** https://ourairports.com/data/
- **Licenza:** Pubblico dominio: Unlicense nel repository dei dati (github.com/davidmegginson/ourairports-data, file LICENSE); ourairports.com/data/ dichiara i dati di pubblico dominio, senza garanzie
- **Edizione:** OurAirports, dump giornaliero
- **Serve per:** Posizione degli aeroporti sulla mappa

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `airports.csv` | https://davidmegginson.github.io/ourairports-data/airports.csv | 2026-11-27 | 12.765.124 |

## Startup e PMI innovative, incubatori certificati (Registro delle imprese, sezioni speciali) (`registro_startup`)

- **Editore:** InfoCamere per il Ministero delle Imprese e del Made in Italy
- **Pagina:** https://startup.registroimprese.it/isin/home
- **Licenza:** Dati rappresentati citando la fonte startup.registroimprese.it; gli elenchi non sono ridistribuiti: italiaciv pubblica solo i conteggi per comune
- **Edizione:** startup.registroimprese.it (InfoCamere – MIMIT), elenchi del 30/11/2026
- **Serve per:** Imprese innovative (startup e PMI) ogni 10.000 abitanti, sulla mappa per comune (sotto i 5.000 abitanti il tasso della provincia); conteggi per comune, città, regione e Italia; incubatori certificati per provincia e regione

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `incubatori.zip` | https://startup.registroimprese.it/isin/home | 2026-11-30 | 40.265 |
| `pminnovative.zip` | https://startup.registroimprese.it/isin/home | 2026-11-30 | 696.217 |
| `startup.zip` | https://startup.registroimprese.it/isin/home | 2026-11-30 | 2.170.237 |

## Parchi nazionali italiani con codice EUAP (Wikidata) (`wikidata_parchi`)

- **Editore:** Wikidata (Wikimedia Foundation)
- **Pagina:** https://www.wikidata.org/wiki/Property:P4800
- **Licenza:** CC0 1.0 (dati strutturati di Wikidata). Il codice EUAP è quello ufficiale del MASE (CC BY 4.0)
- **Edizione:** Wikidata (query SPARQL, snapshot della data di scarico)
- **Serve per:** Meraviglie: parchi nazionali

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `parchi_nazionali.json` | https://query.wikidata.org/sparql?format=json&query=SELECT%20%3Fitem%20%3Feuap%20%3Fit%20%3Fen%20%3Fcoord%20%3Fm2%20%3Frank%20%3Ft%20WHERE%20%7B%20VALUES%20%3Fcls%20%7B%20wd%3AQ46169%20wd%3AQ108047890%20%7D%20%3Fitem%20wdt%3AP31%20%3Fcls%20%3B%20wdt%3AP17%20wd%3AQ38%20%3B%20wdt%3AP4800%20%3Feuap%20.%20OPTIONAL%20%7B%20%3Fitem%20wdt%3AP625%20%3Fcoord%20%7D%20OPTIONAL%20%7B%20%3Fitem%20rdfs%3Alabel%20%3Fit%20FILTER%28LANG%28%3Fit%29%20%3D%20%22it%22%29%20%7D%20OPTIONAL%20%7B%20%3Fitem%20rdfs%3Alabel%20%3Fen%20FILTER%28LANG%28%3Fen%29%20%3D%20%22en%22%29%20%7D%20OPTIONAL%20%7B%20%3Fitem%20p%3AP2046%20%3Fst%20.%20%3Fst%20psn%3AP2046/wikibase%3AquantityAmount%20%3Fm2%20%3B%20wikibase%3Arank%20%3Frank%20.%20OPTIONAL%20%7B%20%3Fst%20pq%3AP585%20%3Ft%20%7D%20%7D%20%7D | 2026-11-27 | 40.418 |

## Siti UNESCO Patrimonio dell'umanità in Italia (Wikidata) (`wikidata_unesco`)

- **Editore:** Wikidata (Wikimedia Foundation)
- **Pagina:** https://www.wikidata.org/wiki/Q9259
- **Licenza:** CC0 1.0 (dati strutturati di Wikidata, wikidata.org/wiki/Wikidata:Licensing)
- **Edizione:** Wikidata (query SPARQL, snapshot della data di scarico)
- **Serve per:** Meraviglie: siti UNESCO

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `components.json` | https://query.wikidata.org/sparql?format=json&query=SELECT%20DISTINCT%20%3Fitem%20%3Fpart%20%3Fcoord%20%3Fit%20%3Fen%20%3Fcode%20WHERE%20%7B%20%3Fitem%20wdt%3AP1435%20wd%3AQ9259%20%3B%20wdt%3AP17%20wd%3AQ38%20%3B%20wdt%3AP757%20%3Funesco%20.%20%7B%20%3Fpart%20wdt%3AP361%20%3Fitem%20%7D%20UNION%20%7B%20%3Fitem%20wdt%3AP527%20%3Fpart%20%7D%20%3Fpart%20wdt%3AP17%20wd%3AQ38%20%3B%20wdt%3AP625%20%3Fcoord%20.%20FILTER%28%3Fpart%20%21%3D%20%3Fitem%29%20OPTIONAL%20%7B%20%3Fpart%20rdfs%3Alabel%20%3Fit%20FILTER%28LANG%28%3Fit%29%20%3D%20%22it%22%29%20%7D%20OPTIONAL%20%7B%20%3Fpart%20rdfs%3Alabel%20%3Fen%20FILTER%28LANG%28%3Fen%29%20%3D%20%22en%22%29%20%7D%20OPTIONAL%20%7B%20%3Fpart%20wdt%3AP131%2A%20%3Fc%20.%20%3Fc%20wdt%3AP635%20%3Fcode%20.%20FILTER%28STRLEN%28%3Fcode%29%20%3D%206%29%20%7D%20%7D | 2026-11-27 | 323.805 |
| `comuni.json` | https://query.wikidata.org/sparql?format=json&query=SELECT%20DISTINCT%20%3Fitem%20%3Fcode%20WHERE%20%7B%20%3Fitem%20wdt%3AP1435%20wd%3AQ9259%20%3B%20wdt%3AP17%20wd%3AQ38%20%3B%20wdt%3AP757%20%3Funesco%20.%20%3Fitem%20wdt%3AP131%2A%20%3Fc%20.%20%3Fc%20wdt%3AP635%20%3Fcode%20.%20FILTER%28STRLEN%28%3Fcode%29%20%3D%206%29%20%7D | 2026-11-27 | 7.259 |
| `sites.json` | https://query.wikidata.org/sparql?format=json&query=SELECT%20%3Fitem%20%3Funesco%20%3Fcoord%20%3Fit%20%3Fen%20WHERE%20%7B%20%3Fitem%20wdt%3AP1435%20wd%3AQ9259%20%3B%20wdt%3AP17%20wd%3AQ38%20%3B%20wdt%3AP757%20%3Funesco%20.%20OPTIONAL%20%7B%20%3Fitem%20wdt%3AP625%20%3Fcoord%20%7D%20OPTIONAL%20%7B%20%3Fitem%20rdfs%3Alabel%20%3Fit%20FILTER%28LANG%28%3Fit%29%20%3D%20%22it%22%29%20%7D%20OPTIONAL%20%7B%20%3Fitem%20rdfs%3Alabel%20%3Fen%20FILTER%28LANG%28%3Fen%29%20%3D%20%22en%22%29%20%7D%20%7D | 2026-11-27 | 51.171 |

## Wikidata: coordinate dei luoghi italiani con codice UN/LOCODE (`wikidata_unlocode`)

- **Editore:** Wikidata (Wikimedia Foundation)
- **Pagina:** https://www.wikidata.org/wiki/Wikidata:Licensing
- **Licenza:** CC0 1.0 (dati strutturati di Wikidata, pubblico dominio; wikidata.org/wiki/Wikidata:Licensing). Il codice UN/LOCODE è la chiave (P1937); la lista UNECE originale NON è usata perché la sua licenza è incerta
- **Edizione:** Wikidata, interrogazione SPARQL (P1937 + P625; porti per comune P131)
- **Serve per:** Posizione dei porti sulla mappa

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `wikidata_porti_it.csv` | https://query.wikidata.org/sparql?query=SELECT+%3Fitem+%3Flab+%3Flat+%3Flon+%3Fadm+%3Fsl+%28GROUP_CONCAT%28DISTINCT+%3Fc%3B+separator%3D%22+%22%29+AS+%3Fcls%29+WHERE+%7B%0A++%3Fitem+wdt%3AP31%2Fwdt%3AP279%2A+wd%3AQ44782+%3B+wdt%3AP17+wd%3AQ38+%3B+wdt%3AP131+%3Fadm+%3B+wikibase%3Asitelinks+%3Fsl+.%0A++%3Fitem+p%3AP625%2Fpsv%3AP625+%3Fco+.+%3Fco+wikibase%3AgeoLatitude+%3Flat+%3B+wikibase%3AgeoLongitude+%3Flon+.%0A++%3Fitem+wdt%3AP31+%3Fc+.%0A++OPTIONAL+%7B+%3Fitem+rdfs%3Alabel+%3Flab+FILTER%28LANG%28%3Flab%29%3D%22it%22%29+%7D%0A%7D+GROUP+BY+%3Fitem+%3Flab+%3Flat+%3Flon+%3Fadm+%3Fsl | 2026-11-27 | 70.279 |
| `wikidata_unlocode_it.csv` | https://query.wikidata.org/sparql?query=SELECT+%3Fitem+%3Fcode+%3Flat+%3Flon+%3Flab+%3Fport+WHERE+%7B%0A++%3Fitem+wdt%3AP1937+%3Fcode+.+FILTER%28STRSTARTS%28%3Fcode%2C%22IT%22%29%29%0A++%3Fitem+p%3AP625%2Fpsv%3AP625+%3Fc+.+%3Fc+wikibase%3AgeoLatitude+%3Flat+%3B+wikibase%3AgeoLongitude+%3Flon+.%0A++OPTIONAL+%7B+%3Fitem+rdfs%3Alabel+%3Flab+FILTER%28LANG%28%3Flab%29%3D%22it%22%29+%7D%0A++BIND%28EXISTS+%7B+%3Fitem+wdt%3AP31%2Fwdt%3AP279%2A+wd%3AQ44782+%7D+AS+%3Fport%29%0A%7D | 2026-11-27 | 525.979 |

## ESA WorldCover 10 m 2021 v200 (`worldcover`)

- **Editore:** European Space Agency (ESA WorldCover consortium); hosted on the AWS Open Data Registry
- **Pagina:** https://esa-worldcover.org/en
- **Licenza:** CC BY 4.0. © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium
- **Edizione:** ESA WorldCover 2021 v200, 1/16 overview (~148 m), every other pixel (~296 m)
- **Serve per:** Hex land cover (biomes); Forest / cropland / built-up shares of each hex

| File | URL | Scaricato il | Byte |
|---|---|---|---|
| `N33E006_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E006_Map.tif | 2026-11-27 | 125.578 |
| `N33E006_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E006_Map.tif | 2026-11-27 | 159.782 |
| `N33E006_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E006_Map.tif | 2026-11-27 | 42.586 |
| `N33E006_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E006_Map.tif | 2026-11-27 | 36.954 |
| `N33E006_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E006_Map.tif | 2026-11-27 | 19.588 |
| `N33E006_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E006_Map.tif | 2026-11-27 | 23.640 |
| `N33E006_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E006_Map.tif | 2026-11-27 | 6.143 |
| `N33E006_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E006_Map.tif | 2026-11-27 | 1.081 |
| `N33E006_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E006_Map.tif | 2026-11-27 | 1.611 |
| `N33E006_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E006_Map.tif | 2026-11-27 | 65.536 |
| `N33E009_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E009_Map.tif | 2026-11-27 | 189.243 |
| `N33E009_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E009_Map.tif | 2026-11-27 | 86.959 |
| `N33E009_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E009_Map.tif | 2026-11-27 | 1.076 |
| `N33E009_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E009_Map.tif | 2026-11-27 | 75.634 |
| `N33E009_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E009_Map.tif | 2026-11-27 | 46.626 |
| `N33E009_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E009_Map.tif | 2026-11-27 | 1.468 |
| `N33E009_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E009_Map.tif | 2026-11-27 | 6.541 |
| `N33E009_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E009_Map.tif | 2026-11-27 | 27.579 |
| `N33E009_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E009_Map.tif | 2026-11-27 | 3.101 |
| `N33E009_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E009_Map.tif | 2026-11-27 | 65.536 |
| `N33E012_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E012_Map.tif | 2026-11-27 | 3.567 |
| `N33E012_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E012_Map.tif | 2026-11-27 | 6.401 |
| `N33E012_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E012_Map.tif | 2026-11-27 | 1.740 |
| `N33E012_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E012_Map.tif | 2026-11-27 | 1.252 |
| `N33E012_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E012_Map.tif | 2026-11-27 | 1.076 |
| `N33E012_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E012_Map.tif | 2026-11-27 | 1.076 |
| `N33E012_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E012_Map.tif | 2026-11-27 | 1.524 |
| `N33E012_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E012_Map.tif | 2026-11-27 | 1.602 |
| `N33E012_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E012_Map.tif | 2026-11-27 | 1.076 |
| `N33E012_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E012_Map.tif | 2026-11-27 | 65.536 |
| `N36E006_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E006_Map.tif | 2026-11-27 | 1.076 |
| `N36E006_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E006_Map.tif | 2026-11-27 | 5.051 |
| `N36E006_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E006_Map.tif | 2026-11-27 | 5.583 |
| `N36E006_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E006_Map.tif | 2026-11-27 | 93.010 |
| `N36E006_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E006_Map.tif | 2026-11-27 | 88.117 |
| `N36E006_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E006_Map.tif | 2026-11-27 | 23.113 |
| `N36E006_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E006_Map.tif | 2026-11-27 | 24.635 |
| `N36E006_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E006_Map.tif | 2026-11-27 | 34.335 |
| `N36E006_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E006_Map.tif | 2026-11-27 | 7.033 |
| `N36E006_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E006_Map.tif | 2026-11-27 | 65.536 |
| `N36E009_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E009_Map.tif | 2026-11-27 | 2.683 |
| `N36E009_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E009_Map.tif | 2026-11-27 | 1.076 |
| `N36E009_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E009_Map.tif | 2026-11-27 | 2.511 |
| `N36E009_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E009_Map.tif | 2026-11-27 | 117.567 |
| `N36E009_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E009_Map.tif | 2026-11-27 | 42.561 |
| `N36E009_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E009_Map.tif | 2026-11-27 | 3.386 |
| `N36E009_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E009_Map.tif | 2026-11-27 | 36.768 |
| `N36E009_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E009_Map.tif | 2026-11-27 | 5.920 |
| `N36E009_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E009_Map.tif | 2026-11-27 | 1.076 |
| `N36E009_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E009_Map.tif | 2026-11-27 | 65.536 |
| `N36E012_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E012_Map.tif | 2026-11-27 | 51.774 |
| `N36E012_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E012_Map.tif | 2026-11-27 | 54.970 |
| `N36E012_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E012_Map.tif | 2026-11-27 | 17.398 |
| `N36E012_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E012_Map.tif | 2026-11-27 | 15.326 |
| `N36E012_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E012_Map.tif | 2026-11-27 | 87.822 |
| `N36E012_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E012_Map.tif | 2026-11-27 | 36.161 |
| `N36E012_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E012_Map.tif | 2026-11-27 | 1.512 |
| `N36E012_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E012_Map.tif | 2026-11-27 | 3.173 |
| `N36E012_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E012_Map.tif | 2026-11-27 | 1.356 |
| `N36E012_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E012_Map.tif | 2026-11-27 | 65.536 |
| `N36E015_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E015_Map.tif | 2026-11-27 | 64.462 |
| `N36E015_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E015_Map.tif | 2026-11-27 | 25.761 |
| `N36E015_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E015_Map.tif | 2026-11-27 | 1.076 |
| `N36E015_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E015_Map.tif | 2026-11-27 | 29.677 |
| `N36E015_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E015_Map.tif | 2026-11-27 | 1.076 |
| `N36E015_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E015_Map.tif | 2026-11-27 | 1.076 |
| `N36E015_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E015_Map.tif | 2026-11-27 | 1.076 |
| `N36E015_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E015_Map.tif | 2026-11-27 | 1.076 |
| `N36E015_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E015_Map.tif | 2026-11-27 | 1.076 |
| `N36E015_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E015_Map.tif | 2026-11-27 | 65.536 |
| `N36E018_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E018_Map.tif | 2026-11-27 | 1.076 |
| `N36E018_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E018_Map.tif | 2026-11-27 | 22.161 |
| `N36E018_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E018_Map.tif | 2026-11-27 | 18.640 |
| `N36E018_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E018_Map.tif | 2026-11-27 | 1.076 |
| `N36E018_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E018_Map.tif | 2026-11-27 | 2.100 |
| `N36E018_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E018_Map.tif | 2026-11-27 | 2.495 |
| `N36E018_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E018_Map.tif | 2026-11-27 | 1.076 |
| `N36E018_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E018_Map.tif | 2026-11-27 | 1.076 |
| `N36E018_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E018_Map.tif | 2026-11-27 | 1.076 |
| `N36E018_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36E018_Map.tif | 2026-11-27 | 65.536 |
| `N39E006_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E006_Map.tif | 2026-11-27 | 1.076 |
| `N39E006_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E006_Map.tif | 2026-11-27 | 24.577 |
| `N39E006_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E006_Map.tif | 2026-11-27 | 28.525 |
| `N39E006_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E006_Map.tif | 2026-11-27 | 1.076 |
| `N39E006_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E006_Map.tif | 2026-11-27 | 55.564 |
| `N39E006_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E006_Map.tif | 2026-11-27 | 45.249 |
| `N39E006_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E006_Map.tif | 2026-11-27 | 1.076 |
| `N39E006_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E006_Map.tif | 2026-11-27 | 14.512 |
| `N39E006_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E006_Map.tif | 2026-11-27 | 7.194 |
| `N39E006_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E006_Map.tif | 2026-11-27 | 65.536 |
| `N39E009_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E009_Map.tif | 2026-11-27 | 66.927 |
| `N39E009_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E009_Map.tif | 2026-11-27 | 1.583 |
| `N39E009_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E009_Map.tif | 2026-11-27 | 1.965 |
| `N39E009_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E009_Map.tif | 2026-11-27 | 99.704 |
| `N39E009_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E009_Map.tif | 2026-11-27 | 1.076 |
| `N39E009_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E009_Map.tif | 2026-11-27 | 1.076 |
| `N39E009_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E009_Map.tif | 2026-11-27 | 9.818 |
| `N39E009_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E009_Map.tif | 2026-11-27 | 1.076 |
| `N39E009_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E009_Map.tif | 2026-11-27 | 1.076 |
| `N39E009_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E009_Map.tif | 2026-11-27 | 65.536 |
| `N39E012_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E012_Map.tif | 2026-11-27 | 78.505 |
| `N39E012_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E012_Map.tif | 2026-11-27 | 140.117 |
| `N39E012_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E012_Map.tif | 2026-11-27 | 42.605 |
| `N39E012_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E012_Map.tif | 2026-11-27 | 1.590 |
| `N39E012_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E012_Map.tif | 2026-11-27 | 3.463 |
| `N39E012_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E012_Map.tif | 2026-11-27 | 8.050 |
| `N39E012_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E012_Map.tif | 2026-11-27 | 1.130 |
| `N39E012_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E012_Map.tif | 2026-11-27 | 1.076 |
| `N39E012_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E012_Map.tif | 2026-11-27 | 1.124 |
| `N39E012_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E012_Map.tif | 2026-11-27 | 65.536 |
| `N39E015_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E015_Map.tif | 2026-11-27 | 133.794 |
| `N39E015_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E015_Map.tif | 2026-11-27 | 75.099 |
| `N39E015_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E015_Map.tif | 2026-11-27 | 4.380 |
| `N39E015_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E015_Map.tif | 2026-11-27 | 106.420 |
| `N39E015_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E015_Map.tif | 2026-11-27 | 96.556 |
| `N39E015_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E015_Map.tif | 2026-11-27 | 18.548 |
| `N39E015_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E015_Map.tif | 2026-11-27 | 7.160 |
| `N39E015_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E015_Map.tif | 2026-11-27 | 19.765 |
| `N39E015_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E015_Map.tif | 2026-11-27 | 1.076 |
| `N39E015_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E015_Map.tif | 2026-11-27 | 65.536 |
| `N39E018_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E018_Map.tif | 2026-11-27 | 8.043 |
| `N39E018_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E018_Map.tif | 2026-11-27 | 170.026 |
| `N39E018_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E018_Map.tif | 2026-11-27 | 27.808 |
| `N39E018_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E018_Map.tif | 2026-11-27 | 39.472 |
| `N39E018_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E018_Map.tif | 2026-11-27 | 118.741 |
| `N39E018_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E018_Map.tif | 2026-11-27 | 29.368 |
| `N39E018_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E018_Map.tif | 2026-11-27 | 1.076 |
| `N39E018_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E018_Map.tif | 2026-11-27 | 6.376 |
| `N39E018_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E018_Map.tif | 2026-11-27 | 9.694 |
| `N39E018_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E018_Map.tif | 2026-11-27 | 65.536 |
| `N42E006_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E006_Map.tif | 2026-11-27 | 144.795 |
| `N42E006_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E006_Map.tif | 2026-11-27 | 117.242 |
| `N42E006_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E006_Map.tif | 2026-11-27 | 17.286 |
| `N42E006_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E006_Map.tif | 2026-11-27 | 43.315 |
| `N42E006_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E006_Map.tif | 2026-11-27 | 6.237 |
| `N42E006_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E006_Map.tif | 2026-11-27 | 13.468 |
| `N42E006_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E006_Map.tif | 2026-11-27 | 1.076 |
| `N42E006_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E006_Map.tif | 2026-11-27 | 5.172 |
| `N42E006_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E006_Map.tif | 2026-11-27 | 7.848 |
| `N42E006_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E006_Map.tif | 2026-11-27 | 65.536 |
| `N42E009_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E009_Map.tif | 2026-11-27 | 90.930 |
| `N42E009_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E009_Map.tif | 2026-11-27 | 171.439 |
| `N42E009_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E009_Map.tif | 2026-11-27 | 40.948 |
| `N42E009_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E009_Map.tif | 2026-11-27 | 37.570 |
| `N42E009_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E009_Map.tif | 2026-11-27 | 130.035 |
| `N42E009_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E009_Map.tif | 2026-11-27 | 44.653 |
| `N42E009_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E009_Map.tif | 2026-11-27 | 15.397 |
| `N42E009_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E009_Map.tif | 2026-11-27 | 2.486 |
| `N42E009_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E009_Map.tif | 2026-11-27 | 9.184 |
| `N42E009_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E009_Map.tif | 2026-11-27 | 65.536 |
| `N42E012_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E012_Map.tif | 2026-11-27 | 92.492 |
| `N42E012_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E012_Map.tif | 2026-11-27 | 18.513 |
| `N42E012_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E012_Map.tif | 2026-11-27 | 15.848 |
| `N42E012_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E012_Map.tif | 2026-11-27 | 165.893 |
| `N42E012_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E012_Map.tif | 2026-11-27 | 102.753 |
| `N42E012_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E012_Map.tif | 2026-11-27 | 1.602 |
| `N42E012_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E012_Map.tif | 2026-11-27 | 34.553 |
| `N42E012_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E012_Map.tif | 2026-11-27 | 40.471 |
| `N42E012_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E012_Map.tif | 2026-11-27 | 3.676 |
| `N42E012_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E012_Map.tif | 2026-11-27 | 65.536 |
| `N42E015_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E015_Map.tif | 2026-11-27 | 129.888 |
| `N42E015_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E015_Map.tif | 2026-11-27 | 117.737 |
| `N42E015_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E015_Map.tif | 2026-11-27 | 31.929 |
| `N42E015_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E015_Map.tif | 2026-11-27 | 15.226 |
| `N42E015_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E015_Map.tif | 2026-11-27 | 73.030 |
| `N42E015_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E015_Map.tif | 2026-11-27 | 30.143 |
| `N42E015_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E015_Map.tif | 2026-11-27 | 1.364 |
| `N42E015_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E015_Map.tif | 2026-11-27 | 1.721 |
| `N42E015_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E015_Map.tif | 2026-11-27 | 1.076 |
| `N42E015_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E015_Map.tif | 2026-11-27 | 65.536 |
| `N42E018_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E018_Map.tif | 2026-11-27 | 124.360 |
| `N42E018_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E018_Map.tif | 2026-11-27 | 172.365 |
| `N42E018_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E018_Map.tif | 2026-11-27 | 41.998 |
| `N42E018_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E018_Map.tif | 2026-11-27 | 121.317 |
| `N42E018_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E018_Map.tif | 2026-11-27 | 133.139 |
| `N42E018_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E018_Map.tif | 2026-11-27 | 36.136 |
| `N42E018_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E018_Map.tif | 2026-11-27 | 9.244 |
| `N42E018_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E018_Map.tif | 2026-11-27 | 33.442 |
| `N42E018_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E018_Map.tif | 2026-11-27 | 6.301 |
| `N42E018_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42E018_Map.tif | 2026-11-27 | 65.536 |
| `N45E006_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E006_Map.tif | 2026-11-27 | 166.275 |
| `N45E006_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E006_Map.tif | 2026-11-27 | 182.727 |
| `N45E006_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E006_Map.tif | 2026-11-27 | 44.396 |
| `N45E006_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E006_Map.tif | 2026-11-27 | 163.328 |
| `N45E006_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E006_Map.tif | 2026-11-27 | 153.912 |
| `N45E006_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E006_Map.tif | 2026-11-27 | 41.355 |
| `N45E006_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E006_Map.tif | 2026-11-27 | 30.339 |
| `N45E006_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E006_Map.tif | 2026-11-27 | 37.232 |
| `N45E006_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E006_Map.tif | 2026-11-27 | 8.215 |
| `N45E006_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E006_Map.tif | 2026-11-27 | 65.536 |
| `N45E009_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E009_Map.tif | 2026-11-27 | 170.418 |
| `N45E009_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E009_Map.tif | 2026-11-27 | 153.053 |
| `N45E009_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E009_Map.tif | 2026-11-27 | 36.949 |
| `N45E009_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E009_Map.tif | 2026-11-27 | 162.405 |
| `N45E009_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E009_Map.tif | 2026-11-27 | 156.205 |
| `N45E009_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E009_Map.tif | 2026-11-27 | 44.135 |
| `N45E009_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E009_Map.tif | 2026-11-27 | 36.967 |
| `N45E009_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E009_Map.tif | 2026-11-27 | 34.172 |
| `N45E009_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E009_Map.tif | 2026-11-27 | 8.855 |
| `N45E009_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E009_Map.tif | 2026-11-27 | 65.536 |
| `N45E012_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E012_Map.tif | 2026-11-27 | 156.844 |
| `N45E012_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E012_Map.tif | 2026-11-27 | 131.911 |
| `N45E012_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E012_Map.tif | 2026-11-27 | 33.292 |
| `N45E012_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E012_Map.tif | 2026-11-27 | 146.566 |
| `N45E012_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E012_Map.tif | 2026-11-27 | 113.198 |
| `N45E012_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E012_Map.tif | 2026-11-27 | 25.605 |
| `N45E012_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E012_Map.tif | 2026-11-27 | 10.866 |
| `N45E012_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E012_Map.tif | 2026-11-27 | 21.608 |
| `N45E012_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E012_Map.tif | 2026-11-27 | 4.384 |
| `N45E012_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E012_Map.tif | 2026-11-27 | 65.536 |
| `N45E015_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E015_Map.tif | 2026-11-27 | 155.466 |
| `N45E015_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E015_Map.tif | 2026-11-27 | 158.006 |
| `N45E015_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E015_Map.tif | 2026-11-27 | 35.977 |
| `N45E015_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E015_Map.tif | 2026-11-27 | 154.902 |
| `N45E015_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E015_Map.tif | 2026-11-27 | 158.401 |
| `N45E015_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E015_Map.tif | 2026-11-27 | 36.522 |
| `N45E015_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E015_Map.tif | 2026-11-27 | 21.229 |
| `N45E015_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E015_Map.tif | 2026-11-27 | 31.454 |
| `N45E015_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E015_Map.tif | 2026-11-27 | 8.716 |
| `N45E015_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E015_Map.tif | 2026-11-27 | 65.536 |
| `N45E018_L4_t0.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E018_Map.tif | 2026-11-27 | 160.434 |
| `N45E018_L4_t1.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E018_Map.tif | 2026-11-27 | 149.670 |
| `N45E018_L4_t2.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E018_Map.tif | 2026-11-27 | 30.385 |
| `N45E018_L4_t3.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E018_Map.tif | 2026-11-27 | 139.119 |
| `N45E018_L4_t4.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E018_Map.tif | 2026-11-27 | 115.419 |
| `N45E018_L4_t5.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E018_Map.tif | 2026-11-27 | 21.826 |
| `N45E018_L4_t6.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E018_Map.tif | 2026-11-27 | 28.083 |
| `N45E018_L4_t7.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E018_Map.tif | 2026-11-27 | 24.482 |
| `N45E018_L4_t8.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E018_Map.tif | 2026-11-27 | 4.917 |
| `N45E018_header.bin` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N45E018_Map.tif | 2026-11-27 | 65.536 |
| `esa_worldcover_grid.geojson` | https://esa-worldcover.s3.eu-central-1.amazonaws.com/esa_worldcover_grid.geojson | 2026-11-27 | 543.674 |
