// Consigliere Persone: popolazione, crescita, densità, età e immigrazione.
import { esc, fin, colorScale, robustDomain, RAMPS } from "../core/util.js";
import { pct, int, signedPct, count3, fmtShort, fmtValue } from "../core/fmt.js";
import { barList, histogram, rampLegend } from "../core/charts.js";
import { createScatter } from "../core/scatter.js";
import { section, tiles, segmented, mapPicker, frameBtn, sourcesHtml, topBy } from "../core/view.js";
import { rowsHighlight } from "../core/data.js";
import { growthLens } from "../core/lenses.js";

const METRO_MIN = 100000; // Italy: 106 of 107 provinces (usaciv: 250k US metros)

export function mount(ctx) {
  const { app, data, el, link } = ctx;
  const n = data.nat;
  const { states, metros, counties } = data.levels;
  const yrs = n.growth_years || [];

  el.insertAdjacentHTML("beforeend", tiles([
    { label: "Residenti", value: count3(n.population), sub: data.vintage },
    { label: `Crescita ${yrs.join("–")}`, value: signedPct(n.growth, 2), sub: "stime ISTAT" },
    { label: "Province e città metropolitane", value: int(metros.rows.length), sub: counties ? `${int(counties.rows.length)} comuni` : "" },
  ]));

  // --- the map: growth by default, so the map tells the same story as the first chart ---------------------------
  let gLevel = "metros";
  const mapRow = document.createElement("div");
  mapRow.className = "adv-sec adv-mapsec";
  el.appendChild(mapRow);
  const lensOpt = (value, label, id) => ({ value, label, lens: () => id });
  const picker = mapPicker(ctx, mapRow, {
    value: "growth",
    options: [
      { value: "growth", label: "Crescita", lens: () => growthLens(data, gLevel) },
      ...(counties ? [lensOpt("density", "Densità", "density"), lensOpt("age", "Età", "age"), lensOpt("foreign_born", "Stranieri", "foreign_born")] : []),
      { value: "terrain", label: "Rilievo", lens: () => null },
    ],
  });

  // --- growth ---------------------------------------------------------------------------------------------------
  const gBody = section(el, { title: "Chi cresce e chi si spopola", note: `Variazione della popolazione ${yrs.join("–")} secondo le stime ISTAT, sui confini attuali. Città con più di ${count3(METRO_MIN)} abitanti.` });
  const gHost = document.createElement("div");
  segmented(gBody, { label: "Aree", value: gLevel, options: [{ value: "metros", label: "Città" }, { value: "states", label: "Regioni" }], onChange: (v) => { gLevel = v; drawGrowth(); if (picker.value === "growth") picker.refresh(); } });
  gBody.appendChild(gHost);
  function drawGrowth() {
    gHost.innerHTML = "";
    const lv = gLevel === "metros" ? metros : states;
    const min = gLevel === "metros" ? METRO_MIN : 0;
    const fast = topBy(lv.rows, (r) => r.v.growth, { n: 8, min });
    const slow = topBy(lv.rows, (r) => r.v.growth, { n: 8, min, asc: true });
    const max = Math.max(...[...fast, ...slow].map((x) => Math.abs(x.v)));
    const mk = (list) => list.map((x) => ({ key: x.r.key, label: x.r.name, sub: gLevel === "metros" ? x.r.sub : "", value: x.v, text: signedPct(x.v), tone: x.v >= 0 ? "good" : "bad", row: x.r }));
    const opts = {
      diverging: true, max,
      onHover: (r) => link.hover(r ? rowsHighlight(lv, [r.row]) : null),
      onClick: (r) => lv.focus(r.row),
    };
    gHost.insertAdjacentHTML("beforeend", `<h4 class="adv-h4">Crescita più rapida</h4>`);
    barList(gHost, { ...opts, rows: mk(fast), ariaLabel: "Crescita più rapida" });
    gHost.insertAdjacentHTML("beforeend", `<h4 class="adv-h4">${slow.every((x) => x.v < 0) ? "In calo" : "Crescita più lenta"}</h4>`);
    barList(gHost, { ...opts, rows: mk(slow), ariaLabel: "Crescita più lenta" });
  }
  drawGrowth();

  if (!counties) {
    el.insertAdjacentHTML("beforeend", `<p class="adv-empty pad">I dati dei comuni non sono disponibili, quindi mancano i grafici sui comuni.</p>`);
    el.insertAdjacentHTML("beforeend", sourcesHtml(data, ["istat_popolazione", "istat_stranieri"], []));
    return {};
  }

  // --- density --------------------------------------------------------------------------------------------------
  const dBody = section(el, { title: "Quanto è affollato", note: "Comuni per abitanti per km² (scala logaritmica). Passa a <i>abitanti</i> per pesare ogni comune in base alla sua popolazione: la maggior parte degli italiani vive nella coda dei comuni densi. Passa su una barra per vedere quei comuni; cliccala per tenerli evidenziati." });
  const dCtl = document.createElement("div");
  dCtl.className = "adv-row";
  dBody.appendChild(dCtl);
  let weighted = false, pinnedBin = null;
  segmented(dCtl, { label: "Conta", value: "counties", options: [{ value: "counties", label: "Comuni" }, { value: "people", label: "Abitanti" }], onChange: (v) => { weighted = v === "people"; drawHist(); } });
  const dLens = document.createElement("button");
  dLens.type = "button";
  dLens.className = "adv-mini";
  dLens.textContent = "Colora la mappa per densità";
  dLens.addEventListener("click", () => picker.set("density"));
  dCtl.appendChild(dLens);
  const histHost = document.createElement("div");
  dBody.appendChild(histHost);
  const binInfo = document.createElement("div");
  binInfo.className = "adv-brushinfo";
  dBody.appendChild(binInfo);
  let hist = null;
  const usDensity = counties.rows.reduce((a, r) => a + (r.v.population || 0), 0) / counties.rows.reduce((a, r) => a + (r.v.land_km2 || 0), 0);
  const cByKey = counties.byKey;
  const densRamp = RAMPS.heat;
  function drawHist() {
    histHost.innerHTML = "";
    const vals = counties.rows.map((r) => ({ key: r.key, v: r.v.density, w: r.v.population }));
    const dom = [0.3, 30000];
    hist = histogram(histHost, {
      values: vals, log: true, bins: 30, domain: dom, weighted, height: 130,
      fmt: (v) => fmtShort("float", v), unitLabel: "comuni", weightFmt: (w) => `${count3(w)} abitanti`,
      label: "Istogramma della densità di popolazione dei comuni",
      colorOf: (_, t) => colorScale({ type: "seq", domain: [0, 1], ramp: densRamp })(t),
      markers: [{ v: usDensity, label: "Media italiana" }],
      onHover: (bin) => link.hover(bin ? rowsHighlight(counties, bin.keys.map((k) => cByKey.get(k)), { dim: true }) : null),
      onClick: (bin) => {
        pinnedBin = pinnedBin === bin.i ? null : bin.i;
        const rows = pinnedBin != null ? bin.keys.map((k) => cByKey.get(k)) : [];
        link.base(rows.length ? rowsHighlight(counties, rows, { dim: true }) : null, { frame: rows.length > 1 });
        binInfo.innerHTML = rows.length ? `<b>${int(rows.length)}</b> comuni con ${fmtShort("float", bin.x0)}–${fmtShort("float", bin.x1)} abitanti/km² · ${count3(rows.reduce((a, r) => a + (r.v.population || 0), 0))} abitanti ${frameBtn()}<button type="button" class="adv-mini" data-clear>Azzera</button>` : "";
      },
    });
  }
  binInfo.addEventListener("click", (e) => { if (e.target.closest("[data-clear]")) { pinnedBin = null; link.base(null); binInfo.innerHTML = ""; } });
  drawHist();

  // --- age and foreign-born -------------------------------------------------------------------------------------
  const aBody = section(el, { title: "Età e immigrazione", note: "Ogni punto è un comune: età mediana in orizzontale, quota di stranieri (cittadinanza) in verticale, dimensione = popolazione, colore = densità. Trascina un rettangolo per selezionare dei comuni: si illuminano sulla mappa. Passa sulla mappa per trovare un comune qui." });
  const aCtl = document.createElement("div");
  aCtl.className = "adv-row";
  aBody.appendChild(aCtl);
  aCtl.innerHTML = `<span class="adv-note">Colora la mappa per</span><button type="button" class="adv-mini" data-map="age">età mediana</button><button type="button" class="adv-mini" data-map="foreign_born">stranieri</button>`;
  aCtl.addEventListener("click", (e) => { const v = e.target.closest("[data-map]")?.dataset.map; if (v) picker.set(v); });
  const dDom = robustDomain(counties.rows.map((r) => r.v.density), 0.02, true) || [1, 2000];
  const dColor = colorScale({ type: "seq", domain: dDom, log: true, ramp: RAMPS.heat });
  const big = topBy(counties.rows, (r) => r.v.population, { n: 6 }).map((x) => x.r.key);
  const scatter = createScatter(aBody, {
    height: 310,
    points: counties.rows.map((r) => ({ key: r.key, x: r.v.median_age, y: r.v.foreign_born, s: r.v.population, c: r.v.density, label: r.name, sub: r.sub, row: r })),
    x: { label: "Età mediana", fmt: (v) => String(+v.toFixed(0)) },
    y: { label: "Stranieri", fmt: (v) => fmtShort("pct", v) },
    size: { label: "Popolazione", fmt: count3, max: 14, min: 1.4 },
    color: (c) => dColor(c), colorLabel: "Densità", colorFmt: (v) => `${fmtValue("float", v)} /km²`,
    labels: big,
    refX: fin(medianOf(counties.rows, "median_age")) ? [{ v: medianOf(counties.rows, "median_age"), label: "comune mediano" }] : [],
    onHover: (p) => link.hover(p ? rowsHighlight(counties, [p.row]) : null),
    onClick: (p) => counties.focus(p.row),
    onBrush: (set) => {
      const sel = set ? counties.rows.filter((r) => set.has(r.key)) : [];
      link.base(sel.length ? rowsHighlight(counties, sel, { dim: true }) : null, { frame: sel.length > 1 });
      selInfo.innerHTML = sel.length ? selSummary(sel) : "";
    },
  });
  aBody.insertAdjacentHTML("beforeend", rampLegend({ ramp: RAMPS.heat, domain: dDom, log: true, fmt: (v) => fmtShort("float", v), label: "Abitanti per km²" }));
  const selInfo = document.createElement("div");
  selInfo.className = "adv-brushinfo";
  aBody.appendChild(selInfo);
  function selSummary(sel) {
    const pop = sel.reduce((a, r) => a + (r.v.population || 0), 0);
    const top = [...sel].sort((a, b) => (b.v.population || 0) - (a.v.population || 0)).slice(0, 5);
    return `<b>${int(sel.length)}</b> comuni · ${count3(pop)} abitanti (${pct(pop / n.population)} dell'Italia)<br><span class="sub">Più grandi: ${top.map((r) => `${esc(r.name)}, ${esc(r.sub)}`).join(" · ")}</span> ${frameBtn()}<button type="button" class="adv-mini" data-clear>Azzera</button>`;
  }
  selInfo.addEventListener("click", (e) => { if (e.target.closest("[data-clear]")) { scatter.setSelected(null); link.base(null); selInfo.innerHTML = ""; } });

  el.insertAdjacentHTML("beforeend", sourcesHtml(data, ["istat_popolazione", "istat_stranieri", "istat_confini"], [
    "La mappa della crescita colora province e città metropolitane in base alla loro variazione; gli esagoni grigi ne sono fuori. Passa il grafico a Regioni per colorare ogni esagono in base alla sua regione.",
    "La crescita confronta i residenti ISTAT al 1° gennaio 2021 e al 1° gennaio 2025 sui confini comunali di oggi (i comuni fusi nel frattempo sono sommati).",
    "Gli stranieri sono i residenti con cittadinanza straniera, non chi è nato all'estero.",
    "Il punto di un comune mostra la sua età mediana; la mediana di un gruppo di comuni non è la media delle loro mediane.",
    ...(data.countiesOffMap ? [`${int(data.countiesOffMap)} dei comuni più piccoli sono più piccoli di un esagono, quindi selezionarli non evidenzia nulla sulla mappa.`] : []),
  ]));

  return {
    onMapHover(h) {
      const r = h.cell >= 0 ? counties.rowAtCell(h.cell) : null;
      scatter.setHot(r ? r.key : null);
      hist?.setHot(r ? hist.binOf(r.v.density)?.i ?? null : null);
    },
    onEscape() {
      if (scatter.selected || pinnedBin != null) {
        scatter.setSelected(null); pinnedBin = null; link.base(null); selInfo.innerHTML = ""; binInfo.innerHTML = "";
        return true;
      }
      return false;
    },
  };
}

function medianOf(rows, k) {
  const s = rows.map((r) => r.v[k]).filter(fin).sort((a, b) => a - b);
  return s.length ? s[Math.floor(s.length / 2)] : null;
}
