// Fire, smoke and dust in chunky pixels. Everything is worked out from the time alone, so nothing has to be stored.
const puffs = {};
const SHADES = { smoke: ['#2b2725', '#413b38', '#5a534e', '#766e67'], ash: ['#4a4541', '#67605a', '#857d75', '#a39a90'], dust: ['#7d6646', '#99805a', '#b69c72', '#d0b88e'] };
const FLAME = ['#fff3b0', '#ffd64a', '#ff9d25', '#ee5f18', '#b8300f', '#5b1a12'];
const rnd = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

// One ragged cloud, lit from the upper left, in four flat shades.
function puff(kind, n) {
  const key = kind + n;
  if (puffs[key]) return puffs[key];
  const S = 26, c = puffs[key] = document.createElement('canvas'), x = c.getContext('2d');
  c.width = c.height = S;
  const lobes = Array.from({ length: 7 }, (_, k) => [S / 2 + (rnd(n * 9 + k) - 0.5) * 11, S / 2 + (rnd(n * 5 + k + 40) - 0.5) * 10, 4 + rnd(n + k * 3) * 4]);
  for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
    let d = 9, light = 0;
    for (const [a, b, r] of lobes) { const q = Math.hypot(i - a, j - b) / r; if (q < d) { d = q; light = ((a - i) + (b - j) * 1.4) / r; } }
    if (d > 1 || (d > 0.8 && (i + j) % 2)) continue;
    x.fillStyle = SHADES[kind][Math.max(0, Math.min(3, Math.floor(1.6 + light * 1.5)))];
    x.fillRect(i, j, 1, 1);
  }
  return c;
}

function cloud(ctx, kind, n, x, y, size, alpha) {
  if (alpha <= 0.02) return;
  ctx.globalAlpha = Math.min(1, alpha);
  ctx.drawImage(puff(kind, n % 4), Math.round((x - size / 2) * 2) / 2, Math.round((y - size / 2) * 2) / 2, size, size);
}

// A column of smoke rising from (x, y). strength 0..1
export function smoke(ctx, x, y, size, t, seed, strength = 1, kind = 'smoke') {
  const was = ctx.imageSmoothingEnabled; ctx.imageSmoothingEnabled = false;
  for (let k = 0; k < 7; k++) {
    const p = (t * 0.32 + k / 7 + rnd(seed) * 3) % 1, n = Math.floor(t * 0.32 + k / 7 + rnd(seed) * 3);
    cloud(ctx, kind, k + n, x + Math.sin(p * 4 + k * 1.7 + seed) * 3 * size + p * 16 * size, y - p * 74 * size, (13 + p * 34) * size, strength * 0.95 * Math.min(1, p * 7) * (1 - p) ** 0.6);
  }
  ctx.globalAlpha = 1; ctx.imageSmoothingEnabled = was;
}

// Licking flames: small squares that rise, shrink and cool from pale yellow to dark red.
export function fire(ctx, x, y, size, t, seed) {
  const flick = 0.85 + 0.15 * Math.sin(t * 13 + seed * 5);
  ctx.globalAlpha = 0.22 * flick; ctx.fillStyle = '#ff9a30';
  ctx.beginPath(); ctx.ellipse(x, y, 13 * size, 7 * size, 0, 0, 7); ctx.fill();
  ctx.globalAlpha = 1;
  for (let k = 0; k < 26; k++) {
    const u = t * (1.5 + rnd(k + seed) * 0.9) + rnd(k * 3 + seed), p = u % 1, n = Math.floor(u), a = rnd(n * 7 + k * 13 + seed) - 0.5;
    const w = (1 - p) * (1 - Math.abs(a) * 0.9), s = Math.max(1, Math.round((1 + 4.4 * w) * size * 2) / 2);
    const px = x + a * 15 * size * (1 - p * 0.75) + Math.sin(t * 7 + k + p * 5) * p * 2.2 * size, py = y - p * (15 + 13 * (1 - Math.abs(a) * 2)) * size * flick;
    ctx.fillStyle = FLAME[Math.min(5, Math.floor(p * 4.2 + Math.abs(a) * 3.4))];
    ctx.fillRect(Math.round((px - s / 2) * 2) / 2, Math.round((py - s) * 2) / 2, s, s);
  }
  for (let k = 0; k < 4; k++) { // sparks
    const u = t * 0.7 + rnd(k * 17 + seed), p = u % 1, n = Math.floor(u);
    ctx.fillStyle = p < 0.5 ? '#ffd65a' : '#e8641c';
    ctx.fillRect(Math.round(x + (rnd(n + k) - 0.5) * 22 * size + Math.sin(t * 3 + k) * 3), Math.round(y - 14 * size - p * 34 * size), 1, 1);
  }
}

// Dust thrown out when a building comes down. p runs from 0 to 1.
export function burst(ctx, x, y, r, p, seed) {
  const was = ctx.imageSmoothingEnabled; ctx.imageSmoothingEnabled = false;
  const n = 12 + Math.round(r / 6), go = 1 - (1 - p) ** 2.4;
  for (let k = 0; k < n; k++) {
    const a = k * 2.4 + seed, q = 0.45 + rnd(k + seed) * 0.65;
    cloud(ctx, k % 3 ? 'dust' : 'ash', k, x + Math.cos(a) * r * q * (0.35 + go), y + Math.sin(a) * r * 0.5 * q * (0.35 + go) - go * (8 + rnd(k * 5) * 26), (14 + 22 * go) * (0.7 + q * 0.5), 0.85 * Math.min(1, p * 9) * (1 - p) ** 0.9);
  }
  ctx.globalAlpha = 1; ctx.imageSmoothingEnabled = was;
}
