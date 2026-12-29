// The weather: clouds gather, wind, light rain, the monsoon, now and then a storm far off, then sun and slow drying. It is seen on the land, the houses and the
// trees, never over the people. Only for the eye: nothing here writes to the game or draws from its random numbers. The course is worked out from the
// seed and the clock alone, so a saved game finds the same sky again. Wet earth and puddles: js/puddles.js. Pictures: tools/blender/weather.py, and tools/blender/soak.py for the wet houses.
// For others: wet, pool, rain, wind, cloud, storm (0 to 1), and onThunder(far, delay). A battle says `weather: 'fair' | 'hot' | 'haze' | 'monsoon'`, or gives storm(g).
import { TILE_W, TILE_H } from './data.js';
import { T_WATER, mulberry32 } from './map.js';
import { groundFields } from './ground.js';
import { dust } from './fx.js';
import { Puddles } from './puddles.js';
import { freshJson, freshImage, stamped, later, owe } from './fresh.js';

const HW = TILE_W / 2, HH = TILE_H / 2, BASE = 'assets/sprites/', PX = 2, GO = 420; // sprite pixels to a map pixel; how fast what falls from a roof gains speed
const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), mix = (a, b, u) => a + (b - a) * u;
const chance = (a, b = 0) => { let h = Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

// ---------------------------------------------------------------- the course of the weather
// A list of moments [seconds, cloud, wind, rain, storm]; between them everything changes evenly.
export class Sky {
  constructor(seed, kind = 'open') {
    this.kind = kind; this.rnd = mulberry32((seed ^ 0x3a1f77) >>> 0); if (kind === 'fair' && this.rnd() < 0.5) this.kind = 'open'; /* every second fair day brings a rain after all, sooner or later */ this.keys = [[0, 0.22, 0.18, 0, 0]]; this.n = 0; this.at0 = 0; this.back();
  }
  any(a, b) { return a + this.rnd() * (b - a); }
  add(dt, cloud, wind, rain = 0, storm = 0) { this.keys.push([this.keys[this.keys.length - 1][0] + dt, cloud, wind, rain, storm]); }
  // One more turn of the weather: a dry time of 13 to 27 minutes (the first is of any length from 4 to 33, never the same: the owner's wish, no rain when a battle has only begun), then a rain of 7 to 15 (the owner, 27 December), that breathes: light rain, steady rain, heavy showers, now
  // and then the heart of a storm. Nothing begins or ends at once. In the monsoon chapters it rains nearly all the time.
  spell() {
    const a = (p, q) => this.any(p, q), first = this.n++ === 0, wet = this.kind === 'monsoon', open = first && [[4, 7], [8, 12], [12, 17], [24, 33]][Math.floor(this.rnd() * (wet ? 3 : 4))];
    for (let left = 60 * (first ? a(...open) : wet ? a(2, 4) : a(12, 25)); left > 0;) {
      const d = Math.min(left, a(45, 110)); left -= d;
      if (!wet && this.rnd() < 0.16) this.add(d, a(0.62, 0.82), a(0.35, 0.55)); else this.add(d, wet ? a(0.45, 0.75) : a(0.12, 0.42), a(0.10, 0.34)); // sometimes clouds pass and it stays dry
    }
    this.add(70, 0.75, 0.4); this.add(35, 0.95, a(0.7, 0.9)); this.add(30, 1, 0.6, 0.08); this.add(45, 1, 0.45, 0.22); // the gust before the rain, then the first drops
    let left = 60 * a(5.7, 13), was = 1, storms = 0; // and half a minute to come and to go
    while (left > 0) {
      const r = this.rnd(), kind = left < 150 ? 0 : was === 2 && storms < 2 && r < 0.45 ? 3 : r < 0.24 ? 0 : r < 0.66 ? 1 : 2, d = Math.min(Math.max(60, left), kind === 0 ? a(70, 150) : kind === 1 ? a(90, 210) : kind === 2 ? a(80, 170) : a(170, 320)); left -= d; was = kind;
      if (kind === 3) { storms++; this.add(40, 1, 0.9, 0.95, 0.8); this.add(d - 80, 1, a(0.8, 0.95), a(0.9, 1), 1); this.add(40, 1, 0.65, 0.75, 0); continue; }
      const m = [[0.32, 0.42, 0.25, 0.4], /* never so little that it looks as if it had stopped */ [0.42, 0.6, 0.35, 0.55], [0.75, 0.92, 0.5, 0.72]][kind], n = Math.max(1, Math.round(d / 55)); for (let k = 0; k < n; k++) this.add(d / n, kind ? 1 : a(0.85, 0.95), a(m[2], m[3]), a(m[0], m[1]));
    }
    this.add(40, 0.9, 0.3, 0.15); this.add(45, 0.7, 0.25, 0); this.add(80, 0.28, 0.2);
  }
  at(t) {
    if (this.kind === 'hot') { const g = 0.5 + 0.5 * Math.sin(t * 0.19) * Math.sin(t * 0.071 + 2); return [0.04, 0.40 + 0.38 * g, 0, 0]; }
    if (this.kind === 'haze') return [0.12, 0.10, 0, 0];
    if (this.kind === 'fair') return [0.24 + 0.10 * Math.sin(t * 0.021), 0.20 + 0.12 * Math.sin(t * 0.033 + 1), 0, 0];
    const K = this.keys; while (K[K.length - 1][0] <= t) this.spell();
    if (!(K[this.at0][0] <= t)) this.at0 = 0; while (K[this.at0 + 1][0] <= t) this.at0++;
    const a = K[this.at0], b = K[this.at0 + 1], u = (t - a[0]) / (b[0] - a[0]); return [1, 2, 3, 4].map((k) => mix(a[k], b[k], u));
  }
  // What the rain leaves: wet walls and earth, water on the roofs, puddles. Added up second by second from the beginning.
  back(full = 0) { this.sum = { t: 0, wet: full, pool: full, run: full }; }
  water(t, at = (s) => this.at(s)) {
    const s = this.sum; if (t < s.t - 1) this.back(this.full);
    while (this.sum.t + 1 <= t) {
      const q = this.sum, [cloud, wind, rain] = at(q.t), dry = clamp(1 - rain * 4) * (1.15 - 0.5 * cloud + 0.3 * wind); q.t += 1;
      q.wet = clamp(q.wet + rain / 16 - dry / 210); q.pool = clamp(q.pool + Math.max(0, rain - 0.12) / 130 - dry / 480); q.run = clamp(q.run + (rain > q.run ? (rain - q.run) / 9 : -(q.run - rain) / 60 - 0.0012));
    }
    return this.sum;
  }
  // Far lightning: every one to two minutes, never as soon as the storm begins. Returns [when, how far] or null.
  glow(t) { const n = Math.floor(t / 90), at = n * 90 + 8 + chance(n, 5) * 34; return t >= at && t < at + 3 && this.now(at)[3] > 0.45 && this.now(Math.max(0, at - 25))[3] > 0.45 ? [at, 0.3 + 0.7 * chance(n, 9)] : null; }
  now(t) { return this.at(t); }
}

// ---------------------------------------------------------------- what is seen of it
const TAN = [0.052, 0.21, 0.445], FALL = 0.26, SPLASH = 0.30, HIGH = 170, CELL = 16; // seconds a drop is seen falling and splashing; map pixels it falls; the grid that keeps rain off the people
export class Weather {
  constructor(renderer) {
    this.R = renderer; this.drops = []; this.gusts = []; this.films = new Map(); this.soft = new WeakMap(); this.trees = new Map(); this.q = 1; this.t = 0; this.flap = 0; this.drift = Math.random() * 2000; this.zero();
    try { this.off = localStorage.getItem('age-of-india-weather') === 'off'; } catch (e) { this.off = false; }
    const still = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)'); this.still = () => !!still && still.matches;
    const get = (n) => later(4, (more) => freshJson(BASE + n, more)).catch(() => null), pic = (n) => later(4, (more) => freshImage(BASE + n, more)).catch(() => null);
    owe(Promise.all([get('weather.json'), pic('weather.png'), pic('weather_cloud.png'), pic('weather_damp.png'), pic('weather_mirror.png'), get('wet.json')]).then(([cells, img, cloud, damp, mirror, films]) => { if (cells && img) { this.cells = cells; this.img = img; } this.cloudPic = cloud; this.dampPic = damp; if (damp && mirror) this.pools = new Puddles(mirror, damp); this.runs = films || {}; }));
  }
  zero() { this.wet = this.pool = this.rain = this.wind = this.cloud = this.storm = this.run = this.haze = this.heat = this.light = 0; }
  set(on) { this.off = !on; this.zero(); this.drops.length = this.gusts.length = 0; try { localStorage.setItem('age-of-india-weather', on ? 'on' : 'off'); } catch (e) { /* storage unavailable */ } }

  begin(game) {
    const m = game.mission; this.game = game; this.drops.length = this.gusts.length = 0; this.zero();
    this.sky = new Sky(game.seed || 1, m ? (m.weather || 'fair') : 'open');
    if (m && m.storm) { // a battle with rain of its own: what fell before it began has already soaked the land
      const then = Object.create(game); this.sky.at = (t) => { then.time = t; const k = clamp(m.storm(then)); return [Math.max(0.3, Math.min(1, k * 1.6)), 0.25 + 0.6 * k, k, k > 0.6 ? (k - 0.6) / 0.4 : 0]; };
      if (this.sky.at(0)[2] > 0.5) { this.sky.full = 1; this.sky.back(1); }
    }
    this.update(0, game);
  }
  // Once for each picture while the game runs.
  update(dt, game) {
    if (this.off) return; if (game !== this.game) { this.begin(game); return; }
    this.t += dt; this.step = dt; if (this.t > (this.tidy || 0)) { this.tidy = this.t + 5; for (const [n, w] of this.films) if (w.img && this.t - w.used > (this.dim < 0.04 ? 60 : 180)) this.films.delete(n); } // films of houses that are dry, gone or of an age gone by
    const t = game.time, [cloud, wind, rain, storm] = this.forced || this.sky.at(t), w = this.forced ? this.soaked : this.sky.water(t), ease = (a, b, k) => a + (b - a) * Math.min(1, dt * k || 1);
    this.cloud = cloud; this.rain = rain < 0.01 ? 0 : rain; this.storm = storm; this.wind = clamp(wind + 0.12 * wind * Math.sin(this.t * 0.9) * Math.sin(this.t * 0.37 + 1)); this.haze = this.sky.kind === 'haze' ? 1 : 0; this.heat = this.sky.kind === 'hot' ? 1 : 0;
    this.wet = ease(this.wet, w.wet, 3); this.pool = ease(this.pool, w.pool, 3); this.run = ease(this.run, w.run, 3);
    this.flap += dt * (this.wind - 0.2) * 1.5; this.drift += dt * (9 + 26 * this.wind);
    // Two soft pulses that melt into each other, about a second in all; nothing at all where the system asks for less movement.
    const g = this.sky.glow(t), age = g ? t - g[0] : 9, pulse = (at, up, down) => (age < at ? 0 : age < at + up ? (age - at) / up : clamp(1 - (age - at - up) / down) ** 2); this.light = g && !this.still() ? Math.max(0.7 * pulse(0, 0.14, 0.7), pulse(0.42, 0.18, 1.5)) * (1.2 - 0.6 * g[1]) : 0;
    if (g && this.told !== g[0]) { this.told = g[0]; if (this.onThunder) this.onThunder(g[1], 1 + g[1] * 4); }
  }
  // The low sun after the rain, for a while: wet ground and puddles gleam.
  get low() { return this.rain > 0.02 ? 0 : clamp(1.5 - this.cloud * 1.7) * clamp(this.pool * 4) * clamp(this.wet * 3); }
  // How much darker wet and clouded things are.
  get dim() { return Math.max(this.wet, 0.35 * clamp(this.cloud * 2 - 1)); }

  // Fewer drops as soon as pictures take too long.
  pace() {
    const now = performance.now(), d = now - (this.last || now); this.last = now; if (d <= 0 || d > 400) return;
    this.slow = (this.slow || 16) * 0.95 + d * 0.05; if (this.rain + this.wet > 0.05) this.q = clamp(this.q + (this.slow > 29 ? -0.012 : this.slow < 21 ? 0.004 : 0), 0.3, 1);
  }
  put(ctx, name, n, x, y, alpha = 1, size = 1) {
    const c = this.cells[name][n], k = size / PX; if (alpha !== 1) ctx.globalAlpha = alpha; ctx.drawImage(this.img, c[0], c[1], c[2], c[3], x - c[4] * k, y - c[5] * k, c[2] * k, c[3] * k); if (alpha !== 1) ctx.globalAlpha = 1;
  }

  // ---------------------------------------------------------------- on the land, under everything that stands on it
  under(ctx, game, left, right, top, bottom) {
    this.pace(); if (this.off || game !== this.game) return;
    const w = right - left, h = bottom - top, was = ctx.imageSmoothingEnabled; this.view = [left, right, top, bottom];
    // Never more than one or two layers over the whole view: phones pay for every one. In the rain the wet earth carries the grey of the sky as well.
    const cover = clamp(0.12 + 0.18 * this.cloud) * (this.heat ? 0.4 : 1) * clamp(1.15 - 1.3 * this.wet);
    if (this.cloudPic && this.q > 0.45 && cover > 0.02) { // shadows of clouds, joined into one grey in the rain
      const W = this.cloudPic.width * 8, H = this.cloudPic.height * 8, dx = this.drift % W, dy = (this.drift * 0.22) % H; ctx.globalAlpha = cover; ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'low';
      for (let y = Math.floor((top - dy) / H) * H + dy; y < bottom; y += H) for (let x = Math.floor((left - dx) / W) * W + dx; x < right; x += W) { // only the part in view
        const x0 = Math.max(x, left), y0 = Math.max(y, top), x1 = Math.min(x + W, right), y1 = Math.min(y + H, bottom); if (x1 > x0 && y1 > y0) ctx.drawImage(this.cloudPic, (x0 - x) / 8, (y0 - y) / 8, (x1 - x0) / 8, (y1 - y0) / 8, x0, y0, x1 - x0, y1 - y0);
      }
      ctx.imageSmoothingQuality = 'medium';
    }
    ctx.imageSmoothingEnabled = false; const lvl = Math.min(7, Math.ceil(this.wet * 7 - 0.05)), gloom = 0.09 * clamp(this.cloud * 2 - 1) * clamp(1 - 1.2 * this.wet);
    if (gloom > 0.01) { ctx.globalAlpha = gloom; ctx.fillStyle = '#18243c'; ctx.fillRect(left, top, w, h); }
    if (this.pools && (lvl > 0 || this.pool > 0.03)) { ctx.globalAlpha = 1; this.pools.draw(ctx, game.map, this.view, { wet: this.wet, pool: this.pool > 0.03 ? this.pool : 0, sun: this.low, storm: this.storm, light: this.light, drift: 0, /* what a puddle mirrors stands still (the owner, 27 December) */ rest: this.q > 0.5 ? 3 : 15, plain: lvl > 0 ? this.damp(ctx, lvl) : null, stands: this.stood || [], ms: this.ms }); }
    this.stood = this.stands; this.stands = [];
    if (this.haze) { ctx.globalAlpha = 0.13; ctx.fillStyle = '#d8d4c8'; ctx.fillRect(left, top, w, h); }
    if (this.light > 0.01) { ctx.globalAlpha = 0.10 * this.light; ctx.fillStyle = '#c8d6f0'; ctx.fillRect(left, top, w, h); }
    ctx.globalAlpha = 1;
    if (this.cells) {
      for (const [x, y, id] of this.steps || []) this.put(ctx, 'ring', Math.floor((this.t * 2.2 + id * 0.37) % 1 * 7), x, y, 0.6, 1.1); this.steps = []; // rings about the feet of whoever walks through
      if (this.rain && this.R.cam.zoom > 0.45) { if (this.q > 0.36) this.patter(ctx, game, w, h); if (this.q > 0.5) this.veil(ctx, w, h); } // the far rain goes first when pictures are slow, then the small splashes
    }
    this.blow(ctx, game, left, right, top, bottom); ctx.imageSmoothingEnabled = was;
  }
  // Darker earth, in spots at first; the hollows of the picture dry last.
  damp(ctx, lvl) {
    const all = this.damps = this.damps || []; if (all[lvl]) return all[lvl];
    const { width: w, height: h } = this.dampPic, c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.drawImage(this.dampPic, 0, 0); const id = x.getImageData(0, 0, w, h), d = id.data, full = lvl / 7;
    for (let i = 0; i < d.length; i += 4) { const p = i / 4, low = d[i] / 255, e = ((p % w) * 7 + Math.floor(p / w) * 5) % 4 / 4 - 0.4, a = clamp((full * 1.55 - low) * 2.4 + e * 0.35) * (0.09 + 0.11 * full + 0.05 * (0.5 - low)); d[i] = 26; d[i + 1] = 24; d[i + 2] = 32; d[i + 3] = Math.round(a * 32) * 8; }
    x.putImageData(id, 0, 0); return (all[lvl] = ctx.createPattern(c, 'repeat'));
  }

  // Many small splashes on the ground and rings on standing water, wherever drops too fine to follow come down.
  patter(ctx, game, w, h) {
    const [left, , top] = this.view, S = this.pats = this.pats || [], most = Math.round(Math.min(330, w * h / 3200) * (0.32 + 0.68 * this.rain) * this.q * (this.still() ? 0.3 : 1)), map = game.map, N = map.size;
    while (S.length < most) S.push({ x: 0, y: 0, t: -Math.random() * 0.4, on: 0 }); S.length = most;
    for (const d of S) {
      d.t += this.step || 0; if (d.t >= 0.34 || !d.on || d.x < left - 9 || d.x > left + w + 9 || d.y < top - 9 || d.y > top + h + 9) {
        d.x = left + Math.random() * w; d.y = top + Math.random() * h; d.t = -Math.random() * 0.12; d.v = Math.floor(Math.random() * 3); const i = Math.floor((d.y / HH + d.x / HW) / 2), j = Math.floor((d.y / HH - d.x / HW) / 2);
        d.on = !map.inside(i, j) || Math.random() > this.gust(d.x, d.y) * 1.3 ? 3 : map.floor(j * N + i) >= T_WATER || (this.pool > 0.03 && this.pools && this.pools.at(d.x, d.y)) ? 1 : 2;
      }
      if (d.t < 0 || d.on === 3) continue; const u = d.t / 0.341;
      if (d.on === 1) this.put(ctx, 'ring', Math.floor(u * 7), d.x, d.y, 0.42, 0.72); else this.put(ctx, 'tick', d.v % 2 * 3 + Math.floor(u * 3), d.x, d.y, 0.44, 0.8);
    }
  }
  // The rain comes in gusts that cross the land: 0.35 to 1.
  gust(x, y) { return 0.68 + 0.32 * Math.sin(x / 170 + y / 330 - this.t * 2.1 + Math.sin(y / 140 + this.t * 0.4)); }
  get slant() { return this.wind < 0.45 ? 0 : this.wind < 0.75 ? 1 : 2; }
  // The far rain, behind everything that stands: little flights of fine streaks, put together from the same drops.
  flight(slant, long) {
    const key = slant * 3 + long, all = this.flights = this.flights || []; if (all[key]) return all[key];
    const c = document.createElement('canvas'), x = c.getContext('2d'), m = this.cells['drop' + slant][long], k = 0.8; c.width = 110 * 3; c.height = 130;
    for (let v = 0; v < 3; v++) for (let n = 0; n < 9; n++) { x.globalAlpha = 0.45 + 0.55 * chance(n, v); x.drawImage(this.img, m[0], m[1], m[2], m[3], Math.round(v * 110 + 4 + chance(n, v + 9) * 84), Math.round(2 + (n + chance(n, v + 19) * 0.9) * 10.4), Math.max(2, m[2] * k), m[3] * k); }
    return (all[key] = c);
  }
  veil(ctx, w, h) {
    const [left, , top] = this.view, S = this.far = this.far || [], most = Math.round(Math.min(260, w * h / 4200) * (0.32 + 0.68 * this.rain) * this.q * (this.still() ? 0.1 : 1)), c = this.flight(this.slant, this.rain < 0.35 ? 0 : this.rain < 0.75 ? 1 : 2), tan = TAN[this.slant];
    while (S.length < most) S.push({ x: Math.random(), y: Math.random(), t: Math.random() * 0.3, v: Math.floor(Math.random() * 3) }); S.length = most;
    const base = 0.50 + 0.25 * this.rain;
    for (const d of S) {
      d.t += this.step || 0; if (d.t > 0.3) { d.t %= 0.3; d.x = Math.random(); d.y = Math.random(); } const fall = (d.t / 0.3 - 0.5) * 125, x = left + d.x * w, y = top + d.y * h; // map pixels
      ctx.globalAlpha = base * this.gust(x, y) * Math.min(1, 4 * Math.min(d.t, 0.3 - d.t) / 0.3 + 0.2); ctx.drawImage(c, d.v * 110, 0, 110, 130, x + fall * tan - 27, y + fall - 32, 55, 65);
    }
    ctx.globalAlpha = 1;
  }
  // The gust before the storm, and the hot wind of June: dust that runs over bare ground.
  blow(ctx, game, left, right, top, bottom) {
    const force = clamp((this.wind - 0.42) * 2.2) * clamp(1 - this.wet * 3); if (force > 0.05 && !this.still() && this.gusts.length < 12 * force * this.q && Math.random() < 0.10) {
      const x = left + Math.random() * (right - left), y = top + Math.random() * (bottom - top), i = Math.floor((y / HH + x / HW) / 2), j = Math.floor((y / HH - x / HW) / 2), F = groundFields(game.map), k = j * game.map.size + i;
      if (game.map.inside(i, j) && !F.wet[k] && (F.dirt[k] || F.worn[k] > 0.3 || F.shore[k] > 0.1 || Math.random() < 0.3)) this.gusts.push({ x, y, t: this.t, s: 0.9 + Math.random() * 0.9, v: 55 + Math.random() * 50 });
    }
    for (const g of this.gusts) { const u = (this.t - g.t) / 2.1; if (u >= 1) { g.gone = 1; continue; } for (let n = 0; n < 3; n++) dust(ctx, g.x + (this.t - g.t) * g.v - n * 17, g.y + Math.sin(n * 2 + g.x) * 5, 3 + u * 19 + n * 2, 0.5 * Math.sin(Math.PI * u) * (1 - n * 0.22), g.s); }
    if (this.gusts.some((g) => g.gone)) this.gusts = this.gusts.filter((g) => !g.gone);
  }

  // ---------------------------------------------------------------- on houses and trees
  // The wet film of one building, over its picture; f: the picture drawn, possibly only a strip of it.
  film(f) {
    const n = f.file && f.file.replace(/\.png$/, '').replace('_open', ''), m = n && this.runs && this.runs[n]; if (!m) return null; let w = this.films.get(n);
    if (!w) { this.films.set(n, (w = { m })); const i = new Image(); i.onload = () => { w.img = i; w.at = this.t; }; i.src = stamped(BASE + 'wet_' + n + '.png'); } w.used = this.t; return w;
  }
  soak(ctx, f, sx, sy) {
    if (this.off || !f || !f.img) return; /* its picture is still on the way */ if (this.stands && this.cloud > 0.3) this.stands.push([f, sx, sy]); if (this.dim < 0.04) return; const w = this.film(f); let img = w && w.img, x = f.sx, y = f.sy; if (w && !img) return;
    if (img && (f.sw > img.width || f.file.includes('_open'))) img = null;
    if (!img) { img = this.plain(f); if (!img) return; }
    ctx.globalAlpha = Math.min(1, this.dim) * 0.62 * (w ? clamp((this.t - w.at) * 2.5) : 1); this.R.blit(ctx, { img, pixel: f.pixel, sx: x, sy: y, sw: f.sw, sh: f.sh, ax: f.ax, ay: f.ay }, sx, sy); ctx.globalAlpha = 1;
  }
  // The same for what has no film of its own (walls, broken houses, ruins): only darker, most on what is light, with a rare dull glint and never paler than dry (that looks like frost). One such picture is made in a frame at most, whatever the trees ask for.
  plain(f) {
    const src = f.img; let c = this.soft.get(src); if (c) return c; if (this.laid === this.last) return null; this.laid = this.last;
    c = document.createElement('canvas'); c.width = src.width; c.height = src.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(src, 0, 0); const id = x.getImageData(0, 0, c.width, c.height), d = id.data, w = c.width;
    for (let i = 0; i < d.length; i += 4) { if (d[i + 3] < 250) { d[i + 3] = 0; continue; } const L = (d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11) / 255, p = i / 4, g = L > 0.45 && (p * 7919 + Math.floor(p / w) * 104729) % 97 === 0; d[i] = g ? L * 200 : 18; d[i + 1] = g ? L * 218 : 22; d[i + 2] = g ? L * 240 : 32; d[i + 3] = L < 0.1 ? 0 : g ? 150 : L > 0.5 ? 128 : 104; }
    x.putImageData(id, 0, 0); this.soft.set(src, c); return c;
  }
  // Water that runs off a building e: from places all along its eaves single small drops, unevenly, half seen, with gaps; in heavy rain a thin broken thread at one or two of them. Never a line from roof to ground.
  shed(ctx, e, f) {
    if (this.off || this.run < 0.03 || !this.cells || !this.cells.bead || !f) return; const w = this.film(f), R = this.R; if (!w || R.k < 0.35) return;
    const t = this.still() ? 0.4 : this.t, C = this.cells.bead, all = w.m.runs, step = Math.max(R.cam.zoom < 0.6 ? 3 : 1, Math.round(1 / this.q)), // every house keeps some when there must be fewer
      slow = this.rain < 0.05 ? 1 + (1 - this.run) * 2.5 : 1, was = ctx.imageSmoothingEnabled, threads = this.run > 0.7 && this.rain > 0.55 ? 1 + e.id % 2 : 0; ctx.imageSmoothingEnabled = R.smooth(PX);
    const V = this.view, X = (x) => R.onGrid(x, R.ox), Y = (y) => R.onGrid(y, R.oy); // on the screen's own grid, so that a small drop stays sharp
    const drop = (x, y, high, u, size) => { const c = C[u < 0.07 ? 0 : u < 0.17 ? Math.min(1, size) : size], z = GO * u * u; if (z < high) ctx.drawImage(this.img, c[0], c[1], c[2], c[3], X(x - c[4] / PX), Y(y + z - c[5] / PX), c[2] / PX, c[3] / PX); };
    for (let n = 0; n < all.length; n += step) {
      if (this.shedN > 900) break; const [px, py, long] = all[n], own = chance(e.id, n), x = e.sx + px / PX, y = e.sy + py / PX, high = long / PX, fall = Math.sqrt(high / GO);
      if (V && (x < V[0] || x > V[1] || y > V[3] || y + high < V[2])) continue; // out of the picture
      if (n < threads * step) { // a thread: drops close behind each other, which part as they fall
        const T = 0.055, i = Math.floor(t / T); if (0.5 + 0.5 * Math.sin(t * (0.5 + own * 0.6) + own * 40) > 0.25) for (let k = 0; k * T < fall; k++) { const r = chance(i - k, e.id * 8 + n); if (r < 0.55) { ctx.globalAlpha = 0.3 + 0.35 * r; drop(x + r * 1.2 - 0.3, y, high, t - (i - k) * T + r * 0.03, r < 0.2 ? 2 : 1); this.shedN++; } }
      }
      const T = (0.36 + own * 0.5) * slow, i = Math.floor(t / T + own * 9), s = e.id * 131 + n, r = chance(i, s); if (r > 0.25 + 0.6 * this.run) continue; // no drop this time
      const u = (t / T + own * 9 - i) * T - chance(i, s + 7) * Math.max(0, T - fall - 0.16); if (u < 0) continue; this.shedN++;
      if (u < fall) { ctx.globalAlpha = 0.48 + 0.2 * own; drop(x + (r - 0.3) * 1.5, y, high, u, own < 0.3 ? 1 : 2); }
      else if (u < fall + 0.16 && n % 2) this.put(ctx, 'ring', Math.floor((u - fall) / 0.054), x, y + high, 0.3, 0.45);
    }
    ctx.globalAlpha = 1; ctx.imageSmoothingEnabled = was;
  }
  // A tree in the rain: darker when wet. It stands still in every wind (the owner, 27 December: many trees, and each new picture of one costs time). The pictures are made beforehand; drawing one costs no more than the dry one.
  tree(f, e) {
    if (this.off || !f || !f.file || !f.img) return f; if (this.stands && e.sx && e.type === 'tree' && this.cloud > 0.3) this.stands.push([f, e.sx, e.sy]); const d = Math.round(this.dim * 3); if (!d) return f;
    const lean = 0, key = f.file; let c = this.trees.get(key);
    if (!c || c.d !== d) { if (this.made === this.last && c) return { ...f, img: c.img, sw: f.sw + 8 }; if (this.made === this.last) return f; this.made = this.last; c = this.bend(f, lean, d, c && c.img); c.img.turn = (c.img.turn || 0) + 1; this.trees.set(key, c); }
    /* turn: painted anew on the same canvas (render.js lesser()) */ return { ...f, img: c.img, sw: f.sw + 8, cut: f.cut && [f.cut[0], f.cut[1], f.cut[2] + 8, f.cut[3], f.cut[4] + 8] };
  }
  bend(f, lean, d, c = document.createElement('canvas')) {
    c.width = f.sw + 8; c.height = f.sh; const x = c.getContext('2d'), S = 5; for (let y = 0; y < f.sh; y += S) { const up = Math.max(0, (f.ay - y) / f.ay); x.drawImage(f.img, f.sx, f.sy + y, f.sw, Math.min(S, f.sh - y), Math.round(lean * 1.7 * up ** 1.4), y, f.sw, Math.min(S, f.sh - y)); }
    if (d) { x.globalCompositeOperation = 'source-atop'; x.globalAlpha = 0.055 * d; x.fillStyle = '#141c2a'; x.fillRect(0, 0, c.width, c.height); } return { img: c, d };
  }

  // ---------------------------------------------------------------- the rain itself, last of all, but never across people
  over(ctx, game, list) {
    const dt = this.step || 0; this.step = 0;
    this.shedN = 0; if (this.off || !this.view || game !== this.game) return;
    const [left, right, top, bottom] = this.view, R = this.R, z = R.cam.zoom, w = right - left, h = bottom - top;
    const most = this.rain && this.cells ? Math.round(Math.min(1000, 90 + R.vw * R.vh / 1150) * (0.28 + 0.72 * this.rain) * this.q * (this.still() ? 0.15 : 1)) : 0, D = this.drops;
    if (D.length || most || this.pool > 0.03) {
      const cols = Math.ceil(w / CELL) + 1, rows = Math.ceil(h / CELL) + 1; if (!this.grid || this.grid.length < cols * rows) this.grid = new Uint8Array(cols * rows); const G = this.grid; G.fill(0, 0, cols * rows);
      const mark = (x0, y0, x1, y1, v) => { x0 = Math.max(0, Math.floor((x0 - left) / CELL)); y0 = Math.max(0, Math.floor((y0 - top) / CELL)); x1 = Math.min(cols - 1, Math.floor((x1 - left) / CELL)); y1 = Math.min(rows - 1, Math.floor((y1 - top) / CELL)); for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (G[y * cols + x] < v) G[y * cols + x] = v; };
      for (const e of list) {
        if (e.kind === 'building' && !e.def.walkable) { const a = e.size * HW * 0.62, tall = R.sprites.tallness(e); mark(e.sx - a, e.sy - tall * 0.8, e.sx + a, e.sy + e.size * HH * 0.55, 2); } else if (e.kind === 'node' && e.type === 'tree') mark(e.sx - 30, e.sy - 95, e.sx + 30, e.sy - 16, 1);
        else if (e.kind === 'unit' || e.kind === 'beast') { const r = 7 + (e.def.radius || 0.3) * 26; mark(e.sx - r, e.sy - (e.kind === 'unit' ? R.sprites.unitTop(e.type) : 26) - 4, e.sx + r, e.sy + 5, 3); if (e.anim === 'walk' && this.pool > 0.03 && this.pools && this.pools.at(e.sx, e.sy)) this.steps.push([e.sx, e.sy, e.id]); }
      }
      const on = (x, y) => { const i = Math.floor((x - left) / CELL), j = Math.floor((y - top) / CELL); return i < 0 || j < 0 || i >= cols || j >= rows ? 0 : G[j * cols + i]; };
      const N = game.map.size, T = game.map.terrain, slant = this.slant, tan = TAN[slant], long = this.rain < 0.35 ? 0 : this.rain < 0.75 ? 1 : 2, step = dt, high = HIGH / Math.max(0.7, z), size = clamp(1 / z, 0.7, 1.3); // about as long on every screen
      while (D.length < most) D.push({ x: left + Math.random() * (w + 60) - 30, y: top + Math.random() * (h + 40), t: -Math.random() * (FALL + SPLASH), v: Math.floor(Math.random() * 3), on: 9 });
      const was = ctx.imageSmoothingEnabled; ctx.imageSmoothingEnabled = R.smooth(PX); ctx.globalAlpha = 0.62 + 0.3 * this.rain;
      for (let n = D.length - 1; n >= 0; n--) {
        const d = D[n], before = d.t; d.t += step; if (d.t < 0) continue;
        if (d.t < FALL) {
          const up = high * (1 - d.t / FALL), x = d.x - up * tan, y = d.y - up; if (on(x, y) > 2 || on(x - 3, y - 12) > 2 || on(x - 6, y - 24) > 2) continue;
          const c = this.cells['drop' + slant][long], k = size / PX; ctx.drawImage(this.img, c[0], c[1], c[2], c[3], x - c[4] * k, y - c[5] * k, c[2] * k, c[3] * k);
        } else {
          if (before < FALL) { // it lands: on the river or a puddle, on earth, on a roof, or on leaves and people, where nothing is seen
            const at = on(d.x, d.y), i = Math.floor((d.y / HH + d.x / HW) / 2), j = Math.floor((d.y / HH - d.x / HW) / 2); d.on = !game.map.inside(i, j) || at === 1 || at === 3 ? 9 : at === 2 ? 3 : game.map.floor(j * N + i) >= T_WATER ? 1 : 2;
          }
          if (d.on === 3 && z > 0.5 && on(d.x, d.y) < 3) { const u = (d.t - FALL) / SPLASH; if (u < 0.6) this.put(ctx, 'tick', Math.floor(u * 5), d.x, d.y, 0.55), (ctx.globalAlpha = 0.62 + 0.3 * this.rain); }
          if (d.t > FALL + SPLASH) { if (D.length > most) { D[n] = D[D.length - 1]; D.pop(); } else { d.x = left + Math.random() * (w + 60) - 30; d.y = top + Math.random() * (h + 40); d.t = 0; d.on = 9; if (Math.random() > this.gust(d.x, d.y)) d.t = -Math.random() * 0.3; } }
        }
      }
      ctx.imageSmoothingEnabled = was; ctx.globalAlpha = 1;
    }
    if (this.dim > 0.02) { ctx.globalAlpha = 0.115 * Math.min(1, this.dim); ctx.fillStyle = '#0c1220'; ctx.fillRect(left, top, w, h); ctx.globalAlpha = 1; } // rain about a fifth darker than a dry day: chosen by the owner, 27 December 2026 (number 2)
    if (this.light > 0.01) { ctx.globalAlpha = 0.09 * this.light; ctx.fillStyle = '#cfdcf4'; ctx.fillRect(left, top, w, h); ctx.globalAlpha = 1; } // far lightning, over everything, never hard
    // the dark of a battle that begins in a stormy night
    const m = game.mission, k = m && m.storm ? clamp(m.storm(game)) : 0; if (k > 0) { ctx.globalCompositeOperation = 'multiply'; ctx.globalAlpha = k * 0.36; ctx.fillStyle = '#566a9a'; ctx.fillRect(left, top, w, h); ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; }
  }
}
