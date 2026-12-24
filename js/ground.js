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
export const GROUND_SHEETS = ['water', 'rapids', 'bits']; // used as they are
const BITS = 8; // loose bits: this many of each kind in a row; rows: green grass, dry grass, leaves, pebbles
let noise = null, tex = null; // tex: [full size, half size for the zoomed-out view]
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
  return { mid: smooth(16), fine: smooth(4), grain };
}
// Soft noise, 0..1, that does not repeat within a map. One bump per unit.
function bumps(x, y) {
  const g = noise.grain, i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
  const i0 = i & 255, i1 = (i + 1) & 255, j0 = (j & 255) * NS, j1 = ((j + 1) & 255) * NS;
  return (g[j0 + i0] * (1 - u) + g[j0 + i1] * u) * (1 - v) + (g[j1 + i0] * (1 - u) + g[j1 + i1] * u) * v;
}

export function setGroundImages(imgs) {
  tex = [1, 2].map((div) => {
    const TW = imgs.grass.width / div, TH = imgs.grass.height / div, set = { TW, TH, dens: TW / 512 };
    for (const k of GROUND_FILES) {
      const c = document.createElement('canvas'); c.width = TW; c.height = TH;
      const x = c.getContext('2d', { willReadFrequently: true });
      x.drawImage(imgs[k], 0, 0, TW, TH);
      set[k] = x.getImageData(0, 0, TW, TH).data;
    }
    return set;
  });
}

// What each tile is like, spread a little into its neighbours. Kept with the map.
export function groundFields(map) {
  if (map.ground) return map.ground;
  noise = noise || makeNoise();
  const N = map.size, T = map.terrain, n = N * N, field = () => new Float32Array(n), F = { wet: field(), ford: field(), dirt: field(), wood: field(), worn: field(), shore: field(), decor: [], rapids: [], halls: [], lanes: [], laneOf: new Map(), fields: flora(map).fields };
  const trees = field(), taken = new Uint8Array(n);
  for (const o of map.nodes) { taken[o.j * N + o.i] = 1; if (o.type === 'tree') trees[o.j * N + o.i] = 1; }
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
  for (const m of flora(map).marks) taken[Math.floor(m.y) * N + Math.floor(m.x)] = 1;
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

export const FLAT = new Set(['ghat', 'pond']); // sights that lie in the ground: painted with it, so that people walk over them
// Small plants and stones, always in the same places for the same map.
function scatter(map, F, taken) {
  const N = map.size, rnd = mulberry32(N * 31 + map.nodes.length), onRoad = (x, y) => F.roads.some((q) => apart(x, y, q) < 0.7), one = (...a) => a[Math.floor(rnd() * a.length)];
  const wetAt = (i, j) => (map.inside(i, j) ? F.wet[j * N + i] : 0);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = j * N + i, r = rnd(), h = rnd(), x = i + 0.2 + rnd() * 0.6, y = j + 0.2 + rnd() * 0.6;
    const meadow = Math.sin(i * 0.55 + 2) * Math.sin(j * 0.6 + i * 0.2) > 0.45; // flowers keep together
    let near = 0;
    for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) near += wetAt(i + a, j + b);
    let name = null;
    if (F.ford[k]) {
      if (near >= 6 && h < 0.6 && !F.rapids.some((o) => Math.hypot(o.sx - (x - y) * HW, (o.sy - (x + y) * HH) * 2) < 62)) F.rapids.push({ sx: Math.round((x - y) * HW), sy: Math.round((x + y) * HH), kind: Math.floor(h / 0.6 * RAPID_KINDS), beat: Math.floor(r * 8) });
    }
    else if (F.wet[k]) { const ford = [-1, 0, 1].some((a) => [-1, 0, 1].some((b) => map.inside(i + a, j + b) && F.ford[(j + b) * N + i + a])); if (near < 9 && r < (ford ? 0.1 : 0.30)) name = r < 0.17 ? one('reeds1', 'reeds2') : one('lotus', 'pads', 'pads'); }
    else if (near) { if (r < 0.16) name = one('reeds2', 'tuft2', 'tuft1'); else if (r < 0.20) name = 'rocks1'; }
    else if (taken[k] && F.wood[k] < 0.5) name = null;
    else if (F.wood[k] > 0.4) { if (r < 0.42) name = one('fern', 'fern', 'fern', 'shrub', 'tuft2'); else if (r < 0.47) name = 'log1'; }
    else if (F.dirt[k]) { if (r < 0.10) name = one('dry1', 'dry2'); else if (r < 0.115) name = 'rocks1'; }
    else if (meadow && r < 0.34) name = one('flowerA', 'flowerB', 'tuft1', 'tuft2');
    else if (r < 0.15) name = one('tuft1', 'tuft2', 'tuft2', 'dry1', 'dry2');
    else if (r < 0.165) name = 'shrub'; else if (r < 0.173) name = one('rocks1', 'rocks2'); else if (r < 0.177) name = 'mound';
    if (name && !F.wet[k] && onRoad(x, y)) name = null;
    if (name && !F.wet[k] && taken[k] && F.wood[k] < 0.5) name = null;
    if (name) F.decor.push({ name, i, j, sx: Math.round((x - y) * HW), sy: Math.round((x + y) * HH) });
  }
  const steps = flora(map).marks.filter((m) => m.name === 'ghat'); // kept clear of reeds and lilies
  F.decor = F.decor.filter((o) => !steps.some((m) => Math.abs(o.sx - (m.x - m.y) * HW) < 108 && Math.abs(o.sy - (m.x + m.y) * HH + 14) < 62));
  for (const m of flora(map).marks) if (FLAT.has(m.name)) F.decor.push({ name: m.name, big: true, i: Math.floor(m.x), j: Math.floor(m.y), sx: Math.round((m.x - m.y) * HW), sy: Math.round((m.x + m.y) * HH) });
  F.decor.sort((a, b) => a.sy - b.sy); F.rapids.sort((a, b) => a.sy - b.sy);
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

const STEP = 8; // map pixels between the points of the coarse grid
const WET = 0, SHORE = 1, FORD = 2, BARE = 3, WOOD = 4, LIGHT = 5, DRY = 6, DOWN = 7, POOL = 8, BEAT = 9, TRACK = 10, FIELD = 11, PAVE = 12, RED = 13, WAYS = 14;

// The coarse grid for one piece: a list of [value at every point] in the order named above.
function survey(map, x0, y0, w, h) {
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
  const hill = (x, y) => bumps(x / 210, y / 105 + 9) + bumps(x / 74 + 50, y / 37) * 0.42;
  for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) {
    const n = j * gw + i, x = x0 + i * STEP, y = y0 + j * STEP, tx = (y / HH + x / HW) / 2, ty = (y / HH - x / HW) / 2;
    const p = bumps(x / 70, y / 35 + 31) - 0.5, q = bumps(x / 70 + 77, y / 35) - 0.5, s = bumps(x / 27 + 13, y / 13.5) - 0.5, t = bumps(x / 27, y / 13.5 + 71) - 0.5;
    aim(tx + p * 0.55 + s * 0.22, ty + q * 0.55 + t * 0.22); // the river keeps to its tiles, nearly
    G[WET][n] = see(F.wet); G[SHORE][n] = see(F.shore) + p * 0.16 + s * 0.07; G[FORD][n] = see(F.ford) + s * 0.55 + p * 0.5;
    aim(tx + p * 1.7 + s * 0.8, ty + q * 1.7 + t * 0.8); // bare patches and woods need not
    let bare = see(F.dirt); G[WOOD][n] = see(F.wood);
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
    G[DRY][n] = bumps(x / 190 + 7, y / 95) * 0.72 + bumps(x / 48, y / 24 + 40) * 0.28;
    G[POOL][n] = bumps(x / 120 + 19, y / 42) - 0.5; G[BEAT][n] = bumps(x / 52, y / 40 + 5) * 3.2 + x / 260;
  }
  for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) G[DOWN][j * gw + i] = (G[WET][Math.min(gh - 1, j + 1) * gw + i] - G[WET][Math.max(0, j - 1) * gw + i]) * 3.2; // above 0 where the water lies lower on the screen
  return { G, gw };
}

const GRASS = 1, DRYGRASS = 2, DIRT = 3, FOREST = 4, SAND = 5, WATER = 6, FALLOW = 7, PAVING = 8;
// for each kind of ground: how much of its contrast is left, its middle brightness, how much of its colour turns grey
const CALM = [[1, 100, 0], [0.42, 88, 0.27], [0.45, 102, 0.22], [0.8, 134, 0.12], [0.6, 88, 0.1], [0.85, 168, 0.08], [1, 100, 0], [1.25, 98, 0.10], [0.72, 118, 0.14]];

// Fill a canvas with the part of the map (in map pixels) that starts at (x0, y0) and is w x h large, for the piece (ci, cj) of C x C tiles.
// low: half the detail, for the zoomed-out view. Returns the foam along its shores, if it has any.
export function paintGround(ctx, map, x0, y0, w, h, ci, cj, C, sprites, low) {
  const S = tex[low ? 1 : 0], { TW, TH, dens } = S, pw = w * dens, ph = h * dens, px0 = Math.round(x0 * dens), py0 = Math.round(y0 * dens);
  const wrap = (v, n) => ((v % n) + n) % n, F = groundFields(map), { mid, fine, grain } = noise, N = map.size, { G, gw } = survey(map, x0, y0, w, h);
  const gTint = lit(LOOK.grass, LOOKS.classic.grass), dTint = lit(LOOK.dirt, LOOKS.classic.dirt).map((c, n) => c * (map.land.soil ? map.land.soil[n] : 1)), sTint = dTint.map((c, n) => c * [1.0, 1.03, 1.07][n]), none = [1, 1, 1], clay = [1.05, 1, 0.88], hay = gTint.map((c, n) => c * [0.88, 0.93, 0.92][n]);
  const id = ctx.createImageData(pw, ph), d = id.data, midX = x0 + w / 2, midY = y0 + h / 2, kinds = new Uint8Array(pw * ph), near = [];
  const row = new Float32Array(WAYS * gw), cell = STEP * dens;
  for (let y = 0; y < ph; y++) {
    const fy = (y + 0.5) / dens + y0, sy = Math.floor(fy), half = w / 2 * (1 - Math.abs(fy - midY) / (h / 2)) + 14; // a rim to see what lies next door
    const ty = wrap(y + py0, TH) * TW, ty2 = wrap(y + py0 + Math.round(101 * dens), TH) * TW, gy = ((y + py0) & 255) * NS;
    const gj = Math.floor((y + 0.5) / cell), gv = (y + 0.5) / cell - gj, g0 = gj * gw;
    for (let c = 0; c < WAYS; c++) for (let i = 0; i < gw; i++) row[c * gw + i] = G[c][g0 + i] * (1 - gv) + G[c][g0 + gw + i] * gv;
    let wet = 0, wetUp = 0, shore = 0, shoreUp = 0, ford = 0, fordUp = 0, worn = 0, wornUp = 0, wood = 0, woodUp = 0, light = 0, lightUp = 0, dry = 0, dryUp = 0, down = 0, downUp = 0, pool = 0, poolUp = 0, beat = 0, beatUp = 0, track = 0, trackUp = 0, plot = 0, plotUp = 0, brick = 0, brickUp = 0, red = 0, redUp = 0; // the slow changes at this pixel, and how they grow to the right
    let was = -1, x = Math.max(0, Math.floor((midX - half - x0) * dens)), tx = wrap(x + px0 - 1, TW), tx2 = wrap(tx + Math.round(217 * dens), TW);
    for (let xe = Math.min(pw, Math.ceil((midX + half - x0) * dens)); x < xe; x++) {
      if (++tx === TW) tx = 0; if (++tx2 === TW) tx2 = 0;
      const gi = Math.floor((x + 0.5) / cell);
      if (gi !== was) {
        was = gi; const u = (x + 0.5) / cell - gi, read = (c) => row[c * gw + gi] + (row[c * gw + gi + 1] - row[c * gw + gi]) * u, rise = (c) => (row[c * gw + gi + 1] - row[c * gw + gi]) / cell;
        wet = read(WET); wetUp = rise(WET); shore = read(SHORE); shoreUp = rise(SHORE); ford = read(FORD); fordUp = rise(FORD); worn = read(BARE); wornUp = rise(BARE); wood = read(WOOD); woodUp = rise(WOOD); light = read(LIGHT); lightUp = rise(LIGHT); dry = read(DRY); dryUp = rise(DRY); down = read(DOWN); downUp = rise(DOWN); pool = read(POOL); poolUp = rise(POOL); beat = read(BEAT); beatUp = rise(BEAT); track = read(TRACK); trackUp = rise(TRACK); plot = read(FIELD); plotUp = rise(FIELD); brick = read(PAVE); brickUp = rise(PAVE); red = read(RED); redUp = rise(RED);
      } else { wet += wetUp; shore += shoreUp; ford += fordUp; worn += wornUp; wood += woodUp; light += lightUp; dry += dryUp; down += downUp; pool += poolUp; beat += beatUp; track += trackUp; plot += plotUp; brick += brickUp; red += redUp; }
      const fx = (x + 0.5) / dens + x0, sx = Math.floor(fx), a = (sx & 255) + ((sy * 2) & 255) * NS, b = ((sx + 91) & 255) + ((sy * 2 + 37) & 255) * NS;
      const g = grain[((x + px0) & 255) + gy], wob = (mid[b] - 0.5) * 0.7 + (fine[b] - 0.5) * 0.3, t = (ty + tx) * 4, i = y * pw + x, n = i * 4;
      const edge = wet + wob * 0.13 + (g - 0.5) * 0.012, lip = down + (mid[a] - 0.66) * 2; // lip: how much of a broken bank stands here
      if (edge > 0.5) {
        kinds[i] = WATER;
        // water must not overlap the next piece, or the overlap would look darker
        const wx = (fy / HH + fx / HW) / 2, wy = (fy / HH - fx / HW) / 2;
        if (Math.floor(wx / C) !== ci || Math.floor(wy / C) !== cj) continue;
        let dep = Math.min(1, (edge - 0.5) * 2.2); dep = dep ** 1.35; dep = Math.max(0, Math.min(1, dep + pool * 0.9 * dep));
        const ff = Math.max(0, Math.min(1, (ford + wob * 0.5 - 0.16) * 1.35)), run = mid[a]; // a ford stays shallow all the way across
        dep *= 1 - 0.80 * ff;
        const src = dep + wob * 0.5 < 0.17 + ff * 0.12 ? S.sand : S.riverbed, bed = Math.max(0, 1 - dep * 1.45) * 0.80, deep = (0.04 + 0.40 * dep) * (1 - bed) + (lip > 0.1 && edge < 0.55 ? 0.3 : 0), al = bed + deep;
        const q = bed / al, z = 1 - q, l = 0.92 + run * 0.12 - dep * 0.35;
        d[n] = src[t] * 0.74 * l * q + 8 * z; d[n + 1] = src[t + 1] * 0.82 * l * q + 46 * z; d[n + 2] = src[t + 2] * 0.76 * l * q + 44 * z; d[n + 3] = 255 * Math.min(1, al);
        if (edge < 0.506 + fine[a] * 0.016 && g > 0.35) { d[n] = 206; d[n + 1] = 216; d[n + 2] = 200; d[n + 3] = 170; }
        const out = (edge - 0.5) / 0.15;
        if (out < 1.1) near.push(i, out, beat + 8, fine[b] * 0.75 + g * 0.25);
        continue;
      }
      // bright blades of grass reach over the edge of bare ground, dark gaps between them let it in
      const o2 = mid[a] + (g - 0.5) * 0.25 > 0.5 ? (ty2 + tx2) * 4 : t;
      const blade = (S.grass[o2 + 1] - 118) / 255 * 0.55, bare = worn + wob * 0.75 - blade, sandy = shore + wob * 0.13 - blade * 0.20;
      let src, o = t, k = light, tint = none, kind, rust = 0; const lane = track + wob * 0.10;
      if (sandy > 0.27 || edge > 0.44) {
        kind = SAND; src = S.sand; tint = sTint;
        if (edge > 0.36) k *= Math.max(0.62, 1 - (edge - 0.36 + (g - 0.5) * 0.04) * 3); // wet by the water
        else if (sandy < 0.295) k *= 0.84;
        if (lip > 0.12 && edge > 0.40) { src = S.dirt; k = edge > 0.425 ? 0.42 + fine[a] * 0.22 : 1.02; } // a low broken bank facing us
      } else if (brick + wob * 0.6 > 0.62) { // worn brick, earth between and over it at the edge
        kind = PAVING; src = S.paving; tint = clay; if (brick + wob * 0.6 < 0.665) k *= 0.72;
      } else if (plot + wob * 0.12 > -0.13 && worn < 0.8) { // a field at rest inside its low bank of earth
        if (plot + wob * 0.12 > 0.05) { kind = FALLOW; src = S.fallow; rust = red * 0.8; if (plot + wob * 0.12 < 0.11) k *= 0.70; }
        else { kind = DRYGRASS; src = S.drygrass; tint = hay; o = o2; k *= 1.10; }
      } else if (wood + wob * 0.7 - blade > 0.42) { kind = FOREST; src = S.forest; k *= 1.05; }
      else if (bare > 0.52 || track + wob * 0.55 - blade * 0.5 < 0.40) { kind = DIRT; src = S.dirt; tint = dTint; rust = red; if (bare < 0.57) k *= 0.80;
        if (lane < 0.56) { // two ruts with grass left standing between them, where it was not trodden away
          rust = Math.min(1, red + 0.35); const rut = Math.abs(lane - 0.27);
          if (rut < 0.075) k *= 0.74 + rut * 1.6; else if (lane > 0.27 && rut < 0.12) k *= 1.10; else if (lane < 0.13 && mid[b] + (g - 0.5) * 0.3 > 0.60) { kind = DRYGRASS; src = S.drygrass; tint = hay; o = o2; rust = 0; k *= 0.94; } else k *= 1.03;
        } }
      else if (bare > 0.36 || dry + wob * 0.35 - blade * 0.7 > 0.77) { kind = DRYGRASS; src = S.drygrass; tint = hay; o = o2; }
      else { kind = GRASS; src = S.grass; tint = gTint; o = o2; k *= 1.06 - wood * 0.25; }
      kinds[i] = kind;
      const warm = kind === GRASS ? 1 + (dry - 0.42) * 0.55 : 1; // the green leans to straw or to deep green from place to place
      // the ground keeps its texture but stays quiet, so that people and animals stand out from it
      const [soft, level, grey] = CALM[kind], L = src[o] * 0.3 + src[o + 1] * 0.59 + src[o + 2] * 0.11, L2 = (level + (L - level) * soft) * 0.92, f = L2 / Math.max(L, 24) * (1 - grey), add = L2 * grey;
      d[n] = (src[o] * f + add) * k * tint[0] * warm * (1 + 0.04 * rust); d[n + 1] = (src[o + 1] * f + add) * k * tint[1] * (1 - 0.13 * rust); d[n + 2] = (src[o + 2] * f + add) * k * tint[2] * (1 - 0.26 * rust); d[n + 3] = 255;
    }
  }
  ctx.putImageData(id, 0, 0);
  strew(ctx, sprites.raw['../ground/bits.png'], kinds, pw, ph, x0, y0, dens);
  for (const o of F.decor) {
    const far = o.big ? 130 : 60, wx = o.i + 0.5, wy = o.j + 0.5;
    if (o.sy < y0 - far || o.sy > y0 + h + far || o.sx < x0 - far || o.sx > x0 + w + far || F.worn[o.j * N + o.i] > (o.big ? 0 : 0.9)) continue;
    if (!o.big && !F.wet[o.j * N + o.i] && (F.lanes.some((q) => apart(wx, wy, q) < 0.7) || F.halls.some((q) => Math.max(Math.abs(q.x - wx), Math.abs(q.y - wy)) < q.r + 1.2))) continue;
    const m = sprites.man.decor[o.name]; if (!m) continue; const k = dens / m.pixel, img = sprites.raw[m.file], x = Math.round((o.sx - x0) * dens - m.ax * k), y = Math.round((o.sy - y0) * dens);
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

// Loose tufts, leaves and pebbles, thickest where one kind of ground meets another: they break the edge up. The same for every piece they touch.
function strew(ctx, img, kinds, pw, ph, x0, y0, dens) {
  const DX = 13, DY = 8, bw = img.width / BITS, bh = img.height / 4, z = dens / 1.5, { grain } = noise;
  const kindAt = (x, y) => { x = Math.round((x - x0) * dens); y = Math.round((y - y0) * dens); return x < 0 || y < 0 || x >= pw || y >= ph ? 0 : kinds[y * pw + x]; };
  for (let j = Math.floor(y0 / DY) - 1; j * DY < y0 + ph / dens + 12; j++) for (let i = Math.floor(x0 / DX) - 1; i * DX < x0 + pw / dens + 12; i++) {
    const n = ((j * 57) & 255) * NS + ((i * 31 + j * 7) & 255), r = grain[n], s = grain[(n + 3301) & 65535], x = (i + s) * DX, y = (j + grain[(n + 977) & 65535]) * DY, me = kindAt(x, y);
    if (!me || me === WATER || me === PAVING && r < 0.96) continue;
    const a = kindAt(x - 10, y), b = kindAt(x + 10, y), c = kindAt(x, y - 6), e = kindAt(x, y + 6), by = (k) => a === k || b === k || c === k || e === k, bare = by(DIRT) || by(SAND) || by(FOREST) || by(PAVING), green = by(GRASS);
    let what = -1;
    if (me === GRASS || me === DRYGRASS) { if (by(FOREST) && r > 0.7) what = 2; else if (bare && r < 0.62) what = me === DRYGRASS && r > 0.3 ? 0 : me - 1; else if (me === GRASS && by(DRYGRASS) && r < 0.3) what = 0; else if (r > 0.985) what = 3; }
    else if ((green || by(DRYGRASS)) && r < 0.28) what = green ? 0 : 1;
    else if (me === FOREST) { if (r > 0.86) what = 2; }
    else if (r > (me === SAND ? by(WATER) ? 0.80 : 0.92 : 0.955)) what = 3;
    else if (me === DIRT && r < 0.02) what = 1;
    if (what < 0) continue;
    const v = Math.floor(s * 997) % BITS;
    ctx.globalAlpha = what < 2 ? 0.55 : 0.8;
    ctx.drawImage(img, v * bw, what * bh, bw, bh, Math.round((x - x0) * dens - bw * z / 2), Math.round((y - y0) * dens - bh * z * 0.62), bw * z, bh * z);
  }
  ctx.globalAlpha = 1;
}
