// Formati numerici del kit dei consiglieri, costruito su web/js/format.js.
// I formati seguono lenses.json / counties.json: int | usd (= euro) | pct (frazione 0..1) | float | minutes | years | km2 | text,
// più alcuni nostri: money (euro compatti), signed (% con segno), lq (×1,23), mw, count, ratio (×4,2).
import { compact, euros as dollars, eurM2, eurM2Month, int, money, pct, fx } from "../../../format.js";
import { fin } from "./util.js";

export { compact, dollars, eurM2, eurM2Month, int, money, pct };

export const signedPct = (g, d = 1) => (fin(g) ? `${g >= 0 ? "+" : "−"}${fx(Math.abs(g * 100), d)}%` : "–");

// Conteggi a tre cifre significative (1,12 mln e 1,11 mln invece di 1,1 mln due volte).
export function count3(n) {
  if (!fin(n)) return "–";
  const a = Math.abs(n);
  const sig = (d, unit) => fx(n / d, a / d >= 100 ? 0 : a / d >= 10 ? 1 : 2) + unit;
  if (a >= 1e9) return sig(1e9, "\u00a0mld");
  if (a >= 1e6) return sig(1e6, "\u00a0mln");
  if (a >= 1e4) return sig(1e3, "k");
  return int(n);
}

export const mw = (v) => (fin(v) ? (Math.abs(v) >= 10000 ? `${fx(v / 1000, v >= 1e5 ? 0 : 1)} GW` : `${int(v)} MW`) : "–");

/** Testo completo per un valore in un dato formato (tabelle, suggerimenti). */
export function fmtValue(format, v, unit) {
  if (format === "text") return v == null || v === "" ? "–" : String(v);
  if (!fin(v)) return "–";
  switch (format) {
    case "int": case "count": return Math.abs(v) >= 1e6 ? count3(v) : int(v);
    case "usd": return Math.abs(v) >= 1e6 ? money(v) : dollars(v);
    case "money": return money(v);
    case "eur_m2": return eurM2(v);
    case "eur_m2_month": return eurM2Month(v);
    case "pct": return pct(v);
    case "signed": return signedPct(v);
    case "lq": return `×${fx(v, 2)}`;
    case "ratio": return `×${fx(v, 1)}`;
    case "minutes": return `${fx(v, 1)} min`;
    case "years": return `${fx(v, 1)} anni`;
    case "km2": return `${int(v)} km²`;
    case "mw": return mw(v);
    case "float": return Math.abs(v) >= 100 ? int(v) : Math.abs(v) >= 10 ? fx(v, 1) : fx(v, 2);
    default:
      if (unit === "MW") return mw(v);
      return Math.abs(v) >= 1e4 ? count3(v) : Math.abs(v) >= 100 ? int(v) : fx(v, 2);
  }
}

/** Testo compatto per una cella di tabella, perché i numeri entrino nelle colonne strette: 121k €, 9,4 mln, +2,1%, 12,3%, 4.210 km². */
export function fmtCell(format, v, unit) {
  if (format === "text") return v == null || v === "" ? "–" : String(v);
  if (!fin(v)) return "–";
  const a = Math.abs(v);
  switch (format) {
    case "int": case "count": return a >= 1e4 ? count3(v) : int(v);
    case "usd": return a >= 1e4 ? `${count3(v)}\u00a0€` : dollars(v);
    case "money": return money(v);
    case "eur_m2": return `${int(v)}\u00a0€/m²`;
    case "eur_m2_month": return `${fx(v, 1)}\u00a0€/m²`;
    case "km2": return a >= 1e5 ? `${count3(v)} km²` : `${int(v)} km²`;
    case "float": return a >= 1e4 ? count3(v) : fmtValue(format, v, unit);
    default: return fmtValue(format, v, unit);
  }
}

/** Testo breve per le tacche degli assi e le etichette. */
export function fmtShort(format, v) {
  if (!fin(v)) return "–";
  switch (format) {
    case "usd": case "money": return money(v);
    case "pct": return `${String(+(v * 100).toFixed(Math.abs(v) < 0.1 && v !== 0 ? 1 : 0)).replace(".", ",")}%`;
    case "signed": return `${v > 0 ? "+" : v < 0 ? "−" : ""}${String(+Math.abs(v * 100).toFixed(1)).replace(".", ",")}%`;
    case "lq": case "ratio": return `×${String(+v.toFixed(1)).replace(".", ",")}`;
    case "mw": return mw(v);
    case "minutes": case "years": return String(+v.toFixed(0));
    default: return Math.abs(v) >= 1000 ? compact(v) : String(+v.toPrecision(3)).replace(".", ",");
  }
}

/** Legge "1,5 mln", "250k", "12%", "80k €", "-3%", "1.250" in un numero nelle unità del campo (pct → frazione). */
export function parseNum(text, format) {
  if (text == null) return null;
  let s = String(text).trim().toLowerCase().replace(/[€\s ]/g, "").replace(/^−/, "-");
  if (!s) return null;
  let isPct = false;
  if (s.endsWith("%")) { isPct = true; s = s.slice(0, -1); }
  // Notazione italiana: "." separa le migliaia, "," i decimali (si accetta anche il punto decimale se non ci sono virgole).
  if (s.includes(",")) s = s.replace(/\./g, "").replace(",", ".");
  else if (/^-?\d{1,3}(\.\d{3})+(?!\d)/.test(s)) s = s.replace(/\./g, "");
  const m = /^(-?\d*\.?\d+)(k|mln|mld|bln|m|b|t)?$/.exec(s);
  if (!m) return null;
  let v = parseFloat(m[1]) * ({ "": 1, k: 1e3, mln: 1e6, m: 1e6, mld: 1e9, b: 1e9, bln: 1e12, t: 1e12 })[m[2] || ""];
  if ((format === "pct" || format === "signed") && (isPct || Math.abs(v) > 1)) v /= 100;
  return v;
}
