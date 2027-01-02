// Unpacking a sheet of pictures (a PNG with a list of colours) by hand: one byte a point, as js/sheets.js keeps it. The largest sheets, those of the great machines, have eight million points, so a second thread does it
// (js/sheets.js calls this file as a worker); where there is none the same work is done in small bits between the pictures of the game.
const breath = () => new Promise((ok) => setTimeout(ok, 0));

// file: the bytes. calm: rest now and then, so that nobody waits. Null when it is of another kind or the browser cannot do it.
export async function unfold(file, calm) {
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
    if (calm && j % 64 === 63 && performance.now() - t > 5) { await breath(); t = performance.now(); } // never keep the game waiting
  }
  if (bits === 8) return { w, h, points: q, row, from: 1, colours };
  const wide = new Uint8Array(w * h);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) wide[j * w + i] = i % 2 ? q[j * row + 1 + (i >> 1)] & 15 : q[j * row + 1 + (i >> 1)] >> 4;
  return { w, h, points: wide, row: w, from: 0, colours };
}

// FOLDED TILES. An unpacked sheet lies there for as long as its people are on the map, and with every age more kinds come: 440 MB after three quarters of an hour. More than half of it is nothing at all (the room round the figures).
// So the points are cut into squares of T by T. One that is all of the same colour costs nothing (fill), the others are folded: what has stood there before is only named (so many points, from so far back). That is about a quarter of the
// whole, and a square is open again in a few millionths of a second (js/sheets.js). data: the folded squares one after the other, at: where each begins; one that could not be made smaller lies there as it is.
export const T = 64;
const last = new Int32Array(4096);
// One square s of n points, folded into `to` from `o` on. Gives the end, or -1 when it does not get smaller. Each step: a byte (how many new points, 0-15; how many repeated, less 4, 0-15; 15 goes on in the next bytes), the new points, two bytes: how far back.
function foldOne(s, n, to, o) {
  const end = o + n - 1; let i = 0, from = 0; last.fill(-1);
  const size = (v) => { for (v -= 15; v >= 255; v -= 255) to[o++] = 255; to[o++] = v; };
  while (i + 4 <= n) {
    const v = s[i] | s[i + 1] << 8 | s[i + 2] << 16 | s[i + 3] << 24, h = Math.imul(v, 0x9e3779b1) >>> 20, p = last[h]; last[h] = i;
    if (p < 0 || s[p] !== s[i] || s[p + 1] !== s[i + 1] || s[p + 2] !== s[i + 2] || s[p + 3] !== s[i + 3]) { i++; continue; }
    let m = 4; while (i + m < n && s[p + m] === s[i + m]) m++;
    const fresh = i - from; if (o + fresh + 24 > end) return -1;
    to[o++] = Math.min(15, fresh) << 4 | Math.min(15, m - 4); if (fresh > 14) size(fresh); to.set(s.subarray(from, i), o); o += fresh;
    to[o++] = i - p & 255; to[o++] = i - p >> 8; if (m > 18) size(m - 4);
    i += m; from = i;
  }
  const fresh = n - from; if (o + fresh + 24 > end) return -1;
  if (fresh) { to[o++] = Math.min(15, fresh) << 4; if (fresh > 14) size(fresh); to.set(s.subarray(from, n), o); o += fresh; }
  return o;
}
export function unfoldOne(b, i, end, to) {
  let o = 0;
  while (i < end) {
    const k = b[i++]; let n = k >> 4, c;
    if (n === 15) do n += c = b[i++]; while (c === 255);
    while (n--) to[o++] = b[i++];
    if (i >= end) return;
    let p = o - (b[i] | b[i + 1] << 8); i += 2; n = (k & 15) + 4;
    if (n === 19) do n += c = b[i++]; while (c === 255);
    while (n--) to[o++] = to[p++];
  }
}
export async function fold({ w, h, points, row, from, colours }, calm) {
  const cols = Math.ceil(w / T), rows = Math.ceil(h / T), at = new Uint32Array(cols * rows + 1), fill = new Uint8Array(cols * rows), data = new Uint8Array(w * h), s = new Uint8Array(T * T); let o = 0, t = performance.now();
  for (let r = 0, k = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++, k++) {
      const tw = Math.min(T, w - c * T), th = Math.min(T, h - r * T), n = tw * th; let same = true;
      for (let j = 0, a = from + r * T * row + c * T, q = 0; j < th; j++, a += row) for (let i = 0; i < tw; i++) if ((s[q++] = points[a + i]) !== s[0]) same = false;
      at[k] = o; if (same) { fill[k] = s[0]; continue; }
      const e = foldOne(s, n, data, o); if (e < 0) { data.set(s.subarray(0, n), o); o += n; } else o = e;
    }
    if (calm && performance.now() - t > 5) { await breath(); t = performance.now(); }
  }
  at[cols * rows] = o; return { w, h, colours, tiles: { at, fill, data: data.slice(0, o) } };
}

// The second thread: { id, file } in, { id, sheet } out (null: it could not be done), one after the other, so that several large ones do not lie unpacked twice at the same time.
if (typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope) {
  let turn = Promise.resolve();
  self.onmessage = ({ data: { id, file } }) => { turn = turn.then(() => unfold(file)).then((q) => q && fold(q)).catch(() => null).then((sheet) => self.postMessage({ id, sheet }, sheet ? [sheet.tiles.data.buffer, sheet.tiles.at.buffer, sheet.tiles.fill.buffer] : [])); };
}
