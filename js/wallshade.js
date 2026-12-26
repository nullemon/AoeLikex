// The shadow of ramparts and gates. Their pictures stand side by side, so none carries a shadow of its own: it would fall across the next piece.
// Here the shadows of all of them are one shape on the ground, thrown the way every shadow in the pictures falls.
import { TILE_W, TILE_H } from './data.js';
import { LEAN } from './sheets.js';

const HW = TILE_W / 2, HH = TILE_H / 2, DX = 0.28, DY = -0.60; // how far a shadow reaches for each tile of height, along the two sides of the map
const HIGH = { 1: 1.45, 2: 1.75, 3: 1.85, 4: 1.95, 5: 1.85, 7: 1.0, 8: 1.3, 9: 1.65, 10: 1.2 }, THICK = { 1: 0.2, 2: 0.4, 3: 0.43, 4: 0.43, 5: 0.43, 7: 0.3, 8: 0.05, 9: 0.08, 10: 0.5 }, GATE = { 1: 2.45, 2: 2.75, 3: 2.7, 9: 2.4, 10: 1.85 }; // by age; the gate of the fourth age has its shadow in the picture

// one block x0..x1, y0..y1 of height h: its foot and all the ground behind it that lies in the dark, always wound the same way round, so that blocks may overlap
function block(ctx, x0, y0, x1, y1, h) {
  const a = DX * h, b = DY * h, to = (x, y, first) => ctx[first ? 'moveTo' : 'lineTo']((x - y) * HW, (x + y) * HH);
  to(x0, y1, true); to(x1, y1); to(x1 + a, y1 + b); to(x1 + a, y0 + b); to(x0 + a, y0 + b); to(x0, y0); ctx.closePath();
}

// ways(e): how the neighbours of a piece of wall stand (1 west, 2 east, 4 north, 8 south, added up; 16 more: it ends there in open ground); age(e): the style it is built in
export function wallShade(ctx, list, ways, age) {
  const all = list.filter((e) => e.kind === 'building' && !e.dead && (e.type === 'wall' || e.def.door));
  if (!all.length) return;
  ctx.save(); ctx.fillStyle = 'rgb(12,16,10)';
  for (const [more, alpha] of [[0.13, 0.12], [0.08, 0.13], [0.04, 0.14], [0, 0.14]]) { // a soft edge round the dark
    ctx.globalAlpha = alpha; ctx.beginPath();
    for (const e of all) {
      const y = age(e), grown = e.built ? 1 : 0.15 + 0.85 * (e.progress || 0);
      if (e.type === 'wall') {
        const m = ways(e) & (y === 7 ? 15 : 31), t = (THICK[y] || 0.4) + more, h = HIGH[y] * grown + more, x = e.x, z = e.y;
        if (m & 16) { // it runs out in steps
          for (const [to, k] of [[-0.12, 1], [0.12, 0.62], [t, 0.28]]) if (m & 3) block(ctx, m & 1 ? x - 0.5 : x - to, z - t, m & 1 ? x + to : x + 0.5, z + t, h * k); else block(ctx, x - t, m & 4 ? z - 0.5 : z - to, x + t, m & 4 ? z + to : z + 0.5, h * k);
          continue;
        }
        if (m & 3 || !(m & 12)) block(ctx, m & 1 ? x - 0.5 : x - t, z - t, m & 2 ? x + 0.5 : x + t, z + t, h);
        if (m & 12) block(ctx, x - t, m & 4 ? z - 0.5 : z - t, x + t, m & 8 ? z + 0.5 : z + t, h);
      } else if (GATE[y] && e.built) { // (the pictures of its building site have their own)
        // roofed from end to end, so its shadow is one with that of the walls beside it
        const w = e.w / 2, d = e.h / 2, t = 0.45 + more;
        if (e.w > e.h) block(ctx, e.x - w, e.y - t, e.x + w, e.y + t, GATE[y] * grown + more); else block(ctx, e.x - t, e.y - d, e.x + t, e.y + d, GATE[y] * grown + more);
      }
    }
    ctx.fill('nonzero');
  }
  ctx.restore();
}

// A building carries its shadow in its picture. Beside a rampart that shadow would be painted over the face of the wall,
// so there the picture is taken apart: the shadow goes on the ground with those of the walls, and the building is drawn without it.
const REST = LEAN ? 20000 : 45000; // milliseconds
export class Apart {
  constructor() { this.cut = new WeakMap(); this.last = new Map(); this.near = new WeakMap(); this.kept = new Set(); this.swept = 0; }
  beside(game, e, now) {
    const was = this.near.get(e); if (was && now - was.t < 1.5) return was.on;
    const m = game.map; let on = false;
    for (let j = e.ty - 3; j < e.ty + e.size && !on; j++) for (let i = e.tx; i < e.tx + e.size + 2; i++) {
      if (!m.inside(i, j) || (j >= e.ty && i < e.tx + e.size)) continue;
      const o = game.byId.get(m.occ[m.idx(i, j)]); if (o && o.kind === 'building' && (o.def.line || o.def.door)) { on = true; break; }
    }
    this.near.set(e, { t: now, on }); return on;
  }
  // Two copies as large as the picture itself (cut closer, their edges would be smoothed differently), let go when nobody has drawn them for a while.
  parts(f) {
    let all = this.cut.get(f.img); if (!all) this.cut.set(f.img, (all = new Map()));
    const key = f.sx + ',' + f.sy; let q = all.get(key); if (q) { q.used = performance.now(); return q; }
    const make = (keep) => { const c = document.createElement('canvas'); c.width = f.sw; c.height = f.sh; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh); const d = x.getImageData(0, 0, f.sw, f.sh); for (let i = 3; i < d.data.length; i += 4) if ((d.data[i] < 200) === keep) d.data[i] = 0; x.putImageData(d, 0, 0); return { ...f, img: c, sx: 0, sy: 0 }; };
    q = { solid: make(true), shade: make(false), used: performance.now(), drop: () => all.delete(key) }; all.set(key, q); this.kept.add(q); return q;
  }
  // the building without its shadow, which follows on the ground from the next frame on
  solid(game, e, f, now) {
    if (!f || !f.img || !f.pixel || !this.beside(game, e, now)) { this.last.delete(e); return f; }
    this.last.set(e, f); return this.parts(f).solid;
  }
  ground(R, ctx, list) {
    const t = performance.now(); if (t - this.swept > 5000) { this.swept = t; for (const q of this.kept) if (t - q.used > REST) { q.drop(); this.kept.delete(q); } }
    const seen = new Set(list); for (const e of this.last.keys()) if (e.dead) this.last.delete(e); else if (seen.has(e)) R.blit(ctx, this.parts(this.last.get(e)).shade, e.sx, e.sy);
  }
}
