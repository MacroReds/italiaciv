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

// 4. Ricerca: ogni comune si trova col suo nome, e i nomi d'uso comune portano a quello ufficiale.
const { norm, rank } = await import(join(WEB, "js", "app", "search.js"));
const ct = JSON.parse(readFileSync(join(WEB, "data", "counties.json"), "utf8"));
const cc = Object.fromEntries(ct.columns.map((k, j) => [k, j]));
const entries = cities.map((c) => ({ kind: "city", name: c.name, n: norm(c.name), full: norm(c.full), abbr: (c.sigla || "").toLowerCase(), pop: c.population || 0 }));
ct.rows.forEach((r, index) => entries.push({ kind: "comune", index, name: r[cc.name], n: norm(r[cc.name]), full: "", abbr: "", pop: r[cc.population] || 0 }));
const lost = entries.filter((e) => e.kind === "comune" && !rank(entries, e.name).includes(e)).map((e) => e.name);
add("ricerca_trova_tutti_i_comuni", lost.length === 0, lost.length ? lost.slice(0, 8).join(", ") : `${ct.rows.length} comuni`);
const wrong = [];
for (const [q, want] of [["reggio emilia", "Reggio nell'Emilia"], ["reggio calabria", "Reggio di Calabria"], ["s. giovanni rotondo", "San Giovanni Rotondo"],
  ["sesto s. giovanni", "Sesto San Giovanni"], ["s. maria capua vetere", "Santa Maria Capua Vetere"], ["sant angelo lodigiano", "Sant'Angelo Lodigiano"], ["forli", "Forlì"]]) {
  if (!rank(entries, q).slice(0, 2).some((e) => e.kind === "comune" && e.name === want)) wrong.push(`${q} → ${rank(entries, q).map((e) => e.name).join(" / ") || "niente"}`);
}
if (rank(entries, "xyzxyz").length) wrong.push("xyzxyz trova qualcosa");
add("ricerca_nomi_comuni", wrong.length === 0, wrong.join("; ") || "ok");

// 5. Comuni nell'esagono: ogni esagono di terra ha un elenco, le quote fanno 100% e l'elenco contiene il comune della mappa.
const { comuniInCell, hexComuniHtml } = await import(join(WEB, "js", "ui", "hexComuni.js"));
const hc = load("hexcomuni.json");
const badHex = [], seenK = new Set();
let noMain = 0;
world.owner.forEach((o, cell) => {
  if (o < 0) return;
  const rows = comuniInCell(hc, cell);
  rows.forEach((x) => seenK.add(x.k));
  const sum = rows.reduce((a, x) => a + (x.share ?? 0), 0);
  if (!rows.length || Math.abs(sum - 1) > 1e-9) badHex.push(cell);
  if (world.county[cell] >= 0 && !rows.some((x) => x.k === world.county[cell])) noMain++;
});
add("comuni_per_esagono", badHex.length === 0 && seenK.size === ct.rows.length && noMain === 0,
  `esagoni senza elenco o quote ≠ 100%: ${badHex.length}; comuni presenti ${seenK.size}/${ct.rows.length}; comune della mappa assente in ${noMain}`);
const atrani = ct.rows.find((r) => r[cc.name] === "Atrani");
const html = hexComuniHtml(comuniInCell(hc, atrani[cc.cell]), ct.rows, cc, atrani[cc.geoid]);
add("comuni_per_esagono_html", html.includes("Atrani") && html.includes("accanto") && !/undefined|NaN/.test(html), "Atrani, solo in un esagono di mare");

const ok = checks.every((c) => c.ok);
console.log(JSON.stringify({ ok, checks }));
process.exit(ok ? 0 : 1);
