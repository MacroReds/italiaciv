// Formati numerici italiani: separatore delle migliaia ".", decimali ",", euro dopo il numero ("12.345 €").
// Si formatta a mano (non con Intl "it-IT") perché ICU non raggruppa i numeri a 4 cifre ("1234").
const NBSP = " ";

// Gruppo le migliaia con "." su una stringa numerica già arrotondata ("1234567.8" -> "1.234.567,8").
export function groupIt(str) {
  const neg = str.startsWith("-");
  const [i, d] = (neg ? str.slice(1) : str).split(".");
  const g = i.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  return (neg ? "−" : "") + g + (d ? "," + d : "");
}
// Numero con `d` decimali, virgola decimale e punto delle migliaia (3,5 · 1.925).
export const fx = (n, d = 1) => groupIt(Number(n).toFixed(d));
// Numero con `d` decimali e punto delle migliaia.
export const num = (n, d = 0) => (n == null || Number.isNaN(n) ? "–" : groupIt(Number(n).toFixed(d)));

export function compact(n) {
  if (n == null || Number.isNaN(n)) return "–";
  const a = Math.abs(n);
  const trim = (s) => s.replace(/\.0$/, "");
  if (a >= 1e9) return fx(n / 1e9, a >= 1e11 ? 0 : 1) + NBSP + "mld";
  if (a >= 1e6) return fx(n / 1e6, a >= 1e8 ? 0 : 1) + NBSP + "mln";
  if (a >= 1e3) return trim((n / 1e3).toFixed(a >= 1e5 ? 0 : 1)).replace(".", ",").replace(/^-/, "−") + "k";
  return String(Math.round(n));
}

export const money = (n) => (n == null ? "–" : compact(n) + NBSP + "€");
// Euro interi con migliaia: "12.345 €". (Il nome "dollars" resta perché altri moduli lo importano.)
export const euros = (n) => (n == null ? "–" : groupIt(String(Math.round(n))) + NBSP + "€");
export const dollars = euros;
// Quotazioni OMI: valore di compravendita in €/m² ("2.601 €/m²") e canone in €/m² al mese ("10,6 €/m²", l'etichetta dice "al mese").
export const eurM2 = (n) => (n == null ? "–" : groupIt(String(Math.round(n))) + NBSP + "€/m²");
export const eurM2Month = (n) => (n == null ? "–" : fx(n, 1) + NBSP + "€/m²");
export const int = (n) => (n == null ? "–" : groupIt(String(Math.round(n))));
export const pct = (x, d = 1) => (x == null ? "–" : fx(x * 100, d) + "%");

export function yieldValue(y, v) {
  return y.unit === "usd" || y.unit === "eur" ? money(v) : compact(v);
}

export function popShort(n) {
  if (n >= 1e7) return Math.round(n / 1e6) + " mln";
  if (n >= 1e6) return fx(n / 1e6, 1) + " mln";
  return Math.round(n / 1e3) + "k";
}

export const esc = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
