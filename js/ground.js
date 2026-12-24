// Paints the land and water. Every surface is a repeating pixel texture (tools/blender/ground_tex.py); this file
// decides which one shows at each pixel, with ragged edges where they meet, and scatters small plants and stones.
// Water is left partly see-through: the renderer draws the moving water underneath (js/water.js), so the bed shows in the shallows.
// Slow changes (how near the river, how worn, how the land rises) are worked out on a coarse grid and blended in between.
import { TILE_W, TILE_H } from './data.js';
import { LOOK, LOOKS } from './looks.js';
import { T_DIRT, T_WATER, T_FORD, mulberry32 } from './map.js';
import { flora } from './flora.js';
import { makeFoam, RAPID_KINDS } from './water.js';

const HW = TILE_W / 2, HH = TILE_H / 2, NS = 256;
export const GROUND_FILES = ['grass', 'drygrass', 'dirt', 'forest', 'sand', 'riverbed', 'fallow', 'paving'];
export const GROUND_SHEETS = ['water', 'rapids', 'bits', 'plants']; // used as they are
const BITS = 8; // loose bits: this many of each kind in a row; rows: green grass, dry grass, leaves, pebbles
let noise = null, tex = null; // tex: [full size, half size for the view as a whole]
export const groundDensity = (low) => tex[low ? 1 : 0].dens; // texture pixels per map pixel

function makeNoise() {
  const rnd = mulberry32(77), grain = new Float32Array(NS * NS);
  for (let n = 0; n < grain.length; n++) grain[n] = rnd();
  const smooth = (cell) => {
    const c = NS / cell, g = Array.from({ length: c * c }, rnd), out = new Float32Array(NS * NS);
    for (let y = 0; y < NS; y++) for (let x = 0; x < NS; x++) {
      const fx = x / cell, fy = y / cell, i = Math.floor(fx), j = Math.floor(fy);
      let u = fx - i, v = fy - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
      const i1 = (i + 1) % c, j1 = (j + 1) % c;
      out[y * NS + x] = (g[j * c + i] * (1 - u) + g[j * c + i1] * u) * (1 - v) + (g[j1 * c + i] * (1 - u) + g[j1 * c + i1] * u) * v;
    }
    return out;
  };
  const mid = smooth(16), fine = smooth(4);
  return { mid, fine, grain, wobble: mid.map((v, n) => (v - 0.5) * 0.7 + (fine[n] - 0.5) * 0.3) };
}
// Soft noise, 0..1, that does not repeat within a map. One bump per unit.
export function bumps(x, y) {
  const g = noise.grain, i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
  const i0 = i & 255, i1 = (i + 1) & 255, j0 = (j & 255) * NS, j1 = ((j + 1) & 255) * NS;
  return (g[j0 + i0] * (1 - u) + g[j0 + i1] * u) * (1 - v) + (g[j1 + i0] * (1 - u) + g[j1 + i1] * u) * v;
}

// How each kind of ground is toned: how much of its contrast is left, its middle brightness, how much of its colour turns grey.
// The ground keeps its texture but stays quiet, so that people and animals stand out from it.
const TONE = { grass: [0.68, 86, 0.25], drygrass: [0.78, 98, 0.24], dirt: [1.0, 124, 0.20], forest: [0.8, 88, 0.12], sand: [1.0, 142, 0.14], fallow: [1.25, 98, 0.10], paving: [0.8, 118, 0.14] };
export function setGroundImages(imgs) {
  tex = [1, 2].map((div) => {
    const TW = imgs.grass.width / div, TH = imgs.grass.height / div, set = { TW, TH, dens: TW / 512 };
    for (const k of GROUND_FILES) {
      const c = document.createElement('canvas'); c.width = TW; c.height = TH;
      const x = c.getContext('2d', { willReadFrequently: true });
      x.drawImage(imgs[k], 0, 0, TW, TH);
      let d = x.getImageData(0, 0, TW, TH).data;
      if (div > 1) d = keen(d, TW, TH);
      if (k === 'grass' || k === 'drygrass') { const h = set[k + 'Tall'] = new Uint8Array(TW * TH); for (let n = 0; n < h.length; n++) h[n] = d[n * 4 + 1]; } // how high the blades stand at each point
      if (k === 'sand' || k === 'riverbed') { const h = set[k + 'Bed'] = new Float32Array(TW * TH); for (let n = 0; n < h.length; n++) h[n] = (d[n * 4] * 0.3 + d[n * 4 + 1] * 0.59 + d[n * 4 + 2] * 0.11) / 128; } // as seen through water
      const t = TONE[k]; if (!t) continue;
      for (let n = 0; n < d.length; n += 4) {
        const L = d[n] * 0.3 + d[n + 1] * 0.59 + d[n + 2] * 0.11, L2 = (t[1] + (L - t[1]) * t[0]) * 0.92, f = L2 / Math.max(L, 24) * (1 - t[2]), add = L2 * t[2];
        d[n] = d[n] * f + add; d[n + 1] = d[n + 1] * f + add; d[n + 2] = d[n + 2] * f + add;
      }
      set[k] = d;
    }
    return set;
  });
}
// Halving a picture blunts it: give blades and pebbles their edge back.
function keen(d, w, h) {
  const out = new Uint8ClampedArray(d.length);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const n = (y * w + x) * 4, l = (y * w + (x + w - 1) % w) * 4, r = (y * w + (x + 1) % w) * 4, u = ((y + h - 1) % h * w + x) * 4, b = ((y + 1) % h * w + x) * 4;
    for (let c = 0; c < 3; c++) out[n + c] = d[n + c] * 1.24 - (d[l + c] + d[r + c] + d[u + c] + d[b + c]) * 0.06;
    out[n + 3] = 255;
  }
  return out;
}

// What each tile is like, spread a little into its neighbours. Kept with the map.
export function groundFields(map) {
  if (map.ground) return map.ground;
  noise = noise || makeNoise();
  const N = map.size, T = map.terrain, n = N * N, field = () => new Float32Array(n), F = { wet: field(), ford: field(), dirt: field(), wood: field(), worn: field(), shore: field(), decor: [], rapids: [], halls: [], lanes: [], laneOf: new Map(), fields: flora(map).fields };
  const trees = field(), taken = new Uint8Array(n);
  for (const o of map.nodes) { taken[o.j * N + o.i] = 1; if (o.type === 'tree' && !(map.battle && !map.occ[o.j * N + o.i])) trees[o.j * N + o.i] = 1; } // a battle clears some of them away
  for (let k = 0; k < n; k++) { F.wet[k] = T[k] === T_WATER || T[k] === T_FORD ? 1 : 0; F.ford[k] = T[k] === T_FORD ? 1 : 0; }
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = j * N + i; let s = 0, w = 0;
    for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) {
      const p = Math.min(N - 1, Math.max(0, j + b)) * N + Math.min(N - 1, Math.max(0, i + a)), near = Math.abs(a) < 2 && Math.abs(b) < 2;
      if (near && map.inside(i + a, j + b)) s += trees[p] * (a || b ? 0.16 : 0.75);
      w += F.wet[p] * (3 - Math.abs(a)) * (3 - Math.abs(b)) / 81 * (1 + 0.35 * F.ford[p]); // beaches are wide where the river is crossed
    }
    F.wood[k] = Math.min(1, s); F.shore[k] = w; F.dirt[k] = T[k] === T_DIRT && w < 0.2 ? 1 : 0;
  }
  map.ground = F;
  F.roads = roads(map);
  for (const f of F.fields) for (let j = f.y; j < f.y + f.h; j++) for (let i = f.x; i < f.x + f.w; i++) taken[j * N + i] = 1;
  for (const m of flora(map).marks) { const r = FLAT.has(m.name) ? 1.4 : 0; for (let j = Math.floor(m.y - r); j <= m.y + r; j++) for (let i = Math.floor(m.x - r); i <= m.x + r; i++) if (map.inside(i, j)) taken[j * N + i] = 1; }
  // How readily rain would stand on a tile, 0..1: hollows, the river's edge, trodden ways. For the weather; nothing here draws with it.
  F.low = field();
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = j * N + i; if (!map.inside(i, j) || F.wet[k]) continue;
    const hollow = Math.max(0, bumps((i - j) / 6 + 200, (i + j) / 6 + 90) - 0.55) * 1.6, way = F.roads.some((q) => apart(i + 0.5, j + 0.5, q) < 0.8) ? 0.45 : 0;
    F.low[k] = Math.min(1, hollow + way + Math.min(0.5, F.shore[k]) + F.dirt[k] * 0.12);
  }
  scatter(map, F, taken);
  return F;
}

// Ways worn by feet and hooves between the two halls and the fords: a list of straight pieces. Only for the eye.
function roads(map) {
  const N = map.size, [a, b] = map.starts, out = [], mids = [];
  if (map.land.roads) return map.land.roads.flatMap((r) => way(r.map(([x, y]) => ({ x: x + map.off, y: y + map.off })), 1));
  if (!map.fords.length) return out;
  const near = map.fords.reduce((p, q) => (Math.hypot(q.x - a.x, q.y - a.y) < Math.hypot(p.x - a.x, p.y - a.y) ? q : p)), use = map.fords.filter((q) => Math.abs(q.f - near.f) < 45);
  for (const { f } of use) { // the middle of each ford; the nearest one is used most
    let i = 0, j = 0, n = 0;
    for (let k = 0; k < N * N; k++) if (map.terrain[k] === T_FORD && Math.abs(k % N - Math.floor(k / N) - f) < 6) { i += k % N + 0.5; j += Math.floor(k / N) + 0.5; n++; }
    if (n) mids.push({ x: i / n, y: j / n, main: f === near.f });
  }
  for (const m of mids) for (const s of [a, b]) out.push(...way([s, ...map.findPath(s.x, s.y, { x: m.x, y: m.y })], m.main ? 1 : 0.86));
  return out;
}
// Carts cut the corners: a list of points as straight pieces [x, y, x, y, how worn] with the bends rounded off.
function way(pts, worn) {
  for (let n = 0; n < 2 && pts.length > 2; n++) {
    const q = [pts[0]];
    for (let k = 0; k < pts.length - 1; k++) { const a = pts[k], b = pts[k + 1]; q.push({ x: a.x * 0.75 + b.x * 0.25, y: a.y * 0.75 + b.y * 0.25 }, { x: a.x * 0.25 + b.x * 0.75, y: a.y * 0.25 + b.y * 0.75 }); }
    pts = [...q, pts[pts.length - 1]];
  }
  return pts.slice(1).map((p, k) => [pts[k].x, pts[k].y, p.x, p.y, worn]);
}

const SHELF = 256;
function onShelf(F, x0, y0, x1, y1) {
  const out = [];
  for (let y = Math.floor(y0 / SHELF); y <= Math.floor(y1 / SHELF); y++) for (let x = Math.floor(x0 / SHELF); x <= Math.floor(x1 / SHELF); x++) out.push(...(F.shelf.get(x * 4096 + y) || []));
  return out.sort((a, b) => a.sy - b.sy);
}

export const FLAT = new Set(['ghat', 'pond']); // sights that lie in the ground: painted with it, so that people walk over them
// Pictures of assets/ground/plants.png: one kind in each row, eight of each (tools/blender/river.py).
const KANS = 0, STRAW = 1, MEADOW = 2, HERB = 3, REED = 4, DUNG = 5, CLOD = 6, PADS = 7, TWIG = 8, PLANTS = 9, EACH = 8, FOOT = 40 / 56;
// Small plants and stones, always in the same places for the same map. Each kind keeps to the ground that suits it and grows in company:
// the more a tile is to its liking, the more of it stand together there, and between the groups there is none.
// The large drifts of dry and green grass (map pixels).
const parched = (x, y) => bumps(x / 190 + 7, y / 95) * 0.72 + bumps(x / 48, y / 24 + 40) * 0.28;

function scatter(map, F, taken) {
  const thirst = (x, y) => parched((x - y) * HW, (x + y) * HH);
  const N = map.size, rnd = mulberry32(N * 31 + map.nodes.length), onRoad = (x, y) => F.roads.some((q) => apart(x, y, q) < 0.7), one = (...a) => a[Math.floor(rnd() * a.length)];
  const at = (f, i, j) => (map.inside(i, j) ? f[j * N + i] : 0), tree = (i, j) => at(F.wood, i, j) > 0.4;
  const group = (i, j, wide, salt) => bumps((i - j) / wide + salt, (i + j) / wide + salt * 3); // 0..1, in drifts
  const add = (name, x, y) => F.decor.push({ name, i: Math.floor(x), j: Math.floor(y), sx: Math.round((x - y) * HW), sy: Math.round((x + y) * HH) });
  const grow = (plant, x, y, n, wide, fit) => { // n of one kind round a place
    for (let t = 0; t < n; t++) {
      const a = rnd() * 6.283, r = wide * Math.sqrt(rnd()), px = x + Math.cos(a) * r, py = y + Math.sin(a) * r, i = Math.floor(px), j = Math.floor(py), v = Math.floor(rnd() * EACH);
      if (!map.inside(i, j) || !fit(j * N + i, px, py)) continue;
      F.decor.push({ plant, v, i, j, sx: Math.round((px - py) * HW), sy: Math.round((px + py) * HH) });
    }
  };
  const dry = (k, x, y) => !F.wet[k] && !(taken[k] && F.wood[k] < 0.5) && !onRoad(x, y), wet = (k) => F.wet[k] && !F.ford[k], any = () => true;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = j * N + i; if (!map.inside(i, j)) continue;
    const r = rnd(), h = rnd(), x = i + 0.2 + rnd() * 0.6, y = j + 0.2 + rnd() * 0.6; let near = 0, fordly = 0, woods = 0;
    for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { near += at(F.wet, i + a, j + b); fordly += at(F.ford, i + a, j + b); if (tree(i + a, j + b)) woods++; }
    if (F.ford[k]) {
      if (near >= 6 && h < 0.42 && !F.rapids.some((o) => Math.hypot(o.sx - (x - y) * HW, (o.sy - (x + y) * HH) * 2) < 70)) F.rapids.push({ sx: Math.round((x - y) * HW), sy: Math.round((x + y) * HH), kind: Math.floor(h / 0.42 * RAPID_KINDS), beat: Math.floor(r * 8) });
      continue;
    }
    if (F.wet[k]) {
      if (fordly || near > 7) continue;
      const g1 = group(i, j, 4.5, 11), g2 = group(i, j, 5, 41);
      if (g1 > 0.62 && r < 0.75) grow(REED, x, y, 2 + Math.floor((g1 - 0.6) * 12), 0.6, wet);
      else if (g2 > 0.76 && r < 0.45) grow(PADS, x, y, 1 + Math.floor(h * 2), 0.7, wet);
      continue;
    }
    if (near) {
      const g1 = group(i, j, 5, 23);
      if (fordly > 1) { if (r < 0.35) grow(DUNG, x, y, 1, 0.3, dry); if (h < 0.3) grow(CLOD, x, y, 2, 0.5, dry); } // cattle come to drink where the bank is low
      else if (g1 > 0.56 && r < 0.8) grow(KANS, x, y, 2 + Math.floor((g1 - 0.55) * 11), 0.65, dry);
      else if (r < 0.10) add('rocks1', x, y); else if (r < 0.3) grow(CLOD, x, y, 1 + Math.floor(h * 3), 0.5, dry);
      continue;
    }
    if (taken[k] && F.wood[k] < 0.5) continue;
    if (tree(i, j)) { if (r < 0.40) add(one('fern', 'fern', 'fern', 'shrub'), x, y); else if (r < 0.43) add('log1', x, y); if (h < 0.7) grow(TWIG, x, y, 2, 0.7, any); continue; }
    if (onRoad(x, y)) { if (r < 0.06) grow(DUNG, x, y, 1, 0.3, any); continue; }
    if (woods) { const g1 = group(i, j, 4, 31); if (g1 > 0.6) grow(r < 0.35 ? KANS : HERB, x, y, 2 + Math.floor(h * 2), 0.6, dry); else if (r < 0.22) add(one('shrub', 'fern'), x, y); if (h < 0.4) grow(TWIG, x, y, 1, 0.5, any); continue; }
    if (F.dirt[k]) { const g1 = group(i, j, 3.4, 5); if (g1 > 0.60) grow(CLOD, x, y, 2 + Math.floor(h * 3), 0.7, dry); else if (g1 < 0.34) grow(STRAW, x, y, 2 + Math.floor(h * 2), 0.5, dry); if (r < 0.012) add('rocks1', x, y); continue; }
    let rim = 0; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) rim += at(F.dirt, i + a, j + b);
    const m = group(i, j, 5.5, 61), s = group(i, j, 6.5, 83), f = group(i, j, 5, 101);
    if (rim && r < 0.55) grow(h < 0.55 ? STRAW : MEADOW, x, y, 1 + Math.floor(h * 3), 0.6, dry);
    else if (f > 0.80 && r < 0.5) add(f > 0.86 ? 'flowerB' : one('flowerA', 'flowerB'), x, y);
    else if (s > 0.70 && thirst(x, y) > 0.56) grow(STRAW, x, y, 1 + Math.floor((s - 0.64) * 8 * h), 0.65, dry);
    else if (m > 0.64) { grow(MEADOW, x, y, 1 + Math.floor((m - 0.6) * 12 * h), 0.7, dry); if (r < 0.3) grow(HERB, x, y, 1, 0.5, dry); }
    if (r > 0.992) add('shrub', x, y); else if (r > 0.988) add(one('rocks1', 'rocks2'), x, y); else if (r > 0.986) add('mound', x, y);
    if (r > 0.96 && r < 0.968) grow(DUNG, x, y, 1, 0.4, dry);
  }
  const steps = flora(map).marks.filter((m) => m.name === 'ghat'); // kept clear of reeds and lilies
  F.decor = F.decor.filter((o) => !steps.some((m) => Math.abs(o.sx - (m.x - m.y) * HW) < 108 && Math.abs(o.sy - (m.x + m.y) * HH + 14) < 62));
  for (const m of flora(map).marks) if (FLAT.has(m.name)) F.decor.push({ name: m.name, big: true, i: Math.floor(m.x), j: Math.floor(m.y), sx: Math.round((m.x - m.y) * HW), sy: Math.round((m.x + m.y) * HH) });
  F.decor.sort((a, b) => a.sy - b.sy); F.rapids.sort((a, b) => a.sy - b.sy);
  F.shelf = new Map(); // the same by squares of the land, so that a piece finds its own at once
  for (const o of F.decor) { const k = Math.floor(o.sx / SHELF) * 4096 + Math.floor(o.sy / SHELF); if (!F.shelf.has(k)) F.shelf.set(k, []); F.shelf.get(k).push(o); }
}

// Distance from a point to a straight piece of road, in tiles.
function apart(x, y, [x0, y0, x1, y1]) {
  const dx = x1 - x0, dy = y1 - y0, t = Math.max(0, Math.min(1, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy || 1)));
  return Math.hypot(x - x0 - dx * t, y - y0 - dy * t);
}

// Earth is trodden bare around these buildings, and a cart track joins each to the ones that stood before it. A hall of a later
// age has its yard and the nearest streets paved with brick. Returns the tiles that changed, as [i, j] pairs.
export function wearGround(map, buildings, age = () => 1) {
  const F = groundFields(map), N = map.size, w = new Float32Array(N * N), out = [];
  for (const b of buildings) {
    const h = b.size / 2, i0 = Math.round(b.x - h), j0 = Math.round(b.y - h);
    for (let j = j0 - 1; j <= j0 + b.size; j++) for (let i = i0 - 1; i <= i0 + b.size; i++) {
      if (!map.inside(i, j)) continue;
      const rim = i < i0 || j < j0 || i >= i0 + b.size || j >= j0 + b.size, k = j * N + i;
      w[k] = Math.max(w[k], rim ? 0.42 : 1);
    }
  }
  for (let k = 0; k < w.length; k++) if (w[k] !== F.worn[k]) out.push([k % N, Math.floor(k / N)]);
  F.worn = w;
  const near = (x, y, r) => { for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) out.push([Math.floor(x) + a, Math.floor(y) + b]); };
  const along = (l) => { for (const [x0, y0, x1, y1] of l) for (let t = 0, n = Math.ceil(Math.hypot(x1 - x0, y1 - y0)) || 1; t <= n; t++) near(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n, 1); };
  const homes = buildings.filter((b) => !b.def.wall && b.type !== 'wall' && b.type !== 'gate').sort((a, b) => (b.type === 'town') - (a.type === 'town') || a.id - b.id), alive = new Set(homes.map((b) => b.id));
  for (const [id, l] of F.laneOf) if (!alive.has(id)) { along(l.way); F.laneOf.delete(id); }
  for (const b of homes) {
    if (F.laneOf.has(b.id)) continue;
    const door = { x: b.x, y: b.y + b.size / 2 + 0.35 }, lane = { door, owner: b.owner, way: [] }; let best = null, bd = 15;
    const ask = (x, y) => { const d = Math.hypot(x - door.x, y - door.y); if (d < bd) { bd = d; best = { x, y }; } };
    for (const l of F.laneOf.values()) if (l.owner === b.owner) { ask(l.door.x, l.door.y); for (const q of l.way) ask(q[2], q[3]); }
    if (best && bd > 1) { lane.way = way([door, ...map.findPath(door.x, door.y, best)], 0.80); along(lane.way); }
    F.laneOf.set(b.id, lane);
  }
  F.lanes = [...F.laneOf.values()].flatMap((l) => l.way);
  const halls = homes.filter((b) => b.type === 'town' && b.built && age(b) > 1).map((b) => ({ id: b.id, x: b.x, y: b.y, r: b.size / 2 }));
  for (const [a, b] of [[halls, F.halls], [F.halls, halls]]) for (const h of a) if (!b.some((o) => o.id === h.id)) near(h.x, h.y, 9);
  F.halls = halls;
  return out;
}

const lit = (now, base) => now.map((c, n) => c / base[n]);

export const STEP = 8; // map pixels between the points of the coarse grid
export const WET = 0, SHORE = 1, FORD = 2, BARE = 3, WOOD = 4, LIGHT = 5, DRY = 6, DOWN = 7, POOL = 8, BEAT = 9, TRACK = 10, FIELD = 11, PAVE = 12, RED = 13, WAYS = 14;

// The coarse grid for one piece: a list of [value at every point] in the order named above.
export function survey(map, x0, y0, w, h) {
  const F = groundFields(map), N = map.size, gw = Math.ceil(w / STEP) + 2, gh = Math.ceil(h / STEP) + 2, G = Array.from({ length: WAYS }, () => new Float32Array(gw * gh));
  let I, J, a0, a1, a2, b0, b1, b2; // a soft patch of 3 x 3 tiles around a point
  const aim = (x, y) => {
    x = Math.max(0, Math.min(N - 1, x - 0.5)); y = Math.max(0, Math.min(N - 1, y - 0.5)); I = Math.round(x); J = Math.round(y); const u = x - I, v = y - J;
    a0 = 0.5 * (0.5 - u) ** 2; a1 = 0.75 - u * u; a2 = 0.5 * (0.5 + u) ** 2; b0 = 0.5 * (0.5 - v) ** 2; b1 = 0.75 - v * v; b2 = 0.5 * (0.5 + v) ** 2;
  };
  const see = (f) => {
    const l = I > 0 ? I - 1 : 0, r = I < N - 1 ? I + 1 : I, t = (J > 0 ? J - 1 : 0) * N, m = J * N, b = (J < N - 1 ? J + 1 : J) * N;
    return (f[t + l] * a0 + f[t + I] * a1 + f[t + r] * a2) * b0 + (f[m + l] * a0 + f[m + I] * a1 + f[m + r] * a2) * b1 + (f[b + l] * a0 + f[b + I] * a1 + f[b + r] * a2) * b2;
  };
  const cx = x0 + w / 2, cy = y0 + h / 2, mx = (cy / HH + cx / HW) / 2, my = (cy / HH - cx / HW) / 2, close = [...F.roads, ...F.lanes].filter((q) => apart(mx, my, q) < 8), fields = F.fields.filter((f) => Math.hypot(f.x + f.w / 2 - mx, f.y + f.h / 2 - my) < 11), halls = F.halls.filter((o) => Math.hypot(o.x - mx, o.y - my) < 18);
  const arid = map.land.dry || map.land.woods === 'hills' ? 0.17 : 0; // the grass of dry country has turned to straw
  const hill = (x, y) => bumps(x / 210, y / 105 + 9) + bumps(x / 74 + 50, y / 37) * 0.42;
  for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) {
    const n = j * gw + i, x = x0 + i * STEP, y = y0 + j * STEP, tx = (y / HH + x / HW) / 2, ty = (y / HH - x / HW) / 2;
    const p = bumps(x / 70, y / 35 + 31) - 0.5, q = bumps(x / 70 + 77, y / 35) - 0.5, s = bumps(x / 27 + 13, y / 13.5) - 0.5, t = bumps(x / 27, y / 13.5 + 71) - 0.5;
    aim(tx + p * 0.55 + s * 0.22, ty + q * 0.55 + t * 0.22); // the river keeps to its tiles, nearly
    G[WET][n] = see(F.wet); G[SHORE][n] = see(F.shore) + p * 0.16 + s * 0.07 + (bumps(x / 150 + 23, y / 75 + 61) - 0.52) * 0.42; // wide beaches here, grass down to the water there
    G[FORD][n] = see(F.ford) + s * 0.55 + p * 0.5;
    aim(tx + p * 1.7 + s * 0.8, ty + q * 1.7 + t * 0.8); // bare patches and woods need not
    let bare = see(F.dirt) * (0.62 + 0.72 * bumps(x / 34 + 3, y / 17 + 47)); // grass comes back in islands
    G[WOOD][n] = see(F.wood);
    aim(tx + p * 0.5 + s * 0.4, ty + q * 0.5 + t * 0.4); bare = Math.max(bare, see(F.worn));
    let track = 2;
    for (const r of close) { const d = apart(tx + p * 0.9 + s * 0.22, ty + q * 0.9 + t * 0.22, r); track = Math.min(track, d); if (d < 1.2) bare = Math.max(bare, (1 - d / 1.2) * 1.12 * r[4] + s * 0.25); }
    G[TRACK][n] = track;
    let plot = -2; for (const f of fields) plot = Math.max(plot, Math.min(tx - f.x, ty - f.y, f.x + f.w - tx, f.y + f.h - ty));
    G[FIELD][n] = plot + p * 0.16 + s * 0.10;
    let brick = 0;
    for (const o of halls) { const d = Math.max(Math.abs(tx - o.x), Math.abs(ty - o.y)) - o.r; brick = Math.max(brick, d < 1.1 ? 1 : 1.9 - d * 0.8, Math.max(0, Math.min(1, (6.5 - d) * 0.5)) * (1.12 - track)); }
    G[PAVE][n] = brick;
    G[RED][n] = Math.max(0, Math.min(1, (bumps(x / 330 + 31, y / 165 + 3) - 0.44) * 4)); // laterite: whole stretches of country are red
    G[BARE][n] = bare;
    const H = hill(x, y);
    G[LIGHT][n] = 0.985 + Math.max(-0.17, Math.min(0.15, (H - hill(x - 15, y - 9)) * 0.85)) + (H - 0.71) * 0.10;
    G[DRY][n] = parched(x, y) + arid;
    G[POOL][n] = bumps(x / 120 + 19, y / 42) - 0.5; G[BEAT][n] = bumps(x / 52, y / 40 + 5) * 3.2 + x / 260;
  }
  for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) G[DOWN][j * gw + i] = (G[WET][Math.min(gh - 1, j + 1) * gw + i] - G[WET][Math.max(0, j - 1) * gw + i]) * 3.2; // above 0 where the water lies lower on the screen
  return { G, gw };
}

const GRASS = 1, DRYGRASS = 2, DIRT = 3, FOREST = 4, SAND = 5, WATER = 6, FALLOW = 7, PAVING = 8;
const between = (r, p, u) => r[p] + (r[p + 1] - r[p]) * u, climb = (r, p, n) => (r[p + 1] - r[p]) / n;
const dep0 = (edge) => Math.min(1, Math.max(0, (edge - 0.5) * 3)); // 0 at the waterline

// Fill a canvas with the part of the map (in map pixels) that starts at (x0, y0) and is w x h large, for the piece (ci, cj) of C x C tiles.
// low: half the detail, for the zoomed-out view. Returns the foam along its shores, if it has any.
export function paintGround(ctx, map, x0, y0, w, h, ci, cj, C, sprites, low) {
  const S = tex[low ? 1 : 0], { TW, TH, dens } = S, pw = w * dens, ph = h * dens, px0 = Math.round(x0 * dens), py0 = Math.round(y0 * dens);
  const wrap = (v, n) => ((v % n) + n) % n, F = groundFields(map), { mid, fine, grain, wobble } = noise, N = map.size, { G, gw } = survey(map, x0, y0, w, h);
  const gTint = lit(LOOK.grass, LOOKS.classic.grass).map((c, n) => c * [1.05, 0.99, 0.86][n]), dTint = lit(LOOK.dirt, LOOKS.classic.dirt).map((c, n) => c * (map.land.soil ? map.land.soil[n] ** 0.3 : 1)), sTint = dTint.map((c, n) => c * [0.98, 0.99, 0.95][n]), ruddy = map.land.soil ? 0.35 : 1, none = [1, 1, 1], clay = [1.05, 1, 0.88], hay = gTint.map((c, n) => c * [0.88, 0.93, 0.92][n]);
  const id = ctx.createImageData(pw, ph), d = id.data, midX = x0 + w / 2, midY = y0 + h / 2, kinds = new Uint8Array(pw * ph), near = [];
  const stairs = F.decor.filter((o) => o.name === 'ghat' && Math.abs(o.sx - midX) < w && Math.abs(o.sy - midY) < h);
  const row = new Float32Array(WAYS * gw), cell = STEP * dens, glass = mirror(map, F, sprites, x0, y0, w, h, dens);
  for (let y = 0; y < ph; y++) {
    const fy = (y + 0.5) / dens + y0, sy = Math.floor(fy), half = w / 2 * (1 - Math.abs(fy - midY) / (h / 2)) + 14; // a rim to see what lies next door
    const ty = wrap(y + py0, TH) * TW, ty2 = wrap(y + py0 + Math.round(101 * dens), TH) * TW, gy = ((y + py0) & 255) * NS;
    const rowA = ((sy * 2) & 255) * NS, rowB = ((sy * 2 + 37) & 255) * NS;
    const gj = Math.floor((y + 0.5) / cell), gv = (y + 0.5) / cell - gj, g0 = gj * gw;
    for (let c = 0; c < WAYS; c++) for (let i = 0; i < gw; i++) row[c * gw + i] = G[c][g0 + i] * (1 - gv) + G[c][g0 + gw + i] * gv;
    let wet = 0, wetUp = 0, shore = 0, shoreUp = 0, ford = 0, fordUp = 0, worn = 0, wornUp = 0, wood = 0, woodUp = 0, light = 0, lightUp = 0, dry = 0, dryUp = 0, down = 0, downUp = 0, pool = 0, poolUp = 0, beat = 0, beatUp = 0, track = 0, trackUp = 0, plot = 0, plotUp = 0, brick = 0, brickUp = 0, red = 0, redUp = 0; // the slow changes at this pixel, and how they grow to the right
    const foot = stairs.find((o) => fy > o.sy - 22 && fy < o.sy + 30), stair = foot ? foot.sx : 0;
    let was = -1, x = Math.max(0, Math.floor((midX - half - x0) * dens)), tx = wrap(x + px0 - 1, TW), tx2 = wrap(tx + Math.round(217 * dens), TW);
    for (let xe = Math.min(pw, Math.ceil((midX + half - x0) * dens)); x < xe; x++) {
      if (++tx === TW) tx = 0; if (++tx2 === TW) tx2 = 0;
      const gi = Math.floor(x / cell);
      if (gi !== was) {
        was = gi; const u = (x + 0.5) / cell - gi;
        wet = between(row, WET * gw + gi, u); wetUp = climb(row, WET * gw + gi, cell); shore = between(row, SHORE * gw + gi, u); shoreUp = climb(row, SHORE * gw + gi, cell); ford = between(row, FORD * gw + gi, u); fordUp = climb(row, FORD * gw + gi, cell); worn = between(row, BARE * gw + gi, u); wornUp = climb(row, BARE * gw + gi, cell); wood = between(row, WOOD * gw + gi, u); woodUp = climb(row, WOOD * gw + gi, cell); light = between(row, LIGHT * gw + gi, u); lightUp = climb(row, LIGHT * gw + gi, cell); dry = between(row, DRY * gw + gi, u); dryUp = climb(row, DRY * gw + gi, cell); down = between(row, DOWN * gw + gi, u); downUp = climb(row, DOWN * gw + gi, cell); pool = between(row, POOL * gw + gi, u); poolUp = climb(row, POOL * gw + gi, cell); beat = between(row, BEAT * gw + gi, u); beatUp = climb(row, BEAT * gw + gi, cell); track = between(row, TRACK * gw + gi, u); trackUp = climb(row, TRACK * gw + gi, cell); plot = between(row, FIELD * gw + gi, u); plotUp = climb(row, FIELD * gw + gi, cell); brick = between(row, PAVE * gw + gi, u); brickUp = climb(row, PAVE * gw + gi, cell); red = between(row, RED * gw + gi, u); redUp = climb(row, RED * gw + gi, cell);
      } else { wet += wetUp; shore += shoreUp; ford += fordUp; worn += wornUp; wood += woodUp; light += lightUp; dry += dryUp; down += downUp; pool += poolUp; beat += beatUp; track += trackUp; plot += plotUp; brick += brickUp; red += redUp; }
      const fx = (x + 0.5) / dens + x0, sx = Math.floor(fx), a = (sx & 255) + rowA, b = ((sx + 91) & 255) + rowB;
      const g = grain[((x + px0) & 255) + gy], wob = wobble[b], t = (ty + tx) * 4, i = y * pw + x, n = i * 4;
      let edge = wet + wob * 0.13 + (g - 0.5) * 0.012; const lip = down + (mid[a] - 0.66) * 2; // lip: how much of a broken bank stands here
      if (stair) { const q = Math.min(1, (90 - Math.abs(fx - stair)) / 12); if (q > 0) edge = Math.max(edge, 0.44 + 0.22 * q); } // no old bank to be seen through the drowned steps
      if (edge > 0.5) {
        kinds[i] = WATER;
        // water must not overlap the next piece, or the overlap would look darker
        const wx = (fy / HH + fx / HW) / 2, wy = (fy / HH - fx / HW) / 2;
        if (Math.floor(wx / C) !== ci || Math.floor(wy / C) !== cj) continue;
        const ff = Math.max(0, Math.min(1, (ford + wob * 0.5 - 0.16) * 1.35)), run = mid[a]; // a ford stays shallow all the way across
        let dep = Math.max(0, Math.min(1, (edge - 0.5) * 2.3 * (1 + pool * 1.5) + (wob * 0.10 + (g - 0.5) * 0.03) * (1 - dep0(edge)))); // banks of silt reach out here, the deep comes close there
        dep *= 1 - 0.74 * ff;
        // from below: the deep, the silt that clouds the water, the bed that shows through where it is shallow, and what the water mirrors
        const L = (ff > 0.3 + wob * 0.5 || run > 0.62 ? S.riverbedBed : S.sandBed)[ty + tx];
        const deep = 0.34 * dep * dep * (3 - 2 * dep), silt = 0.50 * Math.exp(-dep * 2.4), bed = 0.94 * Math.exp(-dep * (4.6 - ff * 0.6)) * (0.86 + 0.28 * L - 0.14);
        let R_ = 15 * deep, G_ = 56 * deep, B_ = 57 * deep, al = deep;
        R_ = R_ * (1 - silt) + 104 * silt; G_ = G_ * (1 - silt) + 98 * silt; B_ = B_ * (1 - silt) + 66 * silt; al = al * (1 - silt) + silt;
        const w1 = 0.54 + 0.30 * Math.min(1, dep * 4); // darkest at the very edge, where the bed is only wet
        R_ = R_ * (1 - bed) + 136 * L * w1 * bed; G_ = G_ * (1 - bed) + 119 * L * w1 * bed; B_ = B_ * (1 - bed) + 80 * L * w1 * bed; al = al * (1 - bed) + bed;
        let sh = Math.max(0, Math.min(1, down * 1.2)) * Math.max(0, 1 - (edge - 0.5) / (0.16 + run * 0.10)) * 0.50, r0 = 26, r1 = 34, r2 = 20; // the far bank darkens the water at its foot
        if (glass) { const q = (y * pw + Math.max(0, Math.min(pw - 1, x + Math.round((fine[((sx >> 2) & 255) + ((sy * 3) & 255) * NS] - 0.5) * 7)))) * 4, m = glass[q + 3] / 255 * 0.50 * (0.65 + run * 0.6); if (m > sh) { sh = m; r0 = glass[q] * 0.42; r1 = glass[q + 1] * 0.46; r2 = glass[q + 2] * 0.42; } }
        if (sh > 0) { R_ = R_ * (1 - sh) + r0 * sh; G_ = G_ * (1 - sh) + r1 * sh; B_ = B_ * (1 - sh) + r2 * sh; al = al * (1 - sh) + sh; }
        d[n] = R_ / al; d[n + 1] = G_ / al; d[n + 2] = B_ / al; d[n + 3] = 255 * al;
        const out = (edge - 0.5) / 0.10;
        if (out < 1.1 && mid[((sx >> 1) & 255) + ((sy + 60) & 255) * NS] > 0.46) near.push(i, out, beat + 8, fine[b] * 0.75 + g * 0.25);
        continue;
      }
      // bright blades of grass reach over the edge of bare ground, dark gaps between them let it in
      const o2 = mid[a] + (g - 0.5) * 0.25 > 0.5 ? (ty2 + tx2) * 4 : t;
      const blade = (S.grassTall[o2 >> 2] - 118) / 255 * 0.55, stalk = (S.drygrassTall[o2 >> 2] - 120) / 255 * 1.1, bare = worn + wob * 0.75 - blade * 0.4 - stalk * 0.7, sandy = shore + wob * 0.13 - blade * 0.20;
      let src, o = t, k = light, tint = none, kind, rust = 0; const lane = track + wob * 0.10;
      const damp = edge - 0.24 - wob * 0.24 - (g - 0.5) * 0.03; // over 0: the mud the water has wetted
      if (sandy > 0.27 || edge > 0.465 + (blade - 0.06) * 0.35) {
        kind = SAND; src = S.sand; tint = sTint;
        if (damp > 0) k *= Math.max(0.46, 1 - damp * 2.3);
        if (lip > 0.12 && edge > 0.42) { src = S.dirt; k = edge > 0.445 + fine[b] * 0.02 ? 0.40 + fine[a] * 0.26 : 0.94; } // a low broken bank facing us
      } else if (brick + wob * 0.6 > 0.62) { // worn brick, earth between and over it at the edge
        kind = PAVING; src = S.paving; tint = clay; if (brick + wob * 0.6 < 0.665) k *= 0.72;
      } else if (plot + wob * 0.12 > -0.13 && worn < 0.8) { // a field at rest inside its low bank of earth
        if (plot + wob * 0.12 > 0.05) { kind = FALLOW; src = S.fallow; rust = red * 0.8; if (plot + wob * 0.12 < 0.11) k *= 0.70; }
        else { kind = DRYGRASS; src = S.drygrass; tint = hay; o = o2; k *= 1.10; }
      } else if (wood + wob * 0.7 - blade > 0.42) { kind = FOREST; src = S.forest; k *= 1.05; }
      else if (bare > 0.52 || track + wob * 0.55 - blade * 0.5 < 0.40) { kind = DIRT; src = S.dirt; tint = dTint; rust = red * ruddy; if (bare < 0.56) k *= 0.76;
        if (lane < 0.56) { // two ruts with grass left standing between them, where it was not trodden away
          rust = Math.min(1, red + 0.35); const rut = Math.abs(lane - 0.27);
          if (rut < 0.075) k *= 0.74 + rut * 1.6; else if (lane > 0.27 && rut < 0.12) k *= 1.10; else if (lane < 0.13 && mid[b] + (g - 0.5) * 0.3 > 0.60) { kind = DRYGRASS; src = S.drygrass; tint = hay; o = o2; rust = 0; k *= 0.94; } else k *= 1.03;
        } }
      else if (worn + wob * 0.75 - blade * 1.3 > 0.33 || dry + wob * 0.35 - blade * 1.3 > 0.72) { kind = DRYGRASS; src = S.drygrass; tint = hay; o = o2; }
      else { kind = GRASS; src = S.grass; tint = gTint; o = o2; k *= 1.06 - wood * 0.25; }
      kinds[i] = kind;
      const warm = kind === GRASS ? 1 + (dry - 0.42) * 0.55 : 1; // the green leans to straw or to deep green from place to place
      d[n] = src[o] * k * tint[0] * warm; d[n + 1] = src[o + 1] * k * tint[1] * (1 - 0.09 * rust); d[n + 2] = src[o + 2] * k * tint[2] * (1 - 0.20 * rust); d[n + 3] = 255;
    }
  }
  ctx.putImageData(id, 0, 0);
  strew(ctx, sprites.raw['../ground/bits.png'], kinds, pw, ph, x0, y0, dens);
  const plants = sprites.raw['../ground/plants.png'], pw1 = plants.width / EACH, ph1 = plants.height / PLANTS, pz = dens * 64 / pw1;
  const lanes = F.lanes.filter((q) => apart((midY / HH + midX / HW) / 2, (midY / HH - midX / HW) / 2, q) < 14);
  for (const o of onShelf(F, x0 - 130, y0 - 130, x0 + w + 130, y0 + h + 130)) {
    const far = o.big ? 130 : 60, wx = o.i + 0.5, wy = o.j + 0.5;
    if (o.sy < y0 - far || o.sy > y0 + h + far || o.sx < x0 - far || o.sx > x0 + w + far || F.worn[o.j * N + o.i] > (o.big ? 0 : 0.9)) continue;
    if (!o.big && !F.wet[o.j * N + o.i] && (lanes.some((q) => apart(wx, wy, q) < 0.7) || F.halls.some((q) => Math.max(Math.abs(q.x - wx), Math.abs(q.y - wy)) < q.r + 1.2))) continue;
    if (o.plant !== undefined) {
      const x = Math.round((o.sx - x0) * dens - pw1 * pz * 0.47), y = Math.round((o.sy - y0) * dens - ph1 * pz * FOOT);
      if (o.plant === REED) { ctx.save(); ctx.globalAlpha = 0.26; ctx.translate(x, Math.round((o.sy - y0) * dens) + 2); ctx.scale(1, -0.7); ctx.drawImage(plants, o.v * pw1, o.plant * ph1, pw1, ph1 * FOOT, 0, -ph1 * pz * FOOT, pw1 * pz, ph1 * pz * FOOT); ctx.restore(); }
      ctx.drawImage(plants, o.v * pw1, o.plant * ph1, pw1, ph1, x, y, pw1 * pz, ph1 * pz); continue;
    }
    const m = sprites.man.decor[o.name]; if (!m) continue; const k = dens / m.pixel, img = o.big ? silted(sprites.raw[m.file]) : sprites.raw[m.file], x = Math.round((o.sx - x0) * dens - m.ax * k), y = Math.round((o.sy - y0) * dens);
    if (F.wet[o.j * N + o.i] && o.name.startsWith('reeds')) { // their picture in the water
      ctx.save(); ctx.globalAlpha = 0.30; ctx.translate(x, y); ctx.scale(1, -0.62); ctx.drawImage(img, 0, 0, m.w, m.ay, 0, -m.ay * k, m.w * k, m.ay * k); ctx.restore();
    }
    ctx.drawImage(img, x, Math.round(y - m.ay * k), m.w * k, m.h * k);
  }
  // no foam along the old bank where steps cover it: the steps have a waterline of their own
  const steps = F.decor.filter((o) => o.name === 'ghat' && Math.abs(o.sx - midX) < w && Math.abs(o.sy - midY) < h).map((o) => [(o.sx - x0 - 92) * dens, (o.sx - x0 + 92) * dens, (o.sy - y0 - 60) * dens, (o.sy - y0 + 26) * dens]);
  if (!steps.length) return makeFoam(near, pw, ph);
  const kept = [];
  for (let n = 0; n < near.length; n += 4) { const x = near[n] % pw, y = Math.floor(near[n] / pw); if (!steps.some(([a, b, c, e]) => x > a && x < b && y > c && y < e)) kept.push(near[n], near[n + 1], near[n + 2], near[n + 3]); }
  return makeFoam(kept, pw, ph);
}

// The turquoise water in the pictures of the pond and the steps, turned to the green-brown of the river.
const muddy = new Map();
function silted(img) {
  if (muddy.has(img)) return muddy.get(img);
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d'); x.drawImage(img, 0, 0); const id = x.getImageData(0, 0, c.width, c.height), d = id.data;
  for (let n = 0; n < d.length; n += 4) if (d[n + 1] > d[n] * 1.12 && d[n + 2] > d[n] * 1.06 && d[n + 2] > d[n + 1] * 0.72) { const L = d[n] * 0.3 + d[n + 1] * 0.5 + d[n + 2] * 0.2; d[n] = L * 0.90; d[n + 1] = L * 1.02; d[n + 2] = L * 0.80; }
  x.putImageData(id, 0, 0); muddy.set(img, c); return c;
}

// What stands on the far bank, upside down in the water: the pixels of a picture as large as the piece, or null where nothing is mirrored.
function mirror(map, F, sprites, x0, y0, w, h, dens) {
  const N = map.size, all = sprites.man.nodes, kinds = flora(map).tree, todo = [];
  if (!F.mirrored) F.mirrored = map.nodes.filter((o) => { if (o.type !== 'tree') return false; for (let q = 1; q < 6; q++) for (const e of [0, 1]) if (map.inside(o.i + q, o.j + q - e) && F.wet[(o.j + q - e) * N + o.i + q]) return true; return false; });
  for (const o of F.mirrored) {
    const sx = (o.i - o.j) * HW, sy = (o.i + o.j + 1) * HH, m = all['tree' + kinds[o.j * N + o.i]];
    if (m && map.occ[o.j * N + o.i] && sx > x0 - 90 && sx < x0 + w + 90 && sy > y0 - 30 && sy < y0 + h + 170) todo.push([m, sx, sy]);
  }
  if (!todo.length) return null;
  const c = document.createElement('canvas'); c.width = w * dens; c.height = h * dens; const x = c.getContext('2d', { willReadFrequently: true });
  for (const [m, sx, sy] of todo) { const img = sprites.raw[m.file], k = dens / m.pixel; if (!img) continue; x.setTransform(1, 0, 0, -0.8, Math.round((sx - x0) * dens - m.ax * k), Math.round((sy - y0 + 5) * dens)); x.drawImage(img, 0, 0, m.w, m.ay, 0, -m.ay * k, m.w * k, m.ay * k); }
  return x.getImageData(0, 0, c.width, c.height).data;
}

// Loose tufts, leaves and pebbles, thickest where one kind of ground meets another: they break the edge up. The same for every piece they touch.
function strew(ctx, img, kinds, pw, ph, x0, y0, dens) {
  const DX = 13, DY = 8, bw = img.width / BITS, bh = img.height / 4, z = dens * 64 / bw, { grain } = noise;
  const kindAt = (x, y) => { x = Math.round((x - x0) * dens); y = Math.round((y - y0) * dens); return x < 0 || y < 0 || x >= pw || y >= ph ? 0 : kinds[y * pw + x]; };
  for (let j = Math.floor(y0 / DY) - 1; j * DY < y0 + ph / dens + 12; j++) for (let i = Math.floor(x0 / DX) - 1; i * DX < x0 + pw / dens + 12; i++) {
    const n = ((j * 57) & 255) * NS + ((i * 31 + j * 7) & 255), r = grain[n], s = grain[(n + 3301) & 65535], x = (i + s) * DX, y = (j + grain[(n + 977) & 65535]) * DY, me = kindAt(x, y);
    if (!me || me === WATER || me === PAVING && r < 0.96) continue;
    const a = kindAt(x - 10, y), b = kindAt(x + 10, y), c = kindAt(x, y - 6), e = kindAt(x, y + 6), by = (k) => a === k || b === k || c === k || e === k, bare = by(DIRT) || by(SAND) || by(FOREST) || by(PAVING), green = by(GRASS);
    const tufts = Math.max(0, Math.min(1, (bumps(x / 58 + 9, y / 29 + 71) - 0.30) * 2.2)); // thick here, none there
    let what = -1;
    if (me === GRASS || me === DRYGRASS) { if (by(FOREST) && r > 0.7) what = 2; else if (bare && r < 0.75 * tufts + 0.06) what = me === DRYGRASS && r > 0.16 * tufts ? 1 : me - 1; else if (me === GRASS && by(DRYGRASS) && r < 0.26 * tufts) what = r < 0.05 ? 1 : 0; else if (r > 0.985) what = 3; }
    else if ((green || by(DRYGRASS)) && r < 0.42 * tufts) what = green ? 0 : 1;
    else if (me === FOREST) { if (r > 0.86) what = 2; }
    else if (r > (me === SAND ? by(WATER) ? 0.80 : 0.92 : 1 - 0.09 * (1 - tufts))) what = 3;
    else if (me === DIRT && r < 0.05 * (tufts - 0.5)) what = 1;
    if (what < 0) continue;
    const v = Math.floor(s * 997) % BITS;
    ctx.globalAlpha = what < 2 ? 0.92 : 0.8;
    ctx.drawImage(img, v * bw, what * bh, bw, bh, Math.round((x - x0) * dens - bw * z / 2), Math.round((y - y0) * dens - bh * z * 0.62), bw * z, bh * z);
  }
  ctx.globalAlpha = 1;
}
