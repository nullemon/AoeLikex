// Sprite sheets kept small. Our sheets have at most 256 colours, but a browser unpacks a picture to four bytes for every point: all of them
// together would fill more than a gigabyte. Here a sheet stays as it is in its file, one byte a point and a list of its colours. Only the
// single frames that are being shown become pictures (js/sprites.js), and dyeing one means dyeing its list of colours.
import { fresh, freshImage } from './fresh.js';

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

const breath = () => new Promise((ok) => setTimeout(ok, 0));

// A PNG with a list of colours, unpacked by hand; null when it is of another kind or the browser cannot do it.
async function unpack(file) {
  if (typeof DecompressionStream === 'undefined') return null;
  const v = new DataView(file), b = new Uint8Array(file);
  if (v.getUint32(0) !== 0x89504e47) return null;
  const w = v.getUint32(16), h = v.getUint32(20), bits = b[24];
  if (b[25] !== 3 || b[28] || (bits !== 8 && bits !== 4)) return null;
  const colours = new Uint8ClampedArray(1024), data = [];
  for (let k = 0; k < 256; k++) colours[k * 4 + 3] = 255;
  for (let p = 8; p < b.length;) {
    const n = v.getUint32(p), kind = v.getUint32(p + 4), d = b.subarray(p + 8, p + 8 + n);
    if (kind === 0x504c5445) for (let k = 0; k * 3 < n; k++) { colours[k * 4] = d[k * 3]; colours[k * 4 + 1] = d[k * 3 + 1]; colours[k * 4 + 2] = d[k * 3 + 2]; } // PLTE
    else if (kind === 0x74524e53) for (let k = 0; k < n; k++) colours[k * 4 + 3] = d[k]; // tRNS
    else if (kind === 0x49444154) data.push(d); // IDAT
    p += n + 12;
  }
  const row = Math.ceil(w * bits / 8) + 1;
  let q = new Uint8Array(await new Response(new Blob(data).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  if (q.length !== row * h) return null;
  let t = performance.now(); // each row may be written as the difference from its neighbours
  for (let j = 0; j < h; j++) {
    const at = j * row, how = q[at];
    if (!how) continue;
    for (let i = at + 1; i < at + row; i++) {
      const a = i > at + 1 ? q[i - 1] : 0, u = j ? q[i - row] : 0, c = j && i > at + 1 ? q[i - row - 1] : 0;
      if (how === 1) q[i] += a; else if (how === 2) q[i] += u; else if (how === 3) q[i] += (a + u) >> 1;
      else { const e = a + u - c, x = Math.abs(e - a), y = Math.abs(e - u), z = Math.abs(e - c); q[i] += x <= y && x <= z ? a : y <= z ? u : c; }
    }
    if (j % 64 === 63 && performance.now() - t > 5) { await breath(); t = performance.now(); } // never keep the game waiting
  }
  if (bits === 8) return new Sheet(w, h, q, row, 1, rounded(colours).slice());
  const wide = new Uint8Array(w * h);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) wide[j * w + i] = i % 2 ? q[j * row + 1 + (i >> 1)] & 15 : q[j * row + 1 + (i >> 1)] >> 4;
  return new Sheet(w, h, wide, w, 0, rounded(colours).slice());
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

export async function openSheet(url) {
  const file = await (await fresh(url)).arrayBuffer(); let s = null;
  try { s = await unpack(file); } catch (e) { /* then the browser's own way */ }
  return s || trace(url);
}
