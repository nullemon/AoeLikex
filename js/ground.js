// Paints the land and water. Every surface is a repeating pixel texture (tools/blender/ground_tex.py); this file
// decides which one shows at each pixel, with ragged edges where they meet, and scatters small plants and stones.
// Water is left partly see-through: the renderer draws the moving water underneath, so the bed shows in the shallows.
import { TILE_W, TILE_H } from './data.js';
import { LOOK, LOOKS } from './looks.js';
import { T_DIRT, T_WATER, T_FORD, mulberry32 } from './map.js';

const HW = TILE_W / 2, HH = TILE_H / 2, NS = 256;
export const GROUND_FILES = ['grass', 'drygrass', 'dirt', 'forest', 'sand', 'riverbed', 'water'];
let noise = null, tex = null; // tex: [full size, half size for the zoomed-out view]
export const groundDensity = (low) => tex[low ? 1 : 0].dens; // texture pixels per map pixel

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
  return { broad: smooth(32), mid: smooth(16), fine: smooth(4), grain };
}

export function setGroundImages(imgs) {
  tex = [1, 2].map((div) => {
    const TW = imgs.grass.width / div, TH = imgs.grass.height / div, set = { TW, TH, dens: TW / 512 };
    for (const k of GROUND_FILES) {
      const c = document.createElement('canvas'); c.width = TW; c.height = TH;
      const x = c.getContext('2d', { willReadFrequently: true });
      x.drawImage(imgs[k], 0, 0, TW, TH);
      set[k] = x.getImageData(0, 0, TW, TH).data;
    }
    return set;
  });
}

// What each tile is like, spread a little into its neighbours. Kept with the map.
export function groundFields(map) {
  if (map.ground) return map.ground;
  const N = map.size, T = map.terrain, n = N * N, F = { wet: new Float32Array(n), ford: new Float32Array(n), dirt: new Float32Array(n), wood: new Float32Array(n), worn: new Float32Array(n), decor: [] };
  const trees = new Float32Array(n), taken = new Uint8Array(n);
  for (const o of map.nodes) { taken[o.j * N + o.i] = 1; if (o.type === 'tree') trees[o.j * N + o.i] = 1; }
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = j * N + i, t = T[k];
    F.wet[k] = t === T_WATER || t === T_FORD ? 1 : 0; F.ford[k] = t === T_FORD ? 1 : 0; F.dirt[k] = t === T_DIRT ? 1 : 0;
    let s = 0;
    for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) if (map.inside(i + a, j + b)) s += trees[(j + b) * N + i + a] * (a || b ? 0.16 : 0.75);
    F.wood[k] = Math.min(1, s);
  }
  map.ground = F;
  scatter(map, F, taken);
  return F;
}

// Small plants and stones, always in the same places for the same map.
function scatter(map, F, taken) {
  const N = map.size, rnd = mulberry32(N * 31 + map.nodes.length), one = (...a) => a[Math.floor(rnd() * a.length)];
  const wetAt = (i, j) => (map.inside(i, j) ? F.wet[j * N + i] : 0);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = j * N + i, r = rnd(), x = i + 0.2 + rnd() * 0.6, y = j + 0.2 + rnd() * 0.6;
    const meadow = Math.sin(i * 0.55 + 2) * Math.sin(j * 0.6 + i * 0.2) > 0.45; // flowers keep together
    let near = 0;
    for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) near += wetAt(i + a, j + b);
    let name = null;
    if (F.ford[k]) name = null;
    else if (F.wet[k]) { if (near < 9 && r < 0.30) name = r < 0.17 ? one('reeds1', 'reeds2') : one('lotus', 'pads', 'pads'); }
    else if (near && F.dirt[k]) { if (r < 0.16) name = one('reeds2', 'tuft2', 'tuft1'); else if (r < 0.20) name = 'rocks1'; }
    else if (taken[k] && F.wood[k] < 0.5) name = null;
    else if (F.wood[k] > 0.4) { if (r < 0.42) name = one('fern', 'fern', 'fern', 'shrub', 'tuft2'); else if (r < 0.47) name = 'log1'; }
    else if (F.dirt[k]) { if (r < 0.10) name = one('dry1', 'dry2'); else if (r < 0.115) name = 'rocks1'; }
    else if (meadow && r < 0.34) name = one('flowerA', 'flowerB', 'tuft1', 'tuft2');
    else if (r < 0.15) name = one('tuft1', 'tuft2', 'tuft2', 'dry1', 'dry2');
    else if (r < 0.165) name = 'shrub'; else if (r < 0.173) name = one('rocks1', 'rocks2'); else if (r < 0.177) name = 'mound';
    if (name) F.decor.push({ name, i, j, sx: Math.round((x - y) * HW), sy: Math.round((x + y) * HH) });
  }
  F.decor.sort((a, b) => a.sy - b.sy);
}

// Earth is trodden bare around these buildings. Returns the tiles that changed, as [i, j] pairs.
export function wearGround(map, buildings) {
  const F = groundFields(map), N = map.size, w = new Float32Array(N * N), out = [];
  for (const b of buildings) {
    const h = b.size / 2, i0 = Math.round(b.x - h), j0 = Math.round(b.y - h);
    for (let j = j0 - 1; j <= j0 + b.size; j++) for (let i = i0 - 1; i <= i0 + b.size; i++) {
      if (!map.inside(i, j)) continue;
      const rim = i < i0 || j < j0 || i >= i0 + b.size || j >= j0 + b.size, k = j * N + i;
      w[k] = Math.max(w[k], rim ? 0.42 : 1);
    }
  }
  for (let k = 0; k < w.length; k++) if (w[k] !== F.worn[k]) out.push([k % N, Math.floor(k / N)]);
  F.worn = w;
  return out;
}

const lit = (now, base) => now.map((c, n) => c / base[n]);

// Fill a canvas with the part of the map (in map pixels) that starts at (x0, y0) and is w x h large, for the piece (ci, cj) of C x C tiles.
// low: half the detail, for the zoomed-out view.
export function paintGround(ctx, map, x0, y0, w, h, ci, cj, C, sprites, low) {
  const S = tex[low ? 1 : 0], { TW, TH, dens } = S, pw = w * dens, ph = h * dens, px0 = Math.round(x0 * dens), py0 = Math.round(y0 * dens);
  const wrap = (v, n) => ((v % n) + n) % n;
  noise = noise || makeNoise();
  const F = groundFields(map), { broad, mid, fine, grain } = noise, N = map.size, { wet, ford, dirt, wood, worn } = F;
  const gTint = lit(LOOK.grass, LOOKS.classic.grass), dTint = lit(LOOK.dirt, LOOKS.classic.dirt), none = [1, 1, 1];
  // land overlaps the next piece by a pixel so no gap shows; water must not, or the overlap would look darker
  const id = ctx.createImageData(pw, ph), d = id.data, midX = x0 + w / 2, midY = y0 + h / 2;
  for (let y = 0; y < ph; y++) {
    const fy = (y + 0.5) / dens + y0, sy = Math.floor(fy), half = w / 2 * (1 - Math.abs(fy - midY) / (h / 2)) + 2;
    const ty = wrap(y + py0, TH) * TW, ty2 = wrap(y + py0 + Math.round(101 * dens), TH) * TW, gy = ((y + py0) & 255) * NS;
    for (let x = Math.max(0, Math.floor((midX - half - x0) * dens)), xe = Math.min(pw, Math.ceil((midX + half - x0) * dens)); x < xe; x++) {
      const fx = (x + 0.5) / dens + x0, sx = Math.floor(fx), wx = (fy / HH + fx / HW) / 2, wy = (fy / HH - fx / HW) / 2;
      const a = (sx & 255) + ((sy * 2) & 255) * NS, b = ((sx + 91) & 255) + ((sy * 2 + 37) & 255) * NS;
      const big = broad[((sx >> 2) & 255) + ((sy >> 1) & 255) * NS], g = grain[((x + px0) & 255) + gy];
      // the four nearest tiles, weighted
      const fi = wx - 0.5, fj = wy - 0.5, i = Math.floor(fi), j = Math.floor(fj), u = fi - i, v = fj - j;
      const i0 = i < 0 ? 0 : i >= N ? N - 1 : i, i1 = i + 1 < 0 ? 0 : i + 1 >= N ? N - 1 : i + 1, j0 = (j < 0 ? 0 : j >= N ? N - 1 : j) * N, j1 = (j + 1 < 0 ? 0 : j + 1 >= N ? N - 1 : j + 1) * N;
      const p = j0 + i0, q = j0 + i1, r = j1 + i0, s = j1 + i1, kp = (1 - u) * (1 - v), kq = u * (1 - v), kr = (1 - u) * v, ks = u * v;
      const W = wet[p] * kp + wet[q] * kq + wet[r] * kr + wet[s] * ks;
      const wob = (mid[b] - 0.5) * 0.7 + (fine[b] - 0.5) * 0.3, t = (ty + wrap(x + px0, TW)) * 4, n = (y * pw + x) * 4;
      const edge = W + wob * 0.5 + (g - 0.5) * 0.03;
      let src, o = t, k = 0.90 + big * 0.2, tint = none, alpha = 255;
      if (edge > 0.5) {
        if (Math.floor(wx / C) !== ci || Math.floor(wy / C) !== cj) continue;
        const fo = ford[p] * kp + ford[q] * kq + ford[r] * kr + ford[s] * ks, dep = Math.min(1, (edge - 0.5) * 2.1), ff = Math.max(0, Math.min(1, (fo - wob * 0.4 - 0.25) * 2));
        src = S.riverbed;
        // the bed fades with depth; a ford stays shallow all the way across
        const clear = Math.max(1 - dep * 1.5, ff * (0.50 + mid[a] * 0.30), 0);
        const deep = 1 - clear, foam = edge < 0.525 + fine[a] * 0.03 && g > 0.3;
        d[n] = src[o] * 0.80 * clear + 8 * deep; d[n + 1] = src[o + 1] * 0.88 * clear + 38 * deep; d[n + 2] = src[o + 2] * 0.92 * clear + 62 * deep;
        d[n + 3] = 255 * (clear * 0.80 + deep * (0.12 + 0.26 * dep));
        if (foam) { d[n] = 214; d[n + 1] = 226; d[n + 2] = 216; d[n + 3] = 190; }
        continue;
      }
      const D = Math.max(dirt[p] * kp + dirt[q] * kq + dirt[r] * kr + dirt[s] * ks, worn[p] * kp + worn[q] * kq + worn[r] * kr + worn[s] * ks);
      const V = wood[p] * kp + wood[q] * kq + wood[r] * kr + wood[s] * ks;
      // bright blades of grass reach over the edge of bare ground, dark gaps between them let it in
      const o2 = mid[a] + (g - 0.5) * 0.25 > 0.5 ? (ty2 + wrap(x + px0 + Math.round(217 * dens), TW)) * 4 : t;
      const blade = (S.grass[o2 + 1] - 118) / 255 * 0.55, bare = D + wob * 0.75 - blade;
      if (W > 0.04 && edge - blade * 0.5 > 0.24) {
        src = S.sand; k *= edge > 0.42 ? 0.66 : edge > 0.38 ? 0.8 : 0.94; // wet sand by the water
      } else if (V + wob * 0.7 - blade > 0.42) { src = S.forest; k *= 1.05; }
      else if (bare > 0.52) { src = S.dirt; tint = dTint; if (bare < 0.57) k *= 0.82; }
      else if (bare > 0.27 || big + wob * 0.35 - blade * 0.6 > 0.74) { src = S.drygrass; tint = gTint; o = o2; }
      else { src = S.grass; tint = gTint; o = o2; k *= 1.08 - V * 0.25; }
      d[n] = src[o] * k * tint[0]; d[n + 1] = src[o + 1] * k * tint[1]; d[n + 2] = src[o + 2] * k * tint[2]; d[n + 3] = alpha;
    }
  }
  ctx.putImageData(id, 0, 0);
  for (const o of F.decor) {
    if (o.sy < y0 - 60 || o.sy > y0 + h + 60 || o.sx < x0 - 60 || o.sx > x0 + w + 60 || F.worn[o.j * N + o.i] > 0.9) continue;
    const m = sprites.man.decor[o.name];
    const k = dens / m.pixel;
    ctx.drawImage(sprites.raw[m.file], Math.round((o.sx - x0) * dens - m.ax * k), Math.round((o.sy - y0) * dens - m.ay * k), m.w * k, m.h * k);
  }
}
