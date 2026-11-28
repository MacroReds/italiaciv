// L'Almanacco: cosa significa ogni numero e da dove viene esattamente.
import { resolveTables } from "../terrain.js";
import { esc } from "../format.js";
import { parseHex, luminance } from "../color.js";
import { icon, glyph } from "./icon.js";

const COVER_ICON = { forest_deciduous: "l-forest", forest_evergreen: "l-forest", forest_mixed: "l-forest", cropland: "l-farmland", pasture: "l-farmland", urban: "l-developed" };
// Glyph colour that reads on a resource medallion (dark on light faces such as nuclear yellow or silver).
const inkOn = (hex) => {
  try { return /^#[0-9a-f]{6}$/i.test(hex || "") && luminance(parseHex(hex)) > 0.4 ? "#1c1710" : "#f8f0d8"; } catch { return "#f8f0d8"; }
};
const CATEGORY = { energy: "Energia", mineral: "Minerali", agri: "Agricoltura" };
// Le chiavi delle pagine restano stabili (main.js e le estensioni aprono l'Almanacco con pedia.open("Yields")):
// qui sotto l'etichetta mostrata in italiano.
const PAGE_LABEL = {
  "About this map": "Informazioni sulla mappa", Yields: "Rese", States: "Regioni", Terrain: "Terreno", Lenses: "Lenti",
  Resources: "Risorse", Sources: "Fonti",
};
const BYTES_MB = (b) => (b / 1e6).toFixed(1).replace(".", ",");
const lensNum = (v) => (Number.isInteger(v) ? String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ".") : String(v).replace(".", ","));

export function initPedia(data) {
  const modal = document.getElementById("pedia");
  const card = modal.querySelector(".modal-card");
  const nav = document.getElementById("pedia-nav");
  const body = document.getElementById("pedia-body");
  const srcName = (id) => data.sources?.find((s) => s.id === id)?.title || id || "";
  let restoreFocus = null;

  const h2 = (ic, fb, text) => `<h2>${icon(ic, fb, { size: 24 })}<span>${esc(text)}</span></h2>`;
  // Lato dell'esagono in km reali: il mondo è disegnato in km moltiplicati per projection.scale.
  const hexKm = () => {
    const g = data.world.grid, k = data.world.projection?.scale || 1;
    return +((g.radius / k) * 2).toFixed(1);
  };

  const pages = {
    "About this map": () => `
      ${h2("pedia", "📖", PAGE_LABEL["About this map"])}
      <p>Questa è l'Italia vera, disegnata come un gioco di strategia. Niente è inventato: ogni tessera, città e
      numero viene da dati pubblici, elencati in <i>Fonti</i>.</p>
      <h4>Come è costruita</h4>
      <p>L'Italia, isole comprese, è proiettata (proiezione equivalente di Albers centrata sull'Italia) e tagliata in
      ${data.world.grid.cols}×${data.world.grid.rows} esagoni, ciascuno di circa ${String(hexKm()).replace(".", ",")} km da vertice a vertice.
      Ogni esagono appartiene alla regione e al comune sotto il suo centro. Il terreno viene dalle quote di elevazione
      campionate dentro ogni esagono.</p>
      <p>Le <b>città</b> sono le province e le città metropolitane (107 unità), segnate sul capoluogo; dove una provincia
      ne ha più d'uno, sul più popoloso. I loro numeri coprono tutta la provincia o città metropolitana, non solo il comune capoluogo.</p>
      <h4>Comandi</h4>
      <p>Trascina o usa le frecce / WASD per spostarti · rotellina, +/– o doppio clic per ingrandire · clicca una città o una
      regione per aprirla · / o ⌘K per cercare · L per scorrere le lenti · R per mostrare o nascondere le risorse · ? per tutte
      le scorciatoie · Esc per chiudere.</p>
      <p>La barra degli indirizzi contiene sempre un link a ciò che stai guardando (lente, selezione e vista): usa
      <i>Condividi</i> per copiarlo o per scaricare un'immagine.</p>
      <h4>Crediti</h4>
      <p>italiaciv è un progetto di <a href="https://marcoreds.com/?utm_source=italiaciv" target="_blank" rel="noopener"><b>Marco Rossi</b></a> (Venture Bottega). È un port italiano di
      <a href="https://karpathy.ai/usaciv/" target="_blank" rel="noopener">usaciv</a> di Andrej Karpathy (licenza MIT).
      Il codice è aperto su <a href="https://github.com/MacroReds/italiaciv" target="_blank" rel="noopener">GitHub</a>. Non è affiliato né approvato da alcun editore di videogiochi.</p>`,
    Yields: () => `
      ${h2("y-production", "⚙️", PAGE_LABEL.Yields)}
      <p>Le rese dei giochi di civiltà, tradotte in misure reali. Le rese basate sul lavoro contano gli occupati di un
      settore (a seconda della fonte, dove vivono o dove sta l'unità locale dell'impresa: lo dice ogni descrizione).
      <b>L'Oro è il valore aggiunto</b>: la ricchezza prodotta in un anno, contata dove si lavora.</p>
      <table>${data.nation.yields.map((y) => `<tr><td class="ic" style="color:${esc(y.color)}">${glyph(y, 26)}</td><td><b style="color:${esc(y.color)}">${esc(y.label)}</b><br>${esc(y.description)}</td></tr>`).join("")}</table>
      <h4>Reddito e lavoro</h4>
      <p>Il reddito è la media dei redditi IRPEF dichiarati per contribuente (MEF, comune di domicilio fiscale), non il
      reddito di una famiglia. Dove una misura non è disponibile per l'Italia (disoccupazione comunale, valore delle case,
      affitti) il pannello non mostra la riga: il dato mancante resta vuoto, non è zero.</p>`,
    States: () => `
      ${h2("terrain", "🗺️", PAGE_LABEL.States)}
      <p>Clicca un esagono di terra senza città per aprire la sua regione. I numeri di una regione sono i totali e le
      medie regionali, calcolati dalle stesse tabelle delle città (${esc(data.nation.vintage)}${data.nation.gdp_vintage ? `; valore aggiunto: ${esc(data.nation.gdp_vintage)}` : ""}),
      non la somma delle sue province: contano anche le aree meno urbane.</p>
      <p>Le <b>posizioni</b> ("#3 di 20") confrontano le 20 regioni; 1 è la più grande.</p>
      <p>Le città vengono elencate sotto la regione in cui cadono; una provincia i cui comuni stanno in più regioni compare
      sotto ognuna, con i numeri dell'intera provincia.</p>
      ${data.states ? "" : `<p class="muted">In questa versione dei dati manca states.json: i pannelli regionali mostrano solo nomi e città.</p>`}`,
    Terrain: () => {
      const t = data.w?.tables || resolveTables(data.world.tables);
      const hasCover = Array.isArray(data.world.cover);
      const row = (x) => `<tr><td class="nm">${x.color ? `<span class="swatch" style="background:${esc(x.color)}"></span>` : ""}${
        COVER_ICON[x.key] ? icon(COVER_ICON[x.key], "", { size: 15 }) + " " : ""}<b>${esc(x.name)}</b></td><td>${esc(x.rule || "")}</td></tr>`;
      return `
      ${h2("terrain", "🗺️", PAGE_LABEL.Terrain)}
      <p>Ogni esagono fa la media dei campioni di quota ETOPO al suo interno. Il rilievo dipende dalla quota media e dalla
      rugosità (deviazione standard) di quei campioni; l'ombreggiatura dalle differenze di quota con gli esagoni vicini,
      illuminati da nord-ovest.</p>
      <h4>${icon("l-forest", "🌲", { size: 16 })} Copertura del suolo</h4>
      ${hasCover
        ? `<p>Il colore di base di ogni esagono è il gruppo di copertura del suolo dominante: il più frequente tra i campioni di terra al suo interno.
           I piccoli simboli mostrano la miscela: gli alberi crescono con la quota di bosco; campi, canneti, arbusti e ciuffi d'erba
           indicano seminativi, zone umide, macchia e prateria.</p>
           <table>${t.cover.filter((x) => x.id > 0).map(row).join("")}</table>`
        : `<p class="muted">In questa versione dei dati manca il livello di copertura del suolo: la terra è colorata in base alla quota.</p>`}
      <h4>Rilievo</h4>
      <table>${t.relief.map(row).join("")}</table>
      <h4>${icon("r-hydro", "💧", { size: 16 })} Acqua</h4>
      <table>${t.water.filter((x) => x.id > 0).map(row).join("")}</table>
      <h4>Oltre i confini</h4>
      <p class="muted">La terra straniera (Francia, Svizzera, Austria, Slovenia, Croazia, Balcani e Nord Africa) è disegnata sotto una
      nebbia leggera: serve da contesto e non è mappata nel dettaglio.</p>`;
    },
    Lenses: () => `
      ${h2("layers", "▤", PAGE_LABEL.Lenses)}
      <p>Le lenti ricolorano la mappa secondo una sola misura, costruita su dati comunali (${esc(data.lenses.vintage)}). Ogni esagono viene campionato
      in 7 punti. Un comune che ne copre alcuni si assume coprire quella quota dell'esagono. I piccoli comuni densi che nessun
      campione intercetta sono aggiunti all'esagono che contiene il loro centro. Il reddito è mediato sui comuni dell'esagono,
      pesando i residenti.</p>
      <p>La legenda mostra quanti esagoni cadono su ogni valore. Passaci sopra con il mouse o trascina per mostrare sulla mappa solo quell'intervallo.</p>
      ${(data.lenses.groups || [{ id: null, name: "" }]).map((g) => {
        const ls = data.lenses.lenses.filter((l) => !g.id || l.group === g.id);
        if (!ls.length) return "";
        return `${g.name ? `<h3 class="grp">${icon(`g-${g.id}`, "", { size: 16 })} ${esc(g.name)}</h3>` : ""}${ls.map((l) => `
          <div class="lens-entry"><div class="le-ic">${glyph(l, 26)}</div><div>
          <h4>${esc(l.name)}</h4><p>${esc(l.description)}<br>
          <i class="le-ramp" style="background:linear-gradient(90deg, ${(l.ramp || []).map(esc).join(",")})"></i>
          <span class="muted">Scala: ${esc(l.scale === "log" ? "logaritmica" : l.scale === "linear" ? "lineare" : l.scale)}, ${l.domain ? lensNum(l.domain[0]) + "–" + lensNum(l.domain[1]) : ""} ${esc(l.unit)}${
            l.higher_is === "good" ? " · più alto è meglio" : l.higher_is === "bad" ? " · più alto è peggio" : ""}${l.source ? " · " + esc(srcName(l.source)) : ""}</span></p></div></div>`).join("")}`;
      }).join("")}`,
    Resources: () => {
      const r = data.resources;
      if (!r?.types?.length) return `${h2("resources", "⛏️", PAGE_LABEL.Resources)}<p class="muted">In questa versione dei dati manca il livello delle risorse.</p>`;
      const count = new Map();
      for (const it of r.items || []) count.set(it.type, (count.get(it.type) || 0) + 1);
      const cats = [...new Set(r.types.map((t) => t.category || "other"))];
      return `
      ${h2("resources", "⛏️", PAGE_LABEL.Resources)}
      <p>Le risorse segnano sulla mappa le maggiori centrali elettriche, miniere e giacimenti di petrolio e gas, sugli esagoni in cui si trovano.
      Si mostrano solo i siti rilevanti: la soglia di ogni tipo è nella sua descrizione. Con la mappa ridotta un esagono mostra la
      risorsa di rango più alto; ingrandisci per vederne altre. Premi <b>R</b> per mostrarle o nasconderle.</p>
      ${r.license ? `<p class="muted">${esc(r.license)}</p>` : ""}
      ${cats.map((c) => `<h4>${esc(CATEGORY[c] || c)}</h4><table class="res-table">
        <tr><th></th><th>Tipo</th><th>Cosa conta</th><th>Siti</th></tr>
        ${r.types.filter((t) => (t.category || "other") === c).map((t) => `<tr>
          <td class="ic"><span class="res-ic" style="background:${esc(t.color || "#24384f")};color:${inkOn(t.color)}">${glyph(t, 20)}</span></td>
          <td class="nm"><b>${esc(t.name)}</b>${t.unit ? `<br><span class="muted">valore in ${esc(t.unit)}</span>` : ""}</td>
          <td>${esc(t.description || "")}<br><span class="muted">Fonte: ${esc(srcName(t.source))}</span></td>
          <td class="num">${count.get(t.id) || 0}</td></tr>`).join("")}</table>`).join("")}`;
    },
    Sources: () => `
      ${h2("pedia", "📖", PAGE_LABEL.Sources)}
      ${data.sources.map((s) => `
        <h4>${esc(s.title)}</h4>
        <p>${esc(s.description)}<br>
        <span class="muted">${esc(s.publisher)} · ${esc(s.license)}${s.vintage ? " · " + esc(s.vintage) : ""} ·
        <a href="${esc(s.homepage)}" target="_blank" rel="noopener">sito</a></span></p>
        <table>${(s.files || []).map((f) => `<tr><td><code>${esc(f.url)}</code></td><td class="muted" style="white-space:nowrap">${esc((f.retrieved || "").slice(0, 10))}<br>${BYTES_MB(f.bytes || 0)} MB</td></tr>`).join("")}</table>`).join("")}`,
  };

  const show = (name) => {
    if (!pages[name]) name = "About this map";
    body.innerHTML = pages[name]();
    body.scrollTop = 0;
    nav.querySelectorAll("button").forEach((b) => {
      const on = b.dataset.page === name;
      b.classList.toggle("active", on);
      b.setAttribute("aria-current", on ? "page" : "false");
    });
  };
  nav.innerHTML = `<div class="hd">Almanacco</div>` + Object.keys(pages).map((p) => `<button data-page="${esc(p)}">${esc(PAGE_LABEL[p] || p)}</button>`).join("");
  nav.onclick = (e) => {
    const b = e.target.closest("button[data-page]");
    if (b) show(b.dataset.page);
  };
  const close = () => {
    if (modal.hidden) return;
    modal.hidden = true;
    if (restoreFocus && document.contains(restoreFocus)) restoreFocus.focus();
    restoreFocus = null;
  };
  modal.onclick = (e) => {
    if (e.target === modal || e.target.closest("[data-close]")) close();
  };
  // Keep Tab inside the dialog.
  modal.addEventListener("keydown", (e) => {
    if (e.key !== "Tab") return;
    const f = [...card.querySelectorAll("button, a[href], [tabindex]:not([tabindex='-1'])")].filter((x) => x.offsetParent);
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });

  return {
    open(page = "About this map") {
      if (modal.hidden) restoreFocus = document.activeElement;
      show(page);
      modal.hidden = false;
      (nav.querySelector("button.active") || card.querySelector("[data-close]"))?.focus();
    },
    close,
    get isOpen() {
      return !modal.hidden;
    },
  };
}
