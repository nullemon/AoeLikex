// WHERE NEW SOLDIERS GATHER. Nobody has set a flag: the men of a house go to open ground beside it as the player looks at it, a little farther off. Never before its picture or its door,
// so that a click meant for the house finds the house; never in a gate or right before one, on a field, or on the way of the carts. A gathering point of the player's own counts always (js/game.js, spawn).
//   groundOf(game, house, full){ x, y, i, j, r, t, not }: the middle of the ground, r steps free to each side, kept for a minute in LATELY, not in a saved game; null: there is none
//   before(house, x, y)        would a man on x, y stand before the house: on its picture or on the ground before its door?
//   rows(yard)                 the places in the rows on that ground, the front row first, as Game.placeInRow fills them
// Seen by the player x - y goes to the right and x + y comes nearer; a house of n tiles is 2n wide and 2n deep in these steps.
const REACH = 22, WIDE = 1.4, DOOR = 7, ROOF = 7, Q = Math.SQRT1_2; // how far he looks for ground; how much a man and the eaves stand out; the ground before the door; how high the picture rises over its place
const size = (b) => Math.max(b.w || b.size, b.h || b.size);
export const before = (b, x, y, door = DOOR) => { const s = size(b), side = Math.abs(x - y - (b.x - b.y)), deep = x + y - (b.x + b.y); return side < s + WIDE && deep > -s - ROOF && deep < s + door; };
const step = (n) => (n % 2 ? 1 : -1) * Math.ceil(n / 2); // 0, 1, -1, 2, -2 ...
export function* rows(y, x0 = y.x, y0 = y.y, wide = y.r * 3 + 1, deep = 13) { for (let r = 0; r < deep; r++) for (let n = 0; n < wide; n++) { const c = step(n) * 0.74, d = y.r * 0.7 - r * 0.86; yield [x0 + c * Q + d * Q, y0 - c * Q + d * Q, r + n]; } }

// The tiles that stay free: before a gate and behind it, and where carts go: the ways of those who are on the road now, and from every market to where its caravans go.
function kept(g, owner, x, y) {
  const M = g.map, out = new Set(), mark = (a, b, r) => { for (let j = Math.floor(b) - r; j <= Math.floor(b) + r; j++) for (let i = Math.floor(a) - r; i <= Math.floor(a) + r; i++) if (M.inside(i, j)) out.add(M.idx(i, j)); };
  const near = (p) => Math.abs(p.x - x) < REACH + 5 && Math.abs(p.y - y) < REACH + 5, along = (list) => { for (let k = 1; k < list.length; k++) { const p = list[k - 1], q = list[k], n = Math.ceil(Math.hypot(q.x - p.x, q.y - p.y)); for (let s = 0; s <= n; s++) { const at = { x: p.x + ((q.x - p.x) * s) / (n || 1), y: p.y + ((q.y - p.y) * s) / (n || 1) }; if (near(at)) mark(at.x, at.y, 1); } } };
  const marts = [];
  for (const e of g.active) {
    if (e.dead || e.fled) continue;
    if (e.kind === 'building') { if (e.def.door && near(e)) mark(e.x, e.y, 3); if (e.owner === owner && e.def.trades && e.built) marts.push(e); }
    else if (e.kind === 'unit' && e.owner === owner && e.def.sight === 'cart') { if (e.path) along([e, ...e.path.slice(e.pathI || 0)]); if (near(e)) mark(e.x, e.y, 1); }
  }
  if (!g.mission) for (const m of marts) for (const b of g.active) if (b !== m && b.kind === 'building' && b.built && !b.dead && (b.def.inn || (b.def.trades && b.owner === owner)) && (near(m) || near(b)) && (b.owner === owner || b.seen)) { // the same way a caravan would take, from the front corner
    const p = { x: m.x + m.size / 2 + 0.5, y: m.y + m.size / 2 + 0.5 }, w = M.findPath(p.x, p.y, g.rect(b), owner); if (w) along([p, ...w]);
  }
  return out;
}
// How many steps it is to every tile round the house for one who comes out of it, without going through a gate.
function steps(g, b) {
  const M = g.map, x0 = Math.floor(b.x) - REACH, y0 = Math.floor(b.y) - REACH, W = 2 * REACH + 1, far = new Float32Array(W * W).fill(-1), side = g.homeSide(b), row = [];
  const put = (i, j, d) => { const a = i - x0, c = j - y0; if (a < 0 || c < 0 || a >= W || c >= W || far[c * W + a] >= 0 || !M.passable(i, j, b.owner) || g.gateAt(i, j)) return; far[c * W + a] = d; row.push([i, j]); };
  for (let j = b.ty - 1; j <= b.ty + b.size; j++) for (let i = b.tx - 1; i <= b.tx + b.size; i++) if (!side || side.has(M.idx(i, j))) put(i, j, 0);
  if (!row.length && side) for (const k of side) put(k % M.size, Math.floor(k / M.size), 1);
  for (let q = 0; q < row.length; q++) { const [i, j] = row[q], d = far[(j - y0) * W + i - x0] + 1; put(i + 1, j, d); put(i - 1, j, d); put(i, j + 1, d); put(i, j - 1, d); }
  return (i, j) => { const a = i - x0, c = j - y0; return a < 0 || c < 0 || a >= W || c >= W ? -1 : far[c * W + a]; };
}
const open = (i, j, r, free) => { for (let y = j - r; y <= j + r; y++) for (let x = i - r; x <= i + r; x++) if (!free(x, y)) return false; return true; };
const LATELY = new WeakMap(); // house: the ground it had last; found again after a game is opened
export function groundOf(g, b, full = false) { // full: the ground he had has no place left
  const M = g.map, bare = (i, j) => M.inside(i, j) && M.passable(i, j) && !M.occ[M.idx(i, j)], old = LATELY.get(b); if (old && !full && g.time - old.t < 60 && g.time >= old.t && open(old.i, old.j, old.r, bare)) return old;
  delete b.yard; /* so it was called in older saved games */ const not = kept(g, b.owner, b.x, b.y), walk = steps(g, b), free = (i, j) => bare(i, j) && !not.has(M.idx(i, j)), own = g.active.filter((e) => e !== b && e.kind === 'building' && !e.dead && e.built && e.owner === b.owner && (e.def.trains || e.def.studies) && Math.hypot(e.x - b.x, e.y - b.y) < REACH + 12);
  if (full) for (const u of g.active) if (u.kind === 'unit' && !u.dead && u.owner === b.owner && !u.housed) { const o = u.order && (u.order.t === 'move' || u.order.t === 'amove') ? u.order : u; not.add(M.idx(Math.floor(o.x), Math.floor(o.y))); }
  const foes = g.mission ? g.active.filter((u) => u.kind === 'unit' && u.owner > 0 && !u.dead && !u.fled && g.foe(u.owner, b.owner) && Math.hypot(u.x - b.x, u.y - b.y) < REACH + 16) : []; // in a battle nobody walks towards the enemy by himself
  for (const [r, strict] of [[4, 1], [3, 1], [2, 1], [1, 1], [2, 0], [1, 0]]) { // a crowded town: smaller ground beside it, and before the house only when there is no other
    let best = null, low = 1e9;
    for (let j = Math.floor(b.y) - REACH + r; j <= b.y + REACH - r; j++) for (let i = Math.floor(b.x) - REACH + r; i <= b.x + REACH - r; i++) {
      const w = walk(i, j); if (w < 0) continue; let v = w * 0.8 + Math.abs(i + j + 1 - (b.x + b.y)) * 0.12 + (4 - r) * 2; if (v >= low || !open(i, j, r, free)) continue; // rather level with the house than far before or behind it
      const y = { x: i + 0.5, y: j + 0.5, r }, men = [...rows(y, y.x, y.y, r * 3 + 1, 3 + r)].filter((p, k) => k % 3 === 0); if (strict ? men.some((p) => before(b, p[0], p[1])) : before(b, y.x, y.y, 2)) continue; // whoever comes last may stand before the door, but never on the picture
      for (const p of men) { if (own.some((e) => before(e, p[0], p[1], 3))) v += 1.2; v += g.veiled(Math.floor(p[0]), Math.floor(p[1])) * 0.4; if (v >= low) break; }
      if (v >= low || foes.some((u) => Math.hypot(u.x - y.x, u.y - y.y) < 15)) continue; low = v; best = { ...y, i, j, t: g.time, by: strict };
    }
    if (best) { best.not = not; LATELY.set(b, best); return best; }
  }
  return null;
}
// May a man of this house stand here? The rows grow longer than the ground: they too leave the house, its door and the ways free.
export const fits = (g, b, y, px, py) => { const k = g.map.idx(Math.floor(px), Math.floor(py)); return !(y.by && before(b, px, py)) && !y.not.has(k); };
