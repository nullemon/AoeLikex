// The court of the Royal Hall (SABHA in js/data.js): people walk in it, and the right wing, the banner stands and the gateway stand before them.
// The hall is one picture, drawn before everybody in its court. So whoever stands in the court is drawn with those parts cut out of him
// which stand nearer to the eye than he does. Which parts: the picture <name>_front of the hall (tools/blender/hallcourt.py, FRONT=1; manifest
// group "fronts"): red the right wing, green the stands with the gate piers, blue the head of the gateway. This holds for every state of the
// hall, whole, hurt, wet or grown over; while it is being built or falls nothing is cut.
import { TILE_W, TILE_H } from './data.js';
import { freshImage } from './fresh.js';
import { kindOf, royalTent } from './sprites.js';

const HW = TILE_W / 2, HH = TILE_H / 2, BASE = 'assets/sprites/', masks = new Map();
let pad = null;

// The parts, each with the depth it stands at: x + y in tiles from the back corner of the plot (as everything on the map is ordered).
function parts(img, m) {
  const w = img.width, h = img.height, c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0); const src = g.getImageData(0, 0, w, h).data;
  const out = [8, 9, 10, 11, 7, 10, 10.01].map((z, n) => ({ z, d: new ImageData(w, h), any: false, wing: n < 4 })); // the wing in four strips, a tile each; the left stand; the right one; the gate head
  for (let y = 0, k = 0; y < h; y++) for (let x = 0; x < w; x++, k += 4) {
    if (src[k + 3] < 128) continue;
    const u = (x - m.ax) / m.pixel / HW; // tiles to the right of the middle of the plot, on the screen
    const p = out[src[k] > 128 ? Math.max(0, Math.min(3, Math.floor(3 - u))) : src[k + 1] > 128 ? (u < -2.5 ? 4 : 5) : 6];
    p.d.data[k + 3] = 255; p.any = true;
  }
  return out.filter((p) => p.any).map((p) => { // cut close: each is a small part of the whole picture, and there are seven of them for every age
    let x0 = w, y0 = h, x1 = 0, y1 = 0; const d = p.d.data; for (let y = 0, k = 3; y < h; y++) for (let x = 0; x < w; x++, k += 4) if (d[k]) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; y1 = y; }
    const q = document.createElement('canvas'); q.width = x1 - x0 + 1; q.height = y1 - y0 + 1; q.getContext('2d').putImageData(p.d, -x0, -y0); return { z: p.z, c: q, wing: p.wing, x: x0, y: y0 };
  });
}
function front(sprites, name) {
  if (!masks.has(name)) {
    const m = (sprites.man.fronts || {})[name]; masks.set(name, null);
    if (m && typeof document !== 'undefined') freshImage(BASE + m.file).then((img) => masks.set(name, { m, parts: parts(img, m) })).catch(() => {});
  }
  return masks.get(name);
}

// Does somebody at (x, y) stand in the court of a hall? Gives the hall.
export function courtOf(game, x, y) {
  const map = game.map, i = Math.floor(x), j = Math.floor(y); if (!map.inside(i, j)) return null;
  const b = game.byId.get(map.occ[map.idx(i, j)]); return b && b.plan && b.built && !b.dead && b.plan[j - b.ty][i - b.tx] === '.' ? b : null;
}
// Somebody outside the plot, or in one of its two free corners at the back, whose depth is greater than that of the hall although a wing of it stands before him. 'behind': he is drawn before the hall, as
// whoever stands farther back; 'wing': he stands beside the great house and behind the right wing, which is cut out of him as in the court. null: nothing of the hall is before him.
export function sideOf(b, x, y) {
  const u = x - b.tx, v = y - b.ty; if (u > 6 || v > 6 || u < -5 || v < -5 || (u + v + 0.01) * HH < 5 * HH - 1) return null;
  return v < 2 && u > 5 ? (b.built ? 'wing' : null) : u < 0 || v < 0 ? 'behind' : null;
}
// Order of drawing: a hall with a court comes before everybody who can stand in it.
export const depthOf = (b) => (b.tx + b.ty + 5) * HH - 1;
// The picture f of somebody who stands at (sx, sy) on the map, depth z, in the court of b: without what the front parts of the hall hide.
const nameFor = (b, age) => (royalTent(b) ? kindOf(b) : 'sabha' + (age > 1 ? '_a' + age : ''));
export function inCourt(sprites, f, sx, sy, z, b, age) {
  const q = f && f.img && !f.flip && !f.cut && front(sprites, nameFor(b, age)); if (!q) return f;
  const hide = q.parts.filter((p) => (b.tx + b.ty + p.z) * HH > z); if (!hide.length) return f;
  if (!pad) { pad = document.createElement('canvas'); pad.turn = -1; } /* painted anew for every man: never kept (js/render.js put()) */ if (pad.width < f.sw || pad.height < f.sh) { pad.width = Math.max(pad.width, f.sw); pad.height = Math.max(pad.height, f.sh); }
  const g = pad.getContext('2d'), pu = f.pixel || 2, pm = q.m.pixel, s = pu / pm; g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, pad.width, pad.height);
  g.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh); g.globalCompositeOperation = 'destination-out'; g.imageSmoothingEnabled = false;
  const X = ((b.x - b.y) * HW - q.m.ax / pm - (sx - f.ax / pu)) * pu, Y = ((b.x + b.y) * HH - q.m.ay / pm - (sy - f.ay / pu)) * pu;
  for (const p of hide) g.drawImage(p.c, X + p.x * s, Y + p.y * s, p.c.width * s, p.c.height * s);
  return { ...f, img: pad, sx: 0, sy: 0 };
}
// Does the pointer (px, py) lie on the open floor of a court? Not where the right wing is seen before it: that is the hall itself (js/input.js). The gateway and the stands do not count: one looks through them into the court.
export function yardAt(sprites, R, game, px, py) {
  const b = courtOf(game, ...R.pick(px, py)); if (!b) return false;
  const age = b.style || sprites.ages[b.owner] || 1, q = front(sprites, nameFor(b, age)); if (!q) return true;
  const [sx, sy] = R.project(b.x, b.y), k = q.m.pixel / R.cam.zoom, x = Math.round(q.m.ax + (px - sx) * k), y = Math.round(q.m.ay + (py - sy) * k);
  return !q.parts.some((p) => p.wing && p.c.getContext('2d').getImageData(x - p.x, y - p.y, 1, 1).data[3]);
}
