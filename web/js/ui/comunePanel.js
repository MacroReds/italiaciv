// Scheda di un comune (counties.json), aperta dalla ricerca. Molti comuni sono più piccoli di un esagono e sulla mappa
// non hanno una tessera loro: la scheda è il modo di trovarli. Disegna nello stesso #city-panel di città e regioni.
import { css } from "../color.js";
import { esc, euros, eurM2, eurM2Month, fx, int, pct } from "../format.js";
import { showPanel, statRow } from "./infoPanel.js";

/**
 * row: oggetto {campo: valore} di counties.json. ctx: {w, nation, cities, vintage, ownsHex, stateIdx, onClose, onPedia, onCity(city)}
 */
export function openComunePanel(row, ctx) {
  const n = ctx.nation.nation || {};
  const city = (ctx.cities || []).find((c) => c.id === row.cbsa);
  const stateIdx = ctx.stateIdx;
  const regione = stateIdx >= 0 ? ctx.w.raw.states[stateIdx]?.name : row.state;
  const prov = city ? (city.full || city.name) : "";
  const pp = (x) => (x == null ? "–" : fx(x, 1) + "%"); // punti percentuali già moltiplicati

  const people = [
    statRow("l-income", "💵", "Reddito medio per contribuente", row.income, n.median_income, euros, true),
    statRow(null, "📉", "Redditi sotto 10.000 €", row.poverty, null, (x) => pct(x), false),
    statRow("unemployment", "😐", "Disoccupazione (censimento)", row.unemployment, n.unemployment, (x) => pct(x), false),
    statRow(null, "🎓", "Laureati (25 anni e più)", row.bachelors, null, (x) => pct(x), true),
    statRow(null, "🌍", "Stranieri", row.foreign_born, null, (x) => pct(x), null),
    statRow(null, "⏳", "Età mediana", row.median_age, null, (x) => (x == null ? "–" : fx(x, 1) + " anni"), null),
    statRow(null, "📈", "Crescita 2021–2025", row.growth, n.growth != null ? n.growth * 100 : null, pp, null),
  ];
  const home = [
    row.home_value != null && statRow("l-home", "🏠", "Valore delle case", row.home_value, n.home_value, eurM2, null),
    row.rent != null && statRow("l-homeownership", "🔑", "Affitto al mese", row.rent, n.median_rent, eurM2Month, false),
  ].filter(Boolean);
  const perTen = (x) => (x == null ? "–" : fx(x, 1));
  const cnt = (x) => (x == null ? "–" : int(x));
  const minPop = ctx.nation.innov_note?.rate_min_pop || 10000;
  const innov = [
    statRow("l-startups", "🚀", "Startup innovative", row.startups_n, null, cnt, null),
    statRow(null, "🏭", "PMI innovative", row.pmi_n, null, cnt, null),
    row.incubators_n > 0 && statRow(null, "🐣", "Incubatori certificati", row.incubators_n, null, cnt, null),
    row.innov != null
      ? statRow(null, "➗", "Startup e PMI ogni 10.000 abitanti", row.innov, n.innov_per10k, perTen, null)
      : `<p class="muted">Il tasso ogni 10.000 abitanti si calcola dai ${int(minPop)} abitanti in su: con numeri così
        piccoli dipenderebbe da una o due imprese.</p>`,
  ].filter(Boolean);
  const land = [
    statRow(null, "📐", "Superficie", row.land_km2, null, (x) => (x == null ? "–" : fx(x, 1) + " km²"), null),
    statRow(null, "👥", "Densità", row.density, null, (x) => (x == null ? "–" : int(x) + " ab./km²"), null),
    row.forest != null && statRow(null, "🌲", "Boschi", row.forest, null, (x) => pct(x, 0), null),
    row.crop != null && statRow(null, "🌾", "Coltivi", row.crop, null, (x) => pct(x, 0), null),
    row.developed != null && statRow(null, "🏘️", "Costruito", row.developed, null, (x) => pct(x, 0), null),
  ].filter(Boolean);

  const small = ctx.ownsHex ? "" : `<p class="muted">${esc(row.name)} è più piccolo di un esagono: sulla mappa nessuno porta
    il suo nome; quello segnato è un esagono in cui cade o il più vicino.</p>`;
  const provBtn = city ? `<div class="city-list"><button class="city-row" data-city="${esc(city.id)}">
      <span class="cr-name">Apri ${esc(prov)}</span><span class="cr-go" aria-hidden="true">›</span></button></div>` : "";

  showPanel({
    kind: "comune",
    stripe: stateIdx >= 0 ? css(ctx.w.stateColor[stateIdx] || [190, 190, 190]) : "#bebebe",
    title: row.name,
    kindLabel: "Comune",
    sub: esc([prov, regione].filter(Boolean).join(" · ")),
    headExtra: `<div class="cp-pop"><b>${int(row.population)}</b> abitanti</div>`,
    sections: [
      { title: "Reddito e persone", html: people.join("") },
      home.length && { title: "Casa", html: home.join("") },
      row.startups_n != null && { title: "Innovazione", html: innov.join("") },
      { title: "Territorio", html: small + land.join("") },
      ctx.hexSection,
      city && { title: "Provincia", html: provBtn },
    ],
    foot: `Fonte: ${esc(ctx.vintage || "ISTAT e MEF")}${ctx.nation.innov_note ? `; imprese innovative: ${esc(ctx.nation.innov_note.vintage)}` : ""}. Il confronto ▲▼ è con la media italiana.`,
    onClose: ctx.onClose,
    onPedia: ctx.onPedia,
    wire(panel) {
      panel.querySelector("[data-city]")?.addEventListener("click", () => city && ctx.onCity(city));
    },
  });
}
