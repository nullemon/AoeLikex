// The Boat Yard of an open match: which rivers are broad enough for boats, where a yard fits, the boats built there, fishing, and how the computer uses all this.
// How boats sail, turn, fight and carry men: js/boats.js. What is seen of a shoal: js/dockview.js. Which land has boats: node tools/tests/dock.mjs lands.
// Nobody needs boats to win: every ford and road stays, and where no water is broad enough nobody is offered a yard.
import { UNITS, BUILDINGS, NODES, BUILD_MENU } from './data.js';
import { lies } from './boats.js';
import { T_WATER, T_FORD, mulberry32 } from './map.js';

const boat = (d) => ({ cls: 'boat', boat: 1, turn: 0.4, space: 1, fleet: true, ...d });
// arc: see js/boats.js. fishes: it carries no weapon. The river boats before the age of gunpowder carry bowmen; only the Ghurab has guns.
Object.assign(UNITS, {
  fisher: boat({ name: 'Fishing Boat', art: 'rivferry', long: 2.6, beam: 1, speed: 2.1, hp: 90, atk: 0, range: 1, cooldown: 2, los: 6, pop: 1, cost: { wood: 70 }, time: 20, radius: 0.5, fishes: true, room: 0, holds: 20, crew: 2,
    brief: 'Brings fish to the Boat Yard. Unarmed.', desc: 'Catches fish from the shoals and brings them to the Boat Yard as food. It carries no weapon.' }),
  warboat: boat({ name: 'War Boat', art: 'bachari', age: 2, long: 4.7, beam: 1.6, turn: 0.35, speed: 2.7, hp: 180, atk: 12, armor: 1, range: 6.5, cooldown: 1.7, los: 9, pop: 2, cost: { wood: 110, iron: 30 }, time: 26, radius: 0.6, room: 8, arc: 2, crew: 6, projectile: 'arrow', bonus: { boat: 1.3 },
    brief: 'Fast, with bowmen. Carries 8 men on foot.', desc: 'A long rowing boat with bowmen. Fast. Carries eight men on foot over the water and lands them.' }),
  rivergalbat: boat({ name: 'Galbat', art: 'galbat', age: 3, long: 5.6, beam: 1.9, turn: 0.45, speed: 2.4, hp: 290, atk: 21, armor: 2, range: 7, cooldown: 1.9, los: 9, pop: 3, cost: { wood: 170, iron: 60 }, time: 34, radius: 0.7, space: 1.1, room: 10, arc: 2, crew: 6, projectile: 'arrow', bonus: { boat: 1.3, building: 0.8 },
    brief: 'Sail and oars, strong hull. Carries 10 men.', desc: 'A strong boat with sail and oars and more bowmen. Carries ten men on foot over the water and lands them.' }),
  gunghurab: boat({ name: 'Ghurab', art: 'rivghurab', age: 4, long: 6.3, beam: 1.5, turn: 0.7, speed: 1.8, hp: 480, atk: 50, armor: 3, range: 8.5, blind: 3.2, cooldown: 5, los: 10, pop: 5, cost: { wood: 260, iron: 150 }, time: 50, radius: 0.9, space: 1.4, room: 12, arc: 4, crew: 6, projectile: 'ball', sound: 'cannon', bonus: { building: 2 },
    brief: 'Guns on both sides. Slow to turn.', desc: 'A ship with guns on both sides. Strong against boats and buildings, slow, and helpless against a small boat close by its side.' }),
});
NODES.shoal = { name: 'Shoal of Fish', res: 'fish', amount: 500, wet: true }; // res: a name of its own, so that no villager is ever sent to it
BUILDINGS.dock = {
  name: 'Boat Yard', size: 4, hp: 700, cost: { wood: 120 }, time: 35, los: 6, armor: 1, wharf: true, trains: ['fisher', 'warboat', 'rivergalbat', 'gunghurab'],
  brief: 'Builds boats. Fishing Boats bring food here.', desc: 'Stands half on the bank, half in the water. Builds fishing boats and war boats, and takes in the fish.',
};
for (const d of [UNITS.fisher, UNITS.warboat, UNITS.rivergalbat, UNITS.gunghurab, BUILDINGS.dock]) Object.defineProperty(d, 'brief', { enumerable: false }); // as in js/data.js
if (!BUILD_MENU.includes('dock')) BUILD_MENU.splice(BUILD_MENU.indexOf('vidya'), 0, 'dock');

// ------------------------------------------------------------ the water
// The great rivers of the open match in their full breadth, in tiles, on the lands of 161, 188 and 219. All fords and roads stay; only the crossing is longer, for both sides.
const BROAD = {
  ganges: { Ganges: [10.5, 11, 11.5], Gandak: [8, 8.5, 9] }, narmada: { Narmada: [9, 9.5, 10] }, godavari: { Godavari: [9, 9.5, 10] }, odisha: { Rushikulya: [10.5, 11, 11.5] },
};
export const MARK = 0x0b0a7000; // told apart from the narrower rivers by the stamp of the land, so that games saved before keep theirs
export function broaden(land, key, area, saved) {
  const B = BROAD[key.replace('~', '')], stamp = (land.stamp ^ MARK) >>> 0; if (!B || !land.near || land.old || (saved && saved !== stamp)) return;
  land.stamp = stamp; const n = area < 175 ? 0 : area < 204 ? 1 : 2; land.broad = n + 1; for (const r of land.rivers) if (B[r.name]) r.width = Math.max(r.width, B[r.name][n]);
}

// A backwater: a blind arm of the river towards the hall that lies farther from it, so that both sides walk about equally far to the water. It is dug when everything else has its place, so that no
// mine, no tree within 25 tiles of a hall (20, the ring in which js/regions.js keeps the wood of both even, where there is no fair course else), no road, village or ford is moved for it; farther out it takes a course that fells few trees. Both ways are measured first, woods and rocks and all; where they
// are nearly equal nothing is dug, else some courses are tried and the fairest is kept.
const EVEN = 1.35, HOLD = 9;
export const dig = (map, land, at) => { if (land.broad && !course(map, land, at, 25, 1.5)) course(map, land, at, 20, 99); };
function course(map, land, { kind, shores, track, near }, ring, fair) { // true: done, or nothing to do
  const N = map.size, n = N * N, wood = new Uint8Array(n), stop = Uint8Array.from(map.block), grown = [];
  for (const o of map.nodes) { const k = o.j * N + o.i; stop[k] = 1; if (o.type === 'tree' && !map.starts.some((h) => Math.hypot(h.x - o.i, h.y - o.j) < ring)) wood[k] = 1; else grown.push([o.i, o.j]); }
  for (let k = 0; k < n; k++) if (kind[k] === '#') stop[k] = 1;
  for (const [i, j] of land.huts || []) for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { stop[(j + b) * N + i + a] = 1; grown.push([i + a, j + b]); }
  let sites = []; const measure = (tiles) => { sites = []; const m = Object.create(map, Object.fromEntries(Object.entries({ terrain: Uint8Array.from(map.terrain), block: Uint8Array.from(stop), deep: null, shoal: null, waters: null }).map(([k, value]) => [k, { value, writable: true }]))); // the land as it would be
    for (const [k, w] of tiles) { m.terrain[k] = w ? 2 : 1; if (wood[k]) m.block[k] = 0; } return map.starts.map((h) => { const b = banks({ map: m }, h, 70)[0]; if (b) sites.push([b[1] + 2, b[2] + 2]); return b ? b[0] + 1 : 70; }); };
  const quiet = () => { land.calm = (x, y) => sites.some(([a, b]) => Math.hypot(a - x, b - y) < 13) || (land.arm && land.arm.line.some(([a, b]) => Math.hypot(a - x, b - y) < land.arm.half + 3)); return true; }; // js/flora.js: the buffalo lie elsewhere
  const odds = (w) => Math.max(...w) / Math.min(...w), was = measure([]); if (odds(was) <= EVEN || Math.min(...was) >= 70) return quiet();
  const poor = was.length > 2 ? was.indexOf(Math.max(...was)) : was[0] > was[1] ? 0 : 1, s = map.starts[poor], goal = Math.min(...was), gap = new Float32Array(n).fill(HOLD);
  const hold = (i, j) => { for (let b = -HOLD; b <= HOLD; b++) for (let a = -HOLD; a <= HOLD; a++) { const x = i + a, y = j + b; if (x >= 0 && y >= 0 && x < N && y < N) gap[y * N + x] = Math.min(gap[y * N + x], Math.hypot(a, b)); } };
  for (const [i, j] of grown) hold(i, j);
  for (let k = 0; k < n; k++) { const i = k % N, j = (k - i) / N; if (Math.hypot(i - s.x, j - s.y) < 62 && (track[k] < 1 || kind[k] === '#' || kind[k] === '=' || (map.deck && map.deck[k]) || !map.inside(i, j) || land.towns.some((t) => t.holds(i + 0.5, j + 0.5)))) hold(i, j); }
  const found = []; // the cheapest course to each end
  for (const half of [4, 3.4, 3]) for (let w = 0; w < 48; w++) for (const more of [7, 9, 11, 14, 17]) {
    const a = w * Math.PI / 24, R = goal + more, x1 = s.x + 0.5 + Math.cos(a) * R, y1 = s.y + 0.5 + Math.sin(a) * R; let best = null, least = 1e9; if (!map.inside(Math.floor(x1), Math.floor(y1)) || gap[Math.floor(y1) * N + Math.floor(x1)] < half + 1.8) continue;
    for (const r of land.rivers) if (!r.dry && r.width > 7) for (let q = 1; q < r.line.length; q++) for (const part of [0, 0.5]) {
      const x0 = r.line[q - 1][0] * (1 - part) + r.line[q][0] * part, y0 = r.line[q - 1][1] * (1 - part) + r.line[q][1] * part, l = Math.hypot(x1 - x0, y1 - y0); if (l > 45 || l < 6 || R > Math.hypot(x0 - s.x, y0 - s.y) - 4) continue;
      for (const bend of [0, 0.2, -0.2]) {
        const line = [], mx = (x0 + x1) / 2 - (y1 - y0) * bend, my = (y0 + y1) / 2 + (x1 - x0) * bend; let cost = l + Math.abs(bend) * 10 + (4 - half) * 10;
        for (let t = 0, m = Math.ceil(l / 1.5); t <= m && cost < least; t++) { const u = t / m, x = x0 * (1 - u) ** 2 + 2 * mx * u * (1 - u) + x1 * u * u, y = y0 * (1 - u) ** 2 + 2 * my * u * (1 - u) + y1 * u * u, k = Math.floor(y) * N + Math.floor(x); line.push([x, y]);
          if (!map.inside(Math.floor(x), Math.floor(y)) || gap[k] < half + 1.8) { cost = 1e9; break; } if (t % 2 === 0) for (let b = -5; b <= 5; b++) for (let e = -5; e <= 5; e++) cost += wood[k + b * N + e] * 0.7; }
        if (cost < least) { least = cost; best = { line, half, cost, end: [x1, y1] }; }
      }
    }
    if (best) found.push(best);
  }
  const tilesOf = (c) => { const off = near(c.line, c.half + 3), out = []; for (let k = 0; k < n; k++) if (off[k] <= c.half + 1.2 && '~='.indexOf(kind[k]) < 0) out.push([k, off[k] <= c.half]); return [out, off]; };
  let best = null, least = odds(was); const tried = [];
  for (const c of found.sort((a, b) => a.cost - b.cost)) { if (tried.length >= 10 || least <= 1.2) break; if (tried.some((t) => Math.hypot(t.end[0] - c.end[0], t.end[1] - c.end[1]) < 5)) continue; tried.push(c); const v = odds(measure(tilesOf(c)[0])); if (v < least - 0.05) { least = v; best = c; } }
  if (!best || least > fair) return false; const [tiles, off] = tilesOf(best), gone = new Set();
  for (let k = 0; k < n; k++) if (off[k] < best.half + 3 && kind[k] !== '=') shores[k] = Math.min(shores[k], off[k] - best.half);
  for (const [k, w] of tiles) { kind[k] = w ? '~' : 'd'; map.terrain[k] = w ? 2 : 1; if (wood[k]) gone.add(k); } if (map.shifted) map.shifted();
  map.nodes = map.nodes.filter((o) => !gone.has(o.j * N + o.i)); land.arm = best;
  if (land.plots) land.plots = land.plots.filter(([i, j, w, h]) => { for (let b = 0; b < h; b++) for (let a = 0; a < w; a++) if ('~d'.includes(kind[(j + b) * N + i + a])) return false; return true; });
  measure([]); return quiet();
}

const LEAST = 150, LONG = 22; // tiles of free water, and from end to end: with less a boat could only turn on the spot
// The waters of this land on which boats are worth while. of: for every tile the number of its water, 0 for none. Worked out once; fords part them.
export function waters(map) {
  if (map.waters) return map.waters;
  const N = map.size, F = map.afloat, of = new Uint8Array(N * N), seen = new Uint8Array(N * N), list = [];
  for (let s = 0; s < N * N; s++) if (F[s] && !seen[s]) {
    const q = [s]; seen[s] = 1; let a = 1e9, b = -1e9, c = 1e9, d = -1e9;
    for (const k of q) { const i = k % N, j = (k - i) / N; a = Math.min(a, i - j); b = Math.max(b, i - j); c = Math.min(c, i + j); d = Math.max(d, i + j); for (const m of [k + 1, k - 1, k + N, k - N]) if (F[m] && !seen[m]) { seen[m] = 1; q.push(m); } }
    if (q.length >= LEAST && Math.max(b - a, d - c) >= LONG && list.length < 250) { list.push(q); for (const k of q) of[k] = list.length; }
  }
  // main: the land on which the halls stand, with all its fords; an island in the river is not of it
  const main = new Uint8Array(N * N), o = map.starts && map.starts[0], q = o ? [Math.floor(o.y + 4) * N + Math.floor(o.x + 4)] : []; for (const k of q) main[k] = 1;
  for (const k of q) { const i = k % N; for (const m of [i < N - 1 ? k + 1 : k, i ? k - 1 : k, k + N, k - N]) if (m >= 0 && m < N * N && !main[m] && !map.out[m] && (map.terrain[m] !== T_WATER || (map.deck && map.deck[m]))) { main[m] = 1; q.push(m); } }
  return (map.waters = { of, list, main });
}
export const navigable = (g) => !g.mission && waters(g.map).list.length > 0;

const SIZE = 4, SHUN = 2; // tiles it keeps from a ford
// Which way it looks out over the water. Its pictures: dock (lower right on the screen, +x), dock_l (lower left, +y), dock_u (upper left, -x), dock_r (upper right, -y). A yard keeps the number as `look`.
export const FACES = ['', '_l', '_u', '_r'], OUT = [[1, 0], [0, 1], [-1, 0], [0, -1]];
const outer = (f, i, j) => (f === 0 ? i > 1 : f === 1 ? j > 1 : f === 2 ? i < 2 : j < 2);
// The way it faces here: its two outer rows over the water, the two inner ones on the bank. A bank that runs slantwise leaves a corner over: at least 5 of the 8 outer tiles are water, at most 3 of the inner ones. -1: no way does.
export function facing(map, tx, ty) {
  const N = map.size; let best = -1, most = -9, wet = 0;
  for (let f = 0; f < 4; f++) { let out = 0, inn = 0; for (let j = 0; j < SIZE; j++) for (let i = 0; i < SIZE; i++) if (map.inside(tx + i, ty + j) && map.terrain[(ty + j) * N + tx + i] === T_WATER) outer(f, i, j) ? out++ : inn++; wet = out + inn; if (out >= 5 && inn <= 3 && out - inn > most) { most = out - inn; best = f; } }
  return best >= 0 ? best : wet > 8 ? -2 : -1;
}
// Is there nothing but water from one place to the other? A yard behind a sandbank is of no use to a boat on the far side of it.
function clear(map, x, y, a, b) { const n = Math.ceil(Math.hypot(a - x, b - y) * 3); for (let k = 0; k <= n; k++) { const i = Math.floor(x + ((a - x) * k) / n), j = Math.floor(y + ((b - y) * k) / n); if (map.terrain[j * map.size + i] !== T_WATER) return false; } return true; }
// Does the plot suit a yard, by the land alone? The number of its water, or a reason in words.
function plot(map, tx, ty) {
  const N = map.size, T = map.terrain;
  for (let j = 0; j < SIZE; j++) for (let i = 0; i < SIZE; i++) if (!map.inside(tx + i, ty + j)) return 'The land ends here';
  const f = facing(map, tx, ty); if (f === -2) return 'Too far out: half of it must stand on the bank'; if (f < 0) return 'It must stand on the bank, half over the water';
  for (let j = -SHUN; j < SIZE + SHUN; j++) for (let i = -SHUN; i < SIZE + SHUN; i++) if (map.inside(tx + i, ty + j) && (T[(ty + j) * N + tx + i] === T_FORD || (map.deck && map.deck[(ty + j) * N + tx + i]))) return `Too near the ${T[(ty + j) * N + tx + i] === T_FORD ? 'ford' : 'bridge'}: the way across must stay open`;
  let way = false; for (let j = -1; j <= SIZE; j++) for (let i = -1; i <= SIZE; i++) if (map.inside(tx + i, ty + j) && waters(map).main[(ty + j) * N + tx + i]) way = true;
  if (!way) return 'Nobody can walk there: it is an island';
  const of = waters(map).of, x = tx + 2 + OUT[f][0] * 1.9, y = ty + 2 + OUT[f][1] * 1.9; for (let j = -2; j < SIZE + 2; j++) for (let i = -2; i < SIZE + 2; i++) if (map.inside(tx + i, ty + j) && of[(ty + j) * N + tx + i] && (i < 0 || j < 0 || i >= SIZE || j >= SIZE) && clear(map, x, y, tx + i + 0.5, ty + j + 0.5)) return of[(ty + j) * N + tx + i];
  return 'The water is too narrow for boats here';
}
// Would the yard part the water in two? Looked at in a window round it.
function chokes(map, tx, ty) {
  const N = map.size, R = 6, S = SIZE + 2 * R, wet = (i, j, on) => !map.inside(i, j) || (map.terrain[j * N + i] === T_WATER && !map.block[j * N + i] && !(on && i >= tx && j >= ty && i < tx + SIZE && j < ty + SIZE));
  const parts = (on) => {
    const free = new Uint8Array(S * S); let n = 0; for (let b = 0; b < S; b++) for (let a = 0; a < S; a++) { const i = tx - R + a, j = ty - R + b; let ok = map.inside(i, j); for (let y = -1; y <= 1 && ok; y++) for (let x = -1; x <= 1 && ok; x++) ok = wet(i + x, j + y, on); if (ok) free[b * S + a] = 1; }
    for (let s = 0; s < S * S; s++) if (free[s] === 1) { let size = 0; const q = [s]; free[s] = 2; for (const k of q) { size++; const a = k % S, b = (k - a) / S; for (const [u, v] of [[a + 1, b], [a - 1, b], [a, b + 1], [a, b - 1]]) if (u >= 0 && v >= 0 && u < S && v < S && free[v * S + u] === 1) { free[v * S + u] = 2; q.push(v * S + u); } } if (size > 3) n++; }
    return n;
  };
  const after = parts(true); return after === 0 || after > Math.max(1, parts(false));
}
// What stands in the way of a yard here, in words, or null.
export function yardBar(g, owner, tx, ty) {
  const map = g.map, seen = owner === 0 ? g.players[0].explored : null; if (!navigable(g)) return 'No water here is broad enough for boats';
  let dark = false, thing = null; for (let j = 0; j < SIZE; j++) for (let i = 0; i < SIZE; i++) { const x = tx + i, y = ty + j; if (!map.inside(x, y)) return 'The land ends here'; const k = map.idx(x, y); if (seen && !seen[k]) dark = true; if (map.block[k] || map.occ[k]) thing = g.byId.get(map.occ[k]) || true; }
  if (dark) return 'Nobody has been there yet. Send somebody to look first';
  const p = plot(map, tx, ty); if (typeof p === 'string') return p;
  if (thing) return thing.kind === 'building' ? 'Another building stands there' : thing.type === 'tree' ? 'Trees stand in the way' : thing.type === 'berry' ? 'A fruit grove stands in the way' : 'Something stands in the way';
  let taken = false; g.forUnitsNear(tx + 2, ty + 2, 5.5, (u) => { if (u.def.boat && !u.dead && u.x > tx - 0.6 && u.y > ty - 0.6 && u.x < tx + SIZE + 0.6 && u.y < ty + SIZE + 0.6) taken = true; });
  if (taken) return 'A boat lies there'; if (chokes(map, tx, ty)) return 'It would close the river to boats';
  return null;
}
// For the plan in the hand of the player: may this tile of it be as it is?
export const yardTile = (g, i, j) => { const m = g.map, k = m.inside(i, j) && m.idx(i, j); return k !== false && !m.block[k] && !m.occ[k] && m.terrain[k] !== T_FORD && !(m.deck && m.deck[k]) && !!g.players[0].explored[k]; };

// Every plot on the bank that suits, the nearest on foot from a hall first: [steps, tx, ty, water]. Counted from the open ground within six tiles of its middle, so that no side of the hall is favoured.
function banks(g, s, most) {
  const map = g.map, N = map.size, d = new Float32Array(N * N).fill(-1), row = [], out = [];
  for (let j = s.y - 6; j <= s.y + 6; j++) for (let i = s.x - 6; i <= s.x + 6; i++) if (map.inside(i, j) && map.passable(i, j) && Math.hypot(i - s.x, j - s.y) <= 6) { d[j * N + i] = 0; row.push(j * N + i); }
  for (const k of row) { if (d[k] >= most) break; const i = k % N, j = (k - i) / N; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const m = k + b * N + a; if (d[m] >= 0 || !map.passable(i + a, j + b)) continue; d[m] = d[k] + 0.85; row.push(m); } } // about as far as he walks, slantwise too
  const wet = waters(map).of, near = new Set(), sure = waters(map).plots ||= new Map(); // plots: what the land by itself says of each plot, looked at once for as long as the water stays as it is
  let by = waters(map).by; if (!by) { by = waters(map).by = new Uint8Array(N * N); for (let k = 0; k < N * N; k++) if (wet[k]) { const i = k % N, j = (k - i) / N; for (let b = -4; b <= 4; b += 2) for (let a = -4; a <= 4; a += 2) if (i + a >= 0 && i + a < N && j + b >= 0 && j + b < N) by[(j + b) * N + i + a] = 1; } }
  for (const k of row) { if (!by[k]) continue; const i = k % N, j = (k - i) / N; for (let b = -3; b <= 0; b++) for (let a = -3; a <= 0; a++) near.add((j + b) * N + i + a); }
  for (const s of near) { const tx = s % N, ty = (s - tx) / N; let far = 1e9; for (let j = -1; j <= SIZE; j++) for (let i = -1; i <= SIZE; i++) { const k = (ty + j) * N + tx + i; if (d[k] >= 0) far = Math.min(far, d[k]); } if (far > most) continue; let w = sure.get(s); if (w === undefined) sure.set(s, w = plot(map, tx, ty)); if (typeof w === 'number') out.push([far, tx, ty, w]); }
  return out.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]);
}
export const banksOf = banks; // for the tests

// ------------------------------------------------------------ the fish
// Shoals are laid out once, when a match begins: as many and as far from the bank for one side as for the other, round the plot on the bank nearest to its hall, and some more in the wide water.
// They are no obstacle: boats sail over them, and nothing is built round them.
const NEAR = [7, 10, 13, 16], CLEAR = 5; // tiles from that plot; tiles from shoal to shoal
export function stock(g) {
  const map = g.map, w = waters(map); if (g.mission || !w.list.length) return;
  const N = map.size, rnd = mulberry32(g.seed * 31 + 11), put = [], far = (k) => { const x = k % N + 0.5, y = Math.floor(k / N) + 0.5; return Math.min(1e9, ...put.map(([a, b]) => Math.hypot(a - x, b - y))); };
  const lay = (k) => { put.push([k % N + 0.5, Math.floor(k / N) + 0.5]); g.addNode('shoal', k % N, Math.floor(k / N)); };
  const at = map.starts.map((s) => banks(g, s, 90)[0]).map((b) => b && { x: b[1] + 2, y: b[2] + 2, tiles: w.list[b[3] - 1] });
  if (at.every(Boolean)) for (const r of NEAR) for (const o of at) {
    let best = -1, low = 1e9; for (let t = 0; t < 400; t++) { const k = o.tiles[Math.floor(rnd() * o.tiles.length)], v = Math.abs(Math.hypot(k % N + 0.5 - o.x, Math.floor(k / N) + 0.5 - o.y) - r) + Math.max(0, CLEAR - far(k)) * 3; if (v < low) { low = v; best = k; } }
    lay(best);
  }
  for (const tiles of w.list) for (let n = 0, t = 0; n < Math.min(12, Math.round(tiles.length / 90)) && t < 300; t++) { const k = tiles[Math.floor(rnd() * tiles.length)]; if (far(k) < 9 || at.some((o) => o && Math.hypot(k % N - o.x, Math.floor(k / N) - o.y) < 19)) continue; lay(k); n++; }
}
export const shoalAt = (g, x, y) => { let best = null, bd = 1.5; for (const e of g.ents) if (e.def.wet && !e.dead && g.shown(e)) { const d = Math.hypot(e.x - x, e.y - y); if (d < bd) { bd = d; best = e; } } return best; };

const waterOf = (g, x, y) => { const m = g.map, w = waters(m).of, i = Math.floor(x), j = Math.floor(y); for (let r = 0; r < 4; r++) for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) if (Math.max(Math.abs(a), Math.abs(b)) === r && m.inside(i + a, j + b) && w[(j + b) * m.size + i + a]) return w[(j + b) * m.size + i + a]; return 0; };
// Before the yard: the free water nearest to its outer edge, where a boat comes out and where the catch is handed over.
function slip(g, b) {
  if (b.slip) return b.slip; const m = g.map, F = m.afloat, w = waters(m).of, [ox, oy] = OUT[b.look || 0], x = b.x + ox * 3.2, y = b.y + oy * 3.2; let best = null, low = 1e9;
  for (let j = b.ty - 4; j < b.ty + SIZE + 4; j++) for (let i = b.tx - 4; i < b.tx + SIZE + 4; i++) { const k = j * m.size + i; if (!m.inside(i, j) || !F[k]) continue; const d = Math.hypot(i + 0.5 - x, j + 0.5 - y) + (w[k] ? 0 : 20) + (clear(m, b.x + ox * 1.9, b.y + oy * 1.9, i + 0.5, j + 0.5) ? 0 : 10); if (d < low) { low = d; best = { x: i + 0.5, y: j + 0.5, of: w[k] }; } }
  return (b.slip = best || { x, y, of: 0 });
}
const yards = (g, owner, of) => g.active.filter((b) => b.kind === 'building' && b.def.wharf && b.owner === owner && b.built && !b.dead && (!of || slip(g, b).of === of));
function homeYard(g, u) { let best = null, bd = 1e9; for (const b of yards(g, u.owner, waterOf(g, u.x, u.y))) { const p = slip(g, b), d = Math.hypot(p.x - u.x, p.y - u.y); if (d < bd) { bd = d; best = b; } } return best; }
// The nearest shoal in the water of this boat; one at which two boats lie already counts as farther.
export function nextShoal(g, u, x = u.x, y = u.y, most = 60) {
  const of = waterOf(g, u.x, u.y), at = new Map(); let best = null, bd = most; for (const e of g.active) if (e.def.fishes && e !== u && !e.dead && e.order && e.order.t === 'fish') at.set(e.order.id, (at.get(e.order.id) || 0) + 1);
  for (const e of g.ents) if (e.def.wet && !e.dead && e.amount > 0 && waterOf(g, e.x, e.y) === of && (u.owner || g.exploredAt(e.x, e.y))) { const d = Math.hypot(e.x - x, e.y - y) + Math.max(0, (at.get(e.id) || 0) - 1) * 12; if (d < bd) { bd = d; best = e; } }
  return best;
}
export function cmdFish(g, units, node) { for (const u of units) if (u.def.fishes) { u.order = { t: 'fish', id: node.id, x: node.x, y: node.y }; u.path = null; } }

const NET = 2.1, RATE = 0.8, SCARED = 14; // tiles from its middle to the net; food a second (a villager gathers 0.85, but a boat has a longer way); seconds it stays at the yard after it was struck
const sayTo = (g, u, text, x = u.x, y = u.y) => { if (u.owner === 0 && !(g.time < g.fishT) && !(text === g.fishSaid && g.time < g.fishAgain)) { g.fishT = g.time + 25; g.fishSaid = text; g.fishAgain = g.time + 240; /* the same word at most every four minutes */ g.events.push({ type: 'say', text, x, y }); } };
// To a place on the water. True when it is there, or can come no nearer.
function sailTo(g, u, x, y, near) {
  if (Math.hypot(x - u.x, y - u.y) <= near) { u.path = null; return true; }
  if (u.order.hold > g.time) { g.setAnim(u, 'idle'); return false; }
  if (!u.path) g.pathTo(u, { x, y });
  return false;
}
// One step of a fishing boat at its work: out to the shoal, home when it is full, and home in haste when it is struck.
export function fishing(g, u, o, dt) {
  const go = (x, y, near) => { if (sailTo(g, u, x, y, near)) return true; if (u.path) { g.setAnim(u, 'walk'); if (g.follow(u, dt)) { u.path = null; if (Math.hypot(x - u.x, y - u.y) > near) { o.tries = (o.tries || 0) + 1; o.hold = g.time + 1.5; return o.tries > 4 && Math.hypot(x - u.x, y - u.y) < near + 3; } } } return false; };
  if (u.lastHit > g.time - 3 && !(o.safe > g.time + SCARED - 4)) { o.safe = g.time + SCARED; u.path = null; }
  if (o.safe > g.time || o.home) {
    const b = homeYard(g, u); if (!b) { u.path = null; g.setAnim(u, 'idle'); if (o.home) sayTo(g, u, 'The fishermen have no Boat Yard to bring their catch to'); if (!(u.scan > g.time)) { u.scan = g.time + 5; if (o.safe <= g.time && !o.home) o.safe = 0; } return; }
    const p = slip(g, b), there = go(p.x, p.y, 0.8) || g.dist(u, b) <= 1.6;
    if (there && u.carry) { const n = Math.round(u.carry.n), q = g.players[u.owner]; q.res.food += n; q.got.food += n; u.carry = null; }
    if (there && o.home) { o.home = 0; o.tries = 0; u.path = null; }
    if (there && o.safe > g.time) { u.path = null; g.setAnim(u, 'idle'); }
    return;
  }
  if (u.carry && u.carry.n >= u.def.holds) { o.home = 1; o.tries = 0; u.path = null; return; }
  let t = g.byId.get(o.id);
  if (!t || t.dead || t.amount <= 0 || o.tries > 4) {
    t = nextShoal(g, u, o.x, o.y); o.tries = 0; u.path = null;
    if (!t) { if (u.carry && u.carry.n >= 1) { o.home = 1; return; } u.order = null; sayTo(g, u, 'No more fish in this water'); return; }
    o.id = t.id; o.x = t.x; o.y = t.y;
  }
  // It lies with its bow to the shoal, the net falls NET tiles ahead of its middle; each boat has a side of its own, the first of eight where there is water enough.
  const d = Math.hypot(t.x - u.x, t.y - u.y);
  if (d > NET + (o.close ? 0.8 : 0.3) || (d < NET - 0.9 && !o.close)) {
    if (o.at !== t.id) { o.at = t.id; o.px = t.x; o.py = t.y; o.close = 1; for (let k = 0; k < 8; k++) { const e = u.id * 3 + k, a = e * Math.PI / 4, x = t.x - Math.cos(a) * NET, y = t.y - Math.sin(a) * NET; if (g.map.passableAt(x, y, u.owner + 100) && lies(g.map, u.def, x, y, e % 8)) { o.px = x; o.py = y; o.close = 0; break; } } }
    if (!go(o.px, o.py, 0.25)) return; if (d > NET + 2) { o.tries = 5; return; } o.close = 1; // as near as it can come
  }
  u.path = null; o.tries = 0; if (d > 0.3) g.face(u, t.x - u.x, t.y - u.y); g.setAnim(u, 'net'); if (!u.carry) u.carry = { res: 'food', n: 0 };
  const n = Math.min(RATE * dt, t.amount); t.amount -= n; u.carry.n += n; if (t.amount <= 0) g.kill(t);
}

// Boats that lie still before their own yard are mended there: 4 health a second for each yard, a wood for every 8, not within ten seconds of a blow.
export function mendBoats(g, dt) {
  for (const b of g.active) if (b.def.wharf && b.built && !b.dead && b.kind === 'building') {
    let u = null; g.forUnitsNear(b.x, b.y, 7, (v) => { if (v.def.boat && v.owner === b.owner && !v.dead && v.hp < v.maxHp && !v.path && !(v.lastHit > g.time - 10) && (!u || v.id < u.id)) u = v; });
    const p = g.players[b.owner], n = u && Math.min(4 * dt, u.maxHp - u.hp); if (u && p.res.wood >= n / 8) { u.hp += n; p.res.wood -= n / 8; }
  }
}

// ------------------------------------------------------------ out of the yard
export function launch(g, b, type) {
  const m = g.map, def = UNITS[type], F = m.afloat, w = waters(m).of, p = slip(g, b), r = b.rally, boats = []; g.forUnitsNear(b.x, b.y, 16, (u) => { if (u.def.boat && !u.dead) boats.push(u); });
  let best = null, low = 1e9; for (let j = b.ty - 9; j < b.ty + SIZE + 9; j++) for (let i = b.tx - 9; i < b.tx + SIZE + 9; i++) {
    const k = j * m.size + i; if (!m.inside(i, j) || !F[k] || (p.of && w[k] !== p.of)) continue; const x = i + 0.5, y = j + 0.5;
    let v = Math.hypot(x - p.x, y - p.y) + (r ? Math.min(20, Math.hypot(x - r.x, y - r.y)) * 0.05 : 0); for (const u of boats) v += Math.max(0, (u.def.long + def.long) / 2 - Math.hypot(u.x - x, u.y - y)) * 4; if (v >= low) continue;
    let dir = -1; const out = Math.round(Math.atan2(y - b.y, x - b.x) / (Math.PI / 4)) + 16; for (const e of [2, 6, 0, 1, 7, 3, 5, 4]) if (lies(m, def, x, y, (out + e) % 8)) { dir = (out + e) % 8; break; } if (dir < 0) continue;
    low = v; best = { x, y, dir };
  }
  const at = best || { x: p.x, y: p.y, dir: 0 }, u = g.addUnit(type, b.owner, at.x, at.y); u.dir = at.dir; g.stats[b.owner].raised = (g.stats[b.owner].raised || 0) + 1;
  g.events.push({ type: 'trained', owner: b.owner, x: u.x, y: u.y, unit: type });
  const t = r && r.id ? g.byId.get(r.id) : null;
  if (def.fishes) { const s = t && t.def.wet && !t.dead ? t : nextShoal(g, u, r ? r.x : u.x, r ? r.y : u.y, r ? 25 : 60); if (s && !(r && !t && r.res !== 'fish' && m.passableAt(r.x, r.y, 100))) { cmdFish(g, [u], s); return u; } }
  if (r) { const q = m.nearestPassable(Math.floor(r.x), Math.floor(r.y), 6, b.owner + 100 * def.boat); if (q) g.cmdMove([u], q[0] + 0.5, q[1] + 0.5, !def.fishes); }
  return u;
}

// ------------------------------------------------------------ the computer
// When its town stands, with a barracks, the second age and a few soldiers, a yard has its turn among the buildings (goal() in js/ai.js). Then a few fishing boats, and war boats one at a time:
// they go to and fro before the shoals, come when the yard or a boat is struck, hunt the boats they have seen, and lie at the yard until they are mended. They are paid from what the army leaves over.
// from: seconds; boats, war: how many it keeps; rest: seconds from one war boat to the next
const HELM = { easy: { from: 1150, boats: 2, war: 1, rest: 200 }, standard: { from: 760, boats: 4, war: 3, rest: 90 }, hard: { from: 640, boats: 5, war: 5, rest: 60 } }, FLEET = 0.12; // the most of its people who sail in war boats
const helmOf = (g) => HELM[g.difficulty] || HELM.standard;
export function wantsYard(ai, blds, villagers, soldiers) {
  const g = ai.g; return g.time > helmOf(g).from && !ai.final && villagers >= 12 && soldiers >= 4 && g.players[ai.owner].age >= 2 && !blds.some((b) => b.def.wharf) && blds.some((b) => b.type === 'barracks' && b.built) && navigable(g);
}
const found = new WeakMap();
export function raiseYard(ai, vills) {
  const g = ai.g, me = ai.owner; let list = found.get(ai); if (!list || g.time - list.t > 8) { found.set(ai, { t: g.time, all: banks(g, g.map.starts[me], 65).slice(0, 400) }); return; } // first the banks are looked at, and at the next thought a plot is taken: both at once would halt the game for a moment
  found.delete(ai); const at = list.all.find(([, x, y]) => !yardBar(g, me, x, y)), v = at && ai.builder(vills, at[1] + 2, at[2] + 2);
  if (v) g.placeBuilding(me, 'dock', at[1], at[2], [v]); else ai.full.dock = g.time + 240; // no room: it asks again in five minutes
}
export function helm(ai, blds, army, keep, busy) {
  const g = ai.g, me = ai.owner, c = helmOf(g), p = g.players[me], yard = blds.find((b) => b.def.wharf);
  if (yard) ai.full.yard = 1; else if (ai.full.yard) { ai.full.yard = 0; ai.full.dock = g.time + 240; } // it was lost: not at once a new one
  const fleet = g.active.filter((u) => u.kind === 'unit' && u.owner === me && u.def.fleet && !u.dead); if (!yard && !fleet.length) return;
  for (const u of fleet) if (!u.order && u.def.fishes) { const s = nextShoal(g, u); if (s) cmdFish(g, [u], s); }
  const war = fleet.filter((u) => !u.def.fishes), home = yard && yard.built && slip(g, yard); if (home && war.length) steer(ai, war, fleet, yard, home);
  if (!home || yard.queue.length || busy || ai.final || p.pop >= Math.min(p.popCap, ai.people) - 1) return;
  const pays = (k, more) => Object.keys(UNITS[k].cost).every((r) => p.res[r] >= UNITS[k].cost[r] + more(r)), fish = fleet.length - war.length, can = g.trains(yard).filter((k) => !UNITS[k].fishes);
  if (fish < c.boats && (fish < 2 || war.length) && pays('fisher', () => 60) && g.ents.some((e) => e.def.wet && !e.dead && waterOf(g, e.x, e.y) === home.of)) { g.cmdTrain(yard, 'fisher'); return; }
  const foes = Object.values(ai.known).filter((k) => UNITS[k] && UNITS[k].boat && !UNITS[k].fishes).length, men = war.reduce((n, u) => n + u.def.pop, 0); // known: only what its own people have seen
  if (war.length >= c.war + (c.war > 1 && foes > war.length ? 1 : 0) || army.length < 8 || g.time < (ai.full.war || 0)) return;
  const k = [...can].reverse().find((k) => men + UNITS[k].pop <= ai.people * FLEET && pays(k, (r) => Math.max(60, keep[r] || 0))); if (k) { g.cmdTrain(yard, k); ai.full.war = g.time + c.rest; }
}
function steer(ai, war, fleet, yard, home) {
  const g = ai.g, me = ai.owner, whole = war.filter((u) => u.hp > u.maxHp * 0.8 || (u.hp > u.maxHp * 0.4 && u.order)), struck = [...fleet, yard].find((e) => e.lastHit > g.time - 6);
  for (const u of war) if (!whole.includes(u) && Math.hypot(u.x - home.x, u.y - home.y) > 5 && !(u.order && u.order.t === 'move' && !u.order.amove)) g.cmdMove([u], home.x, home.y, false); // home, to be mended
  const free = whole.filter((u) => !u.order || u.order.t !== 'attack'); if (!free.length) return;
  if (struck && !(struck.def.fleet && !struck.def.fishes)) { for (const u of free) if (Math.hypot(u.x - struck.x, u.y - struck.y) > 7 && !(u.order && u.order.help === struck.id)) { const q = struck === yard ? home : struck; g.cmdMove([u], q.x, q.y, true); if (u.order) u.order.help = struck.id; } return; }
  const prey = (u) => { let best = null, bd = 45; for (const id in ai.known) { const e = g.byId.get(+id); if (!e || e.dead || !e.def.boat || waterOf(g, e.x, e.y) !== home.of) continue; const d = Math.hypot(e.x - u.x, e.y - u.y); if ((e.def.fishes || whole.length > 1) && d < bd) { bd = d; best = e; } }
    if (!best && whole.length > 1) best = g.active.find((e) => e.def.wharf && g.foe(me, e.owner) && !e.dead && Math.hypot(e.x - u.x, e.y - u.y) < 14) || null; return best; };
  for (const u of free) { const t = prey(u); if (t) g.cmdAttack([u], t);
    else if (!u.order) { const near = g.ents.filter((e) => e.def.wet && !e.dead && Math.hypot(e.x - home.x, e.y - home.y) < 26 && waterOf(g, e.x, e.y) === home.of), to = near.length && Math.hypot(u.x - home.x, u.y - home.y) < 8 ? near[(u.id + Math.floor(g.time / 20)) % near.length] : home; if (Math.hypot(u.x - to.x, u.y - to.y) > 5) g.cmdMove([u], to.x, to.y, true); } }
}
