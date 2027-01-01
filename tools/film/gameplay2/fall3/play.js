// The fall of the gate in shot 3, laid on the land of the film: pictures of a true fall (sim.py, draw.py), cut by how near each point lies, so that whoever stands before a stone is before it and whoever stands behind is behind.
// T0: the second of the shot at which the ram's head meets the gate; until then the game draws its own gate. Nothing of the game is changed.
import { hang } from '/js/cloths.js';
import { atGate } from '/js/flags.js';
const STEP = 4, HOME = import.meta.url.replace(/[^/]*$/, 'pics/'); // STEP: twelfths of a tile in one slice
export async function fall(K, gate, T0) {
  const { g, R } = K, J = await (await fetch(HOME + 'fall.json')).json(), P = {}, no = Object.keys(J.off).map(Number).sort((a, b) => a - b), HH = 16;
  const read = async (n) => { const b = await createImageBitmap(await (await fetch(HOME + n + '.webp')).blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), c = new OffscreenCanvas(b.width, b.height), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(b, 0, 0); return x.getImageData(0, 0, b.width, b.height); };
  await Promise.all([0, 1, 2, 3, 4, 5].map(async (w) => { for (let i = w; i < no.length; i += 6) { const t = String(no[i]).padStart(3, '0'), [c, n] = await Promise.all([read(t), read('n' + t)]), near = new Uint8Array(n.width * n.height); for (let q = 0; q < near.length; q++) near[q] = n.data[q * 4]; P[no[i]] = { c, near }; } }));
  const at = () => (window.now - T0) * 60, on = () => at() > -0.01, pic = () => { const f = Math.round(at()); let b = no[0]; for (const n of no) if (n <= f) b = n; return b; };
  // ---- the slices: each takes its points and a little of what lies before it, so that no seam is seen
  const S = new Map(); let made = -1, M = Math.ceil(256 / STEP);
  const slice = () => { const n = pic(); if (n === made) return; made = n; for (const s of S.values()) s.f = null; const { c, near } = P[n], W = c.width, H = c.height, from = new Uint32Array(c.data.buffer), box = Array.from({ length: M + 1 }, () => [W, H, 0, 0]);
    const put = (k, x, y) => { const b = box[k]; if (x < b[0]) b[0] = x; if (y < b[1]) b[1] = y; if (x >= b[2]) b[2] = x + 1; if (y >= b[3]) b[3] = y + 1; }, kind = new Uint8Array(W * H);
    for (let y = 0, q = 0; y < H; y++) for (let x = 0; x < W; x++, q++) { if (!from[q]) continue; const k = (from[q] >>> 24) < 255 ? 0 : 1 + Math.floor(near[q] / STEP); kind[q] = k + 1; put(k, x, y); }
    for (let k = 0; k <= M; k++) { const [x0, y0, x1, y1] = box[k]; if (x1 <= x0) continue; const a = Math.max(0, x0 - 2), b = Math.max(0, y0 - 2), w = Math.min(W, x1 + 2) - a, h = Math.min(H, y1 + 2) - b, o = new ImageData(w, h), to = new Uint32Array(o.data.buffer);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const q = (y + b) * W + x + a, v = kind[q]; if (v === k + 1) { to[y * w + x] = from[q]; continue; } if (v <= k + 1 || !k) continue; // a nearer stone: two points of it lie under its edge
        let near1 = false; for (let d = 1; d < 3 && !near1; d++) near1 = (x + a >= d && kind[q - d] === k + 1) || (x + a + d < W && kind[q + d] === k + 1) || (y + b >= d && kind[q - d * W] === k + 1) || (y + b + d < H && kind[q + d * W] === k + 1); if (near1) to[y * w + x] = from[q]; }
      const cv = new OffscreenCanvas(w, h); cv.getContext('2d').putImageData(o, 0, 0); const s = S.get(k) || add(k); s.f = { img: cv, sx: 0, sy: 0, sw: w, sh: h, ax: J.off[n][0] - a, ay: J.off[n][1] - b, pixel: 2 }; } };
  const thing = (d, draw) => { const r = { kind: 'ruin', type: 'fall3', owner: gate.owner, size: 1, w: 1, h: 1, seen: true, look: 1, age: 1, x: gate.x + d / 2, y: gate.y + d / 2, draw }; Object.defineProperty(r, 't', { get: () => 0.1, set() {} }); g.ruins.push(r); return r; };
  const add = (k) => { const s = { f: null }; S.set(k, s); thing(k ? ((k - 0.5) * STEP) / 12 - 8 : -2.1, (ctx) => { if (s.f) R.blit(ctx, s.f, gate.sx0, gate.sy0); }); return s; };
  // ---- cloth and staff go with the stone they hang on
  const cloth = (track, [px, py], [top, deep], draw) => { const r = thing(0, (ctx) => { const q = J.tracks[track][Math.min(J.tracks[track].length - 1, Math.max(0, Math.round(at())))], low = Math.max(0, Math.min(1, (top - q[4]) / deep)); if (low >= 1) return; ctx.save(); ctx.globalAlpha = 1 - low * low; ctx.translate(gate.sx0 + px + q[0], gate.sy0 + py + q[1]); ctx.rotate(q[2]); ctx.scale(1, 1 - 0.7 * low); ctx.translate(-gate.sx0 - px, -gate.sy0 - py); const f = R.onGrid; R.onGrid = (v) => v; try { draw(ctx); } finally { R.onGrid = f; } ctx.restore(); }); K.each(() => { if (!on()) return; const q = J.tracks[track][Math.min(J.tracks[track].length - 1, Math.max(0, Math.round(at())))]; r.x = gate.x + q[3] / 2 + 0.3; r.y = gate.y + q[3] / 2 + 0.3; }); };
  const sheet = () => R.sprites.building(gate.type, gate.owner, 0, gate.style), e = () => ({ ...gate, def: gate.def, sx: gate.sx0, sy: gate.sy0, hp: gate.maxHp });
  cloth('flag', [-45, -124], [1.9, 1.0], (ctx) => atGate(R, ctx, g, e(), g.time + (R.weather ? R.weather.flap || 0 : 0)));
  cloth('far', [-50, -107], [1.25, 0.85], (ctx) => { const f = sheet(); hang(R, ctx, e(), 0, f, { open: false, strip: [0, 92] }); });
  cloth('near', [37.5, -60], [1.25, 0.85], (ctx) => { const f = sheet(); hang(R, ctx, e(), 0, f, { open: false, strip: [190, f.sw] }); });
  // ---- who draws what: the game its gate until the blow, we the stones from then on
  const strip = R.drawStrip.bind(R), ruin = R.drawRuin.bind(R), draw = R.draw.bind(R);
  R.drawStrip = (ctx, s) => { if (s.e !== gate || !on()) strip(ctx, s); };
  R.drawRuin = (ctx, r) => { if (!r.draw) return ruin(ctx, r); if (on()) r.draw(ctx); };
  R.draw = (...a) => { gate.sx0 = (gate.x - gate.y) * 32; gate.sy0 = (gate.x + gate.y) * HH; if (on()) slice(); return draw(...a); };
  for (let k = 0; k <= M; k++) if (k === 0 || (k * STEP / 12 - 8 > -5 && k * STEP / 12 - 8 < 7)) S.has(k) || add(k);
  K.each(() => { gate.hp = gate.maxHp; });
  // ---- whoever runs over the heap goes as high as it lies
  const gait = R.gait.bind(R), high = (x, y) => { const a = Math.max(0, Math.min(58.99, (x + 3) * 10)), b = Math.max(0, Math.min(58.99, (y + 3) * 10)), i = Math.floor(a), j = Math.floor(b), u = a - i, v = b - j, h = J.high; return (h[i][j] * (1 - v) + h[i][j + 1] * v) * (1 - u) + (h[i + 1][j] * (1 - v) + h[i + 1][j + 1] * v) * u; };
  R.gait = (a, u) => { const q = gait(a, u), x = u.x - gate.x, y = gate.y - u.y; if (on() && u.climb && !(u.rung > 0) && Math.abs(x) < 3 && Math.abs(y) < 3 && window.now > T0 + 1.3) u.sy = u.z - high(x, y) * 39.2; return q; };
  // ---- grey dust of stone, thin: a burst at the blow, a trickle from the joints, and low clouds where the mass meets the ground
  const F = R.bits.feats, r = window.mk(77), q = (a, b) => a + (b - a) * r(), dust = (t, x, y, o) => K.when(T0 + t, () => F.puff(gate.x + x, gate.y - y, { tone: 'dark', front: 14, ...o, vy: -(o.vy || 0) }));
  for (let k = 0; k < 14; k++) dust(0.01 + k * 0.006, q(-1.5, -0.7), -0.66, { z: q(0.5, 1.4), vx: q(-0.8, 1), vy: -q(0.5, 2), vz: q(0, 0.7), life: q(0.5, 1.0), size: q(0.7, 1.3), alpha: q(0.9, 1.6) });
  for (let k = 0; k < 13; k++) dust(0.1 + k * 0.009, q(-0.6, 0.6), -0.3, { z: q(0.1, 1.5), vx: q(-0.5, 0.5), vy: -q(0.3, 1.4), vz: 0.2, life: q(0.5, 0.9), size: q(0.6, 1.2), alpha: q(0.8, 1.4) });
  for (let k = 0; k < 16; k++) dust(0.35 + k * 0.03, q(-1.8, 1.9), -0.5, { z: q(0.9, 2.3), vx: 0, vy: -0.2, vz: -0.8, life: q(0.5, 0.9), size: q(0.4, 0.7), alpha: q(0.4, 0.7) });
  for (let k = 0; k < 46; k++) { const x = q(-1.2, 1.3), s = k % 3 ? -1 : 1; dust(0.85 + q(0, 0.75) + 0.1 * (x > 0 ? 1 : 0), x, s * q(0.2, 0.7), { z: q(0.05, 0.4), vx: x * q(0.3, 1.2), vy: s * q(0.8, 2.4), vz: q(0.15, 0.7), drag: q(1.4, 2.2), life: q(1.3, 2.6), size: q(1.1, 2.0), alpha: q(0.5, 0.9), front: s < 0 ? 14 : 0 }); }
  for (let k = 0; k < 14; k++) dust(1.1 + q(0, 0.5), q(-0.9, 1.0), q(-0.4, 0.3), { z: q(0.4, 1.0), vx: q(-0.3, 0.3), vy: 0, vz: q(0.5, 1.1), life: q(1.3, 2.2), size: q(1.1, 2.0), alpha: q(0.4, 0.65), front: 10 });
  return { at, high };
}
