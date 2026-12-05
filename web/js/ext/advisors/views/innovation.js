// Consigliere Innovazione: startup e PMI innovative del Registro delle imprese (solo conteggi, mai un'impresa).
// Classifiche per provincia e per regione, quote a prevalenza femminile e giovanile, specializzazione delle startup,
// laureati contro imprese innovative.
import { esc, fin, ratio, colorScale, robustDomain, RAMPS } from "../core/util.js";
import { pct, int, count3, fmtShort } from "../core/fmt.js";
import { fx } from "../../../format.js";
import { barList, rampLegend } from "../core/charts.js";
import { createTable } from "../core/table.js";
import { createScatter } from "../core/scatter.js";
import { section, tiles, segmented, mapPicker, frameBtn, sourcesHtml, topBy } from "../core/view.js";
import { rowsHighlight } from "../core/data.js";

const COLOR = "#13a39a";
const FEMALE = "#e08a6d";
const YOUNG = "#7fb6e8";
const SHARE_MIN = 50; // imprese innovative: sotto questa soglia una quota cambia di molti punti con una sola impresa
const LEVELS = [{ value: "metros", label: "Province" }, { value: "states", label: "Regioni" }];

export function mount(ctx) {
  const { app, data, el, link } = ctx;
  const n = data.nat;
  const note = app.data.nation?.innov_note || {};
  const minPop = note.rate_min_pop || 10000;
  const { counties } = data.levels;
  const per10k = (v) => (fin(v) ? fx(v, v >= 10 ? 1 : 2) : "–");
  const natRate = n.innov_per10k;
  const natFemale = ratio(n.innov_female, n.innov);
  const natYoung = ratio(n.innov_young, n.innov);
  // quota italiana di laureati: media dei comuni pesata sui residenti (come nel consigliere Conoscenza)
  const natBach = (() => {
    if (!counties) return null;
    let a = 0, w = 0;
    for (const r of counties.rows) if (fin(r.v.bachelors) && fin(r.v.population)) { a += r.v.bachelors * r.v.population; w += r.v.population; }
    return w ? a / w : null;
  })();

  el.insertAdjacentHTML("beforeend", tiles([
    { label: "Imprese innovative", value: int(n.innov), sub: `${int(n.startups)} startup · ${int(n.pmi)} PMI`, color: COLOR },
    { label: "Ogni 10.000 abitanti", value: per10k(natRate), sub: "media italiana", color: COLOR },
    { label: "Incubatori certificati", value: int(n.incubators), sub: "contati a parte" },
  ]));

  // --- la mappa: imprese innovative per provincia (la lente), oppure i laureati (l'asse x del grafico) ------------
  const mapRow = document.createElement("div");
  mapRow.className = "adv-sec adv-mapsec";
  el.appendChild(mapRow);
  mapPicker(ctx, mapRow, {
    value: "startups",
    options: [
      { value: "startups", label: "Imprese innovative", lens: () => "startups" },
      ...(counties ? [{ value: "bachelors", label: "Laureati", lens: () => "bachelors" }] : []),
      { value: "terrain", label: "Rilievo", lens: () => null },
    ],
  });

  // --- classifiche -------------------------------------------------------------------------------------------------
  const rBody = section(el, { title: "Le classifiche", note: "Startup e PMI innovative con sede legale nell'area, in totale oppure ogni 10.000 abitanti. Passa su una riga per trovarla sulla mappa, clicca per andarci." });
  const rCtl = document.createElement("div");
  rCtl.className = "adv-row";
  rBody.appendChild(rCtl);
  let rLevel = "metros", rMode = "rate";
  segmented(rCtl, { label: "Luoghi", value: rLevel, options: LEVELS, onChange: (v) => { rLevel = v; drawRank(); } });
  segmented(rCtl, { label: "Ordina per", value: rMode, options: [{ value: "rate", label: "Ogni 10.000 ab." }, { value: "abs", label: "Totale" }], onChange: (v) => { rMode = v; drawRank(); } });
  const rHost = document.createElement("div");
  rBody.appendChild(rHost);
  const tHost = document.createElement("div");
  rBody.appendChild(tHost);
  let bars = null;
  function drawRank() {
    rHost.innerHTML = "";
    tHost.innerHTML = "";
    const lv = data.levels[rLevel];
    const f = rMode === "abs" ? (r) => r.v.innov : (r) => r.v.innov_per10k;
    const list = topBy(lv.rows, f, { n: 12 });
    bars = barList(rHost, {
      rank: true, ariaLabel: `${rLevel === "metros" ? "Province" : "Regioni"} in testa per imprese innovative`,
      rows: list.map((x) => ({
        key: x.r.key, label: x.r.name, row: x.r, value: x.v, color: COLOR,
        text: rMode === "abs" ? int(x.v) : per10k(x.v),
        sub: rMode === "abs" ? `${per10k(x.r.v.innov_per10k)} ogni 10.000` : `${int(x.r.v.innov)} imprese · ×${fx(x.v / natRate, 1)} Italia`,
      })),
      onHover: (r) => link.hover(r ? rowsHighlight(lv, [r.row]) : null),
      onClick: (r) => lv.focus(r.row),
    });
    createTable(tHost, {
      caption: `Imprese innovative per ${rLevel === "metros" ? "provincia" : "regione"}`, rank: true, maxHeight: 260,
      search: rLevel === "metros" ? "Cerca una provincia" : "Cerca una regione",
      rows: lv.rows.filter((r) => fin(r.v.innov)),
      columns: [
        { key: "name", label: rLevel === "metros" ? "Provincia" : "Regione", align: "l", value: (r) => r.name, html: (r) => esc(r.name) },
        { key: "innov", label: "Imprese", value: (r) => r.v.innov, text: (r) => int(r.v.innov) },
        { key: "innov_per10k", label: "Ogni 10k", value: (r) => r.v.innov_per10k, text: (r) => per10k(r.v.innov_per10k), bar: { max: Math.max(...lv.rows.map((r) => r.v.innov_per10k || 0)), color: "rgba(19,163,154,.4)" } },
        { key: "startups", label: "Startup", value: (r) => r.v.startups, text: (r) => int(r.v.startups) },
        { key: "pmi", label: "PMI", value: (r) => r.v.pmi, text: (r) => int(r.v.pmi) },
        { key: "incubators", label: "Incub.", value: (r) => r.v.incubators, text: (r) => (r.v.incubators ? int(r.v.incubators) : "–") },
      ],
      sort: { key: rMode === "abs" ? "innov" : "innov_per10k", dir: "desc" },
      onHover: (r) => link.hover(r ? rowsHighlight(lv, [r]) : null),
      onClick: (r) => lv.focus(r),
    });
  }
  drawRank();

  // --- donne e giovani ---------------------------------------------------------------------------------------------
  const gBody = section(el, { title: "Donne e giovani", note: `Quota di startup e PMI innovative a prevalenza femminile o giovanile (under 35), come la dichiara l'impresa al Registro: forte, esclusiva o maggioritaria. In classifica solo le aree con almeno ${SHARE_MIN} imprese innovative.` });
  gBody.insertAdjacentHTML("beforeend", tiles([
    { label: "Prevalenza femminile", value: pct(natFemale), sub: `${int(n.innov_female)} imprese in Italia`, color: FEMALE },
    { label: "Prevalenza giovanile", value: pct(natYoung), sub: `${int(n.innov_young)} imprese in Italia`, color: YOUNG },
  ]));
  const gCtl = document.createElement("div");
  gCtl.className = "adv-row";
  gBody.appendChild(gCtl);
  let gLevel = "metros", gKind = "female";
  segmented(gCtl, { label: "Luoghi", value: gLevel, options: LEVELS, onChange: (v) => { gLevel = v; drawShare(); } });
  segmented(gCtl, { label: "Quota", value: gKind, options: [{ value: "female", label: "Femminile" }, { value: "young", label: "Giovanile" }], onChange: (v) => { gKind = v; drawShare(); } });
  const gHost = document.createElement("div");
  gBody.appendChild(gHost);
  let gBars = null;
  function drawShare() {
    gHost.innerHTML = "";
    const lv = data.levels[gLevel];
    const key = gKind === "female" ? "innov_female_share" : "innov_young_share";
    const nat = gKind === "female" ? natFemale : natYoung;
    const list = topBy(lv.rows.filter((r) => (r.v.innov || 0) >= SHARE_MIN), (r) => r.v[key], { n: 10 });
    gBars = barList(gHost, {
      rank: true, ariaLabel: `Quota di imprese innovative a prevalenza ${gKind === "female" ? "femminile" : "giovanile"}`,
      rows: list.map((x) => ({
        key: x.r.key, label: x.r.name, row: x.r, value: x.v, text: pct(x.v), color: gKind === "female" ? FEMALE : YOUNG,
        sub: `${int(Math.round(x.v * x.r.v.innov))} su ${int(x.r.v.innov)} · Italia ${pct(nat)}`,
      })),
      onHover: (r) => link.hover(r ? rowsHighlight(lv, [r.row]) : null),
      onClick: (r) => lv.focus(r.row),
    });
  }
  drawShare();

  // --- specializzazione: startup contro startup, quota del settore nell'area ÷ quota in Italia --------------------------
  const secName = (k) => note.sections?.[k] || k;
  const nSec = Object.entries(n.startup_sections || {});
  const nStart = nSec.reduce((a, [, v]) => a + v, 0);
  const natTop = nSec.slice(0, 3).map(([k, v]) => `${secName(k).toLowerCase()} ${pct(v / nStart, 0)}`).join(", ");
  const spBody = section(el, { title: "In cosa sono specializzate", note: `Il distintivo va al settore (sezione ATECO 2025) in cui l'area ha molte più startup della media italiana. ${note.specialty?.text || ""} In Italia le startup sono soprattutto ${natTop}: per questo l'informatica, già dominante ovunque, dà un distintivo di rado.` });
  const spCtl = document.createElement("div");
  spCtl.className = "adv-row";
  spBody.appendChild(spCtl);
  let spLevel = "metros";
  segmented(spCtl, { label: "Luoghi", value: spLevel, options: LEVELS, onChange: (v) => { spLevel = v; drawSpec(); } });
  const spHost = document.createElement("div");
  spBody.appendChild(spHost);
  function drawSpec() {
    spHost.innerHTML = "";
    const lv = data.levels[spLevel];
    const rows = lv.rows.filter((r) => r.v.spec_section);
    if (!rows.length) { spHost.innerHTML = `<p class="muted">Nessun'area supera la soglia.</p>`; return; }
    createTable(spHost, {
      caption: `Specializzazione delle startup, ${spLevel === "states" ? "regioni" : "province"}`, maxHeight: 280,
      rows,
      columns: [
        { key: "name", label: spLevel === "states" ? "Regione" : "Provincia", align: "l", value: (r) => r.name, html: (r) => esc(r.name) },
        { key: "sec", label: "Settore", align: "l", value: (r) => r.v.startup_specialty, html: (r) => esc(r.v.startup_specialty) },
        { key: "n", label: "Startup", value: (r) => r.v.spec_n, text: (r) => `${int(r.v.spec_n)} su ${int(r.v.startups)}` },
        { key: "share", label: "Quota", value: (r) => r.v.spec_share, text: (r) => pct(r.v.spec_share, 0) },
        { key: "nat", label: "Italia", value: (r) => r.v.spec_nat, text: (r) => pct(r.v.spec_nat, 0) },
        { key: "lq", label: "× Italia", value: (r) => r.v.startup_specialty_lq, text: (r) => `×${fx(r.v.startup_specialty_lq, 1)}` },
      ],
      sort: { key: "lq", dir: "desc" },
      onHover: (r) => link.hover(r ? rowsHighlight(lv, [r]) : null),
      onClick: (r) => lv.focus(r),
    });
    const others = lv.rows.length - rows.length;
    spHost.insertAdjacentHTML("beforeend", `<p class="adv-note muted">${int(rows.length)} ${spLevel === "states" ? "regioni" : "province"} con un distintivo; nelle altre ${int(others)} le startup sono distribuite come in Italia o sono troppo poche per dirlo.</p>`);
  }
  drawSpec();

  // --- laureati e imprese innovative -----------------------------------------------------------------------------
  let scatter = null, sLevel = "metros";
  const sLv = () => data.levels[sLevel];
  const rateOf = (r) => (sLevel === "counties" ? r.v.innov : r.v.innov_per10k); // nei comuni il campo innov è già il tasso
  if (counties) {
    const sBody = section(el, { title: "Laureati e imprese innovative", note: `Quota di adulti (25 anni e più) con una laurea rispetto alle imprese innovative ogni 10.000 abitanti; colore = quota a prevalenza femminile (solo province e regioni: nei comuni le imprese sono troppo poche). I comuni entrano dai ${int(minPop)} abitanti in su. Le due linee sono i valori italiani: in basso a destra le aree con più laureati e meno imprese innovative della media. Trascina per selezionare; passa sulla mappa per trovare un luogo.` });
    const sCtl = document.createElement("div");
    sCtl.className = "adv-row";
    sBody.appendChild(sCtl);
    segmented(sCtl, { label: "Luoghi", value: sLevel, options: [{ value: "metros", label: "Province" }, { value: "counties", label: "Comuni" }, { value: "states", label: "Regioni" }], onChange: (v) => { sLevel = v; drawScatter(); } });
    const fDom = robustDomain(data.levels.metros.rows.map((r) => r.v.innov_female_share), 0.02) || [0, 0.3];
    const fColor = colorScale({ type: "seq", domain: fDom, ramp: RAMPS.seq });
    scatter = createScatter(sBody, {
      height: 300, points: [],
      x: { label: "Adulti laureati", fmt: (v) => fmtShort("pct", v) },
      y: { label: "Imprese innovative ogni 10.000 abitanti", fmt: (v) => fmtShort("float", v) },
      size: { label: "Popolazione", fmt: count3, max: 14, min: 1.4 },
      color: (c) => (fin(c) ? fColor(c) : "#6b7a80"), colorLabel: "Prevalenza femminile", colorFmt: (v) => pct(+v),
      onHover: (p) => link.hover(p ? rowsHighlight(sLv(), [p.row]) : null),
      onClick: (p) => sLv().focus(p.row),
      onBrush: (set) => {
        const sel = set ? sLv().rows.filter((r) => set.has(r.key)) : [];
        link.base(sel.length ? rowsHighlight(sLv(), sel, { dim: true }) : null, { frame: sel.length > 1 });
        const imp = sel.reduce((a, r) => a + ((sLevel === "counties" ? r.v.startups_n + r.v.pmi_n : r.v.innov) || 0), 0);
        selInfo.innerHTML = sel.length ? `<b>${int(sel.length)}</b> ${sLevel === "counties" ? "comuni" : sLevel === "states" ? "regioni" : "province"} · ${int(imp)} imprese innovative ${frameBtn()}<button type="button" class="adv-mini" data-clear>Azzera</button>` : "";
      },
    });
    sBody.insertAdjacentHTML("beforeend", rampLegend({ ramp: RAMPS.seq, domain: fDom, fmt: (v) => fmtShort("pct", v), label: "Imprese innovative a prevalenza femminile" }));
    const selInfo = document.createElement("div");
    selInfo.className = "adv-brushinfo";
    sBody.appendChild(selInfo);
    const clearSel = () => { scatter.setSelected(null); link.base(null); selInfo.innerHTML = ""; };
    selInfo.addEventListener("click", (e) => { if (e.target.closest("[data-clear]")) clearSel(); });
    scatter.clear = clearSel;
    function drawScatter() {
      clearSel();
      const rows = sLv().rows.filter((r) => fin(rateOf(r)) && fin(r.v.bachelors));
      scatter.update({
        // i comuni non hanno la quota femminile (sarebbe rumore su poche imprese): colore neutro
        points: rows.map((r) => ({ key: r.key, x: r.v.bachelors, y: rateOf(r), s: r.v.population, c: sLevel === "counties" ? null : r.v.innov_female_share, label: r.name, sub: r.sub, row: r })),
        labels: topBy(rows, rateOf, { n: 6 }).map((x) => x.r.key),
        // i valori italiani dividono il grafico in quattro: in basso a destra più laureati e meno imprese della media
        refX: fin(natBach) ? [{ v: natBach, label: `Italia ${pct(natBach)}` }] : [],
        refY: fin(natRate) ? [{ v: natRate, label: `Italia ${per10k(natRate)}` }] : [],
      });
    }
    drawScatter();

    // --- le due classifiche affiancate: il posto per laureati e quello per imprese, senza indici ----------------------
    const pBody = section(el, { title: "Laureati e imprese: i due posti", note: `Per ogni provincia il posto in classifica per quota di laureati e quello per imprese innovative ogni 10.000 abitanti (su ${int(data.levels.metros.rows.length)} province). Ordina per una colonna e confronta con l'altra: dove il secondo posto è molto più in basso, ci sono laureati ma poche imprese innovative.` });
    const pRows = data.levels.metros.rows.filter((r) => fin(r.v.bachelors) && fin(r.v.innov_per10k));
    const rankOf = (f) => new Map([...pRows].sort((a, b) => f(b) - f(a)).map((r, i) => [r.key, i + 1]));
    const rkB = rankOf((r) => r.v.bachelors), rkI = rankOf((r) => r.v.innov_per10k);
    createTable(pBody, {
      caption: "Posto per laureati e per imprese innovative, province", maxHeight: 280, search: "Cerca una provincia",
      rows: pRows,
      columns: [
        { key: "name", label: "Provincia", align: "l", value: (r) => r.name, html: (r) => esc(r.name) },
        { key: "bachelors", label: "Laureati", value: (r) => r.v.bachelors, text: (r) => pct(r.v.bachelors) },
        { key: "rk_b", label: "Posto", value: (r) => -rkB.get(r.key), text: (r) => `${rkB.get(r.key)}°` },
        { key: "innov_per10k", label: "Imprese ogni 10k", value: (r) => r.v.innov_per10k, text: (r) => per10k(r.v.innov_per10k) },
        { key: "rk_i", label: "Posto", value: (r) => -rkI.get(r.key), text: (r) => `${rkI.get(r.key)}°` },
      ],
      sort: { key: "bachelors", dir: "desc" },
      onHover: (r) => link.hover(r ? rowsHighlight(data.levels.metros, [r]) : null),
      onClick: (r) => data.levels.metros.focus(r),
    });
  }

  el.insertAdjacentHTML("beforeend", sourcesHtml(data, ["registro_startup", "istat_popolazione", "istat_istruzione"], [
    `Le imprese sono contate dove hanno la <b>sede legale</b>, non dove lavorano le persone. Gli elenchi sono quelli del ${esc((note.vintage || "").replace(/^.*elenchi del /, "") || "Registro")}: un'impresa esce dalla sezione speciale quando perde i requisiti o compie gli anni previsti dalla legge.`,
    "Un tasso alto conta le iscrizioni al Registro, non il fatturato né gli addetti: bandi e agevolazioni locali possono spingere a iscriversi, quindi una provincia in testa va capita prima di raccontarla.",
    "Le imprese sono contate dove hanno la sede legale, i laureati dove vivono: una provincia vicina a una grande città (Monza e Brianza accanto a Milano) può avere molti laureati che lavorano o fanno impresa altrove.",
    "Il distintivo confronta solo startup con startup: le PMI innovative sono imprese più grandi e più vecchie, e mescolarle cambierebbe il confronto. La sezione ATECO è quella dichiarata dall'impresa, che può fare più cose.",
    "La prevalenza femminile o giovanile è dichiarata dall'impresa (quote di capitale e cariche); dove il campo è vuoto l'impresa conta come non prevalente.",
    `Gli incubatori certificati sono contati a parte: alcuni sono anche startup o PMI innovative. Nessun elenco di imprese esce da italiaciv: solo conteggi per comune, provincia e regione.`,
  ]));

  return {
    onMapHover(h) {
      const r = h.cell >= 0 ? data.levels[rLevel].rowAtCell(h.cell) : null;
      bars?.setHot(r ? r.key : null);
      const g = h.cell >= 0 ? data.levels[gLevel].rowAtCell(h.cell) : null;
      gBars?.setHot(g ? g.key : null);
      if (scatter) {
        const s = h.cell >= 0 ? sLv().rowAtCell(h.cell) : null;
        scatter.setHot(s ? s.key : null);
      }
    },
    onEscape() {
      if (scatter?.selected) { scatter.clear(); return true; }
      return false;
    },
  };
}
