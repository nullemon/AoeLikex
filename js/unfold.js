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

// The second thread: { id, file } in, { id, sheet } out (null: it could not be done), one after the other, so that several large ones do not lie unpacked twice at the same time.
if (typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope) {
  let turn = Promise.resolve();
  self.onmessage = ({ data: { id, file } }) => { turn = turn.then(() => unfold(file)).catch(() => null).then((sheet) => self.postMessage({ id, sheet }, sheet ? [sheet.points.buffer] : [])); };
}
