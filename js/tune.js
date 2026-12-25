// A piece of music that is never unpacked as a whole: a minute and a half would be 35 MB. The MP3 stays as it is (2 MB) and is cut at its frames into bodies of six seconds,
// which are unpacked one after another and laid end to end on the clock of the sound. Two bodies overlap by 5 ms, in which one gives way to the other while both hold the very
// same wave, so that nothing is heard of the joints; a round (whole) joins its end to its beginning in the same way. Where a browser cuts MP3 differently, gauge() notices and
// the piece is unpacked as a whole, as before.
const LONG = 6, FADE = 0.005, WARM = 24; // seconds of a body; of an overlap; frames before each body for the decoder to find its feet
const RATES = [44100, 48000, 32000], BITS = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320];
export const sizeOf = (b) => (b ? b.length * b.numberOfChannels * 4 : 0);
export const unpack = (c, bytes) => new Promise((ok, no) => { const p = c.decodeAudioData(bytes, ok, no); if (p && p.catch) p.catch(no); });

// Where the frames of an MP3 lie, and how much silence its maker put before and after (told in the first frame). null: something else than MPEG 1 layer 3.
function frames(u) {
  let o = u[0] === 73 && u[1] === 68 && u[2] === 51 ? 10 + (u[6] << 21 | u[7] << 14 | u[8] << 7 | u[9]) : 0, sr = 0, tag = null; const at = [];
  while (o + 4 <= u.length && u[o] === 255 && (u[o + 1] & 254) === 250) {
    const r = RATES[u[o + 2] >> 2 & 3], bits = BITS[u[o + 2] >> 4]; if (!r || !bits || (sr && r !== sr)) break; sr = r;
    const n = Math.floor(144000 * bits / r) + (u[o + 2] >> 1 & 1); if (o + n > u.length) break;
    const q = o + (u[o + 3] >> 6 === 3 ? 21 : 36), word = String.fromCharCode(...u.subarray(q, q + 4));
    if (!at.length && !tag && (word === 'Xing' || word === 'Info')) { const d = q + 120 + 21; tag = [o, n, u[d] << 4 | u[d + 1] >> 4, (u[d + 1] & 15) << 8 | u[d + 2]]; } else at.push(o);
    o += n;
  }
  return at.length > 3 * WARM && tag && tag[2] ? { at, end: o, sr, tag, before: tag[2] + 529, after: tag[3] } : null;
}
// The frames per step that are a whole number of samples of the clock as well, so that all bodies lie on the same grid.
const step = (sr, rate) => { for (let g = 1; g < 400; g++) if ((g * 1152 * rate) % sr === 0) return g * Math.ceil(WARM / g); return WARM; };
const same = (a, i, b, j, n) => { let e = 0, d = 0; for (let k = 0; k < n; k++) { const x = a[i + k] || 0, y = b[j + k] || 0; e += x * x; d += (x - y) * (x - y); } return e > 1e-7 * n ? d / e : 1; };
const gauges = new WeakMap(); // for each clock and rate: how many samples of the file this browser leaves out at the start of a cut (lost) and altogether (short), or null if cuts do not fit

async function gauge(c, t) {
  const { f, g, u } = t, k = c.sampleRate / f.sr, cut = (a, b) => u.slice(f.at[a], f.at[b]).buffer, head = new Uint8Array(f.tag[1] + f.at[3 * g] - f.at[0]);
  head.set(u.subarray(f.tag[0], f.tag[0] + f.tag[1])); head.set(u.subarray(f.at[0], f.at[3 * g]), f.tag[1]);
  const [A, B, C] = (await Promise.all([unpack(c, head.buffer), unpack(c, cut(0, 3 * g)), unpack(c, cut(g, 3 * g))])).map((b) => b.getChannelData(0));
  // where the music begins in the first, by its length: taken off already, or behind the silence, or behind that and the frame that tells of it
  const raw = 3 * g * 1152, left = raw - A.length / k, a0 = left > f.before * 0.6 ? 0 : left > -576 ? f.before * k : (f.before + 1152) * k, n = Math.round(0.35 * c.sampleRate), from = Math.round(0.3 * c.sampleRate);
  let best = null, least = 1; const guess = Math.round(f.before * k), wide = Math.ceil(2400 * k);
  for (let d = guess - wide; d <= guess + wide; d++) { let e = 0; for (let i = 0; i < 400; i++) { const x = (A[Math.round(a0) + from + i * 13] || 0) - (B[d + from + i * 13] || 0); e += x * x; } if (best === null || e < least) { least = e; best = d; } }
  if (same(A, Math.round(a0) + from, B, best + from, n) > 0.02) return null; // (the two may lie half a sample apart, where the clock runs at another rate than the file)
  const grid = Math.round(g * 1152 * k), warm = Math.round(0.4 * c.sampleRate); if (same(B, grid + warm, C, warm, n) > 1e-3) return null;
  return { lost: f.before - best / k, short: 2 * g * 1152 * k - C.length };
}

export class Tune {
  constructor(c, bytes, info = {}, once = false) { this.c = c; this.u = new Uint8Array(bytes); this.bytes = bytes; this.info = info; this.round = Boolean(info.whole && !once); this.f = frames(this.u); }
  async open() { // ready to begin: the first body is there
    const c = this.c, r = c.sampleRate, f = this.f; let lost = null;
    if (f) { this.g = step(f.sr, r); if (!gauges.has(c)) gauges.set(c, {}); const known = gauges.get(c); try { lost = await (known[f.sr] ||= gauge(c, this)); } catch (e) { lost = null; } }
    this.gauge = lost;
    if (!lost) { this.all = await unpack(c, this.bytes.slice(0)); this.skip = this.info.whole && this.all.duration > this.info.loop + 0.01 ? Math.round(1105 / 44100 * r) : 0; this.size = this.all.length; } else { this.skip = Math.round((f.before - lost.lost) * r / f.sr); this.size = Math.round((f.at.length * 1152 - f.before + 529 - f.after) * r / f.sr); }
    if (this.info.whole) this.size = Math.round(this.info.loop * r);
    this.body = Math.round(LONG * r); this.fade = Math.round(FADE * r); this.parts = Math.max(1, Math.ceil(this.size / this.body)); if (this.parts > 1 && this.size - (this.parts - 1) * this.body < r) this.parts--; // no crumb at the end
    this.duration = this.size / r; this.first = await this.part(0, false); return this;
  }
  // The k-th body with its 5 ms beyond, soft: rising out of the one before it.
  async part(k, soft) {
    const c = this.c, r = c.sampleRate, F = this.fade, from = k * this.body, to = k === this.parts - 1 ? this.size : from + this.body, end = to === this.size, a = this.skip + from; let d = this.all, i = a;
    if (!d) {
      const f = this.f, one = 1152 * r / f.sr, s = Math.max(0, Math.floor(a / one / this.g) - 1) * this.g, e = Math.min(f.at.length, Math.ceil((a + to - from + F) / one) + 4);
      d = await unpack(c, this.u.slice(f.at[s], e < f.at.length ? f.at[e] : f.end).buffer); i = a - Math.round(s * one);
      if (Math.abs((e - s) * one - d.length - this.gauge.short) > 3) { d = this.all ||= await unpack(c, this.u.slice(f.at[0], f.end).buffer); i = a; } // this browser dropped a frame it could not read here: no cut can be trusted
    }
    const n = to - from, o = c.createBuffer(d.numberOfChannels, n + (end && !this.round ? 0 : F), r);
    if (k === 0) this.head ||= Array.from({ length: d.numberOfChannels }, (_, q) => d.getChannelData(q).slice(i, i + F));
    for (let q = 0; q < d.numberOfChannels; q++) {
      const x = o.getChannelData(q); x.set(d.getChannelData(q).subarray(i, i + x.length)); if (end && this.round) x.set(this.head[q], n);
      if (soft) for (let j = 0; j < F; j++) x[j] *= (j + 0.5) / F; if (x.length > n) for (let j = 0; j < F; j++) x[n + j] *= 1 - (j + 0.5) / F;
    }
    return o;
  }
}

// One playing of a tune through the gain g, from the moment at on: never more than the body that sounds and the next one are unpacked.
export class Line {
  constructor(tune, g, at) { this.tune = tune; this.g = g; const r = tune.c.sampleRate; this.at = Math.round(at * r) / r; this.m = 0; this.src = new Map(); this.waiting = 0; this.dead = false; (g.lines ||= new Set()).add(this); this.feed(); }
  get done() { return this.dead ? !this.src.size : !this.tune.round && this.m >= this.tune.parts && !this.src.size && !this.waiting; }
  get held() { let n = 0; for (const b of this.src.values()) n += b; return n; }
  feed() {
    const t = this.tune, c = t.c, r = c.sampleRate;
    while (!this.dead && (t.round || this.m < t.parts)) {
      const m = this.m, k = m % t.parts, when = this.at + (Math.floor(m / t.parts) * t.size + k * t.body) / r; if (m && when > c.currentTime + LONG + 0.5) return;
      this.m++; this.waiting++; const first = m === 0 && t.first; if (first) t.first = null;
      const lay = (b) => {
        this.waiting--; if (this.dead) return; const late = c.currentTime + 0.01 - when; if (late > b.duration) return;
        const s = c.createBufferSource(); s.buffer = b; s.connect(this.g); if (late > 0.01) s.start(0, late); else s.start(when); this.src.set(s, sizeOf(b)); s.onended = () => { this.src.delete(s); this.leave(); };
      };
      if (first) lay(first); else t.part(k, m > 0).then(lay, () => { this.waiting--; });
    }
  }
  stop(at) { this.dead = true; for (const s of this.src.keys()) try { s.stop(at); } catch (e) { /* has ended by itself */ } this.leave(); }
  leave() { if (this.dead && !this.src.size) { this.g.lines.delete(this); if (!this.g.lines.size) this.g.disconnect(); } } // several rounds may ring through the same gain
}
