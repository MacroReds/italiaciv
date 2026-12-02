// "Comuni in questo esagono": la sezione dei pannelli che elenca tutti i comuni che cadono nell'esagono cliccato
// (hexcomuni.json: intersezione con i confini ISTAT). Sulla mappa l'esagono porta il nome di un comune solo.
import { esc, fx, int, popShort } from "../format.js";

/**
 * I comuni della cella, dal più esteso: [{k, ha, share}] con k = indice in counties.json e share = quota della parte
 * comunale dell'esagono. Quelli con ha null non toccano esagoni di terra italiana e sono solo segnati qui (`vicini`).
 */
export function comuniInCell(hc, cell) {
  const v = hc?.cells?.[cell] || [];
  let tot = 0;
  for (let i = 1; i < v.length; i += 2) tot += v[i];
  const out = [];
  for (let i = 0; i < v.length; i += 2) out.push({ k: v[i], ha: v[i + 1], share: v[i + 1] / tot });
  for (const k of hc?.vicini?.[cell] || []) out.push({ k, ha: null, share: null });
  return out;
}

const shareText = (s) => (s < 0.01 ? "&lt;1%" : `${Math.round(s * 100)}%`);

/** HTML dell'elenco. rows = comuniInCell(); col/table = colonne e righe di counties.json; current = codice ISTAT aperto. */
export function hexComuniHtml(rows, table, col, current = null) {
  if (!rows.length) return `<p class="muted">Nessun comune italiano in questo esagono.</p>`;
  const items = rows.map(({ k, ha, share }) => {
    const r = table[k];
    const here = r[col.geoid] === current;
    const what = ha == null ? "accanto" : shareText(share);
    const tip = ha == null
      ? `${r[col.name]}: il suo territorio cade in un esagono di mare o estero; è segnato su questo, il più vicino`
      : `${r[col.name]}: ${fx(ha / 100, 1)} km² su questo esagono · ${int(r[col.population])} abitanti in tutto il comune`;
    return `<button class="city-row${here ? " here" : ""}" data-comune="${k}" title="${esc(tip)}"${here ? ' aria-current="true"' : ""}>
      <span class="cr-name">${esc(r[col.name])}</span><span class="cr-pop">${what} · ${popShort(r[col.population])} ab.</span><span class="cr-go" aria-hidden="true">›</span></button>`;
  });
  return `<div class="city-list hex-comuni">${items.join("")}</div>
    <p class="muted">Percentuale: quota della terra italiana dell'esagono. Gli abitanti sono di tutto il comune.</p>`;
}
