// La schermata della città: una scheda ancorata (a tendina dal basso sui telefoni) con l'intestazione (e il tipo di città),
// Cittadini (righe di figure da citizens.json), Distretti (districts.json + military.json), Economia, Lavoro,
// Risorse e Confronto. Stringhe HTML semplici + grafici SVG inline; render(el, model, handlers) riempie `el`. I file
// dei cittadini e dei distretti si caricano su richiesta (h.loadData) e riempiono le loro sezioni quando arrivano.
import { euros as dollars, eurM2, eurM2Month, esc, fx, int, pct } from "../../format.js";
import { compact, money, popShort, yieldValue } from "./fmt.js";
import { icon, glyph } from "../../ui/icon.js";
import { css } from "../../color.js";
import { isCapital } from "../../world.js";
import { sparkline, meter, bar } from "./charts.js";
import { popSeries, rankCount, resourceValue, LAND } from "./model.js";
import { citizensHtml, mountCitizens } from "./citizens.js";
import { badgeHtml, cityDistricts, districtsHtml } from "./districts.js";
import { jobsTotal } from "../../jobs.js";

// Optional data this map does not have (italiaciv: citizens, districts…): set by render() from h.omitted.
let OMIT = new Set();
const TABS = [
  ["citizens", "Abitanti", "pop"],
  ["districts", "Distretti", "l-developed"],
  ["economy", "Economia", "y-gold"],
  ["workforce", "Lavoro", "y-production"],
  ["resources", "Risorse", "resources"],
  ["compare", "Confronto", "layers"],
];

const signed = (g, d = 1) => (g == null ? "–" : `${g >= 0 ? "+" : "−"}${fx(Math.abs(g * 100), d)}%`);
const rankCache = new WeakMap();
function countOf(cities, key) {
  let m = rankCache.get(cities);
  if (!m) rankCache.set(cities, (m = new Map()));
  if (!m.has(key)) m.set(key, rankCount(cities, key));
  return m.get(key);
}

function rankBadge(rank, of, label, tip) {
  if (rank == null) return "";
  const tier = rank <= 10 ? "gold" : rank <= 50 ? "silver" : "bronze";
  return `<div class="cv-rank ${tier}" title="${esc(tip || `${label}: #${rank} di ${of} province e città metropolitane (1 = la più alta)`)}">
    <span class="cv-medal">#${rank}</span><span class="cv-rank-l">${esc(label)}</span></div>`;
}

function lqBadge(lq) {
  if (lq == null) return "";
  const tip = `Quoziente di localizzazione: questa quota è ${fx(lq, 2)} volte quella italiana`;
  const cls = lq >= 1.25 ? "hi" : lq <= 0.75 ? "lo" : "mid";
  return `<span class="cv-lq ${cls}" title="${esc(tip)}">×${fx(lq, 1)}</span>`;
}

function medallion(id, fallback, bg, size = 18) {
  return `<span class="cv-med" style="--bg:${esc(bg)}">${icon(id, fallback, { size })}</span>`;
}

// --- header --------------------------------------------------------------------------------------------------------
function header(m) {
  const c = m.city, n = m.nation.nation;
  const cities = m.cityList;
  const col = css(m.stateRGB);
  const chips = m.states.map((s) => (s.index >= 0
    ? `<button class="chip" data-state="${s.index}" title="Apri ${esc(s.name)}">${esc(s.abbr)}</button>`
    : `<span class="chip">${esc(s.abbr)}</span>`)).join("");
  const g = Number.isFinite(c.growth) ? c.growth : null;
  const yrs = Array.isArray(c.growth_years) ? c.growth_years : null;
  const growth = g == null ? "" : `<span class="cv-growth ${g >= 0 ? "good" : "bad"}" title="Variazione dei residenti ${yrs ? `${yrs[0]}–${yrs[1]}` : ""}, ISTAT. Italia: ${signed(n.growth)}">${g >= 0 ? "▲" : "▼"} ${fx(Math.abs(g * 100), 1)}%${yrs ? ` <small>dal ${yrs[0]}</small>` : ""}</span>`;
  const perCap = c.gdp != null && c.population ? c.gdp / c.population : null;
  const r = c.ranks || {};
  const N = (k) => countOf(cities, k);
  return `
  <div class="sheet-grip cv-grip" aria-hidden="true"></div>
  <header class="cv-head" style="--sc:${col}">
    <div class="cv-ribbon" aria-hidden="true"></div>
    <button class="icon-btn cv-close" data-close aria-label="Chiudi la vista città (Esc)" title="Torna alla mappa (Esc)">${icon("close", "✕", { size: 13 })}</button>
    <div class="cv-kind">Vista città · ${esc(c.kind || (c.metro === false ? "Provincia" : "Città metropolitana"))}</div>
    <div class="cv-title">
      <div class="cv-crest" aria-hidden="true"><span>${esc(popShort(c.population))}</span></div>
      <div class="cv-tt">
        <h2 class="cv-name" tabindex="-1">${isCapital(c) ? `<span class="cv-cap" title="Capitale d'Italia">★</span> ` : ""}${esc(c.name)}</h2>
        <div class="cv-full">${esc(c.full || "")}</div>
        <div class="cv-typeslot" data-ctype></div>
        ${chips ? `<div class="chips">${chips}</div>` : ""}
      </div>
    </div>
    <div class="cv-headline">
      <div class="cv-big"><span class="lbl">${icon("pop", "👥", { size: 13 })} Abitanti</span><b>${int(c.population)}</b>${growth}</div>
      <div class="cv-big"><span class="lbl">${icon("y-gold", "💰", { size: 13 })} Valore aggiunto${c.gdp_year ? ` ${c.gdp_year}` : ""}</span><b>${money(c.gdp)}</b>${
        perCap != null ? `<span class="cv-sub">${money(perCap)} a persona</span>` : ""}</div>
    </div>
    <div class="cv-ranks" aria-label="Posizioni tra ${cities.length} province e città metropolitane">
      ${rankBadge(r.population, N("population"), "Abitanti")}
      ${rankBadge(r.gdp, N("gdp"), "Val. aggiunto")}
      ${rankBadge(r.gdp_per_capita, N("gdp_per_capita"), "Val. agg. / abitante")}
      ${rankBadge(r.growth, N("growth"), "Crescita", r.growth != null ? `Crescita: #${r.growth} di ${N("growth")} (1 = la più rapida)` : "")}
    </div>
  </header>
  <nav class="cv-tabs" aria-label="Sezioni della vista città">
    ${TABS.filter(([id]) => !(id === "districts" && OMIT.has("districts"))).map(([id, label, ic]) => `<button type="button" data-tab="${id}">${icon(ic, "•", { size: 14 })}<span>${label}</span></button>`).join("")}
  </nav>`;
}

// --- citizens ------------------------------------------------------------------------------------------------------
function citizens(m) {
  const c = m.city, n = m.nation.nation;
  const series = popSeries(c);
  const ch = series.length >= 2 ? series.at(-1).value / series[0].value - 1 : null;
  // sub: la riga piccola accanto al valore; di norma il valore italiano, omesso se manca.
  const row = (ic, fb, label, v, us, fmt, better, max, sub = us != null ? `Italia ${fmt(us)}` : "", tick = us) => `
    <div class="cv-stat">
      <div class="cv-stat-top"><span class="sl">${icon(ic, fb, { size: 14 })}${esc(label)}</span>
        <span class="sv"><b>${v == null ? "–" : fmt(v)}</b>${sub ? `<small>${sub}</small>` : ""}</span></div>
      ${meter(v, tick, max ?? Math.max(v || 0, us || 0) * 1.35, better)}
    </div>`;
  // Occupati: non c'è un valore nazionale da affiancare a un conteggio, quindi la quota dei residenti (e quella italiana).
  const empShare = c.employed != null && c.population > 0 ? c.employed / c.population : null;
  const usEmpShare = n.employed != null && n.population > 0 ? n.employed / n.population : null;
  const empSub = empShare == null ? ""
    : `${pct(empShare)} dei residenti${usEmpShare != null ? ` · Italia ${pct(usEmpShare)}` : ""}`;
  const multi = m.tiles.length > 1;
  const tilesNote = multi
    ? `Sulla mappa ogni esagono della città mostra i <b>residenti stimati</b> (densità dei comuni × area dell'esagono) e l'<b>uso
       del suolo principale</b> (quota della terra dell'esagono)${m.residentsSum > 0
        ? `. Insieme i ${m.tiles.length} esagoni contengono circa ${compact(m.residentsSum)} persone secondo questa stima` : ""}.`
    : `Questa città sta dentro un solo esagono (circa ${compact(m.hexArea)} km²), mostrato con la sua città.`;
  return `
  <section class="cv-sec" id="cv-citizens" data-sec="citizens" aria-labelledby="cv-h-citizens">
    <h3 id="cv-h-citizens">${icon("pop", "👥", { size: 15 })}Abitanti</h3>
    ${OMIT.has("citizens") ? "" : `<div class="cv-citizens" data-citizens>${citizensHtml(m, undefined)}</div>`}
    <h4 class="cv-h4">Abitanti</h4>
    <div class="cv-card">
      <div class="cv-card-h"><span>Abitanti ${series.length ? `${series[0].year}–${series.at(-1).year}` : ""}</span>${
        ch != null ? `<span class="${ch >= 0 ? "good" : "bad"}">${signed(ch)}</span>` : ""}</div>
      ${sparkline(series, { fmt: (v) => popShort(v), title: `Abitanti di ${c.name} per anno` })}
      <p class="cv-note">ISTAT, popolazione residente al 1° gennaio, con i confini amministrativi di oggi.</p>
    </div>
    <div class="cv-stats">
      ${row("pop", "👥", "Occupati residenti", c.employed, null, int, null, c.population, empSub, usEmpShare != null ? usEmpShare * c.population : null)}
      ${row("unemployment", "😐", "Disoccupazione (censimento)", c.unemployment, n.unemployment, (x) => pct(x), "low")}
      ${row("l-income", "💵", "Reddito medio per contribuente", c.median_income, n.median_income, dollars, "high")}
      ${row("l-homeownership", "🔑", "Affitto al mese", c.median_rent, n.median_rent, eurM2Month, null)}
      ${row("l-home", "🏠", "Valore delle case", c.home_value, n.home_value, eurM2, null)}
      ${c.rent_burden != null || n.rent_burden != null ? row(null, "⚖️", "Affitto ÷ reddito", c.rent_burden, n.rent_burden, (x) => pct(x), "low") : ""}
    </div>
    <div class="cv-legend-tiles">${tileLegend(m)}<p>${tilesNote}</p></div>
    <h4 class="cv-h4">Comuni <span class="muted">(${(c.counties || []).length})</span></h4>
    <div class="cv-counties" data-counties><p class="muted cv-note">Carico i comuni…</p></div>
  </section>`;
}

function tileLegend(m) {
  const counts = new Map();
  for (const t of m.tiles) if (t.land) counts.set(t.land.key, (counts.get(t.land.key) || 0) + 1);
  return `<div class="cv-tl">${LAND.filter((g) => counts.has(g.key)).map((g) =>
    `<span class="cv-tl-i"><i style="background:${esc(m.landColor(g.key))}"></i>${esc(g.label)} <small>${counts.get(g.key)}</small></span>`).join("")}</div>`;
}

export function countiesTable(m, data) {
  const c = m.city;
  if (!data || !Array.isArray(data.rows)) return `<p class="muted cv-note">Tabella dei comuni non disponibile.</p>`;
  const col = Object.fromEntries(data.columns.map((k, j) => [k, j]));
  const want = new Set(c.counties || []);
  const rows = data.rows.filter((r) => want.has(r[col.geoid])).sort((a, b) => (b[col.population] || 0) - (a[col.population] || 0));
  if (!rows.length) return `<p class="muted cv-note">Nessun comune per questa città.</p>`;
  const maxPop = rows[0][col.population] || 1;
  const show = rows.slice(0, 8);
  const vint = data.vintage ? ` (${esc(data.vintage)})` : "";
  return `<div class="cv-ctable" role="table" aria-label="Comuni">
    <div class="cv-cr cv-cr-h" role="row"><span role="columnheader">Comune</span><span role="columnheader">Abitanti</span><span role="columnheader">/km²</span><span role="columnheader">Reddito</span></div>
    ${show.map((r) => `<div class="cv-cr" role="row">
      <span role="cell" class="cv-cn">${esc(r[col.name])} <small>${esc(r[col.state])}</small>${bar(r[col.population] / maxPop, "var(--sc, #c9a45c)")}</span>
      <span role="cell">${compact(r[col.population])}</span><span role="cell">${r[col.density] != null ? int(r[col.density]) : "–"}</span>
      <span role="cell">${money(r[col.income])}</span></div>`).join("")}
    ${rows.length > show.length ? `<p class="muted cv-note">e altri ${rows.length - show.length}.</p>` : ""}
    <p class="cv-note">Dati comunali ISTAT e MEF${vint}.</p>
  </div>`;
}

// --- districts -----------------------------------------------------------------------------------------------------
function districts(m) {
  if (OMIT.has("districts")) return "";
  return `
  <section class="cv-sec" id="cv-districts" data-sec="districts" aria-labelledby="cv-h-districts">
    <h3 id="cv-h-districts">${icon("l-developed", "🏙", { size: 15 })}Distretti</h3>
    <div data-districts>${districtsHtml(m, undefined, null)}</div>
  </section>`;
}

// --- economy -------------------------------------------------------------------------------------------------------
// Startup innovative (registro_startup): only counts, never the companies; the comuni of the province that have any.
const SECTION_ICON = {
  K: "i-information", N: "i-professional", C: "i-manufacturing", J: "i-information", G: "i-retail", O: "i-admin",
  Q: "i-education", F: "i-construction", A: "i-agriculture", R: "i-health", S: "i-arts", D: "i-utilities",
  I: "i-accommodation", H: "i-transportation", E: "i-utilities", L: "i-finance", M: "i-real_estate", P: "i-public_admin",
  T: "i-other",
};
// What the startups of the province do (ATECO 2025 sections), with the Italian share as the tick on each bar.
function sectorsHtml(c, n, nat) {
  const sec = c.innov_sections || {}, nsec = n.innov_sections || {};
  const tot = c.innov, ntot = n.innov;
  if (!tot || !ntot) return "";
  const rows = Object.entries(sec).map(([k, v]) => ({ k, v, share: v / tot, nat: (nsec[k] || 0) / ntot }));
  const top = rows.slice(0, 4), others = rows.slice(4);
  if (others.length) {
    const v = others.reduce((a, r) => a + r.v, 0);
    top.push({ k: null, v, share: v / tot, nat: others.reduce((a, r) => a + r.nat, 0), label: `Altri ${others.length} settori` });
  }
  const max = Math.max(...top.map((r) => Math.max(r.share, r.nat)));
  const row = (r) => {
    const label = r.label || nat.innov_note?.sections?.[r.k] || r.k;
    return `<div class="cv-ind" title="${esc(label)}: ${int(r.v)} imprese innovative, ${pct(r.share, 0)} di quelle della città (Italia ${pct(r.nat, 0)})">
      <span class="cv-ind-ic" style="--bg:#13a39a">${icon(r.k ? SECTION_ICON[r.k] : "i-other", "•", { size: 13 })}</span>
      <span class="cv-ind-n">${esc(label)}</span>
      <span class="cv-ind-v">${int(r.v)} <small>${pct(r.share, 0)}</small></span>
      ${bar(r.share / max, "#4fd8b4", r.nat / max)}
    </div>`;
  };
  return `<h4 class="cv-h4">Di cosa si occupano <span class="muted">tacca = quota italiana</span></h4>
    <div class="cv-inds">${top.map(row).join("")}</div>`;
}

// The startups' specialisation badge (build/innovation.py, SPECIALTY): startups compared with startups only.
function specialtyHtml(c, nat) {
  const b = c.startup_specialty;
  if (!b) return "";
  const label = nat.innov_note?.sections?.[b.section] || b.section;
  const rule = nat.innov_note?.specialty?.text || "";
  return `<p class="cv-note" title="${esc(rule)}"><span class="cv-ind-ic" style="--bg:#13a39a">${icon(SECTION_ICON[b.section] || "i-other", "•", { size: 13 })}</span>
    <b>Startup specializzate: ${esc(label)}</b> · ${int(b.n)} su ${int(c.startups)}, ${pct(b.share, 0)} contro ${pct(b.nat_share, 0)} in Italia (×${fx(b.lq, 1)})</p>`;
}

function startupsHtml(c, n, nat) {
  if (c.innov == null) return "";
  const per = (x) => (x == null ? "–" : fx(x, 1));
  const list = c.innov_comuni || [];
  const item = ([name, k, r]) => `<span class="cv-st-c">${esc(name)} <b>${int(k)}</b>${r != null ? ` <small>(${per(r)})</small>` : ""}</span>`;
  const shown = list.slice(0, 12).map(item).join(" · ");
  const rest = list.length > 12 ? ` · <span class="muted">altri ${list.length - 12} comuni: ${int(list.slice(12).reduce((a, [, k]) => a + k, 0))}</span>` : "";
  const minPop = nat.innov_note?.rate_min_pop || 10000;
  return `
    <h4 class="cv-h4">Imprese innovative <span class="muted">startup e PMI, sede legale</span></h4>
    <div class="cv-gdp">
      <div><span class="lbl">Startup e PMI innovative</span><b>${int(c.innov)}</b><small>${int(c.startups)} startup · ${int(c.pmi)} PMI</small></div>
      <div><span class="lbl">Ogni 10.000 abitanti</span><b>${per(c.innov_per10k)}</b>${
        n.innov_per10k != null ? `<small class="${c.innov_per10k >= n.innov_per10k ? "good" : "bad"}">Italia ${per(n.innov_per10k)}</small>` : ""}</div>
      <div><span class="lbl">Incubatori certificati</span><b>${int(c.incubators || 0)}</b><small>${n.incubators ? `su ${int(n.incubators)} in Italia` : ""}</small></div>
    </div>
    ${specialtyHtml(c, nat)}
    ${sectorsHtml(c, n, nat)}
    ${list.length ? `<h4 class="cv-h4">Comuni <span class="muted">imprese innovative (ogni 10.000 abitanti, dai ${int(minPop)} in su)</span></h4><p class="cv-note cv-st-list">${shown}${rest}</p>` : `<p class="muted cv-note">Nessuna startup o PMI innovativa con sede in questa provincia.</p>`}
    <p class="cv-note">${esc(nat.innov_note?.vintage || "startup.registroimprese.it")}. ${esc(nat.innov_note?.text || "")}</p>`;
}

function economy(m) {
  const c = m.city, nat = m.nation, n = nat.nation;
  const r = c.ranks || {};
  const cities = m.cityList;
  const perCap = c.gdp != null && c.population ? c.gdp / c.population : null;
  const usPerCap = n.gdp && n.population ? n.gdp / n.population : null;
  const yields = nat.yields.map((y) => {
    const v = c.yields?.[y.key];
    const rk = r[y.key];
    return `<div class="cv-yield" style="--yc:${esc(y.color)}" title="${esc(y.label)}: ${esc(y.description || "")}">
      <div class="ico">${glyph(y, 20)}</div><div class="val">${yieldValue(y, v)}</div>
      <div class="lbl">${esc(y.label)}</div>
      ${rk != null ? `<div class="rk">#${rk} <small>di ${countOf(cities, y.key)}</small></div>` : ""}</div>`;
  }).join("");
  const gi = m.gdpInds;
  const maxShare = gi.length ? Math.max(...gi.map((d) => Math.max(d.share, d.natShare))) : 1;
  const gdpRow = (d) => d.undisclosed
    ? `<div class="cv-ind und" title="Alcuni dati sono riservati per proteggere le singole imprese: ${esc(d.missing.map((k) => nat.industries?.[k] || k).join(", ") || "più settori")}. È il valore aggiunto della città meno ogni settore pubblicato.">
      <span class="cv-ind-ic" style="--bg:${esc(d.color)}">${icon(d.icon, "?", { size: 13 })}</span>
      <span class="cv-ind-n">${esc(d.short)}</span>
      <span class="cv-ind-v">${money(d.value)} <small>${pct(d.share, 0)}</small></span>
      ${bar(d.share / maxShare, "#7c8494", 0)}
    </div>`
    : `<div class="cv-ind" title="${esc(d.label)}: ${money(d.value)} (${pct(d.share)} del valore aggiunto della città; Italia ${pct(d.natShare)})${d.estimated ? ". Include una stima per i comuni piccoli il cui dato è riservato." : ""}">
      <span class="cv-ind-ic" style="--bg:${esc(d.color)}">${icon(d.icon, "•", { size: 13 })}</span>
      <span class="cv-ind-n">${esc(d.short)}${lqBadge(d.lq)}</span>
      <span class="cv-ind-v">${d.estimated ? "≈" : ""}${money(d.value)} <small>${pct(d.share, 0)}</small></span>
      ${bar(d.share / maxShare, d.lq != null && d.lq >= 1.25 ? "#9fd76a" : "#c9a45c", d.natShare / maxShare)}
    </div>`;
  return `
  <section class="cv-sec" id="cv-economy" data-sec="economy" aria-labelledby="cv-h-economy">
    <h3 id="cv-h-economy">${icon("y-gold", "💰", { size: 15 })}Economia</h3>
    <div class="cv-gdp">
      <div><span class="lbl">Valore aggiunto${c.gdp_year ? ` (${c.gdp_year})` : ""}</span><b>${money(c.gdp)}</b>${r.gdp != null ? `<small>#${r.gdp} di ${countOf(cities, "gdp")}</small>` : ""}</div>
      <div><span class="lbl">Valore aggiunto a persona</span><b>${money(perCap)}</b>${
        usPerCap ? `<small class="${perCap >= usPerCap ? "good" : "bad"}">Italia ${money(usPerCap)}</small>` : ""}</div>
      <div><span class="lbl">Quota del valore aggiunto italiano</span><b>${c.gdp != null && n.gdp ? pct(c.gdp / n.gdp, 2) : "–"}</b><small>${pct(c.population / n.population, 2)} degli abitanti</small></div>
    </div>
    ${startupsHtml(c, n, nat)}
    <h4 class="cv-h4">Rese <span class="muted">posizione tra le città</span></h4>
    <div class="cv-yields">${yields}</div>
    <h4 class="cv-h4">Valore aggiunto per settore <span class="muted">tacca = quota italiana</span></h4>
    ${gi.length ? `<div class="cv-inds">${gi.slice(0, 8).map(gdpRow).join("")}</div>
      ${gi.length > 8 ? `<details class="cv-more"><summary>Tutti i ${gi.length} settori</summary><div class="cv-inds">${gi.slice(8).map(gdpRow).join("")}</div></details>` : ""}`
      : `<p class="muted cv-note">Nessuna ripartizione per settore per questa città.</p>`}
    <p class="cv-note">${esc(nat.gdp_vintage || "ISTAT, conti economici territoriali")}, euro correnti, contati dove si lavora; le quote sono sul valore aggiunto totale della città. ×N = la quota del settore sul valore aggiunto rispetto alla sua quota in Italia.${
      gi.some((d) => d.estimated) ? " ≈ include una stima dove il dato di un comune piccolo è riservato." : ""}${
      gi.some((d) => d.undisclosed) ? " Non pubblicato = valore aggiunto riservato per tutela della riservatezza." : ""}</p>
  </section>`;
}

// --- workforce -----------------------------------------------------------------------------------------------------
function workforce(m) {
  const cards = m.inds.map((d) => {
    const spec = d.lq != null && d.lq >= 1.25;
    return `<div class="cv-bld${spec ? " spec" : ""}" title="${esc(d.label)}: ${int(d.jobs)} persone lavorano qui (${pct(d.share)}; Italia ${pct(d.natShare)})">
      ${medallion(d.icon, "•", d.color, 17)}
      <div class="cv-bld-t"><span class="cv-bld-n">${esc(d.short)}</span>
        <span class="cv-bld-v">${compact(d.jobs)} <small>${pct(d.share, 1)}</small></span></div>
      ${lqBadge(d.lq)}
    </div>`;
  }).join("");
  return `
  <section class="cv-sec" id="cv-workforce" data-sec="workforce" aria-labelledby="cv-h-workforce">
    <h3 id="cv-h-workforce">${icon("y-production", "⚙️", { size: 15 })}Lavoro</h3>
    <p class="cv-lead">Come si dividono tra i settori i ${int(jobsTotal(m.city))} posti di lavoro della città (addetti delle imprese dove lavorano; l'agricoltura dove abitano). <span class="cv-lq hi">×N</span> confronta la quota del settore con la quota italiana.</p>
    <div class="cv-blds">${cards || `<p class="muted cv-note">Nessun dato sui settori.</p>`}</div>
    <p class="cv-note">${esc(m.nation.vintage)}. Per le fonti di ogni settore vedi l'Almanacco.</p>
  </section>`;
}

// --- resources -----------------------------------------------------------------------------------------------------
function resources(m) {
  const list = m.sites.map((s, k) => {
    const t = s.type;
    const val = resourceValue(s.item, t, compact);
    return `<button type="button" class="cv-site" data-site="${k}" title="Vai a ${esc(s.item.name)}">
      <span class="cv-med" style="--bg:${esc(t?.color || "#3a4a5e")}">${glyph(t, 16)}</span>
      <span class="cv-site-t"><b>${esc(s.item.name)}</b><small>${esc(t?.name || s.item.type)}${s.item.state ? ` · ${esc(s.item.state)}` : ""}</small>
        ${s.item.detail ? `<small class="cv-site-d">${esc(s.item.detail)}</small>` : ""}</span>
      <span class="cv-site-v">${esc(val)}<i aria-hidden="true">›</i></span>
    </button>`;
  }).join("");
  const cats = {};
  for (const s of m.sites) cats[s.type?.category || "other"] = (cats[s.type?.category || "other"] || 0) + 1;
  const mw = m.sites.filter((s) => s.type?.unit === "MW").reduce((a, s) => a + (s.item.value || 0), 0);
  const summary = m.sites.length
    ? `<p class="cv-lead">${m.sites.length} ${m.sites.length === 1 ? "sito sulla mappa" : "siti sulla mappa"}${
      mw ? ` · ${mw >= 1000 ? `${fx(mw / 1000, 1)} GW` : `${Math.round(mw)} MW`} di potenza elettrica mappata` : ""}. Clicca per andarci.</p>`
    : `<p class="muted cv-note">Nessun sito di risorse mappato in questa città. Si mappano solo i siti grandi (ogni tipo ha una soglia).</p>`;
  return `
  <section class="cv-sec" id="cv-resources" data-sec="resources" aria-labelledby="cv-h-resources">
    <h3 id="cv-h-resources">${icon("resources", "⛏️", { size: 15 })}Risorse</h3>
    ${summary}
    <div class="cv-sites">${list}</div>
    ${m.sites.length ? `<p class="cv-note">Siti il cui esagono ha il centro in un comune della città. Solo i siti mappati, non la capacità complessiva.</p>` : ""}
  </section>`;
}

// --- compare -------------------------------------------------------------------------------------------------------
const COMPARE = {
  size: [
    ["Abitanti", (c) => c.population, (v) => popShort(v)],
    ["Val. agg. / abitante", (c) => (c.gdp != null && c.population ? c.gdp / c.population : null), money],
    ["Reddito", (c) => c.median_income, money],
    ["Crescita", (c) => (Number.isFinite(c.growth) ? c.growth : null), (v) => signed(v)],
  ],
  housing: [
    ["Occupati", (c) => c.employed, (v) => popShort(v)],
    ["Val. aggiunto", (c) => c.gdp, money],
    ["Produzione", (c) => c.yields?.production, (v) => compact(v)],
    ["Scienza", (c) => c.yields?.science, (v) => compact(v)],
  ],
};

export function compareTable(m, set = "size") {
  const rows = [m.city, ...m.peers];
  const cols = COMPARE[set] || COMPARE.size;
  const max = cols.map(([, f]) => Math.max(...rows.map((c) => Math.abs(f(c) ?? 0))) || 1);
  return `<div class="cv-cmp" role="table" aria-label="${esc(m.city.name)} e le città simili">
    <div class="cv-cmp-r cv-cmp-h" role="row"><span role="columnheader">Città</span>${cols.map(([l]) => `<span role="columnheader">${esc(l)}</span>`).join("")}</div>
    ${rows.map((c, k) => `<div class="cv-cmp-r${k === 0 ? " me" : ""}" role="row">
      <span role="cell">${k === 0 ? `<b class="cv-cmp-n">${esc(c.name)}</b>` : `<button type="button" class="cv-cmp-n" data-peer="${esc(c.id)}" title="Apri ${esc(c.full || c.name)} nella vista città">${esc(c.name)}</button>`}<small>${esc((c.states || []).join("–"))}</small></span>
      ${cols.map(([, f, fmt], j) => {
        const v = f(c);
        const col = v != null && v < 0 ? "#f08a6a" : k === 0 ? "#ecd08e" : "#8fa6bd";
        return `<span role="cell"><em>${v == null ? "–" : esc(fmt(v))}</em>${bar(v == null ? 0 : Math.abs(v) / max[j], col)}</span>`;
      }).join("")}
    </div>`).join("")}
  </div>`;
}

function compare(m) {
  return `
  <section class="cv-sec" id="cv-compare" data-sec="compare" aria-labelledby="cv-h-compare">
    <h3 id="cv-h-compare">${icon("layers", "⚖️", { size: 15 })}Confronto</h3>
    <p class="cv-lead">Le ${m.peers.length} città più vicine per abitanti. Clicca per aprirne una.</p>
    <div class="cv-seg" role="group" aria-label="Misure">
      <button type="button" data-set="size" aria-pressed="true">Dimensione e ricchezza</button>
      <button type="button" data-set="housing" aria-pressed="false">Lavoro e rese</button>
    </div>
    <div data-compare>${compareTable(m, "size")}</div>
  </section>`;
}

function footer(m) {
  const nat = m.nation;
  return `<div class="cv-foot">Fonti: ${esc(nat.vintage)}${nat.gdp_vintage ? `; valore aggiunto: ${esc(nat.gdp_vintage)}` : ""}; ISTAT e MEF
    per i comuni; OpenStreetMap per le centrali. Le posizioni sono tra tutte le ${m.cityList.length} province e città metropolitane sulla mappa.
    <a href="#" data-pedia>Almanacco ›</a></div>`;
}

/**
 * Riempie la scheda. handlers: {onClose, onState(idx), onPeer(id), onSite(site), onSiteHover(site|null), onPedia,
 * loadCounties() → Promise<counties.json|null>, loadData(name) → Promise<data|null>, onDistricts(list)} (the
 * metro's districts once districts.json is in, for the map plaques).
 */
/**
 * Scorre la scheda fino a una sezione (its tab id, e.g. "districts"). Citizens and districts arrive later and change the
 * heights above, so the section is re-aligned as they do, for up to 4 s or until the user scrolls themselves.
 */
export function goToSection(el, id) {
  const sec = el?.querySelector(`[data-sec="${id}"]`);
  if (!sec) return false;
  const align = () => {
    const nav = el.querySelector(".cv-tabs");
    el.scrollTop = Math.max(0, sec.offsetTop - (nav?.offsetHeight || 0) - 4);
    el.onscroll?.(); // the tab spy (a scroll event is not always sent for a programmatic jump)
  };
  align();
  let ro = null;
  const stop = () => {
    ro?.disconnect();
    ro = null;
    for (const t of ["wheel", "touchstart", "keydown", "pointerdown"]) el.removeEventListener(t, stop);
  };
  for (const t of ["wheel", "touchstart", "keydown", "pointerdown"]) el.addEventListener(t, stop, { passive: true });
  if (typeof ResizeObserver === "function") {
    ro = new ResizeObserver(() => { if (sec.isConnected) align(); else stop(); });
    for (const c of el.children) ro.observe(c);
  }
  setTimeout(stop, 4000);
  return true;
}

export function render(el, m, h) {
  el.classList.add("cv-dock");
  el.style.setProperty("--sc", css(m.stateRGB));
  OMIT = new Set(h?.omitted || []);
  el.innerHTML = header(m) + citizens(m) + districts(m) + economy(m) + workforce(m) + resources(m) + compare(m) + footer(m);
  el.scrollTop = 0;

  el.querySelector("[data-close]").onclick = () => h.onClose();
  el.querySelectorAll("[data-state]").forEach((b) => (b.onclick = () => h.onState(+b.dataset.state)));
  el.querySelector("[data-pedia]").onclick = (e) => { e.preventDefault(); h.onPedia(); };

  // Sites: hover lights the hex on the map, click flies there.
  el.querySelectorAll("[data-site]").forEach((b) => {
    const s = m.sites[+b.dataset.site];
    b.onclick = () => h.onSite(s);
    b.onmouseenter = b.onfocus = () => h.onSiteHover(s);
    b.onmouseleave = b.onblur = () => h.onSiteHover(null);
  });

  // Compare: metric sets and peer links (delegated, the table is re-rendered).
  const cmp = el.querySelector("[data-compare]");
  el.querySelectorAll("[data-set]").forEach((b) => (b.onclick = () => {
    el.querySelectorAll("[data-set]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    cmp.innerHTML = compareTable(m, b.dataset.set);
  }));
  cmp.addEventListener("click", (e) => {
    const b = e.target.closest("[data-peer]");
    if (b) h.onPeer(b.dataset.peer);
  });

  // Le schede scorrono alla loro sezione; la scheda attiva segue la posizione.
  const nav = el.querySelector(".cv-tabs");
  const tabs = [...el.querySelectorAll("[data-tab]")];
  const secs = tabs.map((t) => el.querySelector(`[data-sec="${t.dataset.tab}"]`));
  tabs.forEach((t, k) => (t.onclick = () => {
    const top = secs[k].offsetTop - nav.offsetHeight - 4;
    el.scrollTo({ top, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }));
  const spy = () => {
    const y = el.scrollTop + nav.offsetHeight + 24;
    let k = 0;
    secs.forEach((s, j) => { if (s.offsetTop <= y) k = j; });
    if (el.scrollTop + el.clientHeight >= el.scrollHeight - 4) k = secs.length - 1;
    tabs.forEach((t, j) => t.classList.toggle("on", j === k));
  };
  el.onscroll = spy;
  spy();

  // Citizens and districts arrive with their files (each loaded once, on demand).
  const czHost = el.querySelector("[data-citizens]");
  if (czHost) Promise.resolve(h.loadData?.("citizens")).then((data) => {
    if (!czHost.isConnected) return;
    czHost.innerHTML = citizensHtml(m, data ?? null);
    mountCitizens(czHost, m, data);
  }, () => { if (czHost.isConnected) czHost.innerHTML = citizensHtml(m, null); });
  const dHost = el.querySelector("[data-districts]");
  const typeSlot = el.querySelector("[data-ctype]");
  if (dHost) Promise.all([h.loadData?.("districts"), Promise.resolve(h.loadData?.("military")).catch(() => null)]).then(([dd, mil]) => {
    if (!dHost.isConnected) return;
    dHost.innerHTML = districtsHtml(m, dd ?? null, mil ?? null);
    typeSlot.innerHTML = badgeHtml(m, dd ?? null);
    h.onDistricts?.(dd ? cityDistricts(dd, mil, m.city.id) : []);
  }, () => { if (dHost.isConnected) dHost.innerHTML = districtsHtml(m, null, null); });
  if (!dHost) { if (typeSlot) typeSlot.innerHTML = badgeHtml(m, null); h.onDistricts?.([]); }

  // I comuni arrivano con counties.json (caricato una volta, su richiesta).
  const host = el.querySelector("[data-counties]");
  Promise.resolve(h.loadCounties()).then((data) => {
    if (host.isConnected) host.innerHTML = countiesTable(m, data);
  }, () => { if (host.isConnected) host.innerHTML = `<p class="muted cv-note">Tabella dei comuni non disponibile.</p>`; });
}
