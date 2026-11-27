// City View "Districts": la specializzazione produttiva reale della città (districts.json, ISTAT registro ASIA, unità locali)
// come distretti da gioco di strategia, più il livello Accampamento da military.json (omesso in questo port, se assente).
//
//   cityDistricts(ddata, mil, id) → [district]   the metro's districts, strongest first, each with what the dock and
//                                                the map plaques need ({id, name, short, color, icon, lq, emp, …})
//   badgeOf(ddata, id) → {label, text, color, icon, district} | null | undefined   the city-type badge
//   districtsHtml(m, ddata, mil) → HTML          the section body
//   badgeHtml(m, ddata) → HTML                   the header badge
import { esc, int, pct, fx } from "../../format.js";
import { compact, money } from "./fmt.js";
import { icon } from "../../ui/icon.js";
import { hasIcon } from "../../icons.js";

// Icons the district catalog names (d-*) are not drawn yet; until they are, a near icon from the set stands in,
// and canvas plaques without any icon get the letter in `mark`.
const FALLBACK = {
  campus: ["y-science", "🎓"], commercial_hub: ["i-finance", "💰"], industrial_zone: ["i-manufacturing", "🏭"],
  harbor: ["i-transportation", "⚓"], theater_square: ["i-arts", "🎭"], entertainment_complex: ["i-accommodation", "🎡"],
  aerodrome: ["i-transportation", "✈️"], government_plaza: ["i-public_admin", "🏛"], encampment: [null, "⛺"],
  aqueduct: ["i-utilities", "💧"],
};
const SHORT = {
  campus: "Campus", commercial_hub: "Commercio", industrial_zone: "Industria", harbor: "Porto", theater_square: "Teatro",
  entertainment_complex: "Svago", aerodrome: "Aeroporto", government_plaza: "P.A.", encampment: "Accampamento",
  aqueduct: "Acquedotto",
};
const TIER = { garrison: "Guarnigione", fortress: "Fortezza" };

const catCache = new WeakMap();
function catalog(ddata) {
  let m = catCache.get(ddata);
  if (!m) catCache.set(ddata, (m = new Map((ddata?.catalog || []).map((c) => [c.id, c]))));
  return m;
}

export function iconFor(id, cat) {
  if (cat?.icon && hasIcon(cat.icon)) return cat.icon;
  const f = FALLBACK[id]?.[0];
  return f && hasIcon(f) ? f : null;
}

const instCache = new WeakMap();
function installationsById(mil) {
  let m = instCache.get(mil);
  if (!m) instCache.set(mil, (m = new Map((mil?.installations || []).map((i) => [i.id, i]))));
  return m;
}

/**
 * The metro's districts: districts.json entries (strongest first), with military.json's Encampment merged in (its
 * tier label; added at the end when only military.json has one).
 */
export function cityDistricts(ddata, mil, id) {
  const cat = catalog(ddata);
  const row = ddata?.cities?.[id] || null;
  const mc = mil?.cities?.[id] || null;
  const out = [];
  for (const d of row?.districts || []) {
    const c = cat.get(d.id) || {};
    const spec = d.via === "specialty" && d.sub;
    out.push({
      ...d, name: c.name || d.id, color: c.color || "#5a6a7a", icon: iconFor(d.id, c), emoji: FALLBACK[d.id]?.[1] || "◆",
      cat: c, subName: d.sub ? c.sub?.[d.sub] || ddata.industries?.[d.sub]?.title || d.sub : null,
      // The map plaque: a speciality-qualified district is labelled by that speciality (its own LQ is the reason).
      short: spec ? c.sub?.[d.sub] || SHORT[d.id] : SHORT[d.id] || c.name || d.id,
      mapLq: spec ? d.sub_lq : d.lq,
      military: d.id === "encampment" ? mc : null,
    });
  }
  if (mc && !out.some((d) => d.id === "encampment")) {
    const c = cat.get("encampment") || {};
    out.push({
      id: "encampment", name: c.name || "Accampamento", color: c.color || "#8a4a3a", icon: iconFor("encampment", c), emoji: "⛺",
      cat: c, lq: null, emp: null, short: TIER[mc.tier] || "Accampamento", mapLq: null, military: mc, militaryOnly: true,
    });
  }
  for (const d of out) {
    if (d.military) d.tierLabel = TIER[d.military.tier] || d.military.tier;
  }
  return out;
}

/** The city-type badge; undefined while districts.json is loading, null when there is none. */
export function badgeOf(ddata, id) {
  if (!ddata) return ddata; // undefined (loading) or null (missing)
  const row = ddata.cities?.[id];
  if (!row) return null;
  if (!row.badge) return { label: "Diversificata", text: "Nessun distretto supera la soglia: nessun settore spicca.", color: "#6a7484", icon: null, district: null };
  const c = catalog(ddata).get(row.badge.district) || {};
  return { ...row.badge, color: c.color || "#6a7484", icon: iconFor(row.badge.district, c), emoji: FALLBACK[row.badge.district]?.[1] };
}

export function badgeHtml(m, ddata) {
  const b = badgeOf(ddata, m.city.id);
  if (!b) return "";
  return `<span class="cv-type${b.district ? "" : " plain"}" style="--tc:${esc(b.color)}" title="Tipo di città: ${esc(b.text || b.label)} (ISTAT ASIA ${esc(String(ddata.year || ""))})">
    <span class="cv-type-ic">${icon(b.icon, b.emoji || "◆", { size: 13 })}</span>${esc(b.label)}</span>`;
}

const ge = (lb) => (lb ? "≥" : "");
const signed = (x) => (x == null ? "–" : `${x >= 0 ? "+" : "−"}${fx(Math.abs(x * 100), 1)}%`);

function lqTag(lq, lb, tip) {
  if (lq == null) return "";
  const cls = lq >= 1.25 ? "hi" : lq <= 0.75 ? "lo" : "mid";
  return `<span class="cv-lq ${cls}" title="${esc(tip || `Quoziente di localizzazione: ${fx(lq, 2)}× la quota nazionale di addetti`)}">×${ge(lb)}${fx(lq, 1)}</span>`;
}

function districtCard(d, row, ddata, mil) {
  const nat = ddata?.national || {};
  const c = d.cat || {};
  const lb = !!d.lower_bound;
  const supTip = lb ? ` Una parte del dato è riservata in ${d.suppressed} ${d.suppressed === 1 ? "comune" : "comuni"}, quindi è un valore minimo.` : "";
  const facts = [];
  if (d.emp != null) {
    facts.push(`<div><span>Addetti</span><b>${ge(lb)}${compact(d.emp)}</b><small>${d.share != null ? `${pct(d.share, 1)} della città` : ""}</small></div>`);
  }
  if (d.avg_pay != null) {
    facts.push(`<div><span>Retr. media</span><b>${money(d.avg_pay)}</b><small>${row?.avg_pay != null ? `città ${money(row.avg_pay)}` : ""}</small></div>`);
  }
  if (d.strength != null) {
    facts.push(`<div title="Addetti sopra la media nazionale: addetti − addetti ÷ QL (come si ordinano i distretti)"><span>Sopra la media</span><b>${ge(lb)}${compact(Math.max(0, d.strength))}</b><small>addetti</small></div>`);
  }
  let spec = "";
  if (d.sub && d.subName) {
    // the speciality's own withheld flag (districts.json sub_lower_bound; older files: the top-industries row)
    const slb = d.sub_lower_bound ?? !!(row?.top || []).find((t) => t.naics === d.sub)?.lower_bound;
    spec = `<p class="cv-dc-sub">${d.via === "specialty" ? "Ci arriva grazie a" : "Specializzazione più forte"}: <b>${esc(d.subName)}</b> ${lqTag(d.sub_lq, slb, slb ? `Quoziente di localizzazione: almeno ${fx(d.sub_lq, 2)}× la quota nazionale (parte del dato è riservata, quindi è un valore minimo)` : undefined)}${
      d.sub_emp != null ? ` <small>${ge(slb)}${compact(d.sub_emp)} addetti</small>` : ""}${
      d.via === "specialty" && d.lq != null ? `<br><small>I settori del distretto nel complesso sono ${fx(d.lq, 2)}× la quota nazionale; questa specializzazione da sola supera la soglia.</small>` : ""}</p>`;
  }
  let milHtml = "";
  if (d.military) {
    const mc = d.military;
    const inst = installationsById(mil);
    const names = (mc.installations || []).map((i) => inst.get(i)?.name).filter(Boolean);
    milHtml = `<div class="cv-dc-mil">
      <p><b>${esc(d.tierLabel)}</b>${mc.naval ? " (navale)" : ""}: ${int(mc.armed_forces)} residenti nelle forze armate, ${pct(mc.share, mc.share < 0.01 ? 2 : 1)} delle persone da 16 anni in su.</p>
      ${names.length ? `<p class="cv-dc-inst">${names.slice(0, 5).map((n) => `<span>${esc(n)}</span>`).join("")}${
        mc.installation_count > Math.min(5, names.length) ? `<small>+${mc.installation_count - Math.min(5, names.length)} altre</small>` : ""}</p>` : ""}
    </div>`;
  }
  const caveat = c.caveat ? `<p class="cv-dc-cav">${esc(c.caveat)}</p>` : "";
  const title = d.militaryOnly ? `${esc(d.name)} · ${esc(d.tierLabel)}` : d.military ? `${esc(d.name)} · ${esc(d.tierLabel)}` : esc(d.name);
  return `<div class="cv-dc" style="--dc:${esc(d.color)}" title="${esc(c.description || "")}${esc(supTip)}">
    <div class="cv-dc-h"><span class="cv-dc-hex">${icon(d.icon, d.emoji, { size: 18 })}</span>
      <div class="cv-dc-t"><b>${title}</b><small>${esc(c.description || "")}</small></div>
      ${d.lq != null ? lqTag(d.lq, lb, `Quoziente di localizzazione: la quota di addetti della città in questi settori è ${fx(d.lq, 2)}× quella nazionale.${supTip}`) : ""}</div>
    ${facts.length ? `<div class="cv-dc-f">${facts.join("")}</div>` : ""}
    ${spec}${milHtml}${caveat}
  </div>`;
}

function topTable(row, ddata) {
  const top = row?.top || [];
  if (!top.length) return "";
  const max = Math.max(...top.map((t) => t.lq || 0), 1);
  // ISTAT ASIA publishes no pay and this map has one year only: those columns appear only when a value exists
  const pay = top.some((t) => t.avg_pay != null), oty = top.some((t) => t.oty_pct != null);
  return `<h4 class="cv-h4">Settori più specializzati <span class="muted">per quoziente di localizzazione</span></h4>
  <div class="cv-top${pay || oty ? "" : " cv-top-3"}" role="table" aria-label="Settori più specializzati">
    <div class="cv-top-r cv-top-hd" role="row"><span role="columnheader">Settore</span><span role="columnheader">Addetti</span><span role="columnheader">×Italia</span>${pay ? `<span role="columnheader">Retr.</span>` : ""}${oty ? `<span role="columnheader">1 anno</span>` : ""}</div>
    ${top.map((t) => {
      const title = ddata.industries?.[t.naics]?.title || `ATECO ${t.naics}`;
      const lb = !!t.lower_bound;
      return `<div class="cv-top-r" role="row" title="${esc(title)} (ATECO ${esc(t.naics)})${lb ? `. Valore minimo: dato riservato in ${t.suppressed} ${t.suppressed === 1 ? "comune" : "comuni"}.` : ""}">
        <span role="cell" class="cv-top-n">${esc(title)}<i style="width:${((Math.log(1 + (t.lq || 0)) / Math.log(1 + max)) * 100).toFixed(1)}%"></i></span>
        <span role="cell">${ge(lb)}${compact(t.emp)}</span>
        <span role="cell"><b>${t.lq != null ? `${ge(lb)}${fx(t.lq, 1)}` : "–"}</b></span>
        ${pay ? `<span role="cell">${money(t.avg_pay)}</span>` : ""}
        ${oty ? `<span role="cell" class="${t.oty_pct == null ? "" : t.oty_pct >= 0 ? "good" : "bad"}">${signed(t.oty_pct)}</span>` : ""}</div>`;
    }).join("")}
  </div>`;
}

/** The Districts section body. ddata: districts.json (undefined while loading, null when missing). */
export function districtsHtml(m, ddata, mil) {
  if (ddata === undefined) return `<p class="muted cv-note">Caricamento dei distretti…</p>`;
  if (!ddata) return `<p class="muted cv-note">I dati sui distretti non sono disponibili.</p>`;
  const id = m.city.id;
  const row = ddata.cities?.[id] || null;
  const list = cityDistricts(ddata, mil, id);
  const b = badgeOf(ddata, id);
  let lead;
  if (!row) {
    lead = `<p class="cv-lead">Per i comuni di ${esc(m.city.name)} non ci sono dati sugli addetti, quindi non ha distretti industriali.</p>`;
  } else {
    const cnt = row.counties ? ` da ${row.counties[0]} comuni su ${row.counties[1]}` : "";
    lead = `<p class="cv-lead">${b?.district ? `<b class="cv-type-l" style="--tc:${esc(b.color)}">${esc(b.label)}</b> · ${esc(b.text || "")}. ` : ""}${
      int(row.emp)} addetti${esc(cnt)}${row.avg_pay != null ? `, retribuzione media ${money(row.avg_pay)} (Italia ${money(ddata.national?.avg_pay)})` : ""}.</p>`;
  }
  const cards = list.length
    ? `<div class="cv-dcs">${list.map((d) => districtCard(d, row, ddata, mil)).join("")}</div>`
    : row ? `<p class="muted cv-note">Nessun distretto supera la soglia: gli addetti della città sono distribuiti come in Italia.</p>` : "";
  const milRule = mil?.rule && list.some((d) => d.military) ? `<p><b>Livello Accampamento</b> (military.json): ${esc(mil.rule)}</p>` : "";
  return `${lead}
    ${cards}
    ${topTable(row, ddata)}
    <div class="cv-schematic">
      <p><b>◆ Sulla mappa</b> ogni distretto è una targa su un esagono vicino alla città. Le posizioni sono schematiche: mostrano in cosa è specializzata la città, non dove sono i posti di lavoro.</p>
    </div>
    <details class="cv-more cv-rule"><summary>Come si scelgono i distretti</summary>
      <p>${esc(ddata.rule?.text || "")}</p>${milRule}
      <p>I dati contano gli addetti dove ha sede l'unità locale, non dove vivono i lavoratori.</p>
    </details>
    <p class="cv-note">${esc(ddata.vintage || "ISTAT, registro ASIA unità locali")}. ×N = quoziente di localizzazione (QL); ≥ = valore minimo (il dato di un comune è riservato).${
      mil && list.some((d) => d.military) ? ` Livello Accampamento: ${esc(typeof mil.vintage === "object" ? [mil.vintage.installations, mil.vintage.acs].filter(Boolean).join("; ") : mil.vintage || "")}.` : ""}</p>`;
}
