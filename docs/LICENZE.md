# Licenze delle fonti

Verifica del 27 novembre 2026, fatta leggendo le pagine ufficiali indicate. Regola del progetto: una fonte con licenza
dubbia o non trovata **resta fuori**. Questo file si aggiorna nello stesso commit in cui entra o cambia una fonte.

Il **codice** è MIT (da usaciv, © 2026 Andrej Karpathy). I **dati derivati** in `web/data` portano le licenze delle
fonti da cui vengono: CC BY per la gran parte, ODbL per quelli derivati da OpenStreetMap (vedi sotto).

Legenda verdetto: **OK** = si usa liberamente · **OK con condizioni** = si usa rispettando le condizioni scritte ·
**FUORI** = non si usa (licenza che vieta, o licenza non trovata).

## Fonti ammesse

| Fonte | Serve per | Licenza | Dove è dichiarata | Attribuzione e condizioni | Login | Verdetto |
|---|---|---|---|---|---|---|
| ISTAT: confini, demografia, registro ASIA unità locali, registro istituzioni pubbliche, censimento permanente (anche condizione professionale per comune 2024), conti economici territoriali, trasporto marittimo, merci su strada, basi territoriali 2021 (sezioni di censimento con POP21) | confini, popolazione, rese (addetti, occupati, valore aggiunto), istruzione, disoccupazione, porti, rotte, pesi di popolazione per le zone OMI | CC BY 4.0 | istat.it/note-legali ("Salvo diversa indicazione, tutti i contenuti…") ✔ verificata a mano | "Fonte: Istat", link alla licenza, indicare le modifiche, nessun avallo implicito, niente loghi. La pagina linka ancora la 3.0 IT: si cita la 4.0 | No | OK con condizioni |
| MEF, Dipartimento delle Finanze: redditi e variabili IRPEF su base comunale | resa Oro, lente reddito | CC BY 3.0 IT | campo "Tipo licenza" del file nella pagina open data ✔ verificata a mano | "MEF - Dipartimento delle Finanze" | No | OK con condizioni |
| Agenzia delle Entrate, OMI quotazioni immobiliari (1° semestre 2026: valori e perimetri delle zone) | valore delle case (€/m²) e affitto (€/m² al mese) per comune, città, regione e Italia (`ade_omi`); lente DotLink prezzi | CC BY 4.0 | pagina "Forniture dati OMI" ✔ verificata a mano | "Agenzia delle Entrate – OMI"; dire che la media per comune è un'elaborazione nostra delle zone OMI; le quotazioni sono indicazioni di massima, non perizie; non ripubblicare i file grezzi (il file è scaricato a mano e il suo nome originale contiene un codice fiscale: non va scritto da nessuna parte) | **Sì** (area riservata, fornitura scaricata a mano il 27 novembre 2026) | OK con condizioni |
| OpenStreetMap | strade, ferrovie, centrali elettriche | ODbL 1.0 | osm.org/copyright | "© OpenStreetMap contributors", link a osm.org/copyright; **i file derivati sono ODbL** (sezione sotto) | No | OK con condizioni |
| Natural Earth | paesi confinanti, laghi, fiumi | pubblico dominio | naturalearthdata.com/about/terms-of-use | facoltativa "Made with Natural Earth" | No | OK |
| NOAA ETOPO 2022 | rilievo, profondità del mare | CC0 1.0 | metadati ISO di NCEI | citazione: NOAA NCEI 2022, ETOPO 2022 15 Arc-Second Global Relief Model, doi:10.25921/fd45-gt74 | No | OK |
| ESA WorldCover 10 m | copertura del suolo | CC BY 4.0 | esa-worldcover.org/en/data-access | "© ESA WorldCover project [anno] / Contains modified Copernicus Sentinel data ([anno]) processed by ESA WorldCover consortium" | No (S3/Zenodo) | OK con condizioni |
| MUR, Ufficio Statistica (USTAT) | università | IODL 2.0 (su dati.gov.it il dataset iscritti risulta pubblico dominio) | dati-ustat.mur.gov.it | "MUR, Ufficio Statistica e Studi" | No | OK con condizioni |
| MASE, Elenco ufficiale aree protette (EUAP) | meraviglie: parchi nazionali | CC BY 4.0 | metadati CKAN su dati.gov.it | citare il MASE. **Non usata**: oggi il file non è scaricabile (solo WMS) | No | OK con condizioni |
| Wikidata | siti UNESCO, parchi nazionali (codice EUAP), posizioni dei porti | CC0 1.0 | wikidata.org/wiki/Wikidata:Licensing | nessuna obbligatoria; si cita Wikidata | No | OK |
| OurAirports | posizione degli aeroporti | Unlicense (pubblico dominio) | file LICENSE del repo ourairports-data | nessuna | No | OK |
| EEA, Natura 2000 / CDDA | aree protette | CC BY (nota legale EEA) | eea.europa.eu nota legale | citare EEA. ⚠️ metadati del singolo dataset da riconfermare prima dell'uso | No | OK con condizioni |
| Dipartimento della Protezione Civile, classificazione sismica dei comuni | lente rischio | CC BY 4.0 | protezionecivile.gov.it, note legali | "Fonte: Dipartimento della Protezione Civile - Presidenza del Consiglio dei Ministri" | No | OK con condizioni |
| ISPRA IdroGEO: frane, indicatori di rischio per comune | lente rischio | CC BY 4.0 | pagina open data IdroGEO | citare ISPRA e la pagina | No | OK con condizioni |
| ISPRA IdroGEO: mosaicatura alluvioni 2020 | lente rischio | **CC BY-SA 4.0** | pagina open data IdroGEO | share-alike: un file che contiene questi valori si pubblica in CC BY-SA 4.0, in un file separato | No | OK con condizioni |
| Eurostat, `une_rt_a` (tasso di disoccupazione annuale, indagine forze di lavoro) | confronto nazionale accanto alla disoccupazione del censimento (`eurostat_disoccupazione`) | CC BY 4.0 (Decisione 2011/833/UE) | ec.europa.eu/eurostat/help/copyright-notice ✔ verificata 27/11/2026 | "Fonte: Eurostat". La pagina esclude il riuso commerciale dei dati attribuiti a fonti diverse da Eurostat: qui è un dataset Eurostat e l'uso non è commerciale | No | OK con condizioni |
| Registro delle imprese, sezioni speciali: startup e PMI innovative, incubatori certificati (InfoCamere per il MIMIT) | lente Innovazione, imprese innovative (`registro_startup`) | nessuna licenza aperta: condizioni d'uso del portale | note legali e condizioni del servizio API di startup.registroimprese.it; esame in `docs/fonte_startup_verifica.md` | si possono **rappresentare** i dati citando startup.registroimprese.it; **non** ridistribuire gli elenchi. Si pubblicano solo conteggi per comune; i file grezzi restano fuori da git | captcha, scarico a mano | OK con condizioni |
| Commissione europea, CORDIS: progetti Horizon 2020 e Horizon Europe (archivi CSV) | lente Innovazione, fondi europei (`cordis_horizon`) | Commission reuse notice (Decisione 2011/833/UE), **non CC BY** | licenza `COM_REUSE` dei due dataset su data.europa.eu | "© Unione europea, CORDIS"; dire che le somme sono un'elaborazione. Il CC BY 4.0 della pagina legale di CORDIS riguarda i contenuti editoriali del sito. I testi dei beneficiari (obiettivi dei progetti) hanno condizioni proprie: non si leggono. Si pubblicano solo somme e conteggi, mai i nomi delle organizzazioni | No | OK con condizioni |
| EFFIS (Copernicus) | lente rischio, incendi | CC BY 4.0 (Decisione 2011/833/UE) | pagina data license EFFIS | "© European Union, 1995-[anno]", indicare le modifiche | No | OK con condizioni |

## Fonti escluse

| Fonte | Motivo | Cosa la sostituisce |
|---|---|---|
| SRTM15+ (Tozer et al. 2019) | licenza non trovata (OpenTopography: "Not Provided") | ETOPO 2022 |
| Terna (dati e download center) | note legali: solo uso personale e non commerciale | OpenStreetMap `power=plant` / `power=line` |
| GSE Atlaimpianti | vieta download permanente e trasferimento dei dati; banca dati protetta | OpenStreetMap |
| ENAC, dati di traffico aereo | licenza non trovata ("liberamente utilizzabili", nessuna licenza nominata) | ISTAT trasporto aereo, oppure Eurostat `avia_paoa` (licenza da verificare prima dell'uso) |
| Assaeroporti | riproduzione vietata senza consenso scritto | come sopra |
| Assoporti | licenza non trovata | ISTAT trasporto marittimo |
| UNESCO, World Heritage List (file scaricabili) | ripubblicazione solo con autorizzazione scritta, uso non commerciale | da trovare: Wikidata (CC0) da verificare; altrimenti i siti UNESCO restano fuori dalle meraviglie |
| Protected Planet WDPA | niente uso commerciale né ridistribuzione | EUAP (MASE) ed EEA |
| MiC, visitatori dei musei statali | licenza non trovata su statistica.cultura.gov.it | resta fuori finché il MiC non conferma (dati@cultura.gov.it) |
| Il Sole 24 Ore, Qualità della vita | CC BY-NC | non si usa |

## OpenStreetMap e ODbL, nel nostro caso

- Una **mappa disegnata** (immagine, schermata, trailer) è un *Produced Work*: basta l'avviso "© OpenStreetMap
  contributors" con i link.
- Un **JSON con strade e ferrovie rasterizzate sugli esagoni**, o con conteggi per comune presi da OSM, è un
  *Derivative Database*: va pubblicato in **ODbL**.
- In pratica: i valori derivati da OSM stanno in file propri (per esempio `infrastructure.json`) dichiarati ODbL nel
  README e nell'Almanacco; il codice resta MIT, gli altri JSON restano CC BY. Un campo che mescola OSM e altre fonti
  rende ODbL l'intero file: si evita.
- Attribuzione OSM visibile sulla mappa e nel README.

## Dati DotLink

Da DotLink arrivano solo valori per comune. Portano con sé le licenze delle fonti a monte.

| Lente | Fonti a monte | Conseguenza per la pubblicazione |
|---|---|---|
| Potenziale solare | GBA ODbL e Overture (ODbL), PVGIS (JRC, uso libero con citazione), Copernicus HRL (dichiarare la fonte), ISPRA PAI frane (CC BY 4.0), Natura 2000 (EEA) | il file della lente è **ODbL** per via degli edifici; attribuzioni: OSM, Microsoft, GBA (doi:10.57967/hf/6771), JRC PVGIS, Copernicus. Ogni punteggio va riverificato prima di entrare |
| Prospettiva urbana + prezzo OMI | ISTAT, OMI, Copernicus, OSM via Overpass, tempi di guida OSRM | ODbL per la parte OSM. I tempi di guida e l'anagrafica dei comuni vanno ricalcolati in locale e da ISTAT prima di entrare |
| Rischio | classificazione sismica DPC, ISPRA, EFFIS, OSM | se il punteggio alluvioni usa la mosaicatura 2020, il file è **CC BY-SA 4.0**; con OSM, **ODbL**: le due condizioni insieme vanno valutate prima della fase 3b |

Da riconfermare a mano, perché i server non rispondevano durante la verifica: metadati EEA di Natura 2000 e data
policy Copernicus (land.copernicus.eu).
