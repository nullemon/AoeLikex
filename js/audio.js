// Every sound of the game but the music and the voices. Two sources: recorded takes (assets/sound, further down in this file), which are what is normally heard, and a workshop that
// works sounds out in code (what rings, what thuds, what scrapes). The workshop stands in while a recording is not there yet, and makes the few that have none (death, ballhit, egret, kite).
import { heard } from './access.js';
import { levels, keep, strength, partOf } from './volume.js';
import { stamped } from './fresh.js';
import { TAKES } from './takes.js';
import { sizeOf, unpack } from './tune.js';
import { TAKES2 } from './takes2.js';
import * as weight from './weight.js'; // the second set of sounds, behind a switch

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
// So loud that the ear overflows: the peak is pressed flat, what follows it stands out.
function burst(d, k) { for (let i = 0; i < d.length; i++) d[i] = Math.tanh(d[i] * k); }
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
// An animal's call. tune: [[moment 0..1, pitch], ...]; own: how loud each overtone of the throat is, or how fast they fade (a number);
// mouth: what is let through ([pitch, width, loudness]), none for a plain whistle; hoarse: breath and roughness; beat: [times a second, depth] of a bleat or trill; swell: [[moment, loudness], ...]
const along = (list, s) => { let k = 0; while (k < list.length - 2 && s > list[k + 1][0]) k++; const [a, p] = list[k], [b, q] = list[k + 1], u = Math.max(0, Math.min(1, (s - a) / (b - a))); return p + (q - p) * u * u * (3 - 2 * u); };
function call(d, r, t, dur, { tune, own = 1, mouth = null, hoarse = 0.05, beat = null, swell = [[0, 0], [0.08, 1], [0.7, 0.8], [1, 0]], shake = 0.01 }, amp) {
  const n0 = Math.floor(t * SR), n = Math.min(d.length, n0 + Math.floor(dur * SR)), st = mouth ? mouth.map(() => [0, 0]) : null, top = Math.max(...tune.map((q) => q[1])), many = Math.max(1, Math.min(Array.isArray(own) ? own.length : 26, Math.floor(SR * 0.44 / top)));
  const part = Array.from({ length: many }, (_, k) => (Array.isArray(own) ? own[k] : (k + 1) ** -own)); let p = r(), w = 0, f = 0, e = 0, c = 0; const ph = r() * 6.28;
  for (let i = n0; i < n; i++) {
    const s = (i - n0) / (n - n0);
    if (!((i - n0) & 7)) { w += (r() - 0.5 - w * 0.02) * 0.35; f = along(tune, s) * (1 + shake * w) / SR; e = along(swell, s); if (beat) { const b = Math.sin(TWO * beat[0] * s * dur + ph); e *= 1 - beat[1] * (0.5 + 0.5 * b); f *= 1 + 0.05 * beat[1] * b; } c = hoarse * (0.6 + 0.4 * r()); }
    p += f; let x = 0; for (let k = 0; k < many; k++) x += part[k] * Math.sin(TWO * p * (k + 1));
    x = x * (1 - c) + (r() * 2 - 1) * c * 1.6; let y = x;
    if (mouth) { y = 0; for (let j = 0; j < mouth.length; j++) { const [m, q, a] = mouth[j], z = st[j], k = Math.exp(-TWO * q / SR), v = x * (1 - k) * 2 * Math.sin(TWO * m / SR) + 2 * k * Math.cos(TWO * m / SR) * z[0] - k * k * z[1]; z[1] = z[0]; z[0] = v; y += v * a; } }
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
  // gunpowder: the pan hisses, the charge cracks, the plain gives the noise back
  matchlock: { len: 0.95, vol: 0.38, gap: 60, kind: 'fight', make(d, r) { rush(d, r, 0, 0.03, 0.22, 2500, 9000, 0.012); const t = 0.035; rush(d, r, t, 0.05, 2.0, 400, 8000); rush(d, r, t, 0.22, 2.0, 110, 2200); thud(d, t, 190, 62, 0.20, 1.5); rush(d, r, t + 0.09, 0.60, 0.7, 110, 1000, 0.05); rush(d, r, t + between(r, 0.22, 0.29), 0.45, 0.4, 140, 750, 0.06); burst(d, 2.4); } },
  cannon: { len: 2.6, vol: 0.62, gap: 90, kind: 'big', make(d, r) { rush(d, r, 0, 0.05, 0.12, 2000, 8000, 0.02); const t = 0.05; rush(d, r, t, 0.05, 2.0, 300, 6000); rush(d, r, t, 0.55, 2.2, 35, 700); thud(d, t, 105, 30, 0.75, 1.5); thud(d, t + 0.01, 62, 28, 1.1, 1.2); ring(d, t, bar(between(r, 205, 235), 0.55), 0.14); rush(d, r, t + 0.22, 1.7, 1.9, 40, 420, 0.12); rush(d, r, t + between(r, 0.5, 0.62), 1.3, 1.0, 60, 500, 0.14); burst(d, 2.6); } },
  ballstone: { len: 1.1, vol: 0.8, gap: 90, kind: 'big', make(d, r) { rush(d, r, 0, 0.03, 1.4, 500, 6000); thud(d, 0, 120, 45, 0.24, 1.0); ring(d, 0, wood(between(r, 190, 240), 0.08), 0.4); rush(d, r, 0.01, 0.30, 0.8, 90, 1300); crackle(d, r, 0.05, 0.85, 34, 0.26, 500, 2600); } },
  ballearth: { len: 0.7, vol: 0.6, gap: 90, kind: 'big', make(d, r) { thud(d, 0, 100, 38, 0.30, 1.0); rush(d, r, 0, 0.14, 1.0, 70, 900); for (let k = 0; k < 10; k++) rush(d, r, 0.14 + 0.4 * r(), 0.03, 0.18, 300, 1700); } },
  ballhit: { len: 0.3, vol: 0.42, gap: 60, kind: 'fight', make(d, r) { rush(d, r, 0, 0.02, 0.7, 400, 2600); thud(d, 0, 150, 70, 0.12, 0.8); } },
  ricochet: { len: 0.55, vol: 0.26, gap: 160, kind: 'fight', make(d, r) { rush(d, r, 0, 0.012, 0.8, 1500, 8000); ring(d, 0, [[between(r, 1500, 2100), 0.5, 0.06]], 0.4); const f = between(r, 1500, 1900), n = Math.floor(0.4 * SR); let p = 0; for (let i = 0; i < n; i++) { const s = i / SR; p += TWO * f * (1 - 1.1 * s) / SR; d[i + 200] += Math.sin(p + 0.8 * Math.sin(TWO * 34 * s)) * Math.min(1, s / 0.02) * Math.exp(-s * 9) * 0.35; } } },
  ramrod: { len: 0.75, vol: 0.2, gap: 160, kind: 'fight', make(d, r) { for (const t of [0.01, 0.24, 0.46]) { rush(d, r, t, 0.09, 0.35, 900, 4500, 0.05); ring(d, t + 0.09, bar(between(r, 900, 1050), 0.05), 0.14); ring(d, t + 0.09, wood(between(r, 420, 500), 0.04), 0.4); thud(d, t + 0.09, 170, 110, 0.05, 0.4); } } },
  ramming: { len: 1.0, vol: 0.4, gap: 250, kind: 'big', make(d, r) { for (const t of [0.01, 0.42]) { rush(d, r, t, 0.16, 0.5, 250, 1600, 0.10); thud(d, t + 0.17, 105, 62, 0.13, 0.8); ring(d, t + 0.17, wood(between(r, 170, 200), 0.09), 0.5); ring(d, t + 0.17, bar(between(r, 330, 370), 0.22), 0.07); } } },
  gunfall: { len: 1.5, vol: 0.75, gap: 300, kind: 'big', make(d, r) { ring(d, 0, wood(between(r, 230, 280), 0.07), 0.6); crackle(d, r, 0, 0.45, 26, 0.4, 350, 1900); thud(d, 0.22, 85, 36, 0.35, 1.0); rush(d, r, 0.22, 0.2, 0.7, 80, 800); ring(d, 0.34, bar(between(r, 150, 175), 0.7), 0.22); thud(d, 0.62, 95, 50, 0.18, 0.6); ring(d, 0.62, bar(168, 0.4), 0.10); } },
  sabre: { len: 0.45, vol: 0.5, gap: 60, kind: 'fight', make(d, r) { rush(d, r, 0, 0.05, 0.34, 2600, 9000, 0.05); ring(d, 0.05, bar(between(r, 1350, 1650), 0.24), 0.16); thud(d, 0.055, 165, 85, 0.09, 0.5); rush(d, r, 0.055, 0.08, 0.7, 350, 2300); } },
  chop: { len: 0.3, vol: 0.34, gap: 70, kind: 'work', make(d, r) { const f = between(r, 210, 260); ring(d, 0, wood(f, 0.09), 0.5); thud(d, 0, 170, 100, 0.07, 0.5); rush(d, r, 0, 0.022, 0.7, 700, 4200); crackle(d, r, 0.02, 0.10, 4, 0.14, 900, 2600); } },
  pick: { len: 0.3, vol: 0.26, gap: 70, kind: 'work', make(d, r) { const f = between(r, 1750, 2300); ring(d, 0, [[f, 1, 0.06], [f * 1.57, 0.7, 0.045], [f * 2.4, 0.4, 0.03]], 0.4); thud(d, 0, 210, 140, 0.04, 0.4); rush(d, r, 0, 0.03, 0.25, 1500, 7000); crackle(d, r, 0.05, 0.16, 7, 0.10, 1800, 4500); } },
  pickiron: { len: 0.45, vol: 0.26, gap: 70, kind: 'work', make(d, r) { const f = between(r, 1150, 1400); ring(d, 0, bar(f, 0.26), 0.46); ring(d, 0, [[f * 0.52, 0.5, 0.08]], 0.4); thud(d, 0, 180, 110, 0.05, 0.3); rush(d, r, 0, 0.02, 0.18, 1500, 6500); crackle(d, r, 0.06, 0.18, 5, 0.07, 1200, 3000); } },
  hoe: { len: 0.28, vol: 0.26, gap: 80, kind: 'work', make(d, r) { thud(d, 0, 120, 75, 0.07, 0.55); rush(d, r, 0, 0.05, 0.8, 200, 1300); rush(d, r, 0.06, 0.11, 0.25, 700, 3200, 0.03); } },
  hammer: { len: 0.25, vol: 0.3, gap: 70, kind: 'work', make(d, r) { const f = between(r, 460, 640); ring(d, 0, wood(f, 0.06), 0.6); ring(d, 0, [[f * 5.1, 0.4, 0.03]], 0.4); rush(d, r, 0, 0.012, 0.5, 900, 5000); thud(d, 0, 200, 130, 0.05, 0.4); } },
  axe: { len: 0.3, vol: 0.42, gap: 70, kind: 'fight', make(d, r) { SOUNDS.chop.make(d, r); } }, // a blade in a wooden wall
  pluck: { len: 0.16, vol: 0.10, gap: 140, kind: 'work', make(d, r) { rush(d, r, 0, 0.05, 0.6, 1800, 6000, 0.02); rush(d, r, 0.06, 0.05, 0.4, 2200, 7000, 0.01); } },
  creak: { len: 0.9, vol: 0.4, gap: 200, kind: 'big', make(d, r) { let t = 0; const f = between(r, 330, 420); while (t < 0.8) { ring(d, t, wood(f * (1 + t * 0.25), 0.02), 0.16 + 0.34 * t); t += between(r, 0.8, 1.2) * (0.034 - 0.026 * t); } crackle(d, r, 0.45, 0.4, 14, 0.25); } },
  treefall: { len: 1.2, vol: 0.6, gap: 200, kind: 'big', make(d, r) { rush(d, r, 0, 0.5, 0.45, 900, 5000, 0.05); thud(d, 0.03, 85, 40, 0.32, 0.9); rush(d, r, 0.03, 0.16, 0.7, 90, 800); crackle(d, r, 0.02, 0.5, 26, 0.3, 500, 2600); thud(d, 0.24, 75, 45, 0.16, 0.35); } },
  // a tent comes down: a pole or two crack, the cloth flaps and sighs out of the air, one soft landing
  clothfall: { len: 1.5, vol: 0.6, gap: 300, kind: 'big', make(d, r) { crackle(d, r, 0, 0.25, 5, 0.3, 500, 2200); rush(d, r, 0.02, 0.55, 0.9, 250, 2400, 0.12); for (const t of [0.12, 0.27, 0.45]) rush(d, r, t, 0.09, 0.55, 400, 3200, 0.02); rush(d, r, 0.55, 0.7, 0.6, 90, 900, 0.05); thud(d, 0.6, 110, 55, 0.18, 0.45); } },
  collapse: { len: 1.9, vol: 0.8, gap: 300, kind: 'big', make(d, r) { rush(d, r, 0, 1.4, 1.1, 50, 420, 0.08); rush(d, r, 0.1, 1.1, 0.25, 700, 3500, 0.2); for (let k = 0; k < 9; k++) thud(d, 0.9 * r() ** 1.3, between(r, 60, 120), 38, between(r, 0.12, 0.35), between(r, 0.25, 0.7)); crackle(d, r, 0, 1.1, 46, 0.3, 300, 1900); } },
  built: { len: 2.0, vol: 0.5, gap: 300, kind: 'big', make(d, r) { ring(d, 0, wood(520, 0.06), 0.4); const f = 587; ring(d, 0.14, [[f * 0.5, 0.35, 1.3], [f, 1, 1.5], [f * 1.19, 0.45, 1.0], [f * 1.5, 0.3, 0.8], [f * 2, 0.55, 0.9], [f * 2.74, 0.25, 0.5], [f * 4.1, 0.15, 0.3]], 0.26); rush(d, r, 0.14, 0.02, 0.2, 2000, 7000); } }, // the last peg, then a brass temple bell
  bell: { len: 4.2, vol: 0.5, gap: 1500, kind: 'sign', make(d, r) { for (let k = 0; k < 4; k++) { const f = 349 * (1 + (k % 2) * 0.004), t = 0.02 + k * 0.62, a = 0.2 * (k % 2 ? 0.8 : 1); ring(d, t, [[f * 0.5, 0.5, 1.5], [f, 1, 1.2], [f * 1.2, 0.5, 0.9], [f * 1.5, 0.3, 0.7], [f * 2, 0.6, 0.7], [f * 2.67, 0.25, 0.4], [f * 4.05, 0.14, 0.2]], a); rush(d, r, t, 0.015, 0.12, 1500, 5000); } } }, // the bell of the hall: every villager inside
  // ---- the animals. Pitches, lengths and rhythm follow published descriptions of the real calls; js/life.js decides who calls and when
  goat: { len: 1.0, vol: 0.13, gap: 900, kind: 'wild', make(d, r) { const f = between(r, 235, 300), n = between(r, 0.62, 0.9); call(d, r, 0.02, n, { tune: [[0, f * 0.86], [0.18, f * 1.06], [0.7, f], [1, f * 0.8]], own: 0.7, mouth: [[640, 150, 1], [1500, 190, 1], [2550, 260, 0.75], [3500, 300, 0.4]], hoarse: 0.13, beat: [between(r, 9, 12), 0.62], swell: [[0, 0], [0.09, 0.8], [0.3, 1], [0.8, 0.7], [1, 0]] }, 1); } },
  sheep: { len: 1.0, vol: 0.13, gap: 900, kind: 'wild', make(d, r) { const f = between(r, 165, 215), n = between(r, 0.55, 0.8); call(d, r, 0.02, n, { tune: [[0, f * 0.9], [0.15, f * 1.04], [0.75, f], [1, f * 0.84]], own: 0.6, mouth: [[520, 140, 1], [1250, 190, 1], [2300, 280, 0.6], [3200, 320, 0.3]], hoarse: 0.17, beat: [between(r, 7, 10), 0.55], swell: [[0, 0], [0.1, 0.9], [0.35, 1], [0.8, 0.75], [1, 0]] }, 1); } }, // deeper and flatter than a goat
  deer: { len: 1.5, vol: 0.12, gap: 2500, kind: 'wild', make(d, r) { const f = between(r, 780, 900); let t = 0.02; for (let k = 0, n = 1 + Math.floor(r() * 3); k < n; k++) { call(d, r, t, between(r, 0.13, 0.17), { tune: [[0, f * 0.8], [0.3, f * 1.35], [1, f * 0.9]], own: [1, 0.5, 0.22, 0.1], hoarse: 0.12, swell: [[0, 0], [0.12, 1], [0.5, 0.6], [1, 0]] }, k ? 0.8 : 1); t += between(r, 0.42, 0.55); } } }, // the short high bark with which chital warn each other
  cow: { len: 1.75, vol: 0.17, gap: 1800, kind: 'wild', make(d, r) { const f = between(r, 88, 112), n = between(r, 1.25, 1.6); call(d, r, 0.02, n, { tune: [[0, f * 0.82], [0.35, f * 1.05], [0.62, f * 1.42], [0.8, f * 1.3], [1, f * 0.95]], own: 0.85, mouth: [[240, 90, 1.25], [560, 140, 0.8], [1150, 220, 0.34], [2300, 300, 0.12]], hoarse: 0.07, swell: [[0, 0], [0.12, 0.45], [0.6, 1], [0.82, 0.8], [1, 0]], shake: 0.018 }, 1); } },
  buffalo: { len: 0.9, vol: 0.17, gap: 1500, kind: 'wild', make(d, r) { const f = between(r, 66, 80); call(d, r, 0.02, between(r, 0.4, 0.6), { tune: [[0, f], [0.3, f * 1.2], [1, f * 0.82]], own: 0.6, mouth: [[230, 110, 1.2], [520, 160, 0.8], [1000, 240, 0.35]], hoarse: 0.34, beat: [27, 0.4], shake: 0.05 }, 1); if (r() < 0.6) rush(d, r, 0.58, 0.18, 0.5, 250, 1500, 0.05); } },
  peacock: { len: 2.3, vol: 0.12, gap: 5000, kind: 'wild', make(d, r) { const f = between(r, 640, 720), n = r() < 0.5 ? 2 : 3; for (let k = 0, t = 0.02; k < n; k++) { const q = f * (1 - 0.02 * k), l = between(r, 0.52, 0.62); call(d, r, t, l, { tune: [[0, q * 0.72], [0.2, q * 1.42], [0.42, q * 1.36], [0.6, q * 1.02], [1, q * 0.74]], own: [0.55, 1, 0.8, 0.5, 0.35, 0.25, 0.15, 0.1], mouth: [[1250, 420, 1], [2500, 600, 0.7], [700, 260, 0.7]], hoarse: 0.05, swell: [[0, 0], [0.12, 0.7], [0.32, 1], [0.7, 0.75], [1, 0]] }, 1 - 0.12 * k); t += l + between(r, 0.12, 0.2); } } },
  hen: { len: 1.5, vol: 0.075, gap: 700, kind: 'wild', make(d, r) { let t = 0.01; const f = between(r, 420, 500), one = (u, l, q, a) => call(d, r, u, l, { tune: [[0, q * 0.9], [0.3, q * 1.15], [1, q * 0.75]], own: 0.6, mouth: [[950, 260, 1], [2100, 420, 0.7], [3300, 500, 0.3]], hoarse: 0.2, swell: [[0, 0], [0.12, 1], [0.5, 0.45], [1, 0]] }, a); while (t < 0.95) { one(t, between(r, 0.055, 0.085), f * between(r, 0.9, 1.1), between(r, 0.5, 0.9)); t += between(r, 0.16, 0.34); } if (r() < 0.45) one(t, 0.30, f * 1.75, 1); } },
  cock: { len: 2.4, vol: 0.12, gap: 9000, kind: 'wild', make(d, r) { const f = between(r, 560, 640), part = (t, l, tune, a) => call(d, r, t, l, { tune: tune.map(([s, k]) => [s, f * k]), own: [0.7, 1, 0.75, 0.55, 0.4, 0.3, 0.2], mouth: [[1100, 380, 1], [2200, 520, 0.8], [3400, 600, 0.35]], hoarse: 0.07, swell: [[0, 0], [0.12, 1], [0.8, 0.85], [1, 0]] }, a); part(0.02, 0.20, [[0, 0.72], [0.5, 1.0], [1, 0.9]], 0.65); part(0.27, 0.13, [[0, 1.0], [1, 1.12]], 0.7); part(0.45, 0.36, [[0, 1.12], [0.4, 1.5], [1, 1.36]], 1); part(0.84, between(r, 1.0, 1.3), [[0, 1.2], [0.15, 1.46], [0.5, 1.34], [0.8, 1.04], [1, 0.66]], 0.95); } }, // four parts, the last one long and sinking
  bark: { len: 1.1, vol: 0.15, gap: 1200, kind: 'wild', make(d, r) { const f = between(r, 430, 560); let t = 0.01; for (let k = 0, n = 1 + Math.floor(r() * 3); k < n; k++) { call(d, r, t, between(r, 0.13, 0.18), { tune: [[0, f * 0.7], [0.25, f * 1.15], [1, f * 0.62]], own: 0.5, mouth: [[680, 200, 1], [1350, 300, 0.9], [2600, 450, 0.45]], hoarse: 0.34, swell: [[0, 0], [0.07, 1], [0.45, 0.7], [1, 0]], shake: 0.03 }, between(r, 0.75, 1)); t += between(r, 0.26, 0.42); } } },
  langur: { len: 2.1, vol: 0.12, gap: 6000, kind: 'wild', make(d, r) { const f = between(r, 235, 285); let t = 0.02; for (let k = 0, n = 3 + Math.floor(r() * 2); k < n; k++) { call(d, r, t, 0.26, { tune: [[0, f * 0.8], [0.45, f * 1.45], [1, f * 1.1]], own: [1, 0.35, 0.16, 0.08], mouth: [[430, 180, 1], [900, 260, 0.4]], hoarse: 0.05, swell: [[0, 0], [0.25, 1], [0.6, 0.8], [1, 0]] }, 0.7 + 0.3 * Math.min(1, k)); rush(d, r, t + 0.27, 0.09, 0.12, 400, 1800, 0.03); t += between(r, 0.42, 0.50); } } }, // the leader's deep whoops, with a breath drawn between
  parakeet: { len: 1.2, vol: 0.06, gap: 350, kind: 'wild', make(d, r) { let t = 0.01; const f = between(r, 2500, 3000); for (let k = 0, n = 2 + Math.floor(r() * 3); k < n; k++) { const l = between(r, 0.11, 0.18); call(d, r, t, l, { tune: [[0, f * 0.82], [0.25, f * 1.18], [0.6, f], [1, f * 0.72]], own: [1, 0.5, 0.3], hoarse: 0.16, beat: [between(r, 70, 110), 0.45], swell: [[0, 0], [0.15, 1], [0.7, 0.7], [1, 0]] }, between(r, 0.6, 1)); t += l + between(r, 0.05, 0.16); } } },
  crow: { len: 1.5, vol: 0.10, gap: 900, kind: 'wild', make(d, r) { const f = between(r, 400, 480); let t = 0.01; for (let k = 0, n = 1 + Math.floor(r() * 3); k < n; k++) { const l = between(r, 0.26, 0.34); call(d, r, t, l, { tune: [[0, f * 0.92], [0.25, f * 1.06], [1, f * 0.82]], own: 0.35, mouth: [[1250, 280, 1], [1850, 320, 0.8], [3300, 600, 0.3]], hoarse: 0.22, beat: [between(r, 48, 62), 0.4], swell: [[0, 0], [0.1, 0.9], [0.5, 1], [1, 0]], shake: 0.03 }, 1 - 0.1 * k); t += l + between(r, 0.12, 0.2); } } },
  koel: { len: 3.4, vol: 0.075, gap: 9000, kind: 'wild', make(d, r) { const f = between(r, 950, 1010), n = 4 + Math.floor(r() * 2); for (let k = 0, t = 0.02; k < n; k++) { const q = f * (1 + 0.045 * k); call(d, r, t, 0.15, { tune: [[0, q], [1, q * 1.08]], own: [1, 0.10, 0.04], hoarse: 0.015, swell: [[0, 0], [0.25, 1], [0.7, 0.8], [1, 0]], shake: 0.003 }, 0.4 + 0.12 * k); call(d, r, t + 0.11, 0.34, { tune: [[0, q * 1.08], [0.35, q * 1.42], [0.75, q * 1.47], [1, q * 1.3]], own: [1, 0.12, 0.05], hoarse: 0.015, swell: [[0, 0], [0.3, 1], [0.7, 0.9], [1, 0]], shake: 0.003 }, 0.5 + 0.12 * k); t += 0.63 - 0.02 * k; } } }, // koo-Ooo, each time a little higher and louder
  bulbul: { len: 1.0, vol: 0.05, gap: 1500, kind: 'wild', make(d, r) { const f = between(r, 1750, 2050); let t = 0.02; for (const [a, b, c, l] of [[1, 1.32, 1.1, 0.13], [1.18, 0.96, 1.05, 0.12], [1.3, 1.52, 1.0, 0.22]]) { call(d, r, t, l, { tune: [[0, f * a], [0.5, f * b], [1, f * c]], own: [1, 0.22, 0.08], hoarse: 0.03, swell: [[0, 0], [0.2, 1], [0.6, 0.8], [1, 0]], shake: 0.004 }, 1); t += l + between(r, 0.02, 0.05); } } }, // "ginger beer"
  dove: { len: 1.7, vol: 0.065, gap: 5000, kind: 'wild', make(d, r) { const f = between(r, 520, 600); let t = 0.02; [[0.24, 1.0, 0.7], [0.13, 1.12, 1], [0.13, 1.1, 0.95], [0.12, 1.02, 0.75], [0.14, 0.94, 0.5]].forEach(([l, q, a]) => { call(d, r, t, l, { tune: [[0, f * q * 0.94], [0.4, f * q], [1, f * q * 0.95]], own: [1, 0.06, 0.03], hoarse: 0.02, swell: [[0, 0], [0.3, 1], [0.7, 0.8], [1, 0]], beat: [26, 0.25], shake: 0.004 }, a); t += l + between(r, 0.05, 0.09); }); } }, // croo-doo-doo-doo-doo
  egret: { len: 0.6, vol: 0.075, gap: 1500, kind: 'wild', make(d, r) { const f = between(r, 150, 190), one = (t, l, a) => call(d, r, t, l, { tune: [[0, f], [0.3, f * 1.1], [1, f * 0.85]], own: 0.2, mouth: [[850, 260, 1], [1500, 340, 0.8], [2500, 500, 0.35]], hoarse: 0.3, beat: [38, 0.6], shake: 0.06 }, a); one(0.01, 0.19, 0.8); one(0.25, 0.26, 1); } }, // rick-rack
  kite: { len: 2.0, vol: 0.07, gap: 8000, kind: 'wild', make(d, r) { const f = between(r, 2350, 2650), l = between(r, 0.9, 1.15); call(d, r, 0.02, 0.44, { tune: [[0, f * 0.92], [0.35, f * 1.16], [1, f * 1.02]], own: [1, 0.12], hoarse: 0.03, swell: [[0, 0], [0.2, 0.9], [0.85, 0.8], [1, 0]], shake: 0.004 }, 0.9); call(d, r, 0.42, l, { tune: [[0, f * 1.1], [0.3, f * 1.04], [1, f * 0.84]], own: [1, 0.14], hoarse: 0.03, beat: [between(r, 11, 13), 0.85], swell: [[0, 0], [0.08, 1], [0.6, 0.7], [1, 0]], shake: 0.005 }, 1); } }, // a shrill whistle, then a quick whinny
  frog: { len: 1.5, vol: 0.06, gap: 1500, kind: 'wild', make(d, r) { const f = between(r, 118, 145); let t = 0.01; for (let k = 0, n = 2 + Math.floor(r() * 3); k < n; k++) { const l = between(r, 0.14, 0.19); call(d, r, t, l, { tune: [[0, f * 0.9], [0.5, f * 1.12], [1, f]], own: 0.15, mouth: [[480, 120, 1], [1450, 260, 0.55]], hoarse: 0.1, beat: [44, 0.5], swell: [[0, 0], [0.4, 1], [0.8, 0.8], [1, 0]] }, 1); t += l + between(r, 0.12, 0.2); } } },
};
// The breath of a place, a few seconds that run on without a seam: wind over open land, the river, crickets by the water. Very quiet; js/life.js says how much of each.
export const PLACES = {
  wind: { len: 9, vol: 0.030, make(d, r) { let a = 0, b = 0, c = 0; const g = [1, 2, 3, 5].map((k) => [k, r() * 6.28, 1 / k ** 0.5]); for (let i = 0; i < d.length; i++) { const s = i / d.length, e = 0.5 + 0.22 * g.reduce((q, [k, h, w]) => q + Math.sin(TWO * k * s + h) * w, 0), k = 1 - Math.exp(-TWO * (260 + 420 * Math.max(0, e)) / SR); a += k * (r() * 2 - 1 - a); b += k * (a - b); c += 0.03 * (b - c); d[i] = (b - c) * Math.max(0.12, e); } } },
  river: { len: 8, vol: 0.034, make(d, r) { let a = 0, b = 0; for (let i = 0; i < d.length; i++) { a += 0.22 * (r() * 2 - 1 - a); b += 0.05 * (a - b); d[i] = (a - b) * 0.16 * (1 + 0.25 * Math.sin(TWO * 3 * i / d.length)); } const drops = new Float32Array(d.length); for (let k = 0; k < 210; k++) { const f = between(r, 380, 1500), t = r() * 7.7, l = between(r, 0.03, 0.09); call(drops, r, t, l, { tune: [[0, f], [1, f * between(r, 1.15, 1.7)]], own: [1], hoarse: 0, swell: [[0, 0], [0.15, 1], [1, 0]], shake: 0 }, between(r, 0.01, 0.07)); } for (let i = 0; i < d.length; i++) d[i] += drops[i]; } }, // the rush, and small bubbles that ring as they close
  crickets: { len: 7, vol: 0.010, make(d, r) { for (const [f, gap, a] of [[4250, 0.62, 1], [4600, 0.87, 0.55], [3900, 1.13, 0.4]]) for (let t = r() * gap; t < 6.8; t += gap * between(r, 0.92, 1.08)) for (let k = 0; k < 3; k++) call(d, r, t + k * 0.036, 0.024, { tune: [[0, f], [1, f * 0.985]], own: [1], hoarse: 0, swell: [[0, 0], [0.3, 1], [1, 0]], shake: 0 }, a * (0.7 + 0.15 * k)); } },
};
// The end of the piece is laid over its beginning, so that it can go round for ever.
export function placeTape(name) {
  const p = PLACES[name], lap = Math.floor(SR * 0.8), n = Math.floor(p.len * SR), d = new Float32Array(n + (name === 'crickets' ? 0 : lap)); let a = name.length * 9176 + 11;
  const r = () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), a | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  p.make(d, r); if (d.length > n) for (let i = 0; i < lap; i++) { const u = i / lap; d[i] = d[i] * Math.sqrt(u) + d[n + i] * Math.sqrt(1 - u); }
  const o = d.slice(0, n); let e = 0; for (const x of o) e += x * x; e = Math.sqrt(e / n) || 1; const k = (name === 'crickets' ? 0.12 : 0.2) / e; for (let i = 0; i < n; i++) o[i] = Math.max(-1, Math.min(1, o[i] * k)); return o;
}
const VARIANTS = { koel: 2, cock: 2, built: 1, bell: 1, collapse: 2, clothfall: 2, treefall: 2, creak: 2, elephantfall: 1, horsefall: 2, cannon: 3, gunfall: 1, ramming: 2 };
export function record(name, v) {
  let a = (name.length * 7919 + name.charCodeAt(0) * 104729 + v * 1299709) >>> 0; const r = () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), a | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const s = SOUNDS[name], d = new Float32Array(Math.ceil(s.len * SR)); s.make(d, r);
  let m = 0; for (const x of d) m = Math.max(m, Math.abs(x));
  const tail = Math.floor(SR * 0.02); for (let i = 0; i < d.length; i++) d[i] *= (0.9 / (m || 1)) * Math.min(1, (d.length - i) / tail); // no click at the end
  return d;
}
// ---------------------------------------------------------------- the recorded takes (assets/sound, js/takes.js; put there by tools/sound/install.py)
// How loud each sound is in the game: dB, its loudest twentieth of a second as the ear hears it. Every take is turned up or down to this. On the same scale a shout is about -18
// (a whole line -14), calm music -24, music of battle -23. gap: the same again not sooner (ms); same: so many of it at once at most. What stands in SOUNDS keeps its gap and kind from there.
const LEVEL = {
  sword: { db: -20.5 }, spear: { db: -23 }, sabre: { db: -21.5 }, cut: { db: -24 }, stab: { db: -25 }, shield: { db: -22.5 }, axe: { db: -24, of: 'chop' }, shoot: { db: -27, gap: 70 },
  arrowhit: { db: -26 }, arrowshield: { db: -26.5 }, arrowwall: { db: -28 }, arrowground: { db: -35, same: 2 }, ricochet: { db: -28, same: 2 }, ramrod: { db: -32, same: 2 },
  matchlock: { db: -17, same: 4 }, cannon: { db: -12.5 }, greatgun: { db: -11, gap: 300, kind: 'big', same: 2, of: 'cannon', deep: 0.6 }, beamfall: { db: -17, gap: 300, kind: 'big', same: 2, of: 'ram', deep: 0.75 }, greatram: { db: -25, gap: 300, kind: 'big', same: 1, of: 'ramming', deep: 0.7 }, ballstone: { db: -17 }, ballearth: { db: -21 }, ramming: { db: -26 }, gunfall: { db: -18, same: 2 },
  tusk: { db: -20 }, ram: { db: -20 }, charge: { db: -25, gap: 900, same: 2 }, horsefall: { db: -21, same: 2 }, elephantfall: { db: -16, same: 2 }, collapse: { db: -15, same: 2 }, clothfall: { db: -18, same: 2 }, treefall: { db: -20, same: 2 }, creak: { db: -32, gap: 1500, same: 1 },
  chop: { db: -29 }, pick: { db: -31 }, pickiron: { db: -30.5 }, hoe: { db: -36 }, hammer: { db: -31 }, pluck: { db: -39 }, built: { db: -21, same: 1 }, bell: { db: -20, same: 1 }, death: { db: -24 }, ballhit: { db: -26 },
  // of: made from the takes of another sound; deep: played so much slower and lower
  // more: a call is given again this many times (least, most) with so many seconds from one to the next
  cow: { db: -31 }, buffalo: { db: -32 }, goat: { db: -31 }, sheep: { db: -31 }, deer: { db: -29 }, hen: { db: -35 }, cock: { db: -30 }, langur: { db: -31 }, egret: { db: -35 }, kite: { db: -31 }, bulbul: { db: -32 },
  peacock: { db: -30, more: [0, 2, 1.1] }, bark: { db: -30, more: [0, 2, 0.5] }, parakeet: { db: -33, more: [0, 1, 0.9] }, crow: { db: -32, more: [0, 2, 0.95] }, koel: { db: -30, more: [1, 2, 1.7] }, dove: { db: -33, more: [1, 2, 1.25] }, frog: { db: -36, more: [1, 3, 0.8] },
  horse_snort: { db: -32, gap: 1500, kind: 'beast' }, horse_neigh: { db: -25, gap: 3000, kind: 'beast' }, elephant_trumpet: { db: -22, gap: 5000, kind: 'beast' }, elephant_rumble: { db: -30, gap: 6000, kind: 'beast' },
  click: { db: -33, gap: 40, kind: 'sign' }, select: { db: -37, gap: 40, kind: 'sign', of: 'click' }, order: { db: -34, gap: 60, kind: 'sign', of: 'click' }, place: { db: -28, gap: 60, kind: 'sign', of: 'hammer' },
  error: { db: -30, gap: 200, kind: 'sign' }, trained: { db: -25, gap: 900, kind: 'sign', same: 1 }, alarm: { db: -12.5, gap: 4000, kind: 'sign', same: 1 }, coins: { db: -28, gap: 80, kind: 'sign' },
  lookout: { db: -29, gap: 6000, kind: 'sign', same: 1, of: 'tutari' }, // a watchtower has seen somebody: one soft call of the watchman's horn, far away. Never the conch, which is for attacks.
  tutari: { db: -18, gap: 0, kind: 'sign', same: 4, carry: 0.45 }, // the trumpets of Sixty Men: four calls, one for each man; carry: how quickly it fades with the way, a horn far less than a blow
  gate_open: { db: -29, gap: 700, kind: 'sign', same: 2 }, gate_close: { db: -27, gap: 700, kind: 'sign', same: 2 }, thunder: { db: -22, gap: 2500, kind: 'sign', same: 2 }, thunder_near: { db: -21, gap: 2500, kind: 'sign', same: 1 },
};
// The background of a place, rounds of 20 s or more. db: how loud when the view is full of it (mean, on the same scale); dull: nothing above this pitch (Hz), so that voices stay a murmur without words;
// rest: how much is left while it rests, for none of them runs on for ever: each comes for half a minute or so and goes again.
const BEDS = {
  wind: { db: -44, rest: 0.25 }, river: { db: -42, rest: 0.5 }, crickets: { db: -50, rest: 0 }, village: { db: -41, rest: 0, dull: 1100 }, market: { db: -42, rest: 0.2, dull: 1000 },
  fire: { db: -34 },
  // rain: the first version, the owner's choice, not to be changed any more. Four layers (tools/sound/rain.py), each played twice from different places and at slightly different speeds, to the left and to the right, so that it is wide and never comes round.
  rain_hush: { db: -27, slow: 7, wide: 0.015 }, rain_patter: { db: -31, slow: 6, wide: 0.02 }, rain_drops: { db: -35, slow: 5, wide: 0.002 }, rain_gust: { db: -33, slow: 4, wide: 0.03 },
  night_forest: { db: -45, rest: 0.4 },
};
// the mean loudness of the beds that are not recorded at -32 (LUFS)
const MEAN = { rain_hush: -22.7, rain_patter: -22.7, rain_drops: -26.6, rain_gust: -24 };
const FILES = 'assets/sound/', fileOf = (n, k) => `${FILES}${weight.NEW && TAKES2[n] ? 'new/' : ''}${n}_${k + 1}.mp3`;
const MOST = { fight: 8, work: 5, big: 6, wild: 3, beast: 2, sign: 5 }; // heard at the same time, so that a great battle is never a wall of noise
const ALL = 26; // sources at once, whatever they are
const PHONE = typeof matchMedia === 'function' && (matchMedia('(pointer: coarse)').matches || navigator.deviceMemory <= 4), MB = 2 ** 20;
export const ROOM = PHONE ? { all: 60, least: 8, voices: 6 } : { all: 116, least: 24, voices: 12 }; // MB unpacked: everything together; what the short sounds keep however full it is; voices
const SMALL = (weight.NEW ? (PHONE ? 0.02 : 0.055) : 0.1) * MB; // blows and arrows weigh next to nothing and are wanted all the time: they stay
if (weight.NEW) { ROOM.least = PHONE ? 6 : 16; ROOM.all = PHONE ? 46 : 110; for (const n in TAKES2) TAKES[n] = PHONE ? TAKES2[n].slice(0, TAKES2[n][0][2] > 1.2 ? 1 : 3) : TAKES2[n]; /* a telephone has fewer of each */ Object.assign(LEVEL, weight.LEVEL2); Object.assign(BEDS, weight.BEDS2); MEAN.battle = -24; }
const gainOf = (db) => 10 ** (db / 20);

// Starts on the first click, as browsers require. The recordings are fetched when a match begins (prepare), animals when the first of their kind calls.
// Until a recording is there, or if it cannot be fetched, the sound made in code above takes its place.
export class Audio {
  constructor() {
    this.ctx = null; this.muted = false; this.last = {}; this.tapes = {}; this.on = {}; this.beds = {}; this.takes = {}; this.asked = {}; this.before = {}; this.queue = []; this.busy = 0;
    this.others ||= []; this.files = new Map(); this.used = {}; this.gone = {}; this.weight = 0; // music and voices tell here how much they hold; the files as they came; when each take was last heard; what was put away; bytes of all takes
    this.vol = levels(); this.much = {}; // how loud each part is (js/volume.js); what of each place was in view last
    this.ear = null; // (x, y) => where that place lies on the screen (-1..1 across and down) and how close the view is (0..1)
    try { this.muted = localStorage.getItem('aoi-muted') === '1'; } catch (e) { /* storage may be unavailable */ }
  }
  start() {
    if (this.ctx) { if (this.ctx.state !== 'running' && this.ctx.state !== 'closed') this.ctx.resume()?.catch?.(() => {}); return; } // also 'interrupted': so an iPhone calls it after a telephone call
    try { this.wire(new (window.AudioContext || window.webkitAudioContext)()); if (this.ctx.state === 'suspended') this.ctx.resume(); } catch (e) { this.ctx = null; }
  }
  // The mixing desk. Blows, tools and signals: fx, pressed together when there are many (so a hundred men are not louder than ten). Animals and places: wild. Both, and the
  // voices of js/cries.js, which come in after that press and so always stand in front: out. At the end, with the music: roof, which lets nothing through that would clip.
  wire(c) {
    this.ctx = c; const gain = (v, to) => { const g = c.createGain(); g.gain.value = v; g.connect(to); return g; };
    const press = (to, threshold, ratio, knee, attack, release) => { const p = c.createDynamicsCompressor(); p.threshold.value = threshold; p.ratio.value = ratio; p.knee.value = knee; p.attack.value = attack; p.release.value = release; p.connect(to); return p; };
    // a press turns everything up by itself (by the share 0.6 of what it takes from the loudest); the gain after it takes that back
    const back = (threshold, ratio) => gainOf(0.6 * threshold * (1 - 1 / ratio));
    this.whole = gain(strength(this.vol.all), c.destination); this.roof = press(gain(back(-3, 20), this.whole), -3, 20, 0, 0.001, 0.09);
    this.parts = { music: gain(strength(this.vol.music), this.roof), teller: gain(strength(this.vol.teller), this.roof) }; // the ways in for music and for the storyteller
    const mix = gain(0.42, press(this.roof, -16, 5, 30, 0.004, 0.16));
    this.out = gain(gainOf(3), mix); // the way in for voices: they stand over the fight
    this.fx = press(gain(back(-10, 3) * gainOf(4.6), mix), -10, 3, 0, 0.003, 0.15); // so that a sound leaves the desk 2 dB below what LEVEL says; animals and places 7 dB
    this.wild = gain(1, mix); if (weight.NEW) weight.desk(this, c, mix, press, gain, back);
  }
  setVolume(k, v) {
    this.vol[k] = v; keep(this.vol); if (!this.ctx) return; const g = k === 'all' ? this.whole : this.parts[k];
    if (g) g.gain.setTargetAtTime(strength(v), this.ctx.currentTime, 0.04); else if (k === 'sky' || k === 'wild') this.place(this.much);
  }
  setMuted(m) {
    this.muted = m; if (!m && this.wanted) this.prepare();
    try { localStorage.setItem('aoi-muted', m ? '1' : '0'); } catch (e) { /* ignore */ }
  }

  // ---- fetching. Everything of a match but the animals; those in a fight first.
  prepare(more = this.more || []) { // more: sounds that only this battle needs
    this.more = more; this.wanted = true; if (!this.ctx || this.muted) return;
    const order = ['sign', 'work', 'fight', 'big', 'feet', 'beast'], kind = (n) => LEVEL[n].kind || SOUNDS[n].kind;
    for (const k of order) for (const n in LEVEL) if (kind(n) === k && !n.startsWith('thunder') && (n !== 'tutari' || more.includes(n))) this.want(n);
    if (!this.spun) { this.spun = true; const todo = Object.keys(LEVEL).filter((n) => !TAKES[LEVEL[n].of || n] && kind(n) !== 'wild'), next = () => { const n = todo.shift(); if (!n) return; this.tape(n); setTimeout(next, 150); }; setTimeout(next, 1500); } // what exists only in code
  }
  want(name) { const n = (LEVEL[name] && LEVEL[name].of) || name; if (this.asked[n] || weight.BEDS2[n] || !TAKES[n] || !this.ctx) return; this.asked[n] = 1; this.takes[n] = []; const all = TAKES[n].map((_, k) => [n, k]); this.queue.push(...all.slice(0, 3)); if (all.length > 3) setTimeout(() => { this.queue.push(...all.slice(3)); this.pump(); }, 6000); /* the fourth to sixth take come when the match has long begun */ const soon = (e) => (e[0].startsWith('thunder') ? -1 : e[1]); this.queue.sort((p, q) => soon(p) - soon(q)); /* one take of everything, then the second of everything */ Promise.resolve().then(() => this.pump()); }
  pump() {
    while (this.busy < 4 && this.queue.length) {
      const [n, k] = this.queue.shift(); this.busy++;
      const heavy = k > 0 && this.weight + TAKES[n][k][2] * this.ctx.sampleRate * 4 > this.room(); // no room for a second take now: its file is kept and unpacked when the first has been heard
      (heavy ? this.file(n, k) : this.back(n, k)).then(() => {}, () => { this.asked[n] = 2; /* missing: the others, or the one made in code, stand in */ }).then(() => { this.busy--; this.pump(); });
    }
  }
  async get(n, k) {
    const r = await fetch(stamped(fileOf(n, k))); if (!r.ok) throw new Error(n); return unpack(this.ctx, await r.arrayBuffer());
  }
  // ---- room. Unpacked sound is ten times as big as its file, so only what is wanted stays unpacked; the files of the short sounds are kept, and from them a take is back within some
  // thousandths of a second. The take heard longest ago goes first, but one of each kind stays (of animals and thunder none need stay).
  file(n, k) { const u = fileOf(n, k); if (!this.files.has(u)) { const p = fetch(stamped(u)).then((r) => { if (!r.ok) throw new Error(n); return r.arrayBuffer(); }); this.files.set(u, p); p.catch(() => this.files.delete(u)); } return this.files.get(u); }
  async back(n, k) {
    const all = this.takes[n], id = n + k; if (all[k] || (this.coming ||= new Set()).has(id)) return; this.coming.add(id);
    try { const b = await unpack(this.ctx, (await this.file(n, k)).slice(0)); all[k] = b; this.used[id] = this.ctx.currentTime; this.weight += sizeOf(b); this.trim(id); } finally { this.coming.delete(id); }
  }
  held() { let n = this.weight; for (const k in this.beds) n += this.beds[k].size || 0; for (const k in this.tapes) for (const b of this.tapes[k]) n += sizeOf(b); for (const f of this.others) n += f(); return n; } // bytes
  room() { return Math.max(ROOM.least * MB, ROOM.all * MB - (this.held() - this.weight)); }
  trim(but) {
    let over = this.weight - this.room(); if (over <= 0) return; const list = [];
    for (const n in this.takes) this.takes[n].forEach((b, k) => { if (b && n + k !== but && sizeOf(b) > SMALL) list.push([this.used[n + k] || 0, n, k]); });
    for (const [, n, k] of list.sort((p, q) => p[0] - q[0])) {
      const all = this.takes[n], loose = n.startsWith('thunder') || (weight.NEW && PHONE && sizeOf(all[k]) > 0.1 * MB) || (LEVEL[n].kind || SOUNDS[n].kind) === 'wild'; if (!loose && all.filter(Boolean).length < 2) continue;
      const s = sizeOf(all[k]); all[k] = null; this.weight -= s; over -= s; if (!all.some(Boolean)) this.gone[n] = true; if (over <= 0) return;
    }
  }
  // After a take was heard: another one that is not there is fetched back, so that the next time differs.
  spare(n) { const lost = TAKES[n].map((_, k) => k).filter((k) => !this.takes[n][k] && this.files.has(fileOf(n, k))); if (lost.length) this.back(n, lost[Math.floor(Math.random() * lost.length)]).catch(() => {}); }
  // One of the takes, never the same twice running: { b, gain }. null: there is none yet.
  pick(name, take) {
    const n = LEVEL[name].of || name, all = this.takes[n] || [], some = all.map((_, k) => k).filter((k) => all[k] && (k !== this.before[n] || all.filter(Boolean).length < 2)); if (!some.length) return null;
    const k = this.before[n] = all[take] ? take : some[Math.floor(Math.random() * some.length)], [db, peak] = TAKES[n][k]; this.used[n + k] = this.ctx.currentTime; return { b: all[k], gain: Math.min(gainOf(LEVEL[name].db - db), gainOf(-1 - peak)) };
  }

  // ---- what is made in code
  take(name, v) { const d = record(name, v), b = this.ctx.createBuffer(1, d.length, SR); b.getChannelData(0).set(d); return b; }
  tape(name) { return this.tapes[name] ||= Array.from({ length: Math.min(TAKES[name] ? 1 : 3, VARIANTS[name] || 3) }, (_, v) => this.take(name, v)); }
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

  // Something heard on the map at (x, y), or a signal without a place. Things off the screen are faint, those far away silent; the more there is to hear, the quieter each.
  countOf(n) { return (TAKES[n] || []).length; }
  sound(name, x, y, soft = 1, take) { // take: this one of its recordings and no other
    if (weight.NEW) return weight.sound(this, name, x, y, soft, take, SOUNDS, LEVEL);
    const s = SOUNDS[name] || {}, L = LEVEL[name], kind = L.kind || s.kind, wild = kind === 'wild', c = this.ctx, now = c.currentTime, mine = strength(this.vol[partOf(name, kind)]); let vol = soft, pan = 0; if (!mine) return;
    this.want(name); const n = L.of || name;
    if (this.gone[n]) { if (this.gone[n] === true) { this.gone[n] = 1; this.back(n, Math.floor(Math.random() * TAKES[n].length)).then(() => { delete this.gone[n]; this.sound(name, x, y, soft); }, () => { this.gone[n] = true; }); } return; } // put away: it is heard as soon as it is back
    if (now - (this.last[name] ?? -9) < (L.gap || s.gap) / 1000 * (0.7 + Math.random() * 0.6)) return;
    if (x !== undefined && this.ear) {
      const [h, v, near] = this.ear(x, y), far = Math.max(0, Math.hypot(h, v) - 0.75);
      vol *= Math.exp(-far * (L.carry || (wild ? 3 : 1.9))) * (wild ? near * near : near); pan = Math.max(-0.7, Math.min(0.7, h * 0.6)); if (!Number.isFinite(vol + pan)) return; // no place on the screen, no sound: the browser throws at a value that is not a number
      if (L.db + 20 * Math.log10(vol) < (wild ? -54 : -48)) return;
    }
    const live = (k) => (this.on[k] = (this.on[k] || []).filter((e) => e > now)), on = live(kind), same = live('=' + name), all = live('*');
    if (on.length >= MOST[kind] || same.length >= (L.same || 3) || all.length >= ALL) return;
    let t = this.pick(name, take); const real = !!t;
    if (!t) { if (!s.make || (wild && TAKES[name] && this.asked[name] !== 2)) return; const m = this.tape(name); t = { b: m[Math.floor(Math.random() * m.length)], gain: s.vol }; } // an animal keeps silent until it has its voice
    vol *= (name === 'alarm' ? 1 : 0.86 + Math.random() * 0.26) / Math.sqrt(1 + on.length * 0.45 + (kind === 'work' || wild ? live('fight').length * 0.8 : 0));
    this.last[name] = now; vol *= mine;
    const rate = () => (L.deep || 1) * (name === 'alarm' ? 1 : !real ? (name === 'built' || name === 'bell' ? 1 : wild ? 0.94 + Math.random() * 0.12 : 0.9 + Math.random() * 0.22) : kind === 'sign' ? 0.98 + Math.random() * 0.04 : wild || kind === 'beast' ? 0.96 + Math.random() * 0.08 : 0.94 + Math.random() * 0.12);
    const to = wild ? this.wild : name === 'alarm' ? this.out : this.fx; /* the alarm stands over the fight, like the voices */ let out = to; if (name.startsWith('thunder')) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.Q.value = -3; f.frequency.value = 160 + 700 * soft * soft; f.connect(to); out = f; } /* the farther, the duller */ else if (c.createStereoPanner && pan) { out = c.createStereoPanner(); out.pan.value = pan; out.connect(to); }
    const again = L.more && real ? L.more[0] + Math.floor(Math.random() * (L.more[1] - L.more[0] + 1)) : 0, tone = rate(); let at = now, end = now;
    for (let i = 0; i <= again; i++) {
      if (i) { t = this.pick(name); at += L.more[2] * (0.9 + Math.random() * 0.25); }
      const b = c.createBufferSource(), g = c.createGain(), r = i ? tone * (0.99 + Math.random() * 0.02) : tone; b.buffer = t.b; b.playbackRate.value = r; g.gain.value = t.gain * vol * (i ? 0.9 : 1); b.connect(g); g.connect(out); b.start(at); end = at + t.b.duration / r;
    }
    on.push(wild ? end : now + Math.min(t.b.duration, 0.45)); same.push(end); all.push(end); if (real) this.spare(n); if (this.heard) this.heard(name, vol, pan, real);
  }

  // How much of each place is in view, 0 to 1 (only those named are changed). Called about twice a second. They come and go within a few seconds.
  place(much) {
    Object.assign(this.much, much); const c = this.ctx; if (!c || c.state !== 'running') return; const now = c.currentTime;
    for (const name in much) {
      const B = BEDS[name], full = this.muted ? 0 : much[name] || 0; let b = this.beds[name];
      if (!b) { if (full < 0.05) continue; b = this.beds[name] = { want: 0, on: true, turn: now + 25 + Math.random() * 30, idle: now }; this.bed(name, b); }
      if (B.rest !== undefined && now > b.turn) { b.on = !b.on; b.turn = now + (b.on ? 25 + Math.random() * 35 : 12 + Math.random() * 25); }
      const want = strength(this.vol[partOf(name, 'wild')]) * full * (b.on || full > 1 ? 1 : B.rest) * gainOf(B.db - (MEAN[name] ?? -32)); if (want > 0.001) b.idle = now;
      if (b.g && Math.abs(b.want - want) > 0.004 + want * 0.04) { b.want = want; b.g.gain.setTargetAtTime(want, now, this.muted ? 0.1 : name === 'fire' ? 0.8 : B.slow || 2.2); }
      if (now - b.idle > 12 + 5 * (B.slow || 0)) { delete this.beds[name]; b.gone = true; if (b.s) { for (const s of b.s) s.stop(); b.g.disconnect(); } } // nothing is kept of a place that has been left; the next time it is another take
    }
  }
  async bed(name, b) {
    const c = this.ctx, k = Math.floor(Math.random() * TAKES[name].length); let buf, own = 1;
    try { buf = await this.get(name, k); } catch (e) { if (!PLACES[name]) return; const d = placeTape(name); buf = c.createBuffer(1, d.length, SR); buf.getChannelData(0).set(d); own = PLACES[name].vol / gainOf(BEDS[name].db + 32); }
    if (b.gone) return; b.size = sizeOf(buf); this.trim();
    const g = c.createGain(), level = c.createGain(), { dull, wide } = BEDS[name], long = TAKES[name][k][2], pad = buf.duration > long + 0.01 ? 1105 / 44100 : 0; g.gain.value = 0; level.gain.value = own * (wide ? 0.71 : 1); b.s = [];
    const run = (side) => { const s = c.createBufferSource(); s.buffer = buf; s.loop = true; if (pad) { s.loopStart = pad; s.loopEnd = pad + long; } s.playbackRate.value = 1 + side * (wide || 0); s.start(c.currentTime, pad + Math.random() * (long - 0.1)); b.s.push(s); if (!side || !c.createStereoPanner) return s; const p = c.createStereoPanner(); p.pan.value = side * 0.6; s.connect(p); return p; };
    if (wide) for (const side of [-1, 1]) run(side).connect(level); let end = wide ? null : run(0);
    if (dull) for (const q of [0.54, 1.31]) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = dull; f.Q.value = 20 * Math.log10(q); end.connect(f); end = f; } // 24 dB an octave
    if (end) end.connect(level); level.connect(g); g.connect(this.wild); b.g = g;
  }
  hush() { this.place(Object.fromEntries(Object.keys(this.beds).map((n) => [n, 0]))); } // the match is over

  play(name, x, y, soft, take) { // soft: 0 to 1, for something that is far away without having a place
    if (!(soft < 0.5)) heard(name, x, y);
    if (!this.ctx || this.muted) return;
    const L = LEVEL[name]; if (L && ((SOUNDS[name] && SOUNDS[name].make) || this.gone[L.of || name] || (this.takes[L.of || name] || []).some(Boolean))) { this.sound(name, x, y, soft, take); return; }
    if (L) this.want(name);
    const now = performance.now();
    if (name === 'select' && now - (this.last.blip || 0) < 40) return;
    this.last.blip = now;
    switch (name) { // plain tones, until the recordings are there
      case 'select': this.tone(520, 0.07, 'triangle', 0.25); break;
      case 'click': case 'coins': this.tone(440, 0.06, 'triangle', 0.12); break;
      case 'order': this.tone(330, 0.08, 'triangle', 0.3); this.tone(440, 0.1, 'triangle', 0.3, 0, 0.07); break;
      case 'place': this.sound('hammer'); break;
      case 'error': this.tone(180, 0.16, 'sawtooth', 0.18, -50); break;
      case 'trained': this.tone(587, 0.1, 'triangle', 0.22); this.tone(784, 0.14, 'triangle', 0.22, 0, 0.09); break;
      case 'alarm': [0, 0.28].forEach((d) => { this.tone(196, 0.24, 'sawtooth', 0.22, 0, d); this.tone(294, 0.24, 'sawtooth', 0.16, 0, d); }); break;
      case 'victory': [392, 523, 659, 784].forEach((f, n) => this.tone(f, 0.4, 'triangle', 0.3, 0, n * 0.16)); break;
      case 'defeat': [392, 330, 262, 196].forEach((f, n) => this.tone(f, 0.5, 'triangle', 0.3, 0, n * 0.22)); break;
    }
  }
}
