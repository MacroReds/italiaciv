# italiaciv — scheda di revisione per Reds (fase 6, punto 5)

Aggiornata al 27 novembre 2026. Serve a dare l'ok ai dati e alle scelte **prima** di rendere pubblico il repo e il
sito. Per ogni riga: ✅ va bene · ✏️ da cambiare (scrivi come) · ❓ da discutere.

Come guardare: `uv run python -m pipeline serve` e poi http://127.0.0.1:8765. Clicca una città per il pannello, poi
«Apri la vista città»; i consiglieri sono nel tasto con la colonna in alto a destra.

## 1. Decisioni da confermare

| # | Decisione presa | Alternativa | Esito |
|---|---|---|---|
| 1 | Le città sono le **107 province e città metropolitane** (il valore aggiunto ISTAT è provinciale) | ~25 capoluoghi come nel piano | ✅ confermata il 27/11 |
| 2 | Il banner di una provincia sta sul **capoluogo**; con più capoluoghi (BAT, Pesaro e Urbino…) sul più popoloso | | ✅ confermata il 27/11 |
| 3 | Sottodominio **italiaciv.dotlink.ai** (era segnaposto in `web/index.html` e nel README) | altro nome | ✏️ cambiata il 27/11: **italiaciv.marcoreds.com** |
| 4 | Sigle delle regioni = prime tre lettere (PIE, LOM, LAZ…): ISTAT non ne pubblica | sigle a mano | ✅ confermata il 27/11 |
| 5 | Confini ISTAT **al 1° gennaio 2025** (la versione 2026 rinumera i comuni sardi) | 2026 | ✅ confermata il 27/11 |
| 6 | Esagono di **3 km** (≈ 23 km²) | 4 km, più leggero | ✅ confermata il 27/11 |
| 7 | Università: escluse le **telematiche** dalle 20 meraviglie | includerle | ✅ confermata il 27/11 |
| 8 | «Povertà» diventa **«Redditi bassi»** (contribuenti sotto 10.000 €): un tasso di povertà comunale non esiste | togliere la sezione | ✅ confermata il 27/11 |
| 9 | Valore delle case e affitti in **€/m²** (OMI), non per abitazione | | ✅ confermata il 27/11 |
| 10 | Livelli dell'originale **non portati**: militare (escluso per scelta), rotte commerciali, cittadini, distretti, calamità | farne qualcuno prima del lancio | ✅ confermata il 27/11 |
| 11 | Lenti DotLink (solare, prezzi, rischio) **rimandate**: manca l'export per comune, il rischio copre 4 regioni | | ✅ confermata il 27/11 |
| 12 | Copyright del porting: in `LICENSE` sotto «© 2026 Andrej Karpathy» c'è «© 2026 Marco Rossi (porting italiano: italiaciv)», a titolo personale come l'originale | Venture Bottega | ✅ deciso il 27/11 |

## 2. Numeri da controllare a campione

Valori letti oggi da `web/data/` (rigenerati dalla pipeline, non scritti a mano). Basta confrontarne qualcuno con
quello che sai o con la fonte.

| Area | Residenti 2025 | Valore aggiunto 2023 | Reddito medio per contribuente | Casa €/m² | Affitto €/m²·mese | Disoccupazione 2024 (censimento) |
|---|---|---|---|---|---|---|
| **Italia** | 58.943.464 | 1.925 mld € | 25.818 € | 1.536 | 6,00 | 7,15% |
| Roma (CM) | 4.222.648 | 180,8 mld € | 29.710 € | 2.601 | 10,64 | 7,98% |
| Milano (CM) | 3.246.455 | 207,1 mld € | 34.803 € | 2.949 | 10,78 | 5,63% |
| Napoli (CM) | 2.963.633 | 65,5 mld € | 22.290 € | 1.977 | 6,52 | 11,17% |
| Torino (CM) | 2.204.276 | 77,2 mld € | 28.340 € | 1.450 | 6,17 | 7,26% |
| Palermo (CM) | 1.198.738 | 25,8 mld € | 21.994 € | 1.139 | 4,04 | 12,75% |
| Firenze (CM) | 988.068 | 41,4 mld € | 28.520 € | 2.332 | 8,01 | 4,91% |
| Bolzano | 539.679 | 29,6 mld € | 29.846 € | 3.198 | 9,80 | 2,61% |
| Cagliari (CM) | 417.532 | 13,0 mld € | 25.636 € | 1.862 | 7,15 | 10,60% |

Correzioni dopo la prima revisione (27/11):

- **Reddito**: ora è reddito complessivo ÷ contribuenti con reddito complessivo, come il MEF (prima ÷ tutti i
  contribuenti: Italia 25.127 €). Attenzione all'anno: è l'anno d'imposta **2024**; il 24.830 € citato dal MEF è il 2023.
- **Disoccupazione**: 7,15% è il censimento permanente, l'unica fonte per comune. Il dato ufficiale dell'indagine
  sulle forze di lavoro 2024 è 6,5% (15-74 anni): ora l'app lo mostra accanto, e ogni etichetta dice «censimento».
- **Aggregati**: nessuna media semplice. Reddito = somma ÷ somma; disoccupazione = disoccupati ÷ forze di lavoro
  sommati (la somma coincide con la riga Italia ISTAT); case e affitti = media delle zone OMI pesata sui residenti.

Valori estremi da guardare con occhio critico (sono quelli pubblicati, non corretti a mano):

- Casa: Portofino 10.203 €/m², Cortina 8.590, Capri 7.390; il minimo è Valmozzola, 182 €/m².
- Disoccupazione: Longobardi (CS) 43%, stima ISTAT su un comune di 3.000 abitanti.
- Redditi bassi: Cavargna 71%, Val Rezzo, Gurro. Sono comuni di frontalieri, non i più poveri.

## 3. Cose da guardare nell'interfaccia

Controllo fatto il 27/11 (giro automatico del testo di tutti i consiglieri + browser, desktop e telefono):

- [x] **Residui americani.** Trovati e tolti: «banda larga» e «reddito mediano delle famiglie» nel consigliere
      Conoscenza (ora: laureati per comune, colore = età mediana); «fede» e la sezione «Disastri» vuota in Cultura;
      fonti americane (`acs_1yr`, `bea_gdp`, `nlcd`…) nei riquadri «Fonti» di sei consiglieri, che ora citano le fonti
      ISTAT/MEF/OMI/Eurostat giuste; nella vista città le schede «Cittadini» (vuota) e «Distretti» (senza dati): ora
      la prima scheda è «Abitanti» e «Distretti» non compare. Nessuna «contea», «metro» o dollaro rimasto nel testo visibile.
- [x] **Rese.** Cibo, Produzione, Oro, Scienza e Cultura reggono, perché ognuna dice nel rapporto cosa conta. Due
      punti deboli da sapere: «Cultura» è piccola (273 mila addetti: arte, spettacolo e personale pubblico del settore,
      senza turismo né patrimonio) e «Oro» è valore aggiunto, non PIL. Proposta: lasciarle così.
- [x] **Consiglieri.** Tutti e nove hanno contenuto e fonti. Il consigliere Difesa resta nascosto (dati militari
      omessi). L'unico rimando a un dato mancante è una nota esplicita in Economia (valore aggiunto per settore delle
      città non usato).
- [x] **Telefono.** Apertura, lente valore delle case, banner di Roma → vista città a schermo: funzionano.
- [x] **Almanacco.** Tutte le 26 fonti hanno pagina, licenza e, per ogni file, URL e data di download.
- [x] **Crediti a Karpathy.** Nell'aiuto (`?`) e nell'Almanacco: «port italiano di usaciv di Andrej Karpathy
      (licenza MIT)», con link. Lì il progetto è firmato «Venture Bottega»: con il copyright a nome di Marco Rossi,
      ora dicono «un progetto di Marco Rossi (Venture Bottega)», coerente con il copyright.

## 4. Dopo l'ok (serve il via esplicito di Marco)

1. Repo pubblico su GitHub.
2. Deploy su Vercel e sottodominio italiaciv.marcoreds.com.
3. Richiesta di inserimento nell'elenco EarthCiv.
4. Post LinkedIn di Reds e della pagina Venture Bottega, risposta nel thread di Karpathy. Le bozze stanno fuori dal
   repo pubblico, in `Mio VENTURE BOTTEGA/03_Marketing/LinkedIn/01_Posts_Marco/2026-11/LinkedInMarco_LancioItaliaciv_v1.md`.
