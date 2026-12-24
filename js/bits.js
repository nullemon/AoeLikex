// The small moving things: arrows, chips, sparks, hoof dust, blood, rally flag, order marks, selection rings, health bars and carried loads.
// Pictures come from tools/blender/bits.py and, for the marks on the field, tools/blender/field.py. Only looks live here: nothing in this file changes the game.
import { TILE_W, TILE_H, BUILDINGS } from './data.js';
import { T_DIRT, T_WATER } from './map.js';

const HW = TILE_W / 2, HH = TILE_H / 2, UP = 39.2, STEP = 1 / 30, BASE = 'assets/sprites/';
const MAX = { chips: 200, puffs: 90, splats: 130, stuck: 70, flashes: 40 }; // so that big battles stay smooth
const NH = 32, PITCH = [-60, -35, -12, 12, 35, 60], RINGS = [0.28, 0.34, 0.42, 0.55];
const WORK = { chop: 0.63, mine: 0.63, build: 0.68, forage: 0.4, hoe: 0.63 }; // moment of the 1.1 s work loop at which the tool lands
const WALLS = { house: ['straw', 'brick', 'wood'], storehouse: ['straw', 'wood', 'bark'], tower: ['stone', 'stone', 'wood'], town: ['wood', 'stone', 'straw'], farm: ['clod', 'straw'], wall: ['wood', 'clod', 'brick'], gate_x: ['wood', 'wood', 'brick'], gate_y: ['wood', 'wood', 'brick'] };
const TWO = Math.PI * 2, rand = (a, b) => a + Math.random() * (b - a), pickOne = (a) => a[Math.floor(Math.random() * a.length)];
const hex = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };

export class Bits {
  constructor(renderer, sprites) {
    this.R = renderer; this.sprites = sprites; this.cells = null; this.made = new Map(); this.masks = {};
    this.clear();
    const img = new Image();
    const marks = new Image(), load = (i, src) => new Promise((ok, no) => { i.onload = ok; i.onerror = no; i.src = src; });
    Promise.all([fetch(BASE + 'bits.json').then((r) => r.json()), fetch('assets/ui/field.json').then((r) => r.json()), load(img, BASE + 'bits.png'), load(marks, 'assets/ui/field.png')])
      .then(([cells, field]) => { this.img = img; this.marks = marks; this.field = field; this.cells = { ...cells, ...field }; }).catch(() => { /* the game plays on without them */ });
  }
  clear() { this.chips = []; this.puffs = []; this.splats = []; this.stuck = []; this.flashes = []; this.stand = []; this.fly = new Map(); this.seen = new WeakMap(); }

  // ---------------------------------------------------------------- pictures
  // A picture of the interface that is also drawn on the field; null until it has arrived.
  art(name) {
    const all = this.arts || (this.arts = {}); let i = all[name];
    if (!i) { i = all[name] = new Image(); i.src = 'assets/ui/' + name + (name.includes('.') ? '' : '.png'); }
    return i.complete && i.width ? i : null;
  }
  cell(name, n) { const [sx, sy, sw, sh, ax, ay] = this.cells[name][n]; return { img: this.field[name] ? this.marks : this.img, sx, sy, sw, sh, ax, ay, pixel: 2 }; }
  // A copy of a picture in another colour: [r, g, b] multiplies, 'team' and 'foe' use a player's colour, 'shadow' is a flat dark shape.
  dyed(name, n, how) {
    const key = name + n + how; let f = this.made.get(key);
    if (f) return f;
    f = this.cell(name, n);
    const c = document.createElement('canvas'), x = c.getContext('2d');
    c.width = f.sw; c.height = f.sh; x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh);
    if (how === 'team' || how === 'foe') this.sprites.recolour(x, f.sw, f.sh, how === 'foe' ? 1 : 0);
    else if (how === 'shadow') { x.globalCompositeOperation = 'source-in'; x.fillStyle = '#0c100a'; x.fillRect(0, 0, f.sw, f.sh); }
    else {
      const id = x.getImageData(0, 0, f.sw, f.sh), d = id.data;
      for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 120 || name === 'puff') for (let k = 0; k < 3; k++) d[i + k] = Math.min(255, d[i + k] * how[k]);
      x.putImageData(id, 0, 0);
    }
    f = { ...f, img: c, sx: 0, sy: 0 }; this.made.set(key, f);
    return f;
  }
  metal(name, n, color) { return this.dyed(name, n, hex(color).map((v) => +(v / (this.field[name] ? 215 : 150)).toFixed(3))); }

  // ---------------------------------------------------------------- where things are
  // Is the building's picture solid at this offset (map pixels) from its centre?
  solid(e, dx, dy) {
    const f = this.sprites.building(e.type, e.owner, e.look ?? e.id, e.style), key = f.file + f.sx + ',' + f.sy; let m = this.masks[key];
    if (!m) {
      const c = document.createElement('canvas'), w = c.width = Math.ceil(f.sw / 4), h = c.height = Math.ceil(f.sh / 4), x = c.getContext('2d', { willReadFrequently: true });
      x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, w, h); m = this.masks[key] = { w, h, d: x.getImageData(0, 0, w, h).data };
    }
    const i = Math.round((dx * f.pixel + f.ax) / 4), j = Math.round((dy * f.pixel + f.ay) / 4);
    return i >= 0 && j >= 0 && i < m.w && j < m.h && m.d[(j * m.w + i) * 4 + 3] > 200;
  }
  // Spot on a building that is hit from (sx, sy): the near wall if the camera sees it, otherwise the roof. low: hand weapons.
  spot(e, sx, sy, low) {
    const h = e.size / 2, tall = this.sprites.tallness(e) / UP; let ux = sx - e.x, uy = sy - e.y, x, y, z;
    const d = Math.max(Math.abs(ux), Math.abs(uy), 0.01); ux /= d; uy /= d;
    if (Math.max(ux, uy) > 0.35 || low) { // the wall that faces the shooter
      const c = (v) => Math.max(-0.4, Math.min(0.4, v * 0.5)) * h + rand(-0.3, 0.3) * h, onX = low ? Math.abs(ux) > Math.abs(uy) : ux > uy;
      x = onX ? Math.sign(ux) * h * 0.7 : c(ux); y = onX ? c(uy) : Math.sign(uy) * h * 0.7;
      z = low ? rand(0.2, 0.7) : rand(0.35, Math.min(1.5, tall * 0.5)); }
    else { x = rand(-0.4, 0.4) * h; y = rand(-0.4, 0.4) * h; z = tall * rand(0.4, 0.6); }
    let dx = (x - y) * HW, dy = (x + y) * HH - z * UP;
    for (let k = 0; k < 8 && !this.solid(e, dx, dy); k++) { dx *= 0.86; dy += (-tall * UP * 0.3 - dy) * 0.16; }
    const s = x + y, q = dx / HW;
    return { x: e.x + (s + q) / 2, y: e.y + (s - q) / 2, z: (s * HH - dy) / UP, dx, dy };
  }

  // ---------------------------------------------------------------- things that start
  chip(kind, x, y, z, a, speed, up, more) {
    if (this.chips.length >= MAX.chips || this.R.cam.zoom < 0.5) return;
    this.chips.push({ kind, x, y, z, vx: Math.cos(a) * speed, vy: Math.sin(a) * speed, vz: up, r: Math.random() * 8, spin: rand(-22, 22), t: 0, rest: 0, g: 6.5, ...more });
  }
  spray(kinds, n, x, y, z, a, speed = 1, wide = 0.9) { for (let k = 0; k < n; k++) this.chip(pickOne(kinds), x, y, z, a + rand(-wide, wide), rand(0.3, 1.1) * speed, rand(0.6, 2.4) * (0.5 + speed / 2)); }
  puff(x, y, alpha, how) { if (this.puffs.length < MAX.puffs) this.puffs.push({ x, y, v: Math.floor(Math.random() * 3), t: 0, life: rand(0.8, 1.2), alpha, how }); }
  flash(name, n, count, x, y, z, life) { if (this.flashes.length < MAX.flashes) this.flashes.push({ name, n, count, x, y, z, life, t: 0 }); }
  spark(x, y, z) { this.flash('spark', Math.random() < 0.5 ? 1 : 6, 4, x, y, z, 0.24); }

  // A wound: a short spurt away from the attacker, and a stain where it falls.
  bleed(ev) {
    const a = ev.sx === undefined ? rand(0, TWO) : Math.atan2(ev.y - ev.sy, ev.x - ev.sx) + rand(-0.5, 0.5);
    this.flash('spurt', ((Math.round((a - Math.PI / 4) / (Math.PI / 2)) % 4 + 4) % 4) * 6, 6, ev.x, ev.y, ev.big ? 0.25 : 0, 0.42);
    const near = this.splats.filter((s) => Math.abs(s.x - ev.x) < 0.5 && Math.abs(s.y - ev.y) < 0.5).length;
    if (this.splats.length >= MAX.splats || (!ev.dead && Math.random() < near * 0.16)) return;
    const r = ev.dead ? 0.1 : rand(0.15, 0.5);
    this.splats.push({ x: ev.x + Math.cos(a) * r, y: ev.y + Math.sin(a) * r, n: ev.dead ? 8 + Math.floor(Math.random() * 4) : Math.floor(Math.random() * 8), t: -0.3 });
  }
  // A hand weapon, tusk or hammer strikes a building.
  strike(game, ev) {
    const b = game.byId.get(ev.id);
    if (!this.cells || !b || b.kind !== 'building') return;
    const p = this.spot(b, ev.sx, ev.sy, true), a = Math.atan2(ev.sy - ev.y, ev.sx - ev.x), what = WALLS[b.type] || ['wood', 'wood', 'straw', 'brick'];
    this.spray(what, ev.heavy ? 9 : 4, p.x, p.y, Math.max(0.1, p.z), a, ev.heavy ? 1.6 : 1);
    if (ev.heavy) this.puff(p.x + Math.cos(a) * 0.2, p.y + Math.sin(a) * 0.2, 0.8);
    else if (Math.random() < 0.4) this.spark(p.x, p.y, Math.max(0.1, p.z));
  }
  stick(o) { if (this.stuck.length >= MAX.stuck) this.stuck.shift(); this.stuck.push({ t: 0, life: rand(6, 9), ...o }); }
  land(game, p, f) {
    const a = f.a, map = game.map;
    if (f.b && !f.b.dead) {
      if (this.stuck.filter((s) => s.b === f.b).length < 12) this.stick({ b: f.b, dx: f.end.dx, dy: f.end.dy, n: Math.round(a / TWO * 16 + 16) % 16 });
      this.spray(WALLS[f.b.type] || ['wood', 'straw'], 2, f.end.x, f.end.y, f.end.z, a + Math.PI, 0.7);
      return;
    }
    const lost = f.b || f.lost;
    if (!lost && Math.random() > 0.25) return; // it hit its man; now and then one glances off and stays in the ground
    const x = p.tx + (lost ? rand(-0.25, 0.25) : Math.cos(a) * 0.5 + rand(-0.2, 0.2)), y = p.ty + (lost ? rand(-0.25, 0.25) : Math.sin(a) * 0.5 + rand(-0.2, 0.2)), i = Math.floor(x), j = Math.floor(y);
    if (!map.inside(i, j)) return;
    if (map.terrain[map.idx(i, j)] >= T_WATER) { this.puff(x, y, 0.7, 'water'); return; }
    this.stick({ x, y, n: Math.round(a / TWO * 16 + 16 + rand(-0.6, 0.6)) % 16 });
    this.spray(['clod'], 3, x, y, 0.05, a + Math.PI, 0.5);
  }

  // ---------------------------------------------------------------- one frame
  // list: what is on screen. Everything that stands on the ground goes into one list, drawn between the sprites in depth order.
  update(game, list, alpha, dt, view) {
    if (this.game !== game) { this.clear(); this.game = game; }
    this.stand.length = 0;
    if (!this.cells) return;
    for (const e of list) if (e.kind === 'unit') this.watch(game, e);
    this.arrows(game, alpha);
    for (const c of this.chips) {
      c.t += dt;
      if (c.rest) { c.rest += dt; continue; }
      c.vz -= c.g * dt; c.x += c.vx * dt; c.y += c.vy * dt; c.z += c.vz * dt; c.r += c.spin * dt;
      if (c.drift) { c.vz = Math.max(c.vz, -0.55); c.x += Math.sin(c.t * 5 + c.r * 0.1) * 0.25 * dt; }
      if (c.z <= 0) { c.z = 0; if (c.vz < -1.2) { c.vz *= -0.32; c.vx *= 0.5; c.vy *= 0.5; c.spin *= 0.5; } else c.rest = 0.01; }
    }
    this.chips = this.chips.filter((c) => c.rest < 2.6);
    for (const k of ['puffs', 'flashes', 'stuck']) { for (const o of this[k]) o.t += dt; this[k] = this[k].filter((o) => o.t < o.life && !(o.b && o.b.dead)); }
    for (const s of this.splats) s.t += dt;
    this.splats = this.splats.filter((s) => s.t < 26);
    const add = (o, y, kind) => { if (game.visibleAt(o.x, o.y)) this.stand.push({ o, y, kind }); };
    for (const c of this.chips) if (!c.rest) add(c, (c.x + c.y) * HH, 'chip');
    for (const s of this.stuck) if (!s.b) add(s, (s.x + s.y) * HH, 'stuck');
    for (const p of this.puffs) add(p, (p.x + p.y) * HH + 1, 'puff');
    for (const f of this.flashes) add(f, (f.x + f.y) * HH + 9, 'flash');
    for (const e of list) if (e.kind === 'building' && e.owner === 0 && e.rally && view.selected.has(e.id)) this.stand.push({ o: e.rally, y: (e.rally.x + e.rally.y) * HH, kind: 'flag' });
    this.stand.sort((a, b) => a.y - b.y); this.next = 0; this.time = game.time;
  }
  // Tools at work and feet on the march.
  watch(game, u) {
    const hit = WORK[u.anim], runs = u.anim === 'walk' && (u.def.cls === 'cav' || u.def.cls === 'chariot' || u.def.cls === 'elephant');
    if (!hit && !runs) return;
    let s = this.seen.get(u);
    if (!s) this.seen.set(u, s = { n: 0, x: u.x, y: u.y, d: Math.random() * 0.4 });
    const a = u.dir * Math.PI / 4, cx = Math.cos(a), cy = Math.sin(a);
    if (hit) {
      const n = Math.floor(u.animT / 1.1 + 1 - hit);
      if (n === s.n) return;
      const fresh = n > s.n; s.n = n;
      if (!fresh || n < 1) return;
      const x = u.x + cx * 0.42, y = u.y + cy * 0.42, back = a + Math.PI, t = u.order && game.byId.get(u.order.id);
      if (u.anim === 'chop') {
        this.spray(['wood', 'wood', 'wood', 'bark'], 4, x, y, 0.3, back, 0.9, 1.3);
        if (t && Math.random() < 0.7) for (let k = 0; k < 2; k++) this.chip('leaf', t.x + rand(-0.6, 0.6), t.y + rand(-0.6, 0.6), rand(1.2, 1.9), rand(0, TWO), 0.15, 0, { drift: true, g: 1.6, spin: rand(-6, 6) });
      } else if (u.anim === 'mine') {
        this.spray([t && t.type === 'iron' ? 'ore' : 'stone'], 4, x, y, 0.2, back, 0.9, 1.3);
        if (Math.random() < 0.55) this.spark(x, y, 0.2);
        if (Math.random() < 0.4) this.puff(x, y, 0.45, 'stone');
      } else if (u.anim === 'build') { this.spray(['wood', 'straw', 'clod'], 3, x, y, 0.3, back, 0.7, 1.4); if (Math.random() < 0.3) this.puff(x, y, 0.4); }
      else if (t && t.type === 'berry') this.spray(['leaf'], 1, x, y, 0.4, back, 0.4, 1.6);
      else this.spray(['clod', 'straw', 'leaf'], 2, x, y, 0.1, back, 0.5, 1.6);
      return;
    }
    s.d += Math.hypot(u.x - s.x, u.y - s.y); s.x = u.x; s.y = u.y;
    const big = u.def.cls === 'elephant';
    if (s.d < (big ? 0.5 : 0.6)) return;
    s.d = 0;
    const back = big ? 0.25 : u.def.cls === 'chariot' ? rand(0.1, 0.7) : 0.4, side = rand(-0.2, 0.2), x = u.x - cx * back - cy * side, y = u.y - cy * back + cx * side, i = Math.floor(x), j = Math.floor(y);
    if (!game.map.inside(i, j)) return;
    const ground = game.map.terrain[game.map.idx(i, j)];
    if (ground >= T_WATER) this.puff(x, y, 0.75, 'water'); else for (let k = 0; k < (big ? 3 : 2); k++) this.puff(x + rand(-0.18, 0.18), y + rand(-0.18, 0.18), ground === T_DIRT ? 1 : 0.8);
  }

  arrows(game, alpha) {
    for (const p of game.projectiles) {
      let f = this.fly.get(p);
      if (!f) {
        const src = game.byId.get(p.srcId), t = game.byId.get(p.id);
        f = { t, z0: src && src.kind === 'building' ? this.sprites.tallness(src) * 0.72 / UP : src && src.def.cls === 'chariot' ? 1.3 : 0.95, a: 0, bow: rand(0.9, 1.15) };
        if (t && t.kind === 'building') { f.b = t; f.end = this.spot(t, p.sx, p.sy, false); }
        this.fly.set(p, f);
      }
      if (f.t && f.t.dead) f.lost = true;
      const k = Math.max(0, Math.min(1, (p.t + (alpha - 1) * STEP) / p.dur));
      const [x0, y0, z0] = this.at(p, f, k), q = k > 0.97 ? k - 0.03 : k, [xa, ya, za] = this.at(p, f, q), [xb, yb, zb] = this.at(p, f, q + 0.03);
      const flat = Math.hypot(xb - xa, yb - ya); f.x = x0; f.y = y0; f.z = z0;
      if (flat > 1e-4) f.a = Math.atan2(yb - ya, xb - xa);
      f.pitch = Math.atan2(zb - za, flat) * 180 / Math.PI;
    }
    for (const [p, f] of this.fly) if (p.done) { this.fly.delete(p); if (game.visibleAt(p.tx, p.ty)) this.land(game, p, f); }
  }
  at(p, f, k) {
    const e = f.end, ex = e ? e.x : p.tx, ey = e ? e.y : p.ty, ez = e ? e.z : f.lost ? 0.05 : 0.6;
    return [p.sx + (ex - p.sx) * k, p.sy + (ey - p.sy) * k, f.z0 * (1 - k) + ez * k + Math.sin(k * Math.PI) * Math.min(1.5, p.dur * 1.9) * f.bow];
  }

  // ---------------------------------------------------------------- drawing
  put(ctx, f, x, y, z = 0) { this.R.blit(ctx, f, (x - y) * HW, (x + y) * HH - z * UP); }
  // Stains, chips at rest and arrow shadows: on the ground, under everything.
  ground(ctx, game) {
    if (!this.cells) return;
    for (const s of this.splats) {
      if (s.t < 0 || !game.visibleAt(s.x, s.y)) continue;
      ctx.globalAlpha = s.t > 18 ? (26 - s.t) / 8 : 1; // it darkens, dries brown, then sinks into the soil
      this.put(ctx, s.t < 4 ? this.cell('splat', s.n) : s.t < 10 ? this.dyed('splat', s.n, [0.74, 0.8, 0.8]) : this.dyed('splat', s.n, [0.55, 1.35, 1.1]), s.x, s.y);
    }
    for (const c of this.chips) if (c.rest && game.visibleAt(c.x, c.y)) { ctx.globalAlpha = c.rest > 2 ? (2.6 - c.rest) / 0.6 : 1; this.put(ctx, this.chipCell(c), c.x, c.y); }
    ctx.globalAlpha = 0.4;
    for (const [, f] of this.fly) if (f.x !== undefined && game.visibleAt(f.x, f.y)) this.put(ctx, this.dyed('arrow', 2 * NH + this.way(f.a), 'shadow'), f.x + 0.28 * f.z, f.y - 0.6 * f.z);
    ctx.globalAlpha = 1;
  }
  way(a) { return (Math.round(a / TWO * NH) + NH) % NH; }
  chipCell(c) { return this.cell(c.kind, ((Math.floor(c.r) % 8) + 8) % 8); }
  // Everything standing at or behind this depth that has not been drawn yet.
  upTo(ctx, sy) {
    for (; this.next < this.stand.length && this.stand[this.next].y <= sy; this.next++) {
      const { o, kind } = this.stand[this.next];
      if (kind === 'chip') this.put(ctx, this.chipCell(o), o.x, o.y, o.z);
      else if (kind === 'stuck') { ctx.globalAlpha = Math.min(1, (o.life - o.t) / 1.2); this.put(ctx, this.cell('stuck', o.n), o.x, o.y); ctx.globalAlpha = 1; }
      else if (kind === 'flash') this.put(ctx, this.cell(o.name, o.n + Math.min(o.count - 1, Math.floor(o.t / o.life * o.count))), o.x, o.y, o.z);
      else if (kind === 'flag') this.put(ctx, this.dyed('flag', Math.floor(this.time * 9) % 8, 'team'), o.x, o.y);
      else {
        const n = o.v * 7 + Math.min(6, Math.floor(o.t / o.life * 7));
        ctx.globalAlpha = o.alpha; this.put(ctx, o.how ? this.dyed('puff', n, o.how === 'water' ? [1.05, 1.3, 1.7] : [0.95, 1.08, 1.3]) : this.cell('puff', n), o.x, o.y); ctx.globalAlpha = 1;
      }
    }
  }
  inWall(ctx, e) {
    for (const s of this.stuck) if (s.b === e) { ctx.globalAlpha = Math.min(1, (s.life - s.t) / 1.2); this.R.blit(ctx, this.cell('wall', s.n), e.sx + s.dx, e.sy + s.dy); ctx.globalAlpha = 1; }
  }
  flying(ctx, game) {
    for (const [, f] of this.fly) {
      if (f.x === undefined || !game.visibleAt(f.x, f.y)) continue;
      let best = 0; for (let k = 1; k < PITCH.length; k++) if (Math.abs(PITCH[k] - f.pitch) < Math.abs(PITCH[best] - f.pitch)) best = k;
      this.put(ctx, this.cell('arrow', best * NH + this.way(f.a)), f.x, f.y, f.z);
    }
  }
  // What a villager has gathered: on his head as he walks home.
  load(ctx, u, f) {
    if (!this.cells || !u.carry || u.carry.n < 1 || (u.anim !== 'walk' && u.anim !== 'idle' && u.anim !== 'guard')) return;
    if (f.head === undefined) {
      const img = f.img; if (!this.heads) this.heads = new WeakMap(); let h = this.heads.get(img);
      if (h === undefined) { const d = img.getContext('2d').getImageData(0, 0, f.sw, 5).data; let a = 1e9, b = -1; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200) { const x = (i >> 2) % f.sw; a = Math.min(a, x); b = Math.max(b, x); } h = b < 0 ? 0 : (a + b) / 2 - f.ax; this.heads.set(img, h); }
      f.head = h;
    }
    this.R.blit(ctx, this.cell(u.carry.res === 'food' ? 'food' : u.carry.res + '_load', 0), u.sx + f.head / f.pixel, u.sy - f.ay / f.pixel + 3);
  }

  ring(ctx, e, color, alpha = 1) {
    if (!this.cells) return;
    let f;
    if (e.kind === 'unit') { let n = 0; for (let k = 1; k < 4; k++) if (Math.abs(RINGS[k] - e.def.radius) < Math.abs(RINGS[n] - e.def.radius)) n = k; f = this.metal('ring', n, color); }
    else if (e.w || e.size > 4) { this.plot(ctx, e, color, alpha); return; }
    else f = this.metal('rail' + (e.size || 1), 0, color);
    ctx.globalAlpha = alpha; this.R.blit(ctx, f, e.sx, e.sy); ctx.globalAlpha = 1;
  }
  // The answer to an order: four arrow heads close in on the spot, or the target's own ring flashes.
  mark(ctx, m, list) {
    if (!this.cells) return;
    if (m.ent === undefined) m.ent = list.find((e) => e.kind !== 'ruin' && e.x === m.x && e.y === m.y) || null;
    const p = m.t / 0.6;
    if (m.ent && !m.ent.dead) { if (p % 0.4 < 0.26) this.ring(ctx, m.ent, m.color); return; }
    ctx.globalAlpha = Math.min(1, (1 - p) * 4); this.put(ctx, this.metal('mark', Math.min(7, Math.floor(p * 9)), m.color), m.x, m.y); ctx.globalAlpha = 1;
  }
  // Marigolds drift from the building to its flag.
  trail(ctx, x0, y0, x1, y1) {
    if (!this.cells) return;
    const d = Math.hypot(x1 - x0, y1 - y0), n = Math.floor(d / 15), go = (this.time * 0.9) % 1;
    for (let k = 0; k < n; k++) {
const p = (k + go) / n; this.R.blit(ctx, this.cell('marigold', 0), x0 + (x1 - x0) * p, y0 + (y1 - y0) * p);
    }
  }
  // Health in a small copper trough, drawn on the screen's own pixels so that it stays sharp at every zoom. There is a picture for every size.
  bar(ctx, sx, sy, w, p) {
    if (!this.cells) return;
    const { k, ox, oy, dpr } = this.R, u = Math.min(5, Math.max(1, Math.round(dpr), Math.round(k * 0.85))), W = Math.max(10, Math.round(w * k / u)) * u, X = Math.round(sx * k + ox - W / 2), Y = Math.round(sy * k + oy);
    const part = (name, n, x, y, wide) => { const [a, b, c, d] = this.cells[name + u][n]; ctx.drawImage(this.marks, a, b, c, d, x, y, wide || c, d); };
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.imageSmoothingEnabled = false;
    part('bar', 0, X - 2 * u, Y - 2 * u); part('bar', 2, X + W - u, Y - 2 * u); part('bar', 1, X + u, Y - 2 * u, W - 2 * u);
    if (p > 0) part(p > 0.6 ? 'good' : p > 0.3 ? 'mid' : 'low', 0, X, Y, Math.max(u, Math.round(W / u * Math.min(1, p)) * u));
    ctx.restore();
  }
  // The building about to be placed: its own picture, washed green or red, over the plot; blocked tiles are marked.
  ghost(ctx, game, pl, size) {
    if (!this.cells) return;
    if (pl.plan) { this.ghostLine(ctx, game, pl); return; }
    const def = BUILDINGS[pl.type], w = def.w || size, h = def.h || size;
    const sx = (pl.tx - pl.ty + (w - h) / 2) * HW, sy = (pl.tx + pl.ty + (w + h) / 2) * HH, seen = game.players[0].explored, map = game.map, bad = [];
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const x = pl.tx + i, y = pl.ty + j, ok = def.door ? game.tileFree(0, def, x, y) : map.areaFree(x, y, 1) && seen[map.idx(x, y)];
      if (ok) this.flour(ctx, pl.ok ? 'tile_ok' : 'tile_meh', x, y); else bad.push([x, y]);
    }
    this.ring(ctx, { kind: 'building', size, w: def.w, h: def.h, sx, sy }, pl.ok ? '#8df07a' : '#ff6a55');
    ctx.globalAlpha = 0.88; this.R.blit(ctx, this.washed(pl.type, pl.ok, 0), sx, sy); ctx.globalAlpha = 1;
    for (const [x, y] of bad) this.flour(ctx, 'tile_no', x, y); // over the picture, so that it is seen what is in the way
  }
  // The plot is drawn out on the ground in coloured flour, as thresholds are.
  flour(ctx, name, i, j) { ctx.globalAlpha = 0.8; this.R.blit(ctx, this.cell(name, 0), (i - j) * HW, (i + j + 1) * HH); ctx.globalAlpha = 1; }
  // a building's picture washed green (it can stand here) or red
  washed(type, ok, look) {
    const key = 'ghost' + type + ok + look + this.sprites.ages[0]; let f = this.made.get(key);
    if (!f) {
      f = this.sprites.building(type, 0, look);
      const c = document.createElement('canvas'), x = c.getContext('2d');
      c.width = f.sw; c.height = f.sh; x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh);
      x.globalCompositeOperation = 'source-atop'; x.fillStyle = ok ? 'rgba(90,235,80,0.24)' : 'rgba(235,40,25,0.42)'; x.fillRect(0, 0, f.sw, f.sh);
      this.made.set(key, f = { ...f, img: c, sx: 0, sy: 0 });
    }
    return f;
  }
  // The row of wall about to be laid, piece by piece; where nothing can be built the ground shows red.
  ghostLine(ctx, game, pl) {
    const row = pl.plan.tiles, N = game.map.size, set = new Set(row.filter((t) => t.ok).map((t) => t.j * N + t.i)), good = game.canAfford(0, pl.plan.cost);
    for (const t of row) if (!t.ok && !t.has) this.flour(ctx, 'tile_no', t.i, t.j);
    ctx.globalAlpha = 0.88;
    for (const t of row.filter((q) => q.ok).sort((a, b) => a.i + a.j - b.i - b.j)) this.R.blit(ctx, this.washed('wall', good, this.R.joins(game, t.i, t.j, 0, set)), (t.i - t.j) * HW, (t.i + t.j + 1) * HH);
    ctx.globalAlpha = 1;
    if (pl.a) for (const [i, j] of [pl.a, pl.b]) this.plot(ctx, { size: 1, sx: (i - j) * HW, sy: (i + j + 1) * HH }, good ? '#8df07a' : '#ff6a55', 1);
  }
  // A rope between four pegs, for plots that have no rail of their own.
  plot(ctx, e, color, alpha = 1) {
    if (!this.cells) return;
    const W = e.w || e.size, H = e.h || e.size, at = (x, y) => [e.sx + (x - y - (W - H) / 2) * HW, e.sy + (x + y - (W + H) / 2) * HH], lay = (name, x, y) => this.R.blit(ctx, this.metal(name, 0, color), ...at(x, y));
    ctx.globalAlpha = alpha; lay('peg', 0, 0);
    for (let n = 0; n < W; n++) lay('rope_x', n + 0.5, 0);
    for (let n = 0; n < H; n++) { lay('rope_y', 0, n + 0.5); lay('rope_y', W, n + 0.5); }
    for (let n = 0; n < W; n++) lay('rope_x', n + 0.5, H);
    lay('peg', W, 0); lay('peg', 0, H); lay('peg', W, H);
    ctx.globalAlpha = 1;
  }
  // A twisted cord with a stud at each corner, laid round a crowd. 'cord' on the field, 'wire' on the overview map. Screen pixels.
  frame(ctx, x, y, w, h, name = 'cord') {
    if (!this.cells) return;
    const [ax, ay, aw, ah] = this.cells[name + '_h'][0], [bx, by, bw, bh] = this.cells[name + '_v'][0], T = aw / 2, d = bw / 4;
    for (const Y of [y, y + h]) for (let q = 0; q < w; q += T) { const l = Math.min(T, w - q); ctx.drawImage(this.marks, ax, ay, l * 2, ah, x + q, Y - d, l, ah / 2); }
    for (const X of [x, x + w]) for (let q = 0; q < h; q += T) { const l = Math.min(T, h - q); ctx.drawImage(this.marks, bx, by, bw, l * 2, X - d, y + q, bw / 2, l); }
    if (name === 'cord') { const [sx, sy, sw, sh] = this.cells.stud[0]; for (const X of [x, x + w]) for (const Y of [y, y + h]) ctx.drawImage(this.marks, sx, sy, sw, sh, X - sw / 4, Y - sh / 4, sw / 2, sh / 2); }
  }
}
