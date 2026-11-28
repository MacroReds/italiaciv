// Consigliere Economia: valore aggiunto per settore, valore aggiunto delle città sulla mappa, classifiche, specializzazione e crescita vs produzione.
import { esc, fin, ratio, colorScale, robustDomain, RAMPS } from "../core/util.js";
import { money, dollars, pct, int, signedPct, count3, fmtShort } from "../core/fmt.js";
import { fx } from "../../../format.js";
import { barList, rampLegend, sizeLegend } from "../core/charts.js";
import { createTable } from "../core/table.js";
import { createScatter } from "../core/scatter.js";
import { section, tiles, segmented, selectBox, sourcesHtml, frameBtn } from "../core/view.js";
import { rowsHighlight } from "../core/data.js";
import { icon } from "../../../ui/icon.js";
import { hasIcon } from "../../../icons.js";
import { jobsTotal } from "../../../jobs.js";

export const METRO_MIN = 100000; // Italy: 106 of 107 provinces (usaciv: 250k US metros)
const short = (s) => String(s || "").replace(/\s*\(.*\)\s*$/, "");
const indIcon = (k) => (hasIcon(`i-${k}`) ? icon(`i-${k}`, "•", { size: 14 }) : k === "government" ? icon("i-public_admin", "🏛", { size: 14 }) : "");

export function mount(ctx) {
  const { app, data, el, link, params } = ctx;
  const nation = app.data.nation;
  const n = nation.nation || {};
  const metros = data.levels.metros;
  const rows = metros.rows;
  const gdpInd = n.gdp_by_industry || {};
  const jobInd = Object.keys(nation.industries || {});

  // --- headline -------------------------------------------------------------------------------------------------
  const topInd = Object.entries(gdpInd).filter(([, v]) => fin(v)).sort((a, b) => b[1] - a[1])[0];
  el.insertAdjacentHTML("beforeend", tiles([
    { label: `Valore aggiunto ${n.gdp_year || ""}`, value: money(n.gdp), sub: "euro correnti" },
    { label: "Per abitante", value: money(ratio(n.gdp, n.population)), sub: "valore aggiunto ÷ residenti" },
    { label: "Settore principale", value: topInd ? short(nation.gdp_industries?.[topInd[0]] || topInd[0]) : "–", sub: topInd ? `${pct(topInd[1] / n.gdp)} del valore aggiunto` : "" },
  ]));

  // --- GDP by industry ------------------------------------------------------------------------------------------
  const stRows = data.levels.states.rows;
  const indBody = section(el, { title: "Valore aggiunto per settore", kicker: "Italia", note: "Valore aggiunto di ogni settore, nel luogo in cui si lavora. Passa su un settore per evidenziare le regioni in cui pesa di più sull'economia; cliccalo per ordinare le città che si specializzano in quel settore." });
  const indRows = Object.entries(gdpInd).filter(([, v]) => fin(v)).sort((a, b) => b[1] - a[1]).map(([k, v]) => ({
    key: k, label: short(nation.gdp_industries?.[k] || k), full: nation.gdp_industries?.[k], value: v, text: money(v), sub: pct(v / n.gdp), icon: indIcon(k),
  }));
  const states = app.data.states || [];
  const indBars = barList(indBody, {
    rows: indRows, ariaLabel: "Valore aggiunto per settore",
    onHover: (r) => {
      if (!r) return link.hover(null);
      const top = states.map((s, i) => ({ i, v: ratio(s.gdp_by_industry?.[r.key], s.gdp) })).filter((x) => fin(x.v)).sort((a, b) => b.v - a.v).slice(0, 8);
      link.hover({ states: new Set(top.map((x) => x.i)), dimOthers: true });
    },
    onClick: (r) => { setIndustry(r.key === "government" ? "public_admin" : r.key); specBody.scrollIntoView({ behavior: "smooth", block: "start" }); },
  });

  // --- map: metro GDP circles -----------------------------------------------------------------------------------
  const mapBody = section(el, { title: "L'economia delle città sulla mappa", note: "Ogni cerchio è una città (provincia o città metropolitana): la sua area è il valore aggiunto della città, il colore il valore aggiunto per abitante. Passa su un cerchio per i numeri; cliccalo per aprire la città." });
  const ppDomain = robustDomain(rows.filter((r) => r.v.population >= 100000).map((r) => r.v.gdp_pc), 0.03, true) || [30000, 120000];
  const ppColor = colorScale({ type: "seq", domain: ppDomain, ramp: RAMPS.gold });
  const gMax = Math.max(...rows.map((r) => r.v.gdp || 0));
  const bubbles = ctx.bubbles("gdp", {
    rMax: 30, minR: 1.5, alpha: 0.6,
    tip: (b) => `<b>${esc(b.row.name)}</b> <span class="sub">${esc(b.row.sub)}</span><br>Valore aggiunto <b>${money(b.row.v.gdp)}</b> · per abitante <b>${money(b.row.v.gdp_pc)}</b><br>${count3(b.row.v.population)} abitanti`,
    onHover: (b) => { table.setHot(b ? b.key : null); scatter.setHot(b ? b.key : null); link.hover(b ? rowsHighlight(metros, [b.row]) : null); },
    onClick: (b) => app.selectCity(b.row.ref),
  });
  const bubbleItems = rows.filter((r) => fin(r.v.gdp)).map((r) => ({ key: r.key, x: app.w.grid.cx(r.ref.cell), y: app.w.grid.cy(r.ref.cell), value: r.v.gdp, color: ppColor(r.v.gdp_pc), row: r }));
  bubbles.set(bubbleItems, { vMax: gMax });
  const showBubbles = document.createElement("label");
  showBubbles.className = "adv-check";
  showBubbles.innerHTML = `<input type="checkbox" checked> Mostra i cerchi del valore aggiunto`;
  showBubbles.querySelector("input").addEventListener("change", (e) => bubbles.set(e.target.checked ? bubbleItems : [], { vMax: gMax }));
  mapBody.appendChild(showBubbles);
  mapBody.insertAdjacentHTML("beforeend", rampLegend({ ramp: RAMPS.gold, domain: ppDomain, fmt: money, label: "Valore aggiunto per abitante" })
    + sizeLegend([1e10, 1e11, 1e12].filter((v) => v <= gMax), (v) => 30 * Math.sqrt(v / gMax) , money, "Area del cerchio = valore aggiunto (allo zoom iniziale)"));

  // --- leaders --------------------------------------------------------------------------------------------------
  const lBody = section(el, { title: "Le città in testa", note: `Il valore aggiunto per abitante ordina solo le città con più di ${count3(METRO_MIN)} abitanti (le aree piccole con un grande stabilimento o una miniera oscillano molto).` });
  const big = rows.filter((r) => (r.v.population || 0) >= METRO_MIN);
  segmented(lBody, {
    label: "Ordina per", value: "gdp",
    options: [{ value: "gdp", label: "Maggior valore aggiunto" }, { value: "gdp_pc", label: "Valore aggiunto per abitante" }, { value: "growth", label: "Crescita più rapida" }],
    onChange: (v) => { table.setRows(v === "gdp" ? rows : big); table.setColumns(cols, { key: v, dir: "desc" }); },
  });
  const cols = [
    { key: "name", label: "Città", align: "l", value: (r) => r.name, html: (r) => `${esc(r.name)} <span class="sub">${esc(r.sub)}</span>` },
    { key: "gdp", label: "Valore aggiunto", value: (r) => r.v.gdp, text: (r) => money(r.v.gdp), bar: { max: gMax, color: "rgba(224,181,76,.35)" } },
    { key: "gdp_pc", label: "Per abitante", value: (r) => r.v.gdp_pc, text: (r) => money(r.v.gdp_pc) },
    { key: "growth", label: "Crescita", value: (r) => r.v.growth, text: (r) => signedPct(r.v.growth) },
  ];
  const table = createTable(lBody, {
    caption: "Città per valore aggiunto", columns: cols, rows, sort: { key: "gdp", dir: "desc" }, rank: true, maxHeight: 280,
    search: "Cerca una città",
    onHover: (r) => { link.hover(r ? rowsHighlight(metros, [r]) : null); bubbles.setHot(r ? r.key : null); scatter.setHot(r ? r.key : null); },
    onClick: (r) => app.selectCity(r.ref),
  });

  // --- specialisation -------------------------------------------------------------------------------------------
  const specBody = section(el, { title: "Chi si specializza in cosa", note: `Quoziente di localizzazione: la quota di addetti della città nel settore ÷ la quota dell'Italia (addetti delle imprese dove lavorano; l'agricoltura dove abitano). ×2 vuol dire una concentrazione doppia rispetto al Paese. Città con più di ${count3(METRO_MIN)} abitanti; le 15 più specializzate sono evidenziate sulla mappa.` });
  let industry = params.industry && jobInd.includes(params.industry) ? params.industry : "manufacturing";
  const indSel = selectBox(specBody, {
    label: "Settore", value: industry,
    options: jobInd.map((k) => ({ value: k, label: short(nation.industries[k]) })),
    onChange: (v) => setIndustry(v),
  });
  const specInfo = document.createElement("p");
  specInfo.className = "adv-note";
  specBody.appendChild(specInfo);
  const lq = (r, k = industry) => {
    const o = r.ref;
    const us = ratio(n.jobs?.[k], jobsTotal(n));
    return us ? ratio(ratio(o.jobs?.[k], jobsTotal(o)), us) : null;
  };
  const specTable = createTable(specBody, {
    caption: "Città più specializzate", rank: true, maxHeight: 260, rows: [],
    columns: [
      { key: "name", label: "Città", align: "l", value: (r) => r.name, html: (r) => `${esc(r.name)} <span class="sub">${esc(r.sub)}</span>` },
      { key: "share", label: "Quota di addetti", value: (r) => ratio(r.ref.jobs?.[industry], jobsTotal(r.ref)), text: (r) => pct(ratio(r.ref.jobs?.[industry], jobsTotal(r.ref))) },
      { key: "lq", label: "QL", value: (r) => lq(r), text: (r) => (fin(lq(r)) ? `×${fx(lq(r), 2)}` : "–"), bar: { max: 1, color: "rgba(74,134,214,.4)" } },
      { key: "workers", label: "Addetti", value: (r) => r.ref.jobs?.[industry], text: (r) => count3(r.ref.jobs?.[industry]) },
    ],
    sort: { key: "lq", dir: "desc" },
    onHover: (r) => { link.hover(r ? rowsHighlight(metros, [r]) : null); scatter.setHot(r ? r.key : null); bubbles.setHot(r ? r.key : null); },
    onClick: (r) => app.selectCity(r.ref),
  });

  // --- scatter --------------------------------------------------------------------------------------------------
  const scBody = section(el, { title: "Crescita e produzione", note: "Ogni punto è una città: valore aggiunto per abitante in orizzontale, crescita della popolazione in verticale, dimensione = popolazione. Trascina un rettangolo per selezionare città ed evidenziarle sulla mappa." });
  const scCtl = document.createElement("div");
  scCtl.className = "adv-row";
  scBody.appendChild(scCtl);
  let colorBy = "lq", allMetros = false;
  selectBox(scCtl, {
    label: "Colore", value: colorBy,
    options: [{ value: "lq", label: "Specializzazione (settore scelto)" }, { value: "unemployment", label: "Disoccupazione" }, { value: "median_income", label: "Reddito" }, { value: "none", label: "Nessuno" }],
    onChange: (v) => { colorBy = v; drawScatter(); },
  });
  segmented(scCtl, { label: "Città", value: "big", options: [{ value: "big", label: `${count3(METRO_MIN)}+` }, { value: "all", label: "Tutte" }], onChange: (v) => { allMetros = v === "all"; drawScatter(); } });
  const legendEl = document.createElement("div");
  const scatter = createScatter(scBody, {
    points: [], height: 300,
    x: { label: "Valore aggiunto per abitante", fmt: (v) => money(v), log: true },
    y: { label: "Crescita della popolazione", fmt: (v) => fmtShort("signed", v) },
    size: { label: "Popolazione", fmt: count3, max: 15, min: 2 },
    refY: [{ v: n.growth ?? 0, label: `Italia ${signedPct(n.growth)}` }],
    onHover: (p) => { link.hover(p ? rowsHighlight(metros, [p.row]) : null); bubbles.setHot(p ? p.key : null); table.setHot(p ? p.key : null, false); },
    onClick: (p) => app.selectCity(p.row.ref),
    onBrush: (set) => {
      const sel = set ? rows.filter((r) => set.has(r.key)) : [];
      link.base(sel.length ? rowsHighlight(metros, sel, { dim: true }) : specHighlight(), { frame: sel.length > 1 });
      bubbles.setSelected(set);
      brushInfo.innerHTML = sel.length ? brushSummary(sel) : "";
    },
  });
  scBody.appendChild(legendEl);
  const brushInfo = document.createElement("div");
  brushInfo.className = "adv-brushinfo";
  scBody.appendChild(brushInfo);
  function brushSummary(sel) {
    const pop = sel.reduce((a, r) => a + (r.v.population || 0), 0);
    const gdp = sel.reduce((a, r) => a + (r.v.gdp || 0), 0);
    return `<b>${sel.length}</b> città selezionate · ${count3(pop)} abitanti · ${money(gdp)} di valore aggiunto (${pct(gdp / n.gdp)} dell'Italia) ${frameBtn()}<button type="button" class="adv-mini" data-clear>Azzera</button>`;
  }
  brushInfo.addEventListener("click", (e) => { if (e.target.closest("[data-clear]")) { scatter.setSelected(null); link.base(specHighlight()); bubbles.setSelected(null); brushInfo.innerHTML = ""; } });

  function drawScatter() {
    const list = rows.filter((r) => allMetros || (r.v.population || 0) >= METRO_MIN);
    const cv = (r) => (colorBy === "lq" ? lq(r) : colorBy === "none" ? null : r.v[colorBy]);
    let color = null, legend = "";
    if (colorBy !== "none") {
      const dom = robustDomain(list.map(cv), 0.03, colorBy === "lq") || [0, 1];
      const spec = colorBy === "lq" ? { type: "seq", domain: [Math.max(0.2, dom[0]), Math.max(1.5, dom[1])], log: true, ramp: RAMPS.seq } : { type: "seq", domain: dom, ramp: colorBy === "unemployment" ? RAMPS.heat : RAMPS.gold };
      const cs = colorScale(spec);
      color = (c) => cs(c);
      const f = colorBy === "lq" ? (v) => `×${fx(v, 1)}` : colorBy === "unemployment" ? (v) => pct(v) : money;
      legend = rampLegend({ ramp: spec.ramp, domain: spec.domain, fmt: f, log: spec.log, label: colorBy === "lq" ? `Specializzazione in ${short(nation.industries[industry]).toLowerCase()}` : colorBy === "unemployment" ? "Disoccupazione" : "Reddito mediano delle famiglie" });
    }
    const labels = [...list].sort((a, b) => (b.v.population || 0) - (a.v.population || 0)).slice(0, 8).map((r) => r.key);
    scatter.update({
      points: list.filter((r) => fin(r.v.gdp_pc) && fin(r.v.growth)).map((r) => ({ key: r.key, x: r.v.gdp_pc, y: r.v.growth, s: r.v.population, c: cv(r), label: r.name, sub: r.sub, row: r })),
      color, labels, colorLabel: colorBy === "none" ? null : colorBy === "lq" ? "QL" : colorBy === "unemployment" ? "Disoccupazione" : "Reddito",
      colorFmt: colorBy === "lq" ? (v) => `×${fx(+v, 2)}` : colorBy === "unemployment" ? pct : dollars,
    });
    legendEl.innerHTML = legend;
  }

  let specTop = [];
  const specHighlight = () => (specTop.length ? rowsHighlight(metros, specTop, { ringMax: 15 }) : null);
  function setIndustry(k) {
    industry = k;
    indSel.set(k);
    const list = big.filter((r) => fin(lq(r))).sort((a, b) => lq(b) - lq(a));
    specTop = list.slice(0, 15);
    const maxLq = Math.max(1, ...list.slice(0, 40).map((r) => lq(r)));
    specTable.setColumns([
      { key: "name", label: "Città", align: "l", value: (r) => r.name, html: (r) => `${esc(r.name)} <span class="sub">${esc(r.sub)}</span>` },
      { key: "share", label: "Quota di addetti", value: (r) => ratio(r.ref.jobs?.[industry], jobsTotal(r.ref)), text: (r) => pct(ratio(r.ref.jobs?.[industry], jobsTotal(r.ref))) },
      { key: "lq", label: "QL", value: (r) => lq(r), text: (r) => (fin(lq(r)) ? `×${fx(lq(r), 2)}` : "–"), bar: { max: maxLq, color: "rgba(74,134,214,.45)" } },
      { key: "workers", label: "Addetti", value: (r) => r.ref.jobs?.[industry], text: (r) => count3(r.ref.jobs?.[industry]) },
    ], { key: "lq", dir: "desc" });
    specTable.setRows(list);
    const us = ratio(n.jobs?.[k], jobsTotal(n));
    specInfo.innerHTML = `Italia: il <b>${pct(us)}</b> dei posti di lavoro (${count3(n.jobs?.[k])} addetti) è in questo settore: ${esc(short(nation.industries[k]).toLowerCase())}.`;
    if (!scatter.selected) link.base(specHighlight());
    indBars.setSelected(k === "public_admin" ? "government" : k);
    drawScatter();
  }
  setIndustry(industry);

  el.insertAdjacentHTML("beforeend", sourcesHtml(data, ["istat_conti_territoriali", "istat_asia", "istat_occupati_2021", "istat_istituzioni_pubbliche", "istat_popolazione"], [
    "Il valore aggiunto e gli addetti delle imprese (registro ASIA) sono contati dove si lavora; gli occupati del censimento (agricoltura, totale) dove vivono le persone.",
    `Il valore aggiunto è ${esc(nation.gdp_vintage || "dell'ultimo anno disponibile")} mentre la popolazione è ${esc(nation.vintage || "dell'ultimo anno disponibile")}: i valori per abitante dividono numeri di anni diversi.`,
    "Il valore aggiunto di una città somma i comuni che ne fanno parte; alcuni dati per settore delle aree piccole non sono disponibili, quindi il valore aggiunto per settore delle città è incompleto e qui non è usato.",
  ]));

  return {
    onMapHover(h) {
      const r = h.cell >= 0 ? metros.rowAtCell(h.cell) : null;
      scatter.setHot(r ? r.key : null);
      specTable.setHot(r ? r.key : null);
    },
    onEscape() {
      if (scatter.selected) { scatter.setSelected(null); link.base(specHighlight()); bubbles.setSelected(null); brushInfo.innerHTML = ""; return true; }
      return false;
    },
  };
}
