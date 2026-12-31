// Big moments leave a mark in three places: the subject, the light and the ground. A shot of a great gun, its ball in a wall or a gate, a house that comes down.
// Pictures: tools/blender/moments/marks.py and holes.py (assets/moments). Only for the eye: nothing here changes the game; of all this only the holes are kept in a saved game (js/save.js, scars), and everything has a fixed upper number.
import { TILE_W, TILE_H, BUILDINGS } from './data.js';
import { T_DIRT, T_WATER } from './map.js';
import { freshJson, freshImage, later, owe } from './fresh.js';

const HW = TILE_W / 2, HH = TILE_H / 2, UP = 39.2, BASE = 'assets/moments/', TWO = Math.PI * 2;
const MAX = { smoke: 70, rocks: 200, prints: 70, lights: 8, seeps: 10, lit: 8, pools: 2 }, DIM = 0.06; // lit: men and walls in the light of all the shots together; pools: how many lights lie on the land at once; DIM: weaker than this a light is out
const WAY = { 0: 0, 1: 1, 3: 2, 4: 3, 5: 4 }; // the directions that are drawn; the others are these in a mirror
const TONES = { white: null, gran: [0.86, 0.79, 0.68], brick: [0.80, 0.62, 0.50], red: [0.84, 0.67, 0.55], dark: [0.62, 0.59, 0.56], earth: [0.80, 0.67, 0.49] };
const rand = (a, b) => a + Math.random() * (b - a), ease = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u));
export const LEAN = 0.5, CRASH = 0.72; // seconds: a house leans before it gives way; then it comes down
const FALLEN = LEAN + CRASH, FLAME = 0.295;
// A wall of brick or stone falls in its own way (tools/blender/wallfall.py): blow, bulge, then course by course. MASONRY: is ruin or building r such a wall, of age a; WALLFALL: how long it takes; TORN: when its neighbours show their broken ends.
export const WALLFALL = 1.8; const TORN = 0.70, STONES = { 2: 'brick', 3: 'gran', 4: 'red', 5: 'dark' };
export const masonry = (r, a = r.age) => r.type === 'wall' && !!STONES[a];
// Where the holes were cut (holes.py), in tiles from the middle: along the wall, and how high. L: the face on the left of the picture (towards +y), R: the one on the right (+x).
const PLACES = { 1: [0.62, 0.80], 2: [0.44, 0.52], 3: [0.62, 0.80], 4: [0.62, 0.74], 5: [0.62, 0.80] }, GATES = { 1: 0.55, 2: 0.62, 3: 0.86, 4: 0.78, 5: 0.74 };
const ROCK = { 1: 'cane', 2: 'brick', 3: 'gran', 4: 'red', 5: 'dark' };

export class Marks {
  constructor(R) {
    this.R = R; this.cells = null; this.made = new Map(); this.puffs = {}; this.lamps = {}; this.clear();
    owe(Promise.all([[freshJson, 'marks.json'], [freshImage, 'marks.png'], [freshImage, 'smoke.png'], [freshImage, 'pool.png'], [freshImage, 'round.png'], [freshImage, 'billow.png']].map(([get, f]) => later(4, (more) => get(BASE + f, more))))
      .then(([cells, img, smoke, pool, round, billow]) => { this.loose = billow; this.img = img; this.smokes = smoke; this.pool = pool; this.round = round; this.cells = cells; this.ready = this.prepare(); }, () => { /* the game plays on without them */ }));
  }
  // Everything that is made from these pictures is made beforehand, one piece in each picture of a quiet moment (update), and never in the middle of a fight.
  * prepare() {
    const c = document.createElement('canvas'), x = c.getContext('2d'), use = (img) => x.drawImage(img, 0, 0, 8, 8, 0, 0, 8, 8); c.width = c.height = 8;
    for (const img of [this.img, this.smokes, this.loose, this.pool, this.round]) { use(img); yield; }
    for (const name in TONES) { use(this.tone(name)); yield; }
    for (const name of ['burn', 'soot', 'recoil', 'ember0', 'ember1']) for (const d of [2, 6, 7]) if (this.cells[name]) { use(this.facing(name, d).img); yield; }
    for (const S of [140, 240, 400]) { this.lamp(S); yield; }
    this.whole({ img: this.img, sx: 0, sy: 0, sw: 1, sh: 1, ax: 0, ay: 0 }, { sw: 1, sh: 1, ax: 0, ay: 0 });
  }
  lamp(S) { let L = this.lamps[S]; if (!L) { L = this.lamps[S] = document.createElement('canvas').getContext('2d'); L.canvas.width = L.canvas.height = S; L.clearRect(0, 0, 1, 1); } return L; }
  clear() { this.smoke = []; this.rocks = []; this.prints = []; this.lights = []; this.seeps = []; this.jobs = []; this.holes = new WeakMap(); this.vents = new WeakMap(); this.lit0 = new WeakMap(); this.next = new WeakMap(); this.clock = 0; this.n = 0; this.ways = new WeakMap(); this.was = new WeakMap(); this.shown = new WeakMap(); this.last = new Map(); this.holds = new Map(); this.fell = []; }

  // ---------------------------------------------------------------- pictures
  cell(name, n) { const c = this.cells[name] && this.cells[name][n]; return c && { img: this.img, sx: c[0], sy: c[1], sw: c[2], sh: c[3], ax: c[4], ay: c[5], pixel: 2 }; }
  facing(name, d) {
    d = ((d % 8) + 8) % 8; if (WAY[d] !== undefined) return this.cell(name, WAY[d]);
    const key = name + d; let f = this.made.get(key); if (f) return f;
    f = this.cell(name, WAY[(10 - d) % 8]); const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = f.sw; c.height = f.sh; x.translate(f.sw, 0); x.scale(-1, 1); x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh);
    this.made.set(key, f = { ...f, img: c, sx: 0, sy: 0, ax: f.sw - f.ax }); return f;
  }
  // The smoke in the colour of what was struck.
  tone(name) {
    const t = TONES[name]; if (!t) return this.smokes; if (this.puffs[name]) return this.puffs[name];
    const c = this.puffs[name] = document.createElement('canvas'), x = c.getContext('2d'); c.width = this.smokes.width; c.height = this.smokes.height; x.drawImage(this.smokes, 0, 0);
    x.globalCompositeOperation = 'multiply'; x.fillStyle = `rgb(${t.map((v) => Math.round(v * 255)).join()})`; x.fillRect(0, 0, c.width, c.height); x.globalCompositeOperation = 'destination-in'; x.drawImage(this.smokes, 0, 0); return c;
  }

  // ---------------------------------------------------------------- what starts
  puff(x, y, o) { if (this.smoke.length < MAX.smoke + (o.wall ? 50 : 0) /* the smoke of the guns must not swallow the dust of the wall they bring down */) this.smoke.push({ x, y, z: 0, vx: 0, vy: 0, vz: 0, drag: 3, at: this.clock, life: 2, size: 1, alpha: 0.9, tone: 'white', k: this.n++ % 6, ...o }); }
  light(x, y, z, k, size, more) { if (this.lights.length >= MAX.lights) this.lights.shift(); this.lights.push({ x, y, z, k, size, at: this.clock, hold: 0.05, fade: 0.075, pool: this.lights.filter((l) => l.pool).length < MAX.pools, ...more }); }
  // Marks on the ground: one at the same place is renewed, not laid double.
  print(kind, x, y, d, life, more) {
    for (const p of this.prints) if (p.kind === kind && p.d === d && Math.abs(p.x - x) + Math.abs(p.y - y) < 0.45) { p.at = this.clock; return p; }
    if (this.prints.length >= MAX.prints) this.prints.shift(); const p = { kind, x, y, d, born: this.clock, at: this.clock, life, ...more }; this.prints.push(p); return p;
  }
  rock(kind, x, y, z, a, v, up) {
    if (this.rocks.length >= MAX.rocks) { const i = this.rocks.findIndex((r) => r.rest); if (i < 0) return; this.rocks.splice(i, 1); }
    this.rocks.push({ kind, x, y, z, vx: Math.cos(a) * v, vy: Math.sin(a) * v, vz: up, k: Math.floor(Math.random() * 6), r: Math.random() * 6, spin: rand(-15, 15), rest: 0 });
  }
  // A great gun has fired (js/bits.js, fired). (x, y): before its mouth, up: how high, a: which way, size: how great.
  shot(game, u, x, y, up, a, size = 1) {
    if (!this.cells || !this.R.game) return; const cx = Math.cos(a), cy = Math.sin(a), d = (Math.round(a / (Math.PI / 4)) + 8) % 8, map = game.map, i = Math.floor(x), j = Math.floor(y), ground = map.inside(i, j) ? map.floor(map.idx(i, j)) : T_WATER, dry = ground < T_WATER && up < 1.5;
    if (!(this.clock - this.lit0.get(u) < 0.3)) this.light(x + cx * 0.35, y + cy * 0.35, up, 1, size);
    const n = Math.round(Math.max(4, 13 - this.smoke.length / 7) * (0.7 + 0.3 * size)); // many guns share one cloud
    let room = 9; for (let q = 0.2; q < 3.6 && room === 9; q += 0.2) { const a1 = Math.floor(x + cx * q), b1 = Math.floor(y + cy * q), b = up < 1.5 && map.inside(a1, b1) && game.byId.get(map.occ[map.idx(a1, b1)]); if (b && b !== u && b.kind === 'building' && !b.dead && !b.def.walkable && b.type !== 'farm') room = Math.max(0.15, q - 0.45); } // a wall before the gun: the smoke stays on this side of it
    const near = Math.min(1, room / 2.4), front = room < 9 ? 15 : 0, at = this.clock; // soft: the loose clouds (tools/smoke.py, billow), which thin by themselves: hold, then fade
    for (let k = 0; k < 6; k++) { const v = (4 + 9 * k / 5) * near, w = rand(-0.5, 0.5); this.puff(x + cx * 0.1 * k * near, y + cy * 0.1 * k * near, { z: up + rand(-0.03, 0.03), vx: cx * v - cy * w, vy: cy * v + cx * w, vz: rand(-0.2, 0.5), at: at + rand(0, 0.03), drag: 5, life: rand(0.8, 1.2), size: rand(0.5, 0.8) * size, alpha: 1, soft: 1, hold: 0.12, fade: 0.32, front }); } // the jet: narrow, fast and dense
    for (let k = 0; k < n; k++) { // then it rolls out into billows, a few great ones and small ones between them; the wind takes them and tears them
      const s = (k + Math.random()) / n, v = Math.min(room * 3 * rand(0.7, 1), 0.5 + 9.5 * s ** 1.3 * rand(0.6, 1)), w = rand(-1, 1) * (2.3 - 0.9 * s);
      this.puff(x + cx * 0.3 * s, y + cy * 0.3 * s, { z: up + rand(-0.05, 0.05), vx: cx * v - cy * w, vy: cy * v + cx * w, vz: rand(-0.5, 1.7), at: at + rand(0, 0.05), life: rand(3, 4), size: (0.6 + 1.25 * Math.random() ** 2) * size, alpha: rand(0.75, 1), soft: 1, hold: 0.3, fade: rand(1.1, 1.6), front });
    }
    for (let k = 0; k < 4; k++) { const v = rand(1, 4.5) * near, w = rand(-1.6, 1.6); this.puff(x + cx * 0.4 * near, y + cy * 0.4 * near, { z: up < 1.5 ? 0.12 : up - 0.4, vx: cx * v - cy * w, vy: cy * v + cx * w, vz: 0, at: at + 0.12, life: rand(3.4, 4), size: rand(1.2, 1.8) * size, alpha: 0.26, soft: 1, flat: 0.5, hold: 0.8, fade: 1.8, front }); } // a thin veil stays low
    if (!dry) return;
    for (let k = 0; k < 7; k++) { const q = a + rand(-1.1, 1.1); this.puff(x + Math.cos(q) * 0.4, y + Math.sin(q) * 0.4, { z: 0.06, vx: Math.cos(q) * 2.4, vy: Math.sin(q) * 2.4, vz: 0.12, life: rand(0.7, 1.2), size: rand(0.5, 0.8), alpha: 0.34, tone: 'earth' }); } // dust pressed out along the ground
    const bx = x + cx * 0.02, by = y + cy * 0.02, p = this.print(ground === T_DIRT ? 'soot' : 'burn', bx, by, d, 100); p.hot = this.clock; p.game = map;
    if (u.kind !== 'building' && !u.def.boat) this.print('recoil', u.x - cx * 0.1, u.y - cy * 0.1, d, 70);
    const T = game.trod; if (T && T.v && T.tiles) for (let f = 0.1; f < 1.9; f += 0.25) for (let s = -0.25 - f * 0.12; s <= 0.3 + f * 0.12; s += 0.25) { const px = x + cx * f - cy * s, py = y + cy * f + cx * s, m = Math.floor(py) * map.size + Math.floor(px); if (map.inside(Math.floor(px), Math.floor(py)) && T.tiles[m]) T.stamp(px, py, 1.1, game.time, cx - cy > 0.3 ? 0 : cx - cy < -0.3 ? 1 : cx + cy < 0 ? 2 : 3); } // tall grass before it lies down
  }
  // How the wall is built: 1 cane on a bank of earth, 2 brick, 3 granite, 4 red stone, 5 basalt; 0: none of these.
  build(b) { const t = b.type; if (!b.built || !(t === 'wall' || t === 'gate_x' || t === 'gate_y')) return 0; const g = this.R.game, a = b.style || (g && g.players[b.owner]?.age) || this.R.sprites.ages[b.owner] || 1; return a > 5 ? 0 : a; }
  // Where a ball flying from (sx, sy) will strike building b: one of the places a hole can be shown, or null (js/bits.js looks for one itself). Holes are only shown on faces one sees.
  aim(b, sx, sy) {
    if (!this.cells) return null; const s = this.build(b); if (!s) return null;
    const dx = sx - b.x, dy = sy - b.y, rec = this.holes.get(b), full = (w) => (rec && rec.at[w] === 1 ? 1 : 0), end = (x, y, z, more) => ({ x: b.x + x, y: b.y + y, z, dx: (x - y) * HW, dy: (x + y) * HH - z * UP, ...more });
    if (b.type !== 'wall') {
      const alongX = b.type === 'gate_x', front = alongX ? dy : dx, X = s === 5 ? 1.46 : 1.5, z = GATES[s]; if (front <= 0.3) return end(alongX ? rand(-1, 1) : -0.5, alongX ? -0.5 : rand(-1, 1), rand(0.7, 1.2), { back: true });
      const side = alongX ? dx : dy; let w = Math.random() < 0.45 ? 2 : side < 0 ? 0 : 1; if (full(w)) w = [2, 0, 1].find((q) => !full(q)) ?? w; const u = w === 2 ? 0.1 : w ? X : -X, h = w === 2 ? 0.92 : w ? z + 0.06 : z; // the leaves, or the tower on his side
      return alongX ? end(u, 0.5, h, { hole: String(w), face: 'L' }) : end(0.5, u, h, { hole: String(w), face: 'R' });
    }
    const m = this.R.wallLook ? this.R.wallLook(this.R.game, b) & 15 : 0, L = dy > 0.3 && !(m & 8), Rr = dx > 0.3 && !(m & 2), face = L && (!Rr || dy >= dx) ? 'L' : Rr ? 'R' : null;
    if (!face) { const q = Math.max(Math.abs(dx), Math.abs(dy), 0.01); return end(dx / q * 0.45, dy / q * 0.45, 0.6, { back: true }); }
    let w = Math.random() < 0.5 ? 0 : 1; if (full(face + w) || (rec && rec.at[face + (1 - w)] === undefined && rec.at[face + w] !== undefined && Math.random() < 0.6)) w = 1 - w; w = this.edge(b, face) ?? w; // not where the wall comes to its end, broken in steps
    const u = w ? 0.17 : -0.17, z = PLACES[s][w]; return face === 'L' ? end(u, 0.45, z, { hole: 'L' + w, face }) : end(0.45, -u, z, { hole: 'R' + w, face });
  }
  // The ball strikes building b (js/bits.js, ball). e: where, from aim() or not; a: the way it flew; stone: thrown, not shot.
  hit(game, b, e, a, stone) {
    if (!this.cells) return; const s = this.build(b), age = game.players[b.owner] ? b.style || game.players[b.owner].age : 3, kind = ROCK[s || Math.min(age, 5)], tone = kind === 'cane' ? 'earth' : kind; let nx = -Math.cos(a), ny = -Math.sin(a);
    if (e.face) { nx = e.face === 'R' ? 1 : 0; ny = 1 - nx; }
    if (e.hole) {
      let r = this.holes.get(b); if (!r) { this.holes.set(b, r = { at: {}, order: [], low: b.hp }); (game.scars ||= new Map()).set(b.id, r); } const was = r.at[e.hole]; r.at[e.hole] = was === undefined ? 0 : 1; if (was === undefined) r.order.push(e.hole); r.low = b.hp; r.n = r.order.length; r.seen = null;
      if (this.seeps.length >= MAX.seeps) this.seeps.shift(); this.seeps.push({ b, x: e.x + nx * 0.06, y: e.y + ny * 0.06, z: e.z - 0.12, from: this.clock + 0.3, until: this.clock + 3.4, next: 0, tone, nx, ny });
    }
    const out = Math.atan2(ny, nx), wood = e.hole === '2', what = wood ? 'cane' : kind;
    if (!stone) this.light(e.x + nx * 0.25, e.y + ny * 0.25, e.z, 0.72, 0.62, { fade: 0.055 });
    if (!e.back) { for (let k = 0; k < 7; k++) this.rock(what, e.x + nx * 0.08, e.y + ny * 0.08, e.z + rand(-0.15, 0.15), out + rand(-0.9, 0.9), rand(0.35, 1.7) + (k ? 0 : 0.9), rand(0, 1.7)); this.print('grit_' + what, e.x + nx * 0.62, e.y + ny * 0.62, Math.floor(rand(0, 2)), 200); }
    for (let k = 0; k < 12; k++) { const q = out + rand(-1.2, 1.2), v = rand(0.4, 3.6); this.puff(e.x + nx * 0.05, e.y + ny * 0.05, { z: Math.max(0.1, e.z + rand(-0.15, 0.15)), vx: Math.cos(q) * v, vy: Math.sin(q) * v, vz: rand(-0.5, 1.1), drag: 3.2, life: rand(0.9, 2.5), size: rand(0.42, 0.85), alpha: rand(0.5, 0.85), tone: k % 4 ? tone : 'gran', front: e.back ? 0 : 20 }); }
  }
  // A building gives way (event `collapse`, js/bits.js, crumble): first it leans and dust runs out of it, then it comes down.
  fall(game, ev, tone) {
    if (!this.cells) return false; if (masonry({ type: ev.what }, ev.age) && ev.built !== false) return this.wallDust(game, ev); const h = ev.size * 0.45, kind = ROCK[Math.min(5, Math.max(1, ev.age || 1))], fort = /^(wall|gate|tower|fort|town)/.test(ev.what), wood = !fort && kind === 'cane', dust = kind === 'cane' ? 'earth' : kind === 'red' || kind === 'brick' ? kind : 'gran';
    for (let k = 0; k < 6 + ev.size * 4; k++) { const s = rand(-1, 1) * h, onX = Math.random() < 0.5; this.puff(ev.x + (onX ? h : s), ev.y + (onX ? s : h), { z: rand(0.5, 0.7 + ev.size * 0.35), vz: -0.7, vx: onX ? 0.3 : 0, vy: onX ? 0 : 0.3, at: this.clock + rand(0, 0.3), life: rand(0.7, 1.2), size: rand(0.35, 0.6), alpha: 0.75, tone: dust }); } // it trickles from the joints
    this.jobs.push({ at: this.clock + LEAN + 0.14, run: () => {
      const n = 8 + ev.size * 6, m = Math.min(44, 14 + ev.size * 9);
      for (let k = 0; k < m; k++) { const q = (k + Math.random()) / m * TWO, v = rand(1.4, 3.4) * (0.7 + ev.size * 0.15), r = h * rand(0.5, 1.05); this.puff(ev.x + Math.cos(q) * r, ev.y + Math.sin(q) * r, { z: rand(0.05, 0.35), vx: Math.cos(q) * v, vy: Math.sin(q) * v, vz: rand(0.1, 1.2), drag: 2.4, at: this.clock + rand(0, 0.16), life: rand(1.8, 4.4), size: rand(1, 1.75), alpha: rand(0.6, 0.95), tone: k % 3 ? dust : 'gran' }); }
      for (let k = 0; k < n; k++) { const q = rand(0, TWO), r = h * rand(0.7, 1.1); this.rock(wood || k % (fort ? 5 : 2) ? (wood || !fort ? 'cane' : kind) : fort ? 'cane' : kind, ev.x + Math.cos(q) * r, ev.y + Math.sin(q) * r, rand(0.3, 0.8 + ev.size * 0.3), q, rand(0.5, 2.2), rand(0, 2)); }
      for (let k = 0; k < Math.min(4, ev.size + 1); k++) { const q = k * 2.4 + ev.x; this.print('grit_' + (wood ? 'cane' : kind), ev.x + Math.cos(q) * h * 1.35, ev.y + Math.sin(q) * h * 1.35, k % 2, 170); }
      if (this.R.burning.has(ev.x + ',' + ev.y)) this.light(ev.x, ev.y, 0.5, 0.5, 0.8 + ev.size * 0.2, { hold: 0.1, fade: 0.22 }); // its fire flares up under the beams
    } });
    return true;
  }

  // ---------------------------------------------------------------- a wall of brick or stone comes down
  // Which way a fallen wall ran, 0 along x, 1 along y: from the walls, gates and fallen walls beside it. Asked once, while they still stand.
  wayOf(r) {
    let w = this.ways.get(r); if (w !== undefined) return w; const R = this.R, g = R.game, i = Math.floor(r.x), j = Math.floor(r.y), at = (a, b) => g.wallAt(i + a, j + b, r.owner) || g.ruins.some((q) => q !== r && /^(wall|gate)/.test(q.type) && Math.abs(q.x - i - a - 0.5) < (q.w || 1) / 2 && Math.abs(q.y - j - b - 0.5) < (q.h || 1) / 2);
    w = !at(-1, 0) && !at(1, 0) && (at(0, -1) || at(0, 1)) ? 1 : 0; this.ways.set(r, w); return w;
  }
  // What the one who looks saw last of a wall that is hurt (js/render.js, house), so that its fall begins with that.
  saw(e, look, bad) { if (e.hp >= e.maxHp && !this.last.size) return; const q = this.last.get(e.id); if (q) { q.look = look; q.bad = bad; } else { if (this.last.size > 400) this.last.clear(); this.last.set(e.id, { look, bad }); } }
  // Its neighbours stand whole until it has gone from between them. Null or a set of tiles, for js/render.js, joins.
  held() { if (!this.holds.size) return null; for (const [k, t] of this.holds) if (t < this.clock || t > this.clock + 2) this.holds.delete(k); return this.holds; }
  wallDust(game, ev) {
    const kind = STONES[ev.age], q = { type: 'wall', x: ev.x, y: ev.y, owner: ev.owner }, way = this.wayOf(q), at = (u, v) => (way ? [ev.x + v, ev.y + u] : [ev.x + u, ev.y + v]), go = (u, v) => (way ? { vx: v, vy: u } : { vx: u, vy: v }), N = game.map.size;
    this.holds.set(Math.floor(ev.y) * N + Math.floor(ev.x), this.clock + TORN); this.fell.push({ x: ev.x, y: ev.y, way, id: ev.id, at: this.clock }); if (this.fell.length > 12) this.fell.shift();
    const dust = (u, v, o, a = 0, b = 0) => this.puff(...at(u, v), { tone: kind, wall: 1, ...go(a, b), ...o }), stone = (u, v, z, a, b, up) => { const w = go(a, b); this.rock(kind, ...at(u, v), z, Math.atan2(w.vy, w.vx), Math.hypot(w.vx, w.vy), up); };
    for (const p of this.smoke) if (Math.abs(p.x - ev.x) < 1 && Math.abs(p.y - ev.y) < 1 && !p.wall) { p.alpha *= 0.3; p.size *= 0.7; } // the dust of the ball itself must not hide how the face cracks
    // the blow: stones jump out of the face, dust bursts from every joint
    for (let k = 0; k < 9; k++) stone(rand(-0.4, 0.4), 0.48, rand(0.5, 1.3), rand(-0.9, 0.9), rand(0.5, 2.4), rand(0.2, 2.2));
    for (let k = 0; k < 9; k++) dust(rand(-0.45, 0.45), 0.46, { z: rand(0.35, 1.25), vz: rand(-0.4, 0.4), at: this.clock + rand(0.16, 0.4), life: rand(0.4, 0.7), size: rand(0.16, 0.34), alpha: rand(0.4, 0.7), front: 18 }, rand(-0.4, 0.4), rand(0.6, 2.2));
    for (let k = 0; k < 6; k++) dust(rand(-0.45, 0.45), rand(-0.3, 0.3), { z: 1.35, vz: rand(0, 0.5), at: this.clock + rand(0.02, 0.25), life: rand(0.6, 1), size: rand(0.3, 0.55), alpha: 0.6, front: 18 });
    for (let k = 0; k < 6; k++) dust(rand(-0.48, 0.48), 0.5, { z: rand(0.6, 1.2), vz: -0.9, at: this.clock + rand(0.2, 0.5), life: rand(0.5, 0.9), size: rand(0.25, 0.45), alpha: 0.6, front: 18 }, 0, 0.25); // it trickles where the face bulges
    // the mass strikes the ground: the dust is pressed out low to both sides, rolls on, and thins
    for (let k = 0; k < 44; k++) { // widest along the wall, for there it is held on one side; what is far out is small and thin
      const s = k % 5 < 3 ? 1 : -1, w = rand(-1, 1), v = rand(0.3, 1) * (1 - 0.45 * w * w); dust(w * 0.5, s * rand(0.35, 0.6), { z: rand(0.02, 0.14), vz: rand(0, 0.22), drag: rand(1.1, 1.9), at: this.clock + rand(0.58, 1.3), life: rand(1.6, 3), size: rand(0.7, 1.55), alpha: rand(0.36, 0.7), tone: k % 5 ? kind : 'gran', front: s > 0 ? 16 : 0 }, w * 3.6, s * v * 3.2);
    }
    for (let k = 0; k < 8; k++) dust(rand(-0.5, 0.5), rand(-0.3, 0.3), { z: rand(0.4, 0.9), vz: rand(0.2, 1.1), at: this.clock + rand(0.55, 0.95), life: rand(0.9, 1.6), size: rand(0.7, 1.2), alpha: rand(0.25, 0.45), front: 14 }, rand(-0.4, 0.4), rand(-0.3, 0.6)); // and some goes up where it stood
    for (const s of [-1, 1]) for (let k = 0; k < 3; k++) dust(s * 0.55, rand(-0.3, 0.45), { z: rand(0.3, 1.2), vz: -0.3, at: this.clock + TORN - 0.08 + rand(0, 0.1), life: rand(0.6, 1), size: rand(0.5, 0.8), alpha: 0.75, front: 18 }, 0, 0.2); // over the ends that tear
    this.jobs.push({ at: this.clock + 0.78, run: () => {
      for (let k = 0; k < 12; k++) { const s = k % 4 ? 1 : -1; stone(rand(-0.6, 0.6), s * rand(0.5, 0.8), rand(0.15, 0.5), rand(-1, 1), s * rand(0.6, 2.6), rand(0.4, 1.8)); }
      for (const [u, v] of [[-0.3, 1.0], [0.45, 0.85], [0, -0.95]]) this.print('grit_' + kind, ...at(u, v), u > 0 ? 1 : 0, 170);
    } });
    return true;
  }
  // The outline of what was seen last, as a way to clip by: where the wall was broken off already, or ran out in steps, nothing stands up again. f: that picture
  edgeOf(f) {
    const w = Math.ceil(f.sw / f.pixel), c = (this.probe2 ||= document.createElement('canvas').getContext('2d', { willReadFrequently: true })), h = f.sh; c.canvas.width = w; c.canvas.height = h; c.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, w, h);
    const d = c.getImageData(0, 0, w, h).data, p = new Path2D(), x0 = -f.ax / f.pixel, low = -14, tops = []; for (let i = 0; i < w; i++) { let j = 0; while (j < h && d[(j * w + i) * 4 + 3] < 200) j++; tops.push(j < h ? Math.min(low, (j - f.ay) / f.pixel) : low); }
    p.moveTo(-400, 300); p.lineTo(-400, low); for (let i = 0; i < w; i++) { const y = Math.min(tops[Math.max(0, i - 1)], tops[i], tops[Math.min(w - 1, i + 1)]) - 1; p.lineTo(x0 + i, y); p.lineTo(x0 + i + 1, y); } p.lineTo(400, low); p.lineTo(400, 300); p.closePath(); return p;
  }
  // Fallen wall r, r.t seconds after it was lost, and later as the heap it leaves. left: how much of it is still to be seen. False: its pictures are not there yet
  wallFalls(ctx, r, left) {
    const R = this.R, S = R.sprites, s = S.stagesOf(r), times = s && s.m.times; if (!this.cells) return false;
    const stands = () => { if (r.t >= WALLFALL) return; const g = this.shown.get(r) || S.building('wall', r.owner, this.wayOf(r) ? 12 : 3, r.age); if (g && g.img) R.blit(ctx, g, r.sx, r.sy); }; // its pictures are still on their way (struck down at one blow): until then it stands
    if (!times) { if (!s) stands(); return !s; }
    const n = times.length, way = this.wayOf(r) * n, T = Math.max(0, r.t + (this.part || 0)), pic = (i) => { const g = S.fallAt(r, way + i); if (g) this.shown.set(r, g); return g || this.shown.get(r); }; // in a great battle a picture may come a moment later (js/sprites.js, tintFrame): then the last one is shown once more, never nothing
    if (T >= WALLFALL) { const g = pic(n - 1); if (!g) return false; ctx.globalAlpha = left; R.blit(ctx, g, r.sx, r.sy); ctx.globalAlpha = 1; R.weathering.ruin(ctx, r, left, way ? 1 : 0); this.was.delete(r); return true; }
    let q = this.was.get(r); if (!q) { const k = this.fell.find((f) => Math.abs(f.x - r.x) + Math.abs(f.y - r.y) < 0.1), l = (k && this.last.get(k.id)) || null, e = { type: 'wall', owner: r.owner, style: r.age, def: BUILDINGS.wall }, f = l && ((l.bad && S.hurt(e, l.look, l.bad)) || S.building('wall', r.owner, l.look, r.age)); this.was.set(r, q = { f, bad: l && l.bad === 2, edge: f && f.img && (l.bad || l.look > 15) ? this.edgeOf(f) : null }); if (k) this.last.delete(k.id); }
    const V = q.bad ? T + 0.42 * (1 - T / WALLFALL) : T; let i = 0; while (i < n - 1 && times[i + 1] <= V) i++; const g = pic(i); if (!g) { stands(); return true; } // broken already, it has no crest left to shake: it gives way at once
    if (q.edge && T < 1) { ctx.save(); ctx.translate(r.sx, r.sy - Math.max(0, T - 0.6) * 160); ctx.clip(q.edge); ctx.translate(0, Math.max(0, T - 0.6) * 160); }
    const x = q.edge && T < 1 ? 0 : r.sx, y = q.edge && T < 1 ? 0 : r.sy; R.blit(ctx, g, x, y); if (q.edge && T < 1) ctx.restore();
    const fade = q.bad ? 0.22 : 0.12; if (q.f && T < fade) { ctx.globalAlpha = 1 - T / fade; R.blit(ctx, q.f, r.sx, r.sy); ctx.globalAlpha = 1; }
    return true;
  }
  // The stones that rolled before the foot of the next piece of wall lie in front of it, though it stands nearer. Is there such a piece?
  spills(r) { return !!this.cells && r.t > TORN && !!this.R.game.wallAt(Math.floor(r.x) + (this.wayOf(r) ? 0 : 1), Math.floor(r.y) + (this.wayOf(r) ? 1 : 0), r.owner); }
  spill(ctx, r, left) {
    const g = this.shown.get(r), d = this.wayOf(r) ? -1 : 1; if (!g) return; ctx.save(); ctx.beginPath(); // the ground before its face
    ctx.moveTo(r.sx - d * 3, r.sy + 4); ctx.lineTo(r.sx + d * 70, r.sy + 40); ctx.lineTo(r.sx + d * 70, r.sy + 110); ctx.lineTo(r.sx - d * 60, r.sy + 110); ctx.lineTo(r.sx - d * 60, r.sy + 34); ctx.closePath(); ctx.clip();
    ctx.globalAlpha = left; this.R.blit(ctx, g, r.sx, r.sy); ctx.restore();
  }

  // ---------------------------------------------------------------- one frame
  // The rules step thirty times a second; what is drawn here moves with the picture in between (alpha: how far it is from the last step to the next).
  update(game, list, alpha = 1) {
    if (this.game !== game) { this.clear(); this.game = game; this.moved = this.clock = game.time; for (const [id, r] of game.scars || []) { const b = game.byId.get(id); if (b) this.holes.set(b, r); } }
    const now = game.time + (this.part = (alpha - 1) / 30), gone = Math.max(0, Math.min(3, now - this.moved)), steps = Math.ceil(gone / 0.05), dt = gone / Math.max(1, steps); this.moved = this.clock = now; if (!this.cells) return; if (this.ready && !this.smoke.length && this.ready.next().done) this.ready = null;
    if (this.jobs.length) { const due = this.jobs.filter((j) => j.at <= now); this.jobs = this.jobs.filter((j) => j.at > now); for (const j of due) j.run(); }
    if (this.smoke.length) this.smoke = this.smoke.filter((s) => now < s.at + s.life);
    if (this.lights.length) this.lights = this.lights.filter((l) => now - l.at < l.hold || this.power(l) > DIM);
    if (this.prints.length && (this.tick = (this.tick || 0) + 1) % 60 === 0) this.prints = this.prints.filter((p) => now < p.at + p.life);
    for (let q = 0; q < steps; q++) for (const r of this.rocks) {
      if (r.rest) { r.rest += dt; continue; } r.vz -= 7.5 * dt; r.x += r.vx * dt; r.y += r.vy * dt; r.z += r.vz * dt; r.r += r.spin * dt;
      if (r.z <= 0) { r.z = 0; if (r.vz < -1.4) { r.vz *= -0.3; r.vx *= 0.5; r.vy *= 0.5; r.spin *= 0.5; } else r.rest = 0.01; }
    }
    if (this.rocks.length && this.rocks[0].rest > 260) this.rocks.shift();
    for (const s of this.seeps) if (!s.b.dead && now > s.from && now > s.next) { s.next = now + 0.14; const u = (s.until - now) / 3.1; this.puff(s.x + rand(-0.12, 0.12) * s.ny, s.y + rand(-0.12, 0.12) * s.nx, { z: s.z, vx: s.nx * 0.25, vy: s.ny * 0.25, vz: -0.28, drag: 0.6, life: 1.1, size: 0.3, alpha: 0.5 * u, tone: s.tone, front: 20 }); } // the hole goes on breathing dust
    if (this.seeps.length) this.seeps = this.seeps.filter((s) => !s.b.dead && now < s.until);
    // the picture of the gun shows its flame a moment before the ball leaves it: the light comes with the flame
    for (const e of list) if (e.kind === 'unit' && e.def.cls === 'gun' && this.guns && this.guns[e.type]?.big && !e.def.lob && e.anim === 'attack' && e.animT >= FLAME && e.animT < FLAME + 0.12 && !(now - this.lit0.get(e) < 1) && game.visibleAt(e.x, e.y)) {
      const G = this.guns[e.type], a = e.dir * Math.PI / 4; this.lit0.set(e, now); this.light(e.x + Math.cos(a) * (G.far + 0.35), e.y + Math.sin(a) * (G.far + 0.35), G.up, 1, e.type === 'cannon' ? 0.85 : 1, { hold: 0.09 });
    }
    // the match goes down: a wisp and a small light over the vent before the shot
    for (const e of list) if (e.kind === 'unit' && e.def.cls === 'gun' && e.def.projectile === 'ball' && !e.def.lob && e.def.splash && (e.anim === 'attack' || e.anim === 'attack2') && e.animT < 0.3 && this.vents.get(e) !== e.blow) {
      this.vents.set(e, e.blow); const a = e.dir * Math.PI / 4, x = e.x - Math.cos(a) * 0.28, y = e.y - Math.sin(a) * 0.28;
      this.light(x, y, 0.95, 0.4, 0.34, { hold: 0.22, fade: 0.03, rise: 0.12 }); for (let k = 0; k < 4; k++) this.puff(x, y, { z: 0.95, vz: 0.7, at: this.clock + k * 0.06, life: 0.8, size: 0.22, alpha: 0.6 });
    }
    // Whom a light falls on is settled when it is lit: the nearest, and not more than all lights together may have.
    for (const l of this.lights) if (!l.on) {
      let n = MAX.lit; for (const q of this.lights) if (q.on) n -= q.on.size; const near = [];
      for (const e of list) if ((e.kind === 'unit' || e.kind === 'building') && e.def) { const wide = e.kind === 'building' ? Math.max(e.w || e.size, e.h || e.size) / 2 : 0, d = Math.max(0, Math.hypot(e.x - l.x, e.y - l.y) - wide); if (d < 3.1 * l.size + wide) near.push([d - (wide ? 0.6 : 0), e]); }
      l.on = new Set(near.sort((a, b) => a[0] - b[0]).slice(0, Math.max(0, Math.min(5, n))).map((q) => q[1]));
    }
  }
  seen(x, y) { const v = this.view; return x > v.left && x < v.right && y > v.top && y < v.bottom; }
  power(l) { const t = this.clock - l.at; return t < 0 ? 0 : l.k * (l.rise && t < l.rise ? t / l.rise : t < l.hold ? 1 : Math.exp(-(t - l.hold) / l.fade)); }
  // Under everything that stands: burnt grass, wheel marks, gravel, stones, and the light on the land.
  ground(ctx, game) {
    if (!this.cells) return; this.view = this.R.bits.view(); const R = this.R, at = this.clock;
    for (const p of this.prints) {
      const x = (p.x - p.y) * HW, y = (p.x + p.y) * HH; if (!this.seen(x, y) || !game.visibleAt(p.x, p.y)) continue; const left = p.at + p.life - at; if (left <= 0) continue;
      ctx.globalAlpha = Math.min(1, left / 20, (at - p.born) / 0.12 + 0.2) * (p.kind === 'recoil' ? 0.75 : 1); const f = p.kind.startsWith('grit') ? this.cell(p.kind, p.d) : this.facing(p.kind, p.d); R.blit(ctx, f, x, y);
      if (p.hot !== undefined) { const t = at - p.hot; if (t < 7) { ctx.globalCompositeOperation = 'lighter'; for (const [v, k] of [[0, 1.1], [1, 2.3]]) { const g = Math.min(1, t / 0.08) * Math.exp(-t / k); if (g > 0.03) { ctx.globalAlpha = g; R.blit(ctx, this.facing('ember' + v, p.d), x, y); } } ctx.globalCompositeOperation = 'source-over'; } }
    }
    for (const r of this.rocks) if (r.rest) { const x = (r.x - r.y) * HW, y = (r.x + r.y) * HH; if (!this.seen(x, y) || !game.visibleAt(r.x, r.y)) continue; ctx.globalAlpha = r.rest > 240 ? (260 - r.rest) / 20 : 1; R.blit(ctx, this.cell('lie_' + r.kind, r.k), x, y); }
    if (this.lights.length) {
      ctx.globalCompositeOperation = 'lighter';
      for (const l of this.lights) { const k = this.power(l), x = (l.x - l.y) * HW, y = (l.x + l.y) * HH, w = this.pool.width * l.size * 0.92, h = this.pool.height * l.size * 0.92; if (k < DIM || !l.pool || !game.visibleAt(l.x, l.y)) continue; ctx.globalAlpha = k * 0.5; ctx.drawImage(this.pool, x - w / 2, y - h / 2, w, h); }
      ctx.globalCompositeOperation = 'source-over';
    }
    ctx.globalAlpha = 1;
  }
  // The light of a shot on what stands near: its own picture once more in the light, brightest on the side of the fire. f: the picture just drawn at (sx, sy); id: whose it is
  lit(ctx, e, f, wide = 0, lights = this.lights, force) { // lights, force: one light of js/moments.js, and how strong it is just now
    if (!f || !f.img || !f.pixel) return; const { x, y, sx, sy } = e;
    for (const l of lights) {
      if (!l.on || !l.on.has(e)) continue; const reach = 3.1 * l.size + wide, d = Math.max(0, Math.hypot(x - l.x, y - l.y) - wide); if (d > reach) continue; const k = (force ?? this.power(l)) * (wide ? 1 : (1 - d / reach) ** 1.3); if (k < DIM) continue;
      const p = f.pixel, r = this.round.width * l.size * (wide ? 1.05 : 1.5), lx = ((l.x - l.y) * HW - sx) * p + f.ax, ly = ((l.x + l.y) * HH - l.z * UP - sy) * p + f.ay, R = r * p / 2, H = this.R.k / p <= 0.75 ? 0.5 : 1 /* seen small: made at half the size, a quarter of the work */, x0 = Math.max(0, Math.floor((lx - R) / 2) * 2), y0 = Math.max(0, Math.floor((ly - R) / 2) * 2), x1 = Math.min(f.sw, Math.ceil(lx + R)), y1 = Math.min(f.sh, Math.ceil(ly + R)), w = (x1 - x0) & ~1, h = (y1 - y0) & ~1, W = w * H, V = h * H; if (w < 2 || h < 2 || w > 400 || h > 400) continue;
      const S = W <= 70 && V <= 70 ? 70 : W <= 140 && V <= 140 ? 140 : W <= 240 && V <= 240 ? 240 : 400, L = this.lamp(S); // no larger than needed: the browser copies it whole each time
      const c = L, q = this.round.width / (2 * R); c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, W, V); c.drawImage(this.round, (x0 - lx + R) * q, (y0 - ly + R) * q, w * q, h * q, 0, 0, W, V); c.globalCompositeOperation = 'multiply'; c.drawImage(f.img, f.sx + x0, f.sy + y0, w, h, 0, 0, W, V); c.globalCompositeOperation = 'destination-in'; c.drawImage(f.img, f.sx + x0, f.sy + y0, w, h, 0, 0, W, V);
      ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = Math.min(1, k * (wide ? 0.62 : 1.05)); this.R.blit(ctx, { img: L.canvas, pixel: p * H, sx: 0, sy: 0, sw: W, sh: V, ax: (f.ax - x0) * H, ay: (f.ay - y0) * H }, sx, sy); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    }
  }
  man(ctx, e, f) { if (this.lights.length) this.lit(ctx, e, f); }
  // After the picture f of building e: its holes, and the light on it. strip: { open, x0, x1 }, the piece of a gate that was drawn just now, and whether the gate is up
  wall(ctx, e, f, strip) {
    if (!this.cells || !f) return;
    if (e.hp < e.maxHp * 0.2 && (!strip || !strip.x0) && !e.pitched && !(this.next.get(e) > this.clock)) { // it will not stand much longer: dust trickles from its joints
      if (this.next.has(e)) { const h = e.size * 0.45, s = rand(-1, 1) * h, onX = Math.random() < 0.5; for (let k = 0; k < 3; k++) this.puff(e.x + (onX ? h : s), e.y + (onX ? s : h), { z: 0.5 + e.size * 0.2, vz: -0.6, vx: onX ? 0.15 : 0, vy: onX ? 0 : 0.15, drag: 0.8, at: this.clock + k * 0.09, life: 0.9, size: 0.22, alpha: 0.5, tone: 'gran' }); }
      this.next.set(e, this.clock + rand(0.8, 2.6));
    }
    if (e.type === 'wall') this.carry(ctx, e);
    const r = this.holes.get(e); if (r && r.order.length) this.show(ctx, e, r, f, strip);
    if (this.lights.length) this.lit(ctx, e, strip ? { ...f, sx: f.sx + strip.x0, sw: strip.x1 - strip.x0, ax: f.ax - strip.x0 } : f, Math.max(e.w || e.size, e.h || e.size) / 2);
  }
  show(ctx, e, r, f, strip) {
    if (e.hp >= e.maxHp) { this.holes.delete(e); this.game?.scars?.delete(e.id); return; }
    const keep = e.hp <= r.low ? r.n : Math.ceil(r.n * (1 - (e.hp - r.low) / (e.maxHp - r.low))); if (e.hp <= r.low) { r.low = e.hp; r.n = r.order.length; } while (r.order.length > keep) delete r.at[r.order.pop()]; // mended, one after the other
    const s = this.build(e), name = e.type + (s > 1 ? '_a' + s : ''), bad = e.hp / e.maxHp < 0.33 ? 2 : 1; if (!s) return;
    const look = bad + name + (f.sx | 0) + '_' + (f.sy | 0); if (r.seen !== look) { r.seen = look; r.hide = {}; for (const w of r.order) if (bad === 2 || (e.type === 'wall' && this.edge(e, w[0]) !== null)) { const g = this.hole(name, w, 0); if (g && !this.whole(f, g)) r.hide[w] = 1; } } // where the wall itself is gone there is no hole
    for (const w of r.order) { if (r.hide[w] || (strip && strip.open && w === '2')) continue; let g = this.hole(name, w, r.at[w]); if (!g) continue;
      if (strip) { const o = f.ax - g.ax, a = Math.max(0, strip.x0 - o), b = Math.min(g.sw, strip.x1 - o); if (b <= a) continue; g = { ...g, sx: g.sx + a, sw: b - a, ax: g.ax - a }; } else g = this.within(e, w, g);
      this.R.blit(ctx, g, e.sx, e.sy); }
  }
  hole(name, w, size) { return this.cell(name + '|' + w + size, 0); }
  // Nothing of a hole hangs over the end of a wall: cut at the edge of its tile where no wall follows; and what lies on the next tile in front is drawn again with that one (carry).
  within(e, w, g) {
    if (e.type !== 'wall') return g; const L = w[0] === 'L', [lo, hi] = L ? [-30, 2] : [-2, 30], x0 = -g.ax / 2, x1 = x0 + g.sw / 2, back = this.beside(e, L ? -1 : 0, L ? 0 : -1), front = this.beside(e, L ? 1 : 0, L ? 0 : 1); let a = 0, b = g.sw;
    if (!(L ? back : front) && x0 < lo) a = Math.round((lo - x0) * 2); if (!(L ? front : back) && x1 > hi) b = g.sw - Math.round((x1 - hi) * 2); return a || b < g.sw ? { ...g, sx: g.sx + a, sw: b - a, ax: g.ax - a } : g;
  }
  // A wall that goes on to one side only: which of the two places on this face lies on that side; else null.
  edge(e, face) { const L = face === 'L', a = this.beside(e, L ? -1 : 0, L ? 0 : 1), b = this.beside(e, L ? 1 : 0, L ? 0 : -1); return a && !b ? 0 : b && !a ? 1 : null; }
  beside(e, i, j) { const g = this.game, m = g && g.map, a = e.tx + i, b = e.ty + j; if (!m || !m.inside(a, b)) return null; const o = m.occ[m.idx(a, b)] && g.byId.get(m.occ[m.idx(a, b)]); return o && o.type === 'wall' && !o.dead && o.built ? o : null; }
  carry(ctx, e) {
    for (const [F, i, j] of [['L', -1, 0], ['R', 0, -1]]) {
      const o = this.beside(e, i, j), r = o && this.holes.get(o), s = r && this.build(o); if (!s) continue;
      for (const w of r.order) if (w[0] === F && !(r.hide && r.hide[w])) { const g = this.hole('wall' + (s > 1 ? '_a' + s : ''), w, r.at[w]), x0 = g ? -g.ax / 2 : 0, x1 = g ? x0 + g.sw / 2 : 0; if (F === 'L' && x1 > 2) { const a = Math.round((2 - x0) * 2); this.R.blit(ctx, { ...g, sx: g.sx + a, sw: g.sw - a, ax: g.ax - a }, o.sx ?? (o.x - o.y) * HW, o.sy ?? (o.x + o.y) * HH); } else if (F === 'R' && x0 < -2) { const n = Math.round((-2 - x0) * 2); this.R.blit(ctx, { ...g, sw: n }, o.sx ?? (o.x - o.y) * HW, o.sy ?? (o.x + o.y) * HH); } }
    }
  }
  // Is the picture f of the wall solid where hole g lies?
  whole(f, g) {
    if (!f || !f.img) return true; const c = this.one || (this.one = document.createElement('canvas').getContext('2d', { willReadFrequently: true })); let n = 0;
    for (const [a, b] of [[0.5, 0.5], [0.3, 0.35], [0.7, 0.35], [0.5, 0.15], [0.5, 0.8]]) { const x = Math.round(f.ax - g.ax + g.sw * a), y = Math.round(f.ay - g.ay + g.sh * b); if (x < 0 || y < 0 || x >= f.sw || y >= f.sh) continue; c.clearRect(0, 0, 1, 1); c.drawImage(f.img, f.sx + x, f.sy + y, 1, 1, 0, 0, 1, 1); if (c.getImageData(0, 0, 1, 1).data[3] > 200) n++; }
    return n >= 5;
  }
  // A house in its fall, r.t seconds after it was lost: it leans, broken as it is, then the stages of the collapse follow, faster and faster. False: nothing to show (js/render.js draws it as before).
  falling(ctx, r) {
    const T = Math.max(0, r.t + (this.part || 0)); if (!this.cells || T >= FALLEN) return false; const side = (r.look * 7 + Math.round(r.x)) % 2 ? 1 : -1, R = this.R;
    const lean = (f, u, sink) => { ctx.save(); ctx.transform(1, 0, -side * 0.085 * u, 1, side * 0.085 * u * r.sy, 0); R.blit(ctx, f, r.sx, r.sy + sink); ctx.restore(); };
    const m = R.sprites.stagesOf(r); if (!m) return false;
    const hurt = R.sprites.hurt({ type: r.type, pitched: r.pitched, owner: r.owner, style: r.age, def: BUILDINGS[r.type] || {} }, r.look, 2);
    if (T < LEAN) { const g = hurt || R.sprites.fallAt(r, m.from), u = (T / LEAN) ** 2; if (!g) return false; lean(g, u, u * 1.5); R.fallFire(ctx, r, 0); return true; }
    const n = m.n, from = Math.min(n - 1, m.from + (hurt ? 1 : 0)) /* broken already: its roof is not whole again */, q = ((T - LEAN) / CRASH) ** 1.35 * (n - from), i = Math.min(n - 1, from + Math.floor(q)), g = R.sprites.fallAt(r, i); if (!g) return false; const w = 1 - Math.min(1, (T - LEAN) / 0.3), part = q - Math.floor(q);
    lean(g, w, i < n - 1 ? part * 3 : 0); if (i < n - 1 && part > 0.5) { const h = R.sprites.fallAt(r, i + 1); if (h) { ctx.globalAlpha = (part - 0.5) * 2; lean(h, w, 0); ctx.globalAlpha = 1; } }
    if (hurt && T - LEAN < 0.16) { ctx.globalAlpha = 1 - (T - LEAN) / 0.16; lean(hurt, 1, 2); ctx.globalAlpha = 1; }
    R.fallFire(ctx, r, Math.min(1, (T - LEAN) / CRASH / 0.8) ** 1.6); return true;
  }
  // What flies and drifts, among all that stands on the land (js/render.js, sights).
  sights(game, out) {
    if (!this.cells) return; if (!this.view) this.view = this.R.bits.view(); const v = this.R.bits.view(), at = this.clock;
    for (const s of this.smoke) {
      const t = at - s.at; if (t < 0 || t >= s.life || s.alpha * (1 - t / s.life) * 1.8 < 0.05) continue; const go = (1 - Math.exp(-s.drag * t)) / s.drag, wind = s.soft ? t * (0.08 + 0.10 * t / (t + 1.2)) : t * 0.10, x = s.x + s.vx * go + wind, y = s.y + s.vy * go - wind, z = Math.max(0.03, s.z + s.vz * go + t * (s.vz < -0.2 ? 0 : 0.10)), sx = (x - y) * HW, sy = (x + y) * HH;
      if (sx < v.left - 40 || sx > v.right + 40 || sy < v.top - 40 || sy > v.bottom + 90 || !game.visibleAt(x, y)) continue;
      out.push({ sx, sy: sy + 5 + (s.front || 0) /* before the next piece of the wall too */, paint: (ctx) => { const u = t / s.life, V = s.k % 3, C = this.cells[(s.soft ? 'billow' : 'smoke') + V], n = C.length, i = Math.min(n - 1, Math.floor((s.soft ? 0.24 + 0.76 * u ** 0.9 : u ** 0.8) * n)), c = C[i], k = s.size * (s.soft ? 0.5 + 0.5 * Math.min(1, t / 0.55) ** 0.7 : 1) / (s.soft ? this.cells.billowPixel : this.cells.smokePixel || 2), h = k * (s.flat || 1), q = s.k > 2 ? -1 : 1, py = sy - z * UP; ctx.globalAlpha = s.alpha * Math.min(1, t / 0.04) * Math.min(1, (1 - u) * 1.8) * (s.soft && t > s.hold ? Math.exp((s.hold - t) / s.fade) : 1); const img = s.soft ? this.loose : this.tone(s.tone);
        if (q > 0) ctx.drawImage(img, c[0], c[1], c[2], c[3], sx - c[4] * k, py - c[5] * h, c[2] * k, c[3] * h); else { ctx.save(); ctx.translate(sx, py); ctx.scale(-1, 1); ctx.drawImage(img, c[0], c[1], c[2], c[3], -c[4] * k, -c[5] * h, c[2] * k, c[3] * h); ctx.restore(); } ctx.globalAlpha = 1; } });
    }
    for (const r of this.rocks) if (!r.rest) { const sx = (r.x - r.y) * HW, sy = (r.x + r.y) * HH; if (sx < v.left || sx > v.right || sy < v.top - 60 || sy > v.bottom + 60 || !game.visibleAt(r.x, r.y)) continue; out.push({ sx, sy, paint: (ctx) => this.R.blit(ctx, this.cell('fly_' + r.kind, (r.k % 2) * 6 + ((Math.floor(r.r) % 6) + 6) % 6), sx, sy - r.z * UP) }); }
  }
  // The air glows round the fire: over the smoke, for a moment.
  glow(ctx, game) {
    if (!this.cells || !this.lights.length) return; ctx.globalCompositeOperation = 'lighter';
    for (const l of this.lights) { const k = this.power(l); if (k < DIM || !game.visibleAt(l.x, l.y)) continue; const x = (l.x - l.y) * HW, y = (l.x + l.y) * HH - l.z * UP, r = 78 * l.size; ctx.globalAlpha = k * 0.55; ctx.drawImage(this.round, x - r, y - r, r * 2, r * 2); }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  }
}
