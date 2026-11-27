// Suggerimenti al passaggio del mouse per i livelli grafici della mappa (stringhe HTML; ogni dato è escapato). Ognuno
// dice da dove viene il numero e l'avvertenza che conta (la fonte e l'anno dei porti e degli aeroporti stanno in
// infrastructure.json, campo vintage; i siti curati sono una scelta editoriale).
import { esc, compact, int, pct, fx } from "../../format.js";
import { FORT_KINDS, fortKind, WONDER_KINDS } from "../../render/art/sites.js";
import { MODE_STYLE } from "../../render/art/improvements.js";

const muted = (s) => `<span class="muted">${s}</span>`;
const num = (n, d = 1) => (n == null || !Number.isFinite(n) ? "–" : compact(n));
const sign = (x) => (x > 0 ? "+" : x < 0 ? "−" : "±");

// Importi in euro, per esteso: "1,2 mld di euro".
function eur(n) {
  if (n == null || !Number.isFinite(n)) return "–";
  const a = Math.abs(n);
  if (a >= 1e9) return `${fx(n / 1e9, a >= 1e10 ? 1 : 2)} mld di euro`;
  if (a >= 1e6) return `${fx(n / 1e6, 1)} mln di euro`;
  return `${int(n)} €`;
}

// Tonnellate metriche, abbreviate: "53,5 mln t".
const tons = (n) => (n == null || !Number.isFinite(n) ? "–" : `${compact(n)} t`);
const PORT_TYPE = { coastal: "Porto marittimo", great_lakes: "Porto lacustre", inland: "Porto fluviale" };

export const tips = {
  port(p, m) {
    const yr = p.year ?? "";
    const lines = [
      `<b>${esc(p.name)}</b> ${muted(esc([PORT_TYPE[p.type] || "Porto", p.state].filter(Boolean).join(", ")))}`,
    ];
    if (p.tons != null) lines.push(`#${esc(p.rank)} per merci · <b>${tons(p.tons)}</b> (${esc(yr)})`);
    if (p.loaded_t != null || p.unloaded_t != null) {
      lines.push(`Caricate ${tons(p.loaded_t)} · scaricate ${tons(p.unloaded_t)}`);
    }
    if (p.passengers != null) lines.push(`<b>${num(p.passengers)}</b> passeggeri (imbarcati e sbarcati${p.tons == null ? `, ${esc(yr)}` : ""})`);
    lines.push(muted(`${esc(m.data.infrastructure?.vintage?.ports || "ISTAT, trasporto marittimo")}. Posto al centro della località, non sulla banchina.`));
    return lines.join("<br>");
  },
  airport(a, m) {
    const lines = [`<b>${esc(a.id)} · ${esc(a.name)}</b> ${muted(esc([a.city, a.state].filter(Boolean).join(", ")))}`];
    if (a.hub) lines.push(esc(a.hub)); // l'Italia non ha una classificazione hub: di norma è null e non si mostra nulla
    if (a.enplanements != null) {
      let ch = "";
      if (a.enplanements_prev > 0) {
        const r = a.enplanements / a.enplanements_prev - 1;
        ch = ` (${sign(r)}${fx(Math.abs(r * 100), 1)}% sul ${a.year - 1})`;
      }
      lines.push(`<b>${num(a.enplanements)}</b> passeggeri nel ${esc(a.year)}${ch}`);
    }
    if (a.cargo_t != null) lines.push(`Merci e posta: ${tons(a.cargo_t)}`);
    lines.push(muted(`${esc(m.data.infrastructure?.vintage?.airports || "ISTAT, trasporto aereo")}. Passeggeri = arrivi più partenze.`));
    return lines.join("<br>");
  },
  fort(f, m) {
    const comp = m.data.military?.components?.find((c) => c.id === f.component);
    const name = comp?.name || FORT_KINDS[fortKind(f.component)]?.name || "Sito della difesa";
    const tier = { major: "Installazione maggiore", base: "Base", site: "Sito" }[f.tier] || "";
    const status = { act: "", semi: " · semiattiva", care: " · in custodia" }[f.status] ?? "";
    const lines = [
      `<b>${esc(f.name)}</b> ${muted(esc(f.state || ""))}`,
      `${esc(name)}${f.joint ? " · base interforze" : ""} · ${esc(tier)}${esc(status)}`,
    ];
    if (f.area_km2 != null) lines.push(`Perimetro ${int(f.area_km2)} km²`);
    lines.push(muted("Dimensione in base all'area: non si pubblica il personale per base."));
    return lines.join("<br>");
  },
  range(r, m) {
    const comp = m.data.military?.components?.find((c) => c.id === r.component);
    return [
      `<b>${esc(r.name)}</b> ${muted(esc(r.state || ""))}`,
      `Area militare · ${esc(comp?.name || "")} · ${int(r.area_km2)} km²`,
      muted("Una delle aree militari più grandi, disegnata sugli esagoni che copre."),
    ].join("<br>");
  },
  wonder(x, m) {
    const k = WONDER_KINDS[x.kind]?.name || "Meraviglia";
    const rule = m.data.wonders?.rules?.find((r) => r.id === x.rule);
    const mt = x.metrics || {};
    const lines = [`<b>${esc(x.name)}</b> ${muted(esc([x.state].filter(Boolean).join("")))}`];
    if (x.kind === "university") {
      lines.push(`${esc(k)} · #${esc(x.rank)} per spesa in ricerca`);
      if (mt.rd_usd != null) lines.push(`Ricerca e sviluppo ${eur(mt.rd_usd)} (${esc(mt.year)})${mt.federal_usd != null ? `, ${pct(mt.federal_usd / mt.rd_usd, 0)} pubblico` : ""}`);
      if (mt.enrollment != null) lines.push(`${int(mt.enrollment)} iscritti (${esc(mt.enrollment_year)})`);
    } else if (x.curated) {
      lines.push(`${esc(k)} · scelto a mano (curato, non classificato dai dati)`);
      if (mt.visits != null) lines.push(`${num(mt.visits)} visite (${esc(mt.year)})`);
      if (mt.designated) lines.push(`Riconosciuto dal ${esc(mt.designated)}`);
    } else {
      lines.push(`${esc(k)} · #${esc(x.rank)} per visite${mt.unit_type ? ` tra: ${esc(mt.unit_type)}` : ""}`);
      if (mt.visits != null) lines.push(`<b>${num(mt.visits)}</b> visite (${esc(mt.year)})${mt.visits_of ? ` ${muted(`(${esc(mt.visits_of)})`)}` : ""}`);
      if (mt.area_km2 != null) lines.push(`${int(mt.area_km2)} km²`);
    }
    if (rule?.text) lines.push(muted(esc(rule.text)));
    return lines.join("<br>");
  },
  route(rt, m) {
    const r = rt.route;
    const t = m.data.trade || {};
    const a = rt.a?.short || rt.a?.name || r.a, b = rt.b?.short || rt.b?.name || r.b;
    const modes = Object.entries(r.modes || {}).filter(([, v]) => v >= 0.05).sort((p, q) => q[1] - p[1])
      .map(([k, v]) => `${esc(MODE_STYLE[k]?.label || k)} ${Math.round(v * 100)}%`).join(" · ");
    const com = t.commodities?.[r.top_commodity];
    const lines = [
      `<b>${esc(a)} ⇄ ${esc(b)}</b> ${muted(`rotta commerciale #${esc(r.rank)}`)}`,
      `<b>${eur(r.value_musd * 1e6)}</b> di merci all'anno, ${tons(r.tons_k * 1e3)} (stima ${esc(t.year ?? "")})`,
    ];
    if (modes) lines.push(modes);
    if (com) lines.push(`Merce principale: ${esc(com)}`);
    lines.push(muted("Somma dei due sensi. Disegnata come un arco tra le città maggiori: indica dove la merce parte e arriva, non il percorso."));
    return lines.join("<br>");
  },
};
