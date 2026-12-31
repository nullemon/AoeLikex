// The great moments of an army: the war elephant, the charge of the horse and the great machines (docs/next-work-13.md). Each has a wind-up, a blow and a coming to rest, and leaves its mark on the men, in the light and on the ground.
// Only looks live here: nothing in this file changes the game, its saves, a way, a speed or the luck of a fight, and nothing draws from the game's own random numbers.
//   stir()    chooses the picture: `lift` and `rush` for the last steps before the enemy, and the first blow out of them. Called by unitFrame() in js/sprites.js. The rest after the blow (`wind`) js/sprites.js shows by itself.
//             It also lets a man on foot who is struck while he comes to rest give way.
//   Charge    prints, pressed grass and dust, and the push on men close by; made by js/bits.js, whose update() and ground() it goes with.
// Pictures: assets/sprites/charge.png, charge.json (tools/blender/charge_marks.py).
import { TILE_W, TILE_H, UNITS } from './data.js';
import { T_DIRT, T_WATER } from './map.js';
import { freshJson, freshImage, later, owe } from './fresh.js';

const HW = TILE_W / 2, HH = TILE_H / 2, BASE = 'assets/sprites/', TWO = Math.PI * 2, rand = (a, b) => a + Math.random() * (b - a);
const NEAR = 2.9, SPUR = 5.6, RUN = 1.5; // tiles before the enemy at which an elephant raises its head, and at which horses gather; so far they must have run before
const ROOM = 120; // js/bits.js lets 200 bits fly at one time: running horses leave the rest of it to the blows
const HOOVES = 110; // of the marks below, at most so many are common hoof prints
const LAND = 0.32; // a blow lands so long after it has begun (rule of the game)
const MOST = 260, STAY = 60, PALE = 18, SOON = 1.5; // marks on the ground at one time; how long one stays, over how long it goes, and how fast the oldest go when there are too many
const CLOUDS = 28; // of the great dust at one time
const PUSH = 0.55, FAR = 1.9; // how long men sway back from a blow, and how far from it

// ---------------------------------------------------------------- which picture
const moods = new WeakMap(); // unit -> { near: so close that it charges, up: 0 walking, 1 half way, 2 head and trunk raised, out: its next blow comes out of the charge }
// m: the unit's sheet. name, start, f: the picture that would be shown. Returns the one to show, counted from `start` too.
export const charging = (u) => { const s = moods.get(u); return !!s && s.up > 0; }; // it goes with `lift` and `rush`, whose steps are not as long as those of its slow walk
let clock = 0; // the time of the game, as update() below has seen it last
export function stir(u, m, name, start, f) {
  if (!m.anims.rush) { if (name !== 'wind' || !m.anims.hurt || !u.lastHit || clock - u.lastHit >= 0.35) return f; const [h, n] = m.anims.hurt; return h - start + Math.min(n - 1, Math.floor((clock - u.lastHit) / 0.35 * n)); }
  const s = moods.get(u); if (!s) return f;
  if (m.anims.lift[1] === 4) return rider(u, m, name, start, f, s);
  if (name === 'walk') { // the head goes up, or down again, at the first or the fifth step only, by way of one picture between: so nothing jumps
    const half = f % 4 === 0;
    if (s.near && s.up === 0 && half) { s.up = 1; s.at = f; } else if (!s.near && s.up === 2 && half) { s.up = 3; s.at = f; }
    if ((s.up === 1 || s.up === 3) && s.at !== f) s.up = s.up === 1 ? 2 : 0;
    return s.up === 2 ? m.anims.rush[0] - start + f : s.up ? m.anims.lift[0] - start + f / 4 : f;
  }
  if (name.startsWith('attack')) { if (s.up) { s.up = 0; s.out = u.blow; } return s.out === u.blow ? Math.max(f, name === 'attack2' ? 2 : 1) : f; } // straight into the blow, or from the raised trunk into the rearing: no quiet picture between
  s.up = 0; return f;
}

// The horse: at the beginning of a stride it gathers, for half a stride, while the lance comes down; then flat out. After the blow of the charge, and only after that one, it tosses its head and the rider lifts his arm.
function rider(u, m, name, start, f, s) {
  if (name === 'walk') {
    if (s.near && !s.up && f === 0) s.up = 1; else if (s.up === 1 && f > 3) s.up = 2; else if (!s.near && s.up === 2 && f === 0) s.up = 0;
    return s.up === 2 ? m.anims.rush[0] - start + f : s.up ? m.anims.lift[0] - start + f : f;
  }
  if (name.startsWith('attack')) { if (s.up) { s.up = 0; s.out = u.blow; } return s.out === u.blow && f === 0 ? 1 : f; }
  if (name === 'wind' && s.out !== u.blow) { const [g, n] = m.anims.guard; return g - start + Math.floor((u.animT + u.id * 1.7) / 1.3 * n) % n; }
  if (name !== 'wind') s.up = 0; return f;
}

// The great machines: how far a wheel stands from the middle, in tiles. Their ruts, the dent of their stones and what their blows do to the ground are made here.
const WHEELS = { ram: 0.68, rathamusala: 0.92, mahashila: 0.79, thrower: 0.74, stonethrower: 0.74, siegegun: 0.58 };

// Sword, spear and bow (docs/next-work-14.md): these blows happen a hundred times at once, so all of it is small.
//   steel: how far before the man the blade is when it lands (tiles), and how high
const STEEL = { swordsman: [0.56, 0.76], axeman: [0.70, 0.57], guardsman: [0.6, 0.72], mavala: [0.6, 0.76], khandait: [0.6, 0.76], spearman: [0.86, 0.72], cholaguard: [0.95, 0.70] };
const GLINT = 11; // one blow in so many catches the sun
const SWAY = 0.3, GIVE = 0.085, SWAYS = 60; // how long one who is struck gives way, how far (tiles), and how many at a time
const WORN = 48, TROD = 4; // so many places at one time where a line has stood long, and the blows it takes for the first of the grass to go

// ---------------------------------------------------------------- what it leaves
export class Charge {
  constructor(bits) {
    this.bits = bits; this.marks = []; this.pushes = []; this.falls = []; this.clouds = []; this.seen = new WeakMap(); this.cells = null; this.shadeOf = new Map(); this.sways = []; this.trod = new Map();
    owe(Promise.all([later(4, (more) => freshJson(BASE + 'charge.json', more)), later(4, (more) => freshImage(BASE + 'charge.png', more))]).then(([c, i]) => { this.img = i; this.cells = c; }).catch(() => {})); // the game plays on without them
    const { update, ground, clear, track, cell } = bits;
    bits.cell = (name, n) => { const c = this.cells && this.cells[name]; if (!c) return cell.call(bits, name, n); const [sx, sy, sw, sh, ax, ay] = c[n]; return { img: this.img, sx, sy, sw, sh, ax, ay, pixel: 2 }; };
    bits.clear = () => { clear.call(bits); this.marks = []; this.pushes = []; this.falls = []; this.clouds = []; this.seen = new WeakMap(); this.sways = []; this.trod = new Map(); };
    bits.update = (game, list, alpha, dt, view) => { // the clouds go with the flashes of bits.js, but have a number of their own, so that none takes the place of a spark
      if (this.clouds.length) bits.flashes = bits.flashes.concat(this.clouds); update.call(bits, game, list, alpha, dt, view); if (this.clouds.length) { this.clouds = bits.flashes.filter((f) => f.cloud); bits.flashes = bits.flashes.filter((f) => !f.cloud); }
      if (bits.cells) this.update(game, list, dt); };
    bits.ground = (ctx, game) => { this.draw(ctx, game); ground.call(bits, ctx, game); };
    const { land } = bits; bits.land = (g, p, f) => { // a stone that comes down in a field: its own dent instead of the crack of a ball, and nobody trembles
      const s = bits.shakes.length, t = bits.tracks.length; land.call(bits, g, p, f); if (!p.def.lob || p.roll || (f.b && !f.b.dead)) return; bits.shakes.length = Math.min(s, bits.shakes.length); if (this.cells && this.cells.crater_g) { bits.tracks.length = Math.min(t, bits.tracks.length); this.falls.push([p.tx, p.ty, f.a]); } };
    const { bleed } = bits; bits.bleed = (ev) => { const n = bleed.call(bits, ev); this.struck(ev); return n; };
    bits.track = (name, ...a) => { if ((name !== 'pad' && name !== 'hoof') || !this.cells) track.call(bits, name, ...a); }; // the prints of elephants and horses are made here
  }
  update(game, list, dt) {
    if (this.game !== game) { this.game = game; this.marks = []; this.pushes = []; this.falls = []; this.clouds = []; this.seen = new WeakMap(); this.sways = []; this.trod = new Map(); }
    for (const e of list) if (e.kind === 'unit' && !e.dead && !e.swim) { if (e.def.cls === 'elephant') this.elephant(game, e); else if (e.def.cls === 'cav') this.horse(game, e); else if (this.wide(e)) this.machine(game, e); else if (e.anim === 'attack' && e.def.cls === 'inf') this.foot(game, e); }
    clock = game.time;
    let n = 0, small = 0, over = this.marks.length - MOST; for (const o of this.marks) if (o.small) small++; small -= HOOVES;
    for (let k = 0; k < this.marks.length; k++) { const o = this.marks[k]; o.t += dt; if (o.worn && o.dim < o.to) o.dim = Math.min(o.to, o.dim + dt * 0.25); if ((over-- > 0 || (o.small && small-- > 0)) && o.t < STAY - SOON) o.t = STAY - SOON, o.fast = true; if (o.t < STAY) this.marks[n++] = o; } // too many: the oldest go, but not from one moment to the next
    this.marks.length = n;
    if (this.falls.length) { for (const f of this.falls.splice(0)) this.impact(...f); } // here, because the stones come down while bits.js goes through its clouds
    const slow = Math.exp(-1.9 * dt); for (const f of this.clouds) { f.x += f.vx * dt; f.y += f.vy * dt; f.z += f.vz * dt; f.vx *= slow; f.vy *= slow; } // the clouds roll on and come to rest
    for (const c of this.bits.chips) if (c.brief && c.rest) { c.brief = false; c.rest = Math.max(c.rest, 1.2); } // a clod lies there for a good second, then it is one with the torn ground
    if (this.pushes.length) this.shove(list, dt);
    if (this.sways.length) this.sway(game, dt);
  }
  ground(game, x, y) { const m = game.map, i = Math.floor(x), j = Math.floor(y); return m.inside(i, j) ? m.floor(m.idx(i, j)) : -1; }
  mark(name, x, y, n, size = 1) {
    const g = this.ground(this.game, x, y); if (g < 0 || g >= T_WATER || !this.cells) return false; const c = this.cells[name + (g === T_DIRT ? '_d' : '_g')]; if (!c) return false;
    if (this.marks.length < MOST * 1.15) this.marks.push({ c: c[n % c.length], x, y, t: 0, size }); return true;
  }
  // A horse: common prints as it goes; in the charge a torn track, earth and turf thrown up behind it, water in the shallows. No dust: the owner does not want it under the feet of what walks.
  horse(game, u) {
    let s = this.seen.get(u); if (!s) this.seen.set(u, s = { x: u.x, y: u.y, d: 0, run: 0, k: u.id });
    const go = Math.hypot(u.x - s.x, u.y - s.y); s.x = u.x; s.y = u.y; let q = moods.get(u); if (!q) moods.set(u, q = { near: false, up: 0 });
    if (u.anim !== 'walk' || go > 1) { q.near = false; if (u.anim === 'idle') s.run = 0; return; }
    s.run += go; const o = u.order, t = o && o.t === 'attack' ? game.byId.get(o.id) : null; q.near = !!t && !t.dead && !u.def.projectile && s.run > RUN && game.dist(u, t) - (u.def.range || 0) < SPUR && game.visibleAt(t.x, t.y);
    s.d += go; const hot = q.near && s.run > RUN + 0.8; if (s.d < (hot ? 0.55 : 1.05) || !this.near(u.x, u.y)) return; s.d = rand(-0.18, 0.12); s.k++;
    const a = u.dir * Math.PI / 4, side = hot ? rand(-0.17, 0.17) : 0, x = u.x - Math.cos(a) * 0.12 - Math.sin(a) * side, y = u.y - Math.sin(a) * 0.12 + Math.cos(a) * side, g = this.ground(game, x, y);
    if (g >= T_WATER) { if (hot) this.splash(x, y, a, 4); return; }
    if (!hot) { if (!this.trodden(x, y) && this.mark('hoof', x, y, u.dir % 4)) this.marks[this.marks.length - 1].small = true; return; }
    const torn = s.k % 3 === 0 || Math.random() < 0.18; if (!this.trodden(x, y)) { if (this.mark(torn ? 'tear' : 'hoof', x, y, u.dir % 4) && !torn) this.marks[this.marks.length - 1].small = true; } if (this.bits.R.tall && this.bits.R.tall.flatten) this.bits.R.tall.flatten(x, y, 0.5, game.time);
    if (torn && this.bits.chips.length < ROOM) this.hurl(g === T_DIRT, 3, x, y, a + Math.PI, 1.7, 0.8);
  }
  // Earth is flung up: n great pieces, sods with their grass or bare lumps, and small crumbs with them.
  hurl(bare, n, x, y, a, speed, wide, high = 1) {
    if (this.cells && this.cells.sod0) for (let k = 0; k < n; k++) this.bits.chip((bare || Math.random() < 0.45 ? 'lump' : 'sod') + Math.floor(Math.random() * 4), x + rand(-0.12, 0.12), y + rand(-0.12, 0.12), 0.06, a + rand(-wide, wide), rand(0.35, 1.1) * speed, rand(1.5, 3.1) * high, { spin: rand(-15, 15), brief: true });
    this.bits.spray(bare ? ['clod', 'pebble', 'clod'] : ['clod', 'turf', 'clod'], Math.ceil(n / 2), x, y, 0.08, a, speed, wide);
  }
  wide(u) { return this.cells && this.cells.rut_g ? WHEELS[u.type] : 0; }
  // A great machine: two ruts as it rolls. The beam and the clubs strike: earth is thrown up under the wheels and before them, men close by give way.
  machine(game, u) {
    let s = this.seen.get(u); if (!s) this.seen.set(u, s = { x: u.x, y: u.y, d: 0.5, done: u.blow });
    const go = Math.hypot(u.x - s.x, u.y - s.y), a = u.dir * Math.PI / 4, cx = Math.cos(a), cy = Math.sin(a), w = WHEELS[u.type]; s.x = u.x; s.y = u.y;
    if (u.anim === 'walk' && go < 1) {
      s.d += go; if (s.d < 0.8 || !this.near(u.x, u.y)) return; s.d = 0;
      for (const e of [1, -1]) { const x = u.x - cx * 0.9 - cy * w * e, y = u.y - cy * 0.9 + cx * w * e; if (!this.trodden(x, y) && this.mark('rut', x, y, u.dir % 4)) this.marks[this.marks.length - 1].small = true; }
      return;
    }
    if (u.anim !== 'attack' || u.def.projectile || s.done === u.blow || u.animT < LAND || u.animT > 0.8) return; s.done = u.blow;
    const mow = u.type === 'rathamusala', x = u.x + cx * (mow ? 2 : 0.6), y = u.y + cy * (mow ? 2 : 0.6), g = this.ground(game, x, y); if (g < 0 || !this.near(x, y)) return;
    if (g >= T_WATER) { this.splash(x, y, a, 6); return; }
    if (mow) { this.pushes.push({ x, y, t: 0, by: u.id, owner: u.owner, k: 0.9 }); if (!this.trodden(x, y)) this.mark('tear', x, y, u.dir % 4); if (this.bits.R.tall && this.bits.R.tall.flatten) this.bits.R.tall.flatten(x, y, 0.9, game.time); this.hurl(g === T_DIRT, 12, x, y, a, 1.7, 1.5, 1.7); const sky = this.bits.R.weather, dry = sky ? Math.max(0, 1 - (sky.wet || 0) * 1.6) : 1; if (dry > 0.1) this.billow(x, y, 4, 0.4, (g === T_DIRT ? 0.75 : 0.5) * dry); }
    else for (const e of [1, -1]) this.hurl(g === T_DIRT, 4, u.x - cx * 1.15 - cy * w * e, u.y - cy * 1.15 + cx * w * e, a + Math.PI, 1.2, 0.7); // the wheels bite as the beam strikes
  }
  // A great stone comes down in the open: a dent, the earth thrown out all round, dust that the sun lights, men who sway away from it.
  impact(x, y, a) {
    const g = this.ground(this.game, x, y); if (g < 0) return; this.pushes.push({ x, y, t: 0, by: -1, owner: -1, k: 1.1 });
    if (g >= T_WATER) { for (let k = 0; k < 6; k++) this.splash(x, y, k / 6 * TWO, 2); return; }
    const bare = g === T_DIRT, again = this.marks.find((m) => m.stone && Math.abs(m.x - x) < 0.45 && Math.abs(m.y - y) < 0.45); if (again) again.t = Math.min(again.t, 1); else if (this.mark('crater', x, y, Math.floor(Math.random() * 3))) this.marks[this.marks.length - 1].stone = true;
    if (this.bits.R.tall && this.bits.R.tall.flatten) this.bits.R.tall.flatten(x, y, 1.2, this.game.time);
    const sky = this.bits.R.weather, dry = sky ? Math.max(0, 1 - (sky.wet || 0) * 1.6) : 1; if (dry > 0.1) {
      this.billow(x, y, 7, 0.3, (bare ? 0.95 : 0.8) * dry);
      for (let k = 0; k < 4; k++) this.bits.puff(x + rand(-0.12, 0.12), y + rand(-0.12, 0.12), (bare ? 0.9 : 0.75) * dry, null, k > 1, { vx: Math.cos(a) * 0.5 + rand(-0.3, 0.3), vy: Math.sin(a) * 0.5 + rand(-0.3, 0.3), vz: 0.5 + k * 0.32, z: 0.1, life: rand(1.1, 1.9) }); // it stands up like a tree for a moment
    }
    this.hurl(bare, 12, x, y, a, 1.9, 1.0, 1.55); this.hurl(bare, 9, x, y, a + Math.PI, 1.1, 1.7, 1.2);
  }
  // A blow with sword or spear lands: now and then the sun runs along the blade; and where a line has fought for a while the ground is trodden. No dust.
  foot(game, u) {
    let s = this.seen.get(u); if (!s) this.seen.set(u, s = {}); if (s.done === u.blow || u.animT < LAND - 0.02 || u.animT > 0.7) return; s.done = u.blow; if (!this.near(u.x, u.y) || !this.cells || !this.cells.worn_g) return;
    const a = u.dir * Math.PI / 4, cx = Math.cos(a), cy = Math.sin(a), t = (STEEL[u.type] || STEEL[u.def.art || u.type]), R = this.bits.R;
    if (t && !u.def.hero && Math.random() * GLINT < 1 && !(R.weather && R.weather.wet > 0.2)) this.bits.flash('glint', (u.dir % 4) * 3, 3, u.x + cx * t[0], u.y + cy * t[0], t[1], 0.14);
    const x = u.x + cx * 0.3, y = u.y + cy * 0.3, i = Math.floor(x / 0.7), j = Math.floor(y / 0.7), key = i * 4096 + j; let q = this.trod.get(key);
    if (q && game.time - q.at > 40 && !q.m) q.n = 0; if (!q) { if (this.trod.size > 600) this.trod.clear(); this.trod.set(key, q = { n: 0 }); } q.n++; q.at = game.time;
    if (q.m) { q.m.t = Math.min(q.m.t, 2); if (q.m.dim < 1) q.m.to = Math.min(1, q.m.to + 0.07); if (!this.marks.includes(q.m)) { q.m = null; q.n = 0; } return; } // they fight on in the same place: it stays fresh and wears deeper
    if (q.n < TROD || this.marks.reduce((k, m) => k + (m.worn ? 1 : 0), 0) >= WORN) return; const g = this.ground(game, x, y); if (g < 0 || g >= T_WATER) return;
    const before = this.marks.length;
    if (this.mark('worn', (i + 0.5) * 0.7 + rand(-0.12, 0.12), (j + 0.5) * 0.7 + rand(-0.12, 0.12), (i * 7 + j * 3) & 3)) { if (this.marks.length === before) return; const m = this.marks[before]; m.worn = true; m.dim = 0; m.to = 0.4; q.m = m; if (R.tall && R.tall.flatten) R.tall.flatten(m.x, m.y, 0.45, game.time); }
  }
  // He who is struck by hand or arrow gives way for a moment, away from the blow, and is back.
  struck(ev) {
    if (ev.splash || ev.dead || ev.sx === undefined || this.sways.length >= SWAYS || !this.near(ev.x, ev.y) || !this.game) return; const by = UNITS[ev.by]; if (by && !['inf', 'archer', 'cav'].includes(by.cls)) return; // the great ones push by themselves
    const dx = ev.x - ev.sx, dy = ev.y - ev.sy, d = Math.hypot(dx, dy); if (d < 0.01) return; let who = null, best = 0.2;
    this.game.forUnitsNear(ev.x, ev.y, 0.3, (v) => { const e = Math.hypot(v.x - ev.x, v.y - ev.y); if (!v.dead && e < best && ['inf', 'archer'].includes(v.def.cls)) { best = e; who = v; } }); // on foot only: no animal is moved
    if (who && !this.sways.some((s) => s.u === who)) this.sways.push({ u: who, x: dx / d, y: dy / d, t: 0, k: ev.shot ? 0.7 : 1 });
  }
  sway(game, dt) {
    let n = 0; for (const s of this.sways) {
      s.t += dt; if (s.t >= SWAY || s.u.dead || s.u.path) continue; this.sways[n++] = s; const q = s.t / SWAY, w = GIVE * s.k * (q < 0.25 ? Math.sin(q / 0.25 * Math.PI / 2) : (1 + Math.cos((q - 0.25) / 0.75 * Math.PI)) / 2); s.u.sx += (s.x - s.y) * w * HW; s.u.sy += (s.x + s.y) * w * HH;
    } this.sways.length = n;
  }
  splash(x, y, a, n) { for (let k = 0; k < n; k++) { const w = a + rand(-1.3, 1.3), v = rand(0.5, 1.3); this.bits.puff(x + rand(-0.2, 0.2), y + rand(-0.2, 0.2), 0.9, 'water', k % 2 === 0, { vx: Math.cos(w) * v, vy: Math.sin(w) * v, vz: rand(0.2, 0.7) }); } }
  // The horse bursts in: a: which way it came. Earth flies on past the man it strikes, the ground is torn where it threw its weight, men close by give way.
  burst(u, a) {
    const b = this.bits, cx = Math.cos(a), cy = Math.sin(a), x = u.x + cx * 0.25, y = u.y + cy * 0.25, g = this.ground(this.game, x, y); this.pushes.push({ x, y, t: 0, by: u.id, owner: u.owner, k: 0.75 });
    if (g >= T_WATER) { this.splash(x, y, a, 8); return; }
    if (!this.trodden(x, y)) this.mark('tear', x, y, u.dir % 4); this.hurl(g === T_DIRT, 8, x, y, a, 1.8, 1.5);
  }
  // The four feet of the walk, the raised head, and the moment its blow lands.
  elephant(game, u) {
    let s = this.seen.get(u); if (!s) { this.seen.set(u, s = { x: u.x, y: u.y, d: 0, side: 1, blow: u.blow || 0, t: 0 }); if (u.anim === 'attack' && u.animT > LAND) s.done = u.blow; }
    const go = Math.hypot(u.x - s.x, u.y - s.y); s.x = u.x; s.y = u.y; let q = moods.get(u); if (!q) moods.set(u, q = { near: false, up: 0 });
    const o = u.order, t = o && o.t === 'attack' ? game.byId.get(o.id) : null; q.near = !!t && !t.dead && u.anim === 'walk' && game.dist(u, t) - (u.def.range || 0) < NEAR - (q.near ? 0 : 0.3) && game.visibleAt(t.x, t.y);
    const a = u.dir * Math.PI / 4, cx = Math.cos(a), cy = Math.sin(a);
    if (u.anim === 'walk' && go < 1) { // a print for each forefoot, and the hind foot steps into it
      s.d += go; if (s.d > 0.55) { s.d = 0; s.side = -s.side; const x = u.x + cx * 0.05 - cy * s.side * 0.17, y = u.y + cy * 0.05 + cx * s.side * 0.17; if (!this.trodden(x, y)) this.mark('pad', x, y, Math.floor(Math.random() * 4)); }
    }
    if (u.anim === 'attack' && !u.def.projectile && s.done !== u.blow && u.animT >= LAND && u.animT < 0.8) { s.done = u.blow; this.blow(game, u, cx, cy); }
  }
  trodden(x, y) { for (let k = this.marks.length - 1, n = 0; k >= 0 && n < 200; k--, n++) { const m = this.marks[k]; if (!m.fast && Math.abs(m.x - x) < 0.24 && Math.abs(m.y - y) < 0.24 && m.t < 40) return true; } return false; }
  // All its weight comes down: two deep hollows, the grass laid flat round them, dust that the sun lights as it rolls outwards, clods that fly, and men who give way.
  blow(game, u, cx, cy) {
    const b = this.bits, x = u.x + cx * 0.5, y = u.y + cy * 0.5, g = this.ground(game, x, y); if (g < 0) return;
    this.pushes.push({ x, y, t: 0, by: u.id, owner: u.owner });
    if (g >= T_WATER) { for (let k = 0; k < 7; k++) { const a = k / 7 * TWO; b.puff(x + Math.cos(a) * 0.35, y + Math.sin(a) * 0.35, 0.85, 'water', k % 3 === 0, { vx: Math.cos(a) * 0.8, vy: Math.sin(a) * 0.8 }); } return; }
    const again = this.marks.find((m) => m.big && Math.abs(m.x - x) < 0.5 && Math.abs(m.y - y) < 0.5); // it strikes from the same place: the hollow stays fresh, it is not drawn twice
    if (again) again.t = Math.min(again.t, 1); else if (this.mark('blow', x, y, u.dir % 4)) this.marks[this.marks.length - 1].big = true;
    if (b.R.tall && b.R.tall.flatten) b.R.tall.flatten(x, y, 1.15, game.time);
    const sky = b.R.weather, dry = sky ? Math.max(0, 1 - (sky.wet || 0) * 1.6) : 1, bare = g === T_DIRT;
    if (dry > 0.1) {
      b.flash('stamp', 0, 7, x, y, 0, 0.75, { alpha: (bare ? 0.95 : 0.8) * dry, low: true });
      this.billow(x, y, 7, 0.5, (bare ? 0.92 : 0.66) * dry);
      for (let k = 0; k < 3; k++) { const a = k / 3 * TWO + rand(-0.4, 0.4), v = rand(1.2, 2.2); b.puff(x + Math.cos(a) * 0.4, y + Math.sin(a) * 0.4, (bare ? 0.85 : 0.6) * dry, null, true, { vx: Math.cos(a) * v, vy: Math.sin(a) * v, vz: rand(0.05, 0.2), z: 0, life: rand(1.0, 1.7) }); }
    }
    b.spray(bare ? ['clod', 'pebble', 'clod'] : ['clod', 'turf', 'turf', 'clod'], 12, x, y, 0.06, u.dir * Math.PI / 4, 1.5, 1.5);
  }
  // Dust that rolls outwards from a place and hangs in the sun: n clouds, `far` tiles from the middle. way: only to one side (a direction on the map).
  billow(x, y, n, far, alpha, way, speed = 1) {
    if (!this.cells || !this.cells.billow || !this.near(x, y)) return;
    for (let k = 0; k < n && this.clouds.length < CLOUDS; k++) { const a = way === undefined ? (k + rand(0.2, 0.8)) / n * TWO : way + rand(-0.7, 0.7), v = rand(0.6, 1.5) * speed, c = Math.cos(a), s = Math.sin(a); this.clouds.push({ cloud: true, name: 'billow', n: 8 * Math.floor(Math.random() * 3), count: 8, x: x + c * far, y: y + s * far, z: 0, t: 0, life: rand(1.6, 2.7), alpha: alpha * rand(0.8, 1), vx: c * v, vy: s * v, vz: rand(0.06, 0.22), low: k % 2 === 0 }); }
  }
  near(x, y) { const v = this.bits.view(), X = (x - y) * HW, Y = (x + y) * HH; return X > v.left && X < v.right && Y > v.top && Y < v.bottom; } // in the picture
  // Men close by sway away from it and come back; only the picture. No animal of the villages is a unit, and nobody with a cart or a gun (whose oxen would be moved) is touched.
  shove(list, dt) {
    for (const p of this.pushes) p.t += dt; this.pushes = this.pushes.filter((p) => p.t < PUSH);
    for (const e of list) {
      if (e.kind !== 'unit' || e.dead || e.def.boat || !['inf', 'archer', 'villager', 'cav'].includes(e.def.cls)) continue; let ux = 0, uy = 0;
      for (const p of this.pushes) {
        const dx = e.x - p.x, dy = e.y - p.y, d = Math.hypot(dx, dy); if (d > FAR || d < 0.01) continue; const u = p.t / PUSH, w = u < 0.22 ? Math.sin(u / 0.22 * Math.PI / 2) : (1 + Math.cos((u - 0.22) / 0.78 * Math.PI)) / 2;
        if (e.id === p.by) continue; const k = w * (p.k || 1) * (1 - d / FAR) * 0.34 * (e.owner === p.owner ? 0.4 : 1) * (e.def.cls === 'cav' ? 0.5 : 1); ux += dx / d * k; uy += dy / d * k;
      }
      const l = Math.hypot(ux, uy); if (l < 0.002) continue; const k = Math.min(1, 0.3 / l); e.sx += (ux - uy) * HW * k; e.sy += (ux + uy) * HH * k;
    }
  }
  draw(ctx, game) {
    if (!this.cells || !this.marks.length || this.bits.R.cam.zoom < 0.4) return; const v = this.bits.view();
    for (const o of this.marks) {
      const X = (o.x - o.y) * HW, Y = (o.x + o.y) * HH; if (X < v.left || X > v.right || Y < v.top || Y > v.bottom || !game.visibleAt(o.x, o.y)) continue;
      const left = STAY - o.t; ctx.globalAlpha = Math.min(1, o.t * 14 + 0.3) * Math.min(1, left / (o.fast ? SOON : PALE)) * (o.worn ? o.dim : 1); const [sx, sy, sw, sh, ax, ay] = o.c; this.bits.R.blit(ctx, { img: this.img, sx, sy, sw, sh, ax, ay, pixel: 2 }, X, Y);
    }
    ctx.globalAlpha = 1;
  }
}
