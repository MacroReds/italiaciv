// The advisors' data model: three "levels" (states, metros, counties) of rows with typed fields, plus the links
// between rows and the hex map (row → highlight, cell → row). Built once from app.data (counties.json optional).
//
//   level = {id, label, noun, rows: [row], fields: [field], field(key), value(row, key),
//            highlight(rows, opts) → app.state.highlight, rowAtCell(cell) → row | null, focus(row), byKey: Map}
//   row   = {key, name, sub, level, ref, v: {fieldKey: value}}
//   field = {key, label, format, unit, higher_is, source, description, lens?, group, derived?}
import { fin, ratio } from "./util.js";
import { frameBox } from "./frame.js";
import { fx } from "../../../format.js";
import { jobsTotal } from "../../../jobs.js";

const COUNTY_LENS = {
  density: "density", income: "income", home_value: "home", poverty: "poverty", median_age: "age", foreign_born: "foreign_born",
  bachelors: "bachelors", broadband: "broadband", commute: "commute", homeownership: "homeownership", uninsured: "uninsured",
  forest: "forest", developed: "developed", hightech: "hightech", innov: "startups", horizon_pc: "horizon",
  // county lenses: Religion Census, CDC PLACES wellbeing (id amenities), FEMA disasters, ACS veterans
  faith: "faith", faith_tradition: "faith_tradition", amenities: "amenities", disasters: "disasters", veterans_pct: "veterans",
};
// County measures we can roll up to states and metros as population-weighted means.
const ROLLUP = ["density", "poverty", "median_age", "foreign_born", "bachelors", "broadband", "commute", "homeownership", "uninsured", "faith", "amenities"];
// Source ids inherited from usaciv → the Italian source that plays the same role, so footers and the Explorer never
// cite a source that is not in sources.json (or silently drop it).
const US_SOURCE = {
  acs_1yr: "istat_popolazione", acs_5yr: "istat_popolazione", pep_population: "istat_popolazione",
  census_gazetteer: "istat_confini", cbsa_delineation: "istat_confini", bea_gdp: "istat_conti_territoriali",
  nlcd: "worldcover", bls_qcew: "istat_asia", eia_860m: "osm_centrali",
};
// Rolled-up means that only approximate the area's true value (a median, a mean of rates or of an index).
const APPROX = new Set(["median_age", "commute", "faith", "amenities", "poverty"]);
// County counts summed to states and metros, with their share recomputed from the implied denominators
// (count ÷ share = the county's base population), so the area's share is exact, not a mean of county shares.
const SUMS = [["veterans", "veterans_pct"], ["armed_forces", "armed_forces_pct"]];
// No "pasture": ESA WorldCover has no pasture class (it is 0 everywhere in world.json); grassland goes to "grass".
const LAND_KEYS = ["forest", "crop", "grass", "shrub", "wetland", "developed"];
export const LAND_LABEL = {
  forest: "Boschi", crop: "Coltivi", pasture: "Prati e pascoli", grass: "Praterie", shrub: "Arbusteti e aree aride", wetland: "Zone umide", developed: "Costruito",
};
export const LAND_COLOR = {
  forest: "#3f7a3a", crop: "#d2c457", pasture: "#93b852", grass: "#b9b06a", shrub: "#c9a874", wetland: "#4f9a86", developed: "#9a8f9e",
};
export { LAND_KEYS };

export function buildData(app) {
  const { cities = [], states = [], nation = {}, counties, resources, sources = [] } = app.data;
  const w = app.w;
  const grid = w.grid;
  const owner = w.raw.owner;
  const countyOf = w.raw.county || [];
  const n = grid.size;

  // --- cell indexes ---------------------------------------------------------------------------------------------
  const stateCells = new Map();
  const countyCells = new Map();
  for (let i = 0; i < n; i++) {
    const o = owner[i];
    if (!(o >= 0)) continue;
    if (!stateCells.has(o)) stateCells.set(o, []);
    stateCells.get(o).push(i);
    const c = countyOf[i];
    if (c >= 0) {
      if (!countyCells.has(c)) countyCells.set(c, []);
      countyCells.get(c).push(i);
    }
  }
  // cell → metro: footprints, smaller metros first so a bigger metro's majority wins; then every city's own cell.
  const cellMetro = new Map();
  for (let k = cities.length - 1; k >= 0; k--) for (const cell of cities[k].footprint || []) cellMetro.set(cell, cities[k]);
  for (const c of cities) if (c.cell != null) cellMetro.set(c.cell, c);

  const srcTitle = new Map(sources.map((s) => [s.id, s]));
  const nat = nation.nation || {};
  const vintage = nation.vintage || "ISTAT";
  const countyVintage = counties?.vintage || "ISTAT";

  // --- fields ---------------------------------------------------------------------------------------------------
  const F = (key, label, format, o = {}) => ({ key, label, format, unit: o.unit || null, higher_is: o.higher_is || "neutral", source: o.source || "", description: o.description || "", lens: o.lens || null, group: o.group || "Economia", derived: !!o.derived });
  const econFields = (src) => [
    F("population", "Popolazione", "int", { unit: "persone", source: src, group: "Persone", description: `Residenti (${vintage}).`, lens: "density" }),
    F("growth", "Crescita", "signed", { unit: "variazione della popolazione", higher_is: "neutral", source: "pep_population", group: "Persone", description: `Variazione della popolazione ${(nat.growth_years || []).join("–")} (stime ISTAT, stessi confini nei due anni).` }),
    F("gdp", "Valore aggiunto", "money", { unit: "€ all'anno", source: "bea_gdp", description: `${nation.gdp_vintage || "ISTAT"}: valore aggiunto a prezzi correnti, contato dove si lavora.` }),
    F("gdp_pc", "Valore aggiunto per abitante", "usd", { unit: "€ per residente", higher_is: "good", source: "bea_gdp", description: "Valore aggiunto ÷ residenti (anno del valore aggiunto ÷ anno della popolazione)." }),
    F("median_income", "Reddito", "usd", { unit: "reddito mediano", higher_is: "good", source: src, group: "Benessere", description: `Reddito mediano (${vintage}).`, lens: "income" }),
    F("median_rent", "Affitto", "eur_m2_month", { unit: "€/m² al mese", source: "ade_omi", group: "Benessere", description: "Canone di locazione delle abitazioni civili in stato normale, € per m² al mese: punto medio delle quotazioni OMI di ogni zona, media delle zone pesata sui residenti (Agenzia delle Entrate – OMI, 1° semestre 2026)." }),
    F("home_value", "Valore delle case", "eur_m2", { unit: "€/m²", source: "ade_omi", group: "Benessere", description: "Valore di compravendita delle abitazioni civili in stato normale, € per m²: punto medio delle quotazioni OMI di ogni zona, media delle zone pesata sui residenti (Agenzia delle Entrate – OMI, 1° semestre 2026). Indicazione di massima, non una perizia.", lens: "home" }),
    F("affordability", "m² con un anno di reddito", "float", { unit: "m² per anno di reddito", higher_is: "good", group: "Benessere", description: "Reddito medio per contribuente ÷ valore delle case al m²: quanti metri quadrati di casa vale un anno di reddito lordo.", derived: true }),
    F("rent_burden", "Affitto ÷ reddito", "pct", { unit: "affitto mediano × 12 ÷ reddito mediano", higher_is: "bad", source: src, group: "Benessere", description: "Affitto mediano × 12 ÷ reddito mediano (un rapporto tra mediane, non la quota di inquilini in difficoltà)." }),
    F("unemployment", "Disoccupazione (censimento)", "pct", { unit: "disoccupati ÷ forze di lavoro", higher_is: "bad", source: "istat_lavoro", group: "Benessere", description: `${nation.unemployment_note?.text || "Censimento permanente ISTAT."}${Number.isFinite(nation.unemployment_note?.lfs_rate) ? ` Indagine sulle forze di lavoro ${nation.unemployment_note.lfs_year}: ${(nation.unemployment_note.lfs_rate * 100).toFixed(1).replace(".", ",")}%.` : ""}` }),
    F("employed", "Occupati", "int", { unit: "residenti occupati", source: src, description: `Residenti occupati, dove vivono (${vintage}).` }),
    ...(nation.yields || []).filter((y) => !["usd", "eur"].includes(y.unit)).map((y) => F(`y_${y.key}`, `${y.label}: addetti`, "int", { unit: "addetti", source: src, group: "Rese", description: y.description })),
    ...innovFields(),
  ];
  // Imprese innovative (registro_startup): conteggi sommati sui comuni dalla pipeline; le quote si calcolano qui.
  const innovSrc = nation.innov_note?.vintage || "Registro delle imprese";
  const innovFields = () => [
    F("hightech", "Addetti ad alta tecnologia", "pct", { unit: "quota degli addetti delle imprese", source: "istat_asia", group: "Innovazione", description: "Addetti delle imprese nelle divisioni Ateco che Eurostat classifica ad alta tecnologia ÷ tutti gli addetti delle imprese (ISTAT ASIA). Senza università ed enti pubblici.", lens: "hightech", derived: true }),
    F("hightech_n", "Addetti ad alta tecnologia (numero)", "int", { unit: "addetti", source: "istat_asia", group: "Innovazione", description: "Addetti medi annui delle unità locali nelle divisioni Ateco ad alta tecnologia secondo Eurostat (ISTAT ASIA)." }),
    F("innov", "Imprese innovative", "int", { unit: "startup e PMI innovative", source: "registro_startup", group: "Innovazione", description: `Startup e PMI innovative con sede legale nell'area (${innovSrc}).`, lens: "startups" }),
    F("innov_per10k", "Imprese innovative ogni 10.000 abitanti", "float", { unit: "imprese ogni 10.000 abitanti", source: "registro_startup", group: "Innovazione", description: "Startup e PMI innovative ogni 10.000 residenti.", lens: "startups", derived: true }),
    F("horizon_pc", "Fondi europei per abitante", "usd", { unit: "€ per abitante", source: "cordis_horizon", group: "Innovazione", description: "Contributo UE netto di Horizon 2020 e Horizon Europe ÷ residenti, per sede di chi lo riceve.", lens: "horizon", derived: true }),
    F("horizon_eur", "Fondi europei per la ricerca", "money", { unit: "€", source: "cordis_horizon", group: "Innovazione", description: nation.horizon_note?.text || "Contributo UE netto di Horizon 2020 e Horizon Europe." }),
    F("horizon_n", "Partecipazioni a progetti Horizon", "int", { unit: "partecipazioni", source: "cordis_horizon", group: "Innovazione", description: "Coppie progetto–organizzazione finanziate in Horizon 2020 e Horizon Europe." }),
    F("startups", "Startup innovative", "int", { unit: "imprese", source: "registro_startup", group: "Innovazione", description: "Startup innovative con sede legale nell'area." }),
    F("pmi", "PMI innovative", "int", { unit: "imprese", source: "registro_startup", group: "Innovazione", description: "PMI innovative con sede legale nell'area." }),
    F("incubators", "Incubatori certificati", "int", { unit: "incubatori", source: "registro_startup", group: "Innovazione", description: "Incubatori certificati con sede legale nell'area (contati a parte: alcuni sono anche startup o PMI)." }),
    F("innov_female_share", "Imprese innovative a prevalenza femminile", "pct", { unit: "quota delle startup e PMI innovative", source: "registro_startup", group: "Innovazione", description: "Quota di startup e PMI innovative a prevalenza femminile (forte, esclusiva o maggioritaria), come la dichiara l'impresa al Registro.", derived: true }),
    F("innov_young_share", "Imprese innovative a prevalenza giovanile", "pct", { unit: "quota delle startup e PMI innovative", source: "registro_startup", group: "Innovazione", description: "Quota di startup e PMI innovative a prevalenza giovanile (under 35: forte, esclusiva o maggioritaria), come la dichiara l'impresa al Registro.", derived: true }),
    F("startup_specialty", "Specializzazione delle startup", "text", { source: "registro_startup", group: "Innovazione", description: `Il settore (sezione ATECO 2025) in cui l'area ha molte più startup della media italiana. ${nation.innov_note?.specialty?.text || ""} Vuoto: nessun settore supera la soglia.` }),
    F("startup_specialty_lq", "Specializzazione delle startup: volte l'Italia", "lq", { unit: "× la quota italiana fra le startup", source: "registro_startup", group: "Innovazione", description: "Quota delle startup dell'area nel settore del distintivo ÷ la stessa quota in Italia." }),
  ];
  const rollupFields = () => counties ? [...ROLLUP.map((k) => {
    const f = counties.fields.find((x) => x.key === k);
    if (!f) return null;
    const approx = APPROX.has(k);
    return F(k, f.label + (approx ? " ≈" : ""), f.format, {
      unit: f.unit, higher_is: f.higher_is, source: f.source || "acs_5yr", group: groupOf(k), lens: COUNTY_LENS[k],
      description: k === "density" ? `Residenti ÷ superficie, sommati sui comuni (${countyVintage}).`
        : `${f.description} Ricavato dai comuni come media pesata sulla popolazione${approx ? " (un'approssimazione: non è il dato proprio dell'area)" : ""}${f.source === "acs_5yr" || !f.source ? ` (${countyVintage})` : ""}.`,
      derived: true,
    });
  }), ...SUMS.flatMap(([n, p]) => {
    const fn = counties.fields.find((x) => x.key === n), fp = counties.fields.find((x) => x.key === p);
    if (!fn || !fp) return [];
    return [
      F(n, fn.label, fn.format, { unit: fn.unit, source: fn.source, group: groupOf(n), description: `${fn.description} Sommato sui comuni (${countyVintage}).`, derived: true }),
      F(p, fp.label, fp.format, { unit: fp.unit, source: fp.source, group: groupOf(p), lens: COUNTY_LENS[p], description: `${fp.description} Conteggi sommati sui comuni ÷ somma delle rispettive popolazioni di base (${countyVintage}).`, derived: true }),
    ];
  })].filter(Boolean) : [];

  // --- roll-ups from counties -------------------------------------------------------------------------------------
  const roll = { states: new Map(), metros: new Map() };
  const cRows = [];
  if (counties) {
    const col = Object.fromEntries(counties.columns.map((k, j) => [k, j]));
    counties.rows.forEach((r, i) => cRows.push({ r, i }));
    const add = (map, key, r) => {
      if (key == null) return;
      let a = map.get(key);
      if (!a) map.set(key, (a = { pop: 0, land: 0, s: {}, wt: {}, n: {}, d: {}, dn: {}, dp: {}, zp: {} }));
      const pop = r[col.population];
      if (fin(pop)) a.pop += pop;
      if (fin(r[col.land_km2])) a.land += r[col.land_km2];
      for (const k of ROLLUP) {
        if (k === "density") continue;
        const v = r[col[k]];
        if (fin(v) && fin(pop) && pop > 0) {
          a.s[k] = (a.s[k] || 0) + v * pop;
          a.wt[k] = (a.wt[k] || 0) + pop;
        }
      }
      for (const [n, p] of SUMS) {
        if (col[n] == null) continue;
        const c = r[col[n]], s = col[p] != null ? r[col[p]] : null;
        if (!fin(c)) continue;
        a.n[n] = (a.n[n] || 0) + c;
        // A county with a zero count (share 0) has no implied base: it is estimated from its population at the
        // base-to-population ratio of the other counties (if every county is zero the share stays null, not 0).
        if (fin(s) && s > 0) {
          a.d[n] = (a.d[n] || 0) + c / s;
          a.dn[n] = (a.dn[n] || 0) + c;
          if (fin(pop)) a.dp[n] = (a.dp[n] || 0) + pop;
        } else if (c === 0 && fin(pop)) a.zp[n] = (a.zp[n] || 0) + pop;
      }
    };
    for (const { r } of cRows) {
      add(roll.states, r[col.state], r);
      add(roll.metros, r[col.cbsa], r);
    }
  }
  const rolled = (map, key) => {
    const a = map.get(key);
    const out = {};
    if (!a) return out;
    out.density = a.land > 0 ? a.pop / a.land : null;
    out.land_km2 = a.land || null;
    for (const k of ROLLUP) if (k !== "density") out[k] = a.wt[k] ? a.s[k] / a.wt[k] : null;
    for (const [n, p] of SUMS) {
      out[n] = a.n[n] ?? null;
      const zeroBase = a.zp[n] && a.dp[n] ? (a.zp[n] * a.d[n]) / a.dp[n] : 0;
      out[p] = a.d[n] > 0 ? a.dn[n] / (a.d[n] + zeroBase) : null;
    }
    return out;
  };

  const econValues = (o) => ({
    population: o.population ?? null,
    growth: o.growth ?? null,
    gdp: o.gdp ?? o.yields?.gold ?? null,
    gdp_pc: ratio(o.gdp ?? o.yields?.gold, o.population),
    median_income: o.median_income ?? null,
    median_rent: o.median_rent ?? null,
    home_value: o.home_value ?? null,
    affordability: ratio(o.median_income, o.home_value),
    rent_burden: o.rent_burden ?? null,
    unemployment: o.unemployment ?? null,
    employed: o.employed ?? null,
    jobs_total: jobsTotal(o), // denominatore delle quote di addetti (vedi jobs.js)
    hightech: o.hightech ?? null, hightech_n: o.hightech_n ?? null, asia_n: o.asia_n ?? null,
    horizon_pc: o.horizon_pc ?? null, horizon_eur: o.horizon_eur ?? null, horizon_n: o.horizon_n ?? null,
    innov: o.innov ?? null, innov_per10k: o.innov_per10k ?? null,
    startups: o.startups ?? null, pmi: o.pmi ?? null, incubators: o.incubators ?? null,
    innov_female_share: ratio(o.innov_female, o.innov), innov_young_share: ratio(o.innov_young, o.innov),
    startup_specialty: o.startup_specialty ? nation.innov_note?.sections?.[o.startup_specialty.section] || o.startup_specialty.section : null,
    startup_specialty_lq: o.startup_specialty?.lq ?? null,
    spec_section: o.startup_specialty?.section ?? null, spec_n: o.startup_specialty?.n ?? null,
    spec_share: o.startup_specialty?.share ?? null, spec_nat: o.startup_specialty?.nat_share ?? null,
    ...Object.fromEntries((nation.yields || []).filter((y) => !["usd", "eur"].includes(y.unit)).map((y) => [`y_${y.key}`, o.yields?.[y.key] ?? null])),
  });

  // --- resources by place ---------------------------------------------------------------------------------------
  const items = resources?.items || [];
  const typeById = new Map((resources?.types || []).map((t) => [t.id, t]));
  const mwByMetro = new Map();
  items.forEach((it) => {
    if (typeById.get(it.type)?.unit !== "MW" || !fin(it.value) || !it.cbsa) return;
    mwByMetro.set(it.cbsa, (mwByMetro.get(it.cbsa) || 0) + it.value);
  });

  // --- states ---------------------------------------------------------------------------------------------------
  const stateRows = (Array.isArray(states) ? states : []).map((s, idx) => ({
    key: s.abbr, name: s.name, sub: s.abbr, level: "states", ref: idx,
    v: {
      name: s.name, abbr: s.abbr, ...econValues(s), ...rolled(roll.states, s.abbr),
      ...Object.fromEntries(LAND_KEYS.map((k) => [`land_${k}`, s.land?.[k] ?? null])),
      energy_mw: s.energy ? s.energy.total : null,
    },
  }));
  const landFields = LAND_KEYS.map((k) => F(`land_${k}`, LAND_LABEL[k], "pct", { unit: "quota di superficie", source: "nlcd", group: "Territorio", description: `Quota di territorio a ${LAND_LABEL[k].toLowerCase()} (media sugli esagoni dell'area).`, lens: k === "forest" ? "forest" : k === "developed" ? "developed" : null }));
  const energyField = F("energy_mw", "Potenza mappata", "mw", { unit: "MW dei siti mappati", source: "eia_860m", group: "Energia", description: "Potenza dei siti energetici mappati come risorse (ogni tipo sopra la sua soglia di dimensione): non è la capacità di generazione totale." });
  const states_ = makeLevel({
    id: "states", label: "Regioni", noun: "regione",
    rows: stateRows,
    fields: [F("name", "Regione", "text", { group: "Nome" }), ...econFields("acs_1yr"), ...rollupFields(), F("land_km2", "Superficie", "km2", { unit: "km²", source: "census_gazetteer", group: "Territorio", derived: true }), ...landFields, energyField],
    highlight: (rows) => ({ states: new Set(rows.map((r) => r.ref)) }),
    rowAtCell: (cell, byKey) => (owner[cell] >= 0 ? stateRows[owner[cell]] || null : null),
    focus: (row) => app.selectState(row.ref, { fly: true }),
    cellsOf: (row) => stateCells.get(row.ref) || [],
  });

  // --- metros ---------------------------------------------------------------------------------------------------
  const metroRows = cities.map((c) => ({
    key: c.id, name: c.name, sub: (c.states || []).join("–"), level: "metros", ref: c,
    v: {
      name: c.name, states: (c.states || []).join("–"), kind: c.metro === false ? "Piccola" : "Metropolitana",
      ...econValues(c), ...rolled(roll.metros, c.id), energy_mw: mwByMetro.get(c.id) ?? 0,
    },
  }));
  const metroByCity = new Map(metroRows.map((r) => [r.ref, r]));
  const metros = makeLevel({
    id: "metros", label: "Città", noun: "città",
    rows: metroRows,
    fields: [F("name", "Città", "text", { group: "Nome" }), F("states", "Regioni", "text", { group: "Nome" }), F("kind", "Tipo", "text", { group: "Nome", description: "Città metropolitana o provincia più piccola." }), ...econFields("acs_1yr"), ...rollupFields(), F("land_km2", "Superficie", "km2", { unit: "km²", source: "census_gazetteer", group: "Territorio", derived: true }), energyField],
    highlight: (rows, o = {}) => {
      const cells = new Set();
      for (const r of rows) for (const c of r.ref.footprint || [r.ref.cell]) cells.add(c);
      return { cells, cities: rows.length <= (o.ringMax ?? 30) ? new Set(rows.map((r) => r.key)) : undefined };
    },
    rowAtCell: (cell) => { const c = cellMetro.get(cell); return c ? metroByCity.get(c) : null; },
    focus: (row) => app.selectCity(row.ref, { fly: true }),
    cellsOf: (row) => row.ref.footprint || [row.ref.cell],
  });

  // --- counties ---------------------------------------------------------------------------------------------------
  let counties_ = null;
  if (counties) {
    const cols = counties.columns;
    const cityName = new Map(cities.map((c) => [c.id, c.name]));
    // counties.json carries the faith_tradition category id; tables and filters read better with its name.
    const tradName = new Map((app.lensById?.get("faith_tradition")?.categories || []).map((c) => [c.id, c.name]));
    const countyRows = cRows.map(({ r, i }) => {
      const v = {};
      cols.forEach((k, j) => (v[k] = r[j]));
      v.metro = v.cbsa ? cityName.get(v.cbsa) || null : null;
      if (v.faith_tradition != null) v.faith_tradition = tradName.get(v.faith_tradition) || v.faith_tradition;
      return { key: v.geoid, name: shortCounty(v.name), full: v.name, sub: v.state, level: "counties", ref: i, v };
    });
    // counties.json rows follow world.json counties; map by geoid anyway in case they ever diverge.
    const worldIdx = new Map((w.raw.counties || []).map((c, k) => [c.geoid, k]));
    for (const row of countyRows) row.ref = worldIdx.get(row.key) ?? row.ref;
    const rowByWorld = new Map(countyRows.map((r) => [r.ref, r]));
    // Counties smaller than a hex own no cell: counties.json `cell` (the hex nearest the county's centre) stands in.
    const cellsOfRow = (r) => countyCells.get(r.ref) || (Number.isInteger(r.v.cell) ? [r.v.cell] : []);
    const fields = counties.fields.filter((f) => f.key !== "cbsa" && f.key !== "geoid" && f.key !== "cell").map((f) => ({
      ...F(f.key, f.key === "name" ? "Comune" : f.label, f.format, { unit: f.unit, higher_is: f.higher_is, source: f.source, description: f.description, lens: COUNTY_LENS[f.key], group: groupOf(f.key) }),
    }));
    fields.splice(2, 0, F("metro", "Città", "text", { group: "Nome", description: "La città (provincia o città metropolitana) a cui appartiene il comune, se è sulla mappa." }));
    counties_ = makeLevel({
      id: "counties", label: "Comuni", noun: "comune",
      rows: countyRows, fields,
      highlight: (rows) => {
        const cells = new Set();
        for (const r of rows) for (const c of cellsOfRow(r)) cells.add(c);
        return { cells };
      },
      rowAtCell: (cell) => (countyOf[cell] >= 0 ? rowByWorld.get(countyOf[cell]) || null : null),
      focus: (row) => {
        let cells = cellsOfRow(row);
        // A county smaller than a hex owns no cell: frame its metro instead, or open its state.
        if (!cells.length && row.v.cbsa) cells = cities.find((c) => c.id === row.v.cbsa)?.footprint || [];
        if (!cells.length) return app.selectState(row.v.state, { fly: true });
        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
        for (const c of cells) {
          const x = grid.cx(c), y = grid.cy(c);
          x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
        }
        const R = grid.R * 6;
        frameBox(app, { x0: x0 - R, y0: y0 - R, x1: x1 + R, y1: y1 + R }, { pad: 24, maxScale: 2.4 });
      },
      cellsOf: (row) => cellsOfRow(row),
    });
  }

  const countiesOffMap = counties_ ? counties_.rows.filter((r) => !counties_.cellsOf(r).length).length : 0; // no hex, not even a stand-in
  return {
    app, nation, nat, vintage, countyVintage, countiesOffMap,
    lfs: Number.isFinite(nation.unemployment_note?.lfs_rate) ? { rate: nation.unemployment_note.lfs_rate, year: nation.unemployment_note.lfs_year } : null,
    levels: { states: states_, metros, counties: counties_ },
    stateCells, countyCells, cellMetro, metroByCity,
    items, typeById,
    source: (id) => srcTitle.get(id) || srcTitle.get(US_SOURCE[id]) || null,
  };
}

/** Nomi dei comuni per tabelle e grafici: in Italia nessun suffisso da accorciare, il nome resta com'è. */
export function shortCounty(name) {
  return String(name || "").replace(/ County$/, " Co.").replace(/ Parish$/, " Par.");
}

function groupOf(k) {
  if (["population", "density", "median_age", "foreign_born", "growth"].includes(k)) return "Persone";
  if (["income", "home_value", "poverty", "homeownership", "uninsured"].includes(k)) return "Benessere";
  if (["bachelors", "broadband"].includes(k)) return "Conoscenza";
  if (["startups_n", "pmi_n", "incubators_n", "innov", "hightech_n", "asia_n", "hightech", "horizon_n", "horizon_eur", "horizon_pc"].includes(k)) return "Innovazione";
  if (["commute"].includes(k)) return "Vita quotidiana";
  if (["forest", "crop", "pasture", "developed", "land_km2"].includes(k)) return "Territorio";
  if (["name", "state", "metro"].includes(k)) return "Nome";
  if (["faith", "faith_tradition"].includes(k)) return "Fede";
  if (["amenities", "mhlth", "loneliness"].includes(k)) return "Qualità della vita";
  if (["disasters"].includes(k)) return "Rischi";
  if (["veterans", "veterans_pct", "armed_forces", "armed_forces_pct"].includes(k)) return "Difesa";
  return "Altro";
}

function makeLevel(def) {
  const fieldByKey = new Map(def.fields.map((f) => [f.key, f]));
  const byKey = new Map(def.rows.map((r) => [r.key, r]));
  return {
    ...def,
    byKey,
    field: (k) => fieldByKey.get(k) || null,
    value: (row, k) => row.v[k] ?? null,
    numericFields: () => def.fields.filter((f) => f.format !== "text"),
    /** Add fields after the fact (optional files that load on demand); a key already present is skipped. */
    addFields(list) {
      for (const f of list) {
        if (fieldByKey.has(f.key)) continue;
        def.fields.push(f);
        fieldByKey.set(f.key, f);
      }
    },
  };
}

// --- fields from files that load on demand ------------------------------------------------------------------------
// extendData(data, names) loads the named files (military, districts, citizens) through app.loadData and adds their
// columns to the levels once per data model. Missing files (null) add nothing. Returns the loaded files by name.
const F4 = (key, label, format, o = {}) => ({ key, label, format, unit: o.unit || null, higher_is: o.higher_is || "neutral", source: o.source || "", description: o.description || "", lens: o.lens || null, group: o.group || "Altro", derived: !!o.derived });

export async function extendData(data, names) {
  const app = data.app;
  const files = Object.fromEntries(await Promise.all(names.map(async (n) => [n, await app.loadData(n).catch(() => null)])));
  data.extended ??= new Set();
  for (const n of names) {
    if (data.extended.has(n) || !files[n]) continue;
    data.extended.add(n);
    try {
      if (n === "military") extendMilitary(data, files[n]);
      if (n === "districts") extendDistricts(data, files[n]);
      if (n === "citizens") extendCitizens(data, files[n]);
    } catch (err) {
      console.error(`advisors: could not add the ${n} columns`, err);
    }
  }
  return files;
}

function extendMilitary(data, mil) {
  const { states, metros } = data.levels;
  const v = mil.vintage || {};
  const instBy = (k) => {
    const m = new Map();
    for (const it of mil.installations || []) if (it[k]) m.set(it[k], (m.get(it[k]) || 0) + 1);
    return m;
  };
  const byState = instBy("state"), byMetro = instBy("cbsa");
  const src = { personnel: "dmdc_personnel", spending: "oldcc_spending" };
  states.addFields([
    F4("mil_active", "Militari in servizio", "int", { unit: "persone, per regione di servizio", source: src.personnel, group: "Difesa", description: `Personale in servizio attivo di tutte le forze, Guardia Costiera inclusa, per regione di servizio (${v.personnel || "dati ufficiali"}). Esclude gran parte del personale in missione o in servizio temporaneo.` }),
    F4("mil_guard_reserve", "Riserva", "int", { unit: "persone", source: src.personnel, group: "Difesa", description: `Membri della riserva per regione (${v.personnel || "dati ufficiali"}).` }),
    F4("mil_civilian", "Civili della Difesa", "int", { unit: "persone", source: src.personnel, group: "Difesa", description: `Dipendenti civili del Ministero della Difesa per regione di servizio (${v.personnel || "dati ufficiali"}).` }),
    F4("def_spending", "Spesa per la difesa", "money", { unit: "€ all'anno", source: src.spending, group: "Difesa", description: `Contratti, contributi e stipendi della difesa nella regione (${v.spending || "dati ufficiali"}). I contratti seguono il luogo di esecuzione, non dove sono le basi.` }),
    F4("def_per_resident", "Spesa difesa per abitante", "usd", { unit: "€ per residente", source: src.spending, group: "Difesa", description: `Spesa per la difesa ÷ residenti, come pubblicata (${v.spending || "dati ufficiali"}).` }),
    F4("def_pct_gdp", "Difesa su valore aggiunto", "pct", { unit: "del valore aggiunto regionale", source: src.spending, group: "Difesa", description: `Spesa per la difesa ÷ valore aggiunto regionale, come pubblicata (${v.spending || "dati ufficiali"}).` }),
    F4("installations", "Installazioni", "int", { unit: "siti", source: "mirta", group: "Difesa", description: `Installazioni militari attive, semi-attive e in custodia nella regione (${v.installations || "dati ufficiali"}). Le dimensioni non sono confrontabili: un sito può essere un ufficio o un poligono di addestramento.` }),
  ]);
  for (const r of states.rows) {
    const s = mil.states?.[r.key];
    const p = s?.personnel, sp = s?.spending;
    Object.assign(r.v, {
      mil_active: p?.active?.total ?? null, mil_guard_reserve: p?.guard_reserve?.total ?? null, mil_civilian: p?.civilian?.total ?? null,
      def_spending: sp?.total ?? null, def_per_resident: sp?.per_resident ?? null, def_pct_gdp: sp?.pct_gdp ?? null,
      installations: s ? byState.get(r.key) || 0 : null,
    });
  }
  metros.addFields([
    F4("encampment", "Presidio", "text", { source: "mirta", group: "Difesa", description: `Fortezza o presidio quando la città supera la regola dell'accampamento; vuoto altrimenti. ${mil.rules?.encampment || mil.rule || ""}` }),
    F4("installations", "Installazioni", "int", { unit: "siti", source: "mirta", group: "Difesa", description: `Installazioni militari il cui punto cade nei comuni della città (${v.installations || "dati ufficiali"}). Le dimensioni non sono confrontabili.` }),
  ]);
  for (const r of metros.rows) {
    const c = mil.cities?.[r.key];
    r.v.encampment = c ? (c.tier === "fortress" ? "Fortezza" : "Presidio") + (c.naval ? " (navale)" : "") : null;
    r.v.installations = byMetro.get(r.key) || 0;
  }
}

function extendDistricts(data, d) {
  const { metros, counties } = data.levels;
  const cat = new Map((d.catalog || []).map((c) => [c.id, c]));
  const vint = d.vintage || "ISTAT";
  const lb = (x) => (x?.lower_bound ? " (almeno)" : "");
  metros.addFields([
    F4("city_type", "Tipo di città", "text", { source: "bls_qcew", group: "Distretti", description: `Il distintivo della città: prende il nome dal distretto più forte, per la specializzazione quando è almeno 3 volte la quota nazionale di posti di lavoro (${vint}). Vuoto: nessun distretto supera la soglia (economia diversificata).` }),
    F4("districts", "Distretti", "text", { source: "bls_qcew", group: "Distretti", description: `Distretti industriali a cui la città ha diritto, dal più forte. ${d.rule?.text || ""}` }),
    F4("n_districts", "Numero di distretti", "int", { source: "bls_qcew", group: "Distretti", description: "Quanti distretti superano la regola (fino a 5)." }),
    F4("qcew_jobs", "Posti di lavoro", "int", { unit: "posti di lavoro, dove ha sede l'impresa", source: "bls_qcew", group: "Distretti", description: `Media annua dei posti di lavoro, sommati sui comuni (${vint}). Contati dove ha sede l'impresa, a differenza dei dati sui residenti (dove vivono le persone).` }),
    F4("top_industry", "Settore più specializzato", "text", { source: "bls_qcew", group: "Distretti", description: "Il settore di dettaglio (tra quelli considerati) con il quoziente di localizzazione più alto e almeno 1.000 posti di lavoro." }),
    F4("top_lq", "Suo quoziente di localizzazione", "lq", { unit: "× la quota nazionale di posti di lavoro", source: "bls_qcew", group: "Distretti", description: "Quoziente di localizzazione del settore più specializzato: la sua quota dei posti di lavoro della città ÷ la sua quota in Italia. Un limite inferiore dove alcuni comuni non erano disponibili." }),
  ]);
  for (const r of metros.rows) {
    const c = d.cities?.[r.key];
    const top = c?.top?.[0];
    Object.assign(r.v, {
      city_type: c?.badge?.label ?? null,
      districts: c ? (c.districts || []).map((x) => cat.get(x.id)?.name || x.id).join(", ") || null : null,
      n_districts: c ? (c.districts || []).length : null,
      qcew_jobs: c?.emp ?? null,
      top_industry: top ? `${d.industries?.[top.naics]?.title || top.naics}${lb(top)}` : null,
      top_lq: top?.lq ?? null,
    });
  }
  if (counties && d.counties) {
    counties.addFields([
      F4("districts", "Distretti", "text", { source: "bls_qcew", group: "Distretti", description: `Distretti industriali a cui il comune ha diritto, dal più forte (${vint}). ${d.rule?.county_note || ""}` }),
      F4("qcew_jobs", "Posti di lavoro", "int", { unit: "posti di lavoro, dove ha sede l'impresa", source: "bls_qcew", group: "Distretti", description: `Media annua dei posti di lavoro (${vint}).` }),
    ]);
    for (const r of counties.rows) {
      const c = d.counties[r.key];
      r.v.districts = c ? (c.districts || []).map((x) => cat.get(x[0])?.name || x[0]).join(", ") || null : null;
      r.v.qcew_jobs = c?.emp ?? null;
    }
  }
}

// Citizens: a few telling shares of each ACS row (the City View draws the whole mix as person icons).
// italiaciv: the citizens' fields come from the file's own categories (Italian sectors, ages, titles, citizenship),
// each with the source of its row.
const CZ_SOURCE = { workforce: "istat_occupati_2021", age: "istat_popolazione", education: "istat_istruzione", nativity: "istat_stranieri" };
function extendCitizens(data, cz) {
  const { metros } = data.levels;
  const vint = cz.vintage || "ISTAT";
  const label = new Map(Object.entries(cz.groups || {}).flatMap(([row, list]) => list.map((g) => [`${row}.${g.key}`, g.label])));
  const rowDesc = cz.rows || {};
  const grp = { workforce: "Cittadini: lavoro", age: "Cittadini: età", education: "Cittadini: istruzione", nativity: "Cittadini: cittadinanza" };
  const CZ = Object.entries(cz.groups || {}).flatMap(([row, list]) => list.map((g) => [row, g.key, g.short || g.label]));
  metros.addFields([
    ...CZ.map(([row, key, lbl]) => F4(`cz_${key}`, lbl, "pct", {
      unit: `quota di ${(rowDesc[row] || row).toLowerCase()}`, source: CZ_SOURCE[row] || "istat_popolazione", group: grp[row] || "Cittadini",
      description: `${label.get(`${row}.${key}`) || lbl}: quota di ${(rowDesc[row] || row).toLowerCase()} (${vint}).`,
    })),
    F4("cz_median_age", "Età mediana", "years", { unit: "anni", source: "istat_popolazione", group: grp.age, description: `Età mediana dei residenti (${vint}): la mediana propria dell'area, non una media dei comuni.` }),
    F4("cz_degree", "Laurea o più", "pct", { unit: "degli adulti 25+", source: "istat_istruzione", group: grp.education, description: `Adulti di 25 anni e più con laurea o titolo superiore (${vint}).` }),
    F4("cz_specialist", "Cittadino più sovrarappresentato", "text", { source: "istat_popolazione", group: "Cittadini", description: `La categoria più sovrarappresentata rispetto alla quota nazionale (almeno 1,5×). ${cz.rule?.text || ""}` }),
  ]);
  for (const r of metros.rows) {
    const c = cz.cities?.[r.key];
    for (const [row, key] of CZ) r.v[`cz_${key}`] = c?.[row]?.shares?.[key] ?? null;
    r.v.cz_median_age = c?.age?.median ?? null;
    r.v.cz_degree = c?.education?.bachelors_plus ?? null;
    const sp = (c?.specialists || []).find((s) => s.ratio >= 1);
    r.v.cz_specialist = sp ? `${label.get(`${sp.row}.${sp.key}`) || sp.key} ×${fx(sp.ratio, 1)}${c.reliable === false ? " (piccola: approssimato)" : ""}` : null;
  }
}

/** The highlight for a set of rows of one level, with defaults (gold outline, other land dimmed when asked). */
export function rowsHighlight(level, rows, opts = {}) {
  if (!level || !rows || !rows.length) return null;
  const one = rows.length === 1 ? rows[0] : null;
  const label = opts.label ?? (one ? (one.level === "states" ? one.name : `${one.full || one.name}${one.sub ? `, ${one.sub}` : ""}`) : "");
  return { ...level.highlight(rows, opts), dimOthers: !!opts.dim, color: opts.color, label };
}
