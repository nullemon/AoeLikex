// The town grows old: algae, moss, tufts and creepers come over walls and houses as the minutes pass (pictures: tools/blender/grow.py).
// Only for the eye: the rules never ask for it. A building carries `clean`, the moment it was last clean, and `lush`, how fast things grow where it
// stands; both are saved with it, and the clock they are told by (game.damp, seconds, running faster in the wet) as well. Everything else follows
// from its number and its place, so a loaded game looks as it did. Mending or a new age of its side makes a building clean again.
import { kindOf } from './sprites.js';
import { T_DIRT, T_WATER, T_FORD } from './map.js';

// seconds after which each of the four steps begins to show, and how long it takes to come
const WALL = [70, 210, 430, 720], HOUSE = [200, 560, 1100, 1900], FADE = [45, 60, 80, 100];
const FORT = /^(wall|gate|tower)/;
const DRY = { tarain: 0.5, tarain2: 0.5, gudapura: 0.6, haldighati: 0.5, chittor: 0.75, kumbhalgarh: 0.85, dewair: 0.8 }; // dusty country, by battle
// minutes that everything has stood before the battle begins: Chittor and Kumbhalgarh were old forts already (a mission can say otherwise: `aged`)
const AGED = { chittor: 28, kumbhalgarh: 22, dewair: 20, mahoba: 20, kalinga: 15, gudapura: 15, gogunda: 12, mohi: 12 };
const RUIN = [80, 125], RUIN_IN = 10; // a ruin is taken back much faster, as fast as bones bleach, but not before its fire is out
const RAIN = 0.4; // that much faster in full wet: rain lasts 15 to 30 minutes, and a town should come out of it greener, not a jungle
const KEEP = 60; // masked pictures of damaged buildings kept at one time
const hash = (n) => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
const soft = (x) => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };

export class Weathering {
  constructor(renderer, sprites) { this.R = renderer; this.sprites = sprites; this.state = new WeakMap(); this.masks = new Map(); this.game = null; this.next = 0; this.on = true; }

  // Once a frame; the work is done once a second of play.
  update(game) {
    if (this.game !== game) { this.game = game; this.next = 0; this.last = game.time; this.masks.clear(); }
    if (game.time < this.next) return;
    this.next = game.time + 1;
    const wet = (this.R.weather && this.R.weather.wet) || 0, old = game.damp === undefined && game.time > 5; // a game saved before there was moss
    game.damp = (game.damp ?? game.time) + Math.max(0, game.time - this.last) * (1 + RAIN * wet); this.last = game.time;
    const aged = game.mission && (game.mission.aged ?? AGED[game.mission.id]); // minutes that everything has stood before the battle, or a function of the building
    for (const e of game.ents) {
      if (e.kind !== 'building' || !e.built || e.dead || e.def.walkable) continue;
      const age = game.players[e.owner] ? game.players[e.owner].age : 1, s = this.state.get(e);
      if (e.clean === undefined) {
        const min = aged && game.time < 5 ? (typeof aged === 'function' ? aged(e) || 0 : aged) : 0;
        e.clean = game.damp - (min ? min * 60 : old ? game.damp * (0.35 + 0.6 * hash(e.id)) : 0);
      }
      if (e.lush === undefined) e.lush = this.lush(game, e);
      if (!s) { this.state.set(e, { hp: e.hp, age }); continue; }
      if (s.age !== age && e.style === undefined) e.clean = game.damp; // rebuilt in the manner of the new age
      else if (e.hp > s.hp + 0.01) e.clean += (game.damp - e.clean) * Math.min(1, (e.hp - s.hp) / Math.max(1, e.maxHp - s.hp)); // scrubbed as far as it is mended
      s.age = age; s.hp = e.hp;
    }
  }
  // How quickly things grow here: water and trees near by, bare dry earth, and a pace of its own that changes gently from one neighbour to the next.
  lush(game, e) {
    const map = game.map; let wet = 0, dry = 0, n = 0, trees = 0;
    for (let j = -6; j <= 6; j++) for (let i = -6; i <= 6; i++) {
      const x = Math.floor(e.x) + i, y = Math.floor(e.y) + j; if (!map.inside(x, y)) continue;
      const t = map.terrain[map.idx(x, y)]; n++; if (t === T_WATER || t === T_FORD) wet++; else if (t === T_DIRT) dry++;
      const o = map.occ[map.idx(x, y)], k = o && game.byId.get(o); if (k && k.type === 'tree') trees++;
    }
    n = Math.max(1, n);
    const land = Math.min(0.35, wet / n * 1.4) + Math.min(0.3, trees / n * 1.5) - Math.min(0.2, dry / n * 0.3);
    const wave = Math.sin(e.x * 0.9 + game.seed % 7) * Math.sin(e.y * 0.8 + game.seed % 5) * 0.14 + (hash(e.id) - 0.5) * 0.36;
    return Math.round((1 + land) * (1 + wave) * ((game.mission && DRY[game.mission.id]) || 1) * 100) / 100;
  }
  // How far it has come: [step that is there already (0 to 4), how much of the next one shows].
  growth(e) {
    if (e.clean === undefined || !this.game || this.game.damp === undefined) return [0, 0];
    const between = Math.min(1, Math.max(0, this.game.time - this.last)), t = (this.game.damp + between - e.clean) * (e.lush || 1), T = FORT.test(e.type) ? WALL : HOUSE; let k = 0;
    while (k < 4 && t >= T[k] + FADE[k]) k++;
    return [k, k < 4 ? soft((t - T[k]) / FADE[k]) : 0];
  }

  // Lay the growth over a building that has just been drawn. f: the picture that was drawn, open: with the leaves of the gate swung back; cut: [x0, x1] of f, when only a strip was drawn
  draw(ctx, e, look, f, open, cut) {
    if (!this.on || !f) return;
    const [k, more] = this.growth(e);
    if (!k && !more) return;
    const key = this.key(e, look), m = this.sheet('grows', key); if (!m || !this.fits(m, this.sprites.man.buildings[key])) return;
    const whole = this.sprites.building(e.type + (open ? '_open' : ''), e.owner, e.def.line ? look % 16 : look, e.style); let at = 0; // (on the end of a wall only what still stands of the whole piece is overgrown)
    const pieces = m.frames.length / m.per;
    if (pieces > 1 && pieces < 16) at = Math.floor(hash(e.tx * 3.7 + e.ty * 11.3) * pieces) * m.per;
    else if (pieces > 1) { // a wall: straight pieces have more than one picture
      const n = look % 16, extra = (pieces - 16) / 2, v = n === 3 || n === 12 ? Math.floor(hash(e.tx * 3.7 + e.ty * 11.3) * (extra + 1)) : 0;
      at = (v ? 16 + (v - 1) * 2 + (n === 12 ? 1 : 0) : n) * m.per;
    }
    const was = ctx.globalAlpha;
    if (k) this.lay(ctx, e, m, at + k - 1, f, whole, cut);
    if (more > 0.02) { ctx.globalAlpha = was * more; this.lay(ctx, e, m, at + k, f, whole, cut); ctx.globalAlpha = was; }
  }
  key(e, look) { const l = this.sprites.looks(kindOf(e), e.style || this.sprites.ages[e.owner] || 1); return l[look % l.length]; }
  lay(ctx, e, m, n, f, whole, cut) {
    let p = this.frame(m, n); if (!p) return;
    if (f.img !== whole.img && !(p = this.torn(m, n, p, f, whole))) return;
    if (cut) { // the same strip of it
      const x0 = cut[0] <= 0 ? 0 : Math.max(0, cut[0] - f.ax + p.ax), x1 = cut[1] >= f.sw ? p.sw : Math.min(p.sw, cut[1] - f.ax + p.ax);
      if (x1 <= x0) return;
      p = { ...p, sx: p.sx + x0, sw: x1 - x0, ax: p.ax - x0 };
    }
    this.R.blit(ctx, p, e.sx, e.sy);
  }
  frame(m, n) { return this.sprites.plain(m, n); }
  // Was the growth made for this very picture? After a building has been modelled anew it must be made again.
  fits(m, b, last) {
    if (m.ok === undefined) { const f = !b ? [] : b.frames ? b.frames[last ? b.frames.length - 1 : 0].slice(2) : [b.w, b.h, b.ax, b.ay]; m.ok = !m.of || m.of.join() === f.join(); }
    return m.ok;
  }
  sheet(group, key) {
    const m = (this.sprites.man[group] || {})[key];
    return m && this.sprites.sheet(m.file) ? m : null;
  }
  // On a damaged building only what still stands is overgrown: the growth is kept where its picture is the same as the whole one, and what hangs on to that.
  torn(m, n, p, f, whole) {
    const key = m.file + n + '|' + f.sw + ',' + f.sh + ',' + f.ax + ',' + f.ay + '|' + whole.sw; let c = this.masks.get(key);
    if (c) { this.masks.delete(key); this.masks.set(key, c); return c; }
    const at = Math.floor(performance.now() / 16); if (this.busy === at) return null; this.busy = at; // one in a frame is enough
    const W = p.sw, H = p.sh, take = (g) => { const o = document.createElement('canvas'); o.width = W; o.height = H; const q = o.getContext('2d', { willReadFrequently: true }); q.drawImage(g.img, g.sx, g.sy, g.sw, g.sh, p.ax - g.ax, p.ay - g.ay, g.sw, g.sh); return [q.getImageData(0, 0, W, H), o, q]; };
    const [grown, canvas, q] = take(p), a = new Uint32Array(take(f)[0].data.buffer), b = new Uint32Array(take(whole)[0].data.buffer), g = new Uint32Array(grown.data.buffer), ok = new Uint8Array(W * H);
    const wall = (v) => v >>> 24 > 200;
    for (let i = 0; i < g.length; i++) if (g[i] && wall(b[i]) && a[i] === b[i]) ok[i] = 1;
    for (let r = 1; r < 13; r++) for (let i = W + 1; i < g.length - W - 1; i++) if (!ok[i] && g[i] && !wall(b[i]) && !wall(a[i])) for (const s of [1, -1, W, -W, W + 1, W - 1, -W - 1, 1 - W]) if (ok[i + s] && ok[i + s] <= r) { ok[i] = r + 1; break; }
    for (let i = 0; i < g.length; i++) if (!ok[i]) g[i] = 0;
    q.putImageData(grown, 0, 0);
    c = { img: canvas, pixel: p.pixel, sx: 0, sy: 0, sw: W, sh: H, ax: p.ax, ay: p.ay }; this.masks.set(key, c);
    if (this.masks.size > KEEP) this.masks.delete(this.masks.keys().next().value);
    return c;
  }
  // A ruin is swallowed by green before it goes. alpha: how much of the ruin itself is left to see
  ruin(ctx, r, alpha, way = 0) { // way: the second pair of pictures, of a wall that runs the other way
    if (!this.on || r.t < RUIN[0]) return;
    const looks = this.sprites.looks(kindOf(r), r.age || 1), key = looks[r.look % looks.length], m = this.sheet('wilds', key);
    if (!m || !this.fits(m, this.sprites.man.falls[key], true)) return;
    let k = RUIN.length - 1; while (r.t < RUIN[k]) k--;
    const p = Math.min(1, (r.t - RUIN[k]) / RUIN_IN);
    if (k && p < 1) { ctx.globalAlpha = alpha; this.R.blit(ctx, this.frame(m, k - 1 + 2 * way), r.sx, r.sy); }
    ctx.globalAlpha = alpha * soft(p); this.R.blit(ctx, this.frame(m, k + 2 * way), r.sx, r.sy); ctx.globalAlpha = 1;
  }
}
