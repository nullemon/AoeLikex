// The lands of an open match: real regions of India, cut from measured heights (tools/geo/regions.py), laid out for a field of any size.
// The ground, the rivers and the places of the two towns are real. Fruit, stone, iron and woods are given out here, as much to one side as to the other, counted by the way on foot.
// What is known, squeezed and guessed: docs/places/regions.md. How a town is laid out: js/towns.js.
import { GROUND as NARROW } from './lands/regions.js';
import { GROUND as WIDE } from './lands/regions_wide.js';
import { relief, round } from './lands.js';
import { boast } from './kingdoms.js';
import { mulberry32, shape, T_GRASS, T_DIRT, T_WATER, T_FORD } from './map.js';
import { Town, sightsOf } from './towns.js';
import { broaden, dig, MARK } from './dock.js';
import { span, middle, tilesOf, close } from './bridges.js';

// tale, by the age the match begins in: heading, text, your side, the other side. woods, soil, inland, arid: how it looks (js/flora.js, js/ground.js).
// The land and the powers are real, the match on it is not history, and the text says so.
export const REGIONS = {
  ganges: { woods: 'ganga', inland: true, sand: { Ganges: 5 }, tale: {
    1: ['The Ganges at Pataligama, 480 BCE', 'A match on the land where the old Son met the Ganges.', 'Magadha', 'Vajji'],
    2: ['The Ganges at Pataliputra, 250 BCE', 'A match on the land of the greatest city of its day.', 'Magadha', 'Vaishali'],
    3: ['The Ganges in Bihar, about 1100', 'A match on the land of an old capital, now a river town.', 'Magadha', 'Tirabhukti'],
    4: ['The Ganges at Patna, about 1550', 'A match on the land below a new brick fort on the river.', 'Patna', 'Tirhut'],
  } },
  mewar: { woods: 'aravalli', soil: [1.10, 1.06, 0.72], inland: true, trees: { edge: 0.30, hill: 0.20 }, wood: 0.7, tale: {
    1: ['Ahar in the Aravalli hills, 500 BCE', 'A match on the land of an old copper-working town.', 'Ahar', 'Nagda'],
    2: ['Ahar in the Aravalli hills, 100 CE', 'A match on the land of a small town ringed with hills.', 'Ahar', 'Nagda'],
    3: ['Ahar in the Aravalli hills, about 970', 'A match on the land round the Guhila capital.', 'Mewar', 'Malwa'],
    4: ['Udaipur in the hills, about 1560', 'A match on the land of a new capital by an old lake.', 'Mewar', 'Malwa'],
  } },
  kaveri: { woods: 'south', room: 7.5, /* the great rock stands close to the town */ soil: [1.08, 0.98, 0.90], tale: {
    1: ['Uraiyur on the Kaveri, 300 BCE', 'A match on rice land where the river parts in two.', 'Chola', 'Chera'],
    2: ['Uraiyur on the Kaveri, 100 CE', 'A match on the land of an early Chola capital.', 'Chola', 'Chera'],
    3: ['Uraiyur on the Kaveri, about 880', 'A match on rice land at the head of the delta.', 'Chola', 'Pallava'],
    4: ['Tiruchirappalli, about 1620', 'A match on the land of a walled town under a great rock.', 'Tiruchirappalli', 'Mysore'],
  } },
  punjab: { woods: 'plains', soil: [1.04, 1.02, 0.92], inland: true, sand: { Chenab: 4 }, wood: 0.8, tale: {
    1: ['Sagala near the Chenab, 480 BCE', 'A match on the plain of the Madra people.', 'Madra', 'Abhisara'],
    2: ['Sagala near the Chenab, 150 BCE', 'A match on the land of a busy city of the Indo-Greek kings.', 'Sagala', 'Abhisara'],
    3: ['Sialkot near the Chenab, about 1000', 'A match on the plain below the Jammu hills.', 'Sialkot', 'Jammu'],
    4: ['Sialkot near the Chenab, about 1580', 'A match on the land of a town known for paper and steel.', 'Sialkot', 'Jammu'],
  } },
  narmada: { woods: 'dry', soil: [0.92, 0.86, 0.84], inland: true, tale: {
    1: ['The Narmada in Nimar, 500 BCE', 'A match on black soil, by one of the old fords of the river.', 'Avanti', 'Vidarbha'],
    2: ['The Narmada in Nimar, 100 CE', 'A match on the road from Ujjain to the Deccan.', 'Avanti', 'Satavahana'],
    3: ['The Narmada in Nimar, about 1100', 'A match on the southern edge of the Paramara land.', 'Malwa', 'Seuna'],
    4: ['The Narmada in Nimar, about 1500', 'A match on the land between two sultanates.', 'Malwa', 'Khandesh'],
  } },
  godavari: { woods: 'dry', soil: [0.90, 0.84, 0.82], inland: true, tale: {
    1: ['Paithan on the Godavari, 480 BCE', 'A match on black soil, at a halt on the southern road.', 'Mulaka', 'Assaka'],
    2: ['Paithan on the Godavari, 100 CE', 'A match on the land of a Satavahana capital, rich in cotton.', 'Satavahana', 'Western Satraps'],
    3: ['Paithan on the Godavari, about 1200', 'A match on the land of the Yadavas of Devagiri.', 'Yadava', 'Kakatiya'],
    4: ['Paithan on the Godavari, about 1560', 'Among silk weavers.', 'Ahmadnagar', 'Bijapur'],
  } },
  odisha: { woods: 'coast', soil: [1.08, 0.98, 0.88], trees: { edge: 0.42, hill: 0.34 }, tale: {
    1: ['The coast of Kalinga, 400 BCE', 'A match on the land between hills, river and sea.', 'Kalinga', 'Utkala'],
    2: ['The coast of Kalinga, 50 BCE', 'A match on the land by an old harbour of the eastern sea.', 'Kalinga', 'Satavahana'],
    3: ['The Rushikulya, about 1100', 'A match on the coast road of the Eastern Gangas.', 'Eastern Ganga', 'Utkala'],
    4: ['The Rushikulya, about 1570', 'A match on the coast road from Odisha to the south.', 'Odisha', 'Golconda'],
  } },
  tungabhadra: { woods: 'dry', soil: [1.12, 0.98, 0.84], inland: true, trees: { edge: 0.12, hill: 0.06 }, wood: 0.8, tale: {
    1: ['The rocks of the Tungabhadra, 500 BCE', 'A match among granite hills, on the land of early iron smiths.', 'Kuntala', 'Assaka'],
    2: ['The rocks of the Tungabhadra, 100 CE', 'A match among granite hills, by an old river crossing.', 'Kuntala', 'Satavahana'],
    3: ['The rocks of the Tungabhadra, 1320', 'A match among granite hills, on the land round Anegundi.', 'Hoysala', 'Kampili'],
    4: ['Vijayanagara, about 1530', 'A match among granite hills, on the land of a great capital.', 'Vijayanagara', 'Bijapur'],
  } },
};
// One line when the match begins. It must hold in all four ages (Udaipur's lake came late, so it is not named).
export const LINES = {
  ganges: 'The Ganges plain: green land and wide rivers', mewar: 'The Aravalli hills: rocks, dry woods and a small river',
  kaveri: 'The Kaveri: rice land where the river parts in two', punjab: 'The Punjab: a wide open plain by the Chenab',
  narmada: 'The Narmada: black soil, dry woods and a great river', godavari: 'The Godavari: a broad river through black soil',
  odisha: 'The eastern coast: hills, a river and the sea', tungabhadra: 'The Tungabhadra: granite hills and few trees',
};
// The words for the sheet: a heading and a sentence.
export const taleOf = (key, age) => { const [head, text, you, foe] = REGIONS[key].tale[age]; return [head, `${text} You play <b>${you}</b>, against <b>${foe}</b>.${boast(you)}`]; };
export const NAMES = Object.keys(REGIONS);
// The three sizes of 26 December (over 152) lie on the wide cut: the same places at nearly the same distance from each other, with more country round and behind both towns.
// The number says how large the land would have been that has the towns so far apart: the way on foot between the halls was 128 on the middling land, 152 on the largest one.
const APART = { 161: 122, 188: 142, 219: 152 }, groundOf = (key, area) => (area > 152 ? WIDE : NARROW)[key];
export const regionOf = (seed) => NAMES[(Math.imul(seed | 0, 2654435761) >>> 8) % NAMES.length];

// The real river nearest to a place, and on which side of it the river runs (north is up); null when there is none or the player knows that bank already.
export function riverFrom(map, s, explored) {
  let best = null, bd = 1e9;
  for (const r of map.land.rivers || []) if (!r.dry) for (let q = 1; q < r.line.length; q++) for (let t = 0; t <= 1; t += 0.05) {
    const x = r.line[q - 1][0] + (r.line[q][0] - r.line[q - 1][0]) * t, y = r.line[q - 1][1] + (r.line[q][1] - r.line[q - 1][1]) * t, d = Math.hypot(x - s.x, y - s.y);
    if (d < bd && map.inside(Math.floor(x), Math.floor(y))) { bd = d; best = { name: r.name, x, y }; }
  }
  if (!best || explored[map.idx(Math.floor(best.x), Math.floor(best.y))]) return null;
  const east = (best.x - best.y) - (s.x - s.y), south = (best.x + best.y) - (s.x + s.y);
  best.side = ['east', 'south-east', 'south', 'south-west', 'west', 'north-west', 'north', 'north-east'][(Math.round(Math.atan2(south, east) / (Math.PI / 4)) + 8) % 8];
  return best;
}

const VERSION = 6, ASKEW = 5, OLD = 4, stamps = {}; // OLD: the narrow towns, for games that were saved before the towns got room. ASKEW: wells and plots away from their places, for games that were saved with them
const stampOf = (key, area, version = VERSION) => { const id = key + version + (area > 152); if (!stamps[id]) { let h = version; for (const c of JSON.stringify(groundOf(key, area))) h = (h * 31 + c.charCodeAt(0)) >>> 0; stamps[id] = h || 1; } return stamps[id]; };
const hash = (i, j) => { let h = Math.imul(i * 374761393 + j * 668265263, 1274126177); h ^= h >>> 15; return ((Math.imul(h, 1103515245) ^ (h >>> 13)) >>> 0) / 4294967296; };
const bump = (x, y, wide) => { x /= wide; y /= wide; const i = Math.floor(x), j = Math.floor(y), u = (x - i) ** 2 * (3 - 2 * (x - i)), v = (y - j) ** 2 * (3 - 2 * (y - j)); return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v; };

const CODE = Array.from({ length: 92 }, (_, n) => String.fromCharCode(35 + n)).filter((c) => !"\\`'".includes(c)), SIGN = new Map(CODE.map((c, n) => [c, n])), read = {};
function open(key, area) { // unpacked once: a sign for each place and the heights
  const id = key + (area > 152); if (read[id]) return read[id];
  const G = groundOf(key, area), far = G.reach || 1, [w, h] = G.grid, [p, q] = G.hills; let sign = ''; for (const run of G.ground.split(' ')) sign += run[0].repeat(run.length > 1 ? parseInt(run.slice(1), 36) : 1);
  const high = Float32Array.from({ length: p * q }, (_, n) => G.low + G.step * (SIGN.get(G.high[2 * n]) * CODE.length + SIGN.get(G.high[2 * n + 1])));
  return read[id] = { sign: (u, v) => sign[Math.max(0, Math.min(h - 1, Math.round((v / far + 1) / 2 * (h - 1)))) * w + Math.max(0, Math.min(w - 1, Math.round((u / far + 1) / 2 * (w - 1))))],
    high: (u, v) => { const x = Math.max(0, Math.min(p - 1.001, (u / far + 1) / 2 * (p - 1))), y = Math.max(0, Math.min(q - 1.001, (v / far + 1) / 2 * (q - 1))), i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, at = (m, n) => high[n * p + m]; return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b; } };
}

// The land for js/map.js. area: 161, 188 or 219 (72 to 152 in older saves). age: the one the match begins in, for lakes that were made later and for the names.
export function region(key, area, age = 1, saved = 0, sides = 2, bridges) { // sides: 3 or 4 find further places for a town (places)
  // saved: the stamp of a saved game, so that an older one gets its own land back; bridges: those of a saved game, js/bridges.js // key with ~ behind it: the two sides have changed places, for tests of fairness
  const swap = key.endsWith('~'), turned = (list) => (swap ? [...list].reverse() : list); if (swap) key = key.slice(0, -1);
  const G = groundOf(key, area), R = REGIONS[key], { W, H, N } = shape(area, false), near = APART[area], w = near ? near * 0.656 : W, h = near ? near * 0.7625 : H, at = ([u, v]) => [(v * h + N + u * w) / 2, (v * h + N - u * w) / 2], wide = w / 84, old = !!saved && saved === stampOf(key, area, OLD) + age, was = stampOf(key, area, ASKEW) + age, askew = old || (!!saved && (saved === was || saved === (was ^ MARK) >>> 0));
  const rivers = G.rivers.map((r) => ({ name: r.name, dry: !!r.dry, width: Math.max(r.dry ? 1.6 : 2.6, r.width * (0.35 + 0.65 * wide)), line: r.line.map(at), ford: r.ford.map(at) }));
  const land = { key: swap ? key + '~' : key, open: true, real: true, W, H, N, north: 0, age, title: R.tale[age][0], names: turned(R.tale[age].slice(2)), woods: R.woods, soil: R.soil, inland: R.inland, trees: { edge: 0.4, hill: 0.3, ...R.trees }, stamp: old ? saved : askew ? was : stampOf(key, area) + age, old, askew, near, w, h, starts: turned(G.starts).map(at), rivers, highways: G.roads.map((r) => r.line.map(at)), marks: Object.fromEntries(Object.entries(G.marks).map(([k, v]) => [k, at(v)])), sights: [], roads: [] };
  broaden(land, key, area, saved); // the great rivers in their full breadth, for boats
  if (sides > 2) land.starts.push(...places(land, key, area, sides - 2));
  land.bridges = bridges; land.lay = (map, seed) => lay(map, seed, land);
  return land;
}

// Places for a third and a fourth town: open country with room round it, off the rivers, and as far from every other hall as can be. They are always the same on a land of one size.
function places(land, key, area, count) {
  const src = open(key, area), N = land.N, at = (x, y) => src.sign((x - y) / land.w, (x + y + 1 - N) / land.h), out = [], good = [], near = new Uint8Array(N * N), list = [Math.round(land.starts[0][1]) * N + Math.round(land.starts[0][0])]; near[list[0]] = 1;
  for (const k of list) for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = k % N + i, y = Math.floor(k / N) + j, m = y * N + x; if (x > 1 && y > 1 && x < N - 2 && y < N - 2 && !near[m] && Math.abs(x - y) < land.W && Math.abs(x + y + 1 - N) < land.H && !'#~'.includes(at(x, y))) { near[m] = 1; list.push(m); } } // whatever can be reached on foot (rivers have fords)
  const wet = (x, y) => land.rivers.some((r) => r.line.some(([a, b], n) => { if (!n) return false; const [c, d] = r.line[n - 1], l = (c - a) ** 2 + (d - b) ** 2 || 1, t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / l)); return Math.hypot(x - a - (c - a) * t, y - b - (d - b) * t) < 15 + r.width / 2; }));
  const edge = (x, y) => Math.min(land.W - Math.abs(x - y), land.H - Math.abs(x + y + 1 - N)) / 1.42; // tiles to the rim of the land
  for (let y = 12; y < N - 12; y += 3) for (let x = 12; x < N - 12; x += 3) {
    if (edge(x, y) < 22 || wet(x, y) || !near[y * N + x]) continue; let n = 0, free = 0;
    for (let j = -22; j <= 22; j += 2) for (let i = -22; i <= 22; i += 2) if (i * i + j * j < 485) { n++; const c = at(x + i, y + j); if (!'#~^'.includes(c)) free += c === 'f' ? 0.85 : 1; }
    if (free / n > 0.5) good.push([x, y, free / n]);
  }
  const all = [...land.starts], apart = Math.hypot(all[0][0] - all[1][0], all[0][1] - all[1][1]);
  for (let c = 0; c < count; c++) { let best = null, bv = -1; for (const g of good) { const d = Math.min(...all.map((s) => Math.hypot(s[0] - g[0], s[1] - g[1]))); const v = Math.min(d / apart, 1.05) + Math.min(g[2], 0.8) * 0.25; if (d > 40 && v > bv) { bv = v; best = g; } } if (!best) break; out.push([best[0], best[1]]); all.push(out[c]); }
  return out;
}

function lay(map, seed, land) {
  const key = land.key.replace('~', ''), R = REGIONS[key], old = land.old, room = old ? R.room || 11.5 : R.room ? R.room * 1.4 : Math.max(13, 11.5 * (land.near || map.area) / 100);
  const N = map.size, n = N * N, { W, H } = land, src = open(key, map.area), rnd = mulberry32(seed * 17 + 5), kind = new Array(n), high = new Float32Array(n), T = map.terrain, starts = map.starts = land.starts.map(([x, y]) => ({ x: Math.round(x), y: Math.round(y) }));
  map.fords = []; land.keep = (x, y) => kind[Math.floor(y) * N + Math.floor(x)] === '#' || close(map, x + map.off, y + map.off, 2) || (land.towns || []).some((t) => t.holds(x, y)); // no wells, carts or cattle of js/flora.js there
  const near = (row, reach, out = new Float32Array(n).fill(1e9)) => { // tiles from a row of points, for every tile within reach
    for (let q = 1; q < row.length; q++) { const [a, b] = row[q - 1], [c, d] = row[q], l = (c - a) ** 2 + (d - b) ** 2 || 1; for (let j = Math.max(0, Math.floor(Math.min(b, d) - reach)); j <= Math.min(N - 1, Math.max(b, d) + reach); j++) for (let i = Math.max(0, Math.floor(Math.min(a, c) - reach)); i <= Math.min(N - 1, Math.max(a, c) + reach); i++) { const x = i + 0.5, y = j + 0.5, t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / l)), v = Math.sqrt((x - a - (c - a) * t) ** 2 + (y - b - (d - b) * t) ** 2); if (v < out[j * N + i]) out[j * N + i] = v; } }
    return out;
  };
  // ---- the ground, as measured
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = j * N + i, u = (i - j) / land.w, v = (i + j + 1 - N) / land.h; let c = src.sign(u, v); if (c >= '1' && c <= '4') c = land.age >= +c ? '~' : '.';
    if (starts.some((s) => Math.hypot(s.x - i, s.y - j) < room)) { if (c === '#' || c === '~' || c === '^') c = '.'; } // room for a town
    kind[k] = c; high[k] = src.high(u, v); map.variant[k] = Math.floor(rnd() * 256);
  }
  const shores = land.shores = new Float32Array(n).fill(1e9);
  for (const r of land.rivers) {
    r.line = round(r.line); const off = near(r.line, r.width / 2 + 3); if (!r.dry) for (let k = 0; k < n; k++) shores[k] = Math.min(shores[k], off[k] - r.width / 2);
    const fords = r.ford.map(([x, y]) => { let best = null, bd = 1e9; for (let a = 1; a < r.line.length; a++) for (let t = 0; t <= 1; t += 0.05) { const p = r.line[a - 1], q = r.line[a], x1 = p[0] + (q[0] - p[0]) * t, y1 = p[1] + (q[1] - p[1]) * t, d = Math.hypot(x1 - x, y1 - y); if (d < bd) { bd = d; best = { x: x1, y: y1, a: Math.atan2(q[1] - p[1], q[0] - p[0]) }; } } return best; });
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const k = j * N + i, d = off[k]; if (d > r.width / 2 + 1.2) continue; const x = i + 0.5, y = j + 0.5;
      if (d > r.width / 2 || r.dry) { if (kind[k] !== '~' && kind[k] !== '=') kind[k] = 'd'; continue; }
      const f = fords.find((q) => Math.abs((x - q.x) * Math.cos(q.a) + (y - q.y) * Math.sin(q.a)) <= 3.2 && Math.hypot(x - q.x, y - q.y) < r.width + 3); // straight across, bank to bank
      if (f) { kind[k] = '='; f.used = true; } else if (kind[k] !== '=') kind[k] = '~';
    }
    if (!r.dry) for (const f of fords) if (f.used && map.inside(Math.floor(f.x), Math.floor(f.y))) map.fords.push({ x: f.x, y: f.y, f: f.x - f.y });
  }
  // Banks of sand in a great river, longer than wide, nearer to one shore, away from the crossings.
  for (const r of land.rivers) for (let g = 0, got = [], hand = 1; g < 24 && got.length < ((R.sand || {})[r.name] || 0); g++) {
    const share = 0.04 + g * 0.04;
    const l = r.line, sum = [0]; for (let q = 1; q < l.length; q++) sum.push(sum[q - 1] + Math.hypot(l[q][0] - l[q - 1][0], l[q][1] - l[q - 1][1]));
    const want = share * sum[sum.length - 1]; let q = 1; while (q < l.length - 1 && sum[q] < want) q++;
    const t = (want - sum[q - 1]) / (sum[q] - sum[q - 1]), a = Math.atan2(l[q][1] - l[q - 1][1], l[q][0] - l[q - 1][0]), wide = r.width * 0.15, length = r.width * 0.75, x0 = l[q - 1][0] + (l[q][0] - l[q - 1][0]) * t - Math.sin(a) * hand * r.width * 0.14, y0 = l[q - 1][1] + (l[q][1] - l[q - 1][1]) * t + Math.cos(a) * hand * r.width * 0.14;
    if (map.fords.some((f) => Math.hypot(f.x - x0, f.y - y0) < length + 4) || land.rivers.some((o) => o !== r && o.line.some(([x, y]) => Math.hypot(x - x0, y - y0) < length + 1)) || got.some(([x, y]) => Math.hypot(x - x0, y - y0) < length * 2.4)) continue;
    got.push([x0, y0]); hand = -hand;
    for (let j = Math.max(0, Math.floor(y0 - length - 2)); j < Math.min(N, y0 + length + 3); j++) for (let i = Math.max(0, Math.floor(x0 - length - 2)); i < Math.min(N, x0 + length + 3); i++) {
      const x = i + 0.5 - x0, y = j + 0.5 - y0, on = (1 - Math.hypot((x * Math.cos(a) + y * Math.sin(a)) / length, (y * Math.cos(a) - x * Math.sin(a)) / wide)) * wide, k = j * N + i; // tiles from its edge
      if (kind[k] !== '~') continue; if (on > shores[k]) shores[k] = on; if (on > 0) kind[k] = 'd';
    }
  }
  for (const s of land.starts) for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) { const k = (Math.round(s[1]) + j) * N + Math.round(s[0]) + i; if ('~=d#'.includes(kind[k])) kind[k] = '.'; }
  // As much room to build near one hall as near the other: rock round the poorer one is levelled, the nearest first.
  { const by = starts.map((s) => { const r = [], q = old ? 16 : 24; for (let j = s.y - q; j <= s.y + q; j++) for (let i = s.x - q; i <= s.x + q; i++) { const d = Math.hypot(i - s.x, j - s.y); if (d < q && map.inside(i, j)) r.push([d, j * N + i]); } return r; }), room = by.map((r) => r.filter(([, k]) => !'#~='.includes(kind[k])).length), most = Math.max(...room);
    for (const poor of by.keys()) { let lack = Math.round(most * 0.98) - room[poor]; for (const [, k] of by[poor].filter(([, k]) => kind[k] === '#').sort((p, q) => p[0] - q[0])) if (lack-- > 0) kind[k] = '^'; } }
  span(map, kind, land.age, seed, land.bridges); const { deck } = map; // in place of some fords
  for (let k = 0; k < n; k++) T[k] = kind[k] === '~' ? T_WATER : kind[k] === '=' ? T_FORD : kind[k] === 'd' ? T_DIRT : T_GRASS;
  for (let k = 0; k < n; k++) if (kind[k] === '~' && shores[k] > 0) shores[k] = 1e9; // the sea and lakes: no bank of a river runs through them
  const walk = (k) => !map.out[k] && kind[k] !== '#' && (T[k] !== T_WATER || (deck !== null && deck[k] > 0));
  const steps = (s, care) => { // how far every tile is on foot; care: how much slower each one is
    const d = new Float32Array(n).fill(1e9), shelf = [[s.y * N + s.x]]; d[s.y * N + s.x] = 0;
    for (let q = 0; q < shelf.length; q++) for (const k of shelf[q] || []) { if (Math.floor(d[k] * 2) !== q) continue; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const m = k + b * N + a; if ((!a && !b) || !walk(m) || (a && b && (!walk(k + a) || !walk(k + b * N)))) continue; const v = d[k] + (a && b ? 1.414 : 1) * (care ? care[m] : 1); if (v < d[m]) { d[m] = v; (shelf[Math.floor(v * 2)] ??= []).push(m); } } }
    return d;
  };
  const far = starts.map((s) => steps(s)), long = far[0][starts[1].y * N + starts[1].x];
  if (long > 1e8) throw new Error(`${land.key}: no way from one town to the other`);
  if (far.some((_, o) => far[0][starts[o].y * N + starts[o].x] > 1e8)) throw new Error(`${land.key}: a further town cannot be reached on foot`);
  land.long = long; const sides = starts.map((_, o) => o), share = 2 / sides.length; // share: with more towns each pair, three or four has fewer companions, so that the land does not fill up
  { // the high road between the towns, tile by tile, from the first to the second: a good way, two tiles off rocks and water, and the shortest over a ford. Armies take it too.
    const care = new Float32Array(n).fill(1); for (let j = 2; j < N - 2; j++) for (let i = 2; i < N - 2; i++) { const k = j * N + i; if (kind[k] === '=') { care[k] = 3; continue; } let bad = 0; for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) { const c = kind[k + b * N + a]; if (c === '#' || c === '~' || c === '=') bad = Math.max(bad, 3 - Math.max(Math.abs(a), Math.abs(b))); } care[k] = 1 + bad * 0.9; }
    for (const b of map.bridges) { const c = middle(b); for (const [i, j] of tilesOf(b)) care[j * N + i] = 1 + 0.5 * Math.abs(b[3] === 'x' ? j + 0.5 - c.y : i + 0.5 - c.x); } // the road leads over the middle of a bridge
    const far = [steps(starts[0], care)];
    const way = [[starts[1].x, starts[1].y]]; let k = starts[1].y * N + starts[1].x;
    while (far[0][k] > 0) { let best = k; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const m = k + b * N + a; if (far[0][m] < far[0][best] && !(a && b && (!walk(k + a) || !walk(k + b * N)))) best = m; } if (best === k) break; k = best; way.push([k % N, Math.floor(k / N)]); }
    land.way = way.reverse(); land.track = new Uint8Array(n); for (const [i, j] of land.way) land.track[j * N + i] = 1;
    const both = (r) => [0, 1].every((o) => [r[0], r[r.length - 1]].some(([x, y]) => Math.hypot(x - starts[o].x, y - starts[o].y) < 4)); land.highways = land.highways.filter((r) => !both(r));
    const road = land.way.map((_, k, w) => { let x = 0, y = 0, c = 0; for (let q = -4; q <= 4; q++) { const p = w[Math.max(0, Math.min(w.length - 1, k + q))]; x += p[0] + 0.5; y += p[1] + 0.5; c++; } return [x / c, y / c]; }).filter((_, k, w) => k % 3 === 0 || k === w.length - 1);
    road[0] = [starts[0].x, starts[0].y]; road[road.length - 1] = [starts[1].x, starts[1].y]; land.highways.unshift(road);
    if (sides.length > 2) { waysOf(map, sides.length, care, (k) => kind[k] === '#'); for (const o of sides.slice(2)) { const near = sides.slice(0, o).sort((p, q) => land.ways[o + '-' + p].length - land.ways[o + '-' + q].length)[0], w = land.ways[o + '-' + near]; land.highways.push(w.filter((_, k) => k % 4 === 0 || k === w.length - 1)); } }
  }
  // ---- the two towns
  land.towns = sides.map((o) => new Town(map, land, o));
  const roads = [...land.highways.flatMap((r) => land.towns.reduce((p, t) => p.map((q) => t.enter(q)), [r])), ...land.towns.flatMap((t) => t.streets())];
  // ---- what grows and what is dug. used: nothing more goes there
  const track = new Float32Array(n).fill(1e9); for (const r of roads) near(r, 2, track);
  land.roads = roads.map((r) => Object.assign(r.map(([x, y]) => [x - map.off, y - map.off]), { worn: [land.highways[0][0], land.highways[0].at(-1)].some((p) => p[0] === r.at(-1)[0] && p[1] === r.at(-1)[1]) ? 1.5 : 1 })); // for js/ground.js, counted from the old corner of the field
  const used = new Uint8Array(n), nodes = map.nodes, inner = (i, j) => map.inside(i, j) && Math.abs(i - j) < W - 1 && Math.abs(i + j + 1 - N) < H - 1;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = j * N + i, x = i + 0.5, y = j + 0.5; if (!inner(i, j) || '~=d#'.includes(kind[k]) || far[0][k] > 1e8 || land.towns.some((t) => t.holds(x, y)) || track[k] < 1.7 || map.fords.some((f) => Math.hypot(f.x - x, f.y - y) < 7) || close(map, i, j, 4)) used[k] = 1; }
  const blob = (type, ci, cj, count) => { // as many as fit, close together
    const mine = [], pts = [[ci, cj]]; let tries = 0;
    while (mine.length < count && tries++ < count * 40) { const [pi, pj] = pts[Math.floor(rnd() * pts.length)], i = pi + Math.floor(rnd() * 3) - 1, j = pj + Math.floor(rnd() * 3) - 1, k = j * N + i; if (used[k] || !inner(i, j) || (type === 'tree' && starts.some((s) => Math.hypot(s.x - i, s.y - j) < 6.5))) continue; used[k] = 1; mine.push({ type, i, j }); pts.push([i, j]); }
    return mine;
  };
  const undo = (list) => { for (const o of list) used[o.j * N + o.i] = 0; };
  // Round each hall the same goods at the same distances. angle: from the front of the town, sideways and behind it.
  const turn = rnd() < 0.5 ? 1 : -1, goods = starts.map(() => []);
  for (const [type, r, angle, count] of [['berry', 6.8, 2.3, 6], ['berry', 10, -2.0, 5], ['stone', old ? 9.5 : 12.5, 1.45, 4], ['iron', old ? 10 : 13, -1.35, 4], ['tree', old ? 10 : 12, 2.75, 28], ['tree', old ? 10.8 : 12.5, -2.7, 22]]) starts.forEach((s, o) => {
    const t = land.towns[o]; let best = [];
    for (let q = 0; q < 176 && best.length < count; q++) { // turned a little further, or a little farther out, until all of it fits
      const a = t.angle + turn * angle + (q % 2 ? 1 : -1) * Math.ceil((q % 22) / 2) * 0.22, R = r + [0, 1.3, -0.7, 2.2, 0.6, 1.8, 2.6, 0.2][Math.floor(q / 22)], i = Math.round(s.x + Math.cos(a) * R), j = Math.round(s.y + Math.sin(a) * R);
      if (type !== 'tree' && Math.abs(Math.atan2(Math.sin(a + 2.356), Math.cos(a + 2.356))) < 0.45) continue; // hidden behind the hall
      if (!map.inside(i, j) || used[j * N + i] || far[o][j * N + i] > R + 4) continue; // not behind rocks or water
      const got = blob(type, i, j, count); if (got.length > best.length) { undo(best); for (const g of got) used[g.j * N + g.i] = 1; best = got; } else undo(got);
    }
    nodes.push(...best); if (type !== 'tree') goods[o].push(best);
  });
  // The wider land: always a pair, one for each side, equally far on foot from its own town and nearer to it than to the other.
  const all = []; for (let k = 0; k < n; k++) if (!used[k]) all.push(k);
  const spot = (o, d, like) => { for (let t = 0; t < 500; t++) { const k = all[Math.floor(rnd() * all.length)]; if (used[k] || Math.abs(far[o][k] - d) > 2 || sides.some((v) => v !== o && far[v][k] < far[o][k] + 5) || rnd() > like(k)) continue; return k; } return -1; };
  const wood = (k) => ({ f: 1, a: 0.02, '^': 0.8 })[kind[k]] ?? (0.10 + 0.5 * Math.max(0, bump(k % N + 90, Math.floor(k / N), 14) - 0.4)), field = (k) => (kind[k] === 'a' ? 0.3 : 1), times = (N / 72) ** 2;
  const pair = (type, count, from, like, to = 0.62) => {
    const d = from + rnd() * (Math.max(from + 6, long * to) - from), at = sides.map((o) => spot(o, d, like)); if (at.some((k) => k < 0)) return 0;
    const got = at.map((k) => blob(type, k % N, Math.floor(k / N), count)), m = Math.min(...got.map((p) => p.length)); for (const p of got) undo(p.splice(m)); for (const p of got) nodes.push(...p); return m;
  };
  // The country round and behind the two towns (the lands of 26 December): small villages, which are scenery and nobody's, and richer stone, gold, fruit and wood than near the halls, worth going out for.
  if (land.near) {
    const back = long * 0.5, out = 1.15, hamlet = (o, q) => { // houses round a well
      const k = spot(o, q, (k) => (kind[k] === '.' || kind[k] === 'a' ? 1 : 0)); if (k < 0) return null; const x = k % N, y = Math.floor(k / N), huts = [], many = 6 + Math.floor(rnd() * 3), clear = (i, j, r, to) => { for (let b = -r; b <= to; b++) for (let a = -r; a <= to; a++) { const m = (j + b) * N + i + a; if (!inner(i + a, j + b) || used[m] || !walk(m) || kind[m] === '^') return false; } return true; };
      if (!clear(x, y, 1, 1)) return null;
      for (let t = 0; t < 90 && huts.length < many; t++) { const a = rnd() * 6.283, d = 4.2 + rnd() * 4.5, i = Math.round(x + Math.cos(a) * d - 1), j = Math.round(y + Math.sin(a) * d - 1); if (clear(i, j, 1, 2) && !huts.some(([u, v]) => Math.max(Math.abs(u - i), Math.abs(v - j)) < 4)) huts.push([i, j, Math.floor(rnd() * 24)]); }
      return huts.length < 4 ? null : { x, y, huts };
    }, round = (h) => { for (const [i, j] of h.huts) for (let b = -1; b <= 2; b++) for (let a = -1; a <= 2; a++) used[(j + b) * N + i + a] = 1; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) used[(h.y + b) * N + h.x + a] = 1; };
    land.huts = []; land.hamlets = [];
    for (let t = 0, m = 0; t < 200 && m < Math.round((map.area - 100) / 45 * share); t++) { const d = back + rnd() * long * (out - 0.5), all = sides.map((o) => hamlet(o, d)); if (all.some((v) => !v) || land.hamlets.some((h) => all.some((v) => Math.hypot(h.x - v.x, h.y - v.y) < 30)) || all.some((v, n) => all.some((u, m) => m > n && Math.hypot(v.x - u.x, v.y - u.y) < 24))) continue; const c = Math.min(...all.map((v) => v.huts.length)); for (const v of all) { v.huts.length = c; round(v); land.huts.push(...v.huts); land.hamlets.push(v); } m++; }
    for (let t = 0, m = 0; t < 60 && m < Math.round((map.area - 100) / 14 * share); t++) if (pair(['iron', 'stone', 'berry'][m % 3], 8 + Math.floor(rnd() * 3), back, field, out) >= 5) m++;
    for (let t = 0, m = 0; t < 90 && m < Math.round(70 * (times - (land.near / 72 * 1.42) ** 2) * (R.wood || 1) * share); t++) m += pair('tree', 24 + Math.floor(rnd() * 40), back, wood, out);
  }
  for (let t = 0, m = 0; t < 30 && m < Math.round(1.35 * (land.near ? (land.near / 72 * 1.42) ** 2 : times)); t++) if (pair(['stone', 'iron', 'berry'][m % 3], 4 + Math.floor(rnd() * 2), old ? 19 : 24, field) >= 3) m++;
  for (let t = 0, m = 0; t < 90 && m < Math.round(140 * (land.near ? (land.near / 72 * 1.42) ** 2 : times) * (R.wood || 1) * share); t++) m += pair('tree', 14 + Math.floor(rnd() * 26), 13, wood);
  // Woods on the hillsides: they are the country's, not anybody's.
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = j * N + i; if (kind[k] !== '#' || !map.inside(i, j) || starts.some((s) => Math.hypot(s.x - i, s.y - j) < 14)) continue; const rim = kind[k + 1] !== '#' || kind[k - 1] !== '#' || kind[k + N] !== '#' || kind[k - N] !== '#', hides = kind[k - N - 1] !== '#' || kind[k - 2 * N - 2] !== '#'; if (rnd() < (rim ? land.trees.edge : land.trees.hill * (0.4 + 1.2 * bump(i, j, 5))) * (hides ? 0.35 : 1)) nodes.push({ type: 'tree', i, j }); }
  // The wood near the two halls comes out equal: the poorer side gets a little more, then the richer side a little less.
  for (let again = 1; again < sides.length; again++) for (const [from, to] of old ? [[8.5, 12], [12, 16]] : [[8.5, 14], [14, 20]]) {
    const off = (q, s) => Math.hypot(q.i + 0.5 - s.x, q.j + 0.5 - s.y), close = (o) => map.nodes.filter((q) => q.type === 'tree' && off(q, starts[o]) < to), c = sides.map(close), few = sides.reduce((p, o) => (c[o].length <= c[p].length ? o : p)), rich = sides.reduce((p, o) => (o !== few && (p === few || c[o].length > c[p].length) ? o : p)), s = starts[few], h = starts[rich]; let lack = Math.round(c[rich].length * 0.96) - c[few].length;
    for (let t = 0; t < 400 && lack > 0; t++) { const a = rnd() * Math.PI * 2, r = from + 0.5 + rnd() * (to - from - 1), i = Math.floor(s.x + Math.cos(a) * r), j = Math.floor(s.y + Math.sin(a) * r); if (!map.inside(i, j) || used[j * N + i]) continue; const got = blob('tree', i, j, Math.min(lack, 9)).filter((q) => (off(q, s) >= from && off(q, s) < to) || (used[q.j * N + q.i] = 0)); map.nodes.push(...got); lack -= got.length; }
    const q = close(rich), over = q.length - Math.round(close(few).length * 1.05), cut = new Set(over > 0 ? q.sort((a, b) => off(b, h) - off(a, h)).slice(0, over) : []); if (cut.size) map.nodes = map.nodes.filter((o) => !cut.has(o));
  }
  // A path through the wood to each of the goods near a hall, felling as few trees as possible, so that both sides walk equally far.
  { const slow = new Float32Array(n).fill(1); for (const q of map.nodes) slow[q.j * N + q.i] = q.type === 'tree' ? 2.5 : 30; const cut = new Set();
    starts.forEach((s, o) => { const d = steps(s, slow); for (const g of goods[o]) if (g.length) { let k = g.map((q) => q.j * N + q.i).sort((p, q) => d[p] - d[q])[0]; for (let c = 0; c < 60 && d[k] > 0; c++) { let best = k; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const m = k + b * N + a; if (d[m] < d[best] && !(a && b && (!walk(k + a) || !walk(k + b * N)))) best = m; } if (best === k) break; const [i, j] = [best % N - k % N, Math.floor(best / N) - Math.floor(k / N)]; cut.add(best); if (i && j) { cut.add(k + i); cut.add(k + j * N); } k = best; } } });
    map.nodes = map.nodes.filter((q) => q.type !== 'tree' || !cut.has(q.j * N + q.i)); }
  // Rice land shows its plots.
  if (R.plots !== 0) { land.plots = []; const busy = new Set(map.nodes.map((o) => o.j * N + o.i)); for (let t = 0; t < 900 && land.plots.length < 14 * times; t++) { const w = 4 + Math.floor(rnd() * 2), h = 3 + Math.floor(rnd() * 2), i = Math.floor(rnd() * N), j = Math.floor(rnd() * N); let ok = true; for (let b = -1; b <= h && ok; b++) for (let a = -1; a <= w && ok; a++) { const k = (j + b) * N + i + a; ok = map.inside(i + a, j + b) && kind[k] === 'a' && !used[k] && !busy.has(k); } if (!ok) continue; land.plots.push([i, j, w, h]); for (let b = 0; b < h; b++) for (let a = 0; a < w; a++) used[(j + b) * N + i + a] = 1; } }
  // ---- bare earth: ploughland, trodden ground, scrub
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = j * N + i; if (T[k] === T_GRASS && ((!old && land.towns.some((t) => t.trodden(i + 0.5, j + 0.5))) || (kind[k] === '^' && bump(i, j, 4) > 0.42) || (kind[k] === 'a' && bump(i, j, 3) > 0.7) || (kind[k] === '.' && bump(i, j + 50, 6) > 0.68) || starts.some((s) => Math.hypot(s.x - i, s.y - j) < 5.2 - rnd()) || (land.hamlets && land.hamlets.some((h) => Math.hypot(h.x - i, h.y - j) < 6 + bump(i, j, 3) * 4)))) T[k] = T_DIRT; }
  dig(map, land, { kind, shores, track, near }); // a backwater of the river for the side that lies farther from it: js/dock.js
  // The river and the backwater may run through a hamlet: its well then stands on the nearest dry spot, or there is none.
  const wet = (i, j) => !map.inside(i, j) || T[j * N + i] === T_WATER || T[j * N + i] === T_FORD, dry = (i, j) => { for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) if (wet(i + a, j + b)) return false; return true; };
  const ashore = (h) => { const x = Math.floor(h.x), y = Math.floor(h.y); if (land.askew || dry(x, y)) return h; let best = null, low = 1e9; for (let b = -7; b <= 7; b++) for (let a = -7; a <= 7; a++) { const d = a * a + b * b; if (d < low && dry(x + a, y + b)) { low = d; best = { x: x + a, y: y + b }; } } return best; };
  if (deck) { const calm = land.calm; land.calm = (x, y) => close(map, x, y, 4) || !!(calm && calm(x, y)); } // no buffalo under the arches
  land.sights = [...sightsOf(map, land), ...(land.hamlets || []).map(ashore).filter(Boolean).map((h) => ['well', h.x + 0.5, h.y + 0.5])];
  if (!land.askew) { // js/flora.js counts both from the old corner of the field
    land.sights = land.sights.map(([name, x, y]) => [name, x - map.off, y - map.off]);
    if (land.plots) land.plots = land.plots.map(([x, y, w, h]) => [x - map.off, y - map.off, w, h]);
  }
  land.read = () => ({ kind, high }); relief(land, map);
  for (let k = 0; k < n; k++) if (map.steep[k] && !map.out[k]) map.block[k]++;
}
// Where an army stands that has gone the share k of the way from one town to the other.
// foe: the kingdom he marches against, where there are several.
export const onWay = (land, owner, k, foe = 1 - owner) => { const own = land.ways && land.ways[owner + '-' + foe], w = own || land.way, q = w[Math.round(Math.max(0, Math.min(1, owner && !own ? 1 - k : k)) * (w.length - 1))]; return { x: q[0] + 0.5, y: q[1] + 0.5 }; };
// The good ways on foot between all halls, for matches with more than two kingdoms: land.ways['2-0'] leads from the third to the first. Also for lands that have none yet (js/ownmap.js).
export function waysOf(map, sides, care = null, rock = null) { // rock: in the middle of lay, when map.block does not know the hills yet
  const land = map.land, N = map.size, n = N * N, { terrain: T, starts } = map; if (land.ways) return; land.ways = {};
  const walk = (k) => !map.out[k] && (T[k] !== T_WATER || (map.deck && map.deck[k] > 0)) && (rock ? !rock(k) : !map.block[k]);
  if (!care) { care = new Float32Array(n).fill(1); for (let k = 0; k < n; k++) if (T[k] === T_FORD) care[k] = 3; }
  for (let o = 0; o < sides; o++) {
    const d = new Float32Array(n).fill(1e9), at = starts[o].y * N + starts[o].x, shelf = [[at]]; d[at] = 0;
    for (let q = 0; q < shelf.length; q++) for (const k of shelf[q] || []) { if (Math.floor(d[k] * 2) !== q) continue; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const m = k + b * N + a; if ((!a && !b) || m < 0 || m >= n || !walk(m) || (a && b && (!walk(k + a) || !walk(k + b * N)))) continue; const v = d[k] + (a && b ? 1.414 : 1) * care[m]; if (v < d[m]) { d[m] = v; (shelf[Math.floor(v * 2)] ??= []).push(m); } } }
    for (let e = 0; e < sides; e++) if (e !== o) { // from e back to o
      let k = starts[e].y * N + starts[e].x; const way = [[starts[e].x, starts[e].y]];
      while (d[k] > 0 && way.length < 2000) { let best = k; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const m = k + b * N + a; if (d[m] < d[best] && !(a && b && (!walk(k + a) || !walk(k + b * N)))) best = m; } if (best === k) break; k = best; way.push([k % N, Math.floor(k / N)]); }
      if (k !== at) way.push([starts[o].x, starts[o].y]); land.ways[e + '-' + o] = way;
    }
  }
}
