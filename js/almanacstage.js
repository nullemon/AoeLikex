// The living picture on the page "All buildings, soldiers and studies" (js/almanacview.js): a piece of the game's own land, with the soldier or the building on it, all from the pictures of the game (js/sprites.js).
//   const stage = new Stage(app, canvas);   stage.show('soldiers' or 'buildings' or 'studies', entry, age);   stage.stop()
// Soldiers stand, strike, walk off to the right and come again from the left. Nothing here is a match: nobody is hurt.
import { UNITS, BUILDINGS } from './data.js';
import { stamped } from './fresh.js';
import { clad } from './cloths.js';

const TILE = 90; // so many points of a sheet is a tile wide, for whoever walks straight to the right
const CLOSE = { inf: 1.5, archer: 1.5, cav: 1.25, chariot: 1.05, elephant: 1.05, gun: 1.1 }, ROOM = { inf: 62, archer: 62, cav: 104, chariot: 150, elephant: 150, gun: 130, boat: 170 };
const WOODS = ['mango_1', 'neem_1', 'bamboo_1', 'areca_2', 'coconut_1', 'jamun_1', 'banyan_1', 'datepalm_1'], LOW = ['ferns_1', 'bush_1', 'bush_3', 'ferns_2', 'bush_2'];
const calm = globalThis.matchMedia ? matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
const water = globalThis.Image ? new Image() : null;

export class Stage {
  constructor(app, canvas) { this.app = app; this.c = canvas; this.g = canvas.getContext('2d'); this.boxes = new Map(); this.on = false; }
  show(kind, x, age) {
    this.kind = kind; this.x = x; this.age = Math.max(age || 1, x.from || 1); this.t0 = performance.now(); this.last = 0; if (kind === 'soldiers' && UNITS[x.type].boat && !water.src) water.src = stamped('assets/ground/water.png');
    if (!this.on) { this.on = true; requestAnimationFrame((t) => this.beat(t)); } else this.draw(performance.now());
  }
  stop() { this.on = false; }
  beat(now) {
    if (!this.on) return; requestAnimationFrame((t) => this.beat(t));
    if (now - this.last < 40 || !this.c.checkVisibility()) return; this.last = now; this.draw(now);
  }
  // What can be seen of a building in its picture, without its shadow: [left, top, right, bottom] from its foot.
  box(key, s) {
    if (s.clad) key += '+'; const was = this.boxes.get(key); if (was) return was; const c = document.createElement('canvas'); c.width = s.sw; c.height = s.sh; const q = c.getContext('2d', { willReadFrequently: true }); q.drawImage(s.img, s.sx, s.sy, s.sw, s.sh, 0, 0, s.sw, s.sh);
    const d = q.getImageData(0, 0, s.sw, s.sh).data; let x0 = s.sw, y0 = s.sh, x1 = 0, y1 = 0; for (let j = 0; j < s.sh; j += 3) for (let i = 0; i < s.sw; i += 3) if (d[(j * s.sw + i) * 4 + 3] > 200) { x0 = Math.min(x0, i); x1 = Math.max(x1, i); y0 = Math.min(y0, j); y1 = Math.max(y1, j); }
    const b = [x0 - s.ax, y0 - s.ay, x1 - s.ax, y1 - s.ay]; this.boxes.set(key, b); return b;
  }
  house(type, age) { const s = clad(this.app.sprites, type, 0, BUILDINGS[type].line ? 3 : 0, age); return s && s.img ? s : null; }
  put(s, x, y) { if (!s || !s.img) return; const g = this.g; if (s.flip) { g.save(); g.translate(Math.round(x), 0); g.scale(-1, 1); g.drawImage(s.img, s.sx, s.sy, s.sw, s.sh, -s.ax, Math.round(y - s.ay), s.sw, s.sh); g.restore(); } else g.drawImage(s.img, s.sx, s.sy, s.sw, s.sh, Math.round(x - s.ax), Math.round(y - s.ay), s.sw, s.sh); }
  plant(name, x, y) { const m = this.app.sprites.man.nodes[name], img = m && this.app.sprites.raw[m.file]; if (img) this.put({ img, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay }, x, y); }
  soil(name, W, H) { const img = name === 'water' ? water.complete && water.naturalWidth && water : this.app.sprites.raw['../ground/' + name + '.png']; if (img) for (let x = 0; x < W; x += 1024) for (let y = 0; y < H; y += 512) this.g.drawImage(img, 0, 0, 1024, 512, x, y, 1024, 512); }
  // One man at a moment of his round. n: his number in the troop
  man(type, n, t, x, y, W, still) {
    const d = UNITS[type], S = this.app.sprites, rest = Math.max(1.3, d.cooldown || 1.5), blows = d.atk > 0 && !d.boat ? 3 : 0, stand = 1.6 + blows * rest + 1.2, v = (d.speed || 1.2) * TILE, far = W - x + 170, back = x + 170, go = (far + back) / v, all = stand + go;
    let anim = 'idle', at = 0, dir = 0, dx = 0, k = still ? 0 : (t + 1.2) % all, u = { id: n * 3, type, def: d, blow: 0, fled: false };
    if (k < 1.6) at = k; else if (k < 1.6 + blows * rest) { const b = k - 1.6 - n * 0.09; if (b > 0) { anim = 'attack'; at = b % rest; u.blow = Math.floor(b / rest); dir = 0; } } else if (k < stand) at = k; else { anim = 'walk'; at = k; dir = 7; dx = (k - stand) * v; if (dx > far) dx -= far + back; }
    if (d.boat) { anim = 'walk'; at = t; dir = 0; dx = still ? 0 : Math.sin(t * 0.35) * 26; y += dx * 0.5; }
    S.need(type); this.put(S.unitFrame(type, 0, dir, anim, at, d.speed || 1.2, u, t), x + dx, y);
  }
  reach(type) { const m = this.app.sprites.man.units[UNITS[type].art] || this.app.sprites.man.units[type]; return Math.max(60, ...m.frames.map((f) => (f ? f[5] : 0))) * 2 / (m.pixel || 2); } // how high a great machine stands with its arm up
  draw(now) {
    const { c, g, x, kind } = this, S = this.app.sprites; if (!x || !S.man) return; const t = (now - this.t0) / 1000, still = calm.matches, unit = kind === 'soldiers' ? UNITS[x.type] : null, home = kind === 'studies' ? x.home : x.type, r = c.getBoundingClientRect(), css = r.width / (this.app.scale || 1), tall = r.height / (this.app.scale || 1); if (!css) return;
    let z; const h = unit ? null : this.house(home, this.age), b = h && this.box(home + this.age, h);
    if (h && kind !== 'studies' && BUILDINGS[x.type].line) z = 0.95; else if (unit) z = unit.boat ? Math.min(1.6, 4.6 / unit.long) : unit.great ? Math.min(CLOSE[unit.cls] || 1.3, (tall * 0.84 - 4) / this.reach(x.type)) : CLOSE[unit.cls] || 1.3; else z = b ? Math.min(1.15, (tall - 26) / (b[3] - b[1]), (css * (kind === 'studies' ? 0.6 : 0.66)) / (b[2] - b[0])) : 0.8;
    const W = Math.ceil(css / z), H = Math.ceil(tall / z), k = Math.max(1, Math.ceil((r.width / W) * (globalThis.devicePixelRatio || 1) - 0.05)); if (c.width !== W * k || c.height !== H * k) { c.width = W * k; c.height = H * k; }
    g.setTransform(k, 0, 0, k, 0, 0); g.imageSmoothingEnabled = false; const seed = [...x.type].reduce((n, q) => n + q.charCodeAt(0), 0), wood = (n) => WOODS[(seed + n) % WOODS.length], low = (n) => LOW[(seed + n) % LOW.length];
    if (unit) {
      this.soil(unit.boat ? 'water' : 'drygrass', W, H); const foot = Math.round(H * 0.84);
      if (unit.boat) { this.man(x.type, 0, t, W * 0.52, H * 0.62, W, still); return; }
      const back = x.home && this.house(x.home, Math.max(this.age, BUILDINGS[x.home].age || 1)); this.plant(wood(0), W * 0.93, foot - 78); this.plant(wood(3), W * 0.04, foot - 92);
      if (back) { const q = this.box(x.home + Math.max(this.age, BUILDINGS[x.home].age || 1), back); this.put(back, W * 0.5 - (q[0] + q[2]) / 2, foot - 58 - q[3]); }
      this.plant(low(1), W * 0.03, foot - 10); const gap = ROOM[unit.cls] || 70, troop = unit.pop > 2 || unit.cls === 'gun' || unit.cls === 'elephant' || unit.caravan || unit.heals || unit.fast || x.type === 'scout' ? [[0, 0]] : [[-gap * 1.05, -14], [gap * 1.05, -14], [0, 6]];
      troop.forEach(([dx, dy], n) => this.man(x.type, n, t, W * 0.47 + dx, foot + dy, W, still)); this.plant(low(2), W * 0.98, foot + 26);
    } else {
      this.soil('grass', W, H); if (!h) return; const cx = kind === 'studies' ? W * 0.62 : W * 0.56, foot = H - 12 - b[3]; this.plant(wood(1), W * 0.97, H * 0.62); if (kind !== 'studies' && BUILDINGS[x.type].line) for (let n = -4; n <= 4; n++) this.put(h, cx + n * 64, foot + n * 32 - 40); /* a row of it, tile beside tile */ else this.put(h, cx - (b[0] + b[2]) / 2, foot);
      const v = 1.1 * TILE, way = W + 200, folk = [['villager', 0], ['villagerw', way * 0.45]]; for (const [who, lag] of folk) { const q = still ? W * 0.2 + lag * 0.4 : ((t * v * 0.75 + lag + W * 0.3) % way) - 100; S.need(who); this.put(S.unitFrame(who, 0, 7, still ? 'idle' : 'walk', still ? 0 : t + lag, 0.85, null, t), q, H - 14 + (lag ? 4 : 0)); }
      this.plant(low(0), W * 0.02, H - 6);
    }
  }
}
