// Everything that moves on the river: the rippling surface under the painted land, the foam that laps at the shore and
// the current breaking on the stones in the fords. All of it is made beforehand; a frame only copies pictures.
// The sheets come from tools/blender/river.py, which must agree on the numbers here.
import { TILE_W, TILE_H } from './data.js';
import { T_WATER } from './map.js';
import { groundFields } from './ground.js';

const HW = TILE_W / 2, HH = TILE_H / 2;
const FRAMES = 12, FPS = 8, CURRENT = 15; // pictures of the surface; map pixels a second
const RAPID_FRAMES = 8, RAPID_FPS = 9;
const LAPS = 9, LAP_FPS = 4.5, CELL = 48, SPAN = CELL + 2; // pictures of the lapping foam, and the size of the pieces it is kept in (with a clear gap between them in the sheet)
export const RAPID_KINDS = 4;

let river = { map: null }, skins = null;

// Where the river runs: for every column of the land the middle of the stream, its upper and its lower side, in map pixels.
// The waves are laid along this line, so that they follow each bend.
const COL = 8;
export function course(map) {
  if (river.map === map) return river;
  const N = map.size, C = 2 * N + 1, sum = new Float32Array(C), n = new Uint16Array(C), lo = new Float32Array(C).fill(Infinity), hi = new Float32Array(C).fill(-Infinity);
  for (let k = 0; k < N * N; k++) if (map.terrain[k] >= T_WATER) { const i = k % N, j = Math.floor(k / N), c = i - j + N, s = i + j + 1; sum[c] += s; n[c]++; lo[c] = Math.min(lo[c], s); hi[c] = Math.max(hi[c], s); }
  const at = (c) => { let t = 0, m = 0; for (let q = -5; q <= 5; q++) if (n[c + q]) { t += sum[c + q] / n[c + q] * (6 - Math.abs(q)); m += 6 - Math.abs(q); } return m ? t / m : NaN; };
  const mid = Float32Array.from({ length: C }, (_, c) => at(c) * HH), top = lo.map((_, c) => Math.min(lo[c], lo[c - 1] ?? Infinity, lo[c + 1] ?? Infinity) * HH - 2.5 * HH), bottom = hi.map((_, c) => Math.max(hi[c], hi[c - 1] ?? -Infinity, hi[c + 1] ?? -Infinity) * HH + 2.5 * HH);
  river = { map, N, mid, top, bottom };
  return river;
}

// The surface slides with the current and its waves change shape as it goes.
export function drawSurface(ctx, img, map, time, left, right, top, bottom) {
  const d = img.width / 512, { N, mid, top: up, bottom: low } = course(map);
  skins = skins || Array.from({ length: FRAMES }, (_, f) => {
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height / FRAMES;
    c.getContext('2d').drawImage(img, 0, -f * c.height);
    return ctx.createPattern(c, 'repeat');
  });
  const slide = Math.round(time * CURRENT * d) % img.width;
  ctx.save(); ctx.scale(1 / d, 1 / d); ctx.fillStyle = skins[Math.floor(time * FPS) % FRAMES];
  let x0 = 0, was = NaN, y0 = 0, y1 = 0, dx = 0, dy = 0;
  const lay = (x) => { // one upright strip, as long as the stream keeps its height
    if (was === was) { const a = Math.max(y0, top) * d, b = Math.min(y1, bottom) * d; if (b > a) { ctx.translate(slide - dx, was - dy); dx = slide; dy = was; ctx.fillRect(x0 * d - slide, a - was, (x - x0) * d + 3, b - a); } }
  };
  const end = Math.ceil(right / COL) * COL;
  for (let x = Math.floor(left / COL) * COL; x < end; x += COL) {
    const c = (x + COL / 2) / HW + N, i = Math.max(0, Math.min(2 * N - 1, Math.floor(c))), u = c - i, m = mid[i] + (mid[i + 1] - mid[i]) * u, y = m === m ? Math.round(m * d) : NaN;
    if (y !== was) { lay(x); x0 = x; was = y; y0 = Infinity; y1 = -Infinity; }
    y0 = Math.min(y0, up[i], up[i + 1]); y1 = Math.max(y1, low[i], low[i + 1]);
  }
  lay(end);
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
      if (a > 0.08) px[o + f * rows * SPAN * c.width] = ((a > 0.62 ? 150 : a > 0.34 ? 100 : 56) << 24) | (a > 0.5 ? 0xc6d8d6 : 0xa2b8b6);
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
  const w = img.width / RAPID_FRAMES, d = w / 108, h = img.height / RAPID_KINDS, t = Math.floor(time * RAPID_FPS);
  for (const r of groundFields(map).rapids) {
    const x = r.sx - w / d * 0.45, y = r.sy - h / d * 0.55, sx = ox + k * x, sy = oy + k * y;
    if (sx > vw || sy > vh || sx + k * w / d < 0 || sy + k * h / d < 0) continue;
    ctx.drawImage(img, ((t + r.beat) % RAPID_FRAMES) * w, r.kind * h, w, h, x, y, w / d, h / d);
  }
}
