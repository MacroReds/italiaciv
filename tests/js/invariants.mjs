// Invarianti del codice del sito, sui dati veri: fa girare i moduli del frontend in Node (niente browser)
// e controlla che i numeri mostrati tornino con i totali ISTAT. Lo lancia tests/test_frontend_invariants.py.
// Uscita: una riga JSON {ok, checks:[{name, ok, detail}]}; codice 1 se un controllo fallisce.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const WEB = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "web");
const load = (f) => JSON.parse(readFileSync(join(WEB, "data", f), "utf8"));
const { prepareWorld } = await import(join(WEB, "js", "world.js"));
const { buildModel, jobIndustries } = await import(join(WEB, "js", "ext", "cityView", "model.js"));

const world = load("world.json");
const citiesFile = load("cities.json");
const cities = Array.isArray(citiesFile) ? citiesFile : citiesFile.cities;
const data = { nation: load("nation.json"), cities, resources: load("resources.json"), lenses: load("lenses.json") };
const w = prepareWorld(world, cities);
const app = { w, data, cityById: new Map(cities.map((c) => [c.id, c])) };

const checks = [];
const add = (name, ok, detail) => checks.push({ name, ok, detail });

// 1. Vista città: abitanti stimati per esagono (densità × area) sommati sulla provincia ≈ i suoi residenti.
//    Gli esagoni di costa contano un po' di mare, quindi una tolleranza larga; un errore di scala sbaglia di decine di volte.
const LO = 0.8, HI = 1.3;
let sumAll = 0, popAll = 0;
const bad = [];
for (const c of cities) {
  const m = buildModel(app, c);
  sumAll += m.residentsSum; popAll += c.population;
  const r = m.residentsSum / c.population;
  if (!(r >= LO && r <= HI)) bad.push(`${c.name} ${r.toFixed(2)}`);
}
add("cityview_residenti_per_provincia", bad.length === 0,
  bad.length ? `fuori da ${LO}–${HI}: ${bad.slice(0, 8).join(", ")}${bad.length > 8 ? ` (+${bad.length - 8})` : ""}` : `${cities.length} province in ${LO}–${HI}`);
const rAll = sumAll / popAll;
add("cityview_residenti_italia", rAll > 0.95 && rAll < 1.05, `somma esagoni / residenti = ${rAll.toFixed(3)}`);

// 2. Area di un esagono in km², dalla scala della proiezione: la stessa che usa la pipeline (lenses.py).
const area = buildModel(app, cities[0]).hexArea;
const expected = 1.5 * Math.sqrt(3) * (world.grid.radius / (world.projection?.scale || 1)) ** 2;
add("cityview_area_esagono_km2", Math.abs(area - expected) < 1e-6, `${area.toFixed(2)} km² (atteso ${expected.toFixed(2)})`);

// 3. Quote per settore (vista città e pannelli): per ogni provincia sommano al 100%, non oltre. Dividere gli addetti
//    (dove si lavora) per gli occupati residenti dava fino al 124% a Milano.
const over = [];
for (const c of cities) {
  const t = jobIndustries(c, data.nation).reduce((a, r) => a + r.share, 0);
  if (t > 1.0001 || t < 0.9999) over.push(`${c.name} ${(100 * t).toFixed(1)}%`);
}
add("quote_settori_sommano_100", over.length === 0, over.length ? over.slice(0, 8).join(", ") : `${cities.length} province al 100%`);

const ok = checks.every((c) => c.ok);
console.log(JSON.stringify({ ok, checks }));
process.exit(ok ? 0 : 1);
