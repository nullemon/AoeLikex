// Maps that players have made themselves (js/mapmaker.js): how such a map is written down, checked, kept in the browser, and turned into the land of a match.
// Nothing here touches the page, so that tests can use it without a browser. A map comes from strangers as a file: read() takes nothing over that it does not know,
// and gives a plain copy; its name is only ever shown as text.
//   ownMaps() -> [{ id, name, size, sides, picture, at }]      ownMap(id) -> the map as data, or null      new Game({ ownMap: data })
import { shape, T_GRASS, T_DIRT, T_WATER, T_FORD } from './map.js';
import { relief } from './lands.js';
import { REGIONS } from './regions.js';
import { PICS } from './grove.js';
import { TREES } from './trees.js';
import { BUILDINGS } from './data.js';
import { KINDS, unseen, LONGEST, tilesOf, covers, middle, fit, lay as layBridges } from './bridges.js';

export const WHAT = 'age-of-india-map', VERSION = 2, SIZES = [161, 188, 219], SIDES = 4;
// ---- the signs
export const GROUND = '.esf^#~='; // grass, dry earth, sand, forest floor, stony slope, rock (nobody can walk there), deep water, ford
export const GRASS = 0, EARTH = 1, SAND = 2, LITTER = 3, SLOPE = 4, ROCK = 5, WATER = 6, FORD = 7;
// what stands on a tile. 1 to 3: goods; from 4 on: trees, which are all wood. New kinds only at the end: files know them by their place.
export const WOOD = ['sal', 'teak', 'mango', 'jamun', 'jackfruit', 'neem', 'tamarind', 'babul', 'shisham', 'arjuna', 'kadamba', 'semal', 'palash', 'amaltas', 'ashoka', 'bamboo', 'banana', 'palmyra', 'coconut', 'date', 'areca', 'deodar', 'chir', 'deadtree', 'hollow', 'vines'];
export const NAMES = { sal: 'Sal', teak: 'Teak', mango: 'Mango', jamun: 'Jamun', jackfruit: 'Jackfruit', neem: 'Neem', tamarind: 'Tamarind', babul: 'Babul', shisham: 'Shisham', arjuna: 'Arjuna', kadamba: 'Kadamba', semal: 'Semal', palash: 'Palash', amaltas: 'Amaltas', ashoka: 'Ashoka', bamboo: 'Bamboo', banana: 'Banana', palmyra: 'Palmyra', coconut: 'Coconut', date: 'Date palm', areca: 'Areca palm', deodar: 'Deodar', chir: 'Chir pine', deadtree: 'Dead tree', hollow: 'Hollow tree', vines: 'Old with vines' };
export const NONE = 0, STONE = 1, GOLD = 2, FRUIT = 3, TREE = 4, TYPES = [null, 'stone', 'iron', 'berry'];
const CODES = '-SGF' + 'abcdefghijklmnopqrstuvwxyzABCDE'.slice(0, WOOD.length);
export const typeOf = (t) => (t >= TREE ? 'tree' : TYPES[t]);
// Sights: only for the eye. Nobody can fell the holy trees, and the animals here are nobody's food.
export const HOLY = ['banyan', 'peepal', 'khejri'], SIGHTS = ['well', 'cart', 'haystack', 'pond', 'cow', 'cow3', 'buffalo', 'peafan', 'peacocks', 'langur', 'buck', 'goat', ...HOLY], STILL = new Set(['well', 'cart', 'haystack', 'pond', ...HOLY]);
export const HERDS = { deer: ['chital', 'hind', 'hind', 'hind'], sheep: ['sheep_a', 'sheep_b'] }; // these may be hunted (js/herds.js)
const FIRST_HOUSES = ['house', 'tower', 'wall']; // all that the first version of the maps knew. A map that holds nothing newer is still written as that version, so that every game can open it
export const HOUSES = [...FIRST_HOUSES, 'gate_x', 'gate_y', 'fence', 'fence_gate_x', 'fence_gate_y', 'smithy', 'arogya', 'sarai', 'fort']; // ready buildings of a side; the rest house (sarai) belongs to nobody
export const footOf = (name) => { const d = BUILDINGS[name]; return [d.w || d.size, d.h || d.size]; }; // tiles along both sides
export const isRow = (name) => name === 'wall' || name === 'fence', isGate = (name) => name.includes('gate_');
export const MOST = { trees: 14000, goods: 1200, sights: 300, herds: 60, plots: 150, huts: 160, buildings: 400, roads: 60, points: 400, bridges: 24, forts: 3 }; // more than this no file may hold
export const FULL = { trees: 8000, goods: 500 }; // more than this may run slowly
const CROPS = 3, ROOM = 3; // ROOM: tiles round a start place that are always free: the hall and its first people

const round = (v) => Math.round(v * 100) / 100;
const hash = (a, b, c) => { let h = Math.imul(a * 374761393 + b * 668265263 + c * 1442695041, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

// ---- the map while it is being worked on: a number for each tile of the square grid (as in js/map.js), and lists
export class Sketch {
  constructor(size, country = 'ganges', name = 'My map') {
    const { W, H, N } = shape(size, false); Object.assign(this, { size, W, H, N, country, name });
    this.ground = new Uint8Array(N * N); this.thing = new Uint8Array(N * N); // GROUND, and what stands there
    this.starts = []; this.plots = []; this.roads = []; this.sights = []; this.herds = []; this.huts = []; this.buildings = []; this.bridges = [];
  }
  inside(i, j) { const { N } = this; return i >= 0 && j >= 0 && i < N && j < N && Math.abs(i + j + 1 - N) <= this.H && Math.abs(i - j) <= this.W; }
  inner(i, j) { return this.inside(i, j) && Math.abs(i - j) < this.W - 1 && Math.abs(i + j + 1 - this.N) < this.H - 1; } // not at the very edge, where nothing should stand
  over(i, j) { return this.bridges.some((b) => covers(b, i, j)); } // on a bridge (js/bridges.js)
  open(i, j) { return this.inside(i, j) && (this.ground[j * this.N + i] !== WATER || this.over(i, j)) && this.ground[j * this.N + i] !== ROCK; } // people can walk there, but for trees and the like
  *tiles() { const { N } = this; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (this.inside(i, j)) yield j * N + i; }
}
export const LISTS = ['starts', 'plots', 'roads', 'sights', 'herds', 'huts', 'buildings', 'bridges'];

// ---- writing and reading. A map as data is what stands in the file: { what, v, name, size, country, ground, things, starts, ... }, the tiles row by row in runs (a sign and how often, base 36)
const runs = (signs) => { const out = []; let was = '', n = 0; for (const c of signs) { if (c === was) { n++; continue; } if (was) out.push(was + (n > 1 ? n.toString(36) : '')); was = c; n = 1; } out.push(was + (n > 1 ? n.toString(36) : '')); return out.join(' '); };
export function write(s) {
  const g = [], t = []; for (const k of s.tiles()) { g.push(GROUND[s.ground[k]]); t.push(CODES[s.thing[k]]); }
  const newer = s.bridges.length || s.buildings.some((b) => !FIRST_HOUSES.includes(b[0])), lists = LISTS.filter((k) => k !== 'bridges' || s.bridges.length);
  return { what: WHAT, v: newer ? VERSION : 1, name: s.name, size: s.size, country: s.country, ground: runs(g), things: runs(t), ...JSON.parse(JSON.stringify(Object.fromEntries(lists.map((k) => [k, s[k]])))) };
}
const no = (why) => { throw new Error(why); };
const whole = (v, lo, hi) => Number.isInteger(v) && v >= lo && v <= hi;
export const cleanName = (v) => (typeof v === 'string' ? v : '').normalize('NFC').replace(/[\p{C}\p{Zl}\p{Zp}<>&"'`\\]/gu, ' ').replace(/\s+/g, ' ').trim().slice(0, 40).trim() || 'My map';
// Strict: whatever is not exactly as this version writes it is refused, in words a player understands. what: a text or data. Gives a Sketch.
export function read(what) {
  let d = what; if (typeof what === 'string') { if (what.length > 900000) no('The file is too large for a map.'); try { d = JSON.parse(what); } catch (e) { no('This file is not a map of Legends of India.'); } }
  if (!d || typeof d !== 'object' || Array.isArray(d) || d.what !== WHAT) no('This file is not a map of Legends of India.');
  if (!whole(d.v, 1, 1e6)) no('This file is not a map of Legends of India.'); if (d.v > VERSION) no('This map was made with a newer version of the game.');
  if (!SIZES.includes(d.size)) no('The size of this map is not one the game knows.');
  if (typeof d.country !== 'string' || !Object.hasOwn(REGIONS, d.country)) no('The country of this map is not one the game knows.');
  const s = new Sketch(d.size, d.country, cleanName(d.name)), all = [...s.tiles()], damaged = 'This map is damaged and cannot be opened.';
  for (const [text, signs, into] of [[d.ground, GROUND, s.ground], [d.things, CODES, s.thing]]) {
    if (typeof text !== 'string' || text.length > 400000) no(damaged); let at = 0;
    for (const run of text.split(' ')) {
      const m = /^(\S)([0-9a-z]{0,4})$/.exec(run), v = m ? signs.indexOf(m[1]) : -1, n = m && m[2] ? parseInt(m[2], 36) : 1; if (v < 0 || n < 1 || at + n > all.length) no(damaged);
      if (v) for (let q = 0; q < n; q++) into[all[at + q]] = v; at += n;
    }
    if (at !== all.length) no(damaged);
  }
  let trees = 0, goods = 0; for (const k of all) { const t = s.thing[k]; if (t >= TREE) trees++; else if (t) goods++; if (t && s.ground[k] >= WATER) s.thing[k] = 0; } if (trees > MOST.trees || goods > MOST.goods) no('There are too many trees or goods on this map.');
  const { N } = s, tile = (i, j) => whole(i, 0, N - 1) && whole(j, 0, N - 1) && s.inside(i, j), spot = (x, y) => Number.isFinite(x) && Number.isFinite(y) && s.inside(Math.floor(x), Math.floor(y));
  const list = (key, most, fit) => { const l = d[key] === undefined ? [] : d[key]; if (!Array.isArray(l) || l.length > most) no(damaged); s[key] = l.map((q) => (Array.isArray(q) && fit(q)) || no(damaged)); };
  list('starts', SIDES, ([i, j, ...r]) => !r.length && tile(i, j) && s.inner(i, j) && [i, j]);
  list('plots', MOST.plots, ([x, y, w, h, c, ...r]) => !r.length && tile(x, y) && whole(w, 2, 9) && whole(h, 2, 9) && tile(x + w - 1, y + h - 1) && whole(c, 0, CROPS - 1) && [x, y, w, h, c]);
  list('roads', MOST.roads, (r) => r.length > 1 && r.length <= MOST.points && r.every((p) => Array.isArray(p) && p.length === 2 && spot(...p)) && r.map(([x, y]) => [round(x), round(y)]));
  list('sights', MOST.sights, ([name, x, y, ...r]) => !r.length && SIGHTS.includes(name) && spot(x, y) && [name, round(x), round(y)]);
  list('herds', MOST.herds, ([name, x, y, ...r]) => !r.length && typeof name === 'string' && Object.hasOwn(HERDS, name) && spot(x, y) && [name, round(x), round(y)]);
  list('huts', MOST.huts, ([i, j, look, ...r]) => !r.length && tile(i, j) && tile(i + 1, j + 1) && whole(look, 0, 23) && [i, j, look]);
  list('buildings', MOST.buildings, ([name, side, i, j, ...r]) => !r.length && HOUSES.includes(name) && whole(side, 0, SIDES - 1) && tile(i, j) && footOf(name).every((_, n, f) => tile(i + f[0] - 1, j + f[1] - 1)) && [name, side, i, j]);
  list('bridges', MOST.bridges, ([kind, x, y, dir, long, ...r]) => !r.length && KINDS.includes(kind) && (dir === 'x' || dir === 'y') && whole(long, 6, LONGEST) && long % 2 === 0 && whole(x, 0, N) && whole(y, 0, N) && [...tilesOf([kind, x, y, dir, long])].every(([i, j]) => tile(i, j)) && [kind, x, y, dir, long]);
  return s;
}

// ---- which picture a tree has: the same on every visit, in the builder and in the match, whatever grows beside it
const OLD = { shisham: 0 }, pics = {};
export function picture(kind, i, j) {
  const all = (pics[kind] ||= PICS.map((n, k) => [TREES[n], k]).filter(([t]) => t && t.kind === kind && t.block).map(([, k]) => k)); if (!all.length) return 9 + (OLD[kind] || 0); // no picture: a neem
  let q = Math.floor(hash(i, j, 5) * all.length); if (all.length > 1 && q === Math.floor(hash(i - 1, j - 1, 5) * all.length) && hash(i, j, 6) < 0.6) q = (q + 1) % all.length; return all[q];
}
const NEAR = { ber: 'babul', sapling: 'neem', undergrowth: 'neem', banyan: 'neem', peepal: 'neem', khejri: 'babul' }, FIRST = ['sal', 'banyan', 'palmyra', 'mango', 'sal', 'banyan', 'bamboo', 'bamboo', 'peepal', 'neem', 'palash', 'date', 'coconut', 'ashoka', 'palash'];
export const kindOf = (pic) => { const k = TREES[PICS[pic]] ? TREES[PICS[pic]].kind : FIRST[pic] || 'neem', at = WOOD.indexOf(NEAR[k] || k); return at < 0 ? WOOD.indexOf('neem') : at; }; // of a picture: its place in WOOD
export const holyPicture = (kind, x, y) => { const all = Object.keys(TREES).filter((n) => TREES[n].kind === kind); return all[Math.floor(hash(Math.floor(x), Math.floor(y), 9) * all.length)]; };
const LOW = PICS.map((n, k) => k).filter((k) => TREES[PICS[k]] && !TREES[PICS[k]].block && TREES[PICS[k]].size !== 'log');
// Ferns and bushes at the feet of the trees of a wood, where one can see them.
export function undergrowth(s, i, j) {
  const { N, thing } = s, at = (a, b) => s.inside(a, b) && thing[b * N + a] >= TREE; if (!at(i, j) || !LOW.length) return null; let close = 0; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) if ((a || b) && at(i + a, j + b)) close++; if (close < 3) return null;
  const front = !at(i + 1, j + 1) || !at(i + 1, j) || !at(i, j + 1); if (hash(i, j, 18) > (front ? 0.34 : 0.08)) return null;
  return { k: LOW[Math.floor(hash(Math.floor(i / 9), Math.floor(j / 9), 19) * LOW.length)], i, j, x: i + 0.62 + hash(i, j, 21) * 0.34, y: j + 0.62 + hash(i, j, 22) * 0.34 };
}

// ---- from the sketch to the land the game and its painters know
const KIND = ['.', '.', 'd', 'f', '^', '#', '~', '='], BED = [T_GRASS, T_DIRT, T_DIRT, T_GRASS, T_GRASS, T_GRASS, T_WATER, T_FORD]; // signs of js/lands.js
export const PEAK = 5.4; // the greatest height a hill can have here: a hill grows by 0.6 with every tile from its foot
const heightAt = (deep, sign) => (sign === '#' ? 0.6 * Math.min(9, deep) : 0);
// kind and height of every tile in a square of M x M tiles whose corner is (x0, y0): the whole land, or the part round a change
export function country(s, x0, y0, M) {
  const { N, ground } = s, kind = new Array(M * M), high = new Float32Array(M * M), far = new Float32Array(M * M);
  for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { // beyond the edge the land goes on as it is at the edge
    const a = i + x0, b = j + y0, q = Math.max(-s.H, Math.min(s.H, a + b + 1 - N)), d = Math.max(-s.W, Math.min(s.W, a - b)), u = Math.max(0, Math.min(N - 1, (q + d + N - 1) >> 1)), v = Math.max(0, Math.min(N - 1, (q - d + N - 1) >> 1));
    const m = j * M + i; kind[m] = KIND[ground[s.inside(a, b) ? b * N + a : v * N + u]]; far[m] = kind[m] === '#' ? 99 : 0;
  }
  const step = (i, j, p, q) => { if (p >= 0 && q >= 0 && p < M && q < M) far[j * M + i] = Math.min(far[j * M + i], far[q * M + p] + (p !== i && q !== j ? 1.414 : 1)); };
  for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { step(i, j, i - 1, j); step(i, j, i, j - 1); step(i, j, i - 1, j - 1); step(i, j, i + 1, j - 1); }
  for (let j = M - 1; j >= 0; j--) for (let i = M - 1; i >= 0; i--) { step(i, j, i + 1, j); step(i, j, i, j + 1); step(i, j, i + 1, j + 1); step(i, j, i - 1, j + 1); }
  for (let m = 0; m < M * M; m++) high[m] = heightAt(far[m], kind[m]);
  return { kind, high };
}
export const terrainOf = (g) => BED[g];
// The colours and the climate of a region, without its rivers and hills.
export const lookOf = (key) => { const R = REGIONS[key] || REGIONS.ganges; return { woods: R.woods, soil: R.soil, inland: R.inland }; };

const stamp = (d) => { let h = 7; for (const c of JSON.stringify([d.size, d.ground, d.things, d.starts, d.sights, d.huts, ...(d.bridges ? [d.bridges] : [])])) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h || 1; };
// data: as ownMap() gives it. The land for js/map.js. It is checked once more, whoever hands it in.
export function ownLand(data) {
  const s = read(data), own = write(s), land = { key: 'own', own, open: true, real: true, W: s.W, H: s.H, N: s.N, title: s.name, ...lookOf(s.country), near: Math.round(s.size * 0.75), peak: PEAK, stamp: stamp(own), starts: s.starts.map((p) => [...p]), rivers: [], highways: [], roads: s.roads, plots: s.plots, sights: [], huts: s.huts, beasts: s.herds, wild: s.sights.filter((q) => WILD.has(q[0])), buildings: s.buildings };
  land.keep = () => true; // js/flora.js puts nothing here of its own
  land.graze = graze; land.lay = (map) => lay(map, s, land);
  return land;
}
export const WILD = new Set(['langur', 'buck', 'goat']); // they have no still picture: js/life.js alone knows them
export const marksOf = (s) => [
  ...s.huts.map(([x, y, look]) => ({ name: 'hut', x: x + 1, y: y + 1, tx: x, ty: y, look, still: true })),
  ...s.sights.filter((q) => !WILD.has(q[0])).map(([name, x, y]) => (HOLY.includes(name) ? { name: holyPicture(name, x, y), x, y, still: true, holy: true } : { name, x, y, still: STILL.has(name) })),
].sort((a, b) => a.x + a.y - b.x - b.y);
export const fieldsOf = (s) => s.plots.map(([x, y, w, h, crop]) => { const q = Math.imul(x * 7349 + y * 9151, 2654435761) >>> 0; return { x, y, w, h, crop, cut: q >>> 9 & 3, at: q >>> 13 & 3, turn: q >>> 17 & 1 }; });

function lay(map, s, land) {
  const { N } = s, T = map.terrain, starts = s.starts.length ? s.starts : [[N >> 1, N >> 1]]; map.starts = starts.map(([x, y]) => ({ x, y })); if (map.starts.length < 2) map.starts.push({ ...map.starts[0] });
  for (const [x, y] of s.starts) for (let b = -ROOM; b <= ROOM + 1; b++) for (let a = -ROOM; a <= ROOM + 1; a++) if (s.inside(x + a, y + b)) { const k = (y + b) * N + x + a; if (s.ground[k] >= ROCK) s.ground[k] = GRASS; s.thing[k] = NONE; }
  for (const [name, , x, y] of s.buildings) for (let q = 0, [w, h] = footOf(name); q < w * h; q++) { const k = (y + Math.floor(q / w)) * N + x + q % w; s.thing[k] = NONE; if (s.ground[k] >= ROCK) s.ground[k] = GRASS; } // whatever a file says, they stand on firm, free ground
  for (const b of s.bridges) for (const [i, j] of tilesOf(b)) { const k = j * N + i; s.thing[k] = NONE; if (s.ground[k] === ROCK) s.ground[k] = GRASS; else if (s.ground[k] === WATER && unseen[b[0]]) s.ground[k] = FORD; } // without its picture a bridge is a ford
  const { kind, high } = country(s, 0, 0, N); land.read = () => ({ kind, high });
  const tree = new Uint8Array(N * N), under = [], litter = map.litter = new Uint8Array(N * N);
  for (const k of s.tiles()) {
    const i = k % N, j = (k - i) / N, t = s.thing[k]; T[k] = BED[s.ground[k]]; map.variant[k] = Math.floor(hash(i, j, 3) * 256); if (s.ground[k] === LITTER) litter[k] = 1; if (!t) continue;
    map.nodes.push({ type: typeOf(t), i, j }); if (t >= TREE) { tree[k] = picture(WOOD[t - TREE], i, j); const u = undergrowth(s, i, j); if (u) under.push(u); }
  }
  relief(land, map); for (let k = 0; k < N * N; k++) if (map.steep[k] && !map.out[k]) map.block[k]++;
  const spans = s.bridges.filter((b) => !unseen[b[0]]); if (spans.length) layBridges(map, spans); map.fords = fordsOf(s).concat(s.bridges.map(middle).map((m) => ({ ...m, f: m.x - m.y }))); under.sort((a, b) => a.x + a.y - b.x - b.y); const marks = marksOf(s);
  map.flora = { tree, under, used: usedBy(tree, under, marks), marks, fields: fieldsOf(s) };
}
export const usedBy = (tree, under, marks) => [...new Set([...new Set([...tree].filter(Boolean)), ...under.map((u) => u.k)])].map((k) => PICS[k]).concat(marks.filter((m) => m.holy).map((m) => m.name));
function fordsOf(s) { // the middle of each crossing
  const { N } = s, seen = new Uint8Array(N * N), out = [];
  for (const k of s.tiles()) if (s.ground[k] === FORD && !seen[k]) { const list = [k]; seen[k] = 1; let x = 0, y = 0; for (let n = 0; n < list.length; n++) { const q = list[n], i = q % N, j = (q - i) / N; x += i + 0.5; y += j + 0.5; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (s.inside(i + a, j + b)) { const m = (j + b) * N + i + a; if (s.ground[m] === FORD && !seen[m]) { seen[m] = 1; list.push(m); } } } out.push({ x: x / list.length, y: y / list.length, f: (x - y) / list.length }); }
  return out;
}

// The animals and buildings of the map, at the beginning of a match (js/game.js). sides: how many kingdoms there are.
export function settle(game) {
  const { land } = game.map, sides = Math.min(game.players.length, land.starts.length);
  for (const [type, side, i, j] of land.buildings) { // what has no pictures yet is left out (js/standins.js)
    const inn = BUILDINGS[type].inn, [w, h] = footOf(type); if ((inn || side < sides) && !BUILDINGS[type].unseen && [...Array(w * h)].every((_, n) => game.map.areaFree(i + n % w, j + Math.floor(n / w), 1))) game.addBuilding(type, inn ? -1 : side, i, j, true);
  }
}
export function graze(game) {
  const herds = game.herds; for (const [name, x, y] of game.map.land.beasts) { const herd = game.nextId; for (const [type, px, py] of flock(name, x, y)) if (herds.free(Math.floor(px), Math.floor(py))) herds.add(type, px, py, herd, x, y); }
}
export const flock = (name, x, y) => HERDS[name].map((type, n) => { const a = hash(Math.floor(x * 4), Math.floor(y * 4), n) * 6.283, r = n ? 0.8 + 0.35 * n : 0; return [type, x + Math.cos(a + n * 2.1) * r, y + Math.sin(a + n * 2.1) * r]; });

// ---- a region of the game as the beginning of an own map: the finished land of an open match, taken over tile by tile
export function fromGame(map, key, beasts = []) {
  const s = new Sketch(map.area, key, map.land.title.split(',')[0]), { N } = s, { kind } = map.land.read(), F = map.flora;
  for (const k of s.tiles()) { const c = kind[k]; s.ground[k] = c === '#' ? ROCK : c === '^' ? SLOPE : c === '~' ? WATER : c === '=' ? FORD : c === 'd' ? SAND : map.terrain[k] === T_DIRT ? EARTH : GRASS; }
  for (const o of map.nodes) { const k = o.j * N + o.i; if (s.inside(o.i, o.j)) s.thing[k] = o.type === 'tree' ? TREE + kindOf(F.tree[k]) : TYPES.indexOf(o.type); }
  s.bridges = map.bridges.map((b) => [...b]); s.starts = map.starts.map((p) => [p.x, p.y]); s.plots = F.fields.map((f) => [Math.round(f.x), Math.round(f.y), f.w, f.h, f.crop]).filter(([x, y, w, h]) => w > 1 && h > 1 && w < 10 && h < 10 && s.inside(x, y) && s.inside(x + w - 1, y + h - 1)).slice(0, MOST.plots); /* a field of the wide country can lie half a tile off: a map keeps whole tiles */
  const thin = (r) => { const p = r.filter((q, n) => s.inside(Math.floor(q[0]), Math.floor(q[1])) && (n % 2 === 0 || r.length < 20 || n === r.length - 1)); return p.slice(0, MOST.points).map(([x, y]) => [round(x), round(y)]); };
  s.roads = (map.land.roads || []).slice(0, MOST.roads).map(thin).filter((r) => r.length > 1); s.huts = (map.land.huts || []).filter(([x, y]) => s.inside(x, y) && s.inside(x + 1, y + 1)).slice(0, MOST.huts).map(([x, y, l]) => [x, y, l || 0]);
  for (const m of F.marks) { const tree = TREES[m.name], name = m.holy && tree ? tree.kind : m.name === 'cow2' ? 'cow' : m.name; if (SIGHTS.includes(name) && s.inside(Math.floor(m.x), Math.floor(m.y))) s.sights.push([name, round(m.x), round(m.y)]); }
  const seen = new Set(); for (const e of beasts) if (e.kind === 'beast' && !seen.has(e.herd)) { seen.add(e.herd); s.herds.push([e.type.startsWith('sheep') ? 'sheep' : 'deer', round(e.hx), round(e.hy)]); }
  return s;
}

// ---- is it a good place to play? Everything is counted by the way on foot. Gives [{ bad, text, x, y }]: bad ones make a match impossible or unfair, the others are only advice.
const NEED = { tree: [22, 40, 'wood'], berry: [17, 6, 'food (a fruit grove)'], stone: [20, 3, 'stone'], iron: [20, 3, 'gold'] }; // how near, how many
export function steps(s, from, through) { // on foot from a place; through: what stands on the tiles is no hindrance
  const { N } = s, d = new Float32Array(N * N).fill(1e9), shelf = [[]], solid = new Set(s.huts.flatMap(([x, y]) => [0, 1, N, N + 1].map((q) => y * N + x + q))), ok = (i, j) => s.open(i, j) && (through || (!s.thing[j * N + i] && !solid.has(j * N + i)));
  for (let b = -ROOM; b <= ROOM; b++) for (let a = -ROOM; a <= ROOM; a++) { const i = from[0] + a, j = from[1] + b; if (ok(i, j)) { d[j * N + i] = 0; shelf[0].push(j * N + i); } }
  for (let q = 0; q < shelf.length; q++) for (const k of shelf[q] || []) { if (Math.floor(d[k] * 2) !== q) continue; const i = k % N, j = (k - i) / N; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { if ((!a && !b) || !ok(i + a, j + b) || (a && b && (!ok(i + a, j) || !ok(i, j + b)))) continue; const m = k + b * N + a, v = d[k] + (a && b ? 1.414 : 1); if (v < d[m]) { d[m] = v; (shelf[Math.floor(v * 2)] ??= []).push(m); } } }
  return d;
}
const reached = (s, d, k) => { const { N } = s; let best = 1e9; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) best = Math.min(best, d[k + b * N + a] ?? 1e9); return best; };
export function goodsNear(s, start, d = steps(s, start)) { // { tree, berry, stone, iron }: how many within reach. Trees behind trees are reached when the first are felled.
  const { N } = s, out = { tree: 0, berry: 0, stone: 0, iron: 0 }, [x, y] = start, R = 24;
  for (let j = y - R; j <= y + R; j++) for (let i = x - R; i <= x + R; i++) { if (!s.inside(i, j)) continue; const k = j * N + i, type = typeOf(s.thing[k]); if (!type || Math.hypot(i - x, j - y) > NEED[type][0]) continue; if (type === 'tree' ? s.open(i, j) : reached(s, d, k) <= NEED[type][0] * 1.6) out[type]++; }
  return out;
}
export const roomNear = (s, [x, y], R = 12) => { let n = 0, all = 0; for (let j = y - R; j <= y + R; j++) for (let i = x - R; i <= x + R; i++) if (Math.hypot(i - x, j - y) <= R) { all++; if (s.open(i, j) && s.ground[j * s.N + i] !== FORD && !s.thing[j * s.N + i]) n++; } return n / all; };
// ---- bridges on a map that is being made
const footing = (s, but) => (i, j) => (!s.inner(i, j) || s.ground[j * s.N + i] === ROCK || s.bridges.some((b) => b !== but && covers(b, i, j)) ? 'no' : s.ground[j * s.N + i] >= WATER ? 'wet' : 'dry');
export function bridgeAt(s, kind, x, y, dirs) { // from bank to bank over the water at (x, y), or null
  const b = fit(kind, x, y, footing(s), dirs); return b && ![...tilesOf(b)].some(([i, j]) => s.starts.some((p) => Math.hypot(p[0] - i, p[1] - j) < 5.5)) ? b : null;
}
// The ground has been painted over: a bridge that no longer leads from bank to bank is laid anew, or goes. True when any did.
export function tidyBridges(s) {
  const was = JSON.stringify(s.bridges); s.bridges = s.bridges.map((b) => {
    const what = footing(s, b), all = [...tilesOf(b)], out = b[3] === 'x' ? 0 : 1, a = b[1 + out], z = a + b[4] - 1; if (all.every(([i, j]) => what(i, j) !== 'no') && all.some(([i, j]) => what(i, j) === 'wet') && all.every((p) => (p[out] !== a && p[out] !== z) || what(...p) === 'dry')) return b;
    const m = middle(b); return fit(b[0], m.x, m.y, what, b[3]);
  }).filter(Boolean); return JSON.stringify(s.bridges) !== was;
}
export const CLOTHS = ['red', 'blue', 'yellow', 'green'], sideName = (n) => `Kingdom ${n + 1} (${CLOTHS[n]})`;
export function review(s) {
  const out = [], say = (bad, text, p, what) => out.push({ bad, text, x: p ? p[0] : null, y: p ? p[1] : null, what }), S = s.starts;
  if (S.length < 2) say(true, S.length ? 'There is only one start place. A match needs at least two.' : 'There is no start place yet. A match needs at least two.', S[0], 'starts');
  const ways = S.map((p) => steps(s, p)), over = S.map((p) => steps(s, p, true)), goods = S.map((p, n) => goodsNear(s, p, ways[n])), at = (d, [x, y]) => d[y * s.N + x];
  S.forEach((p, n) => {
    if (roomNear(s, p) < 0.6) say(true, `${sideName(n)} has little room to build a town.`, p, 'room');
    for (const type of Object.keys(NEED)) { const has = goods[n][type], want = NEED[type][1]; if (has < want) say(true, `${sideName(n)} has ${has ? 'too little' : 'no'} ${NEED[type][2]} near its start.`, p, type); }
    for (let m = 0; m < n; m++) {
      if (at(over[n], S[m]) > 1e8) say(true, `${sideName(m)} and ${sideName(n)} cannot reach each other over land. Water or rock is in the way.`, p, 'way');
      else if (at(ways[n], S[m]) > 1e8) say(true, `Trees or goods close the way between ${sideName(m)} and ${sideName(n)}.`, p, 'way');
      if (Math.hypot(p[0] - S[m][0], p[1] - S[m][1]) < 45) say(false, `${sideName(m)} and ${sideName(n)} start very near each other.`, p, 'near');
    }
  });
  for (const type of Object.keys(NEED)) { const all = goods.map((g) => g[type]), lo = Math.min(...all), hi = Math.max(...all); if (S.length > 1 && lo >= NEED[type][1] && lo < hi * 0.6 && hi - lo > 3) { const n = all.indexOf(lo); say(false, `${sideName(n)} has much less ${NEED[type][2].split(' ')[0]} near it than another kingdom.`, S[n], 'less ' + type); } }
  let trees = 0, dug = 0; for (const k of s.tiles()) if (s.thing[k] >= TREE) trees++; else if (s.thing[k]) dug++;
  if (trees > FULL.trees) say(false, `There are ${trees} trees on this map. More than ${FULL.trees} can make the game slow.`); if (dug > FULL.goods) say(false, `There are very many goods on this map (${dug}). More than ${FULL.goods} can make the game slow.`);
  return out;
}

// "Make it fair for me": what is missing near each start is added, as much for one as for the other, and a way is opened where there is none. Nothing that was placed is taken away but what stands in that way. Gives what was done, in words.
export function mend(s) {
  const { N } = s, done = [], near = (type) => NEED[type][0];
  if (s.starts.length < 2) { // the best open places far apart
    const [W, H] = [s.W, s.H], want = [[-0.46, 0.58], [0.46, -0.58], [-0.46, -0.58], [0.46, 0.58]], put = (u, v) => { let best = null, bs = -1; for (let a = -18; a <= 18; a += 3) for (let b = -18; b <= 18; b += 3) { const x = Math.round((v * H + N + u * W) / 2) + a, y = Math.round((v * H + N - u * W) / 2) + b; if (!s.inside(x - 12, y - 12) || !s.inside(x + 12, y + 12) || !s.inside(x + 12, y - 12) || !s.inside(x - 12, y + 12)) continue; const q = roomNear(s, [x, y]) - Math.hypot(a, b) * 0.004; if (q > bs) { bs = q; best = [x, y]; } } return best; };
    const old = s.starts[0]; for (const [u, v] of want) { if (s.starts.length > 1) break; const p = put(u, v); if (p && (!old || Math.hypot(p[0] - old[0], p[1] - old[1]) > 60)) { s.starts.push(p); clearStart(s, p); } } done.push('Start places were set.');
  }
  s.starts.forEach((p, n) => { if (roomNear(s, p) < 0.62) { for (let j = p[1] - 18; j <= p[1] + 18; j++) for (let i = p[0] - 18; i <= p[0] + 18; i++) { const d = Math.hypot(i - p[0], j - p[1]) + 1.5 * Math.sin(i * 0.9) + 1.5 * Math.cos(j * 0.8), k = j * N + i; if (d > 17 || !s.inside(i, j)) continue; if (s.ground[k] >= ROCK) s.ground[k] = GRASS; if (d < 9.5) s.thing[k] = NONE; } done.push(`Room was made for ${sideName(n)}.`); } });
  const link = () => { for (let n = 1; n < s.starts.length; n++) if (steps(s, s.starts[0])[s.starts[n][1] * N + s.starts[n][0]] > 1e8) { openWay(s, s.starts[0], s.starts[n]); const t = `A way was opened from ${sideName(0)} to ${sideName(n)}.`; if (!done.includes(t)) done.push(t); } }; link();
  const ways = s.starts.map((p) => steps(s, p)), goods = s.starts.map((p, n) => goodsNear(s, p, ways[n])), kinds = localWood(s);
  for (const [type, r] of [['berry', 7.5], ['stone', 12.5], ['iron', 13], ['tree', 12.5]]) {
    const goal = Math.max(NEED[type][1] + (type === 'tree' ? 12 : 1), Math.min(Math.max(...goods.map((g) => g[type])), NEED[type][1] * 2.5), Math.ceil(Math.max(...goods.map((g) => g[type])) * 0.8)); // as near to the richest as review() asks for
    let added = 0;
    s.starts.forEach((p, n) => { let lack = goods[n][type] >= goal * 0.8 ? 0 : Math.ceil(goal - goods[n][type]); for (let t = 0; t < (type === 'tree' ? 160 : 60) && lack > 0; t++) { const m = heap(s, p, ways[n], type, r + (t % (type === 'tree' ? 10 : 6)) * 0.8, Math.min(lack, type === 'tree' ? 18 : 6), t, kinds, n); lack -= m; added += m; } });
    if (added) done.push(`${added} ${{ berry: ['fruit bush', 'fruit bushes'], stone: ['stone rock', 'stone rocks'], iron: ['gold rock', 'gold rocks'], tree: ['tree', 'trees'] }[type][+(added > 1)]} ${added > 1 ? 'were' : 'was'} added.`);
  }
  link(); return done; // what was added must not stand in the way
}
export function clearStart(s, [x, y], R = 6) { // level, free ground for a hall and the first houses. Gives the tiles that were changed
  const { N } = s, out = []; for (let j = y - R - 1; j <= y + R + 1; j++) for (let i = x - R - 1; i <= x + R + 1; i++) { const d = Math.hypot(i - x, j - y), k = j * N + i; if (!s.inside(i, j) || d > R + 0.6) continue; const g = s.ground[k] >= SLOPE || s.ground[k] === LITTER ? GRASS : s.ground[k]; if (g !== s.ground[k] || s.thing[k]) { s.ground[k] = g; s.thing[k] = NONE; out.push(k); } }
  const off = (a, b, r = R) => Math.hypot(a - x, b - y) > r + 1; s.buildings = s.buildings.filter((b) => { const [w, h] = footOf(b[0]); return off(b[2] + w / 2 - 0.5, b[3] + h / 2 - 0.5, 2 + Math.max(w, h) / 2); }); s.huts = s.huts.filter((h) => off(h[0] + 1, h[1] + 1)); s.sights = s.sights.filter((q) => off(q[1], q[2])); s.plots = s.plots.filter((p) => off(p[0] + p[2] / 2, p[1] + p[3] / 2, R + 2)); s.herds = s.herds.filter((h) => off(h[1], h[2], 4));
  return out;
}
const localWood = (s) => { const n = new Array(WOOD.length).fill(0); let any = 0; for (const k of s.tiles()) if (s.thing[k] >= TREE) { n[s.thing[k] - TREE]++; any++; } const best = n.map((v, k) => [v, k]).sort((a, b) => b[0] - a[0]).filter((q) => q[0] > any * 0.08).slice(0, 4).map((q) => q[1]); return best.length ? best : mixOf(s.country).slice(0, 4); };
// What grows wild in a country, the most frequent first (js/grove.js has the same trees in the open match).
const WILDWOOD = { ganges: 'mango jamun bamboo shisham neem palmyra arjuna', mewar: 'babul neem palash date teak', kaveri: 'palmyra coconut mango tamarind jackfruit banana bamboo', punjab: 'shisham babul neem jamun date', narmada: 'babul neem palash teak date', godavari: 'teak babul neem palmyra tamarind', odisha: 'palmyra coconut mango sal jackfruit bamboo', tungabhadra: 'babul neem tamarind date palmyra' };
export const mixOf = (key) => (WILDWOOD[key] || WILDWOOD.ganges).split(' ').map((k) => WOOD.indexOf(k));
export const wildTree = (list, i, j) => { const a = hash(Math.floor((i + 2 * hash(i, j, 41)) / 5), Math.floor((j + 2 * hash(i, j, 42)) / 5), 43), b = hash(i, j, 44); return list[Math.floor((b < 0.7 ? a : b * 7 % 1) ** 1.5 * list.length)]; }; // one kind keeps together
function heap(s, [x, y], d, type, r, count, turn, kinds, side) { // goods of one kind close together, on open ground that can be reached
  const { N } = s, base = { berry: 0.6, stone: 2.2, iron: 3.8, tree: 5.2 }[type], a = base + turn * 0.7, ci = Math.round(x + Math.cos(a) * r), cj = Math.round(y + Math.sin(a) * r), taken = (i, j) => s.huts.some((h) => i >= h[0] - 1 && i <= h[0] + 2 && j >= h[1] - 1 && j <= h[1] + 2) || s.buildings.some((b) => { const [w, h] = footOf(b[0]); return i > b[2] - 3 && j > b[3] - 3 && i < b[2] + w + 1 && j < b[3] + h + 1; }) || s.sights.some((q) => Math.abs(q[1] - i) < 1.5 && Math.abs(q[2] - j) < 1.5);
  const fit = (i, j) => { const k = j * N + i; return s.inner(i, j) && s.ground[k] < ROCK && !s.thing[k] && !s.over(i, j) && d[k] < r * 1.6 + 4 && Math.hypot(i - x, j - y) > (type === 'tree' ? 8 : 6) && !taken(i, j) && !s.plots.some((p) => i >= p[0] && j >= p[1] && i < p[0] + p[2] && j < p[1] + p[3]) && !s.starts.some((q) => q[0] !== x && Math.hypot(q[0] - i, q[1] - j) < 8); };
  if (!fit(ci, cj)) return 0; const pts = [[ci, cj]], list = [], has = new Set(); for (let q = 0; q < pts.length && list.length < count; q++) { const [i, j] = pts[q], k = j * N + i; if (has.has(k) || !fit(i, j)) continue; has.add(k); list.push(k); const o = Math.floor(hash(i, j, turn) * 8); for (let c = 0; c < 8; c++) { const [u, v] = [[1, 0], [0, 1], [1, 1], [-1, 0], [0, -1], [-1, 1], [1, -1], [-1, -1]][(c + o) % 8]; if (hash(i + u, j + v, turn + 7) < 0.7) pts.push([i + u, j + v]); } }
  if (list.length < Math.min(3, count)) return 0; for (const k of list) s.thing[k] = type === 'tree' ? TREE + wildTree(kinds, k % N, Math.floor(k / N)) : TYPES.indexOf(type); return list.length;
}
function openWay(s, from, to) { // the cheapest way: open ground first, then through a wood, then over the water, and over rock last. It is three tiles wide.
  const { N } = s, d = new Float32Array(N * N).fill(1e9), was = new Int32Array(N * N).fill(-1), shelf = [[from[1] * N + from[0]]], cost = (k) => (s.ground[k] === WATER ? (s.over(k % N, Math.floor(k / N)) ? 1 : 7) : s.ground[k] === ROCK ? 11 : s.thing[k] ? 3 : 1); d[shelf[0][0]] = 0;
  for (let q = 0; q < shelf.length; q++) for (const k of shelf[q] || []) { if (Math.floor(d[k]) !== q) continue; const i = k % N, j = (k - i) / N; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { if (!s.inner(i + a, j + b)) continue; const m = k + b * N + a, v = d[k] + cost(m); if (v < d[m]) { d[m] = v; was[m] = k; (shelf[Math.floor(v)] ??= []).push(m); } } }
  for (let k = to[1] * N + to[0]; k >= 0 && d[k] > 0 && d[k] < 1e8; k = was[k]) for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const i = k % N + a, j = Math.floor(k / N) + b, m = j * N + i; if (!s.inside(i, j)) continue; if (s.ground[m] === WATER) { if (!s.over(i, j)) s.ground[m] = FORD; } else if (s.ground[m] === ROCK) s.ground[m] = SLOPE; if (s.thing[m]) s.thing[m] = NONE; s.huts = s.huts.filter((h) => i < h[0] || j < h[1] || i > h[0] + 1 || j > h[1] + 1); }
}

// ---- kept in the browser: each map under a key of its own, a line with what the list shows and then the map
const KEY = 'age-of-india-map-', ID = /^[a-z0-9]{4,24}$/, PICTURE = /^data:image\/(jpeg|webp|png);base64,[A-Za-z0-9+/=]{0,60000}$/;
const headOf = (id) => { try { const text = localStorage.getItem(KEY + id), h = JSON.parse(text.slice(0, text.indexOf('\n'))); if (!SIZES.includes(h.size)) return null; return { id, name: cleanName(h.name), size: h.size, sides: whole(h.sides, 0, SIDES) ? h.sides : 0, at: +h.at || 0, picture: PICTURE.test(h.picture) ? h.picture : '' }; } catch (e) { return null; } };
export function ownMaps() { // the newest first
  const out = []; try { for (let n = 0; n < localStorage.length; n++) { const k = localStorage.key(n), id = k.startsWith(KEY) ? k.slice(KEY.length) : ''; if (ID.test(id)) { const h = headOf(id); if (h) out.push(h); } } } catch (e) { /* storage unavailable */ }
  return out.sort((a, b) => b.at - a.at);
}
export function ownMap(id) { try { if (!ID.test(id)) return null; const text = localStorage.getItem(KEY + id); return write(read(text.slice(text.indexOf('\n') + 1))); } catch (e) { return null; } }
export const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
export function keep(id, s, picture = '') { // null when it is kept, otherwise why not, in words; what was there before then stays
  const head = { name: cleanName(s.name), size: s.size, sides: s.starts.length, at: Date.now(), picture: PICTURE.test(picture) ? picture : '' }, map = write(s);
  try { read(map); } catch (e) { return e.message; } // what could not be opened again is not called kept
  try { localStorage.setItem(KEY + id, JSON.stringify(head) + '\n' + JSON.stringify(map)); return null; } catch (e) { try { return localStorage.length ? 'No room is left in this browser. Delete an old map or a saved game first.' : 'This browser keeps nothing. Save the map as a file instead.'; } catch (f) { return 'This browser keeps nothing. Save the map as a file instead.'; } }
}
export function drop(id) { try { if (ID.test(id)) localStorage.removeItem(KEY + id); } catch (e) { /* storage unavailable */ } }
