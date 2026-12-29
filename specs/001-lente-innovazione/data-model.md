# Data Model: lente Innovazione

## Territory

Un comune, una provincia, una regione o l'Italia.

| Campo | Regola |
|---|---|
| `Territory.population` | residenti al 1° gennaio, ISTAT; già nel repo |
| `Territory.rate_source` | `comune` se `population` ≥ 5.000, altrimenti `provincia`. Vale solo per i comuni; la scheda lo ricava dal tasso nullo e da `rate_min_pop` |

## HighTech

| Campo | Tipo | Regola |
|---|---|---|
| `HighTech.hightech_n` | numero, 2 decimali | addetti nelle divisioni 21, 26, 59, 60, 61, 62, 63, 72; divisione senza riga = 0 |
| `HighTech.asia_n` | numero, 2 decimali | addetti totali ASIA (codice `0010`) |
| `HighTech.hightech` | frazione 0..1 o null | `hightech_n ÷ asia_n`; null se il denominatore è 0 o, nel comune, sotto soglia |

Provincia, regione e Italia: rapporto fra le somme, mai media dei rapporti.

## Registry

Campi esistenti (`startups_n`, `pmi_n`, `incubators_n`, `innov`, `innov_per10k`). Cambia solo la soglia di
`Registry.innov` nel comune: null sotto i 5.000 abitanti, non più sotto i 10.000.

## Participation

Vive solo in memoria e negli aggregati: nessun nome di organizzazione esce dalla fonte.

| Campo | Regola |
|---|---|
| `Participation.programme` | `h2020` oppure `he` |
| `Participation.kind` | `public` (HES, REC, PUB), `sme` (PRC con SME = true), `company` (altri PRC), `other` (OTH, vuoto) |
| `Participation.eur` | `netEcContribution`; un valore non numerico ferma il processo |
| `Participation.counted` | vero per `coordinator`, `participant`, `thirdParty`; una volta per progetto e organizzazione |
| `Participation.comune` | codice ISTAT o non abbinato |

## Horizon

| Campo | Tipo | Regola |
|---|---|---|
| `Horizon.horizon_eur` | intero, € | somma di `Participation.eur` |
| `Horizon.horizon_n` | intero | somma delle partecipazioni contate |
| `Horizon.horizon_pc` | numero, 2 decimali, o null | `horizon_eur ÷ population`; null nel comune sotto soglia |
| `Horizon.split` | `{h2020, he} × {public, company, sme, other} → [n, eur]` | la somma delle celle è uguale ai totali |
| `Horizon.coverage` | `{eur_share, rows_share, unmatched_eur}` | solo Italia; i fondi non abbinati contano nel totale Italia, non nelle regioni |

Un comune assente vale 0: il file copre tutta Italia.

## ChainMeasure

| Campo | Regola |
|---|---|
| `ChainMeasure.lens` | `hightech`, `startups`, `horizon`, in quest'ordine |
| `ChainMeasure.note` | cosa misura, cosa non misura, soglia; al massimo 200 caratteri |
| `ChainMeasure.source` | id di `sources.json`, da cui vengono data e licenza |
| `ChainMeasure.higher_is` | sempre `neutral` |

## Valore sulla mappa

Per ogni comune: il tasso del comune se c'è la soglia, altrimenti quello della provincia. Per ogni esagono: media
pesata sui residenti, con la funzione `spread()` delle altre lenti.
