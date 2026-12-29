# Contratto: dati pubblicati e indirizzo

Si aggiunge soltanto: nessun campo esistente cambia nome o tipo. Il significato di `startups` cambia (da provincia a
comune o provincia) e si scrive in `docs/PORTING.md`.

## lenses.json

```jsonc
{
  "families": [{"id": "innovazione", "name": "Innovazione", "icon": "l-startups", "emoji": "🚀",
                "group": "knowledge", "default": "hightech"}],
  "lenses": [
    {"id": "hightech", "family": "innovazione", "short": "Alta tecnologia",     "format": "pct",   "scale": "linear", "source": "istat_asia"},
    {"id": "startups", "family": "innovazione", "short": "Imprese innovative",  "format": "float", "scale": "linear", "source": "registro_startup"},
    {"id": "horizon",  "family": "innovazione", "short": "Fondi europei",       "format": "usd",   "scale": "log",    "source": "cordis_horizon"}
  ]
}
```

- Senza `horizon` la famiglia funziona con due misure e il selettore mostra «Fondi europei: in arrivo», non toccabile.
- `usd` è il formato che nel progetto stampa gli euro («186 €»): non serve un formato nuovo.

**Testi `note`** (al massimo 200 caratteri, da rifinire con Reds):

- `hightech`: «Addetti in farmaceutica, elettronica, digitale, media e ricerca, senza università ed enti pubblici. Non
  misura l'innovazione. Sotto 5.000 abitanti: valore provinciale.» (accorciato in T013: a 375 px prendeva quattro righe;
  l'elenco completo delle divisioni è nella `description`)
- `startups`: «Startup e PMI iscritte al Registro, per sede legale. Chi cresce esce dall'elenco; i bandi regionali
  alzano il numero. Sotto 5.000 abitanti: valore provinciale.»
- `horizon`: «Fondi Horizon dal 2014, per sede di chi li riceve: il CNR porta a Roma anche gli istituti altrove.
  Collocato il 99,9% dei fondi. Sotto 5.000 abitanti: valore provinciale.» La quota viene dai dati.

## counties.json

Colonne nuove dopo `innov`: `hightech_n`, `asia_n`, `hightech`, `horizon_n`, `horizon_eur`, `horizon_pc`.

## cities.json, states.json, nation.json

Campi nuovi nell'oggetto del territorio: `hightech_n`, `asia_n`, `hightech`, `horizon_n`, `horizon_eur`,
`horizon_pc`, `horizon_split`. In `nation.json`, `innov_note.rate_min_pop` vale 5000 e si aggiunge `horizon_note`
(`vintage`, `coverage`, `text`).

## horizon.json (nuovo, caricato all'apertura di una scheda comune)

```jsonc
{"vintage": "…", "comuni": {"015146": {"h2020": {"public": [0, 0], "company": [0, 0], "sme": [0, 0], "other": [0, 0]}, "he": {}}}}
```

Coppie `[partecipazioni, euro]`. Solo i comuni con almeno una partecipazione. Se il file manca, la scheda mostra i
totali senza il dettaglio.

## Indirizzo

`#lens=hightech`, `#lens=startups`, `#lens=horizon`. Nessuna chiave nuova. I link già condivisi con `lens=startups`
restano validi.
