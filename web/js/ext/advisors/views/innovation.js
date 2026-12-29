// Consigliere Innovazione: la catena (misure affiancate, mai sommate: specs/001-lente-innovazione) e, più in dettaglio,
// startup e PMI innovative del Registro delle imprese (solo conteggi, mai un'impresa).
// Ordine del pannello: la catena, laureati contro imprese innovative (grafico e i due posti), classifiche per provincia e
// regione, specializzazione delle startup, quote a prevalenza femminile e giovanile per regione.
import { esc, fin, ratio } from "../core/util.js";
import { pct, int, money, count3, fmtShort } from "../core/fmt.js";
import { fx, euros } from "../../../format.js";
import { barList, swatchLegend } from "../core/charts.js";
import { createTable } from "../core/table.js";
import { createScatter } from "../core/scatter.js";
import { section, tiles, segmented, mapPicker, frameBtn, sourcesHtml, topBy } from "../core/view.js";
import { rowsHighlight } from "../core/data.js";
import { splitHtml } from "../../../ui/chain.js";

const COLOR = "#13a39a";
const FEMALE = "#e08a6d";
const YOUNG = "#7fb6e8";
const SHARE_MIN = 50; // imprese innovative: sotto questa soglia una quota cambia di molti punti con una sola impresa
const LEVELS = [{ value: "metros", label: "Province" }, { value: "states", label: "Regioni" }];
// Ripartizioni ISTAT dal codice della regione: 01–08 Nord (Nord-ovest e Nord-est), 09–12 Centro, 13–20 Mezzogiorno.
const AREAS = [
  { id: "nord", label: "Nord", color: "#7fb6e8", regions: ["PIE", "VAL", "LOM", "TRE", "VEN", "FRI", "LIG", "EMI"] },
  { id: "centro", label: "Centro", color: "#e8c36d", regions: ["TOS", "UMB", "MAR", "LAZ"] },
  { id: "sud", label: "Mezzogiorno", color: "#e07a6d", regions: ["ABR", "MOL", "CAM", "PUG", "BAS", "CAL", "SIC", "SAR"] },
];
const AREA_OF = new Map(AREAS.flatMap((a) => a.regions.map((r) => [r, a])));
const areaOf = (row) => AREA_OF.get(String(row.sub || "").split("–")[0]) || null; // r.sub è la sigla della regione

const per10k = (v) => (fin(v) ? fx(v, v >= 10 ? 1 : 2) : "–");
// Le misure della catena: come si leggono nella tabella (valore, conteggio). L'ordine e le fonti vengono da nation.chain.
const CHAIN = {
  hightech: { key: "hightech", label: "Addetti ad alta tecnologia", short: "Alta tecn.", bar: "rgba(143,127,230,.4)",
    text: (v) => pct(v.hightech), n: (v) => int(v.hightech_n), unit: "addetti" },
  startups: { key: "innov_per10k", label: "Imprese innovative ogni 10.000 abitanti", short: "Imprese per 10k", bar: "rgba(19,163,154,.4)",
    text: (v) => per10k(v.innov_per10k), n: (v) => int(v.innov), unit: "imprese" },
  horizon: { key: "horizon_pc", label: "Fondi europei per abitante", short: "Fondi UE per ab.", bar: "rgba(212,124,147,.4)",
    text: (v) => (v.horizon_pc > 0 && v.horizon_pc < 10 ? `${fx(v.horizon_pc, 1)}\u00a0€` : euros(v.horizon_pc)), n: (v) => money(v.horizon_eur), unit: "euro in tutto" },
};

export function mount(ctx) {
  const { app, data, el, link } = ctx;
  const n = data.nat;
  const note = app.data.nation?.innov_note || {};
  const minPop = note.rate_min_pop || 5000;
  const { counties } = data.levels;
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
    { label: "Alta tecnologia", value: pct(n.hightech), sub: `${int(n.hightech_n)} addetti`, color: "#8f7fe6" },
    { label: "Imprese innovative", value: int(n.innov), sub: `${per10k(natRate)} ogni 10.000 abitanti`, color: COLOR },
    { label: "Fondi europei", value: money(n.horizon_eur), sub: `${euros(n.horizon_pc)} per abitante`, color: "#d47c93" },
  ]));

  // --- la mappa: una misura della catena alla volta, oppure i laureati (l'asse x del grafico) -----------------------
  // Niente «Rilievo» qui: al terreno si torna chiudendo il consigliere o dalla barra dei livelli, come nel resto dell'app.
  const mapRow = document.createElement("div");
  mapRow.className = "adv-sec adv-mapsec";
  el.appendChild(mapRow);
  const chain = (app.data.nation?.chain?.measures || []).filter((m) => CHAIN[m.lens] && app.lensById.has(m.lens));
  const mapOptions = [
    ...chain.map((m) => ({ value: m.lens, label: m.short, lens: () => m.lens })),
    ...(counties ? [{ value: "bachelors", label: "Laureati", lens: () => "bachelors" }] : []),
  ];
  // Chi arriva con una di queste misure sulla mappa (un link condiviso, la legenda) la ritrova; gli altri la prima.
  mapPicker(ctx, mapRow, { value: mapOptions.find((o) => o.value === app.state.lens?.id)?.value ?? mapOptions[0]?.value, options: mapOptions });

  // --- la catena: le misure affiancate, ordinabili una alla volta, mai sommate ----------------------------------------
  let cLevel = "metros", cTable = null;
  if (chain.length) {
    const cBody = section(el, { title: "La catena", note: `Una colonna per misura; sotto, in piccolo, il conteggio (${chain.map((m) => CHAIN[m.lens].unit).join(", ")}). Tocca un'intestazione per ordinare. Le misure non si sommano: serve vedere dove un'area è forte e dove la catena si interrompe.` });
    const cCtl = document.createElement("div");
    cCtl.className = "adv-row";
    cBody.appendChild(cCtl);
    segmented(cCtl, { label: "Luoghi", value: cLevel, options: LEVELS, onChange: (v) => { cLevel = v; drawChain(); } });
    const cHost = document.createElement("div");
    cBody.appendChild(cHost);
    drawChain();
    cBody.insertAdjacentHTML("beforeend", chain.map((m) => `<p class="adv-note"><b>${esc(CHAIN[m.lens].label)}.</b>
      Italia ${CHAIN[m.lens].text(n)}. ${esc((app.lensById.get(m.lens).note || "").replace(/ Sotto [\d.]+ abitanti: valore provinciale\.$/, ""))} <span class="muted">Fonte: ${esc(m.cite)}.</span></p>${m.lens === "horizon" ? splitHtml(app.data.nation.nation.horizon_split) : ""}`).join(""));
    function drawChain() {
      cHost.innerHTML = "";
      const lv = data.levels[cLevel], prov = cLevel === "metros";
      cTable = createTable(cHost, {
        caption: `La catena dell'innovazione, ${prov ? "province" : "regioni"}`, rank: true, maxHeight: 360, rowH: 42,
        search: prov ? "Cerca una provincia" : "Cerca una regione",
        rows: lv.rows,
        columns: [
          { key: "name", label: prov ? "Provincia" : "Regione", align: "l", value: (r) => r.name, html: (r) => esc(r.name) },
          ...chain.map(({ lens }) => {
            const c = CHAIN[lens];
            return {
              key: lens, label: c.label, short: c.short, value: (r) => r.v[c.key],
              tip: (r) => `${r.name}: ${c.text(r.v)}, ${c.n(r.v)} ${c.unit}`,
              html: (r) => `<span class="adv-2l"><b>${c.text(r.v)}</b><small>${c.n(r.v)}</small></span>`,
              bar: { max: Math.max(...lv.rows.map((r) => r.v[c.key] || 0)), color: c.bar },
            };
          }),
        ],
        sort: { key: chain[0].lens, dir: "desc" },
        onHover: (r) => link.hover(r ? rowsHighlight(lv, [r]) : null),
        onClick: (r) => lv.focus(r),
      });
    }
  }

  // --- laureati e imprese innovative -----------------------------------------------------------------------------
  let scatter = null, sLevel = "metros";
  const sLv = () => data.levels[sLevel];
  const rateOf = (r) => (sLevel === "counties" ? r.v.innov : r.v.innov_per10k); // nei comuni il campo innov è già il tasso
  if (counties) {
    const sBody = section(el, { title: "Laureati e imprese innovative", note: `Quota di adulti (25 anni e più) con una laurea rispetto alle imprese innovative ogni 10.000 abitanti. I comuni entrano dai ${int(minPop)} abitanti in su. Le due linee sono i valori italiani: in basso a destra le aree con più laureati e meno imprese innovative della media, e i nomi segnano le prime per laureati. Trascina per selezionare; passa sulla mappa per trovare un luogo.` });
    const sCtl = document.createElement("div");
    sCtl.className = "adv-row";
    sBody.appendChild(sCtl);
    segmented(sCtl, { label: "Luoghi", value: sLevel, options: [{ value: "metros", label: "Province" }, { value: "counties", label: "Comuni" }, { value: "states", label: "Regioni" }], onChange: (v) => { sLevel = v; drawScatter(); } });
    scatter = createScatter(sBody, {
      height: 300, points: [],
      x: { label: "Adulti laureati", fmt: (v) => fmtShort("pct", v) },
      y: { label: "Imprese innovative ogni 10.000 abitanti", fmt: (v) => fmtShort("float", v) },
      size: { label: "Residenti", fmt: count3, max: 14, min: 1.4 },
      color: (c) => AREAS.find((a) => a.id === c)?.color || "#6b7a80", colorLabel: "Ripartizione", colorFmt: (c) => AREAS.find((a) => a.id === c)?.label || "–",
      onHover: (p) => link.hover(p ? rowsHighlight(sLv(), [p.row]) : null),
      onClick: (p) => sLv().focus(p.row),
      onBrush: (set) => {
        const sel = set ? sLv().rows.filter((r) => set.has(r.key)) : [];
        link.base(sel.length ? rowsHighlight(sLv(), sel, { dim: true }) : null, { frame: sel.length > 1 });
        const imp = sel.reduce((a, r) => a + ((sLevel === "counties" ? r.v.startups_n + r.v.pmi_n : r.v.innov) || 0), 0);
        selInfo.innerHTML = sel.length ? `<b>${int(sel.length)}</b> ${sLevel === "counties" ? "comuni" : sLevel === "states" ? "regioni" : "province"} · ${int(imp)} imprese innovative ${frameBtn()}<button type="button" class="adv-mini" data-clear>Azzera</button>` : "";
      },
    });
    sBody.insertAdjacentHTML("beforeend", swatchLegend(AREAS.map((a) => ({ label: a.label, color: a.color })), "Colore = ripartizione ISTAT · grandezza del cerchio = residenti"));
    const selInfo = document.createElement("div");
    selInfo.className = "adv-brushinfo";
    sBody.appendChild(selInfo);
    const clearSel = () => { scatter.setSelected(null); link.base(null); selInfo.innerHTML = ""; };
    selInfo.addEventListener("click", (e) => { if (e.target.closest("[data-clear]")) clearSel(); });
    scatter.clear = clearSel;
    function drawScatter() {
      clearSel();
      const rows = sLv().rows.filter((r) => fin(rateOf(r)) && fin(r.v.bachelors));
      // in basso a destra: più laureati e meno imprese della media italiana; si segnano le prime per laureati
      const lowRight = fin(natBach) && fin(natRate) ? rows.filter((r) => r.v.bachelors > natBach && rateOf(r) < natRate) : [];
      const labels = [...new Set([
        ...topBy(rows, rateOf, { n: 5 }).map((x) => x.r.key),
        ...topBy(lowRight, (r) => r.v.bachelors, { n: 5 }).map((x) => x.r.key),
      ])];
      scatter.update({
        points: rows.map((r) => ({ key: r.key, x: r.v.bachelors, y: rateOf(r), s: r.v.population, c: areaOf(r)?.id ?? null, label: r.name, sub: r.sub, row: r })),
        labels,
        refX: fin(natBach) ? [{ v: natBach, label: `Italia ${pct(natBach)}` }] : [],
        refY: fin(natRate) ? [{ v: natRate, label: `Italia ${per10k(natRate)}` }] : [],
      });
    }
    drawScatter();

    // --- le due classifiche affiancate: il posto per laureati, quello per imprese e lo scarto fra i due ----------------
    const pRows = data.levels.metros.rows.filter((r) => fin(r.v.bachelors) && fin(r.v.innov_per10k));
    const pBody = section(el, { title: "Laureati e imprese: i due posti", note: `Per ogni provincia il posto in classifica per quota di laureati e quello per imprese innovative ogni 10.000 abitanti (su ${int(pRows.length)} province). Lo <b>scarto</b> è la differenza fra i due posti, posto per imprese meno posto per laureati: un conto fatto su due classifiche già pubblicate, non una stima. Uno scarto alto vuol dire laureati ma poche imprese innovative. Ricorda che i laureati sono contati dove vivono, le imprese dove hanno la sede legale.` });
    const rankOf = (f) => new Map([...pRows].sort((a, b) => f(b) - f(a)).map((r, i) => [r.key, i + 1]));
    const rkB = rankOf((r) => r.v.bachelors), rkI = rankOf((r) => r.v.innov_per10k);
    const gap = (r) => rkI.get(r.key) - rkB.get(r.key);
    const above = fin(natBach) ? pRows.filter((r) => r.v.bachelors > natBach) : pRows;
    const pCtl = document.createElement("div");
    pCtl.className = "adv-row";
    pBody.appendChild(pCtl);
    let pShow = "above";
    const pHost = document.createElement("div");
    segmented(pCtl, {
      label: "Province", value: pShow,
      options: [{ value: "above", label: `Più laureati della media (${int(above.length)})` }, { value: "all", label: "Tutte" }],
      onChange: (v) => { pShow = v; table.setRows(pShow === "above" ? above : pRows); },
    });
    pBody.appendChild(pHost);
    const table = createTable(pHost, {
      caption: "Posto per laureati e per imprese innovative, province", maxHeight: 280, search: "Cerca una provincia",
      rows: above,
      columns: [
        { key: "name", label: "Provincia", align: "l", value: (r) => r.name, html: (r) => esc(r.name) },
        { key: "bachelors", label: "Laureati", short: "Lau&shy;reati", value: (r) => r.v.bachelors, text: (r) => pct(r.v.bachelors) },
        { key: "rk_b", label: "Posto", value: (r) => -rkB.get(r.key), text: (r) => `${rkB.get(r.key)}°` },
        { key: "innov_per10k", label: "Imprese ogni 10k", short: "Im&shy;prese", value: (r) => r.v.innov_per10k, text: (r) => per10k(r.v.innov_per10k) },
        { key: "rk_i", label: "Posto", value: (r) => -rkI.get(r.key), text: (r) => `${rkI.get(r.key)}°` },
        { key: "gap", label: "Scarto", short: "Scar&shy;to", value: gap, text: (r) => (gap(r) > 0 ? `+${gap(r)}` : gap(r) < 0 ? `−${-gap(r)}` : "0") },
      ],
      sort: { key: "gap", dir: "desc" },
      onHover: (r) => link.hover(r ? rowsHighlight(data.levels.metros, [r]) : null),
      onClick: (r) => data.levels.metros.focus(r),
    });
  }

  // --- classifiche: una tabella sola, con ricerca e la barra nella colonna «ogni 10k» ----------------------------
  const rBody = section(el, { title: "Startup e PMI: le classifiche", note: "Imprese innovative con sede legale nell'area, in totale oppure ogni 10.000 abitanti. Passa su una riga per trovarla sulla mappa, clicca per andarci." });
  rBody.insertAdjacentHTML("beforeend", `<p class="adv-note"><b>Un tasso alto conta le iscrizioni al Registro:</b> dove ci sono stati bandi regionali i numeri crescono anche per questo.</p>`);
  const rCtl = document.createElement("div");
  rCtl.className = "adv-row";
  rBody.appendChild(rCtl);
  let rLevel = "metros", rMode = "rate";
  segmented(rCtl, { label: "Luoghi", value: rLevel, options: LEVELS, onChange: (v) => { rLevel = v; drawRank(); } });
  segmented(rCtl, { label: "Ordina per", value: rMode, options: [{ value: "rate", label: "Ogni 10.000 ab." }, { value: "abs", label: "Totale" }], onChange: (v) => { rMode = v; drawRank(); } });
  const tHost = document.createElement("div");
  rBody.appendChild(tHost);
  let rTable = null;
  function drawRank() {
    tHost.innerHTML = "";
    const lv = data.levels[rLevel];
    rTable = createTable(tHost, {
      caption: `Imprese innovative per ${rLevel === "metros" ? "provincia" : "regione"}`, rank: true, maxHeight: 340,
      search: rLevel === "metros" ? "Cerca una provincia" : "Cerca una regione",
      rows: lv.rows.filter((r) => fin(r.v.innov)),
      columns: [
        { key: "name", label: rLevel === "metros" ? "Provincia" : "Regione", align: "l", value: (r) => r.name, html: (r) => esc(r.name) },
        { key: "innov", label: "Imprese", short: "Im&shy;prese", value: (r) => r.v.innov, text: (r) => int(r.v.innov) },
        { key: "innov_per10k", label: "Ogni 10k", value: (r) => r.v.innov_per10k, text: (r) => per10k(r.v.innov_per10k), bar: { max: Math.max(...lv.rows.map((r) => r.v.innov_per10k || 0)), color: "rgba(19,163,154,.4)" } },
        { key: "startups", label: "Startup", short: "Start&shy;up", value: (r) => r.v.startups, text: (r) => int(r.v.startups) },
        { key: "pmi", label: "PMI", value: (r) => r.v.pmi, text: (r) => int(r.v.pmi) },
        { key: "incubators", label: "Incub.", value: (r) => r.v.incubators, text: (r) => (r.v.incubators ? int(r.v.incubators) : "–") },
      ],
      sort: { key: rMode === "abs" ? "innov" : "innov_per10k", dir: "desc" },
      onHover: (r) => link.hover(r ? rowsHighlight(lv, [r]) : null),
      onClick: (r) => lv.focus(r),
    });
  }
  drawRank();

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
        { key: "n", label: "Startup", short: "Start&shy;up", value: (r) => r.v.spec_n, text: (r) => `${int(r.v.spec_n)} su ${int(r.v.startups)}` },
        { key: "share", label: "Quota", value: (r) => r.v.spec_share, text: (r) => pct(r.v.spec_share, 0) },
        { key: "nat", label: "Italia", value: (r) => r.v.spec_nat, text: (r) => pct(r.v.spec_nat, 0) },
        { key: "lq", label: "× Italia", short: "× Ita&shy;lia", value: (r) => r.v.startup_specialty_lq, text: (r) => `×${fx(r.v.startup_specialty_lq, 1)}` },
      ],
      sort: { key: "lq", dir: "desc" },
      onHover: (r) => link.hover(r ? rowsHighlight(lv, [r]) : null),
      onClick: (r) => lv.focus(r),
    });
    const others = lv.rows.length - rows.length;
    spHost.insertAdjacentHTML("beforeend", `<p class="adv-note muted">${int(rows.length)} ${spLevel === "states" ? "regioni" : "province"} con un distintivo; nelle altre ${int(others)} le startup sono distribuite come in Italia o sono troppo poche per dirlo.</p>`);
  }
  drawSpec();

  // --- donne e giovani: solo per regione (nelle province bastano due o tre imprese per cambiare la classifica) -------
  const gLv = data.levels.states;
  const gRows = gLv.rows.filter((r) => (r.v.innov || 0) >= SHARE_MIN);
  const gBody = section(el, { title: "Donne e giovani", note: `Quota di startup e PMI innovative a prevalenza femminile o giovanile (under 35), come la dichiara l'impresa al Registro: forte, esclusiva o maggioritaria. La classifica è per regione: nelle province le imprese sono poche e due o tre casi bastano a cambiarla. Entrano le regioni con almeno ${SHARE_MIN} imprese innovative (${int(gRows.length)} su ${int(gLv.rows.length)}).` });
  gBody.insertAdjacentHTML("beforeend", tiles([
    { label: "Prevalenza femminile", value: pct(natFemale), sub: `${int(n.innov_female)} imprese in Italia`, color: FEMALE },
    { label: "Prevalenza giovanile", value: pct(natYoung), sub: `${int(n.innov_young)} imprese in Italia`, color: YOUNG },
  ]));
  const gCtl = document.createElement("div");
  gCtl.className = "adv-row";
  gBody.appendChild(gCtl);
  let gKind = "female";
  segmented(gCtl, { label: "Quota", value: gKind, options: [{ value: "female", label: "Femminile" }, { value: "young", label: "Giovanile" }], onChange: (v) => { gKind = v; drawShare(); } });
  const gHost = document.createElement("div");
  gBody.appendChild(gHost);
  let gBars = null;
  function drawShare() {
    gHost.innerHTML = "";
    const key = gKind === "female" ? "innov_female_share" : "innov_young_share";
    const nat = gKind === "female" ? natFemale : natYoung;
    const list = topBy(gRows, (r) => r.v[key], { n: gRows.length });
    gBars = barList(gHost, {
      rank: true, ariaLabel: `Quota di imprese innovative a prevalenza ${gKind === "female" ? "femminile" : "giovanile"}, regioni`,
      rows: list.map((x) => ({
        key: x.r.key, label: x.r.name, row: x.r, value: x.v, text: pct(x.v), color: gKind === "female" ? FEMALE : YOUNG,
        sub: `${int(Math.round(x.v * x.r.v.innov))} su ${int(x.r.v.innov)} · Italia ${pct(nat)}`,
      })),
      onHover: (r) => link.hover(r ? rowsHighlight(gLv, [r.row]) : null),
      onClick: (r) => gLv.focus(r.row),
    });
  }
  drawShare();

  el.insertAdjacentHTML("beforeend", sourcesHtml(data, ["istat_asia", "registro_startup", "cordis_horizon", "istat_popolazione", "istat_istruzione"], [
    `Le imprese sono contate dove hanno la <b>sede legale</b>, non dove lavorano le persone. Gli elenchi sono quelli del ${esc((note.vintage || "").replace(/^.*elenchi del /, "") || "Registro")}: un'impresa esce dalla sezione speciale quando perde i requisiti o compie gli anni previsti dalla legge.`,
    "Un tasso alto conta le iscrizioni al Registro, non il fatturato né gli addetti: bandi e agevolazioni locali possono spingere a iscriversi, quindi una provincia in testa va capita prima di raccontarla.",
    "Le imprese sono contate dove hanno la sede legale, i laureati dove vivono: una provincia vicina a una grande città (Monza e Brianza accanto a Milano) può avere molti laureati che lavorano o fanno impresa altrove.",
    `I fondi europei sono contati dove ha sede chi li riceve: quelli degli istituti del CNR in tutta Italia risultano a Roma. ${esc(app.data.nation?.horizon_note?.text || "")}`,
    "Il distintivo confronta solo startup con startup: le PMI innovative sono imprese più grandi e più vecchie, e mescolarle cambierebbe il confronto. La sezione ATECO è quella dichiarata dall'impresa, che può fare più cose.",
    "La prevalenza femminile o giovanile è dichiarata dall'impresa (quote di capitale e cariche); dove il campo è vuoto l'impresa conta come non prevalente.",
    `Gli incubatori certificati sono contati a parte: alcuni sono anche startup o PMI innovative. Nessun elenco di imprese esce da italiaciv: solo conteggi per comune, provincia e regione.`,
  ]));

  return {
    onMapHover(h) {
      const c = h.cell >= 0 ? data.levels[cLevel].rowAtCell(h.cell) : null;
      cTable?.setHot(c ? c.key : null);
      const r = h.cell >= 0 ? data.levels[rLevel].rowAtCell(h.cell) : null;
      rTable?.setHot(r ? r.key : null);
      const g = h.cell >= 0 ? gLv.rowAtCell(h.cell) : null;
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
