// The great moments of an army: the charge of the war elephant (docs/next-work-13.md). Each has a wind-up, a blow and a coming to rest, and leaves its mark on the men, in the light and on the ground.
// Only looks live here: nothing in this file changes the game, its saves, a way, a speed or the luck of a fight, and nothing draws from the game's own random numbers.
//   stir()    chooses the picture: `lift` and `rush` for the last steps before the enemy, and the first blow out of them. Called by unitFrame() in js/sprites.js. The rest after the blow (`wind`) js/sprites.js shows by itself.
//   Charge    prints, pressed grass and dust, and the push on men close by; made by js/bits.js, whose update() and ground() it goes with.
// Pictures: assets/sprites/charge.png, charge.json (tools/blender/charge_marks.py).
import { TILE_W, TILE_H } from './data.js';
import { T_DIRT, T_WATER } from './map.js';
import { freshJson, freshImage, later, owe } from './fresh.js';

const HW = TILE_W / 2, HH = TILE_H / 2, BASE = 'assets/sprites/', TWO = Math.PI * 2, rand = (a, b) => a + Math.random() * (b - a);
const NEAR = 2.9; // tiles before the enemy at which an elephant raises its head
const LAND = 0.32; // a blow lands so long after it has begun (rule of the game)
const MOST = 260, STAY = 60, PALE = 18, SOON = 1.5; // marks on the ground at one time; how long one stays, over how long it goes, and how fast the oldest go when there are too many
const CLOUDS = 28; // of the great dust at one time
const PUSH = 0.55, FAR = 1.9; // how long men sway back from a blow, and how far from it

// ---------------------------------------------------------------- which picture
const moods = new WeakMap(); // unit -> { near: so close that it charges, up: 0 walking, 1 half way, 2 head and trunk raised, out: its next blow comes out of the charge }
// m: the unit's sheet. name, start, f: the picture that would be shown. Returns the one to show, counted from `start` too.
export function stir(u, m, name, start, f) {
  if (!m.anims.rush) return f; const s = moods.get(u); if (!s) return f;
  if (name === 'walk') { // the head goes up, or down again, at the first or the fifth step only, by way of one picture between: so nothing jumps
    const half = f % 4 === 0;
    if (s.near && s.up === 0 && half) { s.up = 1; s.at = f; } else if (!s.near && s.up === 2 && half) { s.up = 3; s.at = f; }
    if ((s.up === 1 || s.up === 3) && s.at !== f) s.up = s.up === 1 ? 2 : 0;
    return s.up === 2 ? m.anims.rush[0] - start + f : s.up ? m.anims.lift[0] - start + f / 4 : f;
  }
  if (name.startsWith('attack')) { if (s.up) { s.up = 0; s.out = u.blow; } return s.out === u.blow ? Math.max(f, name === 'attack2' ? 2 : 1) : f; } // straight into the blow, or from the raised trunk into the rearing: no quiet picture between
  s.up = 0; return f;
}

// ---------------------------------------------------------------- what it leaves
export class Charge {
  constructor(bits) {
    this.bits = bits; this.marks = []; this.pushes = []; this.clouds = []; this.seen = new WeakMap(); this.cells = null; this.shadeOf = new Map();
    owe(Promise.all([later(4, (more) => freshJson(BASE + 'charge.json', more)), later(4, (more) => freshImage(BASE + 'charge.png', more))]).then(([c, i]) => { this.img = i; this.cells = c; }).catch(() => {})); // the game plays on without them
    const { update, ground, clear, track, cell } = bits;
    bits.cell = (name, n) => { const c = this.cells && this.cells[name]; if (!c) return cell.call(bits, name, n); const [sx, sy, sw, sh, ax, ay] = c[n]; return { img: this.img, sx, sy, sw, sh, ax, ay, pixel: 2 }; };
    bits.clear = () => { clear.call(bits); this.marks = []; this.pushes = []; this.clouds = []; this.seen = new WeakMap(); };
    bits.update = (game, list, alpha, dt, view) => { // the clouds go with the flashes of bits.js, but have a number of their own, so that none takes the place of a spark
      if (this.clouds.length) bits.flashes = bits.flashes.concat(this.clouds); update.call(bits, game, list, alpha, dt, view); if (this.clouds.length) { this.clouds = bits.flashes.filter((f) => f.cloud); bits.flashes = bits.flashes.filter((f) => !f.cloud); }
      if (bits.cells) this.update(game, list, dt); };
    bits.ground = (ctx, game) => { this.draw(ctx, game); ground.call(bits, ctx, game); };
    bits.track = (name, ...a) => { if (name !== 'pad' || !this.cells) track.call(bits, name, ...a); }; // the elephant's prints are made here
  }
  update(game, list, dt) {
    if (this.game !== game) { this.game = game; this.marks = []; this.pushes = []; this.clouds = []; this.seen = new WeakMap(); }
    for (const e of list) if (e.kind === 'unit' && !e.dead && e.def.cls === 'elephant' && !e.swim) this.elephant(game, e);
    const over = this.marks.length - MOST; let n = 0;
    for (let k = 0; k < this.marks.length; k++) { const o = this.marks[k]; o.t += dt; if (k < over && o.t < STAY - SOON) o.t = STAY - SOON, o.fast = true; if (o.t < STAY) this.marks[n++] = o; } // too many: the oldest go, but not from one moment to the next
    this.marks.length = n;
    const slow = Math.exp(-1.9 * dt); for (const f of this.clouds) { f.x += f.vx * dt; f.y += f.vy * dt; f.z += f.vz * dt; f.vx *= slow; f.vy *= slow; } // the clouds roll on and come to rest
    if (this.pushes.length) this.shove(list, dt);
  }
  ground(game, x, y) { const m = game.map, i = Math.floor(x), j = Math.floor(y); return m.inside(i, j) ? m.floor(m.idx(i, j)) : -1; }
  mark(name, x, y, n, size = 1) {
    const g = this.ground(this.game, x, y); if (g < 0 || g >= T_WATER || !this.cells) return false; const c = this.cells[name + (g === T_DIRT ? '_d' : '_g')]; if (!c) return false;
    if (this.marks.length < MOST * 1.15) this.marks.push({ c: c[n % c.length], x, y, t: 0, size }); return true;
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
        const k = w * (1 - d / FAR) * 0.34 * (e.owner === p.owner ? 0.4 : 1) * (e.def.cls === 'cav' ? 0.5 : 1); ux += dx / d * k; uy += dy / d * k;
      }
      const l = Math.hypot(ux, uy); if (l < 0.002) continue; const k = Math.min(1, 0.3 / l); e.sx += (ux - uy) * HW * k; e.sy += (ux + uy) * HH * k;
    }
  }
  draw(ctx, game) {
    if (!this.cells || !this.marks.length || this.bits.R.cam.zoom < 0.4) return; const v = this.bits.view();
    for (const o of this.marks) {
      const X = (o.x - o.y) * HW, Y = (o.x + o.y) * HH; if (X < v.left || X > v.right || Y < v.top || Y > v.bottom || !game.visibleAt(o.x, o.y)) continue;
      const left = STAY - o.t; ctx.globalAlpha = Math.min(1, o.t * 14 + 0.3) * Math.min(1, left / (o.fast ? SOON : PALE)); const [sx, sy, sw, sh, ax, ay] = o.c; this.bits.R.blit(ctx, { img: this.img, sx, sy, sw, sh, ax, ay, pixel: 2 }, X, Y);
    }
    ctx.globalAlpha = 1;
  }
}
