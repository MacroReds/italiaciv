# Quickstart: verificare la lente Innovazione

Prerequisiti: file grezzi già in `data/raw` (gli elenchi del Registro si scaricano a mano) e rete per CORDIS, circa
94 MB.

```bash
uv run python -m pipeline fetch cordis_horizon
```

```bash
uv run python -m pipeline process cordis_horizon
```

```bash
uv run python -m pipeline build
```

```bash
uv run python -m unittest discover -s tests
```

```bash
uv run python -m pipeline check
```

```bash
uv run python tests/verifica_comuni.py
```

`verifica_comuni.py` ricalcola i cinque comuni dai file grezzi, senza usare i moduli di `build/`, e li confronta con
`web/data`. Esce con 1 se un numero non torna.

## Valori attesi (ricerca del 29/12/2026)

| Comune | Alta tecnologia | Fondi Horizon, € | € per abitante | Tasso mostrato |
|---|---:|---:|---:|---|
| Roma | 10,18% | 2.518.410.763 | 916,69 | comune |
| Milano | 10,60% | 1.547.913.807 | 1.133,42 | comune |
| Latina | 9,96% | 2.327.552 | 18,21 | comune |
| Fiumefreddo Bruzio | 1,83 addetti su 400,82 | 0 | – | provincia di Cosenza (3,39%) |
| Ruffrè-Mendola | 0 addetti su 80,51 | 0 | – | provincia di Trento (3,92%) |

## Prove nel browser, a 375 px

1. Lenti → Innovazione: la mappa si colora con l'alta tecnologia; limite leggibile senza toccare nulla, in tre righe.
2. Cambiare misura nella legenda: colore, testo e indirizzo cambiano insieme.
3. Aprire `#lens=startups`: compare la misura del Registro.
4. Cercare i cinque comuni: tre misure, conteggi, provenienza del tasso, confronto con provincia, regione e Italia.
5. Consigliere Innovazione: tre colonne, ordinabili una alla volta, nessuna colonna che le somma.
6. Una lente diversa, per esempio Redditi bassi: identica a prima.
