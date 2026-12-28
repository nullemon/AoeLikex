// Sprite sheets kept small. Our sheets have at most 256 colours, but a browser unpacks a picture to four bytes for every point: all of them
// together would fill more than a gigabyte. Here a sheet stays as it is in its file, one byte a point and a list of its colours. Only the
// single frames that are being shown become pictures (js/sprites.js), and dyeing one means dyeing its list of colours.
import { freshBytes, freshImage } from './fresh.js';
import { unfold } from './unfold.js';

// A phone or a small computer: there less is kept at hand, and what nobody looks at goes sooner.
export const LEAN = typeof matchMedia === 'function' && (matchMedia('(pointer: coarse)').matches || navigator.deviceMemory <= 4);

const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
let tiny = null;
// What a canvas makes of colours that are partly see-through (it rounds them), so that everything looks as if it had been drawn on one.
export function rounded(colours) {
  tiny = tiny || canvas(256, 1).getContext('2d', { willReadFrequently: true });
  const id = tiny.createImageData(256, 1); id.data.set(colours); tiny.putImageData(id, 0, 0);
  return tiny.getImageData(0, 0, 256, 1).data;
}

export class Sheet {
  // points: one byte each, rows `row` bytes apart, the first point at `from`; colours: 256 times red, green, blue, opacity. Or full: four bytes a point.
  constructor(w, h, points, row, from, colours, full) { this.width = w; this.height = h; this.points = points; this.row = row; this.from = from; this.colours = colours; this.full = full; this.dyes = new Map(); }
  get bytes() { return (this.points || this.full).byteLength; }
  // The list of colours after dye() has gone over it, as whole points. key says which dye it was.
  dyed(key, dye) {
    let p = this.dyes.get(key);
    if (!p) { const d = new Uint8ClampedArray(this.colours); if (dye) dye(d); if (this.dyes.size > 7) this.dyes.clear(); this.dyes.set(key, (p = new Uint32Array(rounded(d).slice().buffer))); }
    return p;
  }
  // Copy a part into points `to` that are `W` wide, at x, y.
  lay(to, W, x, y, sx, sy, sw, sh, key, dye) {
    if (this.full) {
      const part = new Uint32Array(sw * sh);
      for (let j = 0; j < sh; j++) part.set(this.full.subarray((sy + j) * this.width + sx, (sy + j) * this.width + sx + sw), j * sw);
      if (dye) dye(new Uint8ClampedArray(part.buffer));
      for (let j = 0; j < sh; j++) to.set(part.subarray(j * sw, j * sw + sw), (y + j) * W + x);
      return;
    }
    const p = this.dyed(key, dye), q = this.points;
    for (let j = 0; j < sh; j++) for (let i = 0, a = this.from + (sy + j) * this.row + sx, b = (y + j) * W + x; i < sw; i++) to[b++] = p[q[a++]];
  }
  // A small sheet of its own with just this part.
  part(sx, sy, sw, sh) {
    const s = this.full || this.points, out = new s.constructor(sw * sh), row = this.full ? this.width : this.row, from = this.full ? 0 : this.from;
    for (let j = 0; j < sh; j++) out.set(s.subarray(from + (sy + j) * row + sx, from + (sy + j) * row + sx + sw), j * sw);
    return new Sheet(sw, sh, this.full ? null : out, sw, 0, this.colours, this.full ? out : null);
  }
}

// A second thread unpacks the sheets (js/unfold.js): a great machine has four or five files of up to eight million points each, and unpacked here they held the game up when the first one appeared. When the thread fails, or is not there, it is done here, bit by bit.
let helper = null, asked = 0; const waiting = new Map();
function hire() {
  if (helper !== null) return;
  helper = false; if (typeof Worker === 'undefined' || typeof document === 'undefined' || !import.meta.resolve) return;
  const quit = () => { helper = false; for (const ok of waiting.values()) ok(null); waiting.clear(); };
  try {
    const w = new Worker(import.meta.resolve('./unfold.js'), { type: 'module' }); w.onerror = w.onmessageerror = () => { quit(); w.terminate(); };
    w.onmessage = ({ data }) => { const ok = waiting.get(data.id); if (ok) { waiting.delete(data.id); ok(data.sheet); } }; helper = w;
  } catch (e) { quit(); }
}
async function unpack(file) {
  hire(); let q = null;
  if (helper) q = await new Promise((ok) => { const id = ++asked; waiting.set(id, ok); helper.postMessage({ id, file }); setTimeout(() => { if (waiting.delete(id)) ok(null); }, 20000); });
  q ||= await unfold(file, true);
  return q && new Sheet(q.w, q.h, q.points, q.row, q.from, rounded(q.colours).slice());
}

// Any other picture, by way of a canvas.
async function trace(url) {
  const img = await freshImage(url), w = img.naturalWidth, h = img.naturalHeight, c = canvas(w, h), x = c.getContext('2d', { willReadFrequently: true });
  x.drawImage(img, 0, 0);
  const px = new Uint32Array(x.getImageData(0, 0, w, h).data.buffer), seen = new Map(), points = new Uint8Array(w * h), list = new Uint32Array(256);
  c.width = c.height = 0;
  for (let k = 0; k < px.length; k++) {
    let n = seen.get(px[k]);
    if (n === undefined) { if (seen.size === 256) return new Sheet(w, h, null, 0, 0, null, px); seen.set(px[k], (n = seen.size)); list[n] = px[k]; }
    points[k] = n;
  }
  return new Sheet(w, h, points, w, 0, new Uint8ClampedArray(list.buffer));
}

export async function openSheet(url, more) {
  const file = await freshBytes(url, more); let s = null;
  try { s = await unpack(file); } catch (e) { /* then the browser's own way */ }
  return s || trace(url);
}
