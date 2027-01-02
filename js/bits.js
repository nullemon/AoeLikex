// The small moving things: arrows, chips, sparks, hoof dust, blood, rally flag, order marks, selection rings, health bars and carried loads.
// Pictures come from tools/blender/bits.py and, for the marks on the field, tools/blender/field.py. Only looks live here: nothing in this file changes the game.
import { kindOf } from './sprites.js'; import { pointsOf } from './sheets.js';
import { hoop, flank, surges } from './boatview.js'; import { Moments } from './moments.js';
import { Town } from './town.js';
import { blast, struck, muzzle } from './fortworks.js';
import { TILE_W, TILE_H, UNITS, BUILDINGS, faceOf } from './data.js';
import { T_DIRT, T_WATER } from './map.js';
import { freshJson, freshImage, stamped, later, owe } from './fresh.js';
import { patrolOf } from './orders.js';
import { yardTile, facing } from './dock.js';
import { EYES, FILL, seen } from './eyes.js';
import { clad } from './cloths.js';
import { Marks, LEAN, masonry } from './marks.js';
import { Charge } from './charge.js';

const HW = TILE_W / 2, HH = TILE_H / 2, UP = 39.2, STEP = 1 / 30, BASE = 'assets/sprites/';
const MAX = { chips: 200, puffs: 150, splats: 130, stuck: 70, flashes: 40, tracks: 220, shakes: 6 }; // so that big battles stay smooth
const NH = 32, PITCH = [-60, -35, -12, 12, 35, 60], RINGS = [0.28, 0.34, 0.42, 0.55];
const WORK = { chop: 0.636, mine: 0.636, build: 0.636, forage: 0.37, hoe: 0.636, reap: 0.6 }; // moment of the 1.1 s work loop at which the tool lands
const REACH = { chop: 0.62, mine: 0.56, build: 0.42, forage: 0.42, hoe: 0.55, reap: 0.36 }; // and how far in front of him, in tiles
const WALLS = { house: ['straw', 'brick', 'splint'], storehouse: ['straw', 'wood', 'bark'], mill: ['straw', 'wood', 'clod'], tower: ['stone', 'flake', 'pebble'], town: ['wood', 'stone', 'straw'], farm: ['clod', 'straw'], wall: ['wood', 'clod', 'brick'], fence: ['wood', 'splint'], fence_gate_x: ['wood', 'splint'], fence_gate_y: ['wood', 'splint'], gate_x: ['wood', 'wood', 'brick'], gate_y: ['wood', 'wood', 'brick'] };
// What strikes the blow, and who carries a shield. Everyone not named here fights with a sword.
const ARMS = { rathamusala: 'tusk', ram: 'tusk', spearman: 'spear', cholaguard: 'spear', phalangite: 'spear', horseman: 'spear', scout: 'spear', marathahorse: 'spear', ownmaratha: 'spear', netaji: 'spear', fazlkhan: 'spear', companion: 'spear', alexander: 'spear', ashoka: 'spear', ghuridlancer: 'spear', muizz: 'spear', elephant: 'tusk', porus: 'tusk', govindrai: 'tusk', warelephant: 'tusk', naiki: 'tusk', kalingaking: 'tusk', villager: 'tool', archer: 'bow', javelin: 'bow', chariot: 'bow', prince: 'bow', ghuridarcher: 'bow', prithviraj: 'bow' };
const SHIELDS = new Set(['spearman', 'swordsman', 'guardsman', 'cholaguard', 'phalangite', 'rajput']);
const HARD = new Set(['stone', 'brick']); // walls that throw sparks
const WAY = { 0: 0, 1: 1, 3: 2, 4: 3, 5: 4 }; // directions drawn by tools/blender/bits.py; the others are mirrored ones
const HOW = { powder: [1.5, 1.62, 1.75], soot: [1.12, 1.2, 1.28], water: [1.05, 1.3, 1.7], stone: [0.95, 1.08, 1.3], saw: [1.12, 1.04, 0.72], ore: [0.98, 0.7, 0.52], soil: [0.74, 0.68, 0.6] }; // colours of dust
const TWO = Math.PI * 2, rand = (a, b) => a + Math.random() * (b - a), pickOne = (a) => a[Math.floor(Math.random() * a.length)];
// Guns: how far ahead of the man and how high the muzzle is, how long after the shot the rammer is heard, how many clouds of smoke.
const GUNS = { siegegun: { far: 1.75, up: 1.04, ram: 3.4, sound: 'ramming', smoke: 16, big: true }, bachari: { far: 2.1, up: 0.62, ram: 1.6, sound: 'ramming', smoke: 5, big: true }, kosa: { far: 2.1, up: 0.62, ram: 1.6, sound: 'ramming', smoke: 5, big: true }, galbat: { far: 2.6, up: 0.75, ram: 1.6, sound: 'ramming', smoke: 7, big: true }, rivghurab: { far: 1.1, up: 0.9, ram: 1.8, sound: 'ramming', smoke: 12, big: true }, matchlockman: { far: 0.82, up: 0.70, ram: 1.5, sound: 'ramrod', smoke: 3 }, owncamelgun: { far: 0.9, up: 1.05, ram: 1.5, sound: 'ramrod', smoke: 5 }, cannon: { far: 0.66, up: 0.60, ram: 2.0, sound: 'ramming', smoke: 9, big: true }, malik: { far: 1.36, up: 1.83, ram: 3.5, sound: 'greatram', big: true } };
GUNS.camelgun = GUNS.owncamelgun; GUNS.figueiredo = GUNS.matchlockman; GUNS.gunghurab = GUNS.rivghurab; // these fired without any smoke: the camel guns at Salher, the master gunner of Raichur, the Ghurab of the open match
const hex = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };

export class Bits {
  constructor(renderer, sprites) { this.feats = renderer.feats = new Marks(renderer); this.feats.guns = GUNS; this.more = renderer.more = new Moments(renderer, this.feats); this.town = renderer.town = new Town(renderer, this.feats);
    this.R = renderer; this.sprites = sprites; this.cells = null; this.made = new Map(); this.masks = {};
    this.hear = () => {}; // (name of a sound, x, y): js/main.js connects it to js/audio.js
    this.clear(); this.great = new Charge(this); // the marks of the great moments: elephants, horses, machines
    owe(Promise.all([[freshJson, BASE + 'bits.json'], [freshJson, 'assets/ui/field.json'], [freshImage, BASE + 'bits.png'], [freshImage, 'assets/ui/field.png']].map(([get, url]) => later(4, (more) => get(url, more))))
      .then(([cells, field, img, marks]) => { this.img = img; this.marks = marks; this.field = field; this.cells = { ...cells, ...field }; }).catch(() => { /* the game plays on without them */ }));
  }
  clear() { this.chips = []; this.puffs = []; this.splats = []; this.stuck = []; this.flashes = []; this.tracks = []; this.shakes = []; this.stand = []; this.soon = []; this.fly = new Map(); this.seen = new WeakMap(); }

  // ---------------------------------------------------------------- pictures
  // A picture of the interface that is also drawn on the field; null until it has arrived.
  art(name) {
    const all = this.arts || (this.arts = {}); let i = all[name];
    if (!i) { i = all[name] = new Image(); i.src = stamped('assets/ui/' + name + (name.includes('.') ? '' : '.png')); }
    return i.complete && i.width ? i : null;
  }
  // A small picture that stands over a place of a battle, such as the sheaf over a village. grey: the same without its colour.
  sign(ctx, name, x, y, size, grey) {
    const key = name + '|grey'; let img = this.art(name); if (!img) return;
    if (grey && !this.arts[key]) {
      const c = (this.arts[key] = document.createElement('canvas')), w = (c.width = img.width), h = (c.height = img.height), k = c.getContext('2d'); k.drawImage(img, 0, 0); const d = k.getImageData(0, 0, w, h), q = d.data;
      for (let i = 0; i < q.length; i += 4) q[i] = q[i + 1] = q[i + 2] = (q[i] * 0.3 + q[i + 1] * 0.5 + q[i + 2] * 0.1) * 0.62;
      k.putImageData(d, 0, 0);
    }
    if (grey) img = this.arts[key];
    ctx.save(); ctx.imageSmoothingEnabled = true; ctx.drawImage(img, x - size / 2, y - size, size, size); ctx.restore();
  }
  cell(name, n) { const [sx, sy, sw, sh, ax, ay] = this.cells[name][n]; return { img: this.field[name] ? this.marks : this.img, sx, sy, sw, sh, ax, ay, pixel: 2 }; }
  // Pictures that point along one of the eight directions of the map. count: frames of each.
  facing(name, d, i = 0, count = 1) {
    d = ((d % 8) + 8) % 8;
    if (WAY[d] !== undefined) return this.cell(name, WAY[d] * count + i);
    return this.mirrored(name, WAY[(10 - d) % 8] * count + i);
  }
  mirrored(name, n) {
    const key = name + n + 'mirror'; let f = this.made.get(key);
    if (f) return f;
    f = this.cell(name, n);
    const c = document.createElement('canvas'), x = c.getContext('2d');
    c.width = f.sw; c.height = f.sh; x.translate(f.sw, 0); x.scale(-1, 1); x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh);
    f = { ...f, img: c, sx: 0, sy: 0, ax: f.sw - f.ax }; this.made.set(key, f);
    return f;
  }
  // A copy of a picture in another colour: [r, g, b] multiplies, 'team' and 'foe' use a player's colour, 'shadow' is a flat dark shape.
  dyed(name, n, how) {
    const key = name + n + how; let f = this.made.get(key);
    if (f) return f;
    f = this.cell(name, n);
    const c = document.createElement('canvas'), x = c.getContext('2d');
    c.width = f.sw; c.height = f.sh; x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh);
    if (how === 'team' || how === 'foe' || /^side/.test(how)) this.sprites.recolour(x, f.sw, f.sh, how === 'foe' ? 1 : how === 'team' ? 0 : +how[4]);
    else if (how === 'shadow') { x.globalCompositeOperation = 'source-in'; x.fillStyle = '#0c100a'; x.fillRect(0, 0, f.sw, f.sh); }
    else {
      const id = x.getImageData(0, 0, f.sw, f.sh), d = id.data;
      for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 120 || name === 'puff' || name === 'gust') for (let k = 0; k < 3; k++) d[i + k] = Math.min(255, d[i + k] * how[k]);
      x.putImageData(id, 0, 0);
    }
    f = { ...f, img: c, sx: 0, sy: 0 }; this.made.set(key, f);
    return f;
  }
  metal(name, n, color) { color = seen(color); return this.dyed(name, n, hex(color).map((v) => +(v / (this.field[name] ? 215 : 150)).toFixed(3))); }

  // ---------------------------------------------------------------- where things are
  // Is the building's picture solid at this offset (map pixels) from its centre?
  solid(e, dx, dy) {
    const f = this.sprites.building(e.type, e.owner, e.look ?? (e.def.line ? 0 : e.id), e.style), key = f.file + f.sx + ',' + f.sy; let m = this.masks[key];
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
  // how: a colour named in HOW. big: a cloud as high as a man's waist instead of a wisp.
  puff(x, y, alpha, how, big, more) { if (this.puffs.length < MAX.puffs) this.puffs.push({ x, y, v: Math.floor(Math.random() * (big ? 2 : 3)), t: 0, life: big ? rand(0.9, 1.3) : rand(0.8, 1.2), alpha, how, big, vx: 0, vy: 0, ...more }); }
  flash(name, n, count, x, y, z, life, more) { if (this.flashes.length < MAX.flashes) this.flashes.push({ name, n, count, x, y, z, life, t: 0, ...more }); }
  spark(x, y, z) { this.flash('spark', Math.random() < 0.5 ? 0 : 4, 4, x, y, z, 0.2); }
  clash(x, y, z) { this.flash('clash', Math.floor(Math.random() * 3) * 5, 5, x, y, z, 0.26); }

  // Somebody is struck. What is seen depends on the weapon and on what it meets: iron on iron, a shield, or flesh. Returns the sound of it.
  bleed(ev) {
    const arms = ev.shot ? 'arrow' : ev.by === 'savar' ? ((ev.blow + ev.from) % 2 ? 'sword' : 'spear') : ARMS[ev.by] || 'sword', known = ev.sx !== undefined;
    const a = known ? Math.atan2(ev.y - ev.sy, ev.x - ev.sx) : rand(0, TWO), cx = Math.cos(a), cy = Math.sin(a);
    const tall = ev.big ? 0.6 : ev.high ? 0.78 : 0.58, near = ev.big ? 0.42 : ev.high ? 0.24 : 0.12;
    const x = ev.x - cx * near, y = ev.y - cy * near, z = tall + rand(-0.1, 0.12), luck = Math.random();
    const front = known && Math.cos(ev.dir * Math.PI / 4 - a) < -0.3; // he faces the blow
    if (arms !== 'arrow' && !ev.splash) this.charge(ev, a);
    if (ev.splash) { if (luck < 0.5) this.puff(ev.x, ev.y, 0.7); if (luck > 0.35 && !ev.dead) return null; }
    else if (!ev.dead && front && SHIELDS.has(ev.on) && luck < (arms === 'tusk' ? 0.3 : 0.5)) {
      this.flash('knock', Math.floor(Math.random() * 3) * 3, 3, x - cx * 0.06, y - cy * 0.06, z, 0.2);
      this.spray(['hide', 'splint'], arms === 'tusk' ? 4 : 2, x, y, z, a + Math.PI, 0.7, 1.4);
      if (ev.ball) return 'ballhit';
      if (arms === 'arrow') { this.chip('shaft', x, y, z, a + Math.PI + rand(-1, 1), rand(0.4, 0.9), rand(0.8, 1.6), { spin: rand(-16, 16) }); return 'arrowshield'; }
      return 'shield';
    } else if (!ev.dead && front && (arms === 'sword' || arms === 'spear') && ['sword', 'spear'].includes(ARMS[ev.on] || 'sword') && luck < 0.78) {
      if (arms === 'sword') this.clash(x - cx * 0.08, y - cy * 0.08, z + 0.1); else this.spark(x - cx * 0.08, y - cy * 0.08, z);
      return arms;
    }
    if ((UNITS[ev.on] || {}).cls === 'gun') { // wood and bronze are hit, never the oxen: splinters and sparks, no blood
      this.spray(['splint', 'splint', 'wood'], 3, x, y, z, a + Math.PI, 0.9, 1.2); if (luck < 0.5) this.spark(x, y, z); return ev.ball ? 'ricochet' : arms === 'arrow' ? 'arrowwall' : arms === 'tusk' ? 'ram' : 'axe';
    }
    const d = Math.round(a / TWO * 8);
    if (arms === 'arrow') this.flash('prick', 0, 3, x, y, z, 0.2, { d });
    else if (arms === 'sword' || arms === 'tool') this.flash('slash', 0, 5, x, y, z, 0.3, { d, left: (ev.blow || 0) % 2 });
    else { this.flash('stab', 0, 5, x + cx * near, y + cy * near, z, 0.3, { d }); if (arms === 'tusk') { this.puff(ev.x, ev.y, 0.8); this.spray(['clod', 'pebble'], 3, ev.x, ev.y, 0.1, a, 1); } }
    const spots = this.splats.filter((s) => Math.abs(s.x - ev.x) < 0.5 && Math.abs(s.y - ev.y) < 0.5).length;
    if (this.splats.length < MAX.splats && (ev.dead || Math.random() > spots * 0.16)) {
      const r = ev.dead ? 0.1 : rand(0.15, 0.4), side = arms === 'sword' ? a + ((ev.blow || 0) % 2 ? -0.9 : 0.9) : a;
      if (!ev.dead && arms !== 'arrow' && Math.random() < 0.6) this.splats.push({ x: ev.x + Math.cos(side) * r, y: ev.y + Math.sin(side) * r, d: Math.round(side / TWO * 8), t: -0.25 });
      else this.splats.push({ x: ev.x + cx * r, y: ev.y + cy * r, n: ev.dead ? 8 + Math.floor(Math.random() * 4) : Math.floor(Math.random() * 8), t: -0.25 });
    }
    return ev.ball ? 'ballhit' : ev.by === 'savar' && arms === 'sword' ? 'sabre' : arms === 'arrow' ? 'arrowhit' : arms === 'tusk' ? 'tusk' : arms === 'spear' ? 'stab' : 'cut';
  }
  // A horse that comes in at a run: the earth it brings with it goes on past the man it strikes.
  charge(ev, a) {
    const u = this.game && this.game.byId.get(ev.from), s = u && this.seen.get(u);
    if (!s || !(s.run > 2.2) || u.def.cls !== 'cav') return;
    s.run = 0;
    this.great.burst(u, a); this.hear('charge', u.x, u.y);
  }
  // The foot of an elephant comes down: a ring of dust, small stones that jump, a dent, and everybody close by feels it.
  stamp(x, y) {
    if (!this.cells) return;
    this.flash('stamp', 0, 7, x, y, 0, 0.62, { alpha: 0.9, low: true });
    for (let k = 0; k < 7; k++) { const a = k * 0.9 + rand(-0.3, 0.3), r = rand(0.25, 0.75); this.chip(k % 3 ? 'pebble' : 'clod', x + Math.cos(a) * r, y + Math.sin(a) * r, 0.02, a, rand(0.1, 0.4), rand(0.9, 1.7)); }
    this.track('crack', x, y, Math.floor(rand(0, 2)), 9);
  }
  // A tree (or something as long) comes down from (x, y) towards a: it falls and lies there. No dust (the owner's wish); a few leaves come to the ground beside it.
  crash(x, y, a, len = 1.5) {
    if (!this.cells) return;
    const cx = Math.cos(a), cy = Math.sin(a);
    for (let k = 0; k < 5; k++) { const q = len * rand(0.45, 1.15), s = rand(-0.5, 0.5); this.chip('leaf', x + cx * q - cy * s, y + cy * q + cx * s, rand(0.2, 0.7), rand(0, TWO), 0.3, rand(0.2, 0.7), { drift: true, g: 1.8, spin: rand(-6, 6) }); }
  }
  // The colour of a building's dust.
  tone(b) { return kindOf(b) !== b.type ? 'straw' : this.game && this.game.players[b.owner] && this.game.players[b.owner].age > 2 ? 'stone' : WALLS[b.type] && !['house', 'storehouse', 'mill'].includes(b.type) ? 'earth' : 'straw'; }
  // A building comes down (event `collapse`): its dust runs out over the ground, and bricks and beams fall from it while it sinks.
  crumble(ev) {
    if (kindOf({ type: ev.what, pitched: ev.tent }) !== ev.what) { this.R.addEffect({ type: 'cloud', x: ev.x, y: ev.y, life: 1.6, r: ev.size * 20, tone: 'earth', alpha: 0.7 }); return; } // a tent sinks together: cloth and dust, nothing flies
    if (this.feats.cells && !ev.late && this.game) { this.feats.fall(this.game, ev); if (!masonry({ type: ev.what }, ev.age)) this.feats.jobs.push({ at: this.feats.clock + LEAN + 0.12, run: () => this.crumble({ ...ev, late: true }) }); return; } // it leans first (js/marks.js)
    const b = { type: ev.what, owner: ev.owner }, what = this.stuff(b), solid = this.tone(b) === 'stone', half = ev.size * 0.4;
    if (!ev.late) this.R.addEffect({ type: 'cloud', x: ev.x, y: ev.y, life: 2.5, r: ev.size * 36, tone: this.tone(b) });
    if (!this.cells) return; 
    for (let k = 0; k < 6 + ev.size * 6; k++) { // from all sides of it, the higher ones later
      const a = rand(0, TWO), q = half * rand(0.5, 1.1);
      this.chip(k % 3 ? pickOne(what) : solid ? 'brick' : 'wood', ev.x + Math.cos(a) * q, ev.y + Math.sin(a) * q, rand(0.3, 1.1 + ev.size * 0.35), a, rand(0.3, 1.5), rand(0, 2.2));
    }
  }
  // A machine of wood breaks down: dust, and what is left of it flies about.
  // A boat is hit: splinters fly, never blood. Returns what is heard.
  timber(ev) {
    const a = ev.sx === undefined ? rand(0, TWO) : Math.atan2(ev.sy - ev.y, ev.sx - ev.x), b = this.R.game && this.R.game.byId.get(ev.id), l = b ? b.def.long * 0.3 * rand(-1, 1) : 0, c = b ? b.dir * Math.PI / 4 : 0, x = ev.x + Math.cos(c) * l, y = ev.y + Math.sin(c) * l;
    this.spray(['splint', 'wood', 'splint'], ev.ball ? 7 : 2, x, y, 0.5, a, ev.ball ? 1.5 : 0.7, 1.2); if (!ev.ball) return 'arrowwall';
    for (let k = 0; k < 2; k++) this.puff(x + rand(-0.4, 0.4), y + rand(-0.4, 0.4), 0.9, 'saw');
    if (b) this.more.rock(b, a + Math.PI, 0.55); if (b && this.R.game) { if (surges()) flank(b, Math.cos(c) > Math.sin(c) ? 1 : -1 /* the side one sees */, (x - b.x) * Math.cos(c) + (y - b.y) * Math.sin(c), 1.5, this.R.game.time, 0.7); } return 'ram';
  }
  wreck(x, y) {
    this.R.addEffect({ type: 'cloud', x, y, life: 2, r: 34, tone: 'earth' }); if (!this.cells) return;
    for (let k = 0; k < 16; k++) this.chip(k % 3 ? 'wood' : 'splint', x + rand(-0.5, 0.5), y + rand(-0.5, 0.5), rand(0.3, 1.5), rand(0, TWO), rand(0.4, 1.6), rand(0.3, 2.2));
  }
  // A hand weapon, tusk or hammer strikes a building. Returns the sound of it.
  strike(game, ev) {
    const b = game.byId.get(ev.id);
    if (!this.cells || !b || b.kind !== 'building') return ev.heavy ? 'ram' : 'axe';
    const p = this.spot(b, ev.sx, ev.sy, true), a = Math.atan2(ev.sy - ev.y, ev.sx - ev.x), what = this.stuff(b), z = Math.max(0.1, p.z), hard = HARD.has(what[0]);
    this.spray(what, ev.heavy ? 9 : 4, p.x, p.y, z, a, ev.heavy ? 1.6 : 1);
    if (ev.heavy) this.puff(p.x + Math.cos(a) * 0.2, p.y + Math.sin(a) * 0.2, 0.8, hard ? 'stone' : undefined, true);
    else if (hard ? Math.random() < 0.7 : Math.random() < 0.12) this.spark(p.x, p.y, z);
    return ev.heavy ? 'ram' : hard ? 'pick' : 'axe';
  }
  stuff(b) { if (kindOf(b) !== b.type) return ['straw', 'wood', 'splint']; return this.game && this.game.players[b.owner] && this.game.players[b.owner].age > 2 && !WALLS[b.type] ? ['stone', 'flake', 'pebble'] : WALLS[b.type] || ['wood', 'splint', 'straw', 'brick']; }
  // A villager's tool lands at (x, y). back: the direction he stands in; t: what he works on.
  stroke(kind, x, y, back, t) {
    if (kind === 'chop') { // chips of three kinds fly back towards him, now and then a leaf comes down
      this.spray(['wood', 'wood', 'splint', 'bark'], 4, x, y, 0.3, back, 0.9, 1.1);
      if (t && Math.random() < 0.7) for (let k = 0; k < 2; k++) this.chip(Math.random() < 0.75 ? 'leaf' : 'dry', t.x + rand(-0.6, 0.6), t.y + rand(-0.6, 0.6), rand(1.2, 1.9), rand(0, TWO), 0.15, 0, { drift: true, g: 1.6, spin: rand(-6, 6) });
      this.hear('chop', x, y);
    } else if (kind === 'mine') {
      const ore = t && t.type === 'iron';
      this.spray(ore ? ['ore', 'rust', 'rust', 'pebble'] : ['stone', 'flake', 'flake', 'pebble'], 5, x, y, 0.22, back, 1, 1.2);
      if (Math.random() < (ore ? 0.75 : 0.4)) this.spark(x, y, 0.22);
      if (Math.random() < 0.55) this.puff(x, y, 0.5, ore ? 'ore' : 'stone');
      this.hear(ore ? 'pickiron' : 'pick', x, y);
    } else if (kind === 'build') {
      this.spray(['shaving', 'splint', 'shaving', 'straw'], 3, x, y, 0.35, back, 0.6, 1.4);
      if (Math.random() < 0.45) this.puff(x, y, 0.45, 'saw');
      this.hear('hammer', x, y);
    } else if (kind === 'forage') { this.spray(t && t.type !== 'berry' ? ['straw', 'ear', 'straw', 'seed'] : ['leaf', 'leaf', 'dry'], t && t.type !== 'berry' ? 2 : 1, x, y, 0.35, back, 0.4, 1.6); this.hear('pluck', x, y); }
    else { // the hoe: clods roll back to his feet, seed falls behind, a wisp of dry earth
      this.spray(['clod', 'clod', 'turf', 'straw'], 3, x, y, 0.08, back, 0.6, 0.8);
      if (Math.random() < 0.5) this.chip('seed', x, y, 0.3, back + rand(-1, 1), 0.3, 0.6);
      if (Math.random() < 0.3) this.puff(x, y, 0.35, 'soil');
      this.hear('hoe', x, y);
    }
  }
  // Prints on bare ground and dents, oldest first.
  track(name, x, y, d, life = 13) { if (this.tracks.length >= MAX.tracks) this.tracks.shift(); this.tracks.push({ name, x, y, d, t: 0, life }); }
  stick(o) { if (this.stuck.length >= MAX.stuck) this.stuck.shift(); this.stuck.push({ t: 0, life: rand(6, 9), ...o }); }
  // Powder smoke rolls from the muzzle, lies there and thins out; flame lights the ground before a cannon and the shot shakes it.
  fired(game, p, u, g) {
    if (u.def.turns) { if (this.feats.cells) { const [x, y, z] = muzzle(u); this.feats.shot(game, u, x, y, z, (u.dir ?? 1) * Math.PI / 4, 1.7); } blast(this, u, !!this.feats.cells); this.soon.push({ t: g.ram, u, sound: g.sound }); return; } // the great gun
    let a = u.dir * Math.PI / 4; if (u.def.arc === 4) { const t = Math.atan2(p.ty - u.y, p.tx - u.x) - a, q = Math.atan2(Math.sin(t), Math.cos(t)); a += (q < 0 ? -1 : 1) * Math.max(1.1, Math.min(2.04, Math.abs(q))); } // guns along the sides: the smoke leaves over the side, never over the deck, even when the enemy lies ahead
    const cx = Math.cos(a), cy = Math.sin(a), x = u.x + cx * g.far, y = u.y + cy * g.far;
    const great = g.big && this.feats.cells; if (great) this.feats.shot(game, u, x, y, g.up, a, u.type === 'cannon' ? 0.85 : 1);
    if (u.def.boat) { this.more.rock(u, a); this.more.glint(x, y, g.up, u.def.long > 6.5 ? 1.5 : 1.2); }
    const thin = !g.big && this.more.musket(game, u, x, y, g.up, a, u.def.camel ? 1.35 : 1);
    if (!great && !thin) for (let k = 0; k < g.smoke; k++) {
      const v = rand(0.3, 1) * (g.big ? 2.6 : 1.5), s = rand(-0.45, 0.45) * (g.big ? 1.3 : 0.8);
      this.puff(x + cx * rand(0, 0.25), y + cy * rand(0, 0.25), g.big ? 0.92 : 0.85, k % 3 ? 'powder' : 'soot', g.big || k === 0, { z: g.up - 0.12, vz: rand(0.05, 0.22), vx: cx * v - cy * s, vy: cy * v + cx * s, life: rand(1.3, g.big ? 2.8 : 2.0) });
    }
    if (great) this.feats.puff(u.x - cx * 0.1, u.y - cy * 0.1, { z: g.up + 0.1, vz: 0.8, life: rand(0.9, 1.3), size: 0.34, alpha: 0.7 }); else if (!thin) this.puff(u.x - cx * 0.1, u.y - cy * 0.1, 0.7, 'powder', false, { z: g.up + 0.1, vz: 0.35 }); // from the pan
    if (g.big) { if (!great) this.puff(x + cx * 0.4, y + cy * 0.4, 0.8, null, true); this.shakes.push({ x: u.x, y: u.y, t: 0, life: 0.24 }); }
    this.soon.push({ t: g.ram, u, sound: g.sound });
  }
  // A ball strikes. A musket ball chips and whines, a cannon ball breaks masonry or ploughs up the field.
  ball(game, p, f) {
    if (p.def.turns) struck(this, p, f.a);
    const big = !!p.def.splash, a = f.a, map = game.map, S = big ? 3 : 1;
    if (f.b && !f.b.dead) {
      const what = this.stuff(f.b), e = f.end, hard = HARD.has(what[0]); this.spray(what, big ? 18 : 3, e.x, e.y, e.z, a + Math.PI, big ? 1.9 : 0.9, 1.2);
      const great = (big || p.def.boat) && this.feats.cells; if (great) this.feats.hit(game, f.b, e, a, p.def.lob);
      else for (let k = 0; k < S; k++) this.puff(e.x - Math.cos(a) * 0.1 + rand(-0.2, 0.2) * (S - 1), e.y - Math.sin(a) * 0.1 + rand(-0.2, 0.2) * (S - 1), big ? 0.9 : 0.6, hard ? 'stone' : 'saw', big, { z: Math.max(0, e.z - 0.2) });
      if (hard) this.spark(e.x, e.y, e.z);
      if (big && this.shakes.length < MAX.shakes) this.shakes.push({ x: e.x, y: e.y, t: 0, life: 0.22 });
      this.hear(big ? 'ballstone' : hard ? 'ricochet' : 'arrowwall', e.x, e.y); return;
    }
    if (!big && !f.lost && Math.random() > 0.3) return; // it stays in its man
    const x = p.tx + (big ? 0 : Math.cos(a) * 0.4 + rand(-0.2, 0.2)), y = p.ty + (big ? 0 : Math.sin(a) * 0.4 + rand(-0.2, 0.2)), i = Math.floor(x), j = Math.floor(y);
    if (!map.inside(i, j)) return;
    if (map.floor(map.idx(i, j)) >= T_WATER) { if (!((big || p.def.boat) && this.more.water(x, y, big ? 1.1 : 0.9))) for (let k = 0; k < S; k++) this.puff(x + rand(-0.15, 0.15), y + rand(-0.15, 0.15), 0.9, 'water', big && !k); this.hear('arrowground', x, y); return; }
    this.spray(map.floor(map.idx(i, j)) === T_DIRT ? ['clod', 'pebble'] : ['clod', 'turf', 'clod'], big ? 14 : 2, x, y, 0.05, a, big ? 1.5 : 0.6, big ? 1.3 : 0.6); this.puff(x, y, big ? 0.9 : 0.5, 'soil', big);
    if (big) { this.puff(x + Math.cos(a) * 0.4, y + Math.sin(a) * 0.4, 0.8, 'soil', true); this.track('crack', x, y, Math.floor(rand(0, 2)), 12); this.shakes.push({ x, y, t: 0, life: 0.22 }); }
    this.hear(big ? 'ballearth' : 'arrowground', x, y);
  }
  land(game, p, f) {
    if (p.def.projectile === 'ball') { this.ball(game, p, f); return; }
    const a = f.a, map = game.map;
    if (f.b && !f.b.dead) {
      if (this.stuck.filter((s) => s.b === f.b).length < 12) this.stick({ b: f.b, dx: f.end.dx, dy: f.end.dy, n: Math.round(a / TWO * 16 + 16) % 16 });
      const what = this.stuff(f.b); this.spray(what, 2, f.end.x, f.end.y, f.end.z, a + Math.PI, 0.7);
      if (HARD.has(what[0])) this.puff(f.end.x, f.end.y, 0.3, 'stone');
      this.hear('arrowwall', f.end.x, f.end.y);
      return;
    }
    const lost = f.b || f.lost;
    if (!lost && Math.random() > 0.25) return; // it hit its man; now and then one glances off and stays in the ground
    const x = p.tx + (lost ? rand(-0.25, 0.25) : Math.cos(a) * 0.5 + rand(-0.2, 0.2)), y = p.ty + (lost ? rand(-0.25, 0.25) : Math.sin(a) * 0.5 + rand(-0.2, 0.2)), i = Math.floor(x), j = Math.floor(y);
    if (!map.inside(i, j)) return;
    if (map.floor(map.idx(i, j)) >= T_WATER) { this.puff(x, y, 0.7, 'water'); this.hear('arrowground', x, y); return; }
    this.stick({ x, y, n: Math.round(a / TWO * 16 + 16 + rand(-0.6, 0.6)) % 16 });
    this.spray(map.floor(map.idx(i, j)) === T_DIRT ? ['clod', 'pebble'] : ['clod', 'turf', 'clod'], 3, x, y, 0.05, a + Math.PI, 0.5); this.hear('arrowground', x, y);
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
    if (this.soon.length) { for (const s of this.soon) if ((s.t -= dt) <= 0 && !s.u.dead && s.u.anim !== 'walk') this.hear(s.sound, s.u.x, s.u.y); this.soon = this.soon.filter((s) => s.t > 0); }
    for (const p of this.puffs) if (p.vz) p.z += p.vz * dt; // smoke rises
    for (const p of this.puffs) if (p.vx || p.vy) { const slow = Math.exp(-2.2 * dt); p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= slow; p.vy *= slow; } // dust follows for a moment, then hangs
    for (const s of this.shakes) s.t += dt;
    if (this.shakes.length) { // the ground shudders: whoever stands close is jolted by a pixel or two
      this.shakes = this.shakes.filter((s) => s.t < s.life);
      for (const s of this.shakes) for (const e of list) if (e.kind === 'unit' && e.def.cls !== 'elephant') {
        const d = Math.abs(e.x - s.x) + Math.abs(e.y - s.y);
        if (d < 2.4) e.sy -= Math.abs(Math.sin(s.t * 24 + d)) * (2.4 - d) * 1.3 * (1 - s.t / s.life);
      }
    }
    for (const s of this.tracks) s.t += dt;
    if (this.tracks.length && this.tracks[0].t > this.tracks[0].life) this.tracks = this.tracks.filter((s) => s.t < s.life);
    for (const s of this.splats) s.t += dt;
    this.splats = this.splats.filter((s) => s.t < 26);
    const add = (o, y, kind) => { if (game.visibleAt(o.x, o.y)) this.stand.push({ o, y, kind }); };
    for (const c of this.chips) if (!c.rest) add(c, (c.x + c.y) * HH, 'chip');
    for (const s of this.stuck) if (!s.b) add(s, (s.x + s.y) * HH, 'stuck');
    for (const p of this.puffs) add(p, (p.x + p.y) * HH + 1, 'puff');
    for (const f of this.flashes) add(f, (f.x + f.y) * HH + (f.low ? -6 : 9), 'flash');
    for (const e of list) if (e.kind === 'building' && e.owner === 0 && e.rally && view.selected.has(e.id)) this.stand.push({ o: e.rally, y: (e.rally.x + e.rally.y) * HH, kind: 'flag' });
    if (view.selected.size && game.vyuhas) { const men = []; for (const id of view.selected) { const e = game.byId.get(id); if (e && e.kind === 'unit' && e.owner === 0 && e.order) men.push(e); } // the points of the chosen soldiers' patrol: a flag on each
      for (const p of (men.length && patrolOf(game, men)) || []) this.stand.push({ o: p, y: (p.x + p.y) * HH, kind: 'flag' }); }
    this.stand.sort((a, b) => a.y - b.y); this.next = 0; this.time = game.time;
  }
  // Tools at work and feet on the march.
  watch(game, u) {
    const hit = WORK[u.anim], walks = u.anim === 'walk';
    let s = this.seen.get(u);
    if (!hit && !walks) { if (s && u.anim === 'idle') s.run = 0; return; }
    if (!s) this.seen.set(u, s = { n: 0, x: u.x, y: u.y, d: Math.random() * 0.4, run: 0, w: 0 });
    if (walks) { this.tread(game, u, s); return; }
    const a = u.dir * Math.PI / 4, n = Math.floor(u.animT / 1.1 + 1 - hit);
    if (n === s.n) return;
    const fresh = n > s.n; s.n = n;
    if (!fresh || n < 1) return;
    const far = REACH[u.anim], x = u.x + Math.cos(a) * far, y = u.y + Math.sin(a) * far;
    if (u.anim === 'build' && u.id % 2) { this.spray(['straw'], 1, x, y, 0.6, a + Math.PI, 0.4); return; } // he ties bamboo: no hammer
    this.stroke(u.anim === 'reap' ? 'forage' : u.anim, x, y, a + Math.PI, u.order && game.byId.get(u.order.id));
  }
  // Feet, hooves and wheels: splashes in shallow water, prints where the ground is bare.
  tread(game, u, s) {
    const go = Math.hypot(u.x - s.x, u.y - s.y); s.x = u.x; s.y = u.y;
    if (go > 1 || u.def.boat) return; if (u.swim) { if (Math.random() < go * 1.2) this.puff(u.x, u.y, 0.4, 'water'); return; }
    s.d += go; s.w += go; s.run = (s.run || 0) + go;
    const cls = u.def.cls, big = cls === 'elephant', wheels = cls === 'chariot' || cls === 'gun', horse = cls === 'cav', step = big ? 0.42 : wheels ? 0.34 : horse ? 0.4 : 0.55, print = wheels ? 0.4 : 0.5;
    if (s.w < print && s.d < step) return;
    const map = game.map, a = u.dir * Math.PI / 4, cx = Math.cos(a), cy = Math.sin(a), spot = (back, side) => [u.x - cx * back - cy * side, u.y - cy * back + cx * side], on = (x, y) => (map.inside(Math.floor(x), Math.floor(y)) ? map.floor(map.idx(Math.floor(x), Math.floor(y))) : -1);
    if (s.w >= print) {
      s.w = 0; const [x, y] = spot(wheels ? 0.35 : 0.1, big ? (s.left = -(s.left || 1)) * 0.15 : 0);
      if (on(x, y) === T_DIRT && !this.great.wide(u)) this.track(big ? 'pad' : wheels ? 'rut' : horse ? 'hoof' : 'foot', x, y, u.dir, wheels ? 16 : 12);
    }
    if (s.d < step) return;
    s.d = 0;
    const [x, y] = spot(big ? 0.2 : wheels ? rand(0.15, 0.6) : horse ? rand(0.15, 0.4) : 0.12, rand(-0.14, 0.14)), ground = on(x, y), bare = ground === T_DIRT;
    if (ground < 0) return;
    if (ground >= T_WATER) { const foot = !big && !wheels && !horse; this.puff(x, y, foot ? 0.4 : 0.8, 'water'); if (!foot && Math.random() < 0.5) this.puff(x + rand(-0.2, 0.2), y + rand(-0.2, 0.2), 0.6, 'water'); return; } // splashes. No dust under walking feet, hooves or wheels (the owner's wish, 30 December)
    if (horse && s.run > 1.5 && Math.random() < 0.35) this.spray([bare ? 'clod' : 'turf'], 1, x, y, 0.05, a + Math.PI, 1.1, 0.5); // a divot
  }

  arrows(game, alpha) {
    for (const p of game.projectiles) {
      let f = this.fly.get(p); const def = p.def;
      if (!f) {
        const src = game.byId.get(p.srcId), t = game.byId.get(p.id);
        f = { t, z0: src && src.kind === 'building' ? this.sprites.tallness(src) * 0.72 / UP : src && src.def.cls === 'chariot' ? 1.3 : src && src.def.cls === 'elephant' ? 2.1 : 0.95, a: 0, bow: rand(0.9, 1.15) };
        if (src && src.kind === 'building') f.s = this.R.men.start(game, src, p); // the archer's bow, or a window of the hall
        if (t && t.kind === 'building') { f.b = t; f.end = ((def.splash || def.boat) && (def.projectile === 'ball' || def.lob) && this.feats.aim(t, p.sx, p.sy)) || this.spot(t, p.sx, p.sy, false); }
        if (def.projectile === 'ball') { const g = src && GUNS[src.type]; f.z0 = def.lob ? 3 : g ? g.up : 0.7; f.from = g ? g.far + (g.big ? 0.6 : 0) : 0; if (g && game.visibleAt(src.x, src.y)) this.fired(game, p, src, g); }
        this.fly.set(p, f);
      }
      if (f.t && f.t.dead) f.lost = true;
      const k = Math.max(0, Math.min(1, (p.t + (alpha - 1) * STEP) / p.dur));
      const [x0, y0, z0] = this.at(p, f, k), q = k > 0.97 ? k - 0.03 : k, [xa, ya, za] = this.at(p, f, q), [xb, yb, zb] = this.at(p, f, q + 0.03);
      const flat = Math.hypot(xb - xa, yb - ya); f.x = x0; f.y = y0; f.z = z0; f.k = k;
      if (flat > 1e-4) f.a = Math.atan2(yb - ya, xb - xa);
      f.pitch = Math.atan2(zb - za, flat) * 180 / Math.PI;
    }
    for (const [p, f] of this.fly) if (p.done) { this.fly.delete(p); if (game.visibleAt(p.tx, p.ty)) this.land(game, p, f); }
  }
  at(p, f, k) {
    if (p.roll) return [p.sx + (p.tx - p.sx) * k, p.sy + (p.ty - p.sy) * k, Math.abs(Math.sin(k * Math.PI * (3 + p.roll % 3))) * 0.55 * (1 - k * 0.7)]; // it leaps down the slope, close to the ground
    const e = f.end, ex = e ? e.x : p.tx, ey = e ? e.y : p.ty, ez = e ? e.z : f.lost ? 0.05 : 0.6;
    const [x, y, z] = f.s || [p.sx, p.sy, f.z0]; // from above an arrow flies flatter
    return [x + (ex - x) * k, y + (ey - y) * k, z * (1 - k) + ez * k + Math.sin(k * Math.PI) * (p.def.lob ? Math.min(4.5, p.dur * 2.6) : p.def.projectile === 'ball' ? 0.12 : f.s ? Math.min(0.6, p.dur * 0.8) : Math.min(1.5, p.dur * 1.9)) * f.bow];
  }

  // ---------------------------------------------------------------- drawing
  // A stone of a heap that rolls down (Purandar): turned as it goes, its shadow under it.
  boulder(ctx, p, f) {
    const l = this.cells.boulder, X = (f.x - f.y) * HW, Y = (f.x + f.y) * HH; if (!l) return;
    ctx.globalAlpha = 0.34; ctx.fillStyle = '#0c100a'; ctx.beginPath(); ctx.ellipse(X + 5 + f.z * 6, Y + 2, 11, 5, 0, 0, TWO); ctx.fill(); ctx.globalAlpha = 1;
    this.put(ctx, this.cell('boulder', (p.roll % 3) * 8 + Math.floor(p.t * 13 + p.roll) % 8), f.x, f.y, f.z + 0.12);
  }
  put(ctx, f, x, y, z = 0) { this.R.blit(ctx, f, (x - y) * HW, (x + y) * HH - z * UP); }
  // Stains, chips at rest and arrow shadows: on the ground, under everything.
  ground(ctx, game) {
    if (!this.cells) return;
    const { left, right, top, bottom } = this.view(), inView = (o) => { const X = (o.x - o.y) * HW, Y = (o.x + o.y) * HH; return X > left && X < right && Y > top && Y < bottom && game.visibleAt(o.x, o.y); };
    for (const s of this.tracks) {
      if (!inView(s)) continue;
      ctx.globalAlpha = 0.6 * Math.min(1, (1 - s.t / s.life) * 2);
      this.put(ctx, s.name === 'crack' ? this.cell('crack', s.d) : s.name === 'rut' ? this.rut(s.d) : this.facing(s.name, s.d), s.x, s.y);
    }
    for (const s of this.splats) {
      if (s.t < 0 || !inView(s)) continue;
      ctx.globalAlpha = s.t > 18 ? (26 - s.t) / 8 : 1; // it darkens, dries brown, then sinks into the soil
      const old = s.t < 4 ? null : s.t < 10 ? [0.74, 0.8, 0.8] : [0.55, 1.35, 1.1];
      if (s.d !== undefined) this.put(ctx, old ? this.dried(s.d, old) : this.facing('streak', s.d), s.x, s.y);
      else this.put(ctx, old ? this.dyed('splat', s.n, old) : this.cell('splat', s.n), s.x, s.y);
    }
    for (const c of this.chips) if (c.rest && inView(c)) { ctx.globalAlpha = c.rest > 2 ? (2.6 - c.rest) / 0.6 : 1; this.put(ctx, this.chipCell(c), c.x, c.y); }
    ctx.globalAlpha = 0.4;
    for (const [p, f] of this.fly) if (f.x !== undefined && p.t > 0 && p.def.projectile !== 'ball' && game.visibleAt(f.x, f.y)) this.put(ctx, this.dyed('arrow', 2 * NH + this.way(f.a), 'shadow'), f.x + 0.28 * f.z, f.y - 0.6 * f.z);
    ctx.globalAlpha = 1;
  }
  // the part of the map on screen, with a margin
  view() { const c = this.R.cam, w = this.R.vw / c.zoom / 2 + 60, h = this.R.vh / c.zoom / 2 + 60; return { left: c.x - w, right: c.x + w, top: c.y - h, bottom: c.y + h }; }
  rut(d) { d = ((d % 4) + 4) % 4; return d === 2 ? this.mirrored('rut', 0) : this.cell('rut', d === 3 ? 2 : d); } // wheels leave the same mark both ways
  dried(d, how) {
    d = ((d % 8) + 8) % 8; const key = 'dried' + d + how; let f = this.made.get(key);
    if (!f) {
      const g = this.facing('streak', d), c = document.createElement('canvas'), x = c.getContext('2d'); c.width = g.sw; c.height = g.sh; x.drawImage(g.img, g.sx, g.sy, g.sw, g.sh, 0, 0, g.sw, g.sh);
      const id = x.getImageData(0, 0, g.sw, g.sh), p = id.data; for (let i = 0; i < p.length; i++) if (i % 4 < 3) p[i] = Math.min(255, p[i] * how[i % 4]);
      x.putImageData(id, 0, 0); this.made.set(key, f = { ...g, img: c, sx: 0, sy: 0 });
    }
    return f;
  }
  // One frame of a flash: some point along the blow, a cut also goes from the left or from the right.
  flashCell(o) {
    const i = Math.min(o.count - 1, Math.floor(o.t / o.life * o.count));
    if (o.d === undefined) return this.cell(o.name, o.n + i);
    if (o.name !== 'slash') return this.facing(o.name, o.d, i, o.count);
    const d = ((o.d % 8) + 8) % 8;
    return o.left ? this.mirrored('slash', ((10 - d) % 8) * 5 + i) : this.cell('slash', d * 5 + i);
  }
  way(a) { return (Math.round(a / TWO * NH) + NH) % NH; }
  chipCell(c) { return this.cell(c.kind, ((Math.floor(c.r) % 8) + 8) % 8); }
  // Everything standing at or behind this depth that has not been drawn yet.
  upTo(ctx, sy) {
    for (; this.next < this.stand.length && this.stand[this.next].y <= sy; this.next++) {
      const { o, kind } = this.stand[this.next];
      if (kind === 'chip') this.put(ctx, this.chipCell(o), o.x, o.y, o.z);
      else if (kind === 'stuck') { ctx.globalAlpha = Math.min(1, (o.life - o.t) / 1.2); this.put(ctx, this.cell('stuck', o.n), o.x, o.y); ctx.globalAlpha = 1; }
      else if (kind === 'flash') { if (o.alpha) ctx.globalAlpha = o.alpha; this.put(ctx, this.flashCell(o), o.x, o.y, o.z); ctx.globalAlpha = 1; }
      else if (kind === 'flag') this.put(ctx, this.dyed('flag', Math.floor(this.time * 9) % 8, 'team'), o.x, o.y);
      else {
        const n = o.v * 7 + Math.min(6, Math.floor(o.t / o.life * 7));
        ctx.globalAlpha = o.alpha; const name = o.big ? 'gust' : 'puff'; this.put(ctx, o.how ? this.dyed(name, n, HOW[o.how] || HOW.stone) : this.cell(name, n), o.x, o.y, o.z || 0); ctx.globalAlpha = 1;
      }
    }
  }
  inWall(ctx, e) {
    for (const s of this.stuck) if (s.b === e) { ctx.globalAlpha = Math.min(1, (s.life - s.t) / 1.2); this.R.blit(ctx, this.cell('wall', s.n), e.sx + s.dx, e.sy + s.dy); ctx.globalAlpha = 1; }
  }
  flying(ctx, game) {
    for (const [p, f] of this.fly) {
      if (p.roll && f.x !== undefined && p.t > 0) { if (!f.dust || p.t - f.dust > 0.16) { f.dust = p.t; this.puff(f.x, f.y, 0.5, 'earth', true); } this.boulder(ctx, p, f); continue; }
      if (f.x === undefined || p.t <= 0 || !game.visibleAt(f.x, f.y)) continue;
      if (p.def.projectile === 'ball') { if (Math.hypot(f.x - p.sx, f.y - p.sy) > f.from) this.put(ctx, this.dyed(p.def.splash ? 'stone' : 'pebble', 0, p.def.lob ? [0.72, 0.68, 0.6] : [0.26, 0.27, 0.3]), f.x, f.y, f.z); continue; }
      let best = 0; for (let k = 1; k < PITCH.length; k++) if (Math.abs(PITCH[k] - f.pitch) < Math.abs(PITCH[best] - f.pitch)) best = k;
      this.wake(ctx, p, f);
      this.put(ctx, this.cell('arrow', best * NH + this.way(f.a)), f.x, f.y, f.z);
    }
  }
  // A short faint streak behind an arrow, in three steps of paleness, laid in whole pixels.
  wake(ctx, p, f) {
    const back = (s) => { const [x, y, z] = this.at(p, f, Math.max(0, f.k - s / p.dur)); return [(x - y) * HW, (x + y) * HH - z * UP]; };
    const [x, y] = back(0.02), [a, b] = back(0.085), u = a - x, v = b - y, n = Math.min(40, Math.round(Math.max(Math.abs(u), Math.abs(v))));
    ctx.fillStyle = '#fff6dc';
    for (let i = 0; i < n; i++) { ctx.globalAlpha = i < n * 0.34 ? 0.6 : i < n * 0.67 ? 0.38 : 0.18; ctx.fillRect(Math.round(x + u * i / n), Math.round(y + v * i / n), 1, 1); }
    ctx.globalAlpha = 1;
  }
  // What a villager has gathered: on his head as he walks home.
  load(ctx, u, f) {
    if (!f || !this.cells || !u.carry || u.def.boat || u.carry.n < 1 || (u.anim !== 'walk' && u.anim !== 'idle' && u.anim !== 'guard')) return;
    if (f.row !== undefined && this.sprites.man.units[faceOf(u)].heads) { // the load was modelled with him: it lies on his crown, and his hand goes before or behind it
      if (!f.head) return;
      const [dx, dy, front] = f.head, p = f.pixel, l = this.sprites.headLoad(u, f.row), x = u.sx + dx / p, y = u.sy + dy / p; if (!l) return;
      this.R.blit(ctx, l, x, y);
      if (front) { ctx.save(); ctx.beginPath(); ctx.rect(u.sx - 60, u.sy - 90, 120, 90 + (dy - l.ay + l.sh - 5) / p); ctx.clip(); this.R.blit(ctx, f, u.sx, u.sy); ctx.restore(); }
      return;
    }
    if (f.head === undefined) {
      const img = f.img; if (!this.heads) this.heads = new WeakMap(); let h = this.heads.get(img);
      if (h === undefined) { const d = pointsOf(img, f.sw, 5); let a = 1e9, b = -1; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200) { const x = (i >> 2) % f.sw; a = Math.min(a, x); b = Math.max(b, x); } h = b < 0 ? 0 : (a + b) / 2 - f.ax; this.heads.set(img, h); }
      f.head = h;
    }
    this.R.blit(ctx, this.cell(u.carry.res === 'food' ? 'food' : u.carry.res + '_load', 0), u.sx + f.head / f.pixel, u.sy - f.ay / f.pixel + 3);
  }

  ring(ctx, e, color, alpha = 1) {
    if (!this.cells) return; if (e.kind === 'unit' && e.def.boat) { hoop(this.R, ctx, e, seen(color), alpha); return; }
    let f;
    if (e.kind === 'unit' || e.kind === 'beast') { let n = 0; for (let k = 1; k < 4; k++) if (Math.abs(RINGS[k] - e.def.radius) < Math.abs(RINGS[n] - e.def.radius)) n = k; f = this.metal('ring', n, color); if (e.def.great) f = { ...f, pixel: (f.pixel * RINGS[3]) / e.def.radius }; } // the same ring of metal, as large as a great siege machine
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
  // How far a tower shoots: white dots painted on the ground round it, which lie still. r in tiles from the middle; an enemy's are red.
  reach(ctx, x, y, r, foe) {
    const f = this.dot(foe), n = Math.round(r * 8);
    for (let k = 0; k < n; k++) { const a = (k / n) * Math.PI * 2; this.put(ctx, f, x + Math.cos(a) * r, y + Math.sin(a) * r); }
  }
  // The ring of a goal in a battle (the guns, the door, the gate): a garland of the gold studs of the selection cord laid on the ground, two rows, so that it is
  // seen on grass and on earth alike. A danger or an enemy's ground is dyed red.
  goal(ctx, x, y, r, bad) {
    if (!this.cells || !this.field.stud) { this.reach(ctx, x, y, r, bad); return; }
    const f = bad ? this.metal('stud', 0, '#ff3a2a') : this.cell('stud', 0), n = Math.max(10, Math.round(r * 5.5));
    for (let row = 0; row < 2; row++) { const q = r + row * 0.24; for (let k = 0; k < n; k++) { const a = ((k + row / 2) / n) * Math.PI * 2; this.put(ctx, f, x + Math.cos(a) * q, y + Math.sin(a) * q); } }
  }
  // One such dot: round on the ground, so twice as wide as high on the screen, with a thin dark edge that keeps it seen on pale earth.
  dot(foe) {
    const all = this.dots || (this.dots = []); if (all[+foe]) return all[+foe];
    const W = 16, H = 8, c = document.createElement('canvas'), x = c.getContext('2d'), d = x.createImageData(W, H); c.width = W; c.height = H;
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
      const q = Math.hypot((i + 0.5 - W / 2) / (W / 2), (j + 0.5 - H / 2) / (H / 2)); if (q > 1) continue;
      d.data.set(q > 0.74 ? [20, 14, 10, 120] : foe ? [255, 84, 66, 245] : [255, 255, 255, 240], (j * W + i) * 4);
    }
    x.putImageData(d, 0, 0); return (all[+foe] = { img: c, pixel: 2, sx: 0, sy: 0, sw: W, sh: H, ax: W / 2, ay: H / 2 });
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
    if (p > 0 && EYES.on) { const f = this.tint(p > 0.6 ? 'good' : p > 0.3 ? 'mid' : 'low', 0, u); ctx.drawImage(f.img, 0, 0, f.sw, f.sh, X, Y, Math.max(u, Math.round(W / u * Math.min(1, p)) * u), f.sh); }
    else if (p > 0) part(p > 0.6 ? 'good' : p > 0.3 ? 'mid' : 'low', 0, X, Y, Math.max(u, Math.round(W / u * Math.min(1, p)) * u));
    ctx.restore();
  }
  // The building about to be placed: its own picture, washed green or red, over the plot; blocked tiles are marked.
  ghost(ctx, game, pl, size) {
    if (!this.cells) return;
    if (pl.plan) { this.ghostLine(ctx, game, pl); return; }
    const def = BUILDINGS[pl.type], w = def.w || size, h = def.h || size;
    const sx = (pl.tx - pl.ty + (w - h) / 2) * HW, sy = (pl.tx + pl.ty + (w + h) / 2) * HH, seen = game.players[0].explored, map = game.map, bad = [];
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const x = pl.tx + i, y = pl.ty + j, ok = def.wharf ? pl.ok || (yardTile(game, x, y) && facing(map, pl.tx, pl.ty) >= 0) : def.door ? game.tileFree(0, def, x, y) : map.areaFree(x, y, 1) && seen[map.idx(x, y)];
      if (ok) this.flour(ctx, pl.ok ? 'tile_ok' : 'tile_meh', x, y); else bad.push([x, y]);
    }
    this.ring(ctx, { kind: 'building', size, w: def.w, h: def.h, sx, sy }, pl.ok ? '#8df07a' : '#ff6a55');
    ctx.globalAlpha = 0.88; this.R.blit(ctx, this.washed(pl.type, pl.ok, def.wharf ? Math.max(0, facing(map, pl.tx, pl.ty)) : 0), sx, sy); ctx.globalAlpha = 1;
    for (const [x, y] of bad) this.flour(ctx, 'tile_no', x, y); // over the picture, so that it is seen what is in the way
  }
  // The plot is drawn out on the ground in coloured flour, as thresholds are.
  flour(ctx, name, i, j) { ctx.globalAlpha = 0.8; this.R.blit(ctx, EYES.on ? this.tint(name, 0) : this.cell(name, 0), (i - j) * HW, (i + j + 1) * HH); ctx.globalAlpha = 1; }
  // The same small picture in the colours for eyes that see red and green alike: its light and shade stay.
  tint(name, n, size = '') {
    const key = 'eyes' + name + size + n; let f = this.made.get(key); if (f) return f; f = this.cell(name + size, n);
    const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = f.sw; c.height = f.sh; x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh);
    x.globalCompositeOperation = 'color'; x.fillStyle = FILL[name]; x.fillRect(0, 0, f.sw, f.sh); x.globalCompositeOperation = 'soft-light'; x.fillRect(0, 0, f.sw, f.sh); x.globalCompositeOperation = 'destination-in'; x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh);
    this.made.set(key, f = { ...f, img: c, sx: 0, sy: 0 }); return f;
  }
  // a building's picture washed green (it can stand here) or red
  washed(type, ok, look) {
    const key = 'ghost' + type + ok + look + this.sprites.ages[0]; let f = this.made.get(key);
    if (!f) {
      f = clad(this.sprites, type, 0, look); const { late } = f;
      const c = document.createElement('canvas'), x = c.getContext('2d');
      c.width = f.sw; c.height = f.sh; x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh);
      x.globalCompositeOperation = 'source-atop'; x.fillStyle = EYES.on ? (ok ? 'rgba(60,170,255,0.34)' : 'rgba(255,120,0,0.5)') : ok ? 'rgba(90,235,80,0.24)' : 'rgba(235,40,25,0.42)'; x.fillRect(0, 0, f.sw, f.sh);
      f = { ...f, img: c, sx: 0, sy: 0 }; if (!late) this.made.set(key, f); // (its cloth is still on its way: made anew until it is there)
    }
    return f;
  }
  // The row of wall about to be laid, piece by piece; where nothing can be built the ground shows red.
  ghostLine(ctx, game, pl) {
    const row = pl.plan.tiles, N = game.map.size, set = new Set(row.filter((t) => t.ok).map((t) => t.j * N + t.i)), good = game.canAfford(0, pl.plan.cost);
    for (const t of row) if (!t.ok && !t.has) this.flour(ctx, 'tile_no', t.i, t.j);
    ctx.globalAlpha = 0.88;
    for (const t of row.filter((q) => q.ok).sort((a, b) => a.i + a.j - b.i - b.j)) this.R.blit(ctx, this.washed(pl.type, good, this.R.joins(game, t.i, t.j, 0, set)), (t.i - t.j) * HW, (t.i + t.j + 1) * HH);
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
