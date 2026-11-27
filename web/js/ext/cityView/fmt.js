// Formati numerici della City View: gli helper compatti di format.js con una correzione di passaggio all'unità
// successiva, così un valore che arrotonda in alto si legge "1,0 mln" e non "1000k" (per esempio 999.600 abitanti).
// format.js è condiviso con il resto dell'app; questo involucro lascia invariato l'output di tutti gli altri valori.
import { compact as baseCompact, popShort as basePopShort } from "../../format.js";

const UNITS = [[1e9, "\u00a0mld"], [1e6, "\u00a0mln"], [1e3, "k"]];

/** Porta n all'unità successiva quando la forma compatta stamperebbe 1000 di quella attuale. */
function rollover(n, fmt) {
  if (n == null || Number.isNaN(n)) return fmt(n);
  const s = fmt(n);
  const m = /^[−-]?1000(?:,0+)?(k|\u00a0mln|\u00a0mld)$/.exec(s);
  if (!m) return s;
  const i = UNITS.findIndex(([, u]) => u === m[1]);
  return fmt(Math.sign(n) * UNITS[i - 1][0]);
}

export const compact = (n) => rollover(n, baseCompact);
export const money = (n) => (n == null ? "–" : compact(n) + "\u00a0€");
export const yieldValue = (y, v) => (y.unit === "usd" || y.unit === "eur" ? money(v) : compact(v));
export const popShort = (n) => rollover(n, basePopShort);
