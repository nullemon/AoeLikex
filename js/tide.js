// High water over the fords, for a battle that has tide(g): 0 the stones lie bare, 1 deep water runs over them. It creeps in from the deep on both sides.
// The surface is the same moving picture as in the river itself (js/water.js), so the ford looks like the rest of the creek once it is full.
import { TILE_W, TILE_H } from './data.js';
import { T_FORD, T_WATER } from './map.js';
import { drawSurface } from './water.js';

const HW = TILE_W / 2, HH = TILE_H / 2, ROOM = 1.7, BANK = 1.25; // how far the soft edge of a tile of water reaches, in tiles; how far a tile of land beside it keeps the water off
let found = { map: null, fords: [] }, blob = null, sheet = null; // blob: one tile of water with a soft edge; sheet: where one ford is put together

// The fords of this land: each a list of [map x, map y, order], order 0 beside deep water to 1 in the middle of the crossing.
function fordsOf(map) {
  if (found.map === map) return found.fords;
  const N = map.size, T = map.terrain, seen = new Uint8Array(N * N), fords = [];
  for (let s = 0; s < N * N; s++) {
    if (T[s] !== T_FORD || seen[s]) continue;
    const all = [s], deep = [], dry = new Set(); seen[s] = 1;
    for (let q = 0; q < all.length; q++) { const k = all[q]; for (const d of [1, -1, N, -N, N + 1, N - 1, -N + 1, -N - 1]) { if (T[k + d] === T_FORD && !seen[k + d]) { seen[k + d] = 1; all.push(k + d); } if (T[k + d] === T_WATER) deep.push(k + d); else if (T[k + d] !== T_FORD) dry.add(k + d); } }
    const tiles = all.map((k) => { const i = k % N, j = Math.floor(k / N); return [(i - j) * HW, (i + j + 1) * HH, deep.reduce((m, w) => Math.min(m, Math.hypot(w % N - i, Math.floor(w / N) - j)), 9)]; }), far = Math.max(1.01, ...tiles.map((t) => t[2]));
    for (const t of tiles) t[2] = (t[2] - 1) / (far - 1);
    const xs = tiles.map((t) => t[0]), ys = tiles.map((t) => t[1]), a = HW * ROOM, b = HH * ROOM;
    fords.push({ tiles, dry: [...dry].map((k) => [(k % N - Math.floor(k / N)) * HW, (k % N + Math.floor(k / N) + 1) * HH]), x: Math.min(...xs) - a, y: Math.min(...ys) - b, w: Math.max(...xs) - Math.min(...xs) + 2 * a, h: Math.max(...ys) - Math.min(...ys) + 2 * b });
  }
  found = { map, fords }; return fords;
}

// k, ox, oy: the view (map pixels to screen pixels), as for drawShore. img: the sheet of the surface.
export function drawTide(ctx, img, game, k, ox, oy) {
  const level = game.mission && game.mission.tide ? game.mission.tide(game) : 0; if (!(level > 0.01) || !img || !img.width) return;
  if (!blob) { blob = document.createElement('canvas'); blob.width = blob.height = 64; const c = blob.getContext('2d'), s = c.createRadialGradient(32, 32, 0, 32, 32, 32); s.addColorStop(0, '#000'); s.addColorStop(0.5, '#000'); s.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = s; c.fillRect(0, 0, 64, 64); sheet = document.createElement('canvas'); }
  const vw = ctx.canvas.width, vh = ctx.canvas.height, was = ctx.getTransform();
  for (const f of fordsOf(game.map)) {
    const x = Math.round(ox + k * f.x), y = Math.round(oy + k * f.y), w = Math.ceil(f.w * k), h = Math.ceil(f.h * k); if (x > vw || y > vh || x + w < 0 || y + h < 0) continue;
    if (!f.mask) f.mask = document.createElement('canvas');
    if (f.level !== level || f.k !== k) { // only while the water rises or falls
      f.level = level; f.k = k; f.mask.width = w; f.mask.height = h; const q = f.mask.getContext('2d'); q.setTransform(k, 0, 0, k, -k * f.x, -k * f.y);
      for (const [tx, ty, order] of f.tiles) { const a = Math.min(1, level * 1.7 - order * 0.7); if (a > 0) { q.globalAlpha = a; q.drawImage(blob, tx - HW * ROOM, ty - HH * ROOM, 2 * HW * ROOM, 2 * HH * ROOM); } }
      q.globalAlpha = 1; q.globalCompositeOperation = 'destination-out'; for (const [tx, ty] of f.dry) q.drawImage(blob, tx - HW * BANK, ty - HH * BANK, 2 * HW * BANK, 2 * HH * BANK); // the bank stays dry
    }
    if (sheet.width < w || sheet.height < h) { sheet.width = Math.max(sheet.width, w); sheet.height = Math.max(sheet.height, h); }
    const water = sheet.getContext('2d'); water.setTransform(1, 0, 0, 1, 0, 0); water.globalCompositeOperation = 'source-over'; water.clearRect(0, 0, w, h);
    water.save(); water.beginPath(); water.rect(0, 0, w, h); water.clip(); water.setTransform(k, 0, 0, k, -k * f.x, -k * f.y);
    drawSurface(water, img, game.map, game.time, f.x, f.x + f.w, f.y, f.y + f.h);
    water.setTransform(1, 0, 0, 1, 0, 0); water.fillStyle = 'rgba(19,58,57,0.22)'; water.fillRect(0, 0, w, h); // the deep, as in js/ground.js
    water.globalCompositeOperation = 'destination-in'; water.drawImage(f.mask, 0, 0); water.restore();
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(sheet, 0, 0, w, h, x, y, w, h); ctx.setTransform(was);
  }
}
