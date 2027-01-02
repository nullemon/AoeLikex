// What is chosen stays in sight, and the player's soldiers behind a building: where a tree or a building covers a chosen (or pointed at) person, his outline and his ring are drawn over it.
import { faceOf, PLAYERS } from './data.js';
import { Lately } from './lately.js';

const pale = (hex) => [1, 3, 5].map((k) => Math.round(parseInt(hex.slice(k, k + 2), 16) * 0.5 + 127)); // light enough for a dark wall
const DARK = 200; // sprites: the body is solid, its shadow is not

export class Behind {
  constructor(renderer) { this.R = renderer; this.lines = new Lately(); this.sheets = [0, 1].map(() => document.createElement('canvas').getContext('2d')); }

  // The rim of a figure, one pixel pale and one pixel dark, and a faint body inside it.
  line(f, foe) { // foe: the colour of the other side, for its pale line
    let all = this.lines.get(f.img); if (!all) this.lines.set(f.img, (all = new Map()));
    const key = f.sx + ',' + f.sy + (foe ? foe.join() : ''); let c = all.get(key); if (c) return c;
    if (all.size > 400) all.clear();
    const w = f.sw + 2, h = f.sh + 2; c = document.createElement('canvas'); c.width = w; c.height = h;
    const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 1, 1, f.sw, f.sh);
    const px = x.getImageData(0, 0, w, h), d = px.data, solid = new Uint8Array(w * h); for (let k = 0; k < w * h; k++) solid[k] = d[k * 4 + 3] > DARK ? 1 : 0;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const k = j * w + i, rim = !solid[k] && ((i && solid[k - 1]) || (i < w - 1 && solid[k + 1]) || (j && solid[k - w]) || (j < h - 1 && solid[k + w]));
      const edge = solid[k] && !(solid[k - 1] && solid[k + 1] && solid[k - w] && solid[k + w]), c = edge ? foe ? [...foe, 255] : [255, 250, 232, 255] : rim ? [18, 9, 4, 250] : solid[k] ? [34, 18, 9, 150] : [0, 0, 0, 0];
      for (let n = 0; n < 4; n++) d[k * 4 + n] = c[n]; // a pale line with a dark one round it and a dark body: seen on pale granite and on black basalt alike
    }
    x.putImageData(px, 0, 0); all.set(key, c); return c;
  }
  // The picture that may stand before somebody: trees and finished buildings.
  cover(o) {
    const S = this.R.sprites;
    if (o.kind === 'sight') return o.f; // an old pipal, banyan or khejri
    if (o.kind === 'node') return o.type === 'tree' ? S.node(o) : null;
    if (o.kind === 'strip') return o.n === 3 ? S.building(o.e.type + (o.open ? '_open' : ''), o.e.owner, 0, o.e.style) : null;
    return o.kind === 'building' && o.built && !o.def.door && !o.def.walkable ? S.building(o.type, o.owner, o.look ?? o.id, o.style) : null;
  }
  // list: everything on screen, in the order it was drawn
  draw(ctx, list, view, time) {
    // Soldiers behind any building are seen too, chosen or not, everybody's in the colour of his side and the player's own in cream: nobody is to think that his army is gone because a great tent stands before it.
    const all = list.filter((o) => o.kind === 'building' && o.built && !o.def.door && !o.def.walkable && !o.def.line), veiled = (e) => all.some((b) => b.z > e.z && Math.abs(b.sx - e.sx) < 30 + b.size * 34 && b.sy - e.sy < 60 + b.size * 34);
    const men = all.length ? list.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && (e.owner > 0 || (e.owner === 0 && e.type !== 'villager')) && veiled(e)) : [], lost = [...men.filter((e) => !e.owner).slice(0, 60), ...men.filter((e) => e.owner).slice(0, 60)];
    const who = list.filter((e) => e.kind === 'unit' && (view.selected.has(e.id) || e === view.hover)), plain = new Set(lost.filter((e) => !who.includes(e))); who.push(...plain); if (!who.length) return;
    const R = this.R, k = R.k, covers = [], hidden = [], needed = new Set();
    for (const o of [...list, ...(R.old || [])]) { const f = o.kind !== 'unit' && o.kind !== 'ruin' && this.cover(o); if (f && f.img && f.pixel) covers.push([o, f, (o.e || o).sx - f.ax / f.pixel, (o.e || o).sy - f.ay / f.pixel, f.sw / f.pixel, f.sh / f.pixel]); }
    for (const e of who) {
      let over = false;
      for (const c of covers) { const [o, , x, y, w, h] = c; if (o.z > e.z && !(plain.has(e) && o.kind !== 'building') && x < e.sx + 24 && x + w > e.sx - 24 && y < e.sy && y + h > e.sy - 40) { needed.add(c); over = true; } }
      if (over) hidden.push(e);
    }
    if (!hidden.length) return;
    // on a sheet of its own: first what covers them, then of their outlines and rings only what falls on that
    // Only the part of the screen where they stand is worked on: three sheets of the whole screen in every frame were the dearest thing on it.
    const [at, up] = this.sheets, W = R.canvas.width, H = R.canvas.height, pics = new Map(); let x0 = W, y0 = H, x1 = 0, y1 = 0;
    for (const e of hidden) {
      const q = R.gaits && R.gaits.get(e), f = (q && q.f) || R.sprites.unitFrame(faceOf(e), e.owner, e.dir, e.anim, e.animT, e.def.speed, e, time), p = (f && f.pixel) || 1; pics.set(e, f); // the picture he was drawn with
      const l = Math.max(80, f ? f.ax / p + 3 : 0), r = Math.max(80, f ? (f.sw - f.ax) / p + 3 : 0), a = Math.max(60, f ? f.ay / p + 3 : 0), b = Math.max(60, f ? (f.sh - f.ay) / p + 3 : 0); // his picture (a great ship is large) and the ring at his feet
      x0 = Math.min(x0, (e.sx - l) * k + R.ox); x1 = Math.max(x1, (e.sx + r) * k + R.ox); y0 = Math.min(y0, (e.sy - a) * k + R.oy); y1 = Math.max(y1, (e.sy + b) * k + R.oy);
    }
    x0 = Math.max(0, Math.floor(x0)); y0 = Math.max(0, Math.floor(y0)); x1 = Math.min(W, Math.ceil(x1)); y1 = Math.min(H, Math.ceil(y1)); if (x1 <= x0 || y1 <= y0) return;
    for (const q of [at, up]) {
      if (q.canvas.width !== W || q.canvas.height !== H) { q.canvas.width = W; q.canvas.height = H; }
      q.restore(); q.save(); q.setTransform(1, 0, 0, 1, 0, 0); q.globalAlpha = 1; q.beginPath(); q.rect(x0, y0, x1 - x0, y1 - y0); q.clip(); q.clearRect(x0, y0, x1 - x0, y1 - y0); q.setTransform(k, 0, 0, k, R.ox, R.oy);
    }
    for (const [o, f] of needed) R.blit(at, f, (o.e || o).sx, (o.e || o).sy);
    for (const e of hidden) {
      const f = pics.get(e); if (!f || !f.pixel || f.flip) continue;
      const c = this.line(f, plain.has(e) && e.owner ? pale(PLAYERS[e.owner].color) : null);
      if (!plain.has(e)) R.ring(up, e, e.owner === 0 ? '#ffffff' : '#ff5a4d', view.selected.has(e.id) ? 0.8 : 0.4);
      R.blit(up, { img: c, pixel: f.pixel, sx: 0, sy: 0, sw: c.width, sh: c.height, ax: f.ax + 1, ay: f.ay + 1 }, e.sx, e.sy);
    }
    at.setTransform(1, 0, 0, 1, 0, 0); at.globalCompositeOperation = 'source-in'; at.drawImage(up.canvas, 0, 0); at.globalCompositeOperation = 'source-over';
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 0.85; ctx.drawImage(at.canvas, x0, y0, x1 - x0, y1 - y0, x0, y0, x1 - x0, y1 - y0); ctx.restore();
  }
}
