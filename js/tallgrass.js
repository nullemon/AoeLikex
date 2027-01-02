// Tall grass: stands of kans by the rivers, green meadow grass and dry straw grass on the plains. People, horses and elephants part it as they pass,
// and where many feet have gone it lies flat for some minutes, so that the way of an army is seen as a trail. Only for the eye: nothing here changes a way,
// a speed, what anybody sees or the luck of a battle, and nothing draws from the game's random numbers. No animal is harmed by it; cattle walk through like everyone.
// Three parts:
//   meadow(map), tallGrass(map)  where it stands. Always the same for the same land: worked out from the land alone, never from what was built later.
//   Trodden                      the game's own memory of where feet went (game.trod), a fine grid: how far down, when, and which way; kept in saved games.
//   TallGrass                    the drawing (renderer.tall): swaying, parting, lying flat. Pictures: tools/blender/tallgrass.py.
import { TILE_W, TILE_H } from './data.js';
import { T_GRASS, T_WATER, T_FORD } from './map.js';
import { flora } from './flora.js';
import { groundFields, within, FLAT } from './ground.js';
import { freshJson, freshImage, later, owe } from './fresh.js';

const HW = TILE_W / 2, HH = TILE_H / 2, BASE = 'assets/sprites/';
export const KANS = 0, MEADOW = 1, STRAW = 2, KINDS = ['kans', 'meadow', 'straw'];
export const FINE = 4; // points of the trodden grid along one tile: fine enough for the lane of a single file
export const PASSES = 1.3; // one man on foot already lays the grass under his feet over, a second one in the same lane flat (a step is shared among the four points round it)
export const MOST = 1.6, HALF = 0.42, DOWN = 0.86;
const WEIGHT = { villager: 1, inf: 1, archer: 1, cav: 3, chariot: 3, gun: 3, elephant: 5 }; // how hard each kind treads
const BROAD = { villager: 0.14, inf: 0.14, archer: 0.14, cav: 0.28, chariot: 0.4, gun: 0.4, elephant: 0.56 }; // and who treads a broader lane than one pair of feet: so far to each side, in tiles. (A lane narrower than the grass is tall is hidden behind the grass before it.)

// How much of it a country has (0: none), and what grows away from the water. The wet east and south: green meadows. The Punjab and the Deccan: straw. Dry hills and thorn country: only by the water.
const COUNTRY = {
  ganga: [1, MEADOW], sal: [1, MEADOW], mixed: [0.9, MEADOW], grove: [0.8, MEADOW], river: [1, MEADOW], coast: [0.9, MEADOW], south: [0.8, MEADOW], sahyadri: [0.9, MEADOW],
  plains: [0.82, STRAW], deccan: [0.55, STRAW], dry: [0.4, STRAW], hills: [0.3, STRAW], aravalli: [0.25, STRAW], snow: [0, STRAW],
};
const FIELD = 0.84; // a battlefield has it in every country but the snow
const hash = (i, j, s) => { let h = Math.imul(i * 374761393 + j * 668265263 + s * 1442695041, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const soft = (x, y, wide, s) => { // hills of chance, 0..1, about `wide` tiles across
  x /= wide; y /= wide; const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
  return (hash(i, j, s) * (1 - u) + hash(i + 1, j, s) * u) * (1 - v) + (hash(i, j + 1, s) * (1 - u) + hash(i + 1, j + 1, s) * u) * v;
};

// Where tall grass may stand, tile by tile: { seed, near (tiles to the water, at most 9), like(x, y): how well it grows there, below 0 not at all, tiles: 1 where any may stand }.
// Cheap, because every game asks for it; the fine sieve (roads, fields, wells) is tallGrass().
export function meadow(map) {
  if (map.meadow) return map.meadow;
  const N = map.size, T = map.terrain, L = map.land || {}, [own, inland] = COUNTRY[L.woods] || [0.85, MEADOW], much = own && map.battle ? Math.max(own, FIELD) : own, seed = (N * 131 + map.nodes.length * 7 + (L.stamp || 0)) | 0;
  const near = new Uint8Array(N * N).fill(9), row = [];
  for (let k = 0; k < N * N; k++) if (T[k] === T_WATER || T[k] === T_FORD) { near[k] = 0; row.push(k); }
  for (let at = 0; at < row.length; at++) { const k = row[at], d = near[k] + 1, i = k % N, j = (k - i) / N; if (d > 8) continue; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = i + a, y = j + b; if (x >= 0 && y >= 0 && x < N && y < N && near[y * N + x] > d) { near[y * N + x] = d; row.push(y * N + x); } } }
  const homes = map.starts || [], town = map.battle || L.real ? 0 : 11; // an open match on invented land: the towns grow round the two halls
  const like = (x, y) => {
    const i = Math.floor(x), j = Math.floor(y); if (!much || i < 1 || j < 1 || i >= N - 1 || j >= N - 1) return -1; const k = j * N + i;
    if (T[k] !== T_GRASS || map.out[k] || (map.steep && map.steep[k]) || (map.relief && map.relief[k] > 0.3) || (map.bank && map.bank[k] > 0.3)) return -1;
    if (L.kind) { const c = L.kind(x - map.off, y - map.off); if (c !== '.') return -1; } // real country: not in its towns, fields, forests and slopes
    for (const s of homes) if (Math.abs(s.x - x) < 11 && Math.abs(s.y - y) < 11 && Math.hypot(s.x - x, s.y - y) < (town || 7)) return -1;
    const d = near[k], water = d < 2 ? 0.1 : d < 7 ? 0.30 * (1 - (d - 2) / 5) : 0; // the bank itself is sand and mud; behind it the meadows begin
    return soft(x, y, 9.5, seed) * 0.72 + soft(x, y, 3.7, seed + 5) * 0.28 + water * (0.6 + much * 0.4) - (1.02 - much * 0.40);
  };
  const tiles = new Uint8Array(N * N); for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) if (like(i + 0.5, j + 0.5) > -0.07) tiles[j * N + i] = 1;
  return map.meadow = { seed, near, like, tiles, inland };
}

// Every clump of the land, in the order they are drawn (from the back): { n, x, y, sx, sy, kind, pick (which of its pictures), own (0..1, its own chance), first, at: the clumps of each tile }.
export function tallGrass(map) {
  if (map.tall) return map.tall;
  const M = meadow(map), N = map.size, F = groundFields(map), fl = flora(map), L = map.land || {}, node = new Uint8Array(N * N), all = [];
  for (const o of map.nodes) { node[o.j * N + o.i] = 2; if (o.type === 'tree') for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const i = o.i + a, j = o.j + b; if (i >= 0 && j >= 0 && i < N && j < N && !node[j * N + i]) node[j * N + i] = 1; } }
  const ways = [...F.roads], marks = fl.marks.map((m) => [m.x, m.y, FLAT.has(m.name) ? 3.2 : m.holy ? 2.4 : m.name === 'pond' ? 3 : 1.5]);
  const onWay = (x, y, far) => { for (const [a, b, c, d] of ways) { if (x < Math.min(a, c) - 1.5 || x > Math.max(a, c) + 1.5 || y < Math.min(b, d) - 1.5 || y > Math.max(b, d) + 1.5) continue; const u = c - a, v = d - b, t = Math.max(0, Math.min(1, ((x - a) * u + (y - b) * v) / (u * u + v * v || 1))); if (Math.hypot(x - a - u * t, y - b - v * t) < far) return true; } return false; };
  let may = 0, not = 0; if (L.keep && map.battle) for (let k = 0; k < N * N; k += 7) if (M.tiles[k]) { may++; if (L.keep(k % N + 0.5 - map.off, Math.floor(k / N) + 0.5 - map.off)) not++; }
  const keep = not > may * 0.6 ? null : L.keep; // some battles want no wells and carts anywhere: that is not meant for the grass
  const free = (x, y, k, own) => { // own: the clump's own chance, 0..1. The rim of a stand is ragged: beside a road, bare earth or sand only some clumps stand
    if (node[k] || F.dirt[k] || F.shore[k] > 0.20 + own * 0.14 || onWay(x, y, 1.3 + own * 1.5)) return false;
    if (own > 0.4 && (F.dirt[k - 1] || F.dirt[k + 1] || F.dirt[k - N] || F.dirt[k + N])) return false;
    for (const f of fl.fields) if (x > f.x - 1.5 && y > f.y - 1.5 && x < f.x + f.w + 1.5 && y < f.y + f.h + 1.5 && within(f, x, y) > -0.8) return false;
    for (const [a, b, r] of marks) if (Math.abs(a - x) < r && Math.abs(b - y) < r && Math.hypot(a - x, b - y) < r) return false;
    for (const [x0, y0, x1, y1] of L.paved || []) if (x > x0 + map.off - 1 && y > y0 + map.off - 1 && x < x1 + map.off + 1 && y < y1 + map.off + 1) return false;
    return !(keep && keep(x - map.off, y - map.off));
  };
  const S = 2; // places to a tile side: a loose grid, every place pushed about by chance, so that no rows show
  for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) {
    if (!M.tiles[j * N + i]) continue;
    for (let q = 0; q < S * S; q++) {
      const a = i * S + q % S, b = j * S + Math.floor(q / S), x = Math.fround((a + 0.5 + (hash(a, b, M.seed + 11) - 0.5) * 1.1) / S), y = Math.fround((b + 0.5 + (hash(a, b, M.seed + 12) - 0.5) * 1.1) / S), k = Math.floor(y) * N + Math.floor(x);
      const v = M.like(x, y) + (soft(x, y, 1.7, M.seed + 41) - 0.5) * 0.10, own = hash(a, b, M.seed + 13); if (v < 0 || own > Math.min(0.56, v / 0.15 + 0.05) || !free(x, y, k, hash(a, b, M.seed + 15))) continue; // thin at the rim of a stand, close in its heart: at 0.56 every spot there is still covered five times over; more was not seen, only paid for
      const d = M.near[k], wet = soft(x, y, 5, M.seed + 21) * 2.4 + d * 0.55 < 3.6, dry = M.inland === STRAW || soft(x, y, 13, M.seed + 31) > 0.60 + (L.dry ? -0.2 : 0);
      const other = hash(a, b, M.seed + 16) < 0.22; // a stand is never of one kind only
      all.push({ x, y, kind: wet ? (other ? (dry ? STRAW : MEADOW) : KANS) : dry ? (other && M.inland !== STRAW ? MEADOW : STRAW) : other && d < 6 ? KANS : MEADOW, pick: hash(a, b, M.seed + 14), own }); // pick: which of the pictures of its kind, 0..1
    }
  }
  all.sort((p, q) => p.x + p.y - q.x - q.y || p.x - q.x);
  const n = all.length, G = { n, x: new Float32Array(n), y: new Float32Array(n), sx: new Float32Array(n), sy: new Float32Array(n), kind: new Uint8Array(n), pick: new Float32Array(n), own: new Float32Array(n), first: new Int32Array(N * N + 1), at: new Int32Array(n) };
  all.forEach((c, k) => { G.x[k] = c.x; G.y[k] = c.y; G.sx[k] = (c.x - c.y) * HW; G.sy[k] = (c.x + c.y) * HH; G.kind[k] = c.kind; G.pick[k] = c.pick; G.own[k] = c.own; G.first[Math.floor(c.y) * N + Math.floor(c.x) + 1]++; });
  for (let k = 0; k < N * N; k++) G.first[k + 1] += G.first[k];
  const fill = G.first.slice(0, N * N); for (let k = 0; k < n; k++) G.at[fill[Math.floor(G.y[k]) * N + Math.floor(G.x[k])]++] = k;
  return map.tall = G;
}

// Where feet have gone. v: how far down the grass is there (0 untouched, from DOWN on flat), at: when it was last trodden, way: which way the last feet went
// (on the screen: 0 to the right, 1 to the left, 2 away, 3 towards us). It never stands up again.
export class Trodden {
  constructor(map) { this.map = map; this.N = map.size * FINE; this.v = null; this.at = null; this.way = null; this.tiles = null; }
  begin() { const n = this.N * this.N; this.v = new Float32Array(n); this.at = new Float32Array(n); this.way = new Uint8Array(n); this.tiles = meadow(this.map).tiles; }
  // How far down at a point of the grid, now.
  cell(c) { return this.v[c]; } // what has fallen stays down for the whole battle (the owner's wish, 28 December)
  // The same anywhere on the land, between the points.
  level(x, y, now) {
    if (!this.v) return 0;
    const N = this.N, fx = Math.max(0, Math.min(N - 1.001, x * FINE - 0.5)), fy = Math.max(0, Math.min(N - 1.001, y * FINE - 0.5)), i = Math.floor(fx), j = Math.floor(fy), u = fx - i, w = fy - j, c = j * N + i;
    return (this.cell(c, now) * (1 - u) + this.cell(c + 1, now) * u) * (1 - w) + (this.cell(c + N, now) * (1 - u) + this.cell(c + N + 1, now) * u) * w;
  }
  // Which way the grass lies at a place.
  wayAt(x, y) { if (!this.way) return 0; const N = this.N; return this.way[Math.max(0, Math.min(N - 1, Math.floor(y * FINE))) * N + Math.max(0, Math.min(N - 1, Math.floor(x * FINE)))]; }
  press(c, add, now, way) { this.v[c] = Math.min(MOST, this.cell(c, now) + add); this.at[c] = now; if (add > 0.003) this.way[c] = way; }
  // One foot set down: shared among the four points round it.
  stamp(x, y, add, now, way) {
    const N = this.N, fx = Math.max(0, Math.min(N - 1.001, x * FINE - 0.5)), fy = Math.max(0, Math.min(N - 1.001, y * FINE - 0.5)), a = Math.floor(fx), b = Math.floor(fy), u = fx - a, w = fy - b, c = b * N + a;
    this.press(c, add * (1 - u) * (1 - w), now, way); this.press(c + 1, add * u * (1 - w), now, way); this.press(c + N, add * (1 - u) * w, now, way); this.press(c + N + 1, add * u * w, now, way);
  }
  // A house stood here: what grew under it and close round it lies flat, and it does not spring up again when the house is gone.
  flat(e, now) {
    if (!this.v) this.begin(); const w = e.w || e.size, h = e.h || e.size, r = e.def.walkable ? 0.4 : 1.4, N = this.N, M = this.map.size;
    for (let j = Math.max(0, Math.floor((e.ty - r) * FINE)); j <= Math.min(N - 1, (e.ty + h + r) * FINE); j++) for (let i = Math.max(0, Math.floor((e.tx - r) * FINE)); i <= Math.min(N - 1, (e.tx + w + r) * FINE); i++) {
      if (!this.tiles[Math.floor(j / FINE) * M + Math.floor(i / FINE)]) continue;
      const x = (i + 0.5) / FINE, y = (j + 0.5) / FINE, d = Math.hypot(Math.max(e.tx - x, 0, x - e.tx - w), Math.max(e.ty - y, 0, y - e.ty - h)); if (d < r) this.press(j * N + i, MOST * (1 - d / r * 0.6), now, (i * 7 + j * 3) & 3);
    }
  }
  // Once for every step of the game: everybody who has moved presses the grass under his feet, a narrow lane; an elephant, a chariot and a gun a broader one.
  step(game) {
    const ents = game.active || game.ents, now = game.time, M = this.map.size; // active: without the thousands of trees and rocks
    for (let n = 0, len = ents.length; n < len; n++) {
      const e = ents[n]; if (e.dead || (e.kind !== 'unit' && e.kind !== 'beast') || e.px === undefined) continue;
      const dx = e.x - e.px, dy = e.y - e.py, d = Math.abs(dx) + Math.abs(dy); if (d < 1e-4 || d > 1.5) continue; // standing, or set down somewhere else
      const i = Math.floor(e.x), j = Math.floor(e.y); if (i < 1 || j < 1 || i >= M - 1 || j >= M - 1) continue;
      if (!this.v) this.begin(); if (!this.tiles[j * M + i]) continue;
      const far = Math.hypot(dx, dy); let add = (WEIGHT[e.def.cls] || 1) * far * FINE * 2 / PASSES; const way = Math.abs(dx - dy) >= Math.abs(dx + dy) ? (dx > dy ? 0 : 1) : (dx + dy < 0 ? 2 : 3), broad = BROAD[e.def.cls];
      if (broad) add *= broad > 0.2 ? 0.6 : 0.75; // the weight lies on more ground
      this.stamp(e.x, e.y, add, now, way);
      if (broad) { const ox = -dy / far * broad, oy = dx / far * broad; this.stamp(e.x + ox, e.y + oy, add, now, way); this.stamp(e.x - ox, e.y - oy, add, now, way); if (broad > 0.45) { this.stamp(e.x + ox / 2, e.y + oy / 2, add, now, way); this.stamp(e.x - ox / 2, e.y - oy / 2, add, now, way); } }
    }
  }
  // For a saved game: whole numbers only, [points along a side, then for each point that is down: steps since the one before, hundredths times four plus the way]. Nothing when no grass is down.
  save(now) {
    if (!this.v) return undefined; const out = [this.N]; let last = 0;
    for (let c = 0; c < this.v.length; c++) { if (!this.v[c]) continue; const q = Math.round(this.cell(c, now) * 100); if (q < 5) continue; out.push(c - last, q * 4 + this.way[c]); last = c; }
    return out.length > 1 ? out : undefined;
  }
  load(list, now) {
    if (!Array.isArray(list) || list[0] !== this.N) return; this.begin(); let c = 0; // another size of land: an older game, the grass simply stands
    for (let k = 1; k + 1 < list.length; k += 2) { c += list[k]; const q = list[k + 1]; if (c >= 0 && c < this.v.length && q > 3) { this.v[c] = Math.min(MOST, (q >> 2) / 100); this.way[c] = q & 3; this.at[c] = now; } }
  }
}

const LAID = 40, RISEN = 85, LAYS = 24; // seconds that grass laid flat by a blow (js/charge.js) stays down, after which it stands again, and so many such places at one time
const REACH = 0.62; // tiles round the feet within which grass is pushed aside, before the body's own width
const snap = (R, v, o) => (R.onGrid ? R.onGrid(v, o) : (Math.round(v * R.k + o) - o) / R.k); // on the screen's own grid, the renderer's way
// The drawing. begin() once a picture, then shadows() under everything that stands, and upTo(z) between the people, from the back to the front.
export class TallGrass {
  constructor(renderer) {
    this.R = renderer; this.man = null; this.img = [null, null, null]; this.wet = [null, null, null]; this.small = [null, null, null]; this.sized = [null, null, null]; this.map = null; this.blown = 0; this.slow = 16; this.rich = 1; // rich: 1 all of it, down to 0.4 where pictures take long (like the rain, js/weather.js).
    // box: six numbers a picture: x, y, w, h in the sheet, and where the foot of the clump is in it
    owe(later(1, (more) => freshJson(BASE + 'grassland.json', more)).then((m) => Promise.all(KINDS.map((k, n) => (m.kinds[k] ? later(4, (more) => freshImage(BASE + m.kinds[k].file, more)).then((i) => { this.img[n] = i; }) : null))).then(() => { this.vars = KINDS.map((k) => (m.kinds[k] ? m.kinds[k].variants : 1)); this.box = KINDS.map((k) => Int16Array.from((m.kinds[k] && m.kinds[k].cells) || [])); this.man = m; })).catch(() => {})); // without its pictures there is simply no tall grass
  }
  get ready() { return !!this.man; }
  // A great blow lays the grass flat for so far round it; it rises again slowly, clump by clump. Unlike the lanes that feet have trodden (game.trod) this is not kept in saved games: the drawing alone knows it.
  flatten(x, y, r, now) { const L = this.laid ||= [], o = L.find((q) => Math.abs(q.x - x) < 0.4 && Math.abs(q.y - y) < 0.4); if (o) { o.at = now; return; } if (L.length >= LAYS) L.shift(); L.push({ x, y, r, at: now }); }
  down(x, y, now, c) {
    let v = 0; for (const o of this.laid) { const dx = x - o.x, dy = y - o.y, d = Math.sqrt(dx * dx + dy * dy), t = now - o.at; if (d >= o.r || t < 0) continue; const k = Math.min(1, (1 - d / o.r) * 2.2) * 1.5 * Math.min(1, (RISEN - t) / (RISEN - LAID)); if (k > v) { v = k; this.lay[c] = Math.abs(dx - dy) >= Math.abs(dx + dy) ? (dx > dy ? 0 : 1) : dx + dy < 0 ? 2 : 3; } }
    return v;
  }
  fit(game) {
    const map = game.map; if (this.map === map) return; this.map = map; this.laid = []; const G = this.G = tallGrass(map), n = G.n;
    this.bend = new Float32Array(n); this.speed = new Float32Array(n); this.push = new Float32Array(n); this.live = new Int32Array(n); this.lives = 0; this.on = new Uint8Array(n); this.hid = new Uint8Array(n); this.key = -1;
    this.state = new Uint8Array(n); this.pic = new Uint8Array(n); this.last = new Uint8Array(n).fill(1); this.lay = new Uint8Array(n); this.from = this.to = 0; this.veil = new Float32Array(n); this.over = new Uint8Array(n); this.tick = 0; this.plumes = new Uint8Array(map.size * map.size); for (let c = 0; c < n; c++) if (G.kind[c] === KANS) this.plumes[Math.floor(G.y[c]) * map.size + Math.floor(G.x[c])] = 1; // veil: how far a clump of plumes is thinned because somebody stands behind it. last: how the player last saw each clump
  }
  // Grass does not stand where people live: none under what the player knows to be built, and none on the trodden ground round houses.
  cover(game) {
    let key = 0; const ents = game.ents;
    for (let n = 0; n < ents.length; n++) { const e = ents[n]; if (e.kind === 'building' && !e.dead && (e.owner === 0 || e.seen)) key = (key * 31 + e.id * 7 + (e.built ? 1 : 0)) | 0; else if (e.kind === 'node' && e.type !== 'tree' && !e.dead && game.exploredAt(e.x, e.y)) key = (key * 31 + e.id) | 0; }
    for (const y of game.yards) key = (key * 31 + y.id * 7 + 1) | 0;
    if (key === this.key) return; this.key = key; const G = this.G, N = this.map.size; this.hid.fill(0);
    for (let n = 0; n < ents.length + game.yards.length; n++) { // the clearing round a house stays when the house is gone (game.yards)
      const e = ents[n] || { ...game.yards[n - ents.length], kind: 'building', seen: true, def: {} }; if (e.kind !== 'building' || e.dead || !(e.owner === 0 || e.seen)) continue;
      const w = e.w || e.size, h = e.h || e.size, wall = e.def.wall || e.def.door || e.def.line || e.type === 'wall' || e.type === 'gate', r = wall ? 1.3 : e.def.walkable ? 1 : 4.5;
      for (let j = Math.max(0, Math.floor(e.ty - r - 1)); j <= Math.min(N - 1, e.ty + h + r + 1); j++) for (let i = Math.max(0, Math.floor(e.tx - r - 1)); i <= Math.min(N - 1, e.tx + w + r + 1); i++) for (let q = G.first[j * N + i]; q < G.first[j * N + i + 1]; q++) {
        const c = G.at[q], d = Math.hypot(Math.max(e.tx - G.x[c], 0, G.x[c] - e.tx - w), Math.max(e.ty - G.y[c], 0, G.y[c] - e.ty - h)); if (d < r - (wall ? 0 : G.own[c] * 1.6)) this.hid[c] = 1;
      }
    }
    for (let n = 0; n < ents.length; n++) { // stone, gold and fruit that a match lays down near the halls (those of the land itself are kept free in tallGrass())
      const e = ents[n]; if (e.kind !== 'node' || e.dead || e.type === 'tree' || !game.exploredAt(e.x, e.y)) continue; const i0 = Math.floor(e.x), j0 = Math.floor(e.y);
      for (let j = Math.max(0, j0 - 2); j <= Math.min(N - 1, j0 + 2); j++) for (let i = Math.max(0, i0 - 2); i <= Math.min(N - 1, i0 + 2); i++) for (let q = G.first[j * N + i]; q < G.first[j * N + i + 1]; q++) { const c = G.at[q]; if (Math.hypot(G.x[c] - e.x, G.y[c] - e.y) < 0.9 + G.own[c] * 0.6) this.hid[c] = 1; }
    }
  }
  // Plumes stand above a man's head: those between us and somebody the player sees are drawn thin, so that nobody, friend or enemy, is lost behind them.
  clear(e, x, y) {
    const G = this.G, N = this.map.size, i = Math.floor(x), j = Math.floor(y), wide = (e.def.radius || 0.3) > 0.33 ? 34 : 22, z = e.z;
    for (let b = -1; b <= 2; b++) for (let a = -1; a <= 2; a++) {
      const k = (j + b) * N + i + a; if (i + a < 0 || j + b < 0 || i + a >= N || j + b >= N || !this.plumes[k]) continue;
      for (let q = G.first[k], end = G.first[k + 1]; q < end; q++) { const c = G.at[q], d = G.sy[c] - z; if (G.kind[c] === KANS && d > -2 && d < 62 && Math.abs(G.sx[c] - e.sx) < wide) this.over[c] = this.tick; }
    }
  }
  // Wet with rain it is darker, in three steps like the trees (js/weather.js): the sheets are painted once for each step, one kind in a picture.
  soak(w) {
    const d = w && !w.off ? Math.round(w.dim * 3) : 0; this.sheet = this.img; if (!d) { this.wet = [null, null, null]; return; } // dry: the dark copies go, 10 MB each
     let one = false;
    for (let n = 0; n < 3; n++) {
      const o = this.wet[n], img = this.img[n]; if (!img || (o && o.d === d) || one) continue; one = true;
      const c = o ? o.img : document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d'); x.drawImage(img, 0, 0);
      x.globalCompositeOperation = 'source-atop'; x.globalAlpha = 0.15 * d; x.fillStyle = '#141c2a'; x.fillRect(0, 0, c.width, c.height); c.turn = (c.turn || 0) + 1; this.wet[n] = { img: c, d };
    }
    this.sheet = this.img.map((img, n) => (this.wet[n] ? this.wet[n].img : img));
  }
  // The sheets ready at the size of the screen. While the zoom rests every clump is shown at the same size, with its foot on a whole pixel of the screen: so each sheet is made
  // small once, one kind in a picture, and then only copied, which costs a fraction (like put() in js/render.js). While the zoom moves the large sheets are used.
  atSize(n, img) {
    const R = this.R, k = R.k, p = this.man.pixel; if (k >= p || (R.grip !== undefined && R.grip < 1)) return null; let s = this.small[n]; if (s && s.k === k && s.of === img && s.turn === img.turn) return s;
    if (this.fitted) return null; this.fitted = true; const B = this.box[n], q = k / p, at = new Int16Array(B.length); let x = 0, y = 0, tall = 0; const W = Math.max(256, Math.ceil(img.width * q) + 64), put = [];
    for (let b = 0; b < B.length; b += 6) {
      if (!B[b + 2]) continue; const ax = Math.ceil(B[b + 4] * q), ay = Math.ceil(B[b + 5] * q), w = ax + Math.ceil((B[b + 2] - B[b + 4]) * q) + 1, h = ay + Math.ceil((B[b + 3] - B[b + 5]) * q) + 1; // the foot of the clump lies on a whole pixel here too
      if (x + w > W) { x = 0; y += tall + 1; tall = 0; } at[b] = x; at[b + 1] = y; at[b + 2] = w; at[b + 3] = h; at[b + 4] = ax; at[b + 5] = ay; put.push(b); x += w + 1; tall = Math.max(tall, h);
    }
    const c = s ? s.c : document.createElement('canvas'); c.width = W; c.height = y + tall + 1; const g = c.getContext('2d'); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'medium';
    for (const b of put) g.drawImage(img, B[b], B[b + 1], B[b + 2], B[b + 3], at[b] + at[b + 4] - B[b + 4] * q, at[b + 1] + at[b + 5] - B[b + 5] * q, B[b + 2] * q, B[b + 3] * q);
    return this.small[n] = { c, at, k, of: img, turn: img.turn };
  }
  // One picture of clump c: q is its place in the list of pictures.
  show(ctx, c, q) {
    const G = this.G, n = G.kind[c], R = this.R, x = snap(R, G.sx[c], R.ox), y = snap(R, G.sy[c], R.oy), s = this.sized[n], b = q * 6;
    if (s) { const A = s.at, k = s.k; if (A[b + 2]) { ctx.imageSmoothingEnabled = false; ctx.drawImage(s.c, A[b], A[b + 1], A[b + 2], A[b + 3], x - A[b + 4] / k, y - A[b + 5] / k, A[b + 2] / k, A[b + 3] / k); } return; }
    const B = this.box[n], p = this.man.pixel; if (!B[b + 2]) return; ctx.imageSmoothingEnabled = R.smooth(p); ctx.drawImage(this.sheet[n], B[b], B[b + 1], B[b + 2], B[b + 3], x - B[b + 4] / p, y - B[b + 5] / p, B[b + 2] / p, B[b + 3] / p);
  }
  // A body at (x, y): the clumps beside it lean away to its left and right, those in its way lean the way it goes (along: -1 to the left of the screen .. 1 to the right).
  // strength: how hard, 0..1: a horse more than a man, and whoever hurries more than who stands.
  part(x, y, reach, strength, along) {
    const G = this.G, N = this.map.size, i0 = Math.max(0, Math.floor(x - reach)), i1 = Math.min(N - 1, Math.floor(x + reach)), j0 = Math.max(0, Math.floor(y - reach)), j1 = Math.min(N - 1, Math.floor(y + reach));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) for (let q = G.first[j * N + i], end = G.first[j * N + i + 1]; q < end; q++) {
      const c = G.at[q], dx = G.x[c] - x, dy = G.y[c] - y, d = Math.sqrt(dx * dx + dy * dy); if (d >= reach) continue;
      const side = (dx - dy) / reach * 0.707 + along * 0.4, p = (side < 0 ? -1 : 1) * strength * Math.min(1, (1 - d / reach) * 1.8);
      if (Math.abs(p) > Math.abs(this.push[c])) this.push[c] = p;
      if (!this.on[c]) { this.on[c] = 1; this.live[this.lives++] = c; }
    }
  }
  begin(game, list, left, right, top, bottom, dt) {
    this.shown = false; if (!this.man) return; this.fit(game); const G = this.G; if (!G.n) return;
    this.cover(game); this.shown = true; this.game = game; if (this.laid && this.laid.length) this.laid = this.laid.filter((o) => game.time >= o.at && game.time - o.at < RISEN); const m = this.man, p = m.pixel, k = this.R.k;
    this.left = left - m.reach[2] / p; this.right = right + m.reach[0] / p; let a = 0, b = G.n; const lo = top - m.reach[3] / p, hi = bottom + m.reach[1] / p;
    while (a < b) { const c = (a + b) >> 1; if (G.sy[c] < lo) a = c + 1; else b = c; } this.from = this.next = this.fore = a; b = G.n;
    while (a < b) { const c = (a + b) >> 1; if (G.sy[c] <= hi) a = c + 1; else b = c; } this.to = a;
    this.soak(this.R.weather); this.fitted = false; for (let n = 0; n < 3; n++) this.sized[n] = this.sheet[n] ? this.atSize(n, this.sheet[n]) : null; this.tick = this.tick % 250 + 1;
    // who pushes the grass aside in this picture
    for (let n = 0; n < list.length; n++) {
      const e = list[n]; if (e.kind !== 'unit' && e.kind !== 'beast') continue;
      const x = (e.z / HH + e.sx / HW) / 2, y = (e.z / HH - e.sx / HW) / 2, r = e.def.radius || 0.3, big = r > 0.33;
      const vx = e.px === undefined ? 0 : e.x - e.px, vy = e.px === undefined ? 0 : e.y - e.py, v = Math.sqrt(vx * vx + vy * vy), fast = Math.min(1, v * 30); // tiles in a second
      if (e.kind === 'unit') this.clear(e, x, y);
      this.part(x, y, REACH + r * (big ? 1.5 : 1), (big ? 1 : 0.7) * (0.45 + 0.55 * fast), v > 1e-4 && v < 1 ? (vx - vy) / v * 0.707 : 0);
    }
    const life = this.R.life, herd = life && life.game === game && life.live; // the cattle and fowl of the villages (js/life.js) walk through it like everyone
    if (herd) for (let a = 0; a < herd.length; a++) { const all = herd[a].all; for (let b = 0; b < all.length; b++) { const c = all[b]; if (!c.gone && c.goal) this.part(c.x, c.y, REACH + 0.3, c.kind === 'hen' || c.kind === 'peacock' || c.kind === 'peahen' ? 0.4 : 0.8, 0); } }
    // the pushed lean over quickly; the others swing back, a little too far, and come to rest
    const step = Math.min(dt, 0.05); if (dt > 0 && dt < 0.5) { this.slow = this.slow * 0.97 + dt * 30; this.rich = Math.max(0.4, Math.min(1, this.rich + (this.slow > 26 ? -0.004 : this.slow < 20 ? 0.002 : 0))); } // few clumps go or come at a time, so that nobody sees it
    for (let n = 0; n < this.lives; n++) {
      const c = this.live[n], want = this.push[c]; this.push[c] = 0;
      if (want) { this.bend[c] += (want - this.bend[c]) * Math.min(1, step * 11); this.speed[c] = 0; continue; }
      this.speed[c] += (-30 * this.bend[c] - 3.0 * this.speed[c]) * step; this.bend[c] += this.speed[c] * step;
      if (Math.abs(this.bend[c]) < 0.03 && Math.abs(this.speed[c]) < 0.25) { this.bend[c] = this.speed[c] = 0; this.on[c] = 0; this.live[n--] = this.live[--this.lives]; }
    }
    // the wind: a slow wave over every meadow all the time, quicker as it rises; in a storm gusts run over it and lay the grass over before them
    const w = this.R.weather, ease = Math.min(1, dt * 7), wind = w && !w.off ? w.wind : 0, gust = Math.max(0, wind - 0.5) * 1.5; this.blown += Math.min(dt, 0.1) * (0.30 + 0.75 * wind);
    // which picture each clump on the screen shows. state: 0 hidden, 1 standing, 2 half down, 3 flat
    const trod = game.trod, now = game.time, any = trod && trod.v, t = this.blown, sway = m.sway, part = m.part, thin = k < 0.45 ? 0.36 : k < 0.62 ? 0.6 : 2, most = Math.min(thin, this.rich > 0.99 ? 2 : 0.56 * this.rich); // from far off only some of them are drawn
    for (let c = this.from; c < this.to; c++) {
      if (this.hid[c] || G.own[c] > most || G.sx[c] < this.left || G.sx[c] > this.right || !game.exploredAt(G.x[c], G.y[c])) { this.state[c] = 0; continue; } // nothing where the land is still black
      let s = this.last[c]; const thinned = this.over[c] === this.tick ? 1 : 0; if (this.veil[c] !== thinned) { this.veil[c] += (thinned - this.veil[c]) * ease; if (Math.abs(this.veil[c] - thinned) < 0.02) this.veil[c] = thinned; }
      if (game.visibleAt(G.x[c], G.y[c])) { // out of sight nothing is given away: there the grass stays as it was last seen
        let v = any ? trod.level(G.x[c], G.y[c], now) + (G.own[c] - 0.5) * 0.3 : 0; const old = v; if (this.laid && this.laid.length) { const w = this.down(G.x[c], G.y[c], now, c); if (w > 0) v = Math.max(v, w + (G.own[c] - 0.5) * 0.3); } s = v >= DOWN ? 3 : v >= HALF ? 2 : 1; if (s === 3 && v < 2.2 && (G.pick[c] * 53) % 1 < 0.14) s = 2; // in a trampled belt one clump in seven is only bent: stalks still stand in it
        this.last[c] = s; if (s > 1 && v === old) this.lay[c] = trod.wayAt(G.x[c], G.y[c]);
      }
      this.state[c] = s; const way = this.lay[c];
      if (s === 3) this.pic[c] = sway + 2 * part + m.half + way;
      else if (s === 2) this.pic[c] = sway + 2 * part + (way === 0 ? 1 : way === 1 ? 0 : G.pick[c] * 16 & 1);
      else {
        const bend = this.bend[c], a = Math.abs(bend);
        if (a > 0.14) this.pic[c] = sway + (bend < 0 ? 0 : part) + Math.min(part - 1, Math.floor((a - 0.14) / 0.86 * part));
        else {
          const u = t + G.own[c] * 0.18 - G.sx[c] / 330 + G.sy[c] / 520, f = u - Math.floor(u);
          if (gust > 0) { const q = t * 0.4 + G.own[c] * 0.06 - G.sx[c] / 700 + G.sy[c] / 1500, h = q - Math.floor(q); if (h < gust * 0.5) { this.pic[c] = sway + part + (h < gust * 0.22 ? 1 : 0); continue; } }
          this.pic[c] = Math.floor(f * sway);
        }
      }
    }
  }
  // The shadows, on the ground, before anything that stands. In a stand one clump's shadow falls on the next, so not every one is drawn.
  shadows(ctx) {
    if (!this.shown || this.R.k < 0.62 || this.rich < 0.7) return; const G = this.G, m = this.man, was = ctx.imageSmoothingEnabled, V = this.vars; // from far off they are not seen
    for (let c = this.from; c < this.to; c++) { const s = this.state[c]; if (s && G.own[c] <= 0.26 && this.img[G.kind[c]]) this.show(ctx, c, Math.floor(G.pick[c] * V[G.kind[c]]) * m.each + m.shade + s - 1); }
    ctx.imageSmoothingEnabled = was;
  }
  // All clumps that stand behind the line z of the screen and have not been drawn yet; and once more the near half of those somebody is wading through, a little
  // later in the order, so that it lies over his legs.
  upTo(ctx, z) {
    if (!this.shown || (this.next >= this.to && this.fore >= this.to)) return; const G = this.G, m = this.man, lift = m.lift; if ((this.next >= this.to || G.sy[this.next] > z) && (this.fore >= this.to || G.sy[this.fore] + lift > z)) return;
    const V = this.vars, each = m.each, was = ctx.imageSmoothingEnabled, near = m.near;
    const one = (c, q) => { const v = this.veil[c]; if (v) ctx.globalAlpha = 1 - 0.68 * v; this.show(ctx, c, Math.floor(G.pick[c] * V[G.kind[c]]) * each + q); if (v) ctx.globalAlpha = 1; };
    for (; this.next < this.to && G.sy[this.next] <= z; this.next++) { const c = this.next; if (this.state[c] && this.img[G.kind[c]]) one(c, this.pic[c]); }
    for (; this.fore < this.to && G.sy[this.fore] + lift <= z; this.fore++) { const c = this.fore, s = this.state[c]; if (this.on[c] && s && s !== 3 && this.img[G.kind[c]]) one(c, near + this.pic[c]); }
    ctx.imageSmoothingEnabled = was;
  }
}
