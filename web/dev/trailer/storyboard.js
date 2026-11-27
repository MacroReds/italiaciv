// Lo storyboard del trailer: scene, movimenti di camera e parole a schermo. Ogni numero mostrato viene da web/data al
// momento del disegno (vedi `gatherFacts` e le scene sotto); qui dentro non c'è nessun dato scritto a mano.
//
// Per rifare il trailer col nome o l'indirizzo del sito, modifica CONFIG e premi di nuovo "Disegna".
export const CONFIG = {
  title: "L'Italia",
  subtitle: "come una mappa di strategia — costruita da dati pubblici",
  url: "italiaciv.dotlink.ai", // segnaposto: indirizzo definitivo da confermare ("" mostra la riga cta)
  cta: "Open source · link qui sotto", // mostrata nella scheda finale se url è vuoto ("" nasconde la riga)
};

import {
  titleCard, endCard, caption, chip, lensLegend, cityPanel, pulseRing, vignette, darken,
  win, smooth, lerp, clamp01,
} from "./overlays.js";
import { eurM2, eurM2Month, money, pct, popShort, euros, yieldValue } from "../../js/format.js";

export const FPS = 30;
export const W = 1920, H = 1080;
const FADE = 0.45; // dissolvenza tra le scene, s

// --- testi e fonti ------------------------------------------------------------------------------------------------
const stripParen = (s) => String(s || "").replace(/\s*\(.*?\)\s*/g, " ").replace(/\s+/g, " ").trim();
// Nomi brevi a schermo per le fonti (i titoli interi sono in sources.json e nell'Almanacco); l'anno si legge dal titolo.
const SHORT = {
  etopo: "NOAA ETOPO", worldcover: "ESA WorldCover", ade_omi: "Agenzia delle Entrate, OMI", mef_redditi: "MEF, redditi IRPEF",
  natural_earth_roads: "Natural Earth", istat_porti: "ISTAT, trasporto marittimo", istat_aeroporti: "ISTAT, trasporto aereo",
  osm_centrali: "OpenStreetMap", wikidata_unesco: "Wikidata", wikidata_parchi: "Wikidata", mur_atenei: "MUR",
};
function srcLabel(s) {
  if (!s) return "";
  if (!SHORT[s.id]) return stripParen(s.title);
  const y = /\b(19|20)\d\d\b/.exec(s.title) || /\b(19|20)\d\d\b/.exec(s.vintage || "");
  return SHORT[s.id] + (y ? ` ${y[0]}` : "");
}
// Gli enti della scheda finale: il nome dell'ente prima della prima virgola o parentesi, senza ripetizioni.
const PUB = { "Ministero dell'Economia e delle Finanze": "MEF", "OpenStreetMap contributors": "OpenStreetMap",
  "NOAA National Centers for Environmental Information": "NOAA", "European Space Agency": "ESA", "OurAirports": "OurAirports" };
function publishers(sources) {
  const out = [];
  for (const s of sources) {
    const first = String(s.publisher || "").split(/\s*[,(;]\s*/)[0].trim();
    const name = PUB[first] || first;
    if (name && !out.includes(name)) out.push(name);
  }
  return out;
}
/** Confronto con l'Italia, come le righe del pannello città dell'app: freccia, valore nazionale, tono. */
function versusItaly(v, nv, fmt, higherIsGood) {
  if (v == null || nv == null || nv === 0) return null;
  const ratio = v / nv;
  const near = Math.abs(ratio - 1) < 0.03;
  const tone = near || higherIsGood == null ? "" : (higherIsGood ? ratio >= 1 : ratio <= 1) ? "good" : "bad";
  return { text: `${near ? "≈" : ratio > 1 ? "▲" : "▼"} Italia ${fmt(nv)}`, tone };
}

// --- camera -----------------------------------------------------------------------------------------------------
/** Interpolate two camera keys: position linearly, zoom geometrically (so a zoom feels even). */
function camAt(a, b, k) {
  return { x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), rpx: Math.exp(lerp(Math.log(a.rpx), Math.log(b.rpx), k)) };
}
/** A zoom between two keys that keeps the ground under the moving point steady (no swing): the position follows
 *  1/zoom, not time. */
function camZoom(a, b, k) {
  const rpx = Math.exp(lerp(Math.log(a.rpx), Math.log(b.rpx), k));
  const u = Math.abs(1 / b.rpx - 1 / a.rpx) < 1e-9 ? k : (1 / rpx - 1 / a.rpx) / (1 / b.rpx - 1 / a.rpx);
  return { x: lerp(a.x, b.x, u), y: lerp(a.y, b.y, u), rpx };
}
/** Slow-in, mostly constant speed, slow-out: for drifts that should never look parked. */
/** Quintic smootherstep: an even softer start and stop than smooth(). */
const smoother = (k) => { k = clamp01(k); return k * k * k * (k * (6 * k - 15) + 10); };
const glide = (k) => 0.35 * clamp01(k) + 0.65 * smooth(k);

/** Tutto ciò che lo storyboard legge dai dati, raccolto una volta (così le parole si controllano in un punto solo). */
function gatherFacts(stage) {
  const { data, w } = stage;
  const g = w.grid;
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (let i = 0; i < g.size; i++) {
    if (w.raw.owner[i] < 0) continue;
    const x = g.cx(i), y = g.cy(i);
    x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
  }
  const land = { x0, y0, x1, y1, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2 };
  // zoom sull'intera mappa: l'Italia riempie il quadro da 1280×720 px css con un po' di margine
  const css = { w: W / stage.dpr, h: H / stage.dpr };
  const homeRpx = Math.min((css.w * 0.94) / (x1 - x0 + 2 * g.R), (css.h * 0.9) / (y1 - y0 + 2 * g.R)) * g.R;
  const src = new Map(data.sources.map((s) => [s.id, s]));
  const city = (name) => {
    const c = data.cities.find((c) => c.name === name);
    if (!c) throw new Error(`storyboard: la città "${name}" non c'è in cities.json`);
    return c;
  };
  return { land, homeRpx, src, city, css };
}

/**
 * Costruisce l'elenco delle scene. Ogni scena: {id, t0, t1, render(sec) → [{view, alpha}] (livelli di mappa da
 * mescolare, in ordine), overlay(ctx, sec, frame)} dove sec è il tempo locale della scena e frame = {toScreen(x, y) →
 * pixel d'uscita}. Gli id sono letti da score.js (la colonna sonora si aggancia ai tempi e alle `cues` delle scene).
 */
export function buildStoryboard(stage, cfg = CONFIG) {
  const { data } = stage;
  const F = gatherFacts(stage);
  const { land, homeRpx, src } = F;
  const nat = data.nation.nation;
  const shots = [];
  const shot = (s) => { shots.push(s); return s; };
  const WIDE = { banners: false, resources: false, labels: false }; // aspetto a mappa intera: niente banner né nomi

  // Transizioni (`trans` sulla scena che entra): "dip" = passa dal buio (solo dopo il titolo), "punch" = taglio con
  // zoom tra luoghi lontani, "cut" = la camera prosegue dall'ultimo fotogramma della scena prima. Tempi assoluti, s.
  const T_PAN = 3.0, T_NORD = 6.2, T_RIS = 11.2, T_LENS = 15.4, T_CITY = 20.0, T_COAST = 24.4, T_END = 27.6, T_OUT = 30;

  // 1. Titolo sulla mappa intera, lenta spinta in avanti. A fotogramma 0 la mappa è già mezza accesa. ------------
  shot({
    id: "title", t0: 0, t1: T_PAN + 0.2,
    render: (t) => [{ view: { ...camAt({ x: land.cx, y: land.cy, rpx: homeRpx * 0.98 }, { x: land.cx + 40, y: land.cy - 10, rpx: homeRpx * 1.1 }, t / 3.3), ...WIDE } }],
    overlay(ctx, t) {
      darken(ctx, W, H, 0.42);
      vignette(ctx, W, H, 0.85);
      titleCard(ctx, W, H, cfg, win(t, -0.5, T_PAN + 0.15, 0.9, 0.4), clamp01((t + 0.4) / 1.6));
    },
  });

  // 2. Panoramica: dalle Alpi (Bolzano) alla Sicilia (Palermo), una lunga discesa lungo lo Stivale. ---------------
  const bolzano = F.city("Bolzano"), palermo = F.city("Palermo");
  const PAN_T = T_NORD - T_PAN;
  const panA = { x: bolzano.x, y: bolzano.y + 650, rpx: homeRpx * 2.3 };
  const panB = { x: palermo.x, y: palermo.y - 650, rpx: homeRpx * 2.3 };
  const etopo = src.get("etopo"), cover = src.get("worldcover");
  shot({
    id: "panorama", t0: T_PAN, trans: "dip", t1: T_NORD,
    render: (t) => [{ view: { ...camAt(panA, panB, glide(t / (PAN_T + 0.2))), banners: false, labels: false } }],
    overlay(ctx, t) {
      caption(ctx, W, H, {
        kicker: "Panoramica",
        title: "Dalle Alpi alla Sicilia",
        sub: "Rilievo e copertura del suolo colorano ogni esagono",
        source: [etopo, cover].filter(Boolean).map(srcLabel).join(" · "),
      }, win(t, 0.45, PAN_T + 0.05, 0.45, 0.3), clamp01((t - 0.45) / 0.6));
    },
  });

  // 3. Volo sul Nord: da Milano ai laghi, fino a Venezia, mentre entrano strade, ferrovie, porti e aeroporti. ------
  const milano = F.city("Milano"), venezia = F.city("Venezia");
  const infra = data.infrastructure;
  const nPorti = stage.model.ports.length, nAero = stage.model.airports.length; // quelli che la mappa disegna
  const portYear = infra.ports?.[0]?.year, aeroYear = infra.airports?.[0]?.year;
  const NORD_T = T_RIS - T_NORD;
  const NORD_STAGES = [
    { at: 0.9, on: { roads: true, rail: true }, chip: { icon: "t-road", label: "Autostrade e ferrovie", sub: stripParen(infra.vintage.roads) } },
    { at: 2.0, on: { hubs: true }, chip: { icon: "d-harbor", label: `${nPorti} porti · ${nAero} aeroporti`, sub: `Per merci e passeggeri: ISTAT ${portYear === aeroYear ? portYear : `${portYear}-${aeroYear}`}` } },
  ];
  const nordLayers = (n) => Object.assign({}, ...NORD_STAGES.slice(0, n).map((s) => s.on));
  const nordA = { x: milano.x - 450, y: milano.y - 120, rpx: 11 };
  const nordB = { x: venezia.x + 380, y: venezia.y - 80, rpx: 10 };
  shot({
    id: "nord", t0: T_NORD, trans: "punch", t1: T_RIS,
    cues: NORD_STAGES.map((s) => s.at + 0.1), // ogni livello che compare (score.js suona una campana)
    render(t) {
      const cam = camAt(nordA, nordB, glide(t / (NORD_T + 0.35)));
      let n = 0;
      while (n < NORD_STAGES.length && t >= NORD_STAGES[n].at + 0.45) n++;
      const base = { ...cam, resources: false };
      const out = [{ view: { ...base, layers: nordLayers(n) } }];
      if (n < NORD_STAGES.length && t > NORD_STAGES[n].at) out.push({ view: { ...base, layers: nordLayers(n + 1) }, alpha: smooth((t - NORD_STAGES[n].at) / 0.45) });
      return out;
    },
    overlay(ctx, t, frame) {
      let y = 70;
      for (const s of NORD_STAGES) {
        const a = win(t, s.at, NORD_T - 0.1, 0.4, 0.3);
        if (a > 0) chip(ctx, 80 - (1 - smooth((t - s.at) / 0.4)) * 40, y, s.chip, a, { size: 0.9 });
        y += 86;
      }
      const a = win(t, 0.4, NORD_T - 0.05, 0.45, 0.3);
      for (const c of [milano, venezia]) {
        const [sx, sy] = frame.toScreen(c.x, c.y);
        pulseRing(ctx, sx, sy, frame.cam.scale * stage.R * 1.5 * 2.2, a * 0.8, t);
      }
      caption(ctx, W, H, {
        kicker: "Il Nord",
        title: `${milano.name}, i laghi, ${venezia.name}`,
        sub: "Strade, binari, porti e piste: tutto da fonti pubbliche",
        source: [src.get("natural_earth_roads"), src.get("istat_porti")].filter(Boolean).map(srcLabel).join(" · "),
      }, a, clamp01((t - 0.4) / 0.6));
    },
  });

  // 4. Risorse e meraviglie: da Firenze a Roma compaiono le centrali, i siti UNESCO, i parchi e le università. -----
  const firenze = F.city("Firenze"), roma = F.city("Roma");
  const won = data.wonders.wonders;
  const nUnesco = won.filter((x) => x.rule === "unesco").length;
  const nParks = won.filter((x) => x.rule === "national_park").length;
  const nUni = won.filter((x) => x.rule === "research_university").length;
  const nCentrali = data.resources.items.length;
  const RIS_T = T_LENS - T_RIS;
  const RIS_STAGES = [
    { at: 0.9, res: true, chip: { icon: "r-gas_plant", label: `${nCentrali} centrali elettriche`, sub: `${srcLabel(src.get("osm_centrali"))}, potenza dichiarata` } },
    { at: 1.7, on: { wonders: true }, chip: { icon: "w-landmark", label: `${nUnesco} siti UNESCO`, sub: "Patrimonio dell'umanità, posizioni da Wikidata" } },
    { at: 2.5, chip: { icon: "w-park", label: `${nParks} parchi nazionali · ${nUni} università`, sub: `Wikidata · MUR, iscritti a.a. ${data.wonders.national.academic_year}` } },
  ];
  const risLayers = (n) => Object.assign({ roads: true, rail: true, hubs: true }, ...RIS_STAGES.slice(0, n).map((s) => s.on || {}));
  const risRes = (n) => RIS_STAGES.slice(0, n).some((s) => s.res);
  const risA = { x: firenze.x - 250, y: firenze.y - 150, rpx: 12 };
  const risB = { x: roma.x - 150, y: roma.y - 250, rpx: 11 };
  shot({
    id: "risorse", t0: T_RIS, trans: "punch", t1: T_LENS,
    cues: RIS_STAGES.map((s) => s.at + 0.1),
    render(t) {
      const cam = camAt(risA, risB, glide(t / (RIS_T + 0.35)));
      let n = 0;
      while (n < RIS_STAGES.length && t >= RIS_STAGES[n].at + 0.45) n++;
      const v = (k) => ({ ...cam, layers: risLayers(k), resources: risRes(k) });
      const out = [{ view: v(n) }];
      if (n < RIS_STAGES.length && t > RIS_STAGES[n].at) out.push({ view: v(n + 1), alpha: smooth((t - RIS_STAGES[n].at) / 0.45) });
      return out;
    },
    overlay(ctx, t) {
      let y = 70;
      for (const s of RIS_STAGES) {
        const a = win(t, s.at, RIS_T - 0.1, 0.4, 0.3);
        if (a > 0) chip(ctx, 80 - (1 - smooth((t - s.at) / 0.4)) * 40, y, s.chip, a, { size: 0.9 });
        y += 86;
      }
    },
  });

  // 5. Due lenti con legenda: il valore delle case e il reddito, mentre la camera si allarga a tutta l'Italia. ----
  const LENSES = ["home", "income"].map((id) => stage.lensById.get(id)).filter(Boolean);
  const nLens = data.lenses.lenses.length;
  const lensFmt = stage.formatLensTick;
  const legendOf = (l) => ({ name: l.name, unit: l.unit, icon: l.icon, ramp: l.ramp, lo: lensFmt(l, 0, 0), hi: lensFmt(l, 1, 4) });
  const LENS_T = T_CITY - T_LENS, ZO = 1.0, LD = (LENS_T - ZO) / LENSES.length, LK = 0.4;
  const lensA = { x: land.cx - 150, y: land.cy + 20, rpx: homeRpx * 1.04 };
  const lensB = { x: land.cx + 150, y: land.cy, rpx: homeRpx * 1.14 };
  const risEnd = camAt(risA, risB, glide(RIS_T / (RIS_T + 0.35)));
  // lo zoom indietro parte dalla fine della scena precedente e passa il testimone alla deriva lenta
  const lensCam = (t) => {
    if (t >= ZO) return camAt(lensA, lensB, clamp01((t - ZO) / (LENS_T - ZO)));
    return camZoom(risEnd, lensA, smooth(t / ZO));
  };
  const lensAt = (t) => {
    const u = Math.max(0, t - ZO);
    const i = Math.min(LENSES.length - 1, Math.floor(u / LD));
    const k = i < LENSES.length - 1 ? smooth((u - (i + 1) * LD + LK) / LK) : 0;
    return { i, k };
  };
  shot({
    id: "lenti", t0: T_LENS, trans: "cut", t1: T_CITY,
    cues: LENSES.map((l, i) => (i === 0 ? 0.1 : ZO + i * LD - LK / 2)), // ogni nuova lente (letto da score.js)
    render(t) {
      const cam = lensCam(t);
      const keep = { layers: risLayers(RIS_STAGES.length), resources: true };
      if (t < ZO) {
        return [
          { view: { ...cam, ...keep } },
          { view: { ...cam, lens: LENSES[0].id, ...WIDE }, alpha: smooth((t - 0.1) / (ZO - 0.2)) },
        ];
      }
      const { i, k } = lensAt(t);
      const out = [{ view: { ...cam, lens: LENSES[i].id, ...WIDE } }];
      if (k > 0) out.push({ view: { ...cam, lens: LENSES[i + 1].id, ...WIDE }, alpha: k });
      return out;
    },
    overlay(ctx, t) {
      vignette(ctx, W, H, 0.5 * smooth(t / ZO));
      const { i, k } = lensAt(t);
      const whole = win(t, 0.55, LENS_T - 0.05, 0.4, 0.3);
      lensLegend(ctx, W, H, legendOf(LENSES[i]), whole, k > 0 ? legendOf(LENSES[i + 1]) : null, k);
      const cur = LENSES[k > 0.5 ? i + 1 : i];
      const s = src.get(cur.source);
      // i nomi delle lenti, letti dai dati: le due mostrate più altre due, per dire che ce ne sono molte
      const names = ["home", "income", "age", "bachelors"].map((id) => stage.lensById.get(id)?.name.toLowerCase()).filter(Boolean);
      caption(ctx, W, H, {
        kicker: "Lenti",
        title: `${nLens} lenti`,
        sub: `Colora la mappa: ${names.join(", ")}…`,
        source: `${cur.name}: ${s ? srcLabel(s) : cur.source}`,
      }, whole, clamp01((t - 0.55) / 0.6));
    },
  });

  // 6. Pannello città: si vola su Roma e si apre la sua schermata. ------------------------------------------------
  const cv = stage.cityView(roma.id);
  const bb = cv.model.bbox;
  const yl = data.nation.yields;
  const panel = {
    name: roma.name,
    full: roma.full,
    stats: [[popShort(roma.population), "abitanti"], [popShort(roma.employed), "occupati"], [money(roma.gdp), `valore aggiunto ${roma.gdp_year}`]],
    yieldsTitle: "Rese",
    yields: yl.map((y) => ({ icon: y.icon, color: y.color, label: y.label, value: yieldValue(y, roma.yields?.[y.key]) })),
    rowsTitle: "Lavoro e case",
    rows: [
      { icon: "unemployment", label: "Disoccupazione", value: pct(roma.unemployment), cmp: versusItaly(roma.unemployment, nat.unemployment, (x) => pct(x), false) },
      { icon: "l-income", label: "Reddito medio per contribuente", value: euros(roma.median_income), cmp: versusItaly(roma.median_income, nat.median_income, euros, true) },
      { icon: "l-home", label: "Valore delle case", value: eurM2(roma.home_value), cmp: versusItaly(roma.home_value, nat.home_value, eurM2, null) },
      { icon: "l-homeownership", label: "Affitto al mese", value: eurM2Month(roma.median_rent), cmp: versusItaly(roma.median_rent, nat.median_rent, eurM2Month, false) },
    ].filter((r) => r.value !== "–"),
    source: `Dati: ${publishers([src.get("istat_popolazione"), src.get("istat_conti_territoriali"), src.get("mef_redditi"), src.get("ade_omi")].filter(Boolean)).join(" · ")}`,
  };
  const CITY_T = T_COAST - T_CITY, FLY = 1.7, CITY_IN = 0.6;
  const mapW = (W - 820 - 56) / stage.dpr; // px css di mappa libera a sinistra (il pannello copre la destra)
  const fitRpx = Math.min((mapW * 0.8) / (bb.x1 - bb.x0), (F.css.h * 0.7) / (bb.y1 - bb.y0)) * stage.R;
  const cityCam = (rpx) => {
    const s = rpx / stage.R;
    const cx = (bb.x0 + bb.x1) / 2, cy = (bb.y0 + bb.y1) / 2;
    return { x: cx + (F.css.w / 2 - mapW / 2) / s, y: cy + 10 / s, rpx };
  };
  const romA = cityCam(fitRpx * 0.95), romB = cityCam(fitRpx * 1.07);
  const lensEnd = lensCam(LENS_T);
  const lastLens = LENSES[LENSES.length - 1].id;
  shot({
    id: "citta", t0: T_CITY, trans: "cut", t1: T_COAST,
    cues: [FLY - CITY_IN, 1.3], // si apre la schermata della città, sale il pannello
    render(t) {
      // dopo il volo la camera continua a spingere, prendendo velocità verso il taglio
      const cam = t < FLY ? camZoom(lensEnd, romA, smoother(t / FLY)) : camAt(romA, romB, ((u) => 0.5 * u + 0.5 * u * u)(clamp01((t - FLY) / (CITY_T - FLY))));
      const on = smooth((t - (FLY - CITY_IN)) / CITY_IN);
      const cityAnimMs = Math.max(0, t - (FLY - CITY_IN)) * 1000;
      if (on >= 1) return [{ view: { ...cam, city: roma.id, cityAnimMs, layers: risLayers(RIS_STAGES.length) } }];
      const keep = risLayers(RIS_STAGES.length);
      // la lente dell'ultima scena si dissolve nella mappa piena durante la salita (niente nomi di regione a mezz'aria)
      const out = [{ view: { ...cam, labels: false, layers: keep } }];
      const lensK = 1 - smooth(t / 0.9);
      if (lensK > 0) out.push({ view: { ...cam, lens: lastLens, ...WIDE }, alpha: lensK });
      if (on > 0) out.push({ view: { ...cam, city: roma.id, cityAnimMs, layers: keep }, alpha: on });
      return out;
    },
    overlay(ctx, t) {
      cityPanel(ctx, W, H, panel, win(t, 1.3, CITY_T + 0.3, 0.3, 0.4), clamp01((t - 1.3) / 0.7), t - 0.8);
    },
  });

  // 7. La lente del valore delle case sulla costa ligure: da Genova lungo la Riviera, poi ci si allontana. ----------
  const genova = F.city("Genova");
  const COAST_T = T_END - T_COAST;
  const homeLens = stage.lensById.get("home");
  const coA = { x: genova.x - 260, y: genova.y + 40, rpx: 15 };
  const coB = { x: genova.x + 260, y: genova.y + 60, rpx: 13 };
  const endB = { x: land.cx + 10, y: land.cy + 5, rpx: homeRpx * 0.98 };
  // dalla Riviera una sola uscita verso l'Italia intera, che rallenta fino alla fine della scheda finale
  const coastCam = (t) => {
    const near = camAt(coA, coB, smooth(t / COAST_T));
    const k = smoother((t - 0.5) / (T_OUT - T_COAST - 0.5)), z = camZoom(near, endB, k), l = camAt(near, endB, k);
    return { x: (z.x + l.x) / 2, y: (z.y + l.y) / 2, rpx: z.rpx };
  };
  shot({
    id: "costa", t0: T_COAST, trans: "punch", t1: T_END,
    render(t) {
      const cam = coastCam(t);
      return [
        { view: { ...cam, lens: homeLens.id } },
        { view: { ...cam, lens: homeLens.id, ...WIDE }, alpha: smooth((t - 1.9) / 0.9) },
      ];
    },
    overlay(ctx, t, frame) {
      const a = win(t, 0.45, COAST_T - 0.05, 0.45, 0.3);
      const [sx, sy] = frame.toScreen(genova.x, genova.y);
      pulseRing(ctx, sx, sy, frame.cam.scale * stage.R * 1.5 * 2.2, a * 0.8, t);
      lensLegend(ctx, W, H, legendOf(homeLens), a);
      const s = src.get(homeLens.source);
      caption(ctx, W, H, {
        kicker: homeLens.name,
        title: "Dalla costa all'entroterra",
        sub: `${genova.name}: ${eurM2(genova.home_value)} · Italia ${eurM2(nat.home_value)}`,
        source: `${s ? srcLabel(s) : homeLens.source} · comune per comune`,
      }, a, clamp01((t - 0.45) / 0.6));
    },
  });

  // 8. Scheda finale: la camera si assesta sull'Italia intera mentre sale il nome del sito e i crediti. ------------
  const pubs = publishers(data.sources);
  shot({
    id: "end", t0: T_END, trans: "cut", t1: T_OUT,
    render(t) {
      const cam = coastCam(COAST_T + t);
      return [
        { view: { ...cam, ...WIDE } },
        { view: { ...cam, ...WIDE, lens: homeLens.id }, alpha: 1 - 0.6 * smooth(t / 0.9) },
      ];
    },
    overlay(ctx, t) {
      darken(ctx, W, H, 0.6 * smooth(t / 0.5));
      vignette(ctx, W, H, 0.9 * smooth(t / 0.5));
      endCard(ctx, W, H, cfg, {
        credit: "Port di usaciv di Andrej Karpathy (licenza MIT)",
        sources: `Dati: ${pubs.join(" · ")}`,
        note: "Progetto indipendente: non affiliato né approvato da alcun editore di videogiochi",
        fallback: cfg.cta,
      }, smooth((t - 0.1) / 0.5), clamp01((t - 0.15) / 0.6));
    },
  });

  const duration = T_OUT;
  return { shots, duration, fps: FPS, frames: Math.round(duration * FPS), fade: FADE, cfg, facts: F, panel };
}

/** Shots visible at absolute time T, each with its transition progress `alpha` (0..1 over the incoming shot's fade).
 * A shot stays on screen until the next one is fully in (whatever its own t1 says), and everything under a fully
 * opaque shot is dropped. Transitions (`trans` on the incoming shot): undefined = crossfade (FADE s); "dip" = through
 * dark (DIP s); "punch" = zoom-through cut (PUNCH s; main.js draws it); "cut" = none (the camera carries on). */
const DIP = 0.6, PUNCH = 0.4;
export const fadeOf = (sb, s) => s.fade ?? ({ dip: DIP, punch: PUNCH, cut: 0 }[s.trans] ?? sb.fade);
export function activeShots(sb, T) {
  const out = [];
  sb.shots.forEach((s, i) => {
    const next = sb.shots[i + 1];
    const end = next ? Math.max(s.t1, next.t0 + fadeOf(sb, next)) : s.t1;
    if (T < s.t0 || T >= end) return;
    const f = fadeOf(sb, s);
    const alpha = i === 0 || f <= 0 ? 1 : clamp01((T - s.t0) / f);
    out.push({ shot: s, alpha: s.trans ? alpha : smooth(alpha), sec: T - s.t0 });
  });
  let k = out.length - 1;
  while (k > 0 && out[k].alpha < 1) k--;
  return out.slice(k);
}
