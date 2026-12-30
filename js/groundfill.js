// The dearest part of painting the ground (js/ground.js): which surface shows at each point, and its colour. Nothing here knows the page or the game: this file runs
// in the game itself and also as a second thread beside it, with the same result point for point. It must import nothing.
export const NS = 256;
export const STEP = 8; // map pixels between the points of the coarse grid
export const WET = 0, SHORE = 1, FORD = 2, BARE = 3, WOOD = 4, LIGHT = 5, DRY = 6, DOWN = 7, POOL = 8, BEAT = 9, TRACK = 10, FIELD = 11, PAVE = 12, RED = 13, ROCK = 14, WAYS = 15;
export const GRASS = 1, DRYGRASS = 2, DIRT = 3, FOREST = 4, SAND = 5, WATER = 6, FALLOW = 7, PAVING = 8, STONE = 9;
const between = (r, p, u) => r[p] + (r[p + 1] - r[p]) * u, climb = (r, p, n) => (r[p + 1] - r[p]) / n;
const dep0 = (edge) => Math.min(1, Math.max(0, (edge - 0.5) * 3)); // 0 at the waterline
const none = [1, 1, 1], straw = [1.66, 1.46, 1.00], shoot = [1.02, 1.30, 0.62], clay = [1.05, 1, 0.88], wrap = (v, n) => ((v % n) + n) % n;

// job: the work as put together in groundWork(); S: the textures in its size. Fills job.d (colours) and job.kinds; returns the points near the waterline, for the foam.
export function* fill(job, S, noise) {
  const { pw, ph, w, h, x0, y0, midX, midY, dens, px0, py0, TW, TH, ci, cj, C, d, kinds, G, gw, own, glass, hill, stairs, fields, gTint, dTint, sTint, ochre, ruddy, hay } = job;
  const { mid, fine, grain, wobble } = noise, HW = job.HW, HH = job.HH, bedrock = S[job.crag], row = new Float32Array(WAYS * gw), cell = (job.step || STEP) * dens, near = [];
  for (let y = 0; y < ph; y++) {
    if (y % 8 === 7) yield;
    const fy = (y + 0.5) / dens + y0, sy = Math.floor(fy), half = w / 2 * (1 - Math.abs(fy - midY) / (h / 2)) + 14; // a rim to see what lies next door
    const ty = wrap(y + py0, TH) * TW, ty2 = wrap(y + py0 + Math.round(101 * dens), TH) * TW, gy = ((y + py0) & 255) * NS;
    const rowA = ((sy * 2) & 255) * NS, rowB = ((sy * 2 + 37) & 255) * NS;
    const gj = Math.floor((y + 0.5) / cell), gv = (y + 0.5) / cell - gj, g0 = gj * gw;
    for (let c = 0; c < WAYS; c++) for (let i = 0; i < gw; i++) row[c * gw + i] = G[c][g0 + i] * (1 - gv) + G[c][g0 + gw + i] * gv;
    let wet = 0, wetUp = 0, shore = 0, shoreUp = 0, ford = 0, fordUp = 0, worn = 0, wornUp = 0, wood = 0, woodUp = 0, light = 0, lightUp = 0, dry = 0, dryUp = 0, down = 0, downUp = 0, pool = 0, poolUp = 0, beat = 0, beatUp = 0, track = 0, trackUp = 0, plot = 0, plotUp = 0, brick = 0, brickUp = 0, red = 0, redUp = 0, crag = 0, cragUp = 0; // the slow changes at this pixel, and how they grow to the right
    const foot = stairs.find((o) => fy > o.sy - 22 && fy < o.sy + 30), stair = foot ? foot.sx : 0;
    let was = -1, x = Math.max(0, Math.floor((midX - half - x0) * dens)), tx = wrap(x + px0 - 1, TW), tx2 = wrap(tx + Math.round(217 * dens), TW);
    for (let xe = Math.min(pw, Math.ceil((midX + half - x0) * dens)); x < xe; x++) {
      if (++tx === TW) tx = 0; if (++tx2 === TW) tx2 = 0;
      const gi = Math.floor(x / cell);
      if (gi !== was) {
        was = gi; const u = (x + 0.5) / cell - gi;
        wet = between(row, WET * gw + gi, u); wetUp = climb(row, WET * gw + gi, cell); shore = between(row, SHORE * gw + gi, u); shoreUp = climb(row, SHORE * gw + gi, cell); ford = between(row, FORD * gw + gi, u); fordUp = climb(row, FORD * gw + gi, cell); worn = between(row, BARE * gw + gi, u); wornUp = climb(row, BARE * gw + gi, cell); wood = between(row, WOOD * gw + gi, u); woodUp = climb(row, WOOD * gw + gi, cell); light = between(row, LIGHT * gw + gi, u); lightUp = climb(row, LIGHT * gw + gi, cell); dry = between(row, DRY * gw + gi, u); dryUp = climb(row, DRY * gw + gi, cell); down = between(row, DOWN * gw + gi, u); downUp = climb(row, DOWN * gw + gi, cell); pool = between(row, POOL * gw + gi, u); poolUp = climb(row, POOL * gw + gi, cell); beat = between(row, BEAT * gw + gi, u); beatUp = climb(row, BEAT * gw + gi, cell); track = between(row, TRACK * gw + gi, u); trackUp = climb(row, TRACK * gw + gi, cell); plot = between(row, FIELD * gw + gi, u); plotUp = climb(row, FIELD * gw + gi, cell); brick = between(row, PAVE * gw + gi, u); brickUp = climb(row, PAVE * gw + gi, cell); red = between(row, RED * gw + gi, u); crag = between(row, ROCK * gw + gi, u); cragUp = climb(row, ROCK * gw + gi, cell); redUp = climb(row, RED * gw + gi, cell);
      } else { wet += wetUp; shore += shoreUp; ford += fordUp; worn += wornUp; wood += woodUp; light += lightUp; dry += dryUp; down += downUp; pool += poolUp; beat += beatUp; track += trackUp; plot += plotUp; brick += brickUp; red += redUp; crag += cragUp; }
      if (hill && hill.done[y * pw + x]) continue;
      const fx = (x + 0.5) / dens + x0, sx = Math.floor(fx), a = (sx & 255) + rowA, b = ((sx + 91) & 255) + rowB;
      const g = grain[((x + px0) & 255) + gy], wob = wobble[b], t = (ty + tx) * 4, i = y * pw + x, n = i * 4;
      let edge = wet + wob * 0.13 + (g - 0.5) * 0.012; const lip = down + (mid[a] - 0.66) * 2; // lip: how much of a broken bank stands here
      if (stair) { const q = Math.min(1, (90 - Math.abs(fx - stair)) / 12); if (q > 0) edge = Math.max(edge, 0.44 + 0.22 * q); } // no old bank to be seen through the drowned steps
      if (edge > 0.5) {
        kinds[i] = WATER;
        // water must not overlap the next piece, or the overlap would look darker
        const wx = (fy / HH + fx / HW) / 2, wy = (fy / HH - fx / HW) / 2;
        if (Math.floor(wx / C) !== ci || Math.floor(wy / C) !== cj) continue;
        const ff = Math.max(0, Math.min(1, (ford + wob * 0.5 - 0.16) * 1.35)), run = mid[a]; // a ford stays shallow all the way across
        let dep = Math.max(0, Math.min(1, (edge - 0.5) * 2.3 * (1 + pool * 1.5) + (wob * 0.10 + (g - 0.5) * 0.03) * (1 - dep0(edge)))); // banks of silt reach out here, the deep comes close there
        dep *= 1 - 0.74 * ff;
        // from below: the deep, the silt that clouds the water, the bed that shows through where it is shallow, and what the water mirrors
        const L = (ff > 0.3 + wob * 0.5 || run > 0.62 ? S.riverbedBed : S.sandBed)[ty + tx];
        const deep = 0.30 * dep * dep * (3 - 2 * dep), silt = 0.42 * Math.exp(-dep * 2.2), bed = 0.94 * Math.exp(-dep * (4.6 - ff * 0.6)) * (0.86 + 0.28 * L - 0.14);
        let R_ = 34 * deep, G_ = 146 * deep, B_ = 178 * deep, al = deep;
        R_ = R_ * (1 - silt) + 126 * silt; G_ = G_ * (1 - silt) + 214 * silt; B_ = B_ * (1 - silt) + 204 * silt; al = al * (1 - silt) + silt;
        const w1 = 0.70 + 0.22 * Math.min(1, dep * 4); // darkest at the very edge, where the bed is only wet
        R_ = R_ * (1 - bed) + 220 * L * w1 * bed; G_ = G_ * (1 - bed) + 212 * L * w1 * bed; B_ = B_ * (1 - bed) + 168 * L * w1 * bed; al = al * (1 - bed) + bed;
        let sh = Math.max(0, Math.min(1, down * 1.2)) * Math.max(0, 1 - (edge - 0.5) / (0.16 + run * 0.10)) * 0.50, r0 = 26, r1 = 34, r2 = 20; // the far bank darkens the water at its foot
        if (glass) { const q = (y * pw + Math.max(0, Math.min(pw - 1, x + Math.round((fine[((sx >> 2) & 255) + ((sy * 3) & 255) * NS] - 0.5) * 7)))) * 4, m = glass[q + 3] / 255 * 0.50 * (0.65 + run * 0.6); if (m > sh) { sh = m; r0 = glass[q] * 0.42; r1 = glass[q + 1] * 0.46; r2 = glass[q + 2] * 0.42; } }
        if (sh > 0) { R_ = R_ * (1 - sh) + r0 * sh; G_ = G_ * (1 - sh) + r1 * sh; B_ = B_ * (1 - sh) + r2 * sh; al = al * (1 - sh) + sh; }
        d[n] = R_ / al; d[n + 1] = G_ / al; d[n + 2] = B_ / al; d[n + 3] = 255 * al;
        const out = (edge - 0.5) / 0.10;
        if (out < 1.1 && mid[((sx >> 1) & 255) + ((sy + 60) & 255) * NS] > 0.46) near.push(i, out, beat + 8, fine[b] * 0.75 + g * 0.25);
        continue;
      }
      // bright blades of grass reach over the edge of bare ground, dark gaps between them let it in
      const o2 = mid[a] + (g - 0.5) * 0.25 > 0.5 ? (ty2 + tx2) * 4 : t;
      const blade = (S.grassTall[o2 >> 2] - 118) / 255 * 0.55, stalk = (S.drygrassTall[o2 >> 2] - 120) / 255 * 1.1, bare = worn + wob * 0.75 - blade * 0.4 - stalk * 0.7, sandy = shore + wob * 0.13 - blade * 0.20;
      let src, o = t, k = light, tint = none, kind, rust = 0; const lane = track + wob * 0.10;
      const damp = edge - 0.24 - wob * 0.24 - (g - 0.5) * 0.03; // over 0: the mud the water has wetted
      if (sandy > 0.27 || edge > 0.465 + (blade - 0.06) * 0.35) {
        kind = SAND; src = S.sand; tint = sTint;
        if (damp > 0) k *= Math.max(0.46, 1 - damp * 2.3);
        if (lip > 0.12 && edge > 0.42) { src = S.dirt; k = edge > 0.445 + fine[b] * 0.02 ? 0.40 + fine[a] * 0.26 : 0.94; } // a low broken bank facing us
      } else if (brick + wob * 0.6 > 0.62) { // worn brick, earth between and over it at the edge
        kind = PAVING; src = S.paving; tint = clay; if (brick + wob * 0.6 < 0.665) k *= 0.72;
      } else if (plot + wob * 0.12 > -0.17 && (worn < 0.8 || track > 1.2)) { // a field inside its low bank of earth
        const q = plot + wob * 0.12, f = fields[own[g0 + gi] - 1] || fields[0], turned = f.turn ? (ty + TW - 1 - tx) * 4 : t; // the plough went along the one side of the tiles or along the other
        if (q > 0.10) {
          kind = FALLOW; src = S.fallow; o = turned; rust = red * 0.8; if (q < 0.17) k *= 0.62; else if (q < 0.42) k *= 0.90; // a shadow under the bank, then the strip where the oxen turn
          const along = f.turn ? (fy / HH + fx / HW) / 2 : (fy / HH - fx / HW) / 2;
          if (f.crop === 1) { // stubble in close rows, bleached by the sun, thin where the sheaves were dragged
            const s = Math.abs(((along * 4 + wob * 0.12) % 1 + 1) % 1 - 0.5) * 2; k *= 1.10;
            if (q > 0.20 && s + stalk * 1.3 + (mid[b] - 0.62) * 0.9 < 0.52) { kind = DRYGRASS; src = S.drygrass; o = o2; tint = straw; rust = 0; k *= 1.02 - s * 0.28; }
          } else if (f.crop === 2) { // young green on the backs of the furrows, with gaps where the birds were
            const s = Math.abs(((along * 2 + wob * 0.10) % 1 + 1) % 1 - 0.75) * 2; k *= 0.90;
            if (q > 0.22 && Math.min(s, 2 - s) - blade * 1.6 - (g - 0.5) * 0.22 + (0.42 - mid[b]) * 0.8 < 0.30) { kind = GRASS; src = S.grass; o = o2; tint = shoot; rust = 0; k *= 1.20 - Math.min(s, 2 - s) * 0.5; }
          }
        } else if (q > -0.05 && blade + (mid[a] - 0.5) * 0.35 < 0.10) { kind = DIRT; src = S.dirt; tint = dTint; rust = red * ruddy; k *= q > 0.03 ? 1.02 : 1.16; } // the bank, lit from above, grass on it here and there
        else { kind = DRYGRASS; src = S.drygrass; tint = hay; o = o2; k *= q < -0.10 ? 0.86 : 1.10; }
      } else if (crag + wob * 0.10 - blade * 0.20 - stalk * 0.15 > 0.60) { kind = STONE; src = bedrock; tint = ochre; if (crag + wob * 0.10 - blade * 0.20 - stalk * 0.15 < 0.612) k *= 0.72;
      } else if (wood + wob * 0.7 - blade > 0.42) { kind = FOREST; src = S.forest; k *= 1.05; }
      else if (bare > 0.52 || track + wob * 0.55 - blade * 0.5 < 0.40) { kind = DIRT; src = S.dirt; tint = dTint; rust = red * ruddy; if (bare < 0.56) k *= 0.76;
        if (lane < 0.56) { // two ruts with grass left standing between them, where it was not trodden away
          rust = Math.min(1, red + 0.35); const rut = Math.abs(lane - 0.27);
          if (rut < 0.075) k *= 0.74 + rut * 1.6; else if (lane > 0.27 && rut < 0.12) k *= 1.10; else if (lane < 0.13 && mid[b] + (g - 0.5) * 0.3 > 0.60) { kind = DRYGRASS; src = S.drygrass; tint = hay; o = o2; rust = 0; k *= 0.94; } else k *= 1.03;
        } }
      else if (worn + wob * 0.75 - blade * 1.3 > 0.33 || dry + wob * 0.35 - blade * 1.3 > 0.72) { kind = DRYGRASS; src = S.drygrass; tint = hay; o = o2; }
      else { kind = GRASS; src = S.grass; tint = gTint; o = o2; k *= 1.06 - wood * 0.25; }
      kinds[i] = kind;
      const warm = kind === GRASS ? 1 + (dry - 0.42) * 0.55 : 1; // the green leans to straw or to deep green from place to place
      k *= 1.17; d[n] = src[o] * k * tint[0] * warm; d[n + 1] = src[o + 1] * k * tint[1] * (1 - 0.09 * rust); d[n + 2] = src[o + 2] * k * tint[2] * (1 - 0.20 * rust); d[n + 3] = 255;
    }
  }
  if (hill) for (let i = 0; i < hill.dim.length; i++) if (hill.dim[i] && kinds[i] !== WATER) { const k = 1 - hill.dim[i] / 60 * 0.17, n = i * 4; d[n] *= k; d[n + 1] *= k; d[n + 2] *= k * 1.03; } // the shadow of the hill on the plain
  return near;
}

if (typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope) {
  let noise = null; const sets = [{}, {}];
  self.onmessage = ({ data }) => {
    if (data.noise) noise = data.noise;
    if (data.sets) data.sets.forEach((t, i) => Object.assign(sets[i], t));
    if (data.work) { const o = data.work, go = fill(o, sets[o.size], noise); let q; do q = go.next(); while (!q.done); self.postMessage({ id: o.id, d: o.d, kinds: o.kinds, near: q.value }, [o.d.buffer, o.kinds.buffer]); }
  };
}
