// Sovrapposizioni del trailer, disegnate in pixel d'uscita (1920×1080) sopra la mappa: schede di titolo e di chiusura,
// didascalie, chip, legenda della lente e pannello città. Solo Canvas 2D, con le icone dell'app.
import { drawIcon, hasIcon } from "../../js/icons.js";

export const SERIF = '"Palatino Linotype", Palatino, "Book Antiqua", Georgia, serif';
export const SANS = '-apple-system, "Helvetica Neue", "Segoe UI", system-ui, sans-serif';
const GOLD = "#c9a45c", GOLD_HI = "#ecd08e", INK = "#efe4c6", INK_DIM = "#b9ab88";

// --- timing helpers -----------------------------------------------------------------------------------------------
export const clamp01 = (t) => Math.max(0, Math.min(1, t));
export const smooth = (t) => { t = clamp01(t); return t * t * (3 - 2 * t); };
export const easeInOut = (t) => { t = clamp01(t); return t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2; };
export const easeOut = (t) => { t = clamp01(t); return 1 - (1 - t) ** 3; };
export const lerp = (a, b, t) => a + (b - a) * t;
/** 0 before `a`, eased up to 1 over `fin` s, held, eased down to 0 over `fout` s ending at `b`. */
export function win(t, a, b, fin = 0.35, fout = 0.35) {
  if (t < a || t > b) return 0;
  return Math.min(fin > 0 ? smooth((t - a) / fin) : 1, fout > 0 ? smooth((b - t) / fout) : 1);
}

function spacing(ctx, px) {
  if ("letterSpacing" in ctx) ctx.letterSpacing = `${px}px`;
}

// --- frame treatments ---------------------------------------------------------------------------------------------
export function vignette(ctx, W, H, k = 0.55) {
  if (k <= 0) return;
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 1.05);
  g.addColorStop(0, "rgba(4,8,14,0)");
  g.addColorStop(1, `rgba(4,8,14,${k})`);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
}

export function darken(ctx, W, H, a) {
  if (a <= 0) return;
  ctx.fillStyle = `rgba(5,9,15,${a})`;
  ctx.fillRect(0, 0, W, H);
}

/** A horizontal band of shade behind captions: transparent at the top edge, `a` at the bottom. */
function bottomShade(ctx, W, H, h, a) {
  const g = ctx.createLinearGradient(0, H - h, 0, H);
  g.addColorStop(0, "rgba(5,9,15,0)");
  g.addColorStop(0.55, `rgba(5,9,15,${a * 0.75})`);
  g.addColorStop(1, `rgba(5,9,15,${a})`);
  ctx.fillStyle = g;
  ctx.fillRect(0, H - h, W, h);
}

// A small gold star emblem, as on the app's share images.
function star(ctx, cx, cy, R, r, fill) {
  ctx.beginPath();
  for (let k = 0; k < 10; k++) {
    const a = -Math.PI / 2 + (k * Math.PI) / 5;
    const rr = k % 2 ? r : R;
    ctx.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr);
  }
  ctx.closePath();
  ctx.fillStyle = fill;
  ctx.fill();
}

function emblem(ctx, x, y, r) {
  ctx.beginPath(); ctx.arc(x, y, r + 3, 0, Math.PI * 2); ctx.fillStyle = "#120d06"; ctx.fill();
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2);
  const g = ctx.createLinearGradient(x, y - r, x, y + r);
  g.addColorStop(0, "#f1d690"); g.addColorStop(1, "#9c7633");
  ctx.fillStyle = g; ctx.fill();
  ctx.beginPath(); ctx.arc(x, y, r * 0.84, 0, Math.PI * 2); ctx.fillStyle = "#2a4d8f"; ctx.fill();
  star(ctx, x, y + r * 0.04, r * 0.5, r * 0.21, "#f8f0d8");
}

// An ornamental rule: line – diamond – line.
function ornament(ctx, cx, y, half, alpha = 1) {
  ctx.save();
  ctx.globalAlpha *= alpha;
  const g = ctx.createLinearGradient(cx - half, 0, cx + half, 0);
  g.addColorStop(0, "rgba(201,164,92,0)");
  g.addColorStop(0.5, "rgba(236,208,142,1)");
  g.addColorStop(1, "rgba(201,164,92,0)");
  ctx.fillStyle = g;
  ctx.fillRect(cx - half, y - 1, half - 18, 2);
  ctx.fillRect(cx + 18, y - 1, half - 18, 2);
  ctx.beginPath();
  ctx.moveTo(cx, y - 7); ctx.lineTo(cx + 9, y); ctx.lineTo(cx, y + 7); ctx.lineTo(cx - 9, y); ctx.closePath();
  ctx.fillStyle = GOLD_HI;
  ctx.fill();
  ctx.restore();
}

/** Gold, engraved serif text (centred at x). */
function goldText(ctx, text, x, y, px, { track = 0.12, align = "center", weight = "bold" } = {}) {
  ctx.save();
  ctx.font = `${weight} ${px}px ${SERIF}`;
  spacing(ctx, px * track);
  ctx.textAlign = align;
  ctx.textBaseline = "alphabetic";
  // drop shadow
  ctx.fillStyle = "rgba(0,0,0,.75)";
  ctx.shadowColor = "rgba(0,0,0,.8)";
  ctx.shadowBlur = px * 0.25;
  ctx.fillText(text, x, y + px * 0.04);
  ctx.shadowBlur = 0;
  ctx.shadowColor = "transparent";
  const g = ctx.createLinearGradient(0, y - px * 0.8, 0, y + px * 0.1);
  g.addColorStop(0, "#fff0c4");
  g.addColorStop(0.45, "#ecd08e");
  g.addColorStop(0.55, "#c9a45c");
  g.addColorStop(1, "#8f6a2c");
  ctx.fillStyle = g;
  ctx.fillText(text, x, y);
  ctx.lineWidth = Math.max(1, px / 60);
  ctx.strokeStyle = "rgba(60,40,10,.55)";
  ctx.strokeText(text, x, y);
  ctx.restore();
}

function plainText(ctx, text, x, y, font, color, { align = "center", track = 0, shadow = true, maxWidth } = {}) {
  ctx.save();
  ctx.font = font;
  spacing(ctx, track);
  ctx.textAlign = align;
  ctx.textBaseline = "alphabetic";
  if (shadow) {
    ctx.shadowColor = "rgba(0,0,0,.85)";
    ctx.shadowBlur = 10;
    ctx.shadowOffsetY = 2;
  }
  ctx.fillStyle = color;
  if (maxWidth) ctx.fillText(text, x, y, maxWidth); else ctx.fillText(text, x, y);
  ctx.restore();
}

// --- title and end cards ------------------------------------------------------------------------------------------

/** k: 0..1 reveal progress (the title's tracking eases in). */
export function titleCard(ctx, W, H, cfg, alpha, k = 1) {
  if (alpha <= 0) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  const cy = H * 0.46;
  emblem(ctx, W / 2, cy - 170, 38);
  goldText(ctx, cfg.title.toUpperCase(), W / 2, cy, 118, { track: 0.06 + 0.06 * easeOut(k) });
  ornament(ctx, W / 2, cy + 44, 360, smooth(k * 1.4 - 0.2));
  if (cfg.subtitle) plainText(ctx, cfg.subtitle, W / 2, cy + 108, `italic 46px ${SERIF}`, INK, { track: 0.5 });
  ctx.restore();
}

/** lines = {credit (riga dei crediti), sources (le fonti), note (nota piccola), fallback (se cfg.url è vuoto)}. */
export function endCard(ctx, W, H, cfg, lines, alpha, k = 1) {
  if (alpha <= 0) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  const cy = H * 0.38;
  emblem(ctx, W / 2, cy - 160, 36);
  goldText(ctx, cfg.title.toUpperCase(), W / 2, cy, 104, { track: 0.11 });
  ornament(ctx, W / 2, cy + 40, 340);
  if (cfg.subtitle) plainText(ctx, cfg.subtitle, W / 2, cy + 102, `italic 42px ${SERIF}`, INK, { track: 0.4 });
  const cta = cfg.url || lines.fallback;
  if (cta) {
    ctx.globalAlpha = alpha * smooth(k * 2 - 0.4);
    plainText(ctx, cta, W / 2, cy + 214, `600 ${cfg.url ? 64 : 44}px ${SANS}`, "#ffffff", { track: cfg.url ? 1.5 : 3 });
  }
  ctx.globalAlpha = alpha * smooth(k * 2);
  plainText(ctx, lines.credit, W / 2, cy + 306, `600 36px ${SANS}`, GOLD_HI, { track: 1 });
  if (lines.sources) plainText(ctx, lines.sources, W / 2, cy + 360, `500 28px ${SANS}`, "#cfc29f", { track: 0.4, maxWidth: W - 200 });
  if (lines.note) plainText(ctx, lines.note, W / 2, cy + 408, `500 24px ${SANS}`, INK_DIM, { track: 0.4, maxWidth: W - 200 });
  ctx.restore();
}

// --- captions -----------------------------------------------------------------------------------------------------

/**
 * Lower-left caption: {kicker (small caps, gold), title (big serif), sub (sans), source (small)}. `p` is the reveal
 * progress used to slide it up.
 */
export function caption(ctx, W, H, c, alpha, p = 1) {
  if (alpha <= 0) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  bottomShade(ctx, W, H, 420, 0.9);
  const x = 96;
  let y = H - 92 + (1 - easeOut(p)) * 30;
  if (c.source) {
    plainText(ctx, c.source, x, y, `500 30px ${SANS}`, "#cfc29f", { align: "left", track: 0.5 });
    y -= 58;
  }
  if (c.sub) {
    plainText(ctx, c.sub, x, y, `600 42px ${SANS}`, INK, { align: "left" });
    y -= 70;
  }
  if (c.title) {
    goldText(ctx, c.title, x, y, 78, { align: "left", track: 0.03 });
    y -= 92;
  }
  if (c.kicker) {
    ctx.fillStyle = GOLD;
    ctx.fillRect(x, y - 13, 46, 3);
    plainText(ctx, c.kicker.toUpperCase(), x + 62, y, `600 28px ${SANS}`, GOLD_HI, { align: "left", track: 5 });
  }
  ctx.restore();
}

/** A pill chip with an icon medallion: {icon, label, sub}. Returns its height. (x, y) = top-left. */
export function chip(ctx, x, y, c, alpha, { size = 1 } = {}) {
  if (alpha <= 0) return 0;
  ctx.save();
  ctx.globalAlpha = alpha;
  const h = 76 * size, ic = 58 * size;
  ctx.font = `bold ${36 * size}px ${SERIF}`;
  spacing(ctx, 1.5);
  const lw = ctx.measureText(c.label).width;
  ctx.font = `500 ${25 * size}px ${SANS}`;
  spacing(ctx, 0.4);
  const sw = c.sub ? ctx.measureText(c.sub).width : 0;
  const wdt = h + 18 * size + Math.max(lw, sw) + 34 * size;
  const r = h / 2;
  ctx.beginPath();
  ctx.roundRect(x, y, wdt, h, r);
  const g = ctx.createLinearGradient(0, y, 0, y + h);
  g.addColorStop(0, "rgba(36,54,74,.94)");
  g.addColorStop(1, "rgba(17,26,37,.94)");
  ctx.fillStyle = g;
  ctx.shadowColor = "rgba(0,0,0,.6)";
  ctx.shadowBlur = 18;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.lineWidth = 2;
  ctx.strokeStyle = GOLD;
  ctx.stroke();
  if (c.icon && hasIcon(c.icon)) drawIcon(ctx, c.icon, x + r, y + r, ic, { shadow: true });
  const tx = x + h + 14 * size;
  ctx.textBaseline = "alphabetic";
  ctx.textAlign = "left";
  ctx.font = `bold ${36 * size}px ${SERIF}`;
  spacing(ctx, 1.5);
  ctx.fillStyle = GOLD_HI;
  ctx.fillText(c.label, tx, y + (c.sub ? 38 : 50) * size);
  if (c.sub) {
    ctx.font = `500 ${25 * size}px ${SANS}`;
    spacing(ctx, 0.4);
    ctx.fillStyle = "#cfc29f";
    ctx.fillText(c.sub, tx, y + 65 * size);
  }
  ctx.restore();
  return h;
}

/**
 * The lens legend, top-right: name + unit + a colour ramp with its end values. During a change from A to B (k 0..1)
 * the box stays put, the ramp crossfades and the text never overlaps: A's text slides up and out over the first
 * half, B's rises in over the second.
 */
export function lensLegend(ctx, W, H, A, alpha, B = null, k = 0) {
  if (alpha <= 0) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  const wdt = 620, x = W - wdt - 80, y = 70, h = 196;
  ctx.beginPath();
  ctx.roundRect(x, y, wdt, h, 14);
  const g = ctx.createLinearGradient(0, y, 0, y + h);
  g.addColorStop(0, "rgba(36,54,74,.95)");
  g.addColorStop(1, "rgba(15,23,33,.95)");
  ctx.fillStyle = g;
  ctx.shadowColor = "rgba(0,0,0,.6)";
  ctx.shadowBlur = 24;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.lineWidth = 2;
  ctx.strokeStyle = GOLD;
  ctx.stroke();
  ctx.save();
  ctx.clip();
  const rx = x + 34, ry = y + 118, rw = wdt - 68, rh = 22;
  ctx.fillStyle = "rgba(0,0,0,.7)";
  ctx.fillRect(rx - 2, ry - 2, rw + 4, rh + 4);
  const ramp = (L, a) => {
    if (a <= 0) return;
    const rg = ctx.createLinearGradient(rx, 0, rx + rw, 0);
    L.ramp.forEach((c, i) => rg.addColorStop(i / (L.ramp.length - 1), c));
    ctx.globalAlpha = alpha * a;
    ctx.fillStyle = rg;
    ctx.fillRect(rx, ry, rw, rh);
  };
  ramp(A, 1);
  if (B) ramp(B, smooth(k));
  const text = (L, a, dy) => {
    if (a <= 0) return;
    ctx.globalAlpha = alpha * a;
    if (L.icon && hasIcon(L.icon)) drawIcon(ctx, L.icon, x + 58, y + 58 + dy, 66, { shadow: true });
    ctx.textAlign = "left";
    ctx.textBaseline = "alphabetic";
    ctx.font = `bold 46px ${SERIF}`;
    spacing(ctx, 3);
    ctx.fillStyle = GOLD_HI;
    ctx.fillText(L.name.toUpperCase(), x + 110, y + 62 + dy, wdt - 140);
    ctx.font = `500 23px ${SANS}`;
    spacing(ctx, 0.3);
    ctx.fillStyle = INK_DIM;
    ctx.fillText(L.unit, x + 112, y + 94 + dy, wdt - 140);
    ctx.font = `600 25px ${SANS}`;
    spacing(ctx, 0);
    ctx.fillStyle = INK;
    ctx.fillText(L.lo, rx, ry + rh + 34 + dy * 0.4);
    ctx.textAlign = "right";
    ctx.fillText(L.hi, rx + rw, ry + rh + 34 + dy * 0.4);
  };
  if (B && k > 0) {
    const out = smooth(k / 0.55), inn = smooth((k - 0.45) / 0.55);
    text(A, 1 - out, -28 * out);
    text(B, inn, 28 * (1 - inn));
  } else text(A, 1, 0);
  ctx.restore();
  ctx.restore();
}

/** A gold ring that pulses around a point on the map (to point at the city a caption names). */
export function pulseRing(ctx, x, y, r, alpha, t) {
  if (alpha <= 0) return;
  ctx.save();
  for (let i = 0; i < 2; i++) {
    const p = ((t * 0.9 + i * 0.5) % 1);
    ctx.globalAlpha = alpha * (1 - p) * 0.85;
    ctx.beginPath();
    ctx.arc(x, y, r * (0.75 + 0.6 * p), 0, Math.PI * 2);
    ctx.lineWidth = 5 * (1 - p) + 1.5;
    ctx.strokeStyle = GOLD_HI;
    ctx.shadowColor = "rgba(255,210,120,.9)";
    ctx.shadowBlur = 18;
    ctx.stroke();
  }
  ctx.restore();
}

// --- Pannello città -----------------------------------------------------------------------------------------------

/**
 * La "schermata" della città: un pannello a destra nello stile del pannello città dell'app.
 * P = {name, full, stats: [[valore, etichetta]], yieldsTitle, yields: [{icon, color, label, value}], rowsTitle,
 *      rows: [{icon, label, value, cmp: {text, tone: "good"|"bad"|""}}], source}
 * slide: 0..1 (entra da destra). tt: secondi dall'apertura (le tessere compaiono una dopo l'altra).
 */
export function cityPanel(ctx, W, H, P, alpha, slide, tt) {
  if (alpha <= 0) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  const pw = 820, x = W - pw - 56 + (1 - easeOut(slide)) * (pw + 80), y = 56, h = H - 112;
  ctx.beginPath();
  ctx.roundRect(x, y, pw, h, 16);
  const g = ctx.createLinearGradient(0, y, 0, y + h);
  g.addColorStop(0, "rgba(30,46,64,.96)");
  g.addColorStop(1, "rgba(12,19,28,.96)");
  ctx.fillStyle = g;
  ctx.shadowColor = "rgba(0,0,0,.7)";
  ctx.shadowBlur = 30;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.lineWidth = 2.5;
  ctx.strokeStyle = GOLD;
  ctx.stroke();
  ctx.save();
  ctx.clip();
  const px = x + 44, iw = pw - 88;
  let cy = y + 92;
  ctx.textAlign = "left";
  ctx.textBaseline = "alphabetic";
  goldText(ctx, P.name.toUpperCase(), px, cy, 64, { align: "left", track: 0.08 });
  cy += 40;
  ctx.font = `500 22px ${SANS}`;
  spacing(ctx, 0.3);
  ctx.fillStyle = INK_DIM;
  ctx.fillText(P.full, px, cy, iw);
  // numeri grandi
  cy += 30;
  ctx.fillStyle = "rgba(201,164,92,.5)";
  ctx.fillRect(px, cy, iw, 1.5);
  cy += 66;
  const colW = iw / P.stats.length;
  P.stats.forEach(([val, lab], i) => {
    const sx = px + i * colW;
    ctx.font = `bold 46px ${SERIF}`;
    spacing(ctx, 0.5);
    ctx.fillStyle = INK;
    ctx.fillText(val, sx, cy, colW - 12);
    ctx.font = `500 21px ${SANS}`;
    spacing(ctx, 1.2);
    ctx.fillStyle = INK_DIM;
    ctx.fillText(lab.toUpperCase(), sx, cy + 32, colW - 12);
  });
  cy += 74;
  ctx.fillStyle = "rgba(201,164,92,.5)";
  ctx.fillRect(px, cy, iw, 1.5);
  // rese: una tessera per ciascuna, che compaiono una dopo l'altra
  cy += 52;
  ctx.font = `600 24px ${SANS}`;
  spacing(ctx, 4);
  ctx.fillStyle = GOLD_HI;
  ctx.fillText(P.yieldsTitle.toUpperCase(), px, cy);
  const tw = iw / P.yields.length;
  P.yields.forEach((yl, i) => {
    const a = smooth((tt - 0.35 - i * 0.12) / 0.25);
    if (a <= 0) return;
    const tx = px + i * tw + tw / 2, ty = cy + 14;
    ctx.save();
    ctx.globalAlpha *= a;
    if (yl.icon && hasIcon(yl.icon)) drawIcon(ctx, yl.icon, tx, ty + 44 - (1 - a) * 10, 62, { shadow: true });
    ctx.textAlign = "center";
    ctx.font = `bold 36px ${SERIF}`;
    spacing(ctx, 0.3);
    ctx.fillStyle = yl.color || INK;
    ctx.fillText(yl.value, tx, ty + 112, tw - 8);
    ctx.font = `500 20px ${SANS}`;
    spacing(ctx, 1.4);
    ctx.fillStyle = INK_DIM;
    ctx.fillText(yl.label.toUpperCase(), tx, ty + 142, tw - 8);
    ctx.restore();
  });
  ctx.textAlign = "left";
  cy += 14 + 142 + 28;
  ctx.fillStyle = "rgba(201,164,92,.5)";
  ctx.fillRect(px, cy, iw, 1.5);
  // lavoro e case: valore + confronto con l'Italia
  cy += 46;
  ctx.font = `600 24px ${SANS}`;
  spacing(ctx, 4);
  ctx.fillStyle = GOLD_HI;
  ctx.fillText(P.rowsTitle.toUpperCase(), px, cy);
  cy += 18;
  P.rows.forEach((r, i) => {
    const a = smooth((tt - 1.1 - i * 0.22) / 0.3);
    if (a <= 0) return;
    ctx.save();
    ctx.globalAlpha *= a;
    const dy = cy + i * 74 + (1 - a) * 10;
    if (r.icon && hasIcon(r.icon)) drawIcon(ctx, r.icon, px + 28, dy + 36, 48, { shadow: true });
    ctx.textAlign = "left";
    ctx.font = `600 27px ${SANS}`;
    spacing(ctx, 0.2);
    ctx.fillStyle = INK;
    ctx.fillText(r.label, px + 72, dy + 30, iw - 72 - 250);
    if (r.cmp?.text) {
      ctx.font = `500 22px ${SANS}`;
      spacing(ctx, 0.2);
      ctx.fillStyle = r.cmp.tone === "good" ? "#9fd76a" : r.cmp.tone === "bad" ? "#f08a6a" : INK_DIM;
      ctx.fillText(r.cmp.text, px + 72, dy + 62, iw - 72 - 250);
    }
    ctx.textAlign = "right";
    ctx.font = `bold 40px ${SERIF}`;
    spacing(ctx, 0.3);
    ctx.fillStyle = GOLD_HI;
    ctx.fillText(r.value, px + iw, dy + 48, 280);
    ctx.restore();
  });
  // fonti
  ctx.textAlign = "left";
  ctx.font = `500 19px ${SANS}`;
  spacing(ctx, 0.5);
  ctx.fillStyle = "rgba(185,171,136,.85)";
  ctx.fillText(P.source, px, y + h - 30, iw);
  ctx.restore();
  ctx.restore();
}
