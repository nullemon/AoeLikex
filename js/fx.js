// Fire, smoke and dust from sprite sheets (tools/blender/flames.py: simulated burning gas). Each sheet is a loop of equal cells.
import { freshImage } from './fresh.js';
let sheets = {};
let halo = null;

// effects: the `effects` part of the sprite manifest. The pictures arrive a little after those of the land (js/sprites.js); until then nothing is drawn.
export function loadEffects(base, effects) {
  for (const k in effects || {}) freshImage(base + effects[k].file).then((img) => { sheets[k] = { ...effects[k], img }; }, () => { /* without it */ });
}

export const sheetOf = (name) => sheets[name]; // js/boatview.js
function frame(ctx, name, i, x, y, alpha, scale = 1) {
  const s = sheets[name];
  if (!s || alpha <= 0.02) return;
  i = Math.floor(i) % s.n;
  const q = scale / s.pixel;
  ctx.globalAlpha = Math.min(1, alpha);
  ctx.drawImage(s.img, (i % s.cols) * s.w, Math.floor(i / s.cols) * s.h, s.w, s.h, x - s.ax * q, y - s.ay * q, s.w * q, s.h * q);
  ctx.globalAlpha = 1;
}

// A column of smoke rising from (x, y). strength 0..1
export function smoke(ctx, x, y, size, t, seed, strength = 1) {
  frame(ctx, 'smokeA', t * 11 + Math.abs(seed) * 17, x, y, strength, size);
}

// Flames, and the light they throw on whatever is behind them.
export function fire(ctx, x, y, size, t, seed) {
  if (!halo) {
    halo = document.createElement('canvas'); halo.width = halo.height = 64;
    const h = halo.getContext('2d'), g = h.createRadialGradient(32, 32, 2, 32, 32, 32);
    g.addColorStop(0, 'rgba(255,150,50,0.55)'); g.addColorStop(0.5, 'rgba(255,100,20,0.18)'); g.addColorStop(1, 'rgba(255,80,0,0)');
    h.fillStyle = g; h.fillRect(0, 0, 64, 64);
  }
  const small = size < 0.75, r = (small ? 26 : 46) * (0.97 + 0.03 * Math.sin(t * 1.4 + seed)) /* it breathes, it does not flicker */, was = ctx.globalCompositeOperation;
  ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.6;
  ctx.drawImage(halo, x - r, y - r * 0.75 - 6, r * 2, r * 1.5);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = was;
  const n = t * 17 + Math.abs(seed) * 7;
  if (small) frame(ctx, 'fireC', n, x, y, Math.min(1, size * 3));
  else frame(ctx, Math.floor(Math.abs(seed)) % 2 ? 'fireA' : 'fireB', n, x, y, 1);
  if (size > 1.25) frame(ctx, 'fireC', n + 9, x + (Math.sin(seed) > 0 ? 17 : -17), y + 5, 1);
}

// A fire that has eaten a hole into a roof or a wall: the charred hole, the flames in it, and its near edge in front of their foot (tools/charred.py).
// grow 0..1: how far it has got. size: how much room it has.
export function holeFire(ctx, x, y, size, grow, t, seed) {
  const s = sheets.charred, side = Math.sin(seed * 1.7) > 0 ? 1 : -1, k = Math.floor(Math.abs(seed)) % 4, q = (size * (0.6 + 0.4 * grow)) / (s ? s.pixel : 2), g = size * (0.6 + 0.4 * grow);
  const hole = (row) => { if (s) ctx.drawImage(s.img, k * s.w, row * s.h, s.w, s.h, x - s.w * q / 2, y - s.h * q / 2, s.w * q, s.h * q); };
  hole(0);
  if (grow > 0.3) frame(ctx, 'fireC', t * 17 + Math.abs(seed) * 5, x - 9 * g * side, y + 3 * g, 1, g);
  fire(ctx, x + 3 * g * side, y + 5 * g, g > 0.86 ? 1 : 0.7, t, seed);
  hole(1);
}

// The dust of something that comes down: a low cloud running out over the ground and thinning (dustB, a small one dustC). The sheets are grey; the tone is what fell.
const TONES = { stone: '#d6bf9e', straw: '#f0d08a', earth: '#cdae86' }, tinted = new Map();
function tint(name, i, tone) {
  const s = sheets[name], key = name + i + tone; let c = tinted.get(key); if (c) return c;
  if (tinted.size > 60) tinted.delete(tinted.keys().next().value); // only what is in the air is kept
  c = document.createElement('canvas'); c.width = s.w; c.height = s.h; const x = c.getContext('2d'), put = () => x.drawImage(s.img, (i % s.cols) * s.w, Math.floor(i / s.cols) * s.h, s.w, s.h, 0, 0, s.w, s.h);
  put(); x.globalCompositeOperation = 'multiply'; x.fillStyle = TONES[tone] || TONES.earth; x.fillRect(0, 0, s.w, s.h); x.globalCompositeOperation = 'destination-in'; put();
  tinted.set(key, c); return c;
}
// p: 0 to 1, quick at first. r: half the width of what fell, on the screen (24 for one tile).
export function cloud(ctx, x, y, r, p, tone, alpha = 1) {
  const name = r < 40 ? 'dustC' : 'dustB', s = sheets[name]; if (!s) return;
  const at = (s.n - 1) * p ** 0.75, i = Math.floor(at), f = at - i, q = r / (name === 'dustB' ? 96 : 24) / s.pixel * (0.72 + 0.28 * Math.min(1, p * 5)); // it swells
  alpha *= Math.min(1, 0.2 + p * 9);
  ctx.save(); ctx.translate(x, y); ctx.scale(q, q);
  ctx.globalAlpha = alpha * (i + 1 < s.n ? 1 : 1 - f); ctx.drawImage(tint(name, i, tone), -s.ax, -s.ay);
  if (f > 0.4 && i + 1 < s.n) { ctx.globalAlpha = alpha * (f - 0.4) / 0.6; ctx.drawImage(tint(name, i + 1, tone), -s.ax, -s.ay); }
  ctx.restore();
}

// Dust carried by water and wind, in single lumps. p runs from 0 to 1, r is about the building's half width.
export function burst(ctx, x, y, r, p, seed) {
  const s = sheets.dustA;
  if (!s) return;
  const n = Math.max(5, Math.round(r / 5));
  for (let k = 0; k < n; k++) {
    const a = k * 2.4 + seed, q = Math.sqrt((k + 0.5) / n), late = (k % 4) * 0.07, u = (p - late) / (1 - 0.21);
    if (u < 0 || u >= 1) continue;
    const go = r * q * (0.75 + 0.45 * u);
    frame(ctx, 'dustA', 2 + u * (s.n - 3), x + Math.cos(a) * go, y + Math.sin(a) * go * 0.5 - (1 - q) * 14, 1);
  }
}

// One puff of dust carried along by the wind (js/weather.js). i: which picture of its life.
export function dust(ctx, x, y, i, alpha, size) { frame(ctx, 'dustA', i, x, y, alpha, size); }

// The dust of an army on the march, seen from far: it wells up from a stretch of road and drifts off with the wind. big: 0..1; from the side of the picture where it stands, a smaller one.
export function plume(ctx, x, y, big, t, seed, size = 1) {
  const s = sheets.dustA; if (!s) return;
  for (let k = 0; k < 26; k++) {
    const u = (t * 0.16 + k * 0.6180) % 1, side = Math.sin(k * 2.4 + seed) * 105 * (0.55 + 0.45 * u);
    frame(ctx, 'dustA', 2 + u * (s.n - 4), x + (side + u * 22) * size, y + (Math.cos(k * 1.7) * 9 - u * 74 * (0.5 + 0.5 * big)) * size, big * Math.min(1, u * 6, (1 - u) * 2.2), (1.5 + u * 2.1) * size);
  }
}
