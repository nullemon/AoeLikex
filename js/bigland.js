// The wide country round the field of a battle (the owner, 26 December: the field stays as it is, the map gets really big).
// The field is laid out first, exactly as if it were alone (`old`, a GameMap of its own measures with its own row of chance), and then set into the large land, MOVE tiles from its corner:
// the same ground, trees, wells and places tile for tile. Round it comes what tools/geo/bigland.py has cut from the measured heights and written into js/lands/<name>.js as `far`.
//   map.core[k]   1 where the field of the battle lies          map.base   open level ground for the player's village, { x, y } on this map (land.base, without O)
//   map.foe    the same for the enemy's camp (land.foe)
// Trees and rocks out there have numbers from FAR on, so that everything of the battle keeps its own (js/game.js), and a saved game holds only those that were touched (js/save.js).
import { T_GRASS, T_DIRT, T_WATER, T_FORD, mulberry32 } from './map.js';
import { relief, clearings } from './lands.js';
import { flora } from './flora.js';
import { grow, holyOnes } from './grove.js';

export const FAR = 1e6;
const HUT = 2; // tiles along the side of a village house

// make(): the field alone. Fills `map`, a GameMap that has its size and its edge already.
export function wide(map, seed, make) {
  const L = map.land, far = L.far || L.bare, N = map.size, n = N * N, off = map.off, MOVE = map.move, rnd = mulberry32(seed * 31 + 77), T = map.terrain;
  const old = L.narrow(() => { const m = make(); m.tanks(); flora(m); return m; }), M = old.size;
  map.old = { W: old.W, H: old.H, N: M }; map.core = new Uint8Array(n); map.fords = []; map.starts = old.starts.map((s) => ({ x: s.x + MOVE, y: s.y + MOVE }));
  const { kind, ways } = L.read();
  const e = (N - 310) / 2; for (let k = 0; k < n; k++) map.variant[k] = Math.imul(k + seed, 2654435761) >>> 24; // the middle 310 by 310 is drawn as it was before the grid grew, so that the country of a land stays the same
  for (let j = 0; j < 310; j++) for (let i = 0; i < 310; i++) map.variant[(j + e) * N + i + e] = Math.floor(rnd() * 256);
  for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) if (L.within(i, j)) { const q = j * M + i, k = (j + MOVE) * N + i + MOVE; map.core[k] = 1; map.variant[k] = old.variant[q]; T[k] = old.terrain[q]; }
  // ---- what grows and lies outside
  const at = (v) => v + 0.5 - off, free = new Uint8Array(n), shut = (x, y, w, h = w) => { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) if (map.inside(i, j)) free[j * N + i] = 1; }; // free: no tree may stand there
  for (const line of far.roads) for (let q = 1; q < line.length; q++) { const [a, b] = line[q - 1], [c, d] = line[q], l = Math.hypot(c - a, d - b) || 1; for (let s = 0; s <= l; s += 0.5) shut(Math.floor(a + (c - a) * s / l + off - 1), Math.floor(b + (d - b) * s / l + off - 1), 3); }
  for (const p of [L.base, L.base2, L.foe, L.foe2]) if (p) { const h = p[2] || 12; shut(p[0] + off - h, p[1] + off - h, 2 * h + 1); }
  for (const [x, y] of far.huts) shut(x + off - 1, y + off - 1, 4 + HUT);
  for (const [, x, y] of far.sights) shut(Math.floor(x + off) - 1, Math.floor(y + off) - 1, 4);
  for (const [x, y, w, h] of far.plots) shut(x + off - 1, y + off - 1, w + 2, h + 2);
  const add = (type, i, j) => { const k = j * N + i; if (!map.inside(i, j) || map.core[k] || T[k] === T_WATER || T[k] === T_FORD || kind[k] === '#' && type !== 'tree' || free[k] > 1) return false; free[k] = 2; map.nodes.push({ type, i, j, far: 1 }); return true; };
  let skip = 0; map.nodes = []; for (const o of old.nodes) if (L.within(o.i, o.j) && !(ways && ways[(o.j + MOVE) * N + o.i + MOVE] && o.type === 'tree')) { map.nodes.push({ ...o, i: o.i + MOVE, j: o.j + MOVE, skip }); skip = 0; } else skip++; map.skip = skip; // skip: numbers left out for the trees of the four closed corners, so that all others keep theirs
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = j * N + i; if (!map.inside(i, j) || map.core[k]) continue; const c = kind[k]; T[k] = c === '~' ? T_WATER : c === '=' ? T_FORD : (L.earth || (() => false))(at(i), at(j)) ? T_DIRT : T_GRASS; }
  for (const [type, x, y, many] of far.ore) { let left = many; for (let r = 0; r < 5 && left; r++) for (let b = -r; b <= r && left; b++) for (let a = -r; a <= r && left; a++) if (Math.max(Math.abs(a), Math.abs(b)) === r && Math.hypot(a, b) < 1.5 + rnd() * 2 && add(type, x + off + a, y + off + b)) left--; for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) { const k = (y + off + b) * N + x + off + a; if (free[k] === 0) free[k] = 1; } }
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = j * N + i; if (!map.inside(i, j) || map.core[k]) continue; const type = '~='.includes(kind[k]) ? null : L.grow(at(i), at(j), rnd); if (type && !free[k] && !(ways && ways[k])) add(type, i, j); }
  // ---- one land for the painters: the roads, rivers and fields of the field and of the country together
  const rivers = L.rivers.map((r, of) => { const more = far.rivers.find((q) => q.of === of); return more ? { ...r, line: [...more.before, ...(more.line || r.line), ...more.after] } : r; });
  map.land = Object.assign(Object.create(null), L, { rivers, roads: [...(L.roads || []), ...far.roads, ...(L.ways || []).map((w) => w.line)], plots: [...(L.plots || []), ...far.plots] });
  relief(map.land, map); clearings(map, map.core);
  for (let k = 0; k < n; k++) if (map.steep[k] && !map.out[k]) map.block[k]++; // stays when the tree on it is felled
  if (L.base) map.base = { x: L.base[0] + off, y: L.base[1] + off, half: L.base[2] || 12 };
  if (L.foe) map.foe = { x: L.foe[0] + off, y: L.foe[1] + off, half: 12 };
  sights(map, old, far, rnd);
}

// What js/flora.js has chosen for the field, and the same for the country: which picture each tree has, the houses, wells, carts, beasts and fields.
function sights(map, old, far, rnd) {
  const N = map.size, M = old.size, MOVE = map.move, off = map.off, F = old.flora, outside = map.nodes.filter((o) => o.far), seed = old.nodes.reduce((h, o) => (Math.imul(h, 31) + o.i * 64 + o.j) | 0, 7);
  const G = grow({ size: N, land: { ...map.land, roads: far.roads, plots: far.plots }, nodes: outside, inside: (i, j) => map.inside(i, j), terrain: map.terrain, steep: map.steep, starts: map.starts, off }, new Uint8Array(N * N), seed), tree = G.tree;
  for (const o of old.nodes) if (o.type === 'tree') tree[(o.j + MOVE) * N + o.i + MOVE] = F.tree[o.j * M + o.i];
  const marks = F.marks.map((m) => ({ ...m, x: m.x + MOVE, y: m.y + MOVE })), fields = F.fields.map((f) => ({ ...f, x: f.x + MOVE, y: f.y + MOVE })), holy = [...F.used.filter((k) => holyOnes('peepal').includes(k) || holyOnes('banyan').includes(k)), ...holyOnes('peepal')].slice(0, 1);
  const taken = new Set(map.nodes.map((o) => o.j * N + o.i)), clear = (x, y, r) => { for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const i = Math.floor(x) + a, j = Math.floor(y) + b, k = j * N + i; if (!map.inside(i, j) || map.core[k] || taken.has(k) || map.steep[k] || map.terrain[k] > T_DIRT) return false; } return true; };
  const put = (name, x, y, r, more) => { marks.push({ name, x, y, ...more }); for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) taken.add((Math.floor(y) + b) * N + Math.floor(x) + a); };
  for (const [x, y, look] of far.huts) { marks.push({ name: 'hut', x: x + off + HUT / 2, y: y + off + HUT / 2, tx: x + off, ty: y + off, look, still: true }); for (let b = -1; b <= HUT; b++) for (let a = -1; a <= HUT; a++) taken.add((y + off + b) * N + x + off + a); }
  for (const [name, x, y] of far.sights) { const kind = name === 'holy' ? holy[0] : name; if (kind && clear(x + off, y + off, 0)) put(kind, x + off, y + off, 0, name === 'holy' ? { still: true, holy: true } : { still: true }); }
  const plot = (q, n) => ({ x: q[0] + off, y: q[1] + off, w: q[2], h: q[3], crop: (n + (seed >>> 3 & 3)) % 3 === 2 && map.land.dry ? 0 : (n + (seed >>> 3 & 3)) % 3, cut: (n + (seed >>> 7 & 3)) & 3, at: Math.floor(rnd() * 4), turn: Math.floor(rnd() * 2) });
  far.plots.forEach((q, n) => { fields.push(plot(q, n)); for (let b = 0; b < q[3]; b++) for (let a = 0; a < q[2]; a++) taken.add((q[1] + off + b) * N + q[0] + off + a); });
  // cattle and peafowl near the villages
  for (const [x, y] of far.villages) for (const name of ['cow', 'cow3', 'cow2', 'peafan']) for (let t = 0; t < 30; t++) { const a = rnd() * 6.283, d = 6 + rnd() * 9, p = x + off + Math.cos(a) * d, q = y + off + Math.sin(a) * d; if (!clear(p, q, 1)) continue; put(name, Math.floor(p) + 0.5, Math.floor(q) + 0.5, 1); break; }
  marks.sort((a, b) => a.x + a.y - b.x - b.y);
  map.flora = { tree, under: [...F.under.map((u) => ({ ...u, i: u.i + MOVE, j: u.j + MOVE, x: u.x + MOVE, y: u.y + MOVE })), ...G.under].sort((a, b) => a.x + a.y - b.x - b.y), used: [...new Set([...F.used, ...G.used, ...holy])], marks, fields };
}

// Deer and sheep that may be food, near the base and here and there in the country (js/herds.js).
export function herds(game) {
  const map = game.map, far = map.core && map.land.far; if (!far) return; const rnd = mulberry32(game.seed * 53 + 9), was = game.nextId, H = game.herds; game.nextId = FAR * 2;
  for (const [x, y] of [...far.herds, ...far.villages.filter((_, k) => k % 2 === 0).map(([a, b]) => [a + 15, b - 9])]) for (const [types, d] of [[['chital', 'hind', 'hind', 'hind'], 3], [['sheep_a', 'sheep_b'], 6]]) for (let t = 0; t < 40; t++) {
    const a = rnd() * 6.283, p = x + map.off + Math.cos(a) * (d + t / 6), q = y + map.off + Math.sin(a) * (d + t / 6); if (![-1, 0, 1].every((v) => [-1, 0, 1].every((u) => H.free(Math.floor(p) + u, Math.floor(q) + v))) || map.core[Math.floor(q) * map.size + Math.floor(p)]) continue;
    const herd = game.nextId; types.forEach((type, k) => H.add(type, p + (k ? Math.cos(k * 2.1) * 0.9 : 0), q + (k ? Math.sin(k * 2.1) * 0.9 : 0), herd, p, q)); break;
  }
  game.nextId = was;
}

// ---- the enemy keeps to the field of the battle. His plan was written for a land that ended there: a place beyond the edge meant the edge. So nobody of his is sent out into the country,
// unless there is somebody or something of the player's out there; whoever flees may run where he likes. u.roam: a battle that wants its men out there says so.
const theirs = (g, x, y, r) => g.ents.some((e) => e.owner === 0 && !e.dead && !e.fled && Math.abs(e.x - x) < r && Math.abs(e.y - y) < r);
const inward = (map, x, y, to) => { // from (x, y) towards `to`: the first open place of the field
  const l = Math.hypot(to.x - x, to.y - y) || 1; for (let s = 0; s <= l; s += 0.5) { const a = x + (to.x - x) * s / l, b = y + (to.y - y) * s / l, i = Math.floor(a), j = Math.floor(b); if (map.onField(i, j) && map.passable(i, j)) return [i + 0.5, j + 0.5]; } return null;
};
export function held(g, units, x, y) { // where a troop of the enemy is sent instead, or null when it may go
  const u = units[0], map = g.map; if (!g.mission || !u || u.owner !== 1 || u.fled || u.roam || u.def.boat || map.onField(Math.floor(x), Math.floor(y)) || !map.onField(Math.floor(u.x), Math.floor(u.y)) || theirs(g, x, y, 10)) return null;
  return inward(map, x, y, u);
}
// Once a second: one of his who has followed somebody out, and has had nothing to do there for three seconds, goes for whoever of the player's is near, or back to the field.
export function stray(g) {
  const map = g.map; if (!map.core) return; const mid = { x: map.size / 2, y: map.size / 2 };
  for (const u of g.ents) {
    if (u.kind !== 'unit' || u.owner !== 1 || u.dead || u.fled || u.roam || u.def.boat || !u.def.speed) continue;
    if (map.onField(Math.floor(u.x), Math.floor(u.y))) { u.native = 1; if (u.idle) u.idle = 0; continue; }
    if (!u.native || u.order || (u.post && !map.onField(Math.floor(u.post.x), Math.floor(u.post.y)))) { if (u.idle) u.idle = 0; continue; } // native: he was on the field before; a camp that a battle has out there stays
    u.idle = (u.idle || 0) + 1; if (u.idle < 3) continue; u.idle = 0;
    let near = null, d = 18; for (const e of g.ents) if (e.owner === 0 && !e.dead && !e.fled && e.kind === 'unit') { const q = Math.hypot(e.x - u.x, e.y - u.y); if (q < d) { d = q; near = e; } }
    const at = near ? [near.x, near.y] : inward(map, u.x, u.y, mid); if (at) g.cmdMove([u], at[0], at[1], true);
  }
}
