// Loads the Blender-rendered sprite sheets, recolours them per player, and paints terrain tiles.
import { PLAYERS } from './data.js';
import { LOOK } from './looks.js';
import { T_GRASS, T_DIRT, T_WATER, T_FORD, mulberry32 } from './map.js';

const BASE = 'assets/sprites/';
const MIRROR = { 0: 2, 7: 3, 6: 4 }; // directions drawn by flipping another one (older sheets only)
const WORK = { chop: 'attack', mine: 'mine', forage: 'forage', build: 'build' }; // looping villager work -> frames in the sheet
// A fallen soldier: seconds after death at which each stage of decay begins, then the fade.
const FALL = 0.8;
const ROT = [FALL, 5, 10, 15, 22]; // blood pool, bigger pool, discoloured body, bones in rags, bare skeleton
export const BONES_FADE = 32, BONES_GONE = 36, OLD_FADE = 10, OLD_GONE = 14;

function hexRgb(h) {
  const n = parseInt(h.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

export class Sprites {
  constructor() {
    this.man = null;
    this.raw = {}; // file -> HTMLImageElement
    this.tinted = new Map(); // file|owner -> canvas
    this.tiles = {}; // terrain -> [canvas]
    this.icons = new Map();
  }

  async load(onProgress) {
    this.man = await (await fetch(BASE + 'manifest.json')).json();
    const files = new Set();
    for (const group of ['units', 'buildings', 'nodes']) for (const k in this.man[group]) files.add(this.man[group][k].file);
    let done = 0;
    await Promise.all([...files].map((f) => new Promise((res, rej) => {
      const img = new Image();
      img.onload = () => { this.raw[f] = img; onProgress && onProgress(++done / files.size); res(); };
      img.onerror = () => rej(new Error('Could not load ' + f));
      img.src = BASE + f;
    })));
    this.makeTiles();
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
    const [tr, tg, tb] = owner >= 0 ? hexRgb(PLAYERS[owner].color) : [150, 150, 150];
    const id = ctx.getImageData(0, 0, c.width, c.height), d = id.data;
    for (let n = 0; n < d.length; n += 4) {
      if (d[n + 3] < 8) continue;
      const r = d[n], g = d[n + 1], b = d[n + 2], m = r > b ? r : b;
      if (m < 24 || g > m * 0.62 || Math.abs(r - b) > m * 0.45) continue;
      const L = Math.min(1, (m / 255) * 1.12), grey = g / m;
      d[n] = (tr * (1 - grey) + 255 * grey) * L;
      d[n + 1] = (tg * (1 - grey) + 255 * grey) * L;
      d[n + 2] = (tb * (1 - grey) + 255 * grey) * L;
    }
    ctx.putImageData(id, 0, 0);
    c = this.finish(c, pixel ? 0.5 : 1);
    this.tinted.set(key, c);
    return c;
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

  // Frame of a unit animation. t is seconds since the animation started.
  unitFrame(type, owner, dir, anim, t, speed = 2.3) {
    const m = this.man.units[type];
    let flip = false, d = dir;
    if (!m.dirs.includes(d) && MIRROR[d] !== undefined) { d = MIRROR[d]; flip = true; }
    const row = m.dirs.indexOf(d);
    let name = anim;
    if (anim === 'die' && m.anims.rot && t >= FALL) name = 'rot';
    else if (WORK[anim]) name = m.anims[WORK[anim]] ? WORK[anim] : 'attack';
    const [start, count] = m.anims[name] || m.anims.idle;
    let f = 0;
    if (name === 'rot') { while (f < count - 1 && t >= ROT[f + 1]) f++; }
    else if (WORK[anim]) f = Math.floor((t / 1.1) * count) % count;
    else if (anim === 'walk') f = Math.floor(t * speed * 4.2) % count;
    else if (anim === 'attack') f = Math.min(count - 1, Math.floor((t / 0.55) * count));
    else if (anim === 'die') f = Math.min(count - 1, Math.floor((t / (m.anims.rot ? FALL : 0.5)) * count));
    if (m.frames) { // trimmed frames packed in an atlas, drawn pixel for pixel
      const [sx, sy, sw, sh, ax, ay] = m.frames[row * (m.frames.length / m.dirs.length) + start + f];
      return { img: this.tint(m.file, owner, true), sx, sy, sw, sh, ax, ay, flip, pixel: true };
    }
    return { img: this.tint(m.file, owner), sx: (start + f) * m.fw, sy: row * m.fh, sw: m.fw, sh: m.fh, ax: m.ax, ay: m.ay, flip };
  }
  decays(type) { return !!this.man.units[type].anims.rot; }
  // height of a unit above its feet, for health bars
  unitTop(type) { const m = this.man.units[type]; return m.top || m.ay / 2 - 2; }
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
  building(type, owner) {
    const m = this.man.buildings[type];
    return { img: this.tint(m.file, owner, m.pixel), file: m.file, pixel: !!m.pixel, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay };
  }
  node(e) {
    const m = this.man.nodes[e.type === 'tree' ? 'tree' + e.variant : e.type];
    let img = this.raw[m.file];
    if (LOOK.outline) { img = this.tinted.get('o|' + m.file); if (!img) { img = this.finish(this.raw[m.file]); this.tinted.set('o|' + m.file, img); } }
    return { img, file: m.file, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay };
  }

  // Small square picture for buttons and the selection panel.
  icon(kind, type, owner = 0) {
    const key = kind + type + owner;
    if (this.icons.has(key)) return this.icons.get(key);
    const c = document.createElement('canvas');
    c.width = c.height = 96;
    const ctx = c.getContext('2d');
    let s;
    if (kind === 'unit') s = this.unitFrame(type, owner, 1, 'idle', 0);
    else if (kind === 'building') s = this.building(type, owner);
    else s = this.node({ type: type === 'tree' ? 'tree' : type, variant: 0 });
    // find the opaque bounds so the picture fills the button
    const tmp = document.createElement('canvas');
    tmp.width = s.sw; tmp.height = s.sh;
    const tc = tmp.getContext('2d', { willReadFrequently: true });
    tc.drawImage(s.img, s.sx, s.sy, s.sw, s.sh, 0, 0, s.sw, s.sh);
    const d = tc.getImageData(0, 0, s.sw, s.sh).data;
    let x0 = s.sw, y0 = s.sh, x1 = 0, y1 = 0;
    for (let y = 0; y < s.sh; y += 2) for (let x = 0; x < s.sw; x += 2) {
      if (d[(y * s.sw + x) * 4 + 3] > 200) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    }
    const w = Math.max(8, x1 - x0), h = Math.max(8, y1 - y0), k = Math.min(88 / w, 88 / h);
    ctx.imageSmoothingEnabled = !s.pixel;
    ctx.drawImage(tmp, x0, y0, w, h, 48 - (w * k) / 2, 48 - (h * k) / 2, w * k, h * k);
    const url = c.toDataURL();
    this.icons.set(key, url);
    return url;
  }

  // ---------------------------------------------------------------- terrain
  // Each tile picture is 1.5x the tile and fades out at its rim, so neighbours blend softly.
  makeTiles() {
    const W = 192, H = 96;
    const rnd = mulberry32(99);
    const paint = (base, vary, extra) => {
      const c = document.createElement('canvas');
      c.width = W; c.height = H;
      const ctx = c.getContext('2d');
      const id = ctx.createImageData(W, H), d = id.data;
      const gw = 13, gh = 8, grid = [];
      for (let n = 0; n < gw * gh; n++) grid.push(rnd());
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
        const nx = Math.abs(x - W / 2 + 0.5) / (W / 2), ny = Math.abs(y - H / 2 + 0.5) / (H / 2), dd = nx + ny;
        if (dd >= 1) continue;
        const a = dd < 0.7 ? 1 : (1 - dd) / 0.3;
        const fx = (x / W) * (gw - 1), fy = (y / H) * (gh - 1), ix = Math.floor(fx), iy = Math.floor(fy);
        const tx = fx - ix, ty = fy - iy;
        const g00 = grid[iy * gw + ix], g10 = grid[iy * gw + Math.min(gw - 1, ix + 1)];
        const g01 = grid[Math.min(gh - 1, iy + 1) * gw + ix], g11 = grid[Math.min(gh - 1, iy + 1) * gw + Math.min(gw - 1, ix + 1)];
        const blot = (g00 * (1 - tx) + g10 * tx) * (1 - ty) + (g01 * (1 - tx) + g11 * tx) * ty;
        const v = 1 + (blot - 0.5) * vary + (rnd() - 0.5) * vary * (LOOK.flat ? 0.1 : 0.7);
        const n = (y * W + x) * 4;
        d[n] = base[0] * v; d[n + 1] = base[1] * v; d[n + 2] = base[2] * v; d[n + 3] = a * a * (3 - 2 * a) * 255;
      }
      ctx.putImageData(id, 0, 0);
      if (extra) {
        ctx.globalCompositeOperation = 'source-atop';
        extra(ctx);
      }
      return c;
    };
    const many = (n, fn) => Array.from({ length: n }, (_, k) => fn(k));
    this.tiles[T_GRASS] = many(6, () => paint(LOOK.grass, LOOK.vary || 0.2, (ctx) => {
      for (let n = 0; n < (LOOK.flat ? 14 : 90); n++) {
        const x = rnd() * W, y = rnd() * H, l = 3 + rnd() * 4;
        ctx.strokeStyle = rnd() < 0.5 ? 'rgba(140,170,80,0.45)' : 'rgba(60,95,38,0.45)';
        ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + (rnd() - 0.5) * 3, y - l); ctx.stroke();
      }
    }));
    this.tiles[T_DIRT] = many(4, () => paint(LOOK.dirt, LOOK.vary || 0.2, (ctx) => {
      for (let n = 0; n < (LOOK.flat ? 8 : 40); n++) {
        ctx.fillStyle = rnd() < 0.5 ? 'rgba(110,88,58,0.5)' : 'rgba(185,165,125,0.5)';
        ctx.beginPath(); ctx.ellipse(rnd() * W, rnd() * H, 1 + rnd() * 2.5, 0.8 + rnd() * 1.2, 0, 0, 7); ctx.fill();
      }
      for (let n = 0; n < 14; n++) {
        const x = rnd() * W, y = rnd() * H;
        ctx.strokeStyle = 'rgba(120,150,70,0.6)'; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 1, y - 4); ctx.stroke();
      }
    }));
    const water = (base, k) => paint(base, 0.1, (ctx) => {
      ctx.lineWidth = 1.6;
      for (let n = 0; n < 9; n++) {
        const x = 20 + ((n * 37 + k * 23) % 150), y = 12 + ((n * 19 + k * 11) % 72), l = 10 + ((n * 7) % 12);
        ctx.strokeStyle = 'rgba(210,235,245,0.32)';
        ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + l / 2, y - 2.5, x + l, y); ctx.stroke();
      }
    });
    this.tiles[T_WATER] = many(4, (k) => water([54, 108, 142], k));
    this.tiles[T_FORD] = many(4, (k) => paint([104, 146, 150], 0.14, (ctx) => {
      for (let n = 0; n < 26; n++) {
        ctx.fillStyle = rnd() < 0.5 ? 'rgba(150,140,120,0.7)' : 'rgba(95,100,95,0.6)';
        ctx.beginPath(); ctx.ellipse(rnd() * W, rnd() * H, 2 + rnd() * 4, 1.2 + rnd() * 2, 0, 0, 7); ctx.fill();
      }
      ctx.lineWidth = 1.4;
      for (let n = 0; n < 5; n++) {
        const x = 20 + ((n * 41 + k * 29) % 150), y = 12 + ((n * 23 + k * 13) % 72);
        ctx.strokeStyle = 'rgba(225,240,245,0.4)';
        ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + 6, y - 2, x + 12, y); ctx.stroke();
      }
    }));
  }
}
