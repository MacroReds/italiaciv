// Consigliere Benessere e casa: reddito e valore delle case, povertà, affitti e disoccupazione.
import { esc, fin, colorScale, RAMPS } from "../core/util.js";
import { money, dollars, eurM2, eurM2Month, pct, int, count3, fmtShort } from "../core/fmt.js";
import { fx } from "../../../format.js";
import { barList, histogram, rampLegend } from "../core/charts.js";
import { createTable } from "../core/table.js";
import { createScatter } from "../core/scatter.js";
import { section, tiles, segmented, lensButton, sourcesHtml, topBy, frameBtn } from "../core/view.js";
import { rowsHighlight } from "../core/data.js";

const METRO_MIN = 100000; // Italy: 106 of 107 provinces (usaciv: 250k US metros)
const BIG_METRO = 250000; // Italy: 79 of 107 provinces (usaciv: 500k)

export function mount(ctx) {
  const { app, data, el, link } = ctx;
  const n = data.nat;
  const { states, metros, counties } = data.levels;

  el.insertAdjacentHTML("beforeend", tiles([
    { label: "Reddito medio", value: dollars(n.median_income), sub: "per contribuente" },
    { label: "Casa al m²", value: eurM2(n.home_value), sub: fin(n.home_value) && fin(n.median_income) && n.home_value > 0 ? `un anno di reddito ≈ ${int(n.median_income / n.home_value)} m²` : "Nessun dato" },
    { label: "Disoccupazione", value: pct(n.unemployment), sub: data.lfs ? `censimento ${data.lfs.year} · forze di lavoro ${pct(data.lfs.rate)}` : "censimento permanente" },
  ]));

  // --- income vs home value -------------------------------------------------------------------------------------
  const aBody = section(el, { title: "Quanto costa una casa", note: "Valore delle case al m² (quotazioni OMI, abitazioni civili) rispetto al reddito medio per contribuente (MEF). Il colore dice quanti m² di casa vale un anno di reddito lordo; le linee tratteggiate segnano 10, 20 e 40 m². Trascina un rettangolo per selezionare dei luoghi; passa sulla mappa per trovarne uno qui." });
  const aCtl = document.createElement("div");
  aCtl.className = "adv-row";
  aBody.appendChild(aCtl);
  let level = counties ? "counties" : "metros";
  segmented(aCtl, { label: "Luoghi", value: level, options: [...(counties ? [{ value: "counties", label: "Comuni" }] : []), { value: "metros", label: "Città" }], onChange: (v) => { level = v; drawAfford(); } });
  for (const [id, label] of [["income", "Lente reddito"], ["home", "Lente valore case"]]) {
    const b = lensButton(app, id, label);
    if (b) aCtl.appendChild(b);
  }
  // Colore: m² per anno di reddito. Più m² = casa più accessibile, quindi la scala calda va al contrario (pochi m² = caldo).
  const ratioDomain = [8, 45]; // Italia: 9–46 m² per anno di reddito sulle province; i comuni oltre saturano
  const heat = colorScale({ type: "seq", domain: ratioDomain, ramp: RAMPS.heat });
  const ratioColor = (v) => heat(ratioDomain[0] + ratioDomain[1] - v);
  const lv = () => data.levels[level];
  const inc = (r) => (level === "counties" ? r.v.income : r.v.median_income);
  const ratioOf = (r) => (fin(r.v.home_value) && fin(inc(r)) && r.v.home_value > 0 ? inc(r) / r.v.home_value : null);
  const scatter = createScatter(aBody, {
    height: 310, points: [],
    x: { label: "Reddito medio per contribuente", fmt: money, log: true },
    y: { label: "Valore delle case, €/m²", fmt: eurM2, log: true },
    size: { label: "Popolazione", fmt: count3, max: 14, min: 1.4 },
    refLines: [{ k: 1 / 10, label: "10 m²" }, { k: 1 / 20, label: "20 m²" }, { k: 1 / 40, label: "40 m²" }],
    color: (c) => ratioColor(c), colorLabel: "m² con un anno di reddito", colorFmt: (v) => `${int(+v)} m²`,
    onHover: (p) => { link.hover(p ? rowsHighlight(lv(), [p.row]) : null); affTable.setHot(p ? p.key : null, false); },
    onClick: (p) => lv().focus(p.row),
    onBrush: (set) => {
      const sel = set ? lv().rows.filter((r) => set.has(r.key)) : [];
      link.base(sel.length ? rowsHighlight(lv(), sel, { dim: true }) : null, { frame: sel.length > 1 });
      affTable.setSelected(set);
      selInfo.innerHTML = sel.length ? `<b>${int(sel.length)}</b> ${level === "counties" ? "comuni" : "città"} selezionati · ${count3(sel.reduce((a, r) => a + (r.v.population || 0), 0))} abitanti ${frameBtn()}<button type="button" class="adv-mini" data-clear>Azzera</button>` : "";
    },
  });
  aBody.insertAdjacentHTML("beforeend", rampLegend({ ramp: [...RAMPS.heat].reverse(), domain: ratioDomain, fmt: (v) => `${v} m²`, label: "m² di casa con un anno di reddito" }));
  const selInfo = document.createElement("div");
  selInfo.className = "adv-brushinfo";
  aBody.appendChild(selInfo);
  const clearSel = () => { scatter.setSelected(null); affTable.setSelected(null); link.base(null); selInfo.innerHTML = ""; };
  selInfo.addEventListener("click", (e) => { if (e.target.closest("[data-clear]")) clearSel(); });
  aBody.insertAdjacentHTML("beforeend", `<h4 class="adv-h4">Tabella dell'accessibilità</h4>`);
  const affTable = createTable(aBody, {
    caption: "m² di casa con un anno di reddito", rank: true, maxHeight: 260, rows: [], search: "Cerca un luogo",
    columns: [
      { key: "name", label: "Luogo", align: "l", value: (r) => r.name, html: (r) => `${esc(r.name)} <span class="sub">${esc(r.sub)}</span>` },
      { key: "inc", label: "Reddito", value: inc, text: (r) => money(inc(r)) },
      { key: "home", label: "Casa €/m²", value: (r) => r.v.home_value, text: (r) => eurM2(r.v.home_value) },
      { key: "ratio", label: "m²", value: (r) => ratioOf(r), html: (r) => fin(ratioOf(r)) ? `<span class="dot" style="background:${ratioColor(ratioOf(r))}"></span>${int(ratioOf(r))} m²` : "–" },
    ],
    sort: { key: "ratio", dir: "asc" },
    onHover: (r) => { link.hover(r ? rowsHighlight(lv(), [r]) : null); scatter.setHot(r ? r.key : null); },
    onClick: (r) => lv().focus(r),
  });
  function drawAfford() {
    clearSel();
    const rows = lv().rows.filter((r) => fin(ratioOf(r)));
    scatter.update({
      points: rows.map((r) => ({ key: r.key, x: inc(r), y: r.v.home_value, s: r.v.population, c: ratioOf(r), label: r.name, sub: r.sub, row: r })),
      labels: topBy(rows, (r) => r.v.population, { n: 6 }).map((x) => x.r.key),
    });
    affTable.setRows(rows);
    if (!rows.length) selInfo.innerHTML = `<p class="adv-empty">Nessun dato: per questo livello mancano valori delle case o redditi.</p>`;
  }
  drawAfford();

  // --- poverty --------------------------------------------------------------------------------------------------
  let povHist = null;
  if (counties) {
    const pBody = section(el, { title: "Redditi bassi", note: "Comuni per quota di contribuenti che dichiarano meno di 10.000 € l'anno (MEF). Non è un tasso di povertà, che per comune non esiste: conta il reddito dichiarato di ogni contribuente, non della famiglia, ed è alto anche dove molti lavorano in Svizzera (frontalieri) o part-time. Passa su una barra per evidenziare quei comuni; la tabella li elenca tutti." });
    const pCtl = document.createElement("div");
    pCtl.className = "adv-row";
    pBody.appendChild(pCtl);
    const lb = lensButton(app, "poverty", "Lente redditi bassi");
    if (lb) pCtl.appendChild(lb);
    const pHost = document.createElement("div");
    pBody.appendChild(pHost);
    const usPov = (() => {
      let a = 0, w = 0;
      for (const r of counties.rows) if (fin(r.v.poverty) && fin(r.v.population)) { a += r.v.poverty * r.v.population; w += r.v.population; }
      return w ? a / w : null;
    })();
    povHist = histogram(pHost, {
      values: counties.rows.map((r) => ({ key: r.key, v: r.v.poverty, w: r.v.population })), bins: 30, domain: [0, 0.6], height: 120,
      fmt: (v) => fmtShort("pct", v), unitLabel: "comuni", label: "Istogramma della quota di redditi bassi dei comuni",
      colorOf: (_, t) => colorScale({ type: "seq", domain: [0, 1], ramp: RAMPS.heat })(t),
      markers: fin(usPov) ? [{ v: usPov, label: `Italia ${pct(usPov)}` }] : [],
      onHover: (bin) => link.hover(bin ? rowsHighlight(counties, bin.keys.map((k) => counties.byKey.get(k)), { dim: true }) : null),
    });
    const povTable = createTable(pBody, {
      caption: "Contribuenti sotto 10.000 € per comune", rank: true, maxHeight: 240, rows: counties.rows.filter((r) => fin(r.v.poverty)), search: "Cerca un comune",
      columns: [
        { key: "name", label: "Comune", align: "l", value: (r) => r.name, html: (r) => `${esc(r.name)} <span class="sub">${esc(r.sub)}</span>` },
        { key: "population", label: "Abitanti", value: (r) => r.v.population, text: (r) => count3(r.v.population) },
        { key: "poverty", label: "Sotto 10k €", value: (r) => r.v.poverty, text: (r) => pct(r.v.poverty), bar: { max: 0.7, color: "rgba(232,119,74,.4)" } },
        { key: "income", label: "Reddito", value: (r) => r.v.income, text: (r) => money(r.v.income) },
      ],
      sort: { key: "poverty", dir: "desc" },
      onHover: (r) => link.hover(r ? rowsHighlight(counties, [r]) : null),
      onClick: (r) => counties.focus(r),
    });
    ctx.cleanup(() => povTable.destroy());
  }

  // --- rent -----------------------------------------------------------------------------------------------------
  const rBody = section(el, { title: "Affitti per città", note: `Canone mensile delle abitazioni civili in € per m² (quotazioni OMI, punto medio di ogni zona pesato sui residenti), per le città con più di ${count3(METRO_MIN)} abitanti. Per 70 m² basta moltiplicare per 70.` });
  const rentRows = (list) => list.map((x) => ({ key: x.r.key, label: x.r.name, sub: fin(x.r.v.median_income) && x.v > 0 ? `70 m² ≈ ${pct((x.v * 70 * 12) / x.r.v.median_income, 0)} del reddito medio` : "", value: x.v, text: eurM2Month(x.v), row: x.r }));
  const rOpts = { onHover: (r) => link.hover(r ? rowsHighlight(metros, [r.row]) : null), onClick: (r) => metros.focus(r.row) };
  const hi = topBy(metros.rows, (r) => r.v.median_rent, { n: 10, min: METRO_MIN });
  const lo = topBy(metros.rows, (r) => r.v.median_rent, { n: 5, min: METRO_MIN, asc: true });
  const rmax = Math.max(...hi.map((x) => x.v));
  rBody.insertAdjacentHTML("beforeend", `<h4 class="adv-h4">Più cari</h4>`);
  barList(rBody, { ...rOpts, rows: rentRows(hi), max: rmax, ariaLabel: "Affitti più cari" });
  rBody.insertAdjacentHTML("beforeend", `<h4 class="adv-h4">Più economici</h4>`);
  barList(rBody, { ...rOpts, rows: rentRows(lo), max: rmax, ariaLabel: "Affitti più economici" });
  if (!hi.length) rBody.insertAdjacentHTML("beforeend", `<p class="adv-empty">Nessun dato sugli affitti per queste città.</p>`);

  // --- unemployment ---------------------------------------------------------------------------------------------
  const uBody = section(el, { title: "Disoccupazione (censimento)", note: `Disoccupati ÷ forze di lavoro, residenti di 15 anni e più, censimento permanente ISTAT: l'unica fonte per ogni comune (stime).${data.lfs ? ` Il tasso nazionale ufficiale dell'indagine sulle forze di lavoro ${data.lfs.year} (15-74 anni) è ${pct(data.lfs.rate)}: una misura diversa.` : ""} Città con più di ${count3(BIG_METRO)} abitanti.` });
  const uHost = document.createElement("div");
  let uLevel = "states";
  segmented(uBody, { label: "Aree", value: uLevel, options: [{ value: "states", label: "Regioni" }, { value: "metros", label: "Grandi città" }], onChange: (v) => { uLevel = v; drawU(); } });
  uBody.appendChild(uHost);
  function drawU() {
    uHost.innerHTML = "";
    const lvU = uLevel === "states" ? states : metros;
    const min = uLevel === "states" ? 0 : BIG_METRO;
    const high = topBy(lvU.rows, (r) => r.v.unemployment, { n: 8, min });
    const low = topBy(lvU.rows, (r) => r.v.unemployment, { n: 8, min, asc: true });
    const max = Math.max(...high.map((x) => x.v));
    const mk = (list) => list.map((x) => ({ key: x.r.key, label: x.r.name, sub: uLevel === "metros" ? x.r.sub : "", value: x.v, text: pct(x.v), tone: x.v > n.unemployment * 1.03 ? "bad" : x.v < n.unemployment * 0.97 ? "good" : null, row: x.r }));
    const o = { max, onHover: (r) => link.hover(r ? rowsHighlight(lvU, [r.row]) : null), onClick: (r) => lvU.focus(r.row) };
    uHost.insertAdjacentHTML("beforeend", `<h4 class="adv-h4">Più alta</h4>`);
    barList(uHost, { ...o, rows: mk(high) });
    if (!high.length) uHost.insertAdjacentHTML("beforeend", `<p class="adv-empty">Nessun dato sulla disoccupazione a questo livello.</p>`);
    uHost.insertAdjacentHTML("beforeend", `<h4 class="adv-h4">Più bassa</h4>`);
    barList(uHost, { ...o, rows: mk(low) });
  }
  drawU();

  el.insertAdjacentHTML("beforeend", sourcesHtml(data, ["mef_redditi", "ade_omi", "istat_sezioni", "istat_lavoro", "eurostat_disoccupazione"], [
    "Il reddito è il reddito complessivo IRPEF medio per contribuente (MEF): medio e non mediano, di persone e non di famiglie, ed esclude i redditi esenti e quelli tassati a parte.",
    "Case e affitti sono quotazioni OMI dell'Agenzia delle Entrate in € al m² (abitazioni civili in stato normale): indicazioni di massima, non prezzi di compravendita né perizie. Il valore di un comune è la media delle sue zone pesata sui residenti.",
    "«Redditi bassi» è la quota di contribuenti sotto 10.000 € dichiarati, non un tasso di povertà: è alta anche dove molti lavorano oltre confine.",
    "La disoccupazione è quella del censimento permanente (stime, incerte nei comuni piccoli); il tasso ufficiale dell'indagine sulle forze di lavoro è una misura diversa.",
    ...(data.countiesOffMap ? [`${int(data.countiesOffMap)} dei comuni più piccoli sono più piccoli di un esagono, quindi selezionarli non evidenzia nulla sulla mappa.`] : []),
  ]));

  return {
    onMapHover(h) {
      const l = lv();
      const r = h.cell >= 0 ? l.rowAtCell(h.cell) : null;
      scatter.setHot(r ? r.key : null);
      affTable.setHot(r ? r.key : null);
      if (povHist && counties) {
        const c = h.cell >= 0 ? counties.rowAtCell(h.cell) : null;
        povHist.setHot(c ? povHist.binOf(c.v.poverty)?.i ?? null : null);
      }
    },
    onEscape() {
      if (scatter.selected) { clearSel(); return true; }
      return false;
    },
  };
}
