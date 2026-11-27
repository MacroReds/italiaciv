// Il "palcoscenico" del trailer: i dati e il motore di disegno veri dell'app, caricati senza interfaccia (niente
// guscio dell'app, niente DOM), come web/dev/gallery.js riusa i moduli d'arte. Ogni fotogramma è disegnato da
// render/snapshot.js renderToCanvas() con i livelli statici dell'app (ext/layers: strade, ferrovie, porti e aeroporti,
// meraviglie) e, per la scena città, il livello mappa della Vista città (ext/cityView/mapLayer.js) con il suo contorno.
// Dati omessi in italiaciv (military, trade, citizens, districts, disasters): non si caricano, valgono null.
//
//   loadStage(dataUrl) → stage
//   stage.render(canvas, view)   view = {x, y (coordinate mondo), rpx (raggio dell'esagono in px css), lens (id | null),
//                                 layers: {roads, rail, hubs, wonders} (booleani; default tutti spenti),
//                                 banners = true, resources = true, labels = true (nomi delle regioni),
//                                 city (id: Vista città su quella città) = null, cityAnimMs (ms dall'inizio
//                                 dell'animazione del contorno; default: già a riposo)}
//   La tela è larga canvas.width / stage.dpr px css: stage.dpr decide quanto grandi si leggono etichette e banner.
import { Camera } from "../../js/camera.js";
import { prepareWorld, applyLens } from "../../js/world.js";
import { renderToCanvas } from "../../js/render/snapshot.js";
import { OCEAN_BG } from "../../js/render/map.js";
import { createModel } from "../../js/ext/layers/model.js";
import { makeLayers } from "../../js/ext/layers/layers.js";
import { buildModel, placeDistricts } from "../../js/ext/cityView/model.js";
import { createMapLayer } from "../../js/ext/cityView/mapLayer.js";
import { formatLensTick } from "../../js/ui/lenses.js";

const LAYER_KEYS = ["roads", "rail", "hubs", "wonders"];

async function json(base, name) {
  const r = await fetch(`${base}${name}.json`);
  if (!r.ok) throw new Error(`${name}.json: HTTP ${r.status}`);
  return r.json();
}

// Dati omessi in questo port (come OMITTED_DATA in js/main.js): nessuna richiesta, valgono null.
const OMITTED_DATA = ["military", "trade", "citizens", "districts", "disasters"];

export async function loadStage(base = "../data/") {
  const names = ["world", "cities", "nation", "lenses", "sources", "resources", "states", "infrastructure", "wonders"];
  const vals = await Promise.all(names.map((n) => (OMITTED_DATA.includes(n) ? null : json(base, n))));
  const data = Object.fromEntries(names.map((n, i) => [n, vals[i]]));
  const w = prepareWorld(data.world, data.cities, { resources: data.resources });
  const cityById = new Map(data.cities.map((c) => [c.id, c]));
  const lensById = new Map(data.lenses.lenses.map((l) => [l.id, l]));

  // Map-art layers, exactly as ext/layers/index.js builds them; `on` is read live at draw time.
  const model = createModel(w);
  for (const n of ["infrastructure", "wonders"]) model.setData(n, data[n]);
  const on = Object.fromEntries(LAYER_KEYS.map((k) => [k, false]));
  const layers = makeLayers(model, on, { app: null });

  // Niente etichette di tipo città sui banner: districts.json è omesso in questo port.
  const cityBadges = new Map();

  const cam = new Camera(data.world.width, data.world.height);
  const state = {
    cities: data.cities, lens: null, band: null, hoverCell: -1, selectedCity: null, selectedState: null,
    showResources: !!w.resources, highlight: null, resourceFilter: null, cityBadges, bannerFocus: null,
  };
  // The small slice of the app API that the renderer, the layers and the City View map layer read.
  const overlays = [];
  const app = {
    data: { ...data, counties: null, military: null, trade: null, citizens: null, districts: null }, w, cam, state, cityById, lensById,
    registerOverlay(o) { overlays.push(o); overlays.sort((a, b) => (a.z ?? 0) - (b.z ?? 0)); return () => {}; },
    requestDraw() {}, invalidate() {},
    staticLayers: () => layers,
  };
  const cvLayer = createMapLayer(app, {});
  const cityViews = new Map(); // id → {model, highlight}

  function cityView(id) {
    if (cityViews.has(id)) return cityViews.get(id);
    const city = cityById.get(id);
    if (!city) throw new Error(`no city ${id}`);
    const m = buildModel(app, city);
    m.cityList = data.cities;
    m.landColor = cvLayer.landColor;
    placeDistricts(m, []); // nessun distretto: districts.json è omesso
    const highlight = {
      cells: new Set(m.footprint), resources: new Set(m.sites.map((s) => s.index)), dimOthers: true,
      color: `rgb(${m.stateRGB.map((v) => v | 0).join(",")})`,
    };
    const v = { city, model: m, highlight };
    cityViews.set(id, v);
    return v;
  }

  let curLens; // undefined: no colours applied yet (prepareWorld leaves w.colors unset)
  const R = w.grid.R;
  const stage = {
    data, w, cityById, lensById, layers, on, app, model, formatLensTick, dpr: 1.5, R,
    cityView,
    render(canvas, view) {
      const lens = view.lens ? lensById.get(view.lens) : null;
      if (view.lens && !lens) throw new Error(`no lens ${view.lens}`);
      if (lens !== curLens) {
        applyLens(w, lens, null);
        curLens = lens;
      }
      for (const k of LAYER_KEYS) on[k] = !!view.layers?.[k];
      const cv = view.city ? cityView(view.city) : null;
      // The City View border animation runs on performance.now() from set(); here it follows trailer time instead:
      // the layer is re-opened every frame with its clock started view.cityAnimMs ago (default: long settled).
      cvLayer.set(null);
      if (cv) {
        const realNow = performance.now;
        const t0 = realNow.call(performance) - (view.cityAnimMs ?? 1e7);
        performance.now = () => t0;
        try { cvLayer.set(cv.model); } finally { performance.now = realNow; }
      }
      const st = {
        ...state, lens, showResources: view.resources !== false && !!w.resources,
        highlight: cv ? cv.highlight : null,
        selectedCity: cv ? cv.city : null,
        bannerFocus: cv ? cv.city : null,
      };
      const dpr = view.dpr ?? stage.dpr;
      const cssW = canvas.width / dpr, cssH = canvas.height / dpr;
      cam.resize(cssW, cssH);
      const scale = view.rpx / R;
      cam.scale = scale;
      cam.x = view.x;
      cam.y = view.y;
      cam.fitScale = scale;
      const ctx = canvas.getContext("2d");
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.fillStyle = OCEAN_BG;
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      // labels: false hides the big state names (renderToCanvas has no switch for them, so the list is emptied
      // for this one draw and put back).
      const labels = w.stateLabels;
      if (view.labels === false) w.stateLabels = [];
      let res;
      try {
        res = renderToCanvas(canvas, cam, w, st, data.nation, {
          dpr, fit: "same", scale, x: view.x, y: view.y, app, banners: view.banners !== false,
          staticLayers: layers, overlays: cv ? overlays.filter((o) => o.snapshot) : [],
        });
      } finally {
        w.stateLabels = labels;
      }
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      return res.cam;
    },
  };
  return stage;
}
