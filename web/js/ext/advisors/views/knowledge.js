// Consigliere Conoscenza: laureati e resa Scienza. (La banda larga dell'originale non ha una fonte comunale italiana.)
import { esc, fin, ratio, colorScale, robustDomain, RAMPS } from "../core/util.js";
import { money, pct, int, count3, fmtShort } from "../core/fmt.js";
import { fx } from "../../../format.js";
import { barList, histogram, rampLegend } from "../core/charts.js";
import { createTable } from "../core/table.js";
import { createScatter } from "../core/scatter.js";
import { section, tiles, segmented, mapPicker, frameBtn, sourcesHtml, topBy } from "../core/view.js";
import { rowsHighlight } from "../core/data.js";
import { scienceLens } from "../core/lenses.js";
import { jobsTotal } from "../../../jobs.js";

const METRO_MIN = 100000; // Italy: 106 of 107 provinces (usaciv: 250k US metros)

export function mount(ctx) {
  const { app, data, el, link } = ctx;
  const n = data.nat;
  const nation = app.data.nation;
  const { metros, counties } = data.levels;
  const sci = nation.yields?.find((y) => y.key === "science");
  const usSci = n.yields?.science;
  const usShare = ratio(usSci, jobsTotal(n));
  const wavg = (k) => {
    if (!counties) return null;
    let a = 0, w = 0;
    for (const r of counties.rows) if (fin(r.v[k]) && fin(r.v.population)) { a += r.v[k] * r.v.population; w += r.v.population; }
    return w ? a / w : null;
  };

  el.insertAdjacentHTML("beforeend", tiles([
    { label: "Addetti alla Scienza", value: count3(usSci), sub: `${pct(usShare)} dei posti di lavoro`, color: sci?.color },
    { label: "Laureati", value: pct(wavg("bachelors")), sub: "adulti 25+, laurea o superiore" },
  ]));

  // --- la mappa: laureati di default (asse x del grafico), oppure la quota della resa Scienza per città ----------------
  const mapRow = document.createElement("div");
  mapRow.className = "adv-sec adv-mapsec";
  el.appendChild(mapRow);
  const picker = mapPicker(ctx, mapRow, {
    value: counties ? "bachelors" : "science",
    options: [
      ...(counties ? [{ value: "bachelors", label: "Laureati", lens: () => "bachelors" }] : []),
      { value: "science", label: "Lavori scientifici", lens: () => scienceLens(data) },
      { value: "terrain", label: "Rilievo", lens: () => null },
    ],
  });

  // --- science yield --------------------------------------------------------------------------------------------
  const sBody = section(el, { title: "La resa Scienza", note: `${esc(sci?.description || "Addetti a servizi professionali, scientifici e tecnici e all'informazione.")} Per la classifica per quota si considerano le città con più di ${count3(METRO_MIN)} abitanti.` });
  const sHost = document.createElement("div");
  let mode = "share";
  segmented(sBody, { label: "Ordina per", value: mode, options: [{ value: "share", label: "Quota di addetti" }, { value: "abs", label: "Più addetti" }], onChange: (v) => { mode = v; drawSci(); } });
  const sMap = document.createElement("button");
  sMap.type = "button";
  sMap.className = "adv-mini";
  sMap.textContent = "Colora la mappa per lavori scientifici";
  sMap.addEventListener("click", () => picker.set("science"));
  sBody.querySelector(".adv-seg")?.after(sMap);
  sBody.appendChild(sHost);
  const share = (r) => ratio(r.v.y_science, r.v.jobs_total);
  function drawSci() {
    sHost.innerHTML = "";
    const list = mode === "abs" ? topBy(metros.rows, (r) => r.v.y_science, { n: 12 }) : topBy(metros.rows, share, { n: 12, min: METRO_MIN });
    barList(sHost, {
      rank: true, ariaLabel: "Città in testa per Scienza",
      rows: list.map((x) => ({ key: x.r.key, label: x.r.name, sub: mode === "abs" ? pct(share(x.r)) : `×${fx(share(x.r) / usShare, 2)} Italia`, value: x.v, text: mode === "abs" ? count3(x.v) : pct(x.v), color: sci?.color, row: x.r })),
      onHover: (r) => link.hover(r ? rowsHighlight(metros, [r.row]) : null),
      onClick: (r) => metros.focus(r.row),
    });
  }
  drawSci();

  if (!counties) {
    el.insertAdjacentHTML("beforeend", `<p class="adv-empty pad">I dati dei comuni non sono disponibili, quindi mancano i grafici sui comuni.</p>`);
    el.insertAdjacentHTML("beforeend", sourcesHtml(data, ["istat_asia"], []));
    return {};
  }

  // --- degrees vs income ----------------------------------------------------------------------------------------
  const dBody = section(el, { title: "Laurea e reddito", note: "Quota di adulti (25 anni e più) con una laurea rispetto al reddito medio per contribuente; colore = età mediana. Trascina per selezionare; passa sulla mappa per trovare un luogo." });
  const dCtl = document.createElement("div");
  dCtl.className = "adv-row";
  dBody.appendChild(dCtl);
  let level = "counties";
  segmented(dCtl, { label: "Luoghi", value: level, options: [{ value: "counties", label: "Comuni" }, { value: "metros", label: "Città" }], onChange: (v) => { level = v; drawDeg(); } });
  const lv = () => data.levels[level];
  const inc = (r) => (level === "counties" ? r.v.income : r.v.median_income);
  const bbDom = robustDomain(lv().rows.map((r) => r.v.median_age), 0.02) || [40, 55];
  const bbColor = colorScale({ type: "seq", domain: bbDom, ramp: RAMPS.seq });
  const scatter = createScatter(dBody, {
    height: 300, points: [],
    x: { label: "Adulti laureati", fmt: (v) => fmtShort("pct", v) },
    y: { label: "Reddito medio per contribuente", fmt: money, log: true },
    size: { label: "Popolazione", fmt: count3, max: 14, min: 1.4 },
    color: (c) => bbColor(c), colorLabel: "Età mediana", colorFmt: (v) => `${fx(+v, 1)} anni`,
    onHover: (p) => link.hover(p ? rowsHighlight(lv(), [p.row]) : null),
    onClick: (p) => lv().focus(p.row),
    onBrush: (set) => {
      const sel = set ? lv().rows.filter((r) => set.has(r.key)) : [];
      link.base(sel.length ? rowsHighlight(lv(), sel, { dim: true }) : null, { frame: sel.length > 1 });
      selInfo.innerHTML = sel.length ? `<b>${int(sel.length)}</b> ${level === "counties" ? "comuni" : "città"} · ${count3(sel.reduce((a, r) => a + (r.v.population || 0), 0))} abitanti ${frameBtn()}<button type="button" class="adv-mini" data-clear>Azzera</button>` : "";
    },
  });
  dBody.insertAdjacentHTML("beforeend", rampLegend({ ramp: RAMPS.seq, domain: bbDom, fmt: (v) => `${fx(+v, 0)}`, label: "Età mediana, anni" }));
  const selInfo = document.createElement("div");
  selInfo.className = "adv-brushinfo";
  dBody.appendChild(selInfo);
  const clearSel = () => { scatter.setSelected(null); link.base(null); selInfo.innerHTML = ""; };
  selInfo.addEventListener("click", (e) => { if (e.target.closest("[data-clear]")) clearSel(); });
  function drawDeg() {
    clearSel();
    const rows = lv().rows;
    scatter.update({
      points: rows.map((r) => ({ key: r.key, x: r.v.bachelors, y: inc(r), s: r.v.population, c: r.v.median_age, label: r.name, sub: r.sub, row: r })),
      labels: topBy(rows, (r) => r.v.population, { n: 6 }).map((x) => x.r.key),
    });
  }
  drawDeg();

  // --- laureati nei comuni ---------------------------------------------------------------------------------------
  const bBody = section(el, { title: "I laureati nei comuni", note: "Comuni per quota di residenti di 25 anni e più con un titolo terziario (laurea, laurea magistrale, dottorato). Passa su una barra per evidenziare quei comuni." });
  const bHost = document.createElement("div");
  bBody.appendChild(bHost);
  const bbHist = histogram(bHost, {
    values: counties.rows.map((r) => ({ key: r.key, v: r.v.bachelors, w: r.v.population })), bins: 30, domain: [0, 0.4], height: 120,
    fmt: (v) => fmtShort("pct", v), unitLabel: "comuni", label: "Istogramma della quota di laureati nei comuni",
    colorOf: (_, t) => colorScale({ type: "seq", domain: [0, 1], ramp: RAMPS.seq })(t),
    onHover: (bin) => link.hover(bin ? rowsHighlight(counties, bin.keys.map((k) => counties.byKey.get(k)), { dim: true }) : null),
  });
  createTable(bBody, {
    caption: "Laureati nei comuni", rank: true, maxHeight: 240, search: "Cerca un comune",
    rows: counties.rows.filter((r) => fin(r.v.bachelors)),
    columns: [
      { key: "name", label: "Comune", align: "l", value: (r) => r.name, html: (r) => `${esc(r.name)} <span class="sub">${esc(r.sub)}</span>` },
      { key: "population", label: "Abitanti", value: (r) => r.v.population, text: (r) => count3(r.v.population) },
      { key: "bachelors", label: "Laureati", value: (r) => r.v.bachelors, text: (r) => pct(r.v.bachelors), bar: { max: 0.5, color: "rgba(74,134,214,.4)" } },
      { key: "income", label: "Reddito", value: (r) => r.v.income, text: (r) => money(r.v.income) },
    ],
    sort: { key: "bachelors", dir: "desc" },
    onHover: (r) => link.hover(r ? rowsHighlight(counties, [r]) : null),
    onClick: (r) => counties.focus(r),
  });

  el.insertAdjacentHTML("beforeend", sourcesHtml(data, ["istat_asia", "istat_istruzione", "mef_redditi", "istat_popolazione"], [
    "Gli addetti alla Scienza (registro ASIA, sezioni J e M) sono contati dove lavorano, cioè dove sta l'unità locale dell'impresa, e riguardano interi settori: la segretaria di uno studio legale conta, il ricercatore di un ospedale pubblico no.",
    "I laureati sono stime comunali del censimento permanente ISTAT 2024; i valori delle città sono aggregati dei loro comuni, pesati per popolazione.",
    "La mappa dei lavori scientifici colora ogni provincia o città metropolitana con la sua quota: i comuni della stessa provincia hanno lo stesso colore.",
    ...(data.countiesOffMap ? [`${int(data.countiesOffMap)} dei comuni più piccoli sono più piccoli di un esagono, quindi selezionarli non evidenzia nulla sulla mappa.`] : []),
  ]));

  return {
    onMapHover(h) {
      const r = h.cell >= 0 ? lv().rowAtCell(h.cell) : null;
      scatter.setHot(r ? r.key : null);
      const c = h.cell >= 0 ? counties.rowAtCell(h.cell) : null;
      bbHist.setHot(c ? bbHist.binOf(c.v.bachelors)?.i ?? null : null);
    },
    onEscape() {
      if (scatter.selected) { clearSel(); return true; }
      return false;
    },
  };
}
