// Real country for a battle. tools/geo/land.py cuts it from measured heights and writes js/lands/<name>.js; here it becomes the `land` of a mission (js/map.js, layOut).
// A mission says   import khamnor from '../lands/haldighati.js';   land: khamnor.with({ starts: [...], soil, sights, keep, woods ... })   or only   land: 'haldighati'
// Every place is counted in tiles on the old 72-tile square, without O, as everywhere in js/missions/. What a mission can ask, also before a game has begun:
//   at(lat, lon) -> [x, y]      where(x, y) -> [lat, lon]      marks.<name> -> [x, y]      road(name) and river(name) -> rows of points
//   kind(x, y): '.' open, '^' slope with scrub, '#' too steep to walk, '~' water, '=' ford, 'd' bank or dry bed, 'f' forest, 'a' fields, 't' town
//   height(x, y): metres above the sea       open(x, y): below 0 where one can walk, else how many tiles inside the hill (as know() in pratap_land.js wants it)
//   north: where north points on the screen, degrees clockwise from the top. metres: to a tile, on average. across, down: which km got how much room.
const O = 29, RIM = 3, CODE = Array.from({ length: 92 }, (_, n) => String.fromCharCode(35 + n)).filter((c) => !"\\`'".includes(c)), SIGN = new Map(CODE.map((c, n) => [c, n]));
const MOVE = 91, GRID = 350; // js/map.js; GRID: the grid of a wide land, whatever its size
export const LANDS = {}; // those that have been fetched, by name

const hash = (i, j) => { let h = Math.imul(i * 374761393 + j * 668265263, 1274126177); h ^= h >>> 15; return ((Math.imul(h, 1103515245) ^ (h >>> 13)) >>> 0) / 4294967296; };
const bump = (x, y, wide) => { // soft hills of chance, 0 to 1
  x /= wide; y /= wide; const i = Math.floor(x), j = Math.floor(y), u = (x - i) ** 2 * (3 - 2 * (x - i)), v = (y - j) ** 2 * (3 - 2 * (y - j));
  return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v;
};
const along = (x, from, to) => { let k = 1; while (k < from.length - 1 && x > from[k]) k++; return to[k - 1] + (x - from[k - 1]) * (to[k] - to[k - 1]) / (from[k] - from[k - 1]); };
export const round = (p) => { // bends without corners
  for (let n = 0; n < 3 && p.length > 2; n++) { const q = [p[0]]; for (let k = 0; k < p.length - 1; k++) { const [a, b] = p[k], [c, d] = p[k + 1]; q.push([a * 0.75 + c * 0.25, b * 0.75 + d * 0.25], [a * 0.25 + c * 0.75, b * 0.25 + d * 0.75]); } q.push(p[p.length - 1]); p = q; }
  return p;
};
export const apart = (x, y, row) => { // tiles from a row of points joined by straight lines
  let best = 1e9;
  for (let k = 1; k < row.length; k++) { const [a, b] = row[k - 1], [c, d] = row[k], t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2 || 1))); best = Math.min(best, Math.hypot(x - a - (c - a) * t, y - b - (d - b) * t)); }
  return best;
};

// How thickly trees stand, as a share of the tiles; on slopes only in some places, about a third of them. The rock is painted (js/ground.js): crags would add stone to be mined. A mission changes single ones: with({ trees: { slope: 0.05 } })
const TREES = { edge: 0.10, hill: 0.07, slope: 0.40, plain: 0.02, forest: 0.62, crags: 0 };

function depth(kind, N) { // tiles from the open ground, inside a hill
  const deep = Float32Array.from(kind, (k) => (k === '#' ? 99 : 0)), step = (i, j, p, q) => { if (p >= 0 && q >= 0 && p < N && q < N) deep[j * N + i] = Math.min(deep[j * N + i], deep[q * N + p] + (p !== i && q !== j ? 1.414 : 1)); };
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { step(i, j, i - 1, j); step(i, j, i, j - 1); step(i, j, i - 1, j - 1); step(i, j, i + 1, j - 1); }
  for (let j = N - 1; j >= 0; j--) for (let i = N - 1; i >= 0; i--) { step(i, j, i + 1, j); step(i, j, i, j + 1); step(i, j, i + 1, j + 1); step(i, j, i - 1, j + 1); }
  return deep;
}

export function real(data) {
  const { W, H, centre, north, across, down, stretch = [1, 1] } = data, N = W + H, mid = N / 2 - O, a = north * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), deg = 6371.0088 * Math.PI / 180, ky = deg * stretch[1], kx = deg * Math.cos(centre[0] * Math.PI / 180) * stretch[0];
  let got = null, all = null, alone = Boolean(data.lay); const bare = { W: data.W, H: data.H, N: data.W + data.H + 2 * MOVE, rivers: [], roads: [], plots: [], huts: [], sights: [], ore: [], herds: [], villages: [], none: true }; if (data.far) data.far.N = GRID; // alone: only the field of the battle is asked, as js/bigland.js does while it lays it out
  const kept = (i, j) => Math.abs(i + j + 1 - N) <= H + RIM && Math.abs(i - j) <= W + RIM;
  const read = () => (alone ? field() : all ||= country(data, data.far || bare, field(), within));
  const within = (i, j) => { const s = Math.abs(i + j + 1 - N), d = Math.abs(i - j); return s <= H && d <= W && s + d <= H + W - 6; }; // in the grid of the field; its four outermost corners belong to the country (land.py closes them)
  const field = () => { // unpacked when first needed
    if (got) return got;
    const kind = new Array(N * N).fill('#'), high = new Float32Array(N * N), rows = data.ground.split('|'); let at = 0;
    for (let j = 0; j < N; j++) for (let i = 0, c = 0; i < N; i++) if (kept(i, j)) { kind[j * N + i] = rows[j][c++]; high[j * N + i] = data.low + data.step * (SIGN.get(data.high[at]) * CODE.length + SIGN.get(data.high[at + 1])); at += 2; }
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (!kept(i, j)) { // beyond the rim: as at the nearest kept place
      const s = Math.max(-H - 1, Math.min(H + 1, i + j + 1 - N)), d = Math.max(-W - 1, Math.min(W + 1, i - j)), x = Math.max(0, Math.min(N - 1, (s + d + N - 1) >> 1)), y = Math.max(0, Math.min(N - 1, (s - d + N - 1) >> 1));
      if (kept(x, y)) { high[j * N + i] = high[y * N + x]; kind[j * N + i] = kind[y * N + x]; }
    }
    return got = { kind, high, deep: depth(kind, N), N, O };
  };
  const tile = (x, y) => { const { N, O } = read(); return Math.max(0, Math.min(N - 1, Math.floor(y + O))) * N + Math.max(0, Math.min(N - 1, Math.floor(x + O))); };
  const kind = (x, y) => read().kind[tile(x, y)], shut = (x, y) => kind(x, y) === '#';
  const roads = data.roads.map((r) => r.line), byName = (list, name) => { const r = list.find((q) => q.name === name) || (name === undefined && list[0]); if (!r) throw new Error(`${data.name} has no "${name}"`); return r.line; };
  const base = {
    ...data, N, real: true, roads, trees: data.trees || {}, read, within, bare, stamp: (data.stamp ^ (data.far ? data.far.stamp : 0) ^ GRID) >>> 0, // GRID: in a saved game every place counts from its corner
    narrow(f) { const was = alone; alone = true; try { return f(); } finally { alone = was; } }, // f() sees only the field of the battle
    onField: (x, y) => within(Math.floor(x + O), Math.floor(y + O)),
    at(lat, lon) { const e = (lon - centre[1]) * kx, n = (lat - centre[0]) * ky, d = along(e * ca + n * sa, across.km, across.at), s = along(e * sa - n * ca, down.km, down.at); return [(s + d) / 2 + mid, (s - d) / 2 + mid]; },
    where(x, y) { const u = along(x - y, across.at, across.km), v = along(x + y - 2 * mid, down.at, down.km); return [centre[0] + (u * sa - v * ca) / ky, centre[1] + (u * ca + v * sa) / kx]; },
    road: (name) => byName(data.roads, name), river: (name) => byName(data.rivers, name), kind, shut,
    height: (x, y) => read().high[tile(x, y)], open: (x, y) => { const d = read().deep[tile(x, y)]; return d ? d : -1; },
    water: (x, y) => ({ '~': 1, '=': 2 })[kind(x, y)] || 0,
    earth: (x, y) => { const k = kind(x, y); return k === 'd' || k === 't' || (k === '^' && bump(x, y, 4) > 0.42) || (k === '.' && bump(x, y + 50, 6) > 0.62) || (k === 'a' && bump(x, y, 3) > 0.7); },
    grow(x, y, rnd) {
      const k = kind(x, y), T = { ...TREES, ...this.trees }; if ('~=dat'.includes(k)) return null;
      if (k !== '#') {
        if (roads.some((r) => apart(x, y, r) < 2.2)) return null;
        const c = bump(x + 90, y, 4.5); return rnd() < (k === 'f' ? T.forest : k === '^' ? (c > 0.60 ? T.slope : 0) : c > 0.83 ? T.plain * 15 : 0) ? 'tree' : null;
      }
      const deep = read().deep[tile(x, y)], hides = [1, 2].some((q) => !shut(x - q, y - q)); // tall trees right in front of a way would hide who walks on it
      const r = rnd(), n = (deep < 2.3 ? T.edge : T.hill * (0.4 + 1.2 * bump(x, y, 5))) * (hides ? 0.35 : 1);
      return r < n ? 'tree' : deep < 2.3 && r > 1 - T.crags ? 'stone' : null;
    },
    keep: (x, y) => kind(x, y) === '#', // no wells, carts or cattle on the crags; a mission may name more ground
    starts: [[mid + H / 4, mid + H / 4], [mid - H / 4, mid - H / 4]],
    with(more) { const keep = more.keep; return Object.assign(Object.create(null), this, more, keep ? { keep: (x, y) => shut(x, y) || keep(x, y) } : null); },
  };
  return LANDS[data.name] = base;
}

// The field of a battle and the country round it (data.far, tools/geo/bigland.py) in one grid. ground: runs of signs; high: a coarse net of heights, one each few steps.
const SIGNS = { A: '.', B: '^', C: '#', D: '~', E: '=', F: 'd', G: 'f', H: 'a', I: 't' };
function country(data, F, small, within) {
  const { W, H, N } = F, M = small.N, kind = new Array(N * N).fill('#'), high = new Float32Array(N * N), [p, q, cell] = F.grid || [0, 0, 1], net = Float32Array.from({ length: p * q }, (_, n) => F.low + F.step * (SIGN.get(F.high[2 * n]) * CODE.length + SIGN.get(F.high[2 * n + 1])));
  const e = (N - (F.of || 310)) / 2; // of: the grid the country was cut in (310 at first); what lay beyond its edge was never stored
  const kept = (i, j) => Math.abs(i + j + 1 - N) <= H + RIM && Math.abs(i - j) <= W + RIM && i >= e && j >= e && i < N - e && j < N - e, core = (i, j) => i >= MOVE && j >= MOVE && i < MOVE + M && j < MOVE + M && within(i - MOVE, j - MOVE);
  const lie = (i, j) => { const x = Math.max(0, Math.min(p - 1.001, (i - j + W + cell) / cell)), y = Math.max(0, Math.min(q - 1.001, (i + j + 1 - N + H + cell) / cell)), a = Math.floor(x), b = Math.floor(y), u = x - a, v = y - b; return (net[b * p + a] * (1 - u) + net[b * p + a + 1] * u) * (1 - v) + (net[(b + 1) * p + a] * (1 - u) + net[(b + 1) * p + a + 1] * u) * v; };
  if (F.none) { // rock all round the field
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const s = Math.max(4 - H, Math.min(H - 4, i + j + 1 - N)), d = Math.max(4 - W, Math.min(W - 4, i - j)), x = (s + d + N - 1) >> 1, y = (s - d + N - 1) >> 1, m = (Math.max(0, y - MOVE)) * M + Math.max(0, x - MOVE), k = j * N + i; high[k] = small.high[m]; if (core(i, j)) { const q = (j - MOVE) * M + i - MOVE; kind[k] = small.kind[q]; high[k] = small.high[q]; } }
    return { kind, high, deep: depth(kind, N), N, O: O + MOVE };
  }
  const runs = F.ground.matchAll(/([A-I])([0-9a-z]*)/g); let sign = '', left = 0;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = j * N + i; if (!kept(i, j)) continue; if (core(i, j)) { const m = (j - MOVE) * M + i - MOVE; kind[k] = small.kind[m]; high[k] = small.high[m]; continue; }
    if (!left) { const r = runs.next().value; sign = SIGNS[r[1]]; left = r[2] ? parseInt(r[2], 36) : 1; } left--; kind[k] = sign; high[k] = lie(i, j);
  }
  // the coarse net and the fine heights of the field meet without a step: what is left between them at the seam fades out over some tiles
  const SOFT = 7, d0 = M + 2 * MOVE - 1, w = data.W, h = data.H;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = j * N + i; if (!kept(i, j) || core(i, j)) continue; const s = i + j - d0 + 0, d = i - j, a = Math.max(-h + 2, Math.min(h - 2, s)), b = Math.max(-w + 2, Math.min(w - 2, d)), g = (Math.abs(s - a) + Math.abs(d - b)) / 2; if (g > SOFT) continue; const x = (a + b + d0) >> 1, y = (a - b + d0) >> 1; if (core(x, y)) high[k] += (high[y * N + x] - lie(x, y)) * (1 - g / SOFT); }
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (!kept(i, j)) { // beyond the rim: as at the nearest kept place
    const s = Math.max(-H - 1, Math.min(H + 1, i + j + 1 - N)), d = Math.max(-W - 1, Math.min(W + 1, i - j)), x = Math.max(0, Math.min(N - 1, (s + d + N - 1) >> 1)), y = Math.max(0, Math.min(N - 1, (s - d + N - 1) >> 1)); if (kept(x, y)) { high[j * N + i] = high[y * N + x]; kind[j * N + i] = kind[y * N + x]; }
  }
  // trail: a known path that the measured ground, 22 metres to a tile, shows as too steep: feet have worn it into the slope
  if (data.trail) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (kind[j * N + i] === '#' && apart(i + 0.5 - O - MOVE, j + 0.5 - O - MOVE, data.trail) < 1.7) kind[j * N + i] = '^';
  // ways: known ways of the same sort that go through the field of the battle: [{ line, wide }]. Only the wide land has them; the trees that chance has set there are left out (js/bigland.js).
  const open = data.ways ? new Uint8Array(N * N) : null; if (open) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (kept(i, j) && data.ways.some((w) => apart(i + 0.5 - O - MOVE, j + 0.5 - O - MOVE, w.line) < (w.wide || 1.7))) { const k = j * N + i; if (kind[k] === '#') kind[k] = '^'; open[k] = 1; }
  return { kind, high, deep: depth(kind, N), N, O: O + MOVE, ways: open };
}

// What js/map.js keeps of it for the rules and the painters: arrays with one number for each tile.
export function relief(land, map) {
  const { kind, high } = land.read(), N = map.size, n = N * N, soft = (f, times = 1) => { // evened out with the tiles around
    for (let t = 0; t < times; t++) { const g = new Float32Array(n); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { let s = 0, w = 0; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const x = i + a, y = j + b; if (x < 0 || y < 0 || x >= N || y >= N) continue; const q = (2 - Math.abs(a)) * (2 - Math.abs(b)); s += f[y * N + x] * q; w += q; } g[j * N + i] = s / w; } f = g; }
    return f;
  };
  map.high = high; map.steep = Uint8Array.from(kind, (k) => (k === '#' ? 1 : 0)); map.north = land.north;
  const crag = soft(Float32Array.from(kind, (k) => (k === '#' ? 1 : k === '^' ? 0.55 : 0))); map.relief = crag.map((v, k) => (map.steep[k] ? Math.max(0.8, v) : Math.min(0.78, v)));
  map.bank = soft(Float32Array.from(kind, (k) => (k === 'd' ? 1 : 0)));
  // The smooth course of the water for the painter: 1 in the stream, 0 on land, 0.5 exactly at the bank, falling evenly over two tiles. The rules keep to whole tiles, which follow it as closely as they can.
  const wet = Float32Array.from(kind, (k) => (k === '~' || k === '=' ? 1 : 0)), lines = land.rivers.filter((r) => !r.dry).map((r) => ({ w: r.width / 2, line: round(r.line) })); map.wash = soft(wet);
  const shore = land.shores || new Float32Array(n).fill(1e9); if (!land.shores) for (const { w, line } of lines) for (let q = 1; q < line.length; q++) { // only the tiles near each piece of a river
    const [a, b] = line[q - 1], [c, d] = line[q], r = w + 2.1, l = (c - a) ** 2 + (d - b) ** 2 || 1, lo = (u, v) => Math.max(0, Math.floor(Math.min(u, v) - r + map.off - 0.5)), hi = (u, v) => Math.min(N - 1, Math.ceil(Math.max(u, v) + r + map.off - 0.5));
    for (let j = lo(b, d); j <= hi(b, d); j++) for (let i = lo(a, c); i <= hi(a, c); i++) { const x = i + 0.5 - map.off, y = j + 0.5 - map.off, t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / l)), v = Math.hypot(x - a - (c - a) * t, y - b - (d - b) * t) - w; if (v < shore[j * N + i]) shore[j * N + i] = v; }
  }
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = j * N + i, best = shore[k]; if (best < 2) map.wash[k] = Math.max(0, Math.min(1, 0.5 - best / 2)); // farther off, as in a tank, the tiles speak
  }
  // Light from the upper left of the screen. Its strength follows the country, so that low hills are seen as well as high ones.
  const h = soft(high, 2), lean = new Float32Array(n), at = (i, j) => h[Math.max(0, Math.min(N - 1, j)) * N + Math.max(0, Math.min(N - 1, i))]; let sum = 0, c = 0;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const right = at(i + 1, j - 1) - at(i - 1, j + 1), low = at(i + 1, j + 1) - at(i - 1, j - 1), v = right * 0.6 + low * 0.8; lean[j * N + i] = v; if (!map.out[j * N + i]) { sum += v * v; c++; } }
  const k = 0.115 / Math.max(3, Math.sqrt(sum / c)); map.shade = soft(lean.map((v) => 1 + Math.max(-0.28, Math.min(0.18, v * k))), 1);
  const wide = [...land.rivers].filter((r) => !r.dry).sort((p, q) => q.width - p.width)[0]; map.rivers = land.rivers;
  if (wide) { const [a, b] = wide.line[0], [x, y] = wide.line[wide.line.length - 1], l = Math.hypot(x - a, y - b) || 1; map.flow = { x: (x - a) / l, y: (y - b) / l }; }
}

// Trees grow by chance and may close a glade in. A way is cut to every glade of 6 tiles or more, through as few trees as possible, so that nobody who is put there is shut in.
// keep: tiles whose trees are left alone (the field of a battle inside a large land).
export function clearings(map, keep = null) {
  const N = map.size, n = N * N, T = map.terrain, grown = new Uint8Array(n), ground = (k) => !map.out[k] && !map.steep[k] && T[k] !== 2, cost = new Int32Array(n).fill(1e9), from = new Int32Array(n).fill(-1), part = new Int32Array(n).fill(-1), sizes = [], cut = new Set();
  for (const o of map.nodes) grown[o.j * N + o.i] = 1;
  for (let k = 0; k < n; k++) if (ground(k) && !grown[k] && part[k] < 0) { const go = [k]; part[k] = sizes.length; for (const q of go) for (const d of [1, -1, N, -N]) if (ground(q + d) && !grown[q + d] && part[q + d] < 0) { part[q + d] = sizes.length; go.push(q + d); } sizes.push(go.length); }
  const main = sizes.indexOf(Math.max(...sizes)), shelf = [[]]; for (let k = 0; k < n; k++) if (part[k] === main) { cost[k] = 0; shelf[0].push(k); }
  for (let c = 0; c < shelf.length; c++) for (const k of shelf[c] || []) if (cost[k] === c) for (const d of [1, -1, N, -N]) { const q = k + d, v = c + (grown[q] && keep && keep[q] ? 99 : grown[q]); if (q >= 0 && q < n && ground(q) && v < cost[q]) { cost[q] = v; from[q] = k; (shelf[v] ??= []).push(q); } }
  const done = new Set([main]);
  for (let k = 0; k < n; k++) if (part[k] >= 0 && sizes[part[k]] >= 6 && !done.has(part[k]) && cost[k] < (keep ? 99 : 1e9)) { done.add(part[k]); for (let q = k; q >= 0; q = from[q]) if (grown[q] && !(keep && keep[q])) cut.add(q); }
  if (cut.size) map.nodes = map.nodes.filter((o) => !cut.has(o.j * N + o.i));
}
