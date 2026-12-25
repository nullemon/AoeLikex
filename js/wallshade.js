// The shadow of ramparts and gates. Their pictures stand side by side, so none carries a shadow of its own: it would fall across the next piece.
// Here the shadows of all of them are one shape on the ground, thrown the way every shadow in the pictures falls.
import { TILE_W, TILE_H } from './data.js';

const HW = TILE_W / 2, HH = TILE_H / 2, DX = 0.28, DY = -0.60; // how far a shadow reaches for each tile of height, along the two sides of the map
const HIGH = { 1: 1.15, 2: 1.3, 3: 1.35, 4: 1.5 }, THICK = { 1: 0.2, 2: 0.4, 3: 0.43, 4: 0.43 }, GATE = { 1: 2.0, 2: 2.4, 3: 2.2 }; // by age; the gate of the fourth age has its shadow in the picture

// one block x0..x1, y0..y1 of height h: its foot and all the ground behind it that lies in the dark, always wound the same way round, so that blocks may overlap
function block(ctx, x0, y0, x1, y1, h) {
  const a = DX * h, b = DY * h, to = (x, y, first) => ctx[first ? 'moveTo' : 'lineTo']((x - y) * HW, (x + y) * HH);
  to(x0, y1, true); to(x1, y1); to(x1 + a, y1 + b); to(x1 + a, y0 + b); to(x0 + a, y0 + b); to(x0, y0); ctx.closePath();
}

// ways(e): how the neighbours of a piece of wall stand (1 west, 2 east, 4 north, 8 south, added up); age(e): the style it is built in
export function wallShade(ctx, list, ways, age) {
  const all = list.filter((e) => e.kind === 'building' && !e.dead && (e.type === 'wall' || e.def.door));
  if (!all.length) return;
  ctx.save(); ctx.fillStyle = 'rgb(12,16,10)';
  for (const [more, alpha] of [[0.05, 0.18], [0, 0.3]]) { // a soft edge round the dark
    ctx.globalAlpha = alpha; ctx.beginPath();
    for (const e of all) {
      const y = age(e), grown = e.built ? 1 : 0.15 + 0.85 * (e.progress || 0);
      if (e.type === 'wall') {
        const m = ways(e), t = (THICK[y] || 0.4) + more, h = HIGH[y] * grown + more, x = e.x, z = e.y;
        if (m & 3 || !(m & 12)) block(ctx, m & 1 ? x - 0.5 : x - t, z - t, m & 2 ? x + 0.5 : x + t, z + t, h);
        if (m & 12) block(ctx, x - t, m & 4 ? z - 0.5 : z - t, x + t, m & 8 ? z + 0.5 : z + t, h);
      } else if (GATE[y]) {
        const h = GATE[y] * grown + more, w = e.w / 2 - 0.05, d = e.h / 2 - 0.05, t = 0.62;
        if (e.w > e.h) for (const s of [-1, 1]) block(ctx, e.x + s * (w - t) - t, e.y - d, e.x + s * (w - t) + t, e.y + d, h); else for (const s of [-1, 1]) block(ctx, e.x - d, e.y + s * (d - t) - t, e.x + d, e.y + s * (d - t) + t, h);
      }
    }
    ctx.fill('nonzero');
  }
  ctx.restore();
}
