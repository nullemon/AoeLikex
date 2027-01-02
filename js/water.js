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
const RAPID_TALL = 64 / 108, TURNS = [0, 45, 90, -45, -90]; // the sheet: four groups of stones with the stream to the right, then two each with it turned (degrees on the ground, down the screen first)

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

// Rivers of real country (map.rivers, js/lands.js) wind in every direction. Each is a chain of short pieces along its line; the picture of the
// waves is turned on the ground, not on the screen, to lie along each of them. p, q: on the ground, seen from straight above, in map pixels.
const FADE = 12, REACH = 56, SIDE = TILE_W / Math.SQRT2;
let bent = { map: null };
export function rivers(map) {
  if (!map.rivers) return null;
  if (bent.map === map) return bent;
  const N = map.size, pieces = [], free = [], bends = [], lines = map.rivers.filter((r) => !r.dry && r.line.length > 1).sort((a, b) => a.width - b.width); // a brook goes under the river it joins
  for (const r of lines) {
    let L = r.line.map(([x, y]) => [(x - y) * HW, (x + y + 2 * (map.off || 0)) * HH * 2]);
    const mid = ([a, b], [c, d], t) => [a + (c - a) * t, b + (d - b) * t];
    for (let t = 0; t < 3; t++) L = [L[0], ...L.slice(1).flatMap((n, k) => [mid(L[k], n, 0.25), mid(L[k], n, 0.75)]), L[L.length - 1]]; // corners cut round
    const P = [L[0]]; let left = REACH;
    for (let k = 1; k < L.length; k++) {
      let from = L[k - 1], d = Math.hypot(L[k][0] - from[0], L[k][1] - from[1]);
      while (d >= left) { from = mid(from, L[k], left / d); d -= left; left = REACH; P.push(from); }
      left -= d;
    }
    const last = P[P.length - 1], end = P[P.length - 2] || L[0]; P.push([2 * last[0] - end[0], 2 * last[1] - end[1]]);
    const dir = P.map((_, k) => { const a = P[Math.max(0, k - 1)], b = P[Math.min(P.length - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; });
    const half = (r.width / 2 + 2.4) * SIDE, up = P[P.length - 1][0] < P[0][0] ? -1 : 1; let along = 0; // up: the light on the waves stays on the far side
    for (let k = 1; k < P.length; k++) {
      const [a, b] = P[k - 1], [c, d] = P[k], l = Math.hypot(c - a, d - b); if (l < 1) continue;
      const x = (c - a) / l, y = (d - b) / l, [e, f] = dir[k - 1], [g, h] = dir[k];
      const corners = [[a - f * half, b + e * half], [a + f * half, b - e * half], [c + x * 3 + h * half, d + y * 3 - g * half], [c + x * 3 - h * half, d + y * 3 + g * half]].map(([m, n]) => [m, n / 2]);
      const xs = corners.map((q) => q[0]), ys = corners.map((q) => q[1]);
      pieces.push({ corners, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys), lay: [x, y / 2, -2 * y * up, x * up, a - along * x, (b - along * y) / 2], a, b, x, y, l, half, first: k === 1, last: k === P.length - 1 }); // at both ends plain water goes on under the last piece, or a dark gap stays
      if (Math.acos(Math.max(-1, Math.min(1, e * g + f * h))) * half > l * 0.7) bends.push([(a + c) / 2, (b + d) / 4]); // so sharp a bend that the pieces leave a gap on one side
      if (k === 1 || k === P.length - 1) { // the waves of the river melt into the plain water beyond its two ends: twelve pieces, each longer and fainter than the one before
        const o = pieces[pieces.length - 1], at = (u, w) => [a + x * u - y * w, (b + y * u + x * w) / 2], back = k === 1, from = back ? 40 : l - 40; o.fade = [];
        for (let n = 1; n <= FADE; n++) { const to = back ? 30 - n * 12 : l - 30 + n * 12; o.fade.push([at(from, half), at(from, -half), at(to, -half), at(to, half)]); }
        const keep = back ? 32 : l - 32; o.corners = back ? [at(keep, half), at(keep, -half), corners[2], corners[3]] : [corners[0], corners[1], at(keep, -half), at(keep, half)];
        const all = [...o.corners, ...o.fade[FADE - 1]], u = all.map((q) => q[0]), v = all.map((q) => q[1]); o.x0 = Math.min(...u); o.x1 = Math.max(...u); o.y0 = Math.min(...v); o.y1 = Math.max(...v);
      }
      along += l;
    }
  }
  const under = new Set(), T = map.terrain, bank = (k) => { const i = k % N, j = (k - i) / N; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) if (i + a >= 0 && j + b >= 0 && i + a < N && j + b < N && T[k + b * N + a] >= T_WATER) return true; return false; };
  for (let k = 0; k < N * N; k++) if (T[k] >= T_WATER || bank(k)) { // ponds and side arms that no line runs through; the bank as well, for the painted edge of the water swings out over it (without it square corners stayed dark)
    const i = k % N, j = Math.floor(k / N), p = (i - j) * HW, q = (i + j + 1) * HH * 2;
    if (!pieces.some((o) => { const u = (p - o.a) * o.x + (q - o.b) * o.y; return u > (o.first ? 72 : -20) && u < o.l + (o.last ? -72 : 20) && Math.abs((q - o.b) * o.x - (p - o.a) * o.y) < o.half - SIDE * 0.8; })) free.push([p, q / 2]);
  }
  for (const [x, y] of bends) for (let b = -5; b <= 5; b++) for (let a = -5; a <= 5; a++) if ((a + b) % 2 === 0) { const X = x + a * HW, Y = y + b * HH, i = Math.floor((Y / HH + X / HW) / 2), j = Math.floor((Y / HH - X / HW) / 2), k = j * N + i; if (i >= 0 && j >= 0 && i < N && j < N && T[k] >= T_WATER && !under.has(k)) { under.add(k); free.push([(i - j) * HW, (i + j + 1) * HH]); } } // plain water lies under it
  bent = { map, pieces, free };
  return bent;
}
// The direction of the stream at a place on the map (map pixels), as a unit vector on the ground.
export function stream(map, sx, sy) {
  const R = rivers(map); let best = Infinity, way = [1, 0];
  if (R) for (const o of R.pieces) { const d = Math.hypot(o.a + o.x * o.l / 2 - sx, o.b + o.y * o.l / 2 - sy * 2); if (d < best) { best = d; way = [o.x, o.y]; } }
  return way;
}

// Standing water: ponds and small lakes that no river runs through. It lies still, without waves at its edge (the owner, 27 December). 1 for each of its tiles.
const LAKE = 700; // tiles; what is larger is a sea or a great river
let calm = { map: null };
export function still(map) {
  if (calm.map === map) return calm;
  const N = map.size, T = map.terrain, on = new Uint8Array(N * N), seen = new Uint8Array(N * N), R = rivers(map), run = new Uint8Array(N * N), tiles = [];
  for (const o of R ? R.pieces : []) for (let u = 0; u <= o.l; u += 8) { const p = (o.a + o.x * u) / HW, q = (o.b + o.y * u) / TILE_H, i = Math.floor((q + p) / 2), j = Math.floor((q - p) / 2); if (i >= 0 && j >= 0 && i < N && j < N) run[j * N + i] = 1; }
  let most = 0; const all = [];
  for (let k = 0; k < N * N; k++) if (T[k] >= T_WATER && !seen[k]) {
    const list = [k]; let flows = false; seen[k] = 1;
    for (let n = 0; n < list.length; n++) { const q = list[n], i = q % N, j = (q - i) / N; if (run[q]) flows = true; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const x = i + a, y = j + b, m = y * N + x; if (x < 0 || y < 0 || x >= N || y >= N) continue; if (map.out[m]) flows = true; else if (T[m] >= T_WATER && !seen[m]) { seen[m] = 1; list.push(m); } } }
    most = Math.max(most, list.length); all.push([list, flows]);
  }
  for (const [list, flows] of all) if (!flows && list.length < LAKE && (R || list.length < most)) for (const k of list) { const i = k % N, j = (k - i) / N; on[k] = 1; tiles.push([(i - j) * HW, (i + j + 1) * HH]); }
  return (calm = { map, on, tiles });
}

// The surface slides with the current and its waves change shape as it goes.
export function drawSurface(ctx, img, map, time, left, right, top, bottom) {
  const d = img.width / 512, real = rivers(map), pond = still(map).tiles.filter(([x, y]) => x + HW > left && x - HW < right && y + HH > top && y - HH < bottom);
  const lakes = () => { if (!pond.length) return; ctx.save(); ctx.scale(1 / d, 1 / d); ctx.fillStyle = skins[0]; ctx.beginPath(); for (const [x, y] of pond) ctx.rect((x - HW - 2) * d, (y - HH - 2) * d, (TILE_W + 4) * d, (TILE_H + 4) * d); ctx.fill(); ctx.restore(); };
  skins = skins || Array.from({ length: FRAMES }, (_, f) => {
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height / FRAMES;
    c.getContext('2d').drawImage(img, 0, -f * c.height);
    return ctx.createPattern(c, 'repeat');
  });
  const slide = Math.round(time * CURRENT * d) % img.width;
  ctx.save(); ctx.fillStyle = skins[Math.floor(time * FPS) % FRAMES];
  if (real) {
    const seen = real.free.filter(([x, y]) => x + HW > left && x - HW < right && y + HH > top && y - HH < bottom);
    if (seen.length) { ctx.save(); ctx.scale(1 / d, 1 / d); ctx.beginPath(); for (const [x, y] of seen) ctx.rect((x - HW - 2) * d, (y - HH - 2) * d, (TILE_W + 4) * d, (TILE_H + 4) * d); ctx.fill(); ctx.restore(); }
    for (const o of real.pieces) {
      if (o.x1 < left || o.x0 > right || o.y1 < top || o.y0 > bottom) continue;
const lay = (corners, alpha) => { ctx.save(); ctx.globalAlpha = alpha; ctx.beginPath(); corners.forEach(([x, y], n) => (n ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath();
        ctx.transform(...o.lay); ctx.scale(1 / d, 1 / d); ctx.translate(slide, 0); ctx.fill(); ctx.restore(); };
      if (o.fade) o.fade.forEach((q, n) => lay(q, 1 / (n + 2))); lay(o.corners, 1);
    }
    ctx.restore(); lakes(); return;
  }
  const { N, mid, top: up, bottom: low } = course(map); ctx.scale(1 / d, 1 / d);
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
  ctx.restore(); lakes();
}

// Foam for one painted piece of land. near: [pixel, how far out (0 at the shore, 1 at the edge of the foam), beat, grain] for
// every pixel close to the shore. Small waves run in, each stretch of shore at its own time. Only the cells that hold foam are kept.
// Its pictures (a megabyte for each piece, and the whole river is painted in time) are made when it comes into view and let go when nobody has seen it for LINGER seconds; kept is only where it lies.
export function makeFoam(near, pw, ph) {
  if (!near.length) return null;
  const bw = Math.ceil(pw / CELL), at = new Int16Array(bw * Math.ceil(ph / CELL)).fill(-1), cells = [];
  for (let n = 0; n < near.length; n += 4) {
    const p = near[n], b = Math.floor(Math.floor(p / pw) / CELL) * bw + Math.floor((p % pw) / CELL);
    if (at[b] < 0) { at[b] = cells.length; cells.push([(b % bw) * CELL, Math.floor(b / bw) * CELL]); }
  }
  const cols = Math.min(cells.length, 40), rows = Math.ceil(cells.length / cols);
  return { c: null, near: Float32Array.from(near), at, bw, pw, rows, cells, cols, step: rows * SPAN };
}
const LINGER = 20, filled = new Set(); let swept = 0;
function fillFoam(foam) {
  const { near, at, bw, pw, rows, cols } = foam, c = document.createElement('canvas');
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
  ctx.putImageData(id, 0, 0); foam.c = c; filled.add(foam);
}

// k, ox, oy: the view (map pixels to screen pixels). shores: [foam, map x, map y, density] of the pieces on screen.
// Cells are placed on whole screen pixels, or the joints between them would show.
export function drawShore(ctx, img, map, time, k, ox, oy, shores) {
  const vw = ctx.canvas.width, vh = ctx.canvas.height, lap = Math.floor(time * LAP_FPS) % LAPS, m = ctx.getTransform(), blend = ctx.imageSmoothingQuality;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.imageSmoothingQuality = 'low'; // the finer way of shrinking cost half of every second at the rivers on a laptop's own graphics (station/v85_speed.md), and nobody sees it in foam
  const lies = still(map), N = map.size, quiet = (mx, my) => { const i = Math.floor((my / HH + mx / HW) / 2), j = Math.floor((my / HH - mx / HW) / 2); for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) if (i + a >= 0 && j + b >= 0 && i + a < N && j + b < N && lies.on[(j + b) * N + i + a]) return true; return false; };
  const now = performance.now() / 1000; let more = 2; // so many are made in one picture of the game, so that a jump to another river does not halt it
  if (now - swept > 3) { swept = now; for (const f of filled) if (now - f.used > LINGER) { f.c = null; filled.delete(f); } }
  for (const [foam] of shores) { foam.used = now; if (!foam.c && more-- > 0) fillFoam(foam); }
  for (const [foam, x0, y0, d] of shores) if (foam.c) foam.cells.forEach(([cx, cy], n) => {
    if (lies.tiles.length) { if (foam.calm !== lies) { foam.calm = lies; foam.hush = foam.cells.map(([a, b]) => quiet(x0 + (a + CELL / 2) / d, y0 + (b + CELL / 2) / d)); } if (foam.hush[n]) return; }
    const x = Math.round(ox + k * (x0 + cx / d)), y = Math.round(oy + k * (y0 + cy / d)), x1 = Math.round(ox + k * (x0 + (cx + CELL) / d)), y1 = Math.round(oy + k * (y0 + (cy + CELL) / d));
    if (x1 > 0 && y1 > 0 && x < vw && y < vh) ctx.drawImage(foam.c, (n % foam.cols) * SPAN, lap * foam.step + Math.floor(n / foam.cols) * SPAN, CELL, CELL, x, y, x1 - x, y1 - y);
  });
  ctx.setTransform(m); ctx.imageSmoothingQuality = blend;
  const w = img.width / RAPID_FRAMES, d = w / 108, h = Math.round(w * RAPID_TALL), t = Math.floor(time * RAPID_FPS);
  for (const r of groundFields(map).rapids) {
    if (!r.way) { const [a, b] = stream(map, r.sx, r.sy), tilt = Math.atan2(b, Math.abs(a)) * 180 / Math.PI, n = TURNS.reduce((q, v, m) => (Math.abs(v - tilt) < Math.abs(TURNS[q] - tilt) ? m : q), 0); r.way = a < 0 ? -1 : 1; r.row = n && img.height > h * 4.5 ? 2 + n * 2 + r.kind % 2 : r.kind; }
    const x = r.sx - w / d * (r.way > 0 ? 0.45 : 0.55), y = r.sy - h / d * 0.55, sx = ox + k * x, sy = oy + k * y;
    if (sx > vw || sy > vh || sx + k * w / d < 0 || sy + k * h / d < 0) continue;
    const f = ((t + r.beat) % RAPID_FRAMES) * w;
    if (r.way > 0) ctx.drawImage(img, f, r.row * h, w, h, x, y, w / d, h / d);
    else { ctx.save(); ctx.translate(x + w / d, y); ctx.scale(-1, 1); ctx.drawImage(img, f, r.row * h, w, h, 0, 0, w / d, h / d); ctx.restore(); }
  }
}
