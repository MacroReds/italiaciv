// Riepilogo di tastiera e mouse.
import { icon } from "../ui/icon.js";

const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent || "");
const MOD = isMac ? "⌘" : "Ctrl";

const ROWS = [
  ["Muoversi", [
    [["Trascina", "←↑→↓", "WASD"], "Sposta la mappa"],
    [["Rotellina", "+", "–"], "Ingrandisci e riduci"],
    [["Doppio clic"], "Ingrandisci su un punto"],
    [["Due dita"], "Pizzica per ingrandire, trascina per spostare (touch)"],
    [["Minimappa"], "Clicca o trascina per saltare"],
  ]],
  ["Esplorare", [
    [["Clic su una città"], "Apre la schermata della città"],
    [["Clic sul territorio"], "Apre quella regione"],
    [["/", `${MOD} K`], "Cerca città, regioni e comuni"],
    [["L", "Shift L"], "Lente successiva / precedente"],
    [["Legenda"], "Passa il mouse o trascina sulla scala per mostrare solo quell'intervallo"],
    [["R"], "Mostra o nascondi le risorse"],
  ]],
  ["Pannelli", [
    [["?"], "Questo aiuto"],
    [["Esc"], "Chiude aiuto, ricerca, Almanacco e poi il pannello"],
  ]],
];

export function initHelp() {
  const modal = document.getElementById("help");
  if (!modal) return { open() {}, close() {}, get isOpen() { return false; } };
  const card = modal.querySelector(".help-card");
  let restore = null;
  card.innerHTML = `
    <button class="icon-btn help-close" data-close aria-label="Chiudi l'aiuto">${icon("close", "✕", { size: 13 })}</button>
    <h2 id="help-title">${icon("help", "?", { size: 22 })}<span>Comandi</span></h2>
    <div class="help-cols">${ROWS.map(([title, rows]) => `
      <section><h3>${title}</h3>${rows.map(([keys, what]) => `
        <div class="help-row"><span class="keys">${keys.map((k) => `<kbd>${k}</kbd>`).join("")}</span><span>${what}</span></div>`).join("")}
      </section>`).join("")}</div>
    <p class="help-foot">Ogni numero risale a dati pubblici: apri l'<b>Almanacco</b> per le fonti.
      Il link nella barra degli indirizzi riapre sempre questa vista esatta.</p>
    <p class="help-foot">italiaciv è un progetto di <a href="https://marcoreds.com/?utm_source=italiaciv" target="_blank" rel="noopener"><b>Marco Rossi</b></a> (Venture Bottega). È un port italiano di
      <a href="https://karpathy.ai/usaciv/" target="_blank" rel="noopener">usaciv</a> di Andrej Karpathy (licenza MIT),
      di cui riprende l'idea e il codice. Il codice è aperto su <a href="https://github.com/MacroReds/italiaciv" target="_blank" rel="noopener">GitHub</a>. Non è affiliato né approvato da alcun editore di videogiochi.</p>`;

  const close = () => {
    if (modal.hidden) return;
    modal.hidden = true;
    if (restore && document.contains(restore)) restore.focus();
    restore = null;
  };
  modal.addEventListener("click", (e) => {
    if (e.target === modal || e.target.closest("[data-close]")) close();
  });
  modal.addEventListener("keydown", (e) => {
    if (e.key !== "Tab") return;
    e.preventDefault(); // the only focusable control is the close button
    card.querySelector("[data-close]").focus();
  });

  return {
    open() {
      if (!modal.hidden) return;
      restore = document.activeElement;
      modal.hidden = false;
      card.querySelector("[data-close]").focus();
    },
    close,
    toggle() { modal.hidden ? this.open() : close(); },
    get isOpen() { return !modal.hidden; },
  };
}
