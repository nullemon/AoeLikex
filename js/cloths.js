// Cloths in the player's colour: awnings, hangings and banners that belong to a building, drawn as a layer of its own over its picture. Only for the eye.
// Group "cloths" in assets/sprites/manifest.json, by the name of the building's own picture (house, house2_a3, gate_x_open_a2): an entry like that of the building, the same foot point (ax, ay), magenta where the
// player's colour goes. `per: 3` with `frames`: a picture each for whole, battered and broken; otherwise the one picture serves all three, and a cloth whose wall has fallen goes with it. A wall has its frames for
// each way its neighbours can stand, like the wall itself. A name without an entry changes nothing. On building sites and ruins nothing hangs. How the files are handed over: docs/cloths.md
import { kindOf } from './sprites.js';
import { BUILDINGS } from './data.js';

// A cloth of which less than this part still has the building behind it, where the whole building had it, has come down.
const HOLDS = 0.6;
const cut = new WeakMap(); // the dyed layer -> what is left of it on a hurt building

export function entry(sprites, e, look, open) {
  const all = sprites.man.cloths; if (!all) return null;
  const l = sprites.looks(kindOf(e) + (open ? '_open' : ''), e.style || sprites.ages[e.owner] || 1); return all[l[(e.def.line ? 0 : look) % l.length]] || null;
}
// The layer for a building as it looks now. f: the picture just drawn; bad: 0 whole, 1 battered, 2 broken. Null when it has none or while it is on its way.
export function clothOf(sprites, e, look, f, bad, open) {
  const m = entry(sprites, e, look, open); if (!m || !f || !f.img || (e.def.line && look > 15)) return null; // (a wall that runs out in open ground: too narrow for a cloth)
  const img = sprites.tint(m.file, e.owner, m.pixel); if (!img) return null;
  const per = m.per || 1, n = m.frames ? ((e.def.line ? look : 0) % (m.frames.length / per)) * per + (per > 1 ? Math.min(bad, per - 1) : 0) : 0, [sx, sy, sw, sh, ax, ay] = m.frames ? m.frames[n] : [0, 0, m.w, m.h, m.ax, m.ay];
  const c = { img, file: m.file, pixel: m.pixel, sx, sy, sw, sh, ax, ay };
  return bad && per === 1 ? left(sprites, e, look, c, f, bad, open) : c;
}
// What still hangs on a hurt building: each cloth (what holds together in the layer) stays or goes as a whole.
function left(sprites, e, look, c, f, bad, open) {
  let all = cut.get(c.img); if (!all) cut.set(c.img, (all = new Map()));
  const key = bad + '|' + c.sx + ',' + c.sy; let q = all.get(key); if (q) return q;
  const whole = sprites.building(kindOf(e) + (open ? '_open' : ''), e.owner, look, e.style); if (!whole.img) return c;
  const W = c.sw, H = c.sh, o = document.createElement('canvas'); o.width = W; o.height = H; const x = o.getContext('2d', { willReadFrequently: true });
  const under = (g) => { x.clearRect(0, 0, W, H); x.drawImage(g.img, g.sx, g.sy, g.sw, g.sh, c.ax - g.ax, c.ay - g.ay, g.sw, g.sh); return x.getImageData(0, 0, W, H).data; };
  const was = under(whole), is = under(f), id = (under(c), x.getImageData(0, 0, W, H)), d = id.data, seen = new Uint8Array(W * H);
  for (let k = 0; k < seen.length; k++) {
    if (seen[k] || !d[k * 4 + 3]) continue; const piece = [k]; seen[k] = 1; let had = 0, has = 0;
    for (let n = 0; n < piece.length; n++) {
      const p = piece[n], i = p % W, j = (p / W) | 0; if (was[p * 4 + 3] > 200) { had++; if (is[p * 4 + 3] > 200) has++; }
      for (let b = Math.max(0, j - 1); b <= Math.min(H - 1, j + 1); b++) for (let a = Math.max(0, i - 1); a <= Math.min(W - 1, i + 1); a++) { const r = b * W + a; if (!seen[r] && d[r * 4 + 3]) { seen[r] = 1; piece.push(r); } }
    }
    if (had && has < had * HOLDS) for (const p of piece) d[p * 4 + 3] = 0;
  }
  x.clearRect(0, 0, W, H); x.putImageData(id, 0, 0); all.set(key, (q = { ...c, img: o, sx: 0, sy: 0 })); return q;
}
// Hang it over a building that has just been drawn, wet when that is wet. strip: [x0, x1] of f, when only a strip was drawn (a gate)
export function hang(R, ctx, e, look, f, { bad, open, strip } = {}) {
  if (!R.sprites.man.cloths || e.def.walkable) return;
  let c = clothOf(R.sprites, e, look, f, bad ?? (f && f.file ? 0 : R.harm.get(e)?.bad || 0), open); if (!c) return; // (the pictures of hurt buildings carry no name of a file)
  if (strip) { // the same strip of it, counted from the foot; the first and the last take what hangs over the sides
    const s = c.pixel / f.pixel, x0 = strip[0] <= 0 ? 0 : Math.max(0, Math.round((strip[0] - f.ax) * s + c.ax)), x1 = strip[1] >= f.sw ? c.sw : Math.min(c.sw, Math.round((strip[1] - f.ax) * s + c.ax)); if (x1 <= x0) return;
    c = { ...c, sx: c.sx + x0, sw: x1 - x0, ax: c.ax - x0 };
  }
  R.blit(ctx, c, e.sx, e.sy); if (R.weather && ctx.globalAlpha === 1) R.weather.soak(ctx, c, e.sx, e.sy);
}
// The building with its cloth in one picture, for whatever is no building of the match: buttons, the book of buildings, the house under the pointer while one chooses a place, the map builder. f: sprites.building(type, owner, look, age).
// Gives f itself when nothing hangs there. While the layer is still on its way: f with `late`, a promise that tells whether it has come.
const made = new WeakMap(); // the dyed layer -> the finished pictures
export function clad(sprites, type, owner, look = 0, age, f = sprites.building(type, owner, look, age)) {
  const def = BUILDINGS[type]; if (!sprites.man.cloths || !def || def.walkable || !f || !f.img) return f;
  const e = { type, owner, def, style: age }, m = entry(sprites, e, look); if (!m) return f;
  const c = clothOf(sprites, e, look, f, 0); if (!c) { const q = sprites.sheets.get(m.file); return (def.line && look > 15) || !q || q.s || q.bad ? f : { ...f, late: q.come }; }
  let all = made.get(c.img); if (!all) made.set(c.img, (all = new Map())); const key = [f.file, f.sx, f.sy, c.sx, c.sy].join(); let q = all.get(key); if (q) return q;
  const s = f.pixel / c.pixel, W = c.sw * s, H = c.sh * s, x0 = Math.min(0, Math.floor(f.ax - c.ax * s)), y0 = Math.min(0, Math.floor(f.ay - c.ay * s)), x1 = Math.max(f.sw, Math.ceil(f.ax - c.ax * s + W)), y1 = Math.max(f.sh, Math.ceil(f.ay - c.ay * s + H)); // a cloth may hang out over the edge of the picture
  const o = document.createElement('canvas'), x = o.getContext('2d'); o.width = x1 - x0; o.height = y1 - y0; x.imageSmoothingEnabled = false; x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, -x0, -y0, f.sw, f.sh); x.drawImage(c.img, c.sx, c.sy, c.sw, c.sh, f.ax - c.ax * s - x0, f.ay - c.ay * s - y0, W, H);
  all.set(key, (q = { ...f, img: o, sx: 0, sy: 0, sw: o.width, sh: o.height, ax: f.ax - x0, ay: f.ay - y0, clad: true })); return q;
}
