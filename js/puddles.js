// Wet earth and the water that stands on it: cut pixel by pixel from the lie of the land that js/ground.js paints (ruts, trodden yards, furrows, river's edge), so that
// it grows from small spots that run together and shrinks the same way. Kept in pieces of the map, a little of the work in each frame. Only for the eye.
// The water mirrors a sky rendered in Blender (weather_mirror.png, tools/blender/weather.py); where it is shallow the dark earth shows through.
import { TILE_W, TILE_H } from './data.js';
import { groundFields, survey, bumps, STEP, WET, SHORE, BARE, WOOD, TRACK, FIELD, PAVE } from './ground.js';

const HW = TILE_W / 2, HH = TILE_H / 2, C = 256, UNIT = 170, KEEP = 72; // a piece in map pixels, one pixel each; steps of height to a unit; pieces kept
const EVEN = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map((v) => v / 16 - 0.47); // evens out the few steps of tone
const canvas = (w = C, h = C) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);

export class Puddles {
  constructor(mirror, damp) { this.mirror = this.grey(mirror, 256, 256); this.damp = this.grey(damp, 512, 256); this.pieces = new Map(); this.skies = new Map(); this.pen = canvas().getContext('2d'); }
  grey(img, w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0, w, h); const d = x.getImageData(0, 0, w, h).data, o = new Uint8Array(w * h); for (let i = 0; i < o.length; i++) o[i] = d[i * 4]; return o; }

  // How low each pixel lies (128 is the plain field); the water covers what is lower than its level.
  *lie(p, map) {
    const x0 = p.i * C, y0 = p.j * C, F = groundFields(map), N = map.size; if (!this.rough) { this.rough = new Float32Array(C * C); for (let y = 0; y < C; y++) for (let x = 0; x < C; x++) { const soft = (a, b, s) => { const u = x / C, v = y / C, f = (X, Y) => bumps(X / a + s, Y / b + s); return (f(x, y) * (1 - u) + f(x - C, y) * u) * (1 - v) + (f(x, y - C) * (1 - u) + f(x - C, y - C) * u) * v; }; this.rough[y * C + x] = (soft(15, 6.5, 300) - 0.5) * 0.44 + (soft(5, 2.4, 420) - 0.5) * 0.17; } yield; }
    const { G, gw } = survey(map, x0, y0, C, C), gh = G[0].length / gw, place = new Float32Array(gw * gh); yield;
    for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) {
      const n = j * gw + i, x = x0 + i * STEP, y = y0 + j * STEP, I = Math.floor((y / HH + x / HW) / 2), J = Math.floor((y / HH - x / HW) / 2), bare = G[BARE][n], shore = G[SHORE][n];
      let v = (bumps(x / 96 + 5, y / 44 + 60) - 0.5) * 0.62 + (bumps(x / 41 + 90, y / 17) - 0.5) * 0.66 - 0.17;
      v += 0.21 * clamp((bare - 0.25) * 2.5) - 0.30 * clamp((G[WOOD][n] - 0.2) * 2) - 0.12 * clamp(G[PAVE][n]) + 0.16 * clamp((G[FIELD][n] + 0.1) * 5);
      if (shore > 0.03) v += 0.20 * clamp(shore * 6) * clamp((0.36 - shore) * 8); // low ground along the river
      if (F.low && map.inside(I, J)) v += 0.16 * F.low[J * N + I];
      place[n] = v - 3 * clamp((G[WET][n] - 0.40) * 9);
    }
    const H = p.H || new Uint8Array(C * C), T = G[TRACK], P = G[FIELD]; yield;
    for (let y = 0; y < C; y++) {
      const gj = Math.floor((y + 0.5) / STEP), v = (y + 0.5) / STEP - gj, a = gj * gw, b = a + gw;
      for (let x = 0; x < C; x++) {
        const i = Math.floor((x + 0.5) / STEP), u = (x + 0.5) / STEP - i, at = (f) => (f[a + i] * (1 - u) + f[a + i + 1] * u) * (1 - v) + (f[b + i] * (1 - u) + f[b + i + 1] * u) * v, r = this.rough[y * C + x];
        let h = at(place) + r; const track = at(T), plot = at(P);
        if (track < 0.62) { const rut = Math.abs(track - 0.27 + r * 0.12); h += rut < 0.13 ? 0.34 * (1 - rut / 0.13) : -0.05; } // long and narrow in the wheel ruts
        if (plot > 0.08) { const ty = ((y + y0) / HH - (x + x0) / HW) / 2; h -= Math.cos(ty * 12.5664 + 1.14) * 0.16; } // between the furrows
        H[y * C + x] = clamp(128 + h * UNIT, 0, 255);
      }
      if ((y & 31) === 31) yield;
    }
    p.H = H; p.key = '-'; // the old picture stays until the new one is ready
  }
  // The water's level, in steps of height, for how full the land is (0 to 1).
  level(pool) { return 128 + (0.53 - 0.41 * pool ** 0.75) * UNIT; }

  // The sky that drifts through the puddles: heaps of light cloud and the dark between them; sun (0 to 1): warm and low after the rain.
  sky(sun) {
    let t = this.skies.get(sun); if (t) return t; const c = canvas(), x = c.getContext('2d'), id = x.createImageData(C, C), d = id.data;
    for (let n = 0; n < C * C; n++) {
      const q = n % C, y = n >> 8, e = EVEN[(y & 3) * 4 + (q & 3)], m = this.mirror[n] / 255, l = clamp(Math.round((m * 1.05 - 0.12 + e * 0.08) * 8) / 8), w = sun, i = n * 4; // grey heaps in the rain; blue with white, a little warm, after it
      d[i] = (48 + 112 * l) * (1 - w) + (62 + 148 * l) * w; d[i + 1] = (62 + 110 * l) * (1 - w) + (106 + 106 * l) * w; d[i + 2] = (80 + 104 * l) * (1 - w) + (148 + 62 * l) * w; d[i + 3] = 255 * clamp(0.62 + 0.36 * l);
    }
    x.putImageData(id, 0, 0); this.skies.set(sun, (t = this.pen.createPattern(c, 'repeat'))); return t;
  }
  // One piece for one state of the land. base: soaked earth, mud and the bottom of the water; mask: how much of the sky is seen in it; dark: what stands on the bank, upside down.
  *paint(p, key, wet, pool, sun, blue, stands) {
    if (!p.base) { p.base = canvas(); p.mask = canvas(); } const x = p.base.getContext('2d'), id = x.createImageData(C, C), d = id.data, id2 = x.createImageData(C, C), z = id2.data, { H } = p, L = this.level(pool), D = this.damp, ox = ((p.i * C) % 512 + 512) % 512;
    let any = false;
    for (let y = 0, n = 0; y < C; y++) {
      for (let q = 0; q < C; q++, n++) {
        const low = D[y * 512 + ((q + ox) & 511)] / 255, e = EVEN[(y & 3) * 4 + (q & 3)], i = n * 4; // e: evens out the few steps of tone
        let a = wet ? clamp((wet * 1.55 - low) * 2.4 + e * 0.35) * (0.08 + 0.10 * wet + 0.05 * (0.5 - low) + 0.05 * blue) /* only a little darker: more of it looks like land nobody has seen (the owner, 27 December) */ : 0, r = 26 - 6 * blue, g = 23 + 3 * blue, b = 31 + 25 * blue; // blue: the dark of a storm
        if (pool > 0) {
          const dep = (H[n] - L) / UNIT;
          if (dep > 0) { const k = clamp(dep * 3.2), s = dep < 0.012 ? 0 : clamp(Math.round((0.30 + k * 0.95 + e * 0.12) * 8) / 8); r = 33; g = 27; b = 23; a = Math.max(a, 0.36) + 0.16 * k; z[i + 3] = 222 * s; any = true; }
          else if (dep > -0.17) { const k = 1 + dep / 0.17, m = Math.round((k * k * 0.40 + e * 0.05) * 14) / 14; if (m > 0) { const v = m / (m + a); r += (40 - r) * v; g += (29 - g) * v; b += (20 - b) * v; a = a + m * (1 - a) * 0.75; } } // soaked mud, softly into the dry
        }
        if (sun > 0 && wet > 0.2 && H[n] > 122 && !z[i + 3] && ((q * 73 + y * 151 + (q * y >> 3)) & 63) === 0 && this.mirror[(n * 5 + 77) & 65535] > 130) { r = 214; g = 184; b = 132; a = Math.max(a, 0.26 * sun); } // wet earth glints in the low sun
        d[i] = r; d[i + 1] = g; d[i + 2] = b; d[i + 3] = clamp(a) * 255;
      }
      if ((y & 31) === 31) yield;
    }
    x.putImageData(id, 0, 0); p.mask.getContext('2d').putImageData(id2, 0, 0);
    p.dark = null;
    if (any) {
      const x0 = p.i * C, y0 = p.j * C, near = stands.filter(([f, sx, sy]) => { const w = f.sw / (f.pixel || 2), h = f.ay / (f.pixel || 2); return sx + w > x0 && sx - w < x0 + C && sy < y0 + C && sy + h > y0; });
      if (near.length) {
        const c = canvas(), k = c.getContext('2d'); k.imageSmoothingQuality = 'low';
        for (const [f, sx, sy] of near) { const u = 1 / (f.pixel || 2); k.setTransform(1, 0, 0, -0.9, Math.round(sx - x0), Math.round(sy - y0)); k.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, -f.ax * u, -f.ay * u, f.sw * u, f.sh * u); }
        k.setTransform(1, 0, 0, 1, 0, 0); k.globalCompositeOperation = 'source-atop'; k.globalAlpha = 0.45; k.fillStyle = '#1c2430'; k.fillRect(0, 0, C, C); k.globalAlpha = 1; k.globalCompositeOperation = 'destination-in'; k.drawImage(p.mask, 0, 0); p.dark = c;
      }
    }
    p.key = key; p.wet = wet; p.old = false; p.done = this.count; p.any = any; p.pool = pool; p.c = p.c || canvas(); this.mirrorIn(p);
  }
  // The drifting sky and the still bank, laid into the water: a few whole pictures, no single pixels.
  mirrorIn(p) {
    const x = p.c.getContext('2d'), t = Math.floor(this.drift); p.t = t; p.sun = this.sun; x.globalCompositeOperation = 'copy'; x.drawImage(p.base, 0, 0); if (!p.any) return;
    const k = this.pen, dx = t % C, dy = Math.floor(t * 0.3) % C; k.globalCompositeOperation = 'copy'; k.drawImage(p.mask, 0, 0); k.globalCompositeOperation = 'source-in'; k.setTransform(1, 0, 0, 1, dx, dy); k.fillStyle = this.sky(this.sun); k.fillRect(-dx, -dy, C, C); k.setTransform(1, 0, 0, 1, 0, 0);
    x.globalCompositeOperation = 'source-over'; x.drawImage(k.canvas, 0, 0); if (p.dark) { x.globalAlpha = 0.62; x.drawImage(p.dark, 0, 0); x.globalAlpha = 1; }
  }

  // Draws what is in view and works on what is not ready, for some milliseconds. wet, pool, sun: 0 to 1.
  draw(ctx, map, view, { wet, pool, sun, storm, light, drift, plain, stands, rest = 3, ms = 2.5 }) {
    this.drift = drift; this.sun = Math.round(sun * 8) / 8; const F = groundFields(map); if (this.map !== map) { this.map = map; this.pieces.clear(); this.work = null; }
    const [left, right, top, bottom] = view, w = Math.round(wet * 7) / 7, l = Math.round(pool * 18) / 18, s = Math.round(sun * 3) / 3, z = Math.round(storm * 3) / 3, key = w + ' ' + l + ' ' + s + ' ' + z; let want = null; this.count = (this.count || 0) + 1; this.L = this.level(l);
    for (let j = Math.floor(top / C); j * C < bottom; j++) for (let i = Math.floor(left / C); i * C < right; i++) {
      const id = i + ',' + j; let p = this.pieces.get(id); if (!p) this.pieces.set(id, (p = { i, j, key: '' }));
      const off = p.c ? Math.abs(p.wet - w) * 7 : 0; if (off > 2.5 || (off > 1.5 && p.seen < this.count - 2)) p.old = true; else if (off < 0.5) p.old = false; p.seen = this.count; // painted in other weather, perhaps while nobody looked: a dry square among wet ones, until its turn comes
      if (p.c && !p.old) {
        if (p.any && (p.sun !== this.sun || (p.t !== Math.floor(this.drift) && !((i + j * 3 + this.count) & rest)))) this.mirrorIn(p); // a quarter of them in each frame, fewer on a slow device; but one sky for all, or a puddle on two pieces shows the seam
        ctx.drawImage(p.c, i * C, j * C); if (light > 0.02 && p.any) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.28 * light; ctx.drawImage(p.c, i * C, j * C); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; } // the water shows the lightning
      } else if (plain && w) { ctx.fillStyle = plain; ctx.fillRect(i * C, j * C, C, C); }
      const rank = !p.H ? 3 : !p.c || p.old ? 4 : p.key !== key || p.ahead ? 2 : p.worn !== F.worn ? 1 : 0; if (rank && (!want || rank > want.rank || (rank === want.rank && (p.done || 0) < (want.p.done || 0)))) want = { p, rank }; // the one that has waited longest
    }
    if (!want && !this.work && w && this.pieces.size < KEEP) { // nothing is missing in view: one ring of pieces outside it is painted ahead, so that no straight edge comes into the picture while the view moves
      const i0 = Math.floor(left / C) - 1, i1 = Math.ceil(right / C), j0 = Math.floor(top / C) - 1, j1 = Math.ceil(bottom / C);
      for (let j = j0; j <= j1 && !want; j++) for (let i = i0; i <= i1 && !want; i++) {
        if (i > i0 && i < i1 && j > j0 && j < j1) continue; const id = i + ',' + j; let p = this.pieces.get(id); if (!p) this.pieces.set(id, (p = { i, j, key: '' })); p.seen = this.count;
        if (!p.H) want = { p, rank: 3 }; else if (!p.c || Math.abs(p.wet - w) * 7 > 1.5) want = { p, rank: 4, ahead: true }; // ahead: what stands on its bank is not known yet, so it is painted once more when it comes into view
      }
    }
    const end = performance.now() + ms;
    do {
      if (!this.work) { if (!want) break; const p = want.p, anew = want.rank === 3 || want.rank === 1; if (anew) p.worn = F.worn; else p.ahead = !!want.ahead; this.work = anew ? this.lie(p, map) : this.paint(p, key, w, l, s, z, stands); want = null; }
      if (this.work.next().done) this.work = null;
    } while (performance.now() < end);
    if (this.pieces.size > KEEP) for (const [id, p] of this.pieces) if (p.seen < this.count - 60) this.pieces.delete(id);
  }
  // Does water stand here (map pixels)?
  at(x, y) { const i = Math.floor(x / C), j = Math.floor(y / C), p = this.pieces.get(i + ',' + j); return !!(p && p.any && p.H[Math.floor(y - j * C) * C + Math.floor(x - i * C)] > this.level(p.pool)); }
}
