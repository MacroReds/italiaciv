// Benvenuto in inglese per chi apre la mappa con il browser in un'altra lingua (aggiunto il 2/12/2026).
// L'interfaccia resta in italiano: questo riquadro spiega solo cos'è la mappa e come leggerla.
// Si vede una volta sola (localStorage); ?lang=en lo forza, ?lang=it lo spegne.

const KEY = "italiaciv.welcomeEn.dismissed";

function wanted() {
  const q = new URLSearchParams(location.search).get("lang");
  if (q === "en") return true;
  if (q === "it") return false;
  try { if (localStorage.getItem(KEY)) return false; } catch { /* storage bloccato: si mostra comunque */ }
  const langs = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || "it"];
  return !langs.some((l) => /^it\b/i.test(l));
}

function show() {
  const box = document.createElement("div");
  box.id = "welcome-en";
  box.className = "panel welcome-en";
  box.setAttribute("role", "dialog");
  box.setAttribute("aria-labelledby", "welcome-en-title");
  box.lang = "en";
  box.innerHTML = `
    <button class="close icon-btn" aria-label="Close">✕</button>
    <h2 id="welcome-en-title">Welcome to italiaciv</h2>
    <p>The real Italy, drawn as a strategy-game map: 12,856 hexes of 3 km, 107 cities and 7,896 municipalities,
      all from public data (ISTAT, MEF, OMI, Eurostat, OpenStreetMap).</p>
    <ul>
      <li><b>Click a city banner</b> to open its card: people, jobs, income, house prices.</li>
      <li><b>Lenti</b> (bottom right) recolour the map: density, age, income, house prices, graduates.</li>
      <li><b>Almanacco</b> (the book, top right) says what every number means and where it comes from.</li>
    </ul>
    <p class="muted">The interface is in Italian. Yields: Cibo = food, Produzione = production, Oro = gold,
      Scienza = science, Cultura = culture. An Italian port of Andrej Karpathy's
      <a href="https://karpathy.ai/usaciv" target="_blank" rel="noopener">usaciv</a>.</p>
    <button class="btn welcome-en-ok">Got it</button>`;
  const close = () => {
    box.remove();
    try { localStorage.setItem(KEY, "1"); } catch { /* niente */ }
  };
  box.querySelector(".close").addEventListener("click", close);
  box.querySelector(".welcome-en-ok").addEventListener("click", close);
  document.addEventListener("keydown", function esc(e) {
    if (e.key === "Escape" && document.body.contains(box)) { close(); document.removeEventListener("keydown", esc); }
  });
  document.body.appendChild(box);
  box.querySelector(".welcome-en-ok").focus({ preventScroll: true });
}

if (wanted()) {
  // aspetta che la mappa abbia finito di caricare, così il riquadro non copre la scritta di caricamento
  const loading = document.getElementById("loading");
  const ready = () => !loading || loading.hidden || !document.body.contains(loading) || getComputedStyle(loading).display === "none";
  const t0 = Date.now();
  const poll = () => (ready() || Date.now() - t0 > 15000 ? setTimeout(show, 600) : setTimeout(poll, 250));
  poll();
}
