// How a bridge is drawn. The rules: js/bridges.js. The pictures it asks for, `bridges` in the manifest: docs/buildings/bridge.md.
// Two layers. The lower one (piers, arches, planks, the far railing) lies over the water and over every boat that is under the bridge, and beneath whoever crosses it. The upper one is the near
// railing alone: it goes into the row of all that stands on the land, one strip for each tile, so that it hides the feet of those who walk behind it and nobody else.
// As long as there are no pictures (?standins, or a map with bridges on a computer that has none) the planks are laid from the ground of the game itself.
import { TILE_W, TILE_H } from './data.js';
import { middle, lift, covers, LIFT, RAMP, WIDE } from './bridges.js';
import { freshImage } from './fresh.js';

const HW = TILE_W / 2, HH = TILE_H / 2, RAIL = 7, BASE = 'assets/sprites/'; // RAIL: map pixels from the planks to the top of the stand-in railing
const pictures = new Map(), at = (x, y) => [(x - y) * HW, (x + y) * HH];
const image = (file) => { let q = pictures.get(file); if (!q) { pictures.set(file, q = { img: null }); freshImage(file).then((img) => { q.img = img; }).catch(() => { pictures.delete(file); }); } return q.img; };
const cut = (sprites, name) => { const m = (sprites.man.bridges || {})[name], img = m && image(BASE + m.file); return img ? { img, pixel: m.pixel, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay } : null; };
// The pieces of a bridge, the farthest first: [name, x, y] with the upper corner of each.
export function pieces([kind, x, y, dir, long]) { return Array.from({ length: long / 2 }, (_, n) => [`${kind}_${dir}_${n ? n === long / 2 - 1 ? 'near' : 'mid' : 'far'}`, dir === 'x' ? x + 2 * n : x, dir === 'x' ? y : y + 2 * n]); }
const footOf = (dir) => (dir === 'x' ? [1, WIDE / 2] : [WIDE / 2, 1]); // from the corner of a piece to its middle, on which it is anchored
const onScreen = (b, [left, right, top, bottom]) => { const m = middle(b), [sx, sy] = at(m.x, m.y), r = (b[4] + WIDE) * HW / 2 + 20; return sx > left - r && sx < right + r && sy > top - r && sy < bottom + r; };

// Whoever stands on a bridge is drawn as high as its planks (raise). The strips of the near railings go into the list; true when there are any.
export function raise(map, list) {
  if (!map.deck) return;
  for (const e of list) if (e.kind === 'unit' && !e.def.boat) { e.sy -= lift(map, (e.z / HH + e.sx / HW) / 2, (e.z / HH - e.sx / HW) / 2); }
}
export function rails(map, list, box) {
  let any = false; if (map.deck) for (const b of map.bridges) if (onScreen(b, box)) for (let n = 0; n < b[4]; n++) { any = true; const x = b[3] === 'x' ? b[1] + n : b[1] + WIDE, y = b[3] === 'x' ? b[2] + WIDE : b[2] + n, [sx] = at(x, y); list.push({ kind: 'rail', b, n, sx, z: (x + y + 1) * HH - 0.1 }); }
  return any;
}
// Does a boat lie under it, or so close behind it that the bridge hides part of it? Then it is drawn first.
const lies = (b, u) => { const a = u.dir * Math.PI / 4, l = u.def.long / 2; return [-1, -0.5, 0, 0.5, 1].some((q) => { const x = Math.floor(u.x + Math.cos(a) * l * q), y = Math.floor(u.y + Math.sin(a) * l * q); return covers(b, x, y) || covers(b, x + 1, y + 1); }); };
export function decks(R, ctx, map, list, box, hull) {
  if (!map.deck) return; const boats = list.filter((e) => e.kind === 'unit' && e.def.boat); for (const e of boats) e.beneath = false;
  for (const b of map.bridges) if (onScreen(b, box)) {
    for (const e of boats) if (!e.beneath && lies(b, e)) { e.beneath = true; hull(e); }
    const [a, c] = footOf(b[3]); for (const [name, x, y] of pieces(b)) { const f = cut(R.sprites, name); if (f) { const [sx, sy] = at(x + a, y + c); R.blit(ctx, f, sx, sy); } else if (!(R.sprites.man.bridges || {})[name]) plain(ctx, b, x, y); }
  }
}
export function rail(R, ctx, { b, n }) {
  const [name, x, y] = pieces(b)[n >> 1], f = cut(R.sprites, name + '_front'), [a, c] = footOf(b[3]);
  if (!f) { if (!(R.sprites.man.bridges || {})[name]) bar(ctx, b, n); return; }
  const [sx, sy] = at(x + a, y + c), odd = n & 1, along = b[3] === 'x', p = f.pixel; // the railing leans to the right (x) or to the left (y): the strips are cut upright, as those of a gate
  const mid = (along ? -WIDE : WIDE) * HW / 2, cutAt = Math.max(0, Math.min(f.sw, Math.round(f.ax + mid * p))), first = along ? !odd : !!odd, x0 = first ? 0 : cutAt, x1 = first ? cutAt : f.sw; // where its second tile begins
  if (x1 > x0) R.blit(ctx, { ...f, sx: x0, sw: x1 - x0, ax: f.ax - x0 }, sx, sy);
}

// ---- without pictures: planks and railings cut out of the ground of the game (assets/ground)
const cloth = (ctx, kind) => { const img = image(`assets/ground/${kind === 'stone' ? 'paving' : 'fallow'}.png`); if (!img) return null; const p = ctx.createPattern(img, 'repeat'); if (p) p.setTransform(new DOMMatrix().scale(0.5)); return p; };
const high = (b, x, y) => { const l = b[3] === 'x' ? x - b[1] : y - b[2]; return LIFT[b[0]] * Math.max(0, Math.min(1, l / RAMP, (b[4] - l) / RAMP)); };
const shape = (ctx, list) => { ctx.beginPath(); list.forEach(([x, y, h], n) => { const [sx, sy] = at(x, y); ctx[n ? 'lineTo' : 'moveTo'](sx, sy - h); }); ctx.closePath(); };
const paint = (ctx, b, list, dark) => { const p = cloth(ctx, b[0]); if (!p) return; ctx.save(); shape(ctx, list); ctx.fillStyle = p; ctx.fill(); if (dark) { ctx.globalAlpha = dark; ctx.fillStyle = '#1a120a'; ctx.fill(); } ctx.restore(); };
function plain(ctx, b, x, y) {
  const x1 = b[3] === 'x' ? x + 2 : x + WIDE, y1 = b[3] === 'x' ? y + WIDE : y + 2, h = (p, q) => high(b, p, q);
  const side = b[3] === 'x' ? [[x, y1], [x1, y1]] : [[x1, y], [x1, y1]]; paint(ctx, b, [...side.map(([p, q]) => [p, q, h(p, q)]), ...side.reverse().map(([p, q]) => [p, q, 0])], 0.65);
  paint(ctx, b, [[x, y], [x1, y], [x1, y1], [x, y1]].map(([p, q]) => [p, q, h(p, q)]), 0);
  const back = b[3] === 'x' ? [[x, y], [x1, y]] : [[x, y], [x, y1]]; paint(ctx, b, [...back.map(([p, q]) => [p, q, h(p, q) + RAIL]), ...back.reverse().map(([p, q]) => [p, q, h(p, q)])], 0.5);
}
function bar(ctx, b, n) {
  const l = b[3] === 'x' ? [[b[1] + n, b[2] + WIDE], [b[1] + n + 1, b[2] + WIDE]] : [[b[1] + WIDE, b[2] + n], [b[1] + WIDE, b[2] + n + 1]];
  paint(ctx, b, [...l.map(([p, q]) => [p, q, high(b, p, q) + RAIL]), ...l.reverse().map(([p, q]) => [p, q, high(b, p, q)])], 0.45);
}
