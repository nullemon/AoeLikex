// Paints the land and water as pixels: a few flat shades per surface, with natural, uneven edges between them.
import { TILE_W, TILE_H } from './data.js';
import { LOOK } from './looks.js';
import { T_DIRT, T_WATER, T_FORD, mulberry32 } from './map.js';

const HW = TILE_W / 2, HH = TILE_H / 2, NS = 256;
let noise = null; // tiling textures: broad patches, small patches, single-pixel grain

function makeNoise() {
  const rnd = mulberry32(77), grain = new Float32Array(NS * NS);
  for (let n = 0; n < grain.length; n++) grain[n] = rnd();
  const smooth = (cell) => {
    const c = NS / cell, g = Array.from({ length: c * c }, rnd), out = new Float32Array(NS * NS);
    for (let y = 0; y < NS; y++) for (let x = 0; x < NS; x++) {
      const fx = x / cell, fy = y / cell, i = Math.floor(fx), j = Math.floor(fy);
      let u = fx - i, v = fy - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
      const i1 = (i + 1) % c, j1 = (j + 1) % c;
      out[y * NS + x] = (g[j * c + i] * (1 - u) + g[j * c + i1] * u) * (1 - v) + (g[j1 * c + i] * (1 - u) + g[j1 * c + i1] * u) * v;
    }
    return out;
  };
  return { broad: smooth(64), mid: smooth(16), fine: smooth(4), grain };
}

const shades = (base, ks) => ks.map((k) => base.map((c) => Math.min(255, Math.round(c * k))));

// Fill a w x h image whose top-left pixel is the map-screen point (x0, y0).
export function paintGround(ctx, map, x0, y0, w, h) {
  noise = noise || makeNoise();
  const { broad, mid, fine, grain } = noise, N = map.size, T = map.terrain;
  const pal = {
    grass: shades(LOOK.grass, [0.80, 0.88, 0.95, 1.02, 1.10, 1.18]),
    dirt: shades(LOOK.dirt, [0.80, 0.88, 0.95, 1.01, 1.07, 1.14]),
    bank: shades([156, 132, 88], [0.72, 0.84, 0.94, 1.0, 1.06, 1.12]),
    water: shades([50, 104, 140], [0.78, 0.86, 0.93, 1.0, 1.08, 1.18]),
    ford: shades([112, 146, 142], [0.78, 0.87, 0.94, 1.0, 1.08, 1.18]),
  };
  const id = ctx.createImageData(w, h), d = id.data;
  const at = (i, j) => T[Math.max(0, Math.min(N - 1, j)) * N + Math.max(0, Math.min(N - 1, i))];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const sx = x + x0, sy = y + y0, wx = (sy / HH + sx / HW) / 2, wy = (sy / HH - sx / HW) / 2;
    if (wx < -0.05 || wy < -0.05 || wx > N + 0.05 || wy > N + 0.05) continue;
    const a = (sx & 255) + ((sy * 2) & 255) * NS, b = ((sx + 91) & 255) + ((sy * 2 + 37) & 255) * NS, g = grain[(sx & 255) + (sy & 255) * NS];
    // how much of the ground around this point is wet, deep or bare
    const i = Math.floor(wx - 0.5), j = Math.floor(wy - 0.5), u = wx - 0.5 - i, v = wy - 0.5 - j;
    let wet = 0, ford = 0, dirt = 0;
    for (let q = 0; q < 4; q++) {
      const t = at(i + (q & 1), j + (q >> 1)), k = (q & 1 ? u : 1 - u) * (q >> 1 ? v : 1 - v);
      if (t === T_WATER) wet += k; else if (t === T_FORD) { wet += k; ford += k; } else if (t === T_DIRT) dirt += k;
    }
    const wob = (mid[b] - 0.5) * 0.7 + (fine[b] - 0.5) * 0.35;
    let set = pal.grass, s = broad[a] * 0.5 + mid[a] * 0.3 + g * 0.3 - 0.05;
    const edge = wet + wob * 0.55;
    if (edge > 0.5) {
      set = ford > wet * 0.5 + wob * 0.3 ? pal.ford : pal.water;
      s = set === pal.ford ? mid[a] * 0.5 + fine[b] * 0.5 + (g - 0.5) * 0.2 : broad[a] * 0.35 + mid[b] * 0.45 + (g - 0.5) * 0.12 + 0.1;
      if (edge < 0.60) s += 0.3; // pale shallows along the bank
    } else if (wet > 0.05 && edge > 0.27) { set = pal.bank; s = edge > 0.44 ? 0.1 + g * 0.2 : s; }
    else if (dirt + wob * 0.8 > 0.5) set = pal.dirt;
    let lv = Math.floor((s - 0.18) / 0.64 * 6); lv = lv < 0 ? 0 : lv > 5 ? 5 : lv;
    if (set === pal.grass && g > 0.985) lv = 5; else if (set === pal.dirt && g > 0.988) lv = 0;
    const c = set[lv], n = (y * w + x) * 4;
    d[n] = c[0]; d[n + 1] = c[1]; d[n + 2] = c[2]; d[n + 3] = 255;
    // a tuft is two pixels tall
    if (set === pal.grass && g > 0.985 && y > 0) { const m = n - w * 4; d[m] = c[0]; d[m + 1] = c[1]; d[m + 2] = c[2]; }
  }
  ctx.putImageData(id, 0, 0);
}
