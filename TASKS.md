# TASKS — italiaciv

## Adesso

- [x] Repo pubblico (MacroReds/italiaciv) e deploy Vercel su italiaciv.marcoreds.com (27/11).
- [x] Richiesta EarthCiv inviata il 27/11: https://github.com/earthciv/earthciv/issues/49 (seguire la risposta).
- [ ] Post LinkedIn (Marco, poi pagina VB), previsto il 28/11: **solo con l'ok di Marco**. Niente X né thread di
      Karpathy (Marco non usa X). Bozze v2 e
      trailer v2 in `Mio VENTURE BOTTEGA/03_Marketing/LinkedIn/01_Posts_Marco/2026-11/`.
- [ ] Ogni modifica al sito va rideployata a mano: `cd web && vercel --prod` (il progetto non è collegato a GitHub). Un dominio
      aggiunto dopo l'ultimo deploy si aggancia solo al deploy successivo: senza, niente certificato HTTPS.

- [x] Lente Innovazione a tre misure: branch `feature/lente-innovazione-speckit` unito a main e pubblicato (29/12).

## Prossimi

- [ ] Arrotondamento instabile: `Field.total` in `pipeline/build/comuni.py` somma decimali su un insieme, e a ogni build
      qualche valore di città e regioni cambia di 1. Correzione: sommare in ordine fisso o con `fsum`.

- [ ] Lenti DotLink (solare, OMI, rischio): servono gli export per comune dai repo privati; il rischio
      copre 4 regioni su 20.
- [x] Distretti e Cittadini (27/11).
- [ ] Livelli non fatti: `trade.json` (rotte commerciali, fonte solo regionale), `disasters.json` (vedi `LIMITI.md`).
- [ ] Prima di aggiungere le lenti DotLink: riverificare le licenze a monte di ciascun punteggio (nota riservata in
      `Mio VENTURE BOTTEGA/00_Studio/Strategia/DotLink_NoteLicenze_v1.md`).
- [x] Porti sul porto vero: 47 su 55 (27/11). Restano sulla località Bari, Falconara, Marina di Carrara, Fiumicino,
      Oristano, Formia, Positano, Porto S. Stefano: riprovare NGA World Port Index quando torna online.

## Fatto

- [x] Fasi 0-5 del piano (2026-11-27).
- [x] Certificato ISTAT automatico e uv aggiornato (2026-11-27).
- [x] Sezioni di censimento 2021 e quotazioni OMI 2026/1: casa e affitto per comune (2026-11-27).
- [x] Disoccupazione per comune, censimento permanente 2024 (2026-11-27).
- [x] Lente «Valore delle case» (€/m², OMI) (2026-11-27).
- [x] Fase 6 (parte locale): README italiano, immagine di condivisione, immagini, trailer, scheda di revisione, bozze di lancio (2026-11-27).
- [x] Sezione «Redditi bassi» (ex Povertà) + lente: contribuenti sotto 10.000 € (MEF) (2026-11-27).
