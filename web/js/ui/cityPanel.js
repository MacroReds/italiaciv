import { css } from "../color.js";
import { esc } from "../format.js";
import { isCapital } from "../world.js";
import { yieldGrid, amenities, industries, gdpRow, popLine, growthSpan, innovationSection, showPanel, hidePanel } from "./infoPanel.js";

/**
 * ctx: {w, nation, states (states.json o null), onClose, onPedia, onState(stateIndex)}
 */
export function openCityPanel(city, ctx) {
  const { w, nation } = ctx;
  const n = nation.nation;
  const owner = city.cell != null ? w.raw.owner[city.cell] : -1;
  const col = css(w.stateColor[owner] || [190, 190, 190]);

  // Le regioni della città come link ai loro pannelli.
  const states = (city.states || [])
    .map((abbr) => ({ abbr, i: w.raw.states.findIndex((s) => s.abbr === abbr) }))
    .map(({ abbr, i }) => (i >= 0 && ctx.onState
      ? `<button class="chip" data-state="${i}" title="Apri ${esc(w.raw.states[i].name)}">${esc(abbr)}</button>`
      : `<span class="chip">${esc(abbr)}</span>`))
    .join("");

  const growth = growthSpan(city, n);

  showPanel({
    kind: "city",
    stripe: col,
    title: city.name,
    kindLabel: city.kind || "Città",
    titleHtml: `${isCapital(city) ? `<span class="cap" title="Capitale d'Italia">★</span> ` : ""}${esc(city.name)}`,
    sub: `${esc(city.full || "")}${states ? `<div class="chips">${states}</div>` : ""}`,
    headExtra: popLine(city, growth),
    sections: [
      { title: "Rese", html: `<div class="yield-grid">${yieldGrid(nation, city.yields)}</div>` },
      { title: "Reddito e lavoro", html: amenities(city, n) + gdpRow(city) },
      innovationSection(city, nation, (ctx.states || []).find((s) => s.abbr === city.states?.[0])),
      { title: "Settori · dove lavorano le persone", html: industries(city, nation) },
    ],
    foot: `Fonte: ${esc(nation.vintage)}${nation.gdp_vintage ? `; Oro: ${esc(nation.gdp_vintage)}` : ""}.
      ×N verde = la quota di occupati del settore è N volte quella italiana.`,
    onClose: ctx.onClose,
    onPedia: ctx.onPedia,
    wire(panel) {
      panel.querySelectorAll("[data-state]").forEach((b) => (b.onclick = () => ctx.onState(+b.dataset.state)));
    },
  });
}

export const closeCityPanel = hidePanel;
