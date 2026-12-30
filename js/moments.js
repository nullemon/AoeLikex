// Three more great moments, each with a before, an act and an after, and with its marks on the subject, in the light and on the ground: a house that burns, matchlock men who fire, boats that shoot and sink.
// Pictures: tools/blender/moments/fire3.py, tools/blender/boatlost.py (assets/moments/embers.png, assets/sprites/<boat>_lost.png). Only for the eye: nothing here changes the game, and everything has a fixed upper number.
import { TILE_W, TILE_H, UNITS } from './data.js';
import { freshJson, freshImage, later, owe } from './fresh.js';
import { smoke, holeFire, sheetOf } from './fx.js';

const HW = TILE_W / 2, HH = TILE_H / 2, UP = 39.2, BASE = 'assets/moments/', TWO = Math.PI * 2;
const MAX = { walls: 4, fires: 8, near: 5, lit: 6, pools: 3, sparks: 40, flashes: 14, singes: 24, water: 14, glints: 6 }, NEAR = 2.3; // NEAR: how far from a burning house its light still falls on people, tiles
const rand = (a, b) => a + Math.random() * (b - a), ease = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u)), part = (n) => n - Math.floor(n);
const FORT = /^(wall|gate|tower|fort|bags|trench)/, MEN = new Set(['inf', 'archer', 'villager']); // whom the light of a fire is shown on: people on foot
const LOCK = { far: 0.21, up: 0.62 }, SHOT = 0.305, SWAY = 1.7, SINKS = 3.7, BACK = [0, 0, -.24, -.60, -.72, -.70, -.68, -.68, -.68, -.68, -.68, -.68, -.68, -.44, -.16, 0].map((v) => -v * 1.22); // where the match of a matchlock is; when its picture shows the flame; seconds of one rocking of a boat, and until a broken boat is under water

export class Moments {
  constructor(R, marks) {
    this.R = R; this.M = marks; this.cells = null; this.clear();
    owe(Promise.all([later(4, (m) => freshJson(BASE + 'embers.json', m)), later(4, (m) => freshImage(BASE + 'embers.png', m))])
      .then(([cells, img]) => { this.img = img; this.cells = cells; }, () => { /* the game plays on without them */ }));
  }
  clear() { this.house_ = new WeakMap(); this.glows = new Map(); this.fires = []; this.next = []; this.nearby = new Map(); this.looked = -9; this.flashes = []; this.singes = []; this.shot0 = new WeakMap(); this.swing = new WeakMap(); this.columns = []; this.rings = []; this.glints = []; this.sunk = new WeakMap(); this.built = this.sparks = this.lits = 0; }
  cell(name, n) { const c = this.cells[name] && this.cells[name][n]; return c && { img: this.img, sx: c[0], sy: c[1], sw: c[2], sh: c[3], ax: c[4], ay: c[5], pixel: 2 }; }
  // Is it fire that may be shown here in full? Not on what is holy.
  may(e) { return !!this.cells && !(e.def && e.def.sacred); }
  get rain() { return this.R.weather ? this.R.weather.rain || 0 : 0; }

  // ---------------------------------------------------------------- a house burns
  // spots: where its fires can be; on: those that have caught (js/render.js, burn); pic: its own picture. True when it has been drawn.
  house(ctx, e, spots, on, pic, wet) {
    if (!this.may(e)) return false; const now = this.M.clock, t = performance.now() / 1000, rain = this.rain;
    let q = this.house_.get(e); if (!q) { this.house_.set(e, (q = { at: {}, first: now, hot: 0, last: now })); for (const f of on) if (f.grow > 0.35) q.at[f.k] = now - 9; } // it burnt already when we came to see it
    if (!on.length) { // the first smoke seeps out of the thatch, thin, in several places
      const far = Math.min(1, (0.66 - e.hp / e.maxHp) / 0.05 + 0.45), slow = ease((now - q.first) / 1.5);
      spots.slice(0, 3).forEach(([x, y], k) => smoke(ctx, e.sx + x + (k ? 5 * k : 0), e.sy + y + 4, (k ? 0.55 : 0.92) * wet, t * 0.8, e.id * 7 + k * 5, (k ? 0.8 : 1) * far * slow)); return true;
    }
    let heat = 0; const list = on.sort((a, b) => a.y - b.y);
    for (const f of list) { const age = now - (q.at[f.k] ??= now), c = ease(age / 2.2), g = Math.min(1, f.grow); f.c = c; f.g = g; f.r = f.size * (0.30 + 0.70 * c) * (1 - 0.28 * Math.min(1, rain)); heat += f.size * c * (0.55 + 0.45 * g); } // it takes hold: small at first, then it leaps up
    heat = Math.min(1, heat / 2.4) * (1 - 0.5 * Math.min(1, rain)); q.hot += Math.max(0, Math.min(0.1, now - q.last)) * heat; q.last = now;
    this.shine(ctx, e, list, pic, heat);
    for (const f of list) { smoke(ctx, f.x, f.y - 12 - 10 * f.g * f.c, (0.40 + 0.35 * f.c + 0.55 * f.g * f.c) * f.size * wet, t, f.s, 0.7 + 0.3 * f.g); holeFire(ctx, f.x, f.y, f.r, f.g, t, f.s); }
    if (rain < 0.1) for (const f of list) if (f.c > 0.4) this.fly(ctx, f.x, f.y - 8, f.size, f.s, f.g, now);
    if (this.next.length < MAX.fires) this.next.push({ e, x: e.x, y: e.y, half: e.size / 2, heat, id: e.id, sx: e.sx, sy: e.sy, scorch: Math.min(0.75, q.hot / 7) });
    return true;
  }
  // Sparks: they are born in the flames, rise quickly, drift with the wind and go out.
  fly(ctx, x, y, size, seed, strength, now) {
    for (let k = 0; k < 3 + Math.round(2 * strength) && this.sparks < MAX.sparks; k++) {
      const long = 1.5 + 0.9 * part(k * 0.618 + seed * 0.37), n = now / long + part(seed * 0.731 + k * 0.383), u = part(n), r = part(Math.sin(Math.floor(n) * 12.9 + k * 7.1 + seed) * 4375.5), w = part(r * 97.3), tall = (34 + 44 * r) * size, f = this.cell('spark', Math.min(3, Math.floor(u * 4)) * 4 + Math.floor(w * 4) % 4); if (!f || part(r * 31.7) > 0.8) continue;
      ctx.globalAlpha = Math.min(1, u * 9, (1 - u) * 2.2); this.R.blit(ctx, f, Math.round((x + (w - 0.5) * 22 * size + Math.sin(u * 5 + w * 9) * 4 + u * u * 20) * 2) / 2, Math.round((y - tall * u ** 0.8) * 2) / 2); this.sparks++;
    }
    ctx.globalAlpha = 1;
  }
  // The walls and the roof in the light of its own fire: its picture once more, lit round every flame. It is made when a fire has grown and then only laid over.
  shine(ctx, e, list, pic, heat) {
    if (!pic || !pic.img || !pic.pixel || pic.sw > 900 || pic.sh > 900) return; let g = this.glows.get(e); const H = this.R.k / pic.pixel <= 0.75 ? 0.5 : 1, W = Math.ceil(pic.sw * H), V = Math.ceil(pic.sh * H); /* seen small: made at half the size */ const key = [pic.img === (g && g.of) ? 1 : 0, H, pic.sx, pic.sy, ...list.map((f) => f.k + ':' + Math.round(f.r * 5))].join();
    if (!g || g.key !== key) {
      if (this.built > 0 || (!g && this.glows.size >= MAX.walls)) { if (!g) return; } else {
        this.built++; if (!g) this.glows.set(e, (g = { c: document.createElement('canvas') })); const c = g.c, x = c.getContext('2d'), p = pic.pixel * H, R = this.M.round; if (c.width !== W || c.height !== V) { c.width = W; c.height = V; } else { x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, c.width, c.height); }
        x.globalCompositeOperation = 'lighter'; for (const f of list) { const r = 92 * Math.max(0.5, f.r) * p, cx = (f.x - e.sx) * p + pic.ax * H, cy = (f.y - e.sy) * p + pic.ay * H; x.drawImage(R, cx - r, cy - r * 0.8, r * 2, r * 2); }
        x.globalCompositeOperation = 'multiply'; x.drawImage(pic.img, pic.sx, pic.sy, pic.sw, pic.sh, 0, 0, W, V); x.globalCompositeOperation = 'destination-in'; x.drawImage(pic.img, pic.sx, pic.sy, pic.sw, pic.sh, 0, 0, W, V);
        g.of = pic.img; g.H = H; g.key = [1, ...key.split(',').slice(1)].join();
      }
    }
    g.seen = this.M.clock; const k = g.H; if (g.c.width !== Math.ceil(pic.sw * k) || g.c.height !== Math.ceil(pic.sh * k)) return; ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = Math.min(1, 0.35 + 0.65 * heat); this.R.blit(ctx, { img: g.c, pixel: pic.pixel * k, sx: 0, sy: 0, sw: g.c.width, sh: g.c.height, ax: pic.ax * k, ay: pic.ay * k }, e.sx, e.sy); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  }
  // What the fire leaves. r.burnt: it burnt before it fell. The black ground lies under the heap, the ribs stand in it, the embers glow in them and slowly die.
  size(r) { return Math.max(1, Math.min(4, Math.round(r.size))); }
  burntOut(r) { if (r.burnt === undefined && !r.pitched && r.type !== 'farm' && !FORT.test(r.type)) { const b = this.R.burning.get(r.x + ',' + r.y); if (b && b.n > 0) r.burnt = 1; } return r.burnt === 1 && !!this.cells; }
  black(ctx, r, left) {
    if (!this.burntOut(r)) return; const heat = Math.max(0, 1 - r.t / 15) * 0.8 * (1 - 0.5 * Math.min(1, this.rain)) + 0.16 * Math.exp(-Math.max(0, r.t - 8) / 34); if (heat > 0.03 && this.next.length < MAX.fires) this.next.push({ e: r, x: r.x, y: r.y, half: r.size / 2 - 0.2, heat, id: r.look, sx: r.sx, sy: r.sy, scorch: 0 }); // its light does not go out as it falls
    const s = this.size(r), f = this.cell('scorch' + s, r.look % 2 ? 1 : 0); if (!f) return; ctx.globalAlpha = left * Math.min(1, 0.45 + r.t / 5); this.wide(ctx, f, r.sx, r.sy, r.size / s); ctx.globalAlpha = 1; }
  wide(ctx, f, x, y, k) { const q = k / 2; ctx.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, Math.round(x - f.ax * q), Math.round(y - f.ay * q), f.sw * q, f.sh * q); }
  ribs(ctx, r, left) {
    if (!this.burntOut(r) || r.t < 0.9) return; const s = this.size(r), n = r.look % 2 ? 1 : 0, f = this.cell('ribs' + s, n), g = this.cell('ribglow' + s, n), k = r.size / s; if (!f) return;
    ctx.globalAlpha = left * ease((r.t - 0.9) / 0.6); this.wide(ctx, f, r.sx, r.sy - 2, k);
    const hot = Math.exp(-Math.max(0, r.t - 8) / (this.rain > 0.1 ? 12 : 34)) * (0.93 + 0.07 * Math.sin(this.M.clock * 0.9 + r.x)); if (g && hot > 0.03) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = Math.min(1, hot) * ease((r.t - 0.9) / 0.6); this.wide(ctx, g, r.sx, r.sy - 2, k); ctx.globalCompositeOperation = 'source-over'; } ctx.globalAlpha = 1;
    if (r.t < 12 && this.rain < 0.1) this.fly(ctx, r.sx, r.sy - 6, 0.9 + 0.2 * r.size, r.look * 3 + 1, 1 - r.t / 12, this.M.clock);
  }

  // ---------------------------------------------------------------- matchlock men
  matchlock(e) { return e.kind === 'unit' && e.type === 'matchlockman'; }
  // The gun goes off (js/bits.js, fired): a thin tongue of smoke, a wisp from the pan, and a bank that hangs before the line. More guns at once share it.
  musket(game, u, x, y, up, a) {
    if (!this.cells || !this.M.cells) return false; const M = this.M, cx = Math.cos(a), cy = Math.sin(a), n = M.smoke.length < 30 ? 6 : M.smoke.length < 48 ? 4 : 2, at = M.clock;
    for (let k = 0; k < n; k++) { const s = (k + Math.random()) / n, v = 1.0 + 6.2 * s ** 1.3, w = rand(-0.45, 0.45); M.puff(x + cx * 0.15 * s, y + cy * 0.15 * s, { z: up + rand(-0.03, 0.03), vx: cx * v - cy * w, vy: cy * v + cx * w, vz: rand(-0.1, 0.5), at: at + rand(0, 0.04), life: rand(1.3, 2.6), size: rand(0.30, 0.55), alpha: rand(0.5, 0.75) }); }
    M.puff(u.x + cx * 0.16, u.y + cy * 0.16, { z: 0.78, vz: 0.8, vx: -cx * 0.2, vy: -cy * 0.2, life: rand(0.9, 1.3), size: 0.26, alpha: 0.6 });
    if (M.smoke.length < 60) M.puff(x + cx * 0.5, y + cy * 0.5, { z: up, vx: cx * 1.1, vy: cy * 1.1, vz: 0.15, life: rand(3.4, 4.8), size: rand(0.95, 1.3), alpha: 0.42 });
    const i = Math.floor(x), j = Math.floor(y), map = game.map; if (map.inside(i, j) && map.floor(map.idx(i, j)) < 2) { const px = x + cx * 0.35, py = y + cy * 0.35, old = this.singes.find((s) => Math.abs(s.x - px) + Math.abs(s.y - py) < 0.4); if (old) old.at = at; else { if (this.singes.length >= MAX.singes) this.singes.shift(); this.singes.push({ x: px, y: py, at, born: at, k: Math.floor(Math.random() * 3) }); } }
    return true;
  }
  spark(u, list, now) { // the picture shows the flame: light on himself, on the man beside him, and before his feet
    const a = u.dir * Math.PI / 4, l = { x: u.x + Math.cos(a) * 0.72, y: u.y + Math.sin(a) * 0.72, z: 0.70, size: 0.46, at: now, on: new Set([u]) }; let best = null, bd = 1.35;
    for (const e of list) if (e !== u && e.kind === 'unit' && e.def && !e.def.boat) { const d = Math.hypot(e.x - u.x, e.y - u.y); if (d < bd) { bd = d; best = e; } } if (best) l.on.add(best);
    if (this.flashes.length >= MAX.flashes) this.flashes.shift(); this.flashes.push(l);
  }
  bright(l) { if (l.steady !== undefined) return l.steady; const t = this.M.clock - l.at; return t < 0 ? 0 : t < 0.07 ? 1 : Math.exp(-(t - 0.07) / 0.045); }
  // After the picture f of a man: the match that glows while he aims, the light of the shots, the light of a burning house.
  man(ctx, e, f) {
    if (!this.cells || !this.M.cells) return;
    if (this.matchlock(e) && e.anim === 'attack' && e.animT < SHOT) { const a = e.dir * Math.PI / 4, k = 0.35 + 0.65 * ease(e.animT / 0.22), x = e.sx + (Math.cos(a) - Math.sin(a)) * LOCK.far * HW, y = e.sy + (Math.cos(a) + Math.sin(a)) * LOCK.far * HH - LOCK.up * UP, r = 9; ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = k * 0.75; ctx.drawImage(this.M.round, x - r, y - r, r * 2, r * 2); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; }
    for (let n = this.flashes.length - 1; n >= 0; n--) { const l = this.flashes[n]; if (!l.on.has(e)) continue; const k = this.bright(l); if (k > 0.12 && this.lits < MAX.lit) { this.lits++; this.M.lit(ctx, e, f, 0, [l], k * 1.25); } break; } // one light on each man, and in a great volley only on some
    const near = this.nearby.get(e); if (near) this.M.lit(ctx, e, f, 0, [near], near.steady);
  }

  // The great siege gun stands thrown back in its own pictures while it is loaded (BACK: how far, in tiles; tools/blender/siege_siegegun.py, ROLL). Is it ordered away then, it does not leap to where its wheels stand
  // in the pictures of rest: it rolls there from where it stood. Only the picture. q: its gait (js/render.js). True while it rolls.
  rollHome(e, q, now) {
    const t = e.animT, b = e.anim !== 'attack' ? 0 : BACK[t < 1.28 ? Math.floor(t / 1.28 * 8) : t < 7.28 ? 8 + Math.floor((t - 1.28) / 6 * 8) : 15], was = q.back || 0;
    if (was - b > 0.45) { const h = q.face * Math.PI / 4; q.roll = { x: -Math.cos(h) * (was - b), y: -Math.sin(h) * (was - b), long: was - b, at: now, T: 0.35 + 1.5 * (was - b) }; } if (b) q.face = e.dir; q.back = b;
    const r = q.roll; if (!r) return false; const u = (now - r.at) / r.T; if (u < 0 || u >= 1) { q.roll = null; return false; } const k = 1 - ease(u); r.d = r.long * (1 - k); e.sx += (r.x - r.y) * k * HW; e.sy += (r.x + r.y) * k * HH; return true;
  }

  // ---------------------------------------------------------------- boats
  // A boat fires (a: which way), or is hit (small): it rocks, gently, and comes to rest.
  rock(u, a, k = 1) { const q = this.swing.get(u), now = this.M.clock; if (q && now - q.at < 0.5 && q.k >= k) return; this.swing.set(u, { at: now, a, k }); if (k >= 1 && this.cells) for (const [far, size, late] of [[u.def.arc === 4 ? u.def.beam * 0.6 : u.def.long * 0.5, 0.8, 0], [0, 1.4, 0.35]]) this.ring(u.x + Math.cos(a) * far, u.y + Math.sin(a) * far, size, late); }
  // How its picture leans at this moment, or null: along the hull it pitches, across it it rolls.
  lean(u) {
    const q = this.swing.get(u); if (!q) return null; const t = this.M.clock - q.at, k = q.k * Math.exp(-Math.max(0, t) / 1.15); if (t < 0 || k < 0.04) { this.swing.delete(u); return null; }
    const s = Math.sin(t * TWO / SWAY) * k, h = u.dir * Math.PI / 4, along = Math.cos(q.a - h), across = Math.sin(q.a - h), hx = Math.cos(h) - Math.sin(h), px = -Math.sin(h) - Math.cos(h), big = u.def.long > 6.5 ? 0.6 : 1, back = Math.exp(-t / 0.35) * Math.min(1, t / 0.07) * 2.2 * q.k; // hx: how much of its length lies across the picture; px: how much of its breadth
    return { pitch: -0.034 * s * along * hx * big, roll: -0.038 * s * across * px * big + 0.006 * s, x: -(Math.cos(q.a) - Math.sin(q.a)) * back, y: -(Math.cos(q.a) + Math.sin(q.a)) * back / 2 + Math.abs(along) * (1 - Math.abs(hx) / 1.42) * s * 1.2 };
  }
  glint(x, y, z, size) { if (this.glints.length >= MAX.glints) this.glints.shift(); this.glints.push({ x, y, z, size, at: this.M.clock, k: Math.floor(Math.random() * 3) }); }
  ring(x, y, size, late = 0) { if (this.rings.length >= MAX.water) this.rings.shift(); this.rings.push({ x, y, size, at: this.M.clock + late }); }
  hull(x, y) { const g = this.R.game; if (!g) return false; for (const e of g.ents) if (e.def && e.def.boat && !e.dead && Math.abs(e.x - x) + Math.abs(e.y - y) < 9) { const h = e.dir * Math.PI / 4, c = Math.cos(h), s = Math.sin(h), X = e.x - x, Y = e.y - y; if (Math.abs(X * c + Y * s) < e.def.long / 2 && Math.abs(Y * c - X * s) < e.def.beam / 2 + 0.3) return true; } return false; } // is that place on board of a boat?
  // A great ball falls into the water: a column, spray, rings.
  water(x, y, size = 1) {
    if (!this.cells || !this.cells.column || this.hull(x, y)) return false; if (this.columns.length >= MAX.water) this.columns.shift(); this.columns.push({ x, y, size, at: this.M.clock }); this.ring(x, y, size, 0.08);
    for (let k = 0; k < 5; k++) this.M.puff(x + rand(-0.1, 0.1), y + rand(-0.1, 0.1), { z: rand(0.1, 0.5) * size, vz: rand(1.2, 3) * size, vx: rand(-0.3, 0.3), vy: rand(-0.3, 0.3), drag: 2.6, at: this.M.clock + rand(0.04, 0.14), life: rand(0.7, 1.1), size: rand(0.35, 0.6) * size, alpha: 0.34 }); return true;
  }
  // A boat is lost (js/boatview.js, goingDown): she leans, breaks amidships, and bow and stern go down. False: no pictures of it.
  // name: her pictures, furled: whether her sails were furled. A small boat (the Fishing Boat) does not break: she fills and tips over.
  lost(ctx, c, sx, sy, name, furled) {
    const S = this.R.sprites, long = UNITS[c.type].long, far = long < 4 ? 0.8 : long > 6.5 ? 2.5 : 1.7; if (!this.cells || !S.man.units[name]) return false; const there = S.there(name), t = c.t, lean = 0.75; if (!there && t < 0.1) return false;
    let q = this.sunk.get(c); if (!q) { this.sunk.set(c, (q = {})); if (t > 1) q.crack = q.end = 1; } const a = c.dir * Math.PI / 4;
    if (t > lean && !q.crack) { q.crack = 1; if (long < 4) this.ring(c.x, c.y, 0.9, 0.2); else this.water(c.x - Math.cos(a) * 0.4, c.y - Math.sin(a) * 0.4, 0.75); if (long >= 4) this.ring(c.x, c.y, 1.5, 0.2); }
    if (t > SINKS - 0.5 && !q.end) { q.end = 1; for (const s of [1, -1]) this.ring(c.x + Math.cos(a) * far * s, c.y + Math.sin(a) * far * s, long < 4 ? 0.7 : 1.1, s > 0 ? 0 : 0.25); }
    if (t >= SINKS + 0.3) return true; const pic = (n, i, m) => S.unitFrame(n, c.owner, c.dir, 'die', ((i + 0.5) / m) * 0.5, undefined, c), put = (f, k = 1) => { if (f) { ctx.globalAlpha = k; this.R.blit(ctx, f, sx, sy); ctx.globalAlpha = 1; } };
    if (t < lean) { const u = ease(t / lean), side = Math.cos(a) + Math.sin(a) > 0 ? 1 : -1; ctx.save(); ctx.transform(1, 0, -side * 0.10 * u, 1, side * 0.10 * u * sy, u * 3); put(furled ? S.unitFrame(c.type, c.owner, c.dir, 'idle', 0, undefined, c) : pic(c.type, 0, S.man.units[c.type].anims.die[1])); ctx.restore(); return true; }
    const n = S.man.units[name].anims.die[1], v = ((t - lean) / (SINKS - lean)) ** 0.9 * n, i = Math.min(n - 1, Math.floor(v)), g = v - i, f = pic(name, i, n); if (!f) return !!there; ctx.save(); if (i < n - 1) ctx.translate(0, g * 3);
    put(f, i === n - 1 ? Math.max(0, 1 - Math.max(0, g - 0.3) * 1.4) : 1); if (i < n - 1 && g > 0.45) { ctx.translate(0, -3); put(pic(name, i + 1, n), (g - 0.45) / 0.55); } ctx.restore(); return true;
  }

  // ---------------------------------------------------------------- one frame
  update(game, list) {
    if (this.game !== game) { this.clear(); this.game = game; } const now = this.M.clock; this.fires = this.next; this.next = []; this.built = this.sparks = this.lits = 0; if (!this.cells) return;
    for (const [e, g] of this.glows) if (now - g.seen > 3 || now < g.seen) this.glows.delete(e);
    for (const k of ['flashes', 'columns', 'rings', 'glints']) if (this[k].length) { const long = { flashes: 0.4, columns: 1.25, rings: 3, glints: 0.6 }[k]; this[k] = this[k].filter((l) => now - l.at < long); }
    if (this.singes.length && now - this.singes[0].at > 60) this.singes.shift();
    for (const e of list) if (this.matchlock(e) && e.anim === 'attack' && e.animT >= SHOT && e.animT < SHOT + 0.12 && !(now - this.shot0.get(e) < 1) && game.visibleAt(e.x, e.y)) { this.shot0.set(e, now); this.spark(e, list, now); }
    if (!this.fires.length) { if (this.nearby.size) this.nearby.clear(); return; }
    if (now - this.looked > 0.4 || now < this.looked) { // who stands near a fire: the nearest, looked for now and then
      this.looked = now; const near = []; for (const e of list) if (e.kind === 'unit' && e.def && MEN.has(e.def.cls) && !e.swim) for (const b of this.fires) { const d = this.away(b, e); if (d < NEAR) near.push([d, e, b.e]); }
      this.nearby.clear(); for (const [, e, b] of near.sort((a, b) => a[0] - b[0])) { if (this.nearby.size >= MAX.near) break; if (!this.nearby.has(e)) this.nearby.set(e, { of: b, size: 1, z: 0.9, x: 0, y: 0, steady: 0, on: new Set([e]) }); }
    }
    for (const [e, l] of this.nearby) { const b = this.fires.find((q) => q.e === l.of); if (!b) { l.steady = 0; continue; } const h = b.half; l.x = Math.max(b.x - h, Math.min(b.x + h, e.x)); l.y = Math.max(b.y - h, Math.min(b.y + h, e.y)); l.x += (b.x - l.x) * 0.3; l.y += (b.y - l.y) * 0.3; l.steady = b.heat * 1.1 * (1 - this.away(b, e) / NEAR); }
  }
  away(b, e) { return Math.hypot(Math.max(0, Math.abs(e.x - b.x) - b.half), Math.max(0, Math.abs(e.y - b.y) - b.half)); }
  // Under everything that stands: black earth round a burning house, its light on the land, singed grass, light and rings on the water.
  ground(ctx, game) {
    if (!this.cells || !this.M.cells) return; const M = this.M, now = M.clock, R = this.R;
    for (const b of this.fires) if (b.scorch > 0.03 && b.e.def && !b.e.pitched && !FORT.test(b.e.type)) { const s = this.size(b.e), f = this.cell('scorch' + s, (b.e.look ?? b.e.id) % 2 ? 1 : 0); ctx.globalAlpha = b.scorch; if (f) this.wide(ctx, f, b.sx, b.sy, b.e.size / s); }
    for (const s of this.singes) { const x = (s.x - s.y) * HW, y = (s.x + s.y) * HH; if (!M.seen(x, y) || !game.visibleAt(s.x, s.y)) continue; const t = now - s.at; ctx.globalAlpha = Math.max(0, Math.min(1, (now - s.born) * 6, (60 - t) / 15)); R.blit(ctx, this.cell('singe', s.k), x, y); const h = Math.exp(-t / 1.6); if (h > 0.05) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = h; R.blit(ctx, this.cell('singeglow', s.k), x, y); ctx.globalCompositeOperation = 'source-over'; } }
    const rs = sheetOf('rings'); if (rs) for (const r of this.rings) { const u = (now - r.at) / 2.8; if (u < 0 || u >= 1 || !game.visibleAt(r.x, r.y)) continue; const x = (r.x - r.y) * HW, y = (r.x + r.y) * HH; if (!M.seen(x, y)) continue; const i = Math.min(rs.n - 1, Math.floor(u * rs.n)), q = r.size / rs.pixel; ctx.globalAlpha = Math.min(1, (1 - u) * 2); ctx.drawImage(rs.img, (i % rs.cols) * rs.w, Math.floor(i / rs.cols) * rs.h, rs.w, rs.h, Math.round(x - rs.ax * q), Math.round(y - rs.ay * q), rs.w * q, rs.h * q); }
    if (this.fires.length || this.flashes.length || this.glints.length) {
      ctx.globalCompositeOperation = 'lighter'; const P = M.pool, pool = (x, y, k, a) => { ctx.globalAlpha = Math.min(1, a); ctx.drawImage(P, x - P.width * k / 2, y - P.height * k / 2, P.width * k, P.height * k); };
      let n = 0; for (const b of this.fires) if (b.heat > 0.03 && n++ < MAX.pools) pool(b.sx, b.sy, (b.half * 2 + 1.7) * 0.34, b.heat * 0.85 * (1 + 0.04 * Math.sin(now * 0.9 + b.id)));
      for (const l of this.flashes.slice(-5)) { const k = this.bright(l); if (k > 0.12) pool((l.x - l.y) * HW, (l.x + l.y) * HH, 0.36, k * 0.42 / (1 + 0.28 * Math.min(6, this.flashes.length - 1))); }
      for (const g of this.glints) { const t = now - g.at, k = t < 0.09 ? 1 : Math.exp(-(t - 0.09) / 0.11), f = this.cell('glint', g.k); if (k > 0.05 && f) { ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = k * 0.95; this.wide(ctx, f, (g.x - g.y) * HW, (g.x + g.y) * HH + g.z * UP * 0.5, g.size); } }
      ctx.globalCompositeOperation = 'source-over';
    }
    ctx.globalAlpha = 1;
  }
  sights(game, out) {
    if (!this.cells) return; const now = this.M.clock;
    for (const c of this.columns) { const i = Math.floor((now - c.at) * 11.5), f = i >= 0 && this.cell('column', i), sx = (c.x - c.y) * HW, sy = (c.x + c.y) * HH; if (f && this.M.seen(sx, sy) && game.visibleAt(c.x, c.y)) out.push({ sx, sy: sy + 2, paint: (ctx) => this.wide(ctx, f, sx, sy, c.size) }); }
    for (const l of this.flashes) { const k = this.bright(l); if (k < 0.12) continue; const sx = (l.x - l.y) * HW, sy = (l.x + l.y) * HH; out.push({ sx, sy: sy + 6, paint: (ctx) => { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = k * 0.6; ctx.drawImage(this.M.round, sx - 30, sy - l.z * UP - 30, 60, 60); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; } }); }
  }
}
