// Two quiet great moments of a town, each with a before, an act and an after, and with its marks on the subject, in the light and on the ground: a building is finished, and a new age begins.
// Pictures: tools/blender/moments/town.py (assets/moments/town.png). Only for the eye: nothing here changes the game or a saved game, nothing waits for it, only what is on the screen is drawn, and everything has a fixed upper number.
// A building is finished: the scaffold still stands (HOLD) and those who built it step back and look; it is taken down from the top, its poles fall and lie (DOWN); a warm light runs once over the new walls; bare earth, chips and shavings stay a while.
// A new age: the light draws together at the foot of the Royal Hall and people look up (GATHER); the new hall comes up out of the old one from the ground; then house after house does so, outwards from it; fresh sand and petals lie about, and fade.
import { TILE_W, TILE_H } from './data.js';
import { freshJson, freshImage, later, owe } from './fresh.js';

const HW = TILE_W / 2, HH = TILE_H / 2, UP = 39.2, BASE = 'assets/moments/';
const MAX = { marks: 14, sand: 9, fall: 40, rise: 4, lights: 2, pools: 1, look: 10, poles: 5 };
const HOLD = 0.4, DOWN = 0.95, SWEEP = [1.35, 1.15], GATHER = 1.15, FAST = 9, LAST = 5.2, STAY = 42, FADE = 14; // FAST: tiles a second; LAST: the farthest house turns that long after the hall; STAY: seconds the marks lie there, the last FADE of them fading
const PALE = { 3: 0.8, 4: 0.5 }; // on bright stone and marble the light is held back, or its lines would drown in it
const WIDER = 1.14; // the ground marks reach a little farther than they were drawn
const ease = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u)), part = (n) => n - Math.floor(n), hash = (n) => part(Math.sin(n * 12.9898) * 43758.5453), hump = (u) => (u <= 0 || u >= 1 ? 0 : Math.sin(u * Math.PI));
const still = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)');
const plain = (e) => !(e.def.line || e.def.door || e.def.walkable || e.def.wharf || e.pitched || e.type === 'farm'); // a house in the full sense

export class Town {
  constructor(R, marks) {
    this.R = R; this.M = marks; this.cells = null; this.clear();
    owe(Promise.all([later(4, (m) => freshJson(BASE + 'town.json', m)), later(4, (m) => freshImage(BASE + 'town.png', m))]).then(([cells, img]) => { this.img = img; this.cells = cells; }, () => { /* the game plays on without them */ }));
  }
  clear() { this.waves = []; this.ages = null; this.marks = []; this.laidAt = 0; this.laid = new Map(); this.falls = []; this.done = new WeakMap(); this.eyes = new Map(); this.rising = this.lights = 0; }
  get calm() { return !!(still && still.matches); }
  cell(name, n) { const c = this.cells[name] && this.cells[name][n]; return c && { img: this.img, sx: c[0], sy: c[1], sw: c[2], sh: c[3], ax: c[4], ay: c[5], pixel: 2 }; }
  size(e) { return Math.max(1, Math.min(4, Math.round(e.size))); }

  // ---------------------------------------------------------------- what has happened since the last picture
  // Before anything is drawn (js/render.js, draw): has a side come to a new age while we looked on?
  begin(game) {
    if (this.game !== game) { this.clear(); this.game = game; } const now = this.M.clock, ages = game.players.map((p) => p.age); this.rising = this.lights = 0;
    if (this.ages && this.cells && this.M.cells) ages.forEach((age, owner) => { if (age > this.ages[owner]) this.newAge(game, owner, this.ages[owner], age, now); });
    this.ages = ages; if (this.waves.length) this.waves = this.waves.filter((w) => now >= w.at && now < w.end);
  }
  newAge(game, owner, was, age, now) {
    const mine = game.ents.filter((e) => e.kind === 'building' && e.owner === owner && !e.dead); let halls = mine.filter((e) => e.type === 'town' && e.built); if (!halls.length) halls = mine.filter((e) => e.built && plain(e)).slice(0, 1); if (!halls.length) return;
    this.waves = this.waves.filter((w) => w.owner !== owner); this.waves.push({ owner, was, age, at: now, halls: new Set(halls), turn: new WeakMap(), sown: new WeakSet(), end: now + GATHER + LAST + 6 });
    if (this.calm) return;
    for (const h of halls) if (this.shown(game, h)) { let n = 0; for (const u of game.ents) if (n < MAX.look && u.kind === 'unit' && !u.dead && !u.housed && !u.swim && u.owner === owner && this.stands(u) && Math.hypot(u.x - h.x, u.y - h.y) < h.size / 2 + 4.5) { n++; this.eyes.set(u, { x: h.x, y: h.y, from: now + 0.1 + 0.5 * hash(u.id), to: now + GATHER + 1.2 + 0.7 * hash(u.id + 5), k: 0, back: 0 }); } }
  }
  shown(game, e) { return this.M.seen((e.x - e.y) * HW, (e.x + e.y) * HH) && game.visibleAt(e.x, e.y); }
  stands(u) { return u.anim !== 'walk' && u.anim !== 'attack' && u.anim !== 'guard' && !u.swing && !u.def.great && u.def.cls !== 'gun' && !u.def.boat; }
  // When this building takes on its new look.
  when(w, e) {
    let t = w.turn.get(e); if (t === undefined) { let d = 0; if (!w.halls.has(e)) { d = Infinity; for (const h of w.halls) d = Math.min(d, Math.hypot(h.x - e.x, h.y - e.y) - h.size / 2); d = 0.55 + Math.min(LAST - 0.6, Math.max(0, d) / FAST) + (e.def.line || e.def.door ? 0 : 0.3 * hash(e.id)); } w.turn.set(e, (t = w.at + GATHER + d)); }
    return t;
  }
  wave(owner) { for (const w of this.waves) if (w.owner === owner) return w; return null; }
  // The age in which it is still to be drawn, or 0: that of its side.
  old(e) { const w = this.waves.length && e.owner >= 0 && !e.style && this.wave(e.owner); return w && this.M.clock < this.when(w, e) ? w.was : 0; }

  // ---------------------------------------------------------------- a building while the new age comes over it. True: it has been drawn
  turn(ctx, e, view) {
    const w = this.wave(e.owner); if (!w || e.style || e.def.door) return false; const R = this.R, S = R.sprites, now = this.M.clock, t = this.when(w, e), hall = w.halls.has(e), T = e.def.line || this.calm ? 0.35 : hall ? 1.0 : 0.7; if (now > t + T + 0.9) return false;
    const look = e.look ?? e.id, kind = e.type, same = S.looks(kind, w.was)[0] === S.looks(kind, w.age)[0], draw = (age) => { const keep = S.ages[e.owner]; S.ages[e.owner] = age; try { R.house(ctx, e, view); } finally { S.ages[e.owner] = keep; } };
    if (same && !hall) return false;
    if (now < t) { // before: it stands as it was. Its new picture is fetched in time; is it late, the house waits for it, and nobody else
      if (now > t - 0.8 && e.built) { const f = S.building(kind, e.owner, look, w.age); if (!f.img && now > t - 0.05) w.turn.set(e, now + 0.1); }
      draw(w.was); if (hall && !this.calm && plain(e)) this.gather(ctx, e, look, w, now, t); return true;
    }
    const u = (now - t) / T; if (!e.built) return false;
    if (!w.sown.has(e)) { w.sown.add(e); if (plain(e) && this.shown(this.game, e) && (hall || (w.laid = (w.laid || 0) + 1) < MAX.sand)) this.sow(e, 'sand', now, hall || w.laid < 4, hall); }
    if (u >= 1) { if (!plain(e) || this.calm || same) return false; draw(w.age); this.glow(ctx, e, S.building(kind, e.owner, look, w.age), 0, 0.24 * (1 - ease((now - t - T) / 0.9)), 0.8, 1); return true; } // after: the warmth goes out of the walls
    if (e.def.line || e.def.door || !plain(e) || this.calm || same || this.rising >= MAX.rise) { draw(w.age); ctx.globalAlpha = 1; if (e.def.line || this.calm) this.over(ctx, e, look, w.was, 1 - ease(u)); return true; }
    this.rising++; const f = S.building(kind, e.owner, look, w.age), top = Math.max(f.ay / f.pixel, S.building(kind, e.owner, look, w.was).ay / 2) + e.size * HH, z = ease(u) * (top + 8);
    ctx.save(); this.level(ctx, e, z, true); ctx.clip(); draw(w.was); ctx.restore(); ctx.save(); this.level(ctx, e, z, false); ctx.clip(); draw(w.age); ctx.restore();
    this.glow(ctx, e, f, z, 0.62 * Math.min(1, u * 5, (1 - u) * 4 + 0.39), 0.24, 0.6); return true;
  }
  // The picture of the old look alone, going.
  over(ctx, e, look, age, k) { const f = this.R.sprites.building(e.type, e.owner, look, age); if (k > 0.02 && f.img) { ctx.globalAlpha = k; this.R.blit(ctx, f, e.sx, e.sy); ctx.globalAlpha = 1; } }
  // A level plane through the house, z map pixels over its foot, as it cuts the two walls that we see: what lies above it, or under it.
  level(ctx, e, z, above) { const x = e.sx, y = e.sy + e.size * HH - z, w = e.size * HW + 220, h = w / 2, far = above ? -900 : 900; ctx.beginPath(); ctx.moveTo(x - w, y - h); ctx.lineTo(x, y); ctx.lineTo(x + w, y - h); ctx.lineTo(x + w, y + far); ctx.lineTo(x - w, y + far); ctx.closePath(); }
  // Warm light on the picture f of a building, only on it and in its own colours. z: how high over its foot, as a band along both walls; k: how strong; high: how broad the band is, in parts of the picture. across: instead of that a band that stands upright there (0 left edge, 1 right edge).
  glow(ctx, e, f, z, k, high, wide = 1, across) {
    if (!f || !f.img || !f.pixel || k < 0.03 || f.sw > 1100 || f.sh > 1100 || this.lights >= MAX.lights || !this.M.round) return; this.lights++; k *= PALE[e.style || this.R.sprites.ages[e.owner]] || 1;
    const H = this.R.k / f.pixel <= 0.75 ? 0.5 : 1, W = Math.ceil(f.sw * H), V = Math.ceil(f.sh * H), p = f.pixel * H, S = Math.max(W, V) > 560 ? 1100 : Math.max(W, V) > 280 ? 560 : 280, L = this.lamp(S), I = this.M.round;
    const cx = f.ax * H, cy = f.ay * H + e.size * HH * p - z * p, r = across === undefined ? V * high : W * high, half = Math.max(cx, W - cx) / 2, y0 = across === undefined ? Math.max(0, Math.floor(cy - half - r / 2)) : 0, y1 = across === undefined ? Math.min(V, Math.ceil(cy + r / 2)) : V, h = y1 - y0; if (h < 2) return; // only the rows that the light reaches
    L.setTransform(1, 0, 0, 1, 0, 0); L.globalCompositeOperation = 'source-over'; L.clearRect(0, y0, W, h);
    if (across === undefined) for (const s of [-1, 1]) { L.save(); L.beginPath(); L.rect(s < 0 ? 0 : cx, y0, s < 0 ? cx : W - cx, h); L.clip(); L.transform(1, -s * 0.5, 0, 1, cx, cy); L.drawImage(I, -W * wide, -r / 2, W * wide * 2, r); L.restore(); }
    else { L.save(); L.beginPath(); L.rect(0, 0, W, V); L.clip(); L.transform(1, 0, -0.35, 1, W * across + V * 0.175, 0); L.drawImage(I, -r / 2, -V * 0.4, r, V * 1.8); L.restore(); }
    for (const how of ['multiply', 'destination-in']) { L.save(); L.beginPath(); L.rect(0, y0, W, h); L.clip(); L.globalCompositeOperation = how; L.drawImage(f.img, f.sx, f.sy + y0 / H, f.sw, h / H, 0, y0, W, h); L.restore(); }
    ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = Math.min(1, k); this.R.blit(ctx, { img: L.canvas, pixel: p, sx: 0, sy: y0, sw: W, sh: h, ax: cx, ay: f.ay * H - y0 }, e.sx, e.sy); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  }
  lamp(S) { const all = (this.lamps ||= {}); let L = all[S]; if (!L) { L = all[S] = document.createElement('canvas').getContext('2d'); L.canvas.width = L.canvas.height = S; } return L; }
  // The hall gathers itself: the light sinks down its walls and grows strong at its foot.
  gather(ctx, e, look, w, now, t) { const u = 1 - (t - now) / GATHER; if (u <= 0) return; const f = this.R.sprites.building(e.type, e.owner, look, w.was), v = ease(u); this.glow(ctx, e, f, (1 - v) * f.ay / f.pixel * 0.75, 0.15 + 0.5 * v, 1.0 - 0.62 * v, 0.95 - 0.4 * v); }

  // ---------------------------------------------------------------- a building is finished
  // Its scaffold has just been drawn for the last time (js/render.js). False: as before, without all this.
  finished(e, last) {
    if (!this.cells || !this.M.cells || !plain(e)) return false; const now = this.M.clock, seen = now - (this.site || new WeakMap()).get(e) < 0.6 && this.shown(this.game, e); const q = { at: seen ? now : now - 99, poles: [], last }, n = Math.min(MAX.poles, 2 + this.size(e)), h = e.size / 2; this.done.set(e, q);
    if (this.calm) q.at = now - 99;
    for (let k = 0; k < n; k++) { const s = ((k >> 1) + 0.5 + 0.5 * (hash(e.id + k * 7) - 0.5)) / Math.ceil(n / 2) * 2 - 1, side = (k + e.id) % 2, far = h + 0.10; q.poles.push({ x: e.x + (side ? s * h * 0.8 : far), y: e.y + (side ? far : s * h * 0.8), w: side ? (hash(e.id + k) < 0.5 ? 0 : 1) : hash(e.id + k) < 0.5 ? 2 : 3, at: q.at + HOLD + 0.12 + 0.17 * k }); }
    this.sow(e, 'trod', q.at < now ? now - 9 : now, false, false, q.poles); if (!seen || this.calm) return true;
    let c = 0; for (const u of this.game.ents) if (c < 6 && u.kind === 'unit' && !u.dead && u.owner === e.owner && u.def.cls === 'villager' && this.stands(u) && Math.abs(u.x - e.x) < h + 1.6 && Math.abs(u.y - e.y) < h + 1.6) { c++; this.eyes.set(u, { x: e.x, y: e.y, from: now + 0.05 + 0.25 * hash(u.id), to: now + 2.5 + 0.8 * hash(u.id + 5), k: 0, back: 0.42 }); }
    return true;
  }
  building(e) { (this.site ||= new WeakMap()).set(e, this.M.clock); } // it is still being built, and we see it
  busy(e) { const q = this.done.get(e), t = q ? this.M.clock - q.at : -1; return t >= 0 && t < 3 ? q : null; }
  // The scaffold still hides the house, or comes down from the top and lets it be seen. True: it has been drawn.
  unveil(ctx, e, view) {
    const old = this.old(e), A = this.R.sprites.ages, keep = A[e.owner]; if (!old) return this.bare(ctx, e, view);
    A[e.owner] = old; try { return this.bare(ctx, e, view); } finally { A[e.owner] = keep; } // a new age has begun but is not here yet: scaffold and house are still those of the old one
  }
  bare(ctx, e, view) {
    const q = this.busy(e); if (!q || q.inside) return false; const t = this.M.clock - q.at, f = t < HOLD + DOWN && q.last(); if (!f) return false;
    if (t <= HOLD) this.R.blit(ctx, f, e.sx, e.sy);
    else { const z = (1 - ease((t - HOLD) / DOWN)) * (f.ay / f.pixel + e.size * HH + 6); q.inside = true; ctx.save(); this.level(ctx, e, z, true); ctx.clip(); this.R.house(ctx, e, view); ctx.restore(); q.inside = false; ctx.save(); this.level(ctx, e, z, false); ctx.clip(); this.R.blit(ctx, f, e.sx, e.sy); ctx.restore(); }
    this.poles(ctx, q); return true;
  }
  poles(ctx, q) { for (const p of q.poles) { const i = Math.floor((this.M.clock - p.at) / 0.62 * 9); if (i >= 0 && i < 9) this.R.blit(ctx, this.cell('pole', p.w * 9 + i), (p.x - p.y) * HW, (p.x + p.y) * HH); } }
  // Afterwards, over its finished picture: the last poles, and the light that runs over it once.
  runs(ctx, e) {
    const q = this.busy(e); if (!q) return; this.poles(ctx, q); const v = (this.M.clock - q.at - SWEEP[0]) / SWEEP[1]; if (v <= 0 || v >= 1 || !e.built) return;
    if (e.hp > e.maxHp * 0.66) this.glow(ctx, e, this.R.sprites.building(e.type, e.owner, e.look ?? e.id, e.style), 0, 0.55 * hump(v) ** 0.6, 0.42, 1, -0.15 + 1.3 * ease(v));
  }

  // ---------------------------------------------------------------- people who stop and look
  // How he stands now, or null: which way he looks, and how far he has stepped back (tiles). Only his picture; his work and his way go on.
  looks(u) {
    const q = this.eyes.size && this.eyes.get(u); if (!q) return null; const now = this.M.clock; if (now > q.to + 1 || now < q.from - 3 || u.dead) { this.eyes.delete(u); return null; } if (now < q.from) return null;
    const on = now < q.to && this.stands(u); if (!on) q.to = Math.min(q.to, now); const dt = Math.max(0, Math.min(0.1, now - (q.was ?? now))); q.was = now; q.k = Math.max(0, Math.min(1, q.k + (on ? dt / 0.55 : -dt / 0.4))); if (!on && q.k <= 0) { this.eyes.delete(u); return null; }
    const a = Math.atan2(q.y - u.y, q.x - u.x), k = q.back * ease(q.k); q.dir = ((Math.round(a / (Math.PI / 4)) % 8) + 8) % 8; q.on = on; q.steps = on && q.back > 0 && q.k < 1; q.d = q.k * q.back; q.sx = -(Math.cos(a) - Math.sin(a)) * k * HW; q.sy = -(Math.cos(a) + Math.sin(a)) * k * HH; return q;
  }

  // ---------------------------------------------------------------- what stays on the ground
  sow(e, kind, at, strewn, hall, poles) {
    if (e.def.sacred) strewn = false; this.marks = this.marks.filter((m) => m.e !== e || m.kind !== kind); if (this.marks.length >= MAX.marks) this.marks.shift(); this.marks.push({ e, kind, x: e.x, y: e.y, s: this.size(e), k: e.id % 2, wide: e.size, at, strewn, poles });
    if (strewn && !this.calm) { const n = hall ? 26 : 5; for (let k = 0; k < n && this.falls.length < MAX.fall; k++) { const a = Math.random() * 6.283, r = e.size / 2 + (hall ? 0.2 : 0.1) + Math.random() * 0.7; this.falls.push({ x: e.x + Math.max(-r, Math.min(r, 1.3 * r * Math.cos(a))), y: e.y + Math.max(-r, Math.min(r, 1.3 * r * Math.sin(a))), z: 2.0 + Math.random() * 1.4, at: at + 0.3 + Math.random() * (hall ? 2.2 : 0.7), v: 0.75 + 0.35 * Math.random(), k: Math.floor(Math.random() * 3), s: Math.random() }); } }
  }
  update() { const now = this.M.clock; if (!this.marks.length && this.laid && this.laid.size) this.laidAt = 0; if (this.marks.length && now - this.marks[0].at > STAY + 12) this.marks.shift(); if (this.falls.length) this.falls = this.falls.filter((p) => now - p.at < p.z / p.v + 2.5); }
  ground(ctx, game, list) {
    if (!this.cells) return; const now = this.M.clock, R = this.R, M = this.M;
    for (const e of list) if (e.kind === 'building' && !e.built && !e.dead && plain(e) && e.progress > 0.02) this.lay(ctx, e.sx, e.sy, 'trod', this.size(e), e.id % 2, e.size * WIDER, Math.min(1, e.progress * 1.6)); // where people build, the grass is trodden away
    for (const m of this.marks) {
      const x = (m.x - m.y) * HW, y = (m.x + m.y) * HH; if (!M.seen(x, y) || !game.visibleAt(m.x, m.y)) continue; const t = now - m.at, k = Math.max(0, Math.min(1, (STAY - t) / FADE)) * (m.kind === 'trod' ? 1 : ease(t / 1.2)); if (k <= 0) continue; if (m.e.dead) continue;
      this.lay(ctx, x, y, m.kind, m.s, m.k, m.wide * WIDER, k); if (m.strewn) this.lay(ctx, x, y, 'strewn', m.s, m.k, m.wide, k * ease((t - 1.6) / 2)); if (m.poles) for (const p of m.poles) if (now - p.at >= 0.62) { ctx.globalAlpha = k; R.blit(ctx, this.cell('pole', p.w * 9 + 8), (p.x - p.y) * HW, (p.x + p.y) * HH); }
    }
    let n = 0; if (this.waves.length && !this.calm) { ctx.globalCompositeOperation = 'lighter'; const P = M.pool; for (const w of this.waves) for (const e of list) { if (n >= MAX.pools) break; if (e.kind !== 'building' || e.owner !== w.owner || !w.halls.has(e) || !plain(e) || !game.visibleAt(e.x, e.y)) continue; const t = now - this.when(w, e), hall = w.halls.has(e), a = hall ? (t < 0 ? 0.55 * ease(1 + t / GATHER) : 0.55 * (1 - ease(t / 1.8))) : t < 0 ? 0 : 0.32 * hump(t / 1.3); if (a < 0.03) continue; n++; const k = (e.size + 1.5) * 0.24 * (hall && t < 0 ? 1.35 - 0.35 * ease(1 + t / GATHER) : 1); ctx.globalAlpha = a; ctx.drawImage(P, e.sx - P.width * k / 2, e.sy - P.height * k / 2, P.width * k, P.height * k); } ctx.globalCompositeOperation = 'source-over'; }
    for (const p of this.falls) { const t = now - p.at - p.z / p.v; if (t >= 0) this.petal(ctx, game, p, 0, Math.max(0, 1 - t / 2.4)); } ctx.globalAlpha = 1;
  }
  // A mark on the ground. While the zoom rests its picture is kept in the size of the screen: laid down one to one it costs a fraction of a stretched one.
  lay(ctx, x, y, kind, s, k, size, alpha) {
    const f = this.cell(kind + s, k); if (!f || alpha < 0.02) return; ctx.globalAlpha = alpha; const q = size / s / 2, T = ctx.getTransform(), z = T.a, key = kind + s + k + '|' + size; let c = null;
    if (this.laidAt !== z) { this.laidAt = z; this.laidFor = this.M.clock; this.laid = new Map(); }
    else if (this.laid.has(key)) c = this.laid.get(key);
    else if (this.M.clock - this.laidFor > 0.25 && this.laid.size < 10 && f.sw * q * z < 1600) { c = document.createElement('canvas'); c.width = Math.max(1, Math.round(f.sw * q * z)); c.height = Math.max(1, Math.round(f.sh * q * z)); c.getContext('2d').drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, c.width, c.height); this.laid.set(key, c); }
    if (c) { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(c, Math.round((x - f.ax * q) * z + T.e), Math.round((y - f.ay * q) * z + T.f)); ctx.setTransform(T); }
    else ctx.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, x - f.ax * q, y - f.ay * q, f.sw * q, f.sh * q);
    ctx.globalAlpha = 1;
  }
  petal(ctx, game, p, z, k) { const t = z > 0 ? this.M.clock - p.at : 0, w = z > 0 ? Math.sin(t * 2.6 + p.s * 6.3) * 0.16 * Math.min(1, z) : 0, x = (p.x - p.y) * HW + w * 46, y = (p.x + p.y) * HH - z * UP; if (k < 0.03 || !this.M.seen(x, y) || !game.visibleAt(p.x, p.y)) return; ctx.globalAlpha = k; this.R.blit(ctx, this.cell('petal', p.k * 8 + Math.floor(t * 7 + p.s * 8) % 8), x, y); ctx.globalAlpha = 1; }

  // ---------------------------------------------------------------- petals in the air, in its order of depth (js/render.js, sights)
  sights(game, out) {
    if (!this.cells) return; const now = this.M.clock;
    for (const p of this.falls) { const t = now - p.at; if (t < 0) continue; const z = p.z - p.v * t; if (z > 0) out.push({ sx: (p.x - p.y) * HW, sy: (p.x + p.y) * HH + 4, paint: (ctx) => this.petal(ctx, game, p, z, Math.min(1, t * 4)) }); }
  }
}
