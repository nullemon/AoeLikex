// All sounds are made here in code; nothing is downloaded. A blow, a tool or a falling tree is worked out once as a short recording
// (what rings, what thuds, what scrapes), in a few variants, and then only played back: many at a time cost next to nothing.
const SR = 22050, TWO = Math.PI * 2;

// ---------------------------------------------------------------- the workshop. d: samples, t: seconds, r: () => 0..1
const between = (r, a, b) => a + r() * (b - a);
// Something that rings when struck: list of [pitch, loudness, seconds until it has faded]
function ring(d, t, modes, amp = 1) {
  const n0 = Math.floor(t * SR);
  for (const [f, a, dec] of modes) {
    if (f > SR * 0.46) continue;
    const w = TWO * f / SR, k = Math.exp(-4.6 / (dec * SR)), c = 2 * k * Math.cos(w), kk = k * k, n = Math.min(d.length, n0 + Math.floor(dec * SR * 1.5)); let y1 = 0, y2 = -Math.sin(w) / k;
    for (let i = n0; i < n; i++) { const y = c * y1 - kk * y2; d[i] += y * a * amp; y2 = y1; y1 = y; }
  }
}
// A rush of noise between two pitches. rise: seconds to its loudest, dur: seconds to fade.
function rush(d, r, t, dur, amp, lo, hi, rise = 0.001) {
  const n0 = Math.floor(t * SR), n = Math.min(d.length, n0 + Math.floor((rise + dur * 1.4) * SR)), a = 1 - Math.exp(-TWO * hi / SR), b = 1 - Math.exp(-TWO * lo / SR); let x = 0, x2 = 0, y = 0;
  for (let i = n0; i < n; i++) {
    const s = (i - n0) / SR, e = s < rise ? s / rise : Math.exp(-4.6 * (s - rise) / dur);
    x += a * (r() * 2 - 1 - x); x2 += a * (x - x2); y += b * (x2 - y); d[i] += (x2 - y) * e * amp * 1.8;
  }
}
// A dull blow: a low tone that sinks as it dies away.
function thud(d, t, f0, f1, dur, amp) {
  const n0 = Math.floor(t * SR), n = Math.min(d.length, n0 + Math.floor(dur * 1.3 * SR)); let p = 0;
  for (let i = n0; i < n; i++) { const s = (i - n0) / SR; p += TWO * (f1 + (f0 - f1) * Math.exp(-s * 9 / dur)) / SR; d[i] += Math.sin(p) * Math.exp(-4.6 * s / dur) * Math.min(1, s / 0.002) * amp; }
}
// Wood that cracks: many tiny blows, close together.
function crackle(d, r, t, dur, count, amp, lo = 500, hi = 2200) { for (let k = 0; k < count; k++) ring(d, t + dur * r() ** 1.4, [[between(r, lo, hi), between(r, 0.3, 1), between(r, 0.006, 0.03)]], amp); }
// A throat: a buzzing tone shaped by the mouth. f: [pitch at the start, at the end]
function voice(d, r, t, dur, f, mouth, amp, rough = 0.2) {
  const n0 = Math.floor(t * SR), n = Math.min(d.length, n0 + Math.floor(dur * SR)), st = mouth.map(() => [0, 0]); let p = 0;
  for (let i = n0; i < n; i++) {
    const s = (i - n0) / (n - n0), e = Math.min(1, s * 9) * (1 - s) ** 1.3; p += (f[0] + (f[1] - f[0]) * s) * (1 + rough * 0.3 * (r() - 0.5)) / SR; const x = ((p % 1) * 2 - 1) * (1 - rough) + (r() * 2 - 1) * rough; let y = 0;
    mouth.forEach(([m, q, a], j) => { const z = st[j], k = Math.exp(-TWO * q / SR), v = x * (1 - k) + 2 * k * Math.cos(TWO * m / SR) * z[0] - k * k * z[1]; z[1] = z[0]; z[0] = v; y += v * a; });
    d[i] += y * e * amp;
  }
}
const bar = (f, dec, a = 1) => [[f, a, dec], [f * 2.76, a * 0.8, dec * 0.7], [f * 5.4, a * 0.5, dec * 0.42], [f * 8.93, a * 0.25, dec * 0.25]]; // a bar of iron
const wood = (f, dec, a = 1) => [[f, a, dec], [f * 1.63, a * 0.7, dec * 0.8], [f * 2.71, a * 0.45, dec * 0.6], [f * 4.2, a * 0.2, dec * 0.4]];

// ---------------------------------------------------------------- the sounds. len: seconds; vol; gap: the same again not sooner (ms); kind: fight, work or big
export const SOUNDS = {
  sword: { len: 0.45, vol: 0.5, gap: 60, kind: 'fight', make(d, r) { const f = between(r, 760, 1120); rush(d, r, 0, 0.02, 0.16, 2500, 8000); ring(d, 0, bar(f, 0.30), 0.42); ring(d, 0.004, bar(f * between(r, 1.17, 1.32), 0.22), 0.34); thud(d, 0, 190, 120, 0.05, 0.2); if (r() < 0.5) rush(d, r, 0.03, 0.12, 0.16, 3000, 7500, 0.03); } },
  spear: { len: 0.25, vol: 0.45, gap: 60, kind: 'fight', make(d, r) { ring(d, 0, wood(between(r, 380, 470), 0.05), 0.5); ring(d, 0.002, bar(between(r, 1500, 1900), 0.10), 0.20); rush(d, r, 0, 0.02, 0.4, 1800, 7000); } },
  cut: { len: 0.3, vol: 0.5, gap: 60, kind: 'fight', make(d, r) { rush(d, r, 0, 0.05, 0.35, 1800, 6500, 0.035); thud(d, 0.035, 160, 80, 0.10, 0.6); rush(d, r, 0.035, 0.07, 0.8, 250, 1500); } },
  stab: { len: 0.25, vol: 0.5, gap: 60, kind: 'fight', make(d, r) { thud(d, 0, 135, 70, 0.11, 0.75); rush(d, r, 0.002, 0.045, 0.7, 200, 1000); rush(d, r, 0.05, 0.06, 0.2, 900, 3000, 0.02); } },
  shield: { len: 0.35, vol: 0.55, gap: 60, kind: 'fight', make(d, r) { const f = between(r, 150, 190); thud(d, 0, f * 1.2, f * 0.75, 0.14, 0.8); ring(d, 0, wood(f * 2.1, 0.09), 0.35); rush(d, r, 0, 0.03, 0.6, 300, 2200); } },
  arrowhit: { len: 0.18, vol: 0.4, gap: 70, kind: 'fight', make(d, r) { rush(d, r, 0, 0.02, 0.5, 600, 3000); thud(d, 0.004, 170, 95, 0.07, 0.65); } },
  arrowshield: { len: 0.25, vol: 0.4, gap: 70, kind: 'fight', make(d, r) { const f = between(r, 420, 520); ring(d, 0, wood(f, 0.06), 0.55); rush(d, r, 0, 0.012, 0.5, 1200, 5000); ring(d, 0.05, wood(f * 1.9, 0.03), 0.18); } },
  arrowwall: { len: 0.4, vol: 0.34, gap: 90, kind: 'fight', make(d, r) { ring(d, 0, wood(between(r, 340, 420), 0.05), 0.55); rush(d, r, 0, 0.012, 0.45, 1000, 4500); const f = between(r, 70, 95); for (let k = 0; k < 14; k++) ring(d, 0.012 + k / f / 2, [[f * 6, 1, 0.02]], 0.16 * Math.exp(-k * 0.24)); } }, // the shaft hums on
  arrowground: { len: 0.14, vol: 0.2, gap: 110, kind: 'fight', make(d, r) { rush(d, r, 0, 0.03, 0.7, 250, 1400); thud(d, 0, 140, 90, 0.05, 0.4); } },
  shoot: { len: 0.32, vol: 0.32, gap: 80, kind: 'fight', make(d, r) { const f = between(r, 150, 185); for (let k = 1; k < 8; k++) ring(d, 0, [[f * k * (1 + 0.004 * k * k), 0.8 / k, 0.14 / k ** 0.4]], 0.4); ring(d, 0, wood(560, 0.03), 0.2); rush(d, r, 0.02, 0.13, 0.22, 2200, 7000, 0.03); } },
  tusk: { len: 0.5, vol: 0.8, gap: 120, kind: 'big', make(d, r) { thud(d, 0, 95, 42, 0.30, 0.9); rush(d, r, 0, 0.09, 0.8, 80, 600); voice(d, r, 0.02, 0.30, [88, 70], [[260, 90, 1], [620, 130, 0.5]], 0.5, 0.35); } },
  ram: { len: 0.7, vol: 0.8, gap: 120, kind: 'big', make(d, r) { thud(d, 0, 90, 38, 0.36, 0.9); ring(d, 0, wood(between(r, 120, 160), 0.16), 0.4); rush(d, r, 0, 0.10, 0.7, 100, 900); crackle(d, r, 0.02, 0.40, 18, 0.28); } },
  charge: { len: 0.55, vol: 0.55, gap: 200, kind: 'fight', make(d, r) { [0, 0.07, 0.15, 0.27, 0.33].forEach((t, k) => { thud(d, t, between(r, 120, 150), 62, 0.09, 0.7 - k * 0.09); rush(d, r, t, 0.04, 0.35 - k * 0.04, 200, 1200); }); } },
  death: { len: 0.55, vol: 0.32, gap: 220, kind: 'fight', make(d, r) { const f = between(r, 125, 165); voice(d, r, 0, 0.24, [f * 1.15, f * 0.72], [[640, 90, 1], [1080, 120, 0.55], [2400, 220, 0.16]], 1.0, 0.28); thud(d, 0.26, 110, 58, 0.14, 0.7); rush(d, r, 0.26, 0.09, 0.4, 200, 1300); } },
  horsefall: { len: 0.7, vol: 0.5, gap: 250, kind: 'fight', make(d, r) { voice(d, r, 0, 0.32, [between(r, 520, 600), 330], [[900, 220, 1], [1900, 300, 0.7]], 0.55, 0.4); thud(d, 0.24, 90, 45, 0.24, 0.9); rush(d, r, 0.24, 0.14, 0.6, 120, 1000); } },
  elephantfall: { len: 1.3, vol: 0.85, gap: 400, kind: 'big', make(d, r) { voice(d, r, 0, 0.60, [250, 150], [[480, 150, 1], [1050, 220, 0.7], [1700, 260, 0.3]], 0.8, 0.35); thud(d, 0.52, 70, 32, 0.55, 1); rush(d, r, 0.52, 0.30, 0.8, 60, 600); } },
  chop: { len: 0.3, vol: 0.34, gap: 70, kind: 'work', make(d, r) { const f = between(r, 210, 260); ring(d, 0, wood(f, 0.09), 0.5); thud(d, 0, 170, 100, 0.07, 0.5); rush(d, r, 0, 0.022, 0.7, 700, 4200); crackle(d, r, 0.02, 0.10, 4, 0.14, 900, 2600); } },
  pick: { len: 0.3, vol: 0.26, gap: 70, kind: 'work', make(d, r) { const f = between(r, 1750, 2300); ring(d, 0, [[f, 1, 0.06], [f * 1.57, 0.7, 0.045], [f * 2.4, 0.4, 0.03]], 0.4); thud(d, 0, 210, 140, 0.04, 0.4); rush(d, r, 0, 0.03, 0.25, 1500, 7000); crackle(d, r, 0.05, 0.16, 7, 0.10, 1800, 4500); } },
  pickiron: { len: 0.45, vol: 0.26, gap: 70, kind: 'work', make(d, r) { const f = between(r, 1150, 1400); ring(d, 0, bar(f, 0.26), 0.46); ring(d, 0, [[f * 0.52, 0.5, 0.08]], 0.4); thud(d, 0, 180, 110, 0.05, 0.3); rush(d, r, 0, 0.02, 0.18, 1500, 6500); crackle(d, r, 0.06, 0.18, 5, 0.07, 1200, 3000); } },
  hoe: { len: 0.28, vol: 0.26, gap: 80, kind: 'work', make(d, r) { thud(d, 0, 120, 75, 0.07, 0.55); rush(d, r, 0, 0.05, 0.8, 200, 1300); rush(d, r, 0.06, 0.11, 0.25, 700, 3200, 0.03); } },
  hammer: { len: 0.25, vol: 0.3, gap: 70, kind: 'work', make(d, r) { const f = between(r, 460, 640); ring(d, 0, wood(f, 0.06), 0.6); ring(d, 0, [[f * 5.1, 0.4, 0.03]], 0.4); rush(d, r, 0, 0.012, 0.5, 900, 5000); thud(d, 0, 200, 130, 0.05, 0.4); } },
  axe: { len: 0.3, vol: 0.42, gap: 70, kind: 'fight', make(d, r) { SOUNDS.chop.make(d, r); } }, // a blade in a wooden wall
  pluck: { len: 0.16, vol: 0.10, gap: 140, kind: 'work', make(d, r) { rush(d, r, 0, 0.05, 0.6, 1800, 6000, 0.02); rush(d, r, 0.06, 0.05, 0.4, 2200, 7000, 0.01); } },
  creak: { len: 0.9, vol: 0.4, gap: 200, kind: 'big', make(d, r) { let t = 0; const f = between(r, 330, 420); while (t < 0.8) { ring(d, t, wood(f * (1 + t * 0.25), 0.02), 0.16 + 0.34 * t); t += between(r, 0.8, 1.2) * (0.034 - 0.026 * t); } crackle(d, r, 0.45, 0.4, 14, 0.25); } },
  treefall: { len: 1.2, vol: 0.6, gap: 200, kind: 'big', make(d, r) { rush(d, r, 0, 0.5, 0.45, 900, 5000, 0.05); thud(d, 0.03, 85, 40, 0.32, 0.9); rush(d, r, 0.03, 0.16, 0.7, 90, 800); crackle(d, r, 0.02, 0.5, 26, 0.3, 500, 2600); thud(d, 0.24, 75, 45, 0.16, 0.35); } },
  collapse: { len: 1.9, vol: 0.8, gap: 300, kind: 'big', make(d, r) { rush(d, r, 0, 1.4, 1.1, 50, 420, 0.08); rush(d, r, 0.1, 1.1, 0.25, 700, 3500, 0.2); for (let k = 0; k < 9; k++) thud(d, 0.9 * r() ** 1.3, between(r, 60, 120), 38, between(r, 0.12, 0.35), between(r, 0.25, 0.7)); crackle(d, r, 0, 1.1, 46, 0.3, 300, 1900); } },
  built: { len: 2.0, vol: 0.5, gap: 300, kind: 'big', make(d, r) { ring(d, 0, wood(520, 0.06), 0.4); const f = 587; ring(d, 0.14, [[f * 0.5, 0.35, 1.3], [f, 1, 1.5], [f * 1.19, 0.45, 1.0], [f * 1.5, 0.3, 0.8], [f * 2, 0.55, 0.9], [f * 2.74, 0.25, 0.5], [f * 4.1, 0.15, 0.3]], 0.26); rush(d, r, 0.14, 0.02, 0.2, 2000, 7000); } }, // the last peg, then a brass temple bell
};
const VARIANTS = { built: 1, collapse: 2, treefall: 2, creak: 2, elephantfall: 1, horsefall: 2 };
export function record(name, v) {
  let a = (name.length * 7919 + name.charCodeAt(0) * 104729 + v * 1299709) >>> 0; const r = () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), a | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const s = SOUNDS[name], d = new Float32Array(Math.ceil(s.len * SR)); s.make(d, r);
  let m = 0; for (const x of d) m = Math.max(m, Math.abs(x));
  const tail = Math.floor(SR * 0.02); for (let i = 0; i < d.length; i++) d[i] *= (0.9 / (m || 1)) * Math.min(1, (d.length - i) / tail); // no click at the end
  return d;
}
const MOST = { fight: 8, work: 5, big: 6 }; // heard at the same time, so that a great battle is never a wall of noise

// Starts on the first click, as browsers require.
export class Audio {
  constructor() {
    this.ctx = null; this.muted = false; this.last = {}; this.tapes = {}; this.on = { fight: [], work: [], big: [] };
    this.ear = null; // (x, y) => where that place lies on the screen (-1..1 across and down) and how close the view is (0..1)
    try { this.muted = localStorage.getItem('aoi-muted') === '1'; } catch (e) { /* storage may be unavailable */ }
  }
  start() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    try {
      const c = this.ctx = new (window.AudioContext || window.webkitAudioContext)();
      this.out = c.createGain(); this.out.gain.value = 0.42;
      const press = c.createDynamicsCompressor(); press.threshold.value = -16; press.ratio.value = 5; press.attack.value = 0.004; press.release.value = 0.16;
      this.out.connect(press); press.connect(c.destination);
      if (c.state === 'suspended') c.resume();
      const todo = Object.keys(SOUNDS), next = () => { const n = todo.shift(); if (n) { this.tape(n); setTimeout(next, 40); } }; setTimeout(next, 300); // a little at a time
    } catch (e) { this.ctx = null; }
  }
  setMuted(m) {
    this.muted = m;
    try { localStorage.setItem('aoi-muted', m ? '1' : '0'); } catch (e) { /* ignore */ }
  }
  tape(name) {
    if (!this.tapes[name]) this.tapes[name] = Array.from({ length: VARIANTS[name] || 3 }, (_, v) => { const d = record(name, v), b = this.ctx.createBuffer(1, d.length, SR); b.getChannelData(0).set(d); return b; });
    return this.tapes[name];
  }
  tone(freq, dur, type = 'sine', vol = 0.5, slide = 0, delay = 0) {
    const c = this.ctx, t = c.currentTime + delay;
    const o = c.createOscillator(), g = c.createGain();
    o.type = type;
    o.frequency.setValueAtTime(freq, t);
    if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(30, freq + slide), t + dur);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol, t + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(this.out);
    o.start(t); o.stop(t + dur + 0.02);
  }
  // Something heard on the map at (x, y). Things off the screen are faint, those far away silent; the more there is to hear, the quieter each.
  sound(name, x, y) {
    const s = SOUNDS[name], c = this.ctx, now = c.currentTime; let vol = s.vol, pan = 0;
    if (now - (this.last[name] ?? -9) < s.gap / 1000 * (0.7 + Math.random() * 0.6)) return;
    if (x !== undefined && this.ear) {
      const [h, v, near] = this.ear(x, y), far = Math.max(0, Math.hypot(h, v) - 0.75);
      vol *= Math.exp(-far * 1.9) * near; pan = Math.max(-0.7, Math.min(0.7, h * 0.6));
      if (vol < 0.025) return;
    }
    const live = (k) => { this.on[k] = this.on[k].filter((e) => e > now); return this.on[k]; }, on = live(s.kind);
    if (on.length >= MOST[s.kind]) return;
    vol *= (0.75 + Math.random() * 0.4) / Math.sqrt(1 + on.length * 0.45 + (s.kind === 'work' ? live('fight').length * 0.8 : 0));
    this.last[name] = now;
    const all = this.tape(name), b = c.createBufferSource(), g = c.createGain(), rate = name === 'built' ? 1 : 0.9 + Math.random() * 0.22;
    b.buffer = all[Math.floor(Math.random() * all.length)]; b.playbackRate.value = rate; g.gain.value = vol; b.connect(g);
    if (c.createStereoPanner && pan) { const p = c.createStereoPanner(); p.pan.value = pan; g.connect(p); p.connect(this.out); } else g.connect(this.out);
    on.push(now + Math.min(s.len, 0.45) / rate); b.start();
  }
  play(name, x, y) {
    if (!this.ctx || this.muted) return;
    if (SOUNDS[name]) { this.sound(name, x, y); return; }
    const now = performance.now();
    if (name === 'select' && now - (this.last[name] || 0) < 40) return;
    this.last[name] = now;
    switch (name) {
      case 'select': this.tone(520, 0.07, 'triangle', 0.25); break;
      case 'click': this.tone(440, 0.06, 'square', 0.12); break;
      case 'order': this.tone(330, 0.08, 'triangle', 0.3); this.tone(440, 0.1, 'triangle', 0.3, 0, 0.07); break;
      case 'place': this.sound('hammer'); this.tone(160, 0.12, 'sine', 0.35, -60); break;
      case 'error': this.tone(180, 0.16, 'sawtooth', 0.18, -50); break;
      case 'trained': this.tone(587, 0.1, 'triangle', 0.22); this.tone(784, 0.14, 'triangle', 0.22, 0, 0.09); break;
      case 'alarm': [0, 0.28].forEach((d) => { this.tone(196, 0.24, 'sawtooth', 0.22, 0, d); this.tone(294, 0.24, 'sawtooth', 0.16, 0, d); }); break;
      case 'victory': [392, 523, 659, 784].forEach((f, n) => this.tone(f, 0.4, 'triangle', 0.3, 0, n * 0.16)); break;
      case 'defeat': [392, 330, 262, 196].forEach((f, n) => this.tone(f, 0.5, 'triangle', 0.3, 0, n * 0.22)); break;
    }
  }
}
