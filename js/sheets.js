// Sprite sheets kept small. Our sheets have at most 256 colours, but a browser unpacks a picture to four bytes for every point: all of them
// together would fill more than a gigabyte. Here a sheet stays as it is in its file, one byte a point and a list of its colours. Only the
// single frames that are being shown become pictures (js/sprites.js), and dyeing one means dyeing its list of colours.
import { freshBytes, freshImage } from './fresh.js';
import { unfold, fold, unfoldOne, T } from './unfold.js';

// A phone or a small computer: there less is kept at hand, and what nobody looks at goes sooner.
export const LEAN = typeof matchMedia === 'function' && (matchMedia('(pointer: coarse)').matches || navigator.deviceMemory <= 4);

// A finished little picture as a bitmap. A canvas costs the browser about 20 kilobytes more than its points, whatever its size; in a long match there are two thousand of them. Where there is no such thing: null.
let press = typeof OffscreenCanvas !== 'undefined' && typeof OffscreenCanvas.prototype.transferToImageBitmap === 'function' ? undefined : null;
export function bitmap(id) { if (press === null) return null; try { press ||= new OffscreenCanvas(1, 1); press.width = id.width; press.height = id.height; (press.g ||= press.getContext('2d')).putImageData(id, 0, 0); return press.transferToImageBitmap(); } catch (e) { press = null; return null; } }
// The points of a picture, be it a canvas or a bitmap.
let glass = null;
export function pointsOf(img, w = img.width, h = img.height) { if (img.getContext) return img.getContext('2d').getImageData(0, 0, w, h).data; glass ||= document.createElement('canvas').getContext('2d', { willReadFrequently: true }); glass.canvas.width = w; glass.canvas.height = h; glass.drawImage(img, 0, 0); return glass.getImageData(0, 0, w, h).data; }
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
let tiny = null;
// What a canvas makes of colours that are partly see-through (it rounds them), so that everything looks as if it had been drawn on one.
export function rounded(colours) {
  tiny = tiny || canvas(256, 1).getContext('2d', { willReadFrequently: true });
  const id = tiny.createImageData(256, 1); id.data.set(colours); tiny.putImageData(id, 0, 0);
  return tiny.getImageData(0, 0, 256, 1).data;
}

const open = new Uint8Array(T * T); // one square, unfolded
export class Sheet {
  // points: one byte each, row by row. Or tiles: the same in folded squares (js/unfold.js). Or full: four bytes a point. colours: 256 times red, green, blue, opacity.
  constructor(w, h, points, colours, full, tiles) { this.width = w; this.height = h; this.points = points; this.colours = colours; this.full = full; this.tiles = tiles; this.dyes = new Map(); }
  get bytes() { const t = this.tiles; return t ? t.data.byteLength + t.at.byteLength + t.fill.byteLength : (this.points || this.full).byteLength; }
  // The list of colours after dye() has gone over it, as whole points. key says which dye it was.
  dyed(key, dye) {
    let p = this.dyes.get(key);
    if (!p) { const d = new Uint8ClampedArray(this.colours); if (dye) dye(d); if (this.dyes.size > 7) this.dyes.clear(); this.dyes.set(key, (p = new Uint32Array(rounded(d).slice().buffer))); }
    return p;
  }
  // A part of it as it is kept: the numbers of its colours, or whole points.
  raw(sx, sy, sw, sh) {
    const s = this.full || this.points, out = s ? new s.constructor(sw * sh) : new Uint8Array(sw * sh), W = this.width;
    if (s) { for (let j = 0; j < sh; j++) out.set(s.subarray((sy + j) * W + sx, (sy + j) * W + sx + sw), j * sw); return out; }
    const { at, fill, data } = this.tiles, cols = Math.ceil(W / T);
    for (let r = Math.floor(sy / T); r * T < sy + sh; r++) for (let c = Math.floor(sx / T); c * T < sx + sw && c < cols; c++) {
      const k = r * cols + c, tw = Math.min(T, W - c * T), n = tw * Math.min(T, this.height - r * T), a = at[k], e = at[k + 1], x0 = Math.max(sx, c * T), x1 = Math.min(sx + sw, c * T + tw), y0 = Math.max(sy, r * T), y1 = Math.min(sy + sh, r * T + n / tw);
      let q = open, o = 0; if (a === e) { if (fill[k]) for (let y = y0; y < y1; y++) out.fill(fill[k], (y - sy) * sw + x0 - sx, (y - sy) * sw + x1 - sx); continue; }
      if (e - a === n) { q = data; o = a; } else unfoldOne(data, a, e, open);
      for (let y = y0; y < y1; y++) for (let i = o + (y - r * T) * tw + x0 - c * T, b = (y - sy) * sw + x0 - sx, z = b + x1 - x0; b < z;) out[b++] = q[i++];
    }
    return out;
  }
  // Copy a part into points `to` that are `W` wide, at x, y.
  lay(to, W, x, y, sx, sy, sw, sh, key, dye) {
    const q = this.raw(sx, sy, sw, sh);
    if (this.full) { if (dye) dye(new Uint8ClampedArray(q.buffer)); for (let j = 0; j < sh; j++) to.set(q.subarray(j * sw, j * sw + sw), (y + j) * W + x); return; }
    const p = this.dyed(key, dye);
    for (let j = 0, a = 0; j < sh; j++) for (let i = 0, b = (y + j) * W + x; i < sw; i++) to[b++] = p[q[a++]];
  }
  // A small sheet of its own with just this part.
  part(sx, sy, sw, sh) { const q = this.raw(sx, sy, sw, sh); return new Sheet(sw, sh, this.full ? null : q, this.colours, this.full ? q : null); }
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
  if (!q) { q = await unfold(file, true); q &&= await fold(q, true); }
  return q && new Sheet(q.w, q.h, null, rounded(q.colours).slice(), null, q.tiles);
}

// Any other picture, by way of a canvas.
async function trace(url) {
  const img = await freshImage(url), w = img.naturalWidth, h = img.naturalHeight, c = canvas(w, h), x = c.getContext('2d', { willReadFrequently: true });
  x.drawImage(img, 0, 0);
  const px = new Uint32Array(x.getImageData(0, 0, w, h).data.buffer), seen = new Map(), points = new Uint8Array(w * h), list = new Uint32Array(256);
  c.width = c.height = 0;
  for (let k = 0; k < px.length; k++) {
    let n = seen.get(px[k]);
    if (n === undefined) { if (seen.size === 256) return new Sheet(w, h, null, null, px); seen.set(px[k], (n = seen.size)); list[n] = px[k]; }
    points[k] = n;
  }
  return new Sheet(w, h, points, new Uint8ClampedArray(list.buffer));
}

export async function openSheet(url, more) {
  const file = await freshBytes(url, more); let s = null;
  try { s = await unpack(file); } catch (e) { /* then the browser's own way */ }
  return s || trace(url);
}
