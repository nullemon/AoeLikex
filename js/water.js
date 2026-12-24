// Everything that moves on the river: the rippling surface under the painted land, the foam that laps at the shore and
// the current breaking on the stones in the fords. All of it is made beforehand; a frame only copies pictures.
// The sheets come from tools/blender/river.py, which must agree on the numbers here.
import { TILE_W, TILE_H } from './data.js';
import { T_WATER } from './map.js';
import { groundDensity, groundFields } from './ground.js';

const HW = TILE_W / 2, HH = TILE_H / 2;
const FRAMES = 16, FPS = 10, CURRENT = 15; // pictures of the surface; map pixels a second
const RAPID_FRAMES = 8, RAPID_FPS = 9;
const LAPS = 9, LAP_FPS = 4.5, CELL = 48, SPAN = CELL + 2; // pictures of the lapping foam, and the size of the pieces it is kept in (with a clear gap between them in the sheet)
export const RAPID_KINDS = 4;

let river = { map: null }, skins = null;

// The surface slides with the current and its small waves change shape as it goes.
export function drawSurface(ctx, img, map, time, left, right, top, bottom) {
  const N = map.size, d = groundDensity(false);
  if (river.map !== map) { // the river's strip of the map, so that nothing is drawn where there is no water
    let lo = Infinity, hi = -Infinity;
    for (let k = 0; k < N * N; k++) if (map.terrain[k] >= T_WATER) { const s = k % N + Math.floor(k / N); lo = Math.min(lo, s); hi = Math.max(hi, s); }
    river = { map, top: (lo - 1) * HH, bottom: (hi + 3) * HH };
  }
  top = Math.max(top, river.top); bottom = Math.min(bottom, river.bottom);
  if (top >= bottom) return;
  skins = skins || Array.from({ length: FRAMES }, (_, f) => {
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height / FRAMES;
    c.getContext('2d').drawImage(img, 0, -f * c.height);
    return ctx.createPattern(c, 'repeat');
  });
  ctx.save();
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(N * HW, N * HH); ctx.lineTo(0, 2 * N * HH); ctx.lineTo(-N * HW, N * HH); ctx.closePath(); ctx.clip();
  const x = Math.round(time * CURRENT * d) % img.width;
  ctx.fillStyle = skins[Math.floor(time * FPS) % FRAMES]; ctx.scale(1 / d, 1 / d); ctx.translate(x, 0);
  ctx.fillRect(left * d - x - 1, top * d - 1, (right - left) * d + 2, (bottom - top) * d + 2);
  ctx.restore();
}

// Foam for one painted piece of land. near: [pixel, how far out (0 at the shore, 1 at the edge of the foam), beat, grain] for
// every pixel close to the shore. Small waves run in, each stretch of shore at its own time. Only the cells that hold foam are kept.
export function makeFoam(near, pw, ph) {
  if (!near.length) return null;
  const bw = Math.ceil(pw / CELL), at = new Int16Array(bw * Math.ceil(ph / CELL)).fill(-1), cells = [];
  for (let n = 0; n < near.length; n += 4) {
    const p = near[n], b = Math.floor(Math.floor(p / pw) / CELL) * bw + Math.floor((p % pw) / CELL);
    if (at[b] < 0) { at[b] = cells.length; cells.push([(b % bw) * CELL, Math.floor(b / bw) * CELL]); }
  }
  const cols = Math.min(cells.length, 40), rows = Math.ceil(cells.length / cols), c = document.createElement('canvas');
  c.width = cols * SPAN; c.height = rows * LAPS * SPAN;
  const ctx = c.getContext('2d'), id = ctx.createImageData(c.width, c.height), px = new Uint32Array(id.data.buffer);
  for (let n = 0; n < near.length; n += 4) {
    const p = near[n], s = near[n + 1], beat = near[n + 2], grain = near[n + 3], x = p % pw, y = Math.floor(p / pw);
    const b = at[Math.floor(y / CELL) * bw + Math.floor(x / CELL)], o = (Math.floor(b / cols) * SPAN + y % CELL) * c.width + (b % cols) * SPAN + x % CELL;
    for (let f = 0; f < LAPS; f++) {
      const t = (f / LAPS + beat) % 1, front = 0.92 * (1 - t) ** 0.8, off = s - front; // the crest is sharp in front and trails lace behind
      const thick = off < 0 ? 0.07 : 0.10 + 0.22 * t, e = 1 - Math.abs(off) / thick;
      if (e <= 0) continue;
      const a = Math.min(1, t * 2.6) * (t > 0.86 ? (1 - t) / 0.14 : 1) * (0.35 + e) - grain * (off < 0 ? 0.5 : 0.95);
      if (a > 0.08) px[o + f * rows * SPAN * c.width] = ((a > 0.62 ? 225 : a > 0.34 ? 160 : 90) << 24) | (a > 0.5 ? 0xe2eee8 : 0xc4d6cc);
    }
  }
  ctx.putImageData(id, 0, 0);
  return { c, cells, cols, step: rows * SPAN };
}

// k, ox, oy: the view (map pixels to screen pixels). shores: [foam, map x, map y, density] of the pieces on screen.
// Cells are placed on whole screen pixels, or the joints between them would show.
export function drawShore(ctx, img, map, time, k, ox, oy, shores) {
  const vw = ctx.canvas.width, vh = ctx.canvas.height, lap = Math.floor(time * LAP_FPS) % LAPS, m = ctx.getTransform();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  for (const [foam, x0, y0, d] of shores) foam.cells.forEach(([cx, cy], n) => {
    const x = Math.round(ox + k * (x0 + cx / d)), y = Math.round(oy + k * (y0 + cy / d)), x1 = Math.round(ox + k * (x0 + (cx + CELL) / d)), y1 = Math.round(oy + k * (y0 + (cy + CELL) / d));
    if (x1 > 0 && y1 > 0 && x < vw && y < vh) ctx.drawImage(foam.c, (n % foam.cols) * SPAN, lap * foam.step + Math.floor(n / foam.cols) * SPAN, CELL, CELL, x, y, x1 - x, y1 - y);
  });
  ctx.setTransform(m);
  const d = groundDensity(false), w = img.width / RAPID_FRAMES, h = img.height / RAPID_KINDS, t = Math.floor(time * RAPID_FPS);
  for (const r of groundFields(map).rapids) {
    const x = r.sx - w / d * 0.45, y = r.sy - h / d * 0.55, sx = ox + k * x, sy = oy + k * y;
    if (sx > vw || sy > vh || sx + k * w / d < 0 || sy + k * h / d < 0) continue;
    ctx.drawImage(img, ((t + r.beat) % RAPID_FRAMES) * w, r.kind * h, w, h, x, y, w / d, h / d);
  }
}
