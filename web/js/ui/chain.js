// La catena dell'innovazione: misure affiancate, mai sommate (specs/001-lente-innovazione). Una funzione sola disegna le
// righe nella scheda del comune, in quelle di provincia e regione e nella vista città.
import { esc, euros, fx, int, money, pct } from "../format.js";
import { icon } from "./icon.js";

const n1 = (x) => (x > 0 && x < 10 ? fx(x, 1) : int(x)); // gli addetti ASIA sono medie annue: 1,8 non è 2
const eur = (x) => (x > 0 && x < 10 ? `${fx(x, 2)}\u00a0€` : euros(x)); // pochi euro a testa non sono zero
const plural = (n, one, many) => `${int(n)} ${n === 1 ? one : many}`;

// get(o): {rate, count} da una riga di counties.json (comune) o da un oggetto di cities/states/nation.json (area).
const MEASURES = {
  hightech: {
    icon: null, emoji: "🔬", label: "Addetti ad alta tecnologia", fmt: (v) => pct(v),
    get: (o) => ({ rate: o.hightech, count: o.asia_n == null ? null : `${n1(o.hightech_n)} addetti su ${int(o.asia_n)}` }),
  },
  startups: {
    icon: "l-startups", emoji: "🚀", label: "Imprese innovative", fmt: (v) => fx(v, 1), unit: "ogni 10.000 abitanti",
    get: (o, comune) => ({
      rate: comune ? o.innov : o.innov_per10k,
      count: `${plural(comune ? o.startups_n : o.startups, "startup", "startup")} e ${int(comune ? o.pmi_n : o.pmi)} PMI`,
    }),
  },
  horizon: {
    icon: null, emoji: "🇪🇺", label: "Fondi europei per la ricerca", fmt: eur, unit: "per abitante",
    get: (o) => ({
      rate: o.horizon_pc,
      count: o.horizon_n == null ? null : `${money(o.horizon_eur)} in ${plural(o.horizon_n, "partecipazione", "partecipazioni")}`,
    }),
  },
};

/** Il dettaglio dei fondi (horizon_split: programma → tipo di soggetto → [partecipazioni, euro]) sommato nei due versi. */
export function horizonSplit(split) {
  const add = (cells) => cells.reduce((a, c) => ({ n: a.n + c[0], eur: a.eur + c[1] }), { n: 0, eur: 0 });
  const kind = (...ks) => add(Object.values(split).flatMap((p) => ks.map((k) => p[k])));
  return {
    kinds: [
      { label: "Università, ricerca, enti pubblici", ...kind("public") },
      { label: "Imprese", ...kind("company", "sme"), sme: kind("sme") },
      { label: "Altri (fondazioni, associazioni)", ...kind("other") },
    ],
    programmes: [["h2020", "Horizon 2020"], ["he", "Horizon Europe"]].map(([k, label]) => ({ label, ...add(Object.values(split[k])) })),
  };
}
export function splitHtml(split) {
  if (!split) return "";
  const { kinds, programmes } = horizonSplit(split);
  const li = (r) => `<li><span>${esc(r.label)}${` <small>${int(r.n)} part.${r.sme?.eur ? ` · PMI ${money(r.sme.eur)}` : ""}</small>`}</span><b>${money(r.eur)}</b></li>`;
  const list = (rows) => `<ul>${rows.filter((r) => r.n || r.eur).map(li).join("")}</ul>`;
  return kinds.some((r) => r.n || r.eur) ? `<div class="ch-split">${list(kinds)}${list(programmes)}</div>` : "";
}

/** Le righe della catena come dati (le controllano gli invarianti): una per misura pubblicata, nell'ordine di nation.chain. */
export function chainRows({ own, comune = false, prov = null, reg = null, nation }) {
  const chain = nation?.chain;
  if (!chain || !own) return [];
  const small = comune && !(own.population >= chain.rate_min_pop);
  const rate = (o, k) => (o ? MEASURES[k].get(o).rate ?? null : null);
  return chain.measures.filter((m) => MEASURES[m.lens]).map((m) => {
    const k = m.lens, mine = MEASURES[k].get(own, comune);
    return {
      lens: k, cite: m.cite, count: mine.count,
      rate: small ? rate(prov, k) : mine.rate ?? null,
      from: small ? "provincia" : comune ? "comune" : "area",
      // sotto soglia il tasso è già quello della provincia: non si ripete nel confronto
      cmp: [!small && prov && ["Provincia", rate(prov, k)], reg && ["Regione", rate(reg, k)], ["Italia", rate(nation.nation, k)]]
        .filter((x) => x && x[1] != null),
    };
  });
}

/**
 * opts: {own, comune, prov (provincia o null), reg (regione o null), nation (nation.json), provName}
 * Ritorna l'HTML delle righe, "" se i dati della catena non ci sono.
 */
export function chainHtml(opts) {
  const rows = chainRows(opts);
  if (!rows.length) return "";
  const small = rows[0].from === "provincia";
  const min = opts.nation.chain.rate_min_pop;
  const row = (r) => {
    const m = MEASURES[r.lens];
    const v = r.rate == null ? "–" : m.fmt(r.rate);
    return `<div class="ch-row" data-measure="${r.lens}">
      <div class="ch-top"><span class="ch-name">${icon(m.icon, m.emoji, { size: 14 })}${esc(m.label)}</span>
        <span class="ch-val"><b>${v}</b>${m.unit ? `<small>${esc(m.unit)}</small>` : ""}</span></div>
      <div class="ch-count">${esc(r.count ?? "–")}${small ? ` nel comune <span class="ch-from">tasso della provincia</span>` : ""}</div>
      ${r.lens === "horizon" ? `<div data-horizon-split>${splitHtml(opts.own.horizon_split)}</div>` : ""}
      <div class="ch-cmp">${r.cmp.map(([l, x]) => `<span>${l} <b>${m.fmt(x)}</b></span>`).join("")}</div>
      <div class="ch-src">${esc(r.cite)}</div></div>`;
  };
  return `${small ? `<p class="muted">Sotto i ${int(min)} abitanti il tasso è quello della provincia${opts.provName ? ` (${esc(opts.provName)})` : ""}:
    con numeri così piccoli basterebbe un'impresa a cambiarlo. I conteggi sono del comune.</p>` : ""}
    <div class="ch-rows">${rows.map(row).join("")}</div>`;
}
