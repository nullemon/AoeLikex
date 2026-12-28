// What grows and stands where: which kind of tree each one is, and the small sights of the countryside (wells, carts, cattle).
// Only for the eye. The rules know trees as wood and nothing else, no way is blocked, and a map with the same seed always looks the same,
// saved games included: nothing here draws from the map's own random numbers.
import { T_DIRT, T_WATER, T_FORD, mulberry32 } from './map.js';
import { grow, holyOnes } from './grove.js';

// Pictures: tree0.png, tree1.png ... tools/blender/scenery.py makes them.
const SAL = 0, BANYAN = 1, PALMYRA = 2, MANGO = 3, SAL2 = 4, BANYAN2 = 5, BAMBOO = 6, BAMBOO2 = 7, PEEPAL = 8, NEEM = 9, PALASH = 10, DATE = 11, COCONUT = 12, ASHOKA = 13, PALASH2 = 14;
// The first choice, by chance. js/grove.js then gives every tree the picture that is shown; this one stays, because the wells and carts below draw from the same row of chance and block the way.
// Each stand of trees has its own mix. The more often a kind is named, the more of it grows.
const WOODS = {
  sal: [SAL, SAL2, SAL, SAL2, SAL, SAL2, SAL, NEEM, PALASH],
  mixed: [BANYAN, NEEM, SAL2, MANGO, NEEM, BANYAN2, ASHOKA, SAL],
  dry: [NEEM, PALMYRA, DATE, NEEM, SAL2, PALASH2, PALMYRA, BANYAN],
  grove: [MANGO, MANGO, NEEM, MANGO, ASHOKA, BANYAN2, MANGO],
  hills: [NEEM, SAL2, PALASH2, NEEM, SAL, BANYAN2, SAL2, NEEM], // the dry hills of Rajasthan
  south: [PALMYRA, COCONUT, MANGO, NEEM, BANYAN, PALMYRA, COCONUT, BANYAN2, BAMBOO, MANGO], // the Tamil country, where no sal grows
  ganga: [MANGO, BAMBOO, NEEM, MANGO, BANYAN, BAMBOO2, DATE, MANGO, PALMYRA, NEEM], // the river plain of Bihar: groves and bamboo, no sal
  aravalli: [PALASH2, NEEM, DATE, NEEM, PALASH, PALASH2, NEEM, BANYAN2, DATE], // thorn country; acacia and khejri have no picture
  coast: [PALMYRA, COCONUT, DATE, MANGO, BANYAN, PALMYRA, COCONUT, BAMBOO, NEEM], // Odisha
  plains: [NEEM, PEEPAL, DATE, NEEM, BANYAN, NEEM, DATE], // the Punjab; shisham and acacia have no picture
  sahyadri: [SAL, SAL2, BAMBOO, SAL, MANGO, SAL2, BAMBOO2, SAL, BANYAN2], // the wet hills of the west: sal stands in for teak, which has no picture
  deccan: [NEEM, MANGO, PALASH2, NEEM, BANYAN, DATE, PEEPAL, NEEM], // the dry plain behind them
  river: [DATE, BANYAN, COCONUT, BAMBOO, DATE, NEEM, COCONUT, ASHOKA],
};

// Soft hills of chance, 0..1, about `wide` tiles across.
function drift(seed, wide) {
  const at = (i, j) => { let h = Math.imul(i * 374761393 + j * 668265263 + seed * 1442695041, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  return (x, y) => {
    x /= wide; y /= wide; const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
    return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v;
  };
}

// Kept with the map: { tree: number of its picture (js/grove.js, PICS) per tile, under: what grows at the feet of the trees, used: the pictures needed, marks: [{ name, x, y, still }], fields: [{ x, y, w, h, crop, cut, at, turn }] }
export function flora(map) {
  if (map.flora) return map.flora;
  const N = map.size, T = map.terrain, tree = new Uint8Array(N * N), wood = new Uint8Array(N * N), full = new Uint8Array(N * N);
  for (const o of map.nodes) { full[o.j * N + o.i] = 1; if (o.type === 'tree') wood[o.j * N + o.i] = 1; }
  const seed = map.nodes.reduce((h, o) => (Math.imul(h, 31) + o.i * 64 + o.j) | 0, 7), rnd = mulberry32(seed ^ 0x51ed), kind = drift(seed, 6.5), clump = drift(seed + 9, 2.6);
  const count = (f, i, j, r) => { let n = 0; for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) if ((a || b) && map.inside(i + a, j + b)) n += f[(j + b) * N + i + a]; return n; };
  const wet = new Uint8Array(N * N); for (let k = 0; k < N * N; k++) wet[k] = T[k] === T_WATER || T[k] === T_FORD ? 1 : 0;

  for (const o of map.nodes) {
    if (o.type !== 'tree') continue;
    const { i, j } = o, k = j * N + i, near = count(wood, i, j, 1), water = count(wet, i, j, 3), g = kind(i, j), c = clump(i, j);
    // sal stands in the heart of a wood; bamboo closes in at its edge
    const set = map.land.woods || (water ? 'river' : g < 0.40 ? 'sal' : g < 0.58 ? 'mixed' : g < 0.76 ? 'dry' : 'grove');
    const list = WOODS[set] || WOODS.mixed; let t = list[Math.floor(rnd() * list.length)];
    if (near <= 5 && c > (map.land.woods ? 0.80 : 0.60) && !['dry', 'hills', 'plains', 'aravalli', 'deccan'].includes(set)) t = rnd() < 0.5 ? BAMBOO : BAMBOO2;
    else if ((t === PALASH || t === PALASH2) && (near >= 7 || rnd() < 0.5)) t = ['aravalli', 'ganga', 'south', 'plains', 'deccan', 'sahyadri'].includes(set) ? NEEM : SAL; // a flame here and there; deep in the wood it would hardly be seen
    if (t === COCONUT && map.land.inland) t = PALMYRA; // none so far from the sea
    tree[k] = t;
  }
  // The sights. `open`: the ground there is free, dry and not under anything.
  const marks = [], fields = [], taken = map.steep ? Uint8Array.from(full, (v, k) => v || map.steep[k]) : Uint8Array.from(full), open = (x, y, r) => {
    if (map.land.keep && map.land.keep(x - map.off, y - map.off)) return false; // the battle wants this ground for itself
    for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const i = Math.floor(x) + a, j = Math.floor(y) + b; if (!map.inside(i, j) || taken[j * N + i] || wet[j * N + i]) return false; }
    return true;
  };
  const put = (name, x, y, r, still) => { marks.push({ name, x, y, still }); for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const i = Math.floor(x) + a, j = Math.floor(y) + b; if (map.inside(i, j)) taken[j * N + i] = 1; } };
  const far = (x, y, d) => marks.every((m) => Math.hypot(m.x - x, m.y - y) > d), home = (x, y) => Math.min(...map.starts.map((s) => Math.hypot(s.x - x, s.y - y)));
  // Tries places until `n` of them fit. from, to: how far from the nearer hall; gap: how far from the other sights.
  const place = (name, n, r, from, to, gap, still, fit = () => true) => {
    for (let t = 0; t < 700 && n > 0; t++) { const x = 3.5 + Math.floor(rnd() * (N - 6)), y = 3.5 + Math.floor(rnd() * (N - 6)), d = home(x, y); if (d > from && d < to && off(x, y) > (name === 'pond' ? 4 : 1.3) && open(x, y, r) && far(x, y, gap) && fit(x, y)) { put(name, x, y, r, still); n--; } }
  };
  const by = (f, r, lo, hi) => (x, y) => { const n = count(f, Math.floor(x), Math.floor(y), r); return n >= lo && n <= hi; }, edge = by(wood, 1, 0, 0), seen = (x, y) => !count(wood, Math.floor(x) + 2, Math.floor(y) + 2, 1) && ![0, 1].some((q) => [1, 2, 3].some((p) => map.inside(x + p | 0, y + p + q | 0) && (wood[(y + p + q | 0) * N + (x + p | 0)] || wood[(y + p | 0) * N + Math.min(N - 1, x + p + q | 0)]))), shade = (x, y) => seen(x, y) && by(wood, 2, 1, 9)(x, y); // near a wood, but not hidden behind it
  // How far from the straight ways between the halls and the fords, where most people walk.
  const ways = map.starts.slice(0, 2).flatMap((s) => map.fords.map((q) => [s.x, s.y, q.x, q.y]));
  const off = (x, y) => Math.min(...ways.map(([a, b, c, d]) => { const t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2))); return Math.hypot(x - a - (c - a) * t, y - b - (d - b) * t); }));
  // Steps to the water, on the bank that faces us.
  for (const w of map.land.real ? [] : [-22, 22, -58, 56]) { // real country has only the stone works its battle names (land.sights)
    const real = map.land.open, at = map.fords.length && !map.battle && !real ? Math.round(w * 0.34) : 0; // the river runs slantwise in an open match
    for (let s = real ? N - map.H + 6 : N - 12 + at; s < (real ? N + map.H - 6 : N + 10 + at); s++) { const i = Math.round((s + w) / 2), j = s - i; if (map.inside(i, j) && wet[j * N + i]) {
      if (T[j * N + i] === T_WATER && open(i - 1.5, j - 1.5, 1) && open(i - 2.5, j - 0.5, 0) && open(i - 0.5, j - 2.5, 0)) {
        const x = i + 0.05, y = j + 0.05; put('ghat', x, y, 2, true); // with a shelter and a lamp on its platform
        marks.push({ name: 'pavilion', x: x - 1.87, y: y - 0.83, still: true }, { name: 'lamp', x: x - 0.60, y: y - 1.94, still: true });
      }
      break;
    } }
  }
  // No plough goes over rock: neither beside a steep slope nor among crags and in the scrub of dry hills.
  const rocky = (x, y, w, h) => {
    let held = 0; const crags = !map.relief && (map.land.rock || ['hills', 'aravalli'].includes(map.land.woods));
    for (let j = y - 2; j < y + h + 2; j++) for (let i = x - 2; i < x + w + 2; i++) { if (!map.inside(i, j)) continue; const k = j * N + i; if ((map.steep && map.steep[k]) || (map.relief && map.relief[k] > 0.55)) return true; if (crags) held += map.land.rock ? map.land.rock(i + 0.5, j + 0.5) > 0.4 : full[k]; }
    return held > (w + 4) * (h + 4) * 0.12;
  };
  // Every field its own outline (cut: 0 whole, 1 a corner off, 2 a corner left out, 3 one side slanting; at: which corner), its own way of the plough (turn)
  // and its own state (crop: 0 ploughed, 1 stubble after the harvest, 2 young green). Only stubble has a stack beside it.
  const field = (x, y, w, h) => { const q = Math.imul(x * 7349 + y * 9151 + seed, 2654435761) >>> 0, n = fields.length, f = { x, y, w, h, crop: (n + ((seed >>> 3) & 3)) % 3, cut: (n + (q >>> 9) % 2 + (seed >>> 7 & 3)) & 3, at: q >>> 13 & 3, turn: q >>> 17 & 1 }; if (f.crop === 2 && map.land.dry) f.crop = 0; fields.push(f); return f; };
  // Fields a short walk from each hall.
  for (const s of map.starts) for (let t = 0, n = 0; t < 260 && n < 2; t++) {
    const w = 5 - (t > 90) - (t > 170), h = 4 - (t > 130), a = rnd() * 6.283, d = 8 + rnd() * 7, x = Math.round(s.x + Math.cos(a) * d - w / 2), y = Math.round(s.y + Math.sin(a) * d - h / 2);
    let ok = true;
    for (let b = -1; b <= h && ok; b++) for (let c = -1; c <= w && ok; c++) ok = map.inside(x + c, y + b) && !(map.land.keep && map.land.keep(x + c - map.off, y + b - map.off)) && !taken[(y + b) * N + x + c] && !wet[(y + b) * N + x + c] && Math.max(Math.abs(x + c - s.x), Math.abs(y + b - s.y)) > 5;
    if (!ok || rocky(x, y, w, h)) continue;
    const f = field(x, y, w, h); n++;
    for (let b = 0; b < h; b++) for (let c = 0; c < w; c++) taken[(y + b) * N + x + c] = 1;
    if (f.crop === 1 && map.inside(x + w, y) && !taken[y * N + x + w]) put('haystack', x + w + 0.45, y + 0.5, 0, true);
  }
  for (const [x, y, w, h] of map.land.plots || []) if (!rocky(x + map.off, y + map.off, w, h)) field(x + map.off, y + map.off, w, h); // real fields
  const STILL = new Set(['well', 'cart', 'haystack', 'herostone', 'pond', 'lamp', 'log1']);
  for (const [name, x, y] of map.land.sights || []) put(name, x + map.off, y + map.off, name === 'pond' || name.startsWith('kund') ? 2 : 0, STILL.has(name) || name.startsWith('kund')); // what a battle has set out by hand
  for (const [x, y, look] of map.land.huts || []) { marks.push({ name: 'hut', x: x + 1, y: y + 1, tx: x, ty: y, look, still: true }); for (let b = -1; b <= 2; b++) for (let c = -1; c <= 2; c++) if (map.inside(x + c, y + b)) taken[(y + b) * N + x + c] = 1; } // the villages of an open match (js/regions.js); those of a battle: js/bigland.js
  if (!map.land.real) place('pond', 2, 2, 17, 99, 14, true, by(wet, 5, 0, 0));
  place('peafan', 4, 1, 8, 45, 9, false, shade);
  place('well', map.land.wells ?? 4, 1, 8, 40, 12, true, edge); // a battle about thirst has none but its own
  if (!map.land.real) place('herostone', 3, 0, 14, 99, 12, true);
  place('cart', 3, 1, 8, 40, 9, true, edge);
  for (const m of marks.filter((o) => o.name === 'cart')) if (open(m.x + 1, m.y + 2, 0)) put('cow2', m.x + 0.6, m.y + 2.1, 0); // the ox rests by his cart
  place('cow', 4, 1, 7, 30, 7, false, shade); place('cow2', 2, 1, 9, 40, 7, false, shade); place('cow3', 4, 1, 7, 40, 6, false, seen);
  place('peacocks', 3, 0, 9, 99, 10, false, shade);
  // Buffalo lie in the river, near the bank and away from the fords.
  for (let t = 0, n = 0; t < 900 && n < 6; t++) {
    const i = Math.floor(rnd() * N), j = Math.floor(rnd() * N), k = j * N + i, b = count(wet, i, j, 1);
    if (T[k] !== T_WATER || b < (map.land.boats ? 4 : 6) || count(T.map((q) => (q === T_FORD ? 1 : 0)), i, j, 3)) continue;
    let x = 0, y = 0, c = 0; for (let q = -2; q <= 2; q++) for (let p = -2; p <= 2; p++) if (map.inside(i + p, j + q) && wet[(j + q) * N + i + p]) { x += i + p + 0.5; y += j + q + 0.5; c++; }
    x /= c; y /= c; // well out in the stream
    if (map.land.calm && map.land.calm(x, y)) continue; // the boats of a yard lie here (js/dock.js)
    if (map.land.boats) { if (b > 7) continue; x = i + 0.5; y = j + 0.5; } // where boats sail (land.boats) they lie in the shallows right under the bank, out of the fairway
    if (Math.min(x, y) > 3 && Math.max(x, y) < N - 3 && !marks.some((m) => Math.hypot(m.x - x, m.y - y) < (m.name === 'buffalo' && n % 2 ? 1.7 : 4))) { marks.push({ name: 'buffalo', x, y }); n++; }
  }
  const holy = sacred(map, seed, marks, fields, { open, home, off, put, lone: (x, y) => seen(x, y) && !count(wood, Math.floor(x), Math.floor(y), 2) });
  marks.sort((a, b) => a.x + a.y - b.x - b.y); const all = grow(map, tree, seed);
  map.flora = { ...all, used: [...new Set([...all.used, ...holy])], marks, fields };
  return map.flora;
}

// Pipal, banyan and khejri are holy to many people, so nobody fells them. They are sights, not wood: old single trees by a well, near a village, along a road, at a field.
// Nobody can choose, cut or burn them, or build over them. Own chance, so that everything else stays where it was. Gives the names of the pictures.
const DRY = new Set(['dry', 'hills', 'aravalli', 'plains', 'deccan']), COLD = new Set(['snow']);
function sacred(map, seed, marks, fields, { open, home, off, put, lone }) {
  const L = map.land, N = map.size, names = new Set(); if (COLD.has(L.woods)) return names;
  const rnd = mulberry32(seed ^ 0x3a7d), dry = DRY.has(L.woods), mine = [], far = (x, y) => mine.every((m) => Math.hypot(m.x - x, m.y - y) > 9);
  const own = Object.fromEntries(['banyan', 'peepal', 'khejri'].map((k) => { const all = holyOnes(k); const n = all.length ? all[Math.floor(rnd() * all.length)] : null; return [k, k === 'peepal' && rnd() < 0.5 && all.includes('peepal_1') ? 'peepal_1' : n]; })); // peepal_1 has the round brick seat of a village; // one of each kind on a map, so that few pictures are fetched
  // The middle of every road, a point each half tile: the trees stand beside it, so that an army has its way.
  const way = []; for (const r of L.roads || []) { const l = (r.line || r).filter((p) => Array.isArray(p) && Number.isFinite(p[0]) && Number.isFinite(p[1])); for (let q = 1; q < l.length; q++) { const [a, b] = l[q - 1], [c, d] = l[q], n = Math.ceil(Math.hypot(c - a, d - b) * 2) || 1; for (let t = 0; t < n; t++) way.push([a + ((c - a) * t) / n + map.off, b + ((d - b) * t) / n + map.off]); } }
  const beside = (x, y) => way.every(([a, b]) => Math.hypot(a - x, b - y) > 3);
  const plant = (kinds, x, y) => {
    x = Math.floor(x) + 0.5; y = Math.floor(y) + 0.5; const name = own[kinds[Math.floor(rnd() * kinds.length)]];
    if (!name || home(x, y) < 7.5 || !far(x, y) || !open(x, y, 1) || !lone(x, y) || !beside(x, y)) return false; // never at the edge of a wood, where it might be taken for one of its trees
    put(name, x, y, 1, true); const m = marks[marks.length - 1]; m.holy = true; mine.push(m); names.add(name); return true;
  };
  const shady = dry ? ['peepal', 'peepal', 'banyan'] : ['banyan', 'peepal'], thorn = dry ? ['khejri'] : shady;
  for (const w of marks.filter((m) => m.name === 'well')) if (rnd() < 0.7) for (const [a, b] of [[-3, 0], [0, -3], [-3, 1], [1, -3], [-3, -2]]) if (plant(shady, w.x + a, w.y + b)) break; // behind it, so that the well is seen
  for (const s of map.starts) for (let t = 0; t < 60; t++) { const a = rnd() * 6.283, d = 8 + rnd() * 6, x = s.x + Math.cos(a) * d, y = s.y + Math.sin(a) * d; if (off(x, y) > 2.5 && plant(shady, x, y)) break; }
  for (let t = 0, n = 0; way.length && t < 120 && n < 2; t++) { const [x, y] = way[Math.floor(rnd() * way.length)], a = rnd() * 6.283; if (plant(shady, x + Math.cos(a) * 3.8, y + Math.sin(a) * 3.8)) n++; }
  let n = 0; for (const f of fields) if (n < 3) for (const [x, y] of [[f.x - 1.5, f.y - 1.5], [f.x + f.w + 1.5, f.y - 1.5], [f.x - 1.5, f.y + f.h + 1.5]]) if (rnd() < 0.7 && plant(thorn, x, y)) { n++; break; }
  if (dry) for (let t = 0, k = 0; t < 200 && k < 3; t++) if (plant(['khejri'], 4 + rnd() * (N - 8), 4 + rnd() * (N - 8))) k++; // the lonely tree of the dry country
  return names;
}
// Where a battle, or a game kept before, has set something of its own, the old tree was never there. only: do so for these tiles too. Gives the tiles.
export function makeRoom(map, taken, only) {
  const F = flora(map), N = map.size, gone = [];
  F.marks = F.marks.filter((m) => { if (!m.holy) return true; const i = Math.floor(m.x), j = Math.floor(m.y), k = j * N + i; if (!(only && only.includes(k)) && !map.occ[k] && !taken(m)) return true; map.setBlock(i, j, 1, 0, false); gone.push(k); return false; });
  return gone;
}
