// Loads the Blender-rendered sprite sheets, recolours them per player.
import { loadEffects } from './fx.js';
import { GROUND_FILES, GROUND_SHEETS, setGroundImages } from './ground.js';
import { PLAYERS, UNITS, BUILDINGS, faceOf } from './data.js';
import { LOOK } from './looks.js';

const BASE = 'assets/sprites/';
const MIRROR = { 0: 2, 7: 3, 6: 4 }; // directions drawn by flipping another one (older sheets only)
const WORK = { chop: 'attack', mine: 'mine', forage: 'forage', build: 'build', hoe: 'hoe', reap: 'reap' }; // looping villager work -> frames in the sheet
// A fallen soldier: seconds after death at which each stage of decay begins, then the fade.
const FALL = 0.8;
const ROT = [FALL, 5, 10, 15, 22]; // blood pool, bigger pool, discoloured body, bones in rags, bare skeleton
export const BONES_FADE = 32, BONES_GONE = 36, OLD_FADE = 10, OLD_GONE = 14;

export const COLLAPSE = 1.15, RUIN_FADE = 42, RUIN_GONE = 50; // seconds: the fall, then how long the ruin lies there

function hexRgb(h) {
  const n = parseInt(h.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

// walk frames per tile covered, so that feet do not slide over the ground
const PACE = { villager: 6.6, villagerw: 6.6, elephant: 6.3, horseman: 4.8, chariot: 4.8, companion: 4.8, alexander: 4.8, ashoka: 4.8, warelephant: 6.3, kalingaking: 6.3, porus: 6.3, prince: 4.8, rajput: 4.8, ghuridarcher: 4.8, ghuridlancer: 4.8, prithviraj: 4.8, savar: 3.9, cannon: 10.05 };

// Portraits: direction, then centre, top and size of the square cut from the picture, in map pixels from the feet
const CROPS = {
  villager: [0, 1, 41, 27], villagerw: [0, 1, 39, 26], spearman: [0, 1, 47, 30], swordsman: [0, 1, 46, 30], archer: [0, 1, 47, 30],
  horseman: [0, 4, 80, 58], chariot: [0, 8, 104, 106], elephant: [0, 7, 117, 105],
  phalangite: [0, 1, 50, 32], companion: [0, 4, 80, 58], alexander: [0, 4, 82, 58],
  guardsman: [0, 1, 50, 32], ashoka: [2, 5, 76, 44], warelephant: [0, 7, 128, 114],
  rajput: [2, 0, 82, 52], cholaguard: [0, 1, 54, 34], ghuridarcher: [2, 0, 84, 52], ghuridlancer: [2, 0, 84, 52], prithviraj: [2, 0, 88, 54],
  supplycart: [0, 0, 74, 100],
  matchlockman: [0, 1, 40, 30], savar: [0, 4, 64, 48], cannon: [0, 4, 84, 84],
};
for (const k in UNITS) if (UNITS[k].art && !CROPS[k]) CROPS[k] = CROPS[UNITS[k].art];

export class Sprites {
  constructor() {
    this.man = null;
    this.raw = {}; // file -> HTMLImageElement
    this.tinted = new Map(); // file|owner -> canvas
    this.frames = new Map(); // file|owner|place in the sheet -> canvas
    this.icons = new Map();
    this.ages = [1, 1]; // the age each side has reached decides how its buildings look
  }

  async load(onProgress) {
    this.man = await (await fetch(BASE + 'manifest.json')).json();
    UNITS.cannon.unseen = !this.man.units.cannon; // nobody trains one before its pictures are there
    // things of the battles whose own pictures are not there yet borrow a still one from the sights of the land
    const D = this.man.decor, still = (m) => ({ file: m.file, pixel: m.pixel, dirs: [0, 1, 2, 3, 4, 5, 6, 7], anims: { idle: [0, 1] }, frames: Array(8).fill([0, 0, m.w, m.h, m.ax, m.ay]), top: 40 });
    for (const k in UNITS) if (!this.man.units[k] && !this.man.units[UNITS[k].art] && D[UNITS[k].sight]) this.man.units[k] = still(D[UNITS[k].sight]);
    for (const k in BUILDINGS) if (!this.man.buildings[k] && D[BUILDINGS[k].sight]) this.man.buildings[k] = D[BUILDINGS[k].sight];
    for (let n = 0; n < 2; n++) for (const k in UNITS) if (!this.man.units[k]) this.man.units[k] = this.man.units[UNITS[k].art || (UNITS[k].cls === 'cav' ? 'horseman' : 'spearman')];
    if (!this.man.units.villagerw) this.man.units.villagerw = this.man.units.villager;
    const files = new Set(), later = new Set(), sheets = (k) => this.man.units[k].files || [this.man.units[k].file];
    const trained = new Set(Object.values(BUILDINGS).flatMap((b) => b.trains || [])), early = (k) => trained.has(k) && !(UNITS[k].age > 1); // what an open match can show in its first minutes
    for (const k in UNITS) if (early(k)) for (const f of sheets(k)) files.add(f);
    for (const f of sheets('villagerw')) files.add(f);
    for (const k in UNITS) for (const f of sheets(k)) if (!files.has(f)) later.add(f);
    for (const group of ['buildings', 'nodes', 'decor']) for (const k in this.man[group]) files.add(this.man[group][k].file);
    for (const k of [...GROUND_FILES, ...GROUND_SHEETS]) files.add('../ground/' + k + '.png');
    let done = 0;
    await Promise.all([...files].map((f) => new Promise((res, rej) => {
      const img = new Image();
      img.onload = () => { this.raw[f] = img; onProgress && onProgress(++done / files.size); res(); };
      img.onerror = () => rej(new Error('Could not load ' + f));
      img.src = BASE + f;
    })));
    for (const k in this.man.falls || {}) { const f = this.man.falls[k].file, img = new Image(); img.onload = () => { this.raw[f] = img; }; img.src = BASE + f; } // not needed at once, so do not wait
    // soldiers of later ages and of the battles follow while the title screen is up
    this.rest = Promise.all([...later].map((f) => new Promise((res) => { const img = new Image(); img.onload = () => { this.raw[f] = img; res(); }; img.onerror = res; img.src = BASE + f; }))).then(() => { this.whole = true; });
    loadEffects(BASE, this.man.effects);
    setGroundImages(Object.fromEntries(GROUND_FILES.map((k) => [k, this.raw['../ground/' + k + '.png']])));
  }

  // coat: also dye the turquoise coat of the spearmen, or both sides would look alike
  recolour(ctx, w, h, owner, coat) {
    const [tr, tg, tb] = owner >= 0 ? hexRgb(PLAYERS[owner].color) : [150, 150, 150];
    const id = ctx.getImageData(0, 0, w, h), d = id.data;
    for (let n = 0; n < d.length; n += 4) {
      if (d[n + 3] < 8) continue;
      const r = d[n], g = d[n + 1], b = d[n + 2], m = r > b ? r : b;
      if (coat && g > r * 1.35 && b > r * 1.25 && g > 24) { const L = Math.min(1, g / 150); d[n] = tr * L; d[n + 1] = tg * L; d[n + 2] = tb * L; continue; }
      if (m < 24 || g > m * 0.62 || Math.abs(r - b) > m * 0.45) continue;
      const L = Math.min(1, (m / 255) * 1.12), grey = g / m;
      d[n] = (tr * (1 - grey) + 255 * grey) * L;
      d[n + 1] = (tg * (1 - grey) + 255 * grey) * L;
      d[n + 2] = (tb * (1 - grey) + 255 * grey) * L;
    }
    ctx.putImageData(id, 0, 0);
  }
  // Replace the magenta marker colour with the player's colour, keeping the shading.
  tint(file, owner, pixel) {
    const key = file + '|' + owner;
    let c = this.tinted.get(key);
    if (c) return c;
    const img = this.raw[file];
    c = document.createElement('canvas');
    c.width = img.width; c.height = img.height;
    const ctx = c.getContext('2d');
    ctx.drawImage(img, 0, 0);
    this.recolour(ctx, c.width, c.height, owner);
    c = this.finish(c, pixel ? 0.5 * pixel : 1);
    this.tinted.set(key, c);
    return c;
  }
  // One frame of a unit in the player's colour. Only frames in use are kept, so big sheets do not fill a phone's memory.
  tintFrame(file, owner, sx, sy, sw, sh, pixel, edge) {
    const key = file + '|' + owner + '|' + sx + ',' + sy;
    let c = this.frames.get(key);
    if (c) { if (this.frames.size > 400) { this.frames.delete(key); this.frames.set(key, c); } return c; }
    c = document.createElement('canvas');
    c.width = sw + 2; c.height = sh + 2; // room for the dark edge
    const ctx = c.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(this.raw[file], sx, sy, sw, sh, 1, 1, sw, sh);
    this.recolour(ctx, sw + 2, sh + 2, owner, file === 'spearman.png');
    if (edge) this.standOut(ctx, sw + 2, sh + 2);
    c = this.finish(c, 0.5 * pixel);
    this.frames.set(key, c);
    if (this.frames.size > 700) this.frames.delete(this.frames.keys().next().value);
    return c;
  }

  // Lift a figure off the ground: a little more light, a lit upper edge, and a dark line around it.
  standOut(ctx, w, h) {
    const id = ctx.getImageData(0, 0, w, h), d = id.data, solid = new Uint8Array(w * h);
    for (let i = 0; i < w * h; i++) solid[i] = d[i * 4 + 3] > 200 ? 1 : 0;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = y * w + x, n = i * 4, up = y > 0 && solid[i - w];
      if (solid[i]) {
        const lit = up ? 1.14 : 1.34, L = d[n] * 0.3 + d[n + 1] * 0.59 + d[n + 2] * 0.11;
        for (let c = 0; c < 3; c++) d[n + c] = (L + (d[n + c] - L) * 1.12) * lit + (up ? 3 : 14);
      } else if (up || (y < h - 1 && solid[i + w]) || (x > 0 && solid[i - 1]) || (x < w - 1 && solid[i + 1])) { d[n] = 16; d[n + 1] = 10; d[n + 2] = 8; d[n + 3] = 235; }
    }
    ctx.putImageData(id, 0, 0);
  }

  // Style pass: a dark outline around every sprite, for the looks that ask for one.
  finish(src, k = 1) {
    if (!LOOK.outline) return src;
    const c = document.createElement('canvas');
    c.width = src.width; c.height = src.height;
    const ctx = c.getContext('2d');
    for (const [dx, dy] of [[2, 0], [-2, 0], [0, 2], [0, -2], [1.5, 1.5], [-1.5, 1.5], [1.5, -1.5], [-1.5, -1.5]]) ctx.drawImage(src, dx * k, dy * k);
    ctx.globalCompositeOperation = 'source-in';
    ctx.fillStyle = LOOK.outline; ctx.fillRect(0, 0, c.width, c.height);
    ctx.globalCompositeOperation = 'source-over';
    ctx.drawImage(src, 0, 0);
    return c;
  }
  // Black cut-out of a sprite, used to cast its shadow on the ground.
  shade(file) {
    const key = 'shade|' + file;
    let c = this.tinted.get(key);
    if (c) return c;
    const img = this.raw[file];
    c = document.createElement('canvas');
    c.width = img.width; c.height = img.height;
    const ctx = c.getContext('2d');
    ctx.drawImage(img, 0, 0);
    ctx.globalCompositeOperation = 'source-in';
    ctx.fillStyle = '#0a0f08'; ctx.fillRect(0, 0, c.width, c.height);
    this.tinted.set(key, c);
    return c;
  }

  // Frame of a unit animation. t is seconds since the animation started. u: the unit itself, for what differs from one to the next.
  // Besides idle, walk, attack, die and rot a sheet can have: guard (between blows), attack2 (every other blow), hurt (struck while on guard),
  // several idle frames, and for villagers hoe and fight. "times" in the manifest gives an animation's length in seconds.
  unitFrame(type, owner, dir, anim, t, speed = 2.3, u = null, now = 0) {
    let m = this.man.units[type];
    const bow = u && u.type === 'villager' && u.order && u.order.bow && anim !== 'die'; // out hunting with his bow
    if (bow && !m.anims.shoot) m = this.man.units.archer; // until the villagers' own pictures of it are there
    if (!(m.files || [m.file]).every((f) => this.raw[f])) m = this.man.units[(UNITS[type] || {}).cls === 'cav' ? 'horseman' : 'spearman']; // still loading
    let flip = false, d = dir;
    if (!m.dirs.includes(d) && MIRROR[d] !== undefined) { d = MIRROR[d]; flip = true; }
    const row = m.dirs.indexOf(d);
    let name = u && u.left && m.anims.left ? 'left' : anim; // a cart whose oxen have run off
    if (anim === 'die' && m.anims.rot && t >= FALL) name = 'rot';
    else if (WORK[anim]) name = m.anims[WORK[anim]] ? WORK[anim] : (anim === 'hoe' || anim === 'reap') && m.anims.forage ? 'forage' : 'attack';
    const times = m.times || {}, id = u ? u.id : 0;
    if (anim === 'attack') {
      if (m.anims.fight) name = 'fight'; else if (m.anims.attack2 && u && (u.blow + id) % 2) name = 'attack2';
      const long = times[bow && m.anims.shoot ? 'shoot' : name];
      if (t >= (long || 0.55)) { name = m.anims.guard ? 'guard' : 'idle'; t -= times.attack || 0.55; }
    }
    if (anim === 'guard' && !m.anims.guard) name = 'idle';
    const laden = u && u.carry && u.carry.n >= 1 && m.heads; // a load on his head
    if (anim === 'build' && m.anims.build2 && (id >> 1) % 2) name = 'build2';
    else if (laden && anim === 'walk') name = 'haul';
    else if (name === 'idle' && m.anims.idle3 && !laden && id % 3 && (t > 2 || now < 9)) name = 'idle' + (id % 3 + 1); // men at rest do not all stand alike
    if (u && m.anims.hurt && (name === 'guard' || name.startsWith('idle')) && u.lastHit && now - u.lastHit < (times.hurt || 0.35)) { name = 'hurt'; t = now - u.lastHit; }
    const own = bow && m.anims.shoot && { fight: 'shoot', guard: 'aim', walk: 'stalk', haul: 'stalk' }[name]; if (own) name = own;
    const [start, count] = m.anims[name] || m.anims.idle;
    let f = 0;
    if (name === 'rot') { while (f < count - 1 && t >= ROT[f + 1]) f++; }
    else if (WORK[anim]) f = Math.floor((t / 1.1) * count) % count;
    else if (name.startsWith('idle') || name === 'guard' || name === 'aim') f = laden && name === 'idle' ? 0 : Math.floor(((t + id * 1.7) / (times[name] || (name === 'guard' ? 1.2 : 2.8))) * count) % count;
    else if (name === 'hurt') f = Math.min(count - 1, Math.floor((t / (times.hurt || 0.35)) * count));
    else if (anim === 'walk') f = Math.floor(t * speed * (PACE[type] || 5.7)) % count;
    else if (anim === 'attack') f = Math.min(count - 1, Math.floor((t / (times[name] || 0.55)) * count));
    else if (anim === 'die') f = Math.min(count - 1, Math.floor((t / (m.anims.rot ? FALL : 0.5)) * count));
    if (m.frames) { // trimmed frames packed in an atlas, drawn pixel for pixel
      const [sx, sy, sw, sh, ax, ay, part] = m.frames[row * (m.frames.length / m.dirs.length) + start + f];
      return { img: this.tintFrame(part ? m.files[part] : m.file, owner, sx, sy, sw, sh, m.pixel, name !== 'rot'), sx: 0, sy: 0, sw: sw + 2, sh: sh + 2, ax: ax + 1, ay: ay + 1, flip, pixel: m.pixel, head: laden && (m.heads[start + f] || [])[row], row };
    }
    return { img: this.tint(m.file, owner), sx: (start + f) * m.fw, sy: row * m.fh, sw: m.fw, sh: m.fh, ax: m.ax, ay: m.ay, flip };
  }
  // What a villager carries on his head, seen from the same side as he is.
  headLoad(u, row) {
    const m = this.man.units[faceOf(u)], k = ['food', 'wood', 'stone', 'iron'].indexOf(u.carry.res);
    const [sx, sy, sw, sh, ax, ay, part] = m.frames[row * (m.frames.length / m.dirs.length) + m.anims.load[0] + k];
    return { img: this.tintFrame(part ? m.files[part] : m.file, u.owner, sx, sy, sw, sh, m.pixel, true), sx: 0, sy: 0, sw: sw + 2, sh: sh + 2, ax: ax + 1, ay: ay + 1, pixel: m.pixel };
  }
  decays(type) { return !!this.man.units[type].anims.rot; }
  // height of a unit above its feet, for health bars
  unitTop(type) { const m = this.man.units[type]; return m.top || m.ay / 2 - 2; }
  // height of a building or resource above its centre
  tallness(e) {
    const f = e.kind === 'building' ? this.building(e.type, e.owner, e.look ?? e.id, e.style) : this.node(e);
    return f.pixel ? f.ay / f.pixel : f.ay / 2;
  }
  // Pool of blood for units whose sheets have none of their own.
  bloodPool() {
    if (this.pool) return this.pool;
    const c = document.createElement('canvas');
    c.width = 40; c.height = 20;
    const ctx = c.getContext('2d');
    for (let y = 0; y < 20; y++) for (let x = 0; x < 40; x++) {
      const dx = (x - 19.5) / 18, dy = (y - 9.5) / 8.5, a = Math.atan2(dy, dx);
      const r = Math.hypot(dx, dy) / (0.82 + 0.12 * Math.sin(a * 3 + 1) + 0.09 * Math.sin(a * 7));
      if (r < 1) { ctx.fillStyle = r > 0.86 ? '#5e0a08' : dy < -0.2 && dx < 0.1 ? '#a8140f' : '#8c0f0b'; ctx.fillRect(x, y, 1, 1); }
    }
    return (this.pool = c);
  }
  // The pictures a building can have: its several looks (house, house2, house3) in the style of the age (house_a2), or the older style if there is none.
  looks(type, age) {
    const all = [type, type + 2, type + 3];
    for (let a = age; a > 1; a--) { const l = all.map((k) => k + '_a' + a).filter((k) => this.man.buildings[k]); if (l.length) return l; }
    const l = all.filter((k) => this.man.buildings[k]);
    return l.length ? l : [Object.keys(this.man.buildings).find((k) => k.startsWith(type + '_a')) || 'tower'];
  }
  building(type, owner, variant = 0, age = this.ages[owner] || 1) {
    if (owner === 0 && this.risen !== age && this.whole) this.fetchRises(age);
    const looks = this.looks(type, age);
    const m = this.man.buildings[looks[variant % looks.length]], img = this.tint(m.file, owner, m.pixel);
    if (m.frames) { // a wall: one picture for each way its neighbours can stand (1: west, 2: east, 4: north, 8: south, added up)
      const [sx, sy, sw, sh, ax, ay] = m.frames[variant % m.frames.length];
      return { img, file: m.file, pixel: m.pixel, sx, sy, sw, sh, ax, ay };
    }
    return { img, file: m.file, pixel: m.pixel, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay };
  }
  // Stage of a building's collapse; the last one is the ruin that stays. Null while the picture is still loading.
  ruin(r) {
    const looks = this.looks(r.type, r.age || 1), m = (this.man.falls || {})[looks[r.look % looks.length]];
    if (!m || !this.raw[m.file]) return null;
    const n = m.frames.length, from = n === 6 && (this.man.hurts || {})[looks[r.look % looks.length]] ? 1 : 0; // the first picture shows it all but whole: it was already broken
    const [sx, sy, sw, sh, ax, ay] = m.frames[Math.min(n - 1, from + Math.floor((r.t / COLLAPSE) * (n - from)))];
    return { img: this.tintFrame(m.file, r.owner, sx, sy, sw, sh, m.pixel), sx: 0, sy: 0, sw: sw + 2, sh: sh + 2, ax: ax + 1, ay: ay + 1, pixel: m.pixel };
  }
  // A building that has suffered (tools/blender/hurt.py): bad is 1 for battered, 2 for broken; ways: how the neighbours of a wall stand.
  // Null while the picture is loading or when there is none: then the whole building is shown.
  hurt(e, variant, bad, open = false) {
    const looks = this.looks(e.type, e.style || this.ages[e.owner] || 1), key = looks[variant % looks.length], m = this.hurtSheet(key);
    if (!m) return null;
    const n = m.frames.length;
    return this.site(m, e.owner, e.type === 'farm' ? bad - 1 : m.per ? (variant % (n / m.per)) * m.per + bad - 1 : bad - 1 + (open && n > 2 ? 2 : 0));
  }
  hurtSheet(key) {
    const m = (this.man.hurts || {})[key];
    if (!m || this.raw[m.file]) return m || null;
    if (m.asked) return null;
    m.asked = true;
    const img = new Image(); img.onload = () => { this.raw[m.file] = this.fillIn(m, key, img); }; img.onerror = () => { m.asked = false; }; img.src = BASE + m.file;
    return null;
  }
  // Where the hurt building looks like the whole one its sheet only holds a mark (alpha 2): fetch those pixels from the whole picture.
  fillIn(m, key, img) {
    const c = document.createElement('canvas'), o = document.createElement('canvas'), ctx = c.getContext('2d', { willReadFrequently: true });
    c.width = img.width; c.height = img.height; ctx.drawImage(img, 0, 0);
    m.frames.forEach(([sx, sy, sw, sh, ax, ay], n) => {
      const b = this.man.buildings[key.startsWith('gate') && n > 1 ? key.replace(/^gate_./, '$&_open') : key], raw = b && this.raw[b.file];
      if (!raw) return;
      const f = b.frames ? b.frames[Math.floor(n / (m.per || 1)) % b.frames.length] : [0, 0, b.w, b.h, b.ax, b.ay];
      o.width = sw; o.height = sh;
      const q = o.getContext('2d', { willReadFrequently: true }); q.drawImage(raw, f[0], f[1], f[2], f[3], ax - f[4], ay - f[5], f[2], f[3]);
      const from = new Uint32Array(q.getImageData(0, 0, sw, sh).data.buffer), id = ctx.getImageData(sx, sy, sw, sh), to = new Uint32Array(id.data.buffer);
      for (let i = 0; i < to.length; i++) if (to[i] >>> 24 === 2) to[i] = from[i];
      ctx.putImageData(id, sx, sy);
    });
    return c;
  }
  // Where flames belong on a hurt building, in map pixels from its foot; null when nothing is known.
  fires(e, variant, bad) {
    const looks = this.looks(e.type, e.style || this.ages[e.owner] || 1), m = (this.man.hurts || {})[looks[variant % looks.length]];
    return (m && m.fires && m.fires[bad - 1]) || null;
  }
  // Pictures of the building site (tools/blender/rise.py) come when they are first needed, those of one age together.
  fetchRises(age) {
    this.risen = age;
    const all = this.man.rises || {}, old = (k) => (k.match(/_a(\d)$/) || [0, 1])[1];
    for (const k in all) if (+old(k) === age || k.startsWith('mend')) this.fetchRise(all[k]);
  }
  fetchRise(m) {
    if (this.raw[m.file] || m.asked) return;
    m.asked = true;
    const img = new Image(); img.onload = () => { this.raw[m.file] = img; }; img.onerror = () => { m.asked = false; }; img.src = BASE + m.file;
  }
  // How far a building has come, as the number of a picture: -1 while its pictures are still loading.
  riseStage(e, look) {
    const age = e.style || this.ages[e.owner] || 1, looks = this.looks(e.type, age), m = (this.man.rises || {})[looks[look % looks.length]];
    if (!m) return -1;
    if (!this.raw[m.file]) { this.fetchRise(m); return -1; }
    const n = m.per || m.frames.length, from = { 2: [0, 0.45], 4: [0, 0.1, 0.36, 0.68], 6: [0, 0.06, 0.24, 0.43, 0.62, 0.81] }[n];
    let k = 0;
    while (k < n - 1 && e.progress >= from[k + 1]) k++;
    return k;
  }
  // per: a wall has its stages for each of the 16 ways its neighbours can stand, one after the other
  rise(e, look, stage) {
    const looks = this.looks(e.type, e.style || this.ages[e.owner] || 1), m = this.man.rises[looks[look % looks.length]];
    return m && this.raw[m.file] ? this.site(m, e.owner, m.per ? (look % 16) * m.per + stage : stage) : null;
  }
  // The bit of scaffolding that stands against a building while it is mended.
  mend(e) {
    const m = (this.man.rises || {})['mend' + (e.w && e.w !== e.h ? (e.w > e.h ? 'x' : 'y') : e.size)];
    return m && this.raw[m.file] ? this.site(m, e.owner, 0) : null;
  }
  site(m, owner, n) {
    const [sx, sy, sw, sh, ax, ay] = m.frames[Math.min(n, m.frames.length - 1)];
    return { img: this.tintFrame(m.file, owner, sx, sy, sw, sh, m.pixel), sx: 0, sy: 0, sw: sw + 2, sh: sh + 2, ax: ax + 1, ay: ay + 1, pixel: m.pixel };
  }
  treeKind(e) { const k = this.trees && e.tx !== undefined ? this.trees[e.ty * this.across + e.tx] : e.variant; return this.man.nodes['tree' + k] ? k : e.variant; } // js/flora.js
  node(e) {
    const m = this.man.nodes[e.type === 'tree' ? 'tree' + this.treeKind(e) : e.type];
    if (!m) return null; // no picture for it
    let img = this.raw[m.file];
    if (LOOK.outline) { img = this.tinted.get('o|' + m.file); if (!img) { img = this.finish(this.raw[m.file], m.pixel ? 0.5 * m.pixel : 1); this.tinted.set('o|' + m.file, img); } }
    return { img, file: m.file, pixel: m.pixel, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay };
  }

  // Pictures of things being used up (tools/blender/stages.py): one frame of a tree, rock, fruit bush or rice field. Null while it is still loading.
  stage(name, n, owner = -1) {
    const m = (this.man.stages || {})[name];
    if (!m) return null;
    if (!this.raw[m.file]) { this.fetchRise(m); return null; }
    const [sx, sy, sw, sh, ax, ay] = m.frames[n];
    if (owner >= 0) return { img: this.tintFrame(m.file, owner, sx, sy, sw, sh, m.pixel), sx: 0, sy: 0, sw: sw + 2, sh: sh + 2, ax: ax + 1, ay: ay + 1, pixel: m.pixel };
    return { img: this.raw[m.file], pixel: m.pixel, sx, sy, sw, sh, ax, ay };
  }

  // Square picture for buttons and the selection panel: people from the waist up, buildings on their own ground.
  beast() { return null; }
  icon(kind, type, owner = 0, age = this.ages[owner] || 1, wide = '') {
    const key = kind + type + owner + (kind === 'building' ? 'a' + age : '') + wide;
    if (this.icons.has(key)) return this.icons.get(key);
    const S = wide ? 272 : 120, T = wide ? 88 : S, c = document.createElement('canvas'); // wide: a view across, for a button two tiles long
    c.width = S; c.height = T;
    const ctx = c.getContext('2d'), crop = kind === 'unit' && (CROPS[type] || CROPS.villager);
    let s, x, y, w; // the part of the picture to show, in its own pixels
    if (kind === 'unit') s = this.unitFrame(type, owner, crop[0], 'idle', 0);
    else if (kind === 'beast') s = this.beast(type); // set by js/life.js
    else if (kind === 'building') s = this.building(type, owner, type === 'wall' ? 3 : 0, +age);
    else s = this.node({ type, variant: +owner || 0 }); // for a tree, owner is its kind
    if (!s) return '';
    const tmp = document.createElement('canvas');
    tmp.width = s.sw; tmp.height = s.sh;
    const tc = tmp.getContext('2d', { willReadFrequently: true });
    if (s.flip) { tc.translate(s.sw, 0); tc.scale(-1, 1); }
    tc.drawImage(s.img, s.sx, s.sy, s.sw, s.sh, 0, 0, s.sw, s.sh);
    const px = s.pixel || 2;
    if (crop) { w = crop[3] * px; x = (s.flip ? s.sw - s.ax : s.ax) + crop[1] * px - w / 2; y = s.ay - crop[2] * px; }
    else { // all of it, without the shadow, a little above the middle where the name does not cover it
      const d = tc.getImageData(0, 0, s.sw, s.sh).data;
      let x0 = s.sw, y0 = s.sh, x1 = 0, y1 = 0;
      for (let j = 0; j < s.sh; j += 2) for (let i = 0; i < s.sw; i += 2) if (d[(j * s.sw + i) * 4 + 3] > 200) { x0 = Math.min(x0, i); x1 = Math.max(x1, i); y0 = Math.min(y0, j); y1 = Math.max(y1, j); }
      w = Math.max((x1 - x0) * 1.06, (y1 - y0) * 1.18); x = (x0 + x1 - w) / 2; y = (y0 + y1) / 2 - w * 0.47;
      if (wide) { w = (y1 - y0) * 0.98 * S / T; x = (x0 + x1 - w) / 2; y = y0 - 4; }
    }
    const k = S / w, ground = this.raw['../ground/' + (kind === 'unit' ? 'drygrass' : 'grass') + '.png'];
    if (ground) ctx.drawImage(ground, 40, 40, S * 1.6, S * 1.6, 0, 0, S, S);
    let g = ctx.createRadialGradient(S * 0.42, S * 0.4, S * 0.1, S * 0.5, S * 0.5, S * 0.78);
    if (kind === 'unit') { g.addColorStop(0, 'rgba(206,188,128,0.94)'); g.addColorStop(0.55, 'rgba(120,112,62,0.92)'); g.addColorStop(1, 'rgba(38,34,18,0.95)'); }
    else { g.addColorStop(0, 'rgba(255,236,170,0.28)'); g.addColorStop(0.5, 'rgba(90,80,30,0.12)'); g.addColorStop(1, 'rgba(16,14,6,0.72)'); }
    ctx.fillStyle = g; ctx.fillRect(0, 0, S, T);
    // enlarge by a whole number first, then reduce, so that every pixel of the sprite stays the same size
    const n = Math.max(1, Math.ceil(k)), big = document.createElement('canvas');
    big.width = big.height = Math.round(w * n);
    const bc = big.getContext('2d');
    bc.imageSmoothingEnabled = false; bc.drawImage(tmp, -x * n, -y * n, s.sw * n, s.sh * n);
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high'; ctx.drawImage(big, 0, 0, S, S);
    const url = c.toDataURL();
    if (this.whole || kind !== 'unit') this.icons.set(key, url);
    return url;
  }
}
