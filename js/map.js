// Tile map: terrain, blocking grid, map generation and A* pathfinding.
import { LANDS, relief, clearings } from './lands.js';
import { wide as layWide } from './bigland.js';

export const T_GRASS = 0, T_DIRT = 1, T_WATER = 2, T_FORD = 3;

export function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// The land is an upright rectangle on the screen, W tiles to each side of the middle and H up and down, set slantwise into a square grid of W + H tiles. The lands of the battles are small, medium or large, but all in one grid of 350 tiles, so that one number (O in js/missions/kit.js) serves all.
// size: tiles along the side of a square of the same area. A battle keeps the measures of its field, with more land around it (js/bigland.js).
export const MOVE = 91; // how far the field of a battle, laid out in a grid of its own, lies inside the large land
export function shape(size, battle) {
  const H = battle ? 164 : Math.round(size * 0.7625), W = battle ? 148 : Math.round(size * 0.656);
  return { W, H, N: W + H };
}

const NARROW = 25; // so many tiles farther a great siege machine goes for each tile of a lane that is too narrow for it
const HERD = 1.05; // tiles round an animal that lies in the water which boats keep clear of
export class GameMap {
  constructor(area, seed, land, battle = false, alone = false) { // alone: the field of a battle without the country round it, for js/bigland.js
    this.work = 0;
    if (typeof land === 'string') { if (!LANDS[land]) throw new Error(`the land ${land} has not been fetched: import js/lands/${land}.js first`); land = LANDS[land]; }
    const far = !alone && land && land.real && (land.far || (battle && land.bare)), { W, H, N: size } = far ? far : land && land.real ? land : shape(area, battle); // bare: a land that has not been given its wide country yet // real country brings its own measures: js/lands.js
    this.land = land || {}; this.area = area; this.battle = battle; this.W = W; this.H = H;
    this.size = size;
    this.move = far ? MOVE : 0; const field = (shape(area, true).N - area) / 2; // O in js/missions/kit.js
    this.off = alone ? field - MOVE : battle ? field : land && land.real ? field - MOVE : 0; // where the old corner of a battlefield lies in the grid
    const n = size * size;
    this.terrain = new Uint8Array(n);
    this.variant = new Uint8Array(n);
    this.block = new Uint8Array(n); // number of blockers on the tile
    this.occ = new Int32Array(n); // entity id standing on the tile (building or node), 0 if none
    this.side = new Uint8Array(n); // whose building blocks the tile: owner + 1, and 8 more where it is a gate its owner can walk through
    // A* scratch
    this._g = new Float32Array(n);
    this._parent = new Int32Array(n);
    this._stamp = new Uint32Array(n);
    this._closed = new Uint32Array(n);
    this._run = this.now = 0; // now: the clock of the game (js/game.js pathTo)
    this.nodes = [];
    this.bridges = []; this.deck = null; // js/bridges.js
    this.starts = []; this.pals = null; // pals: who stands with whom, only where there are teams (js/game.js)
    this.out = new Uint8Array(n); // 1 beyond the edge of the land
    this.near = new Int32Array(n); // the tile itself, or the nearest one on the land
    for (let j = 0; j < size; j++) for (let i = 0; i < size; i++) {
      const k = j * size + i, s = i + j + 1 - size, d = i - j;
      if (Math.abs(s) <= H && Math.abs(d) <= W) { this.near[k] = k; continue; }
      this.out[k] = 1; this.block[k] = 1;
      const s2 = Math.max(1 - H, Math.min(H - 1, s)) + size - 1, d2 = Math.max(1 - W, Math.min(W - 1, d)), lim = (v) => Math.max(0, Math.min(size - 1, v >> 1));
      this.near[k] = lim(s2 - d2) * size + lim(s2 + d2);
    }
    this.generate(seed);
  }

  idx(i, j) { return j * this.size + i; }
  inside(i, j) { return i >= 0 && j >= 0 && i < this.size && j < this.size && !this.out[j * this.size + i]; }
  // who: the side that wants to pass; its own gates are open to it. From 50 on it is a great siege machine of that side (js/bigsiege.js), from 100 on a boat, from 200 on a large ship (js/boats.js)
  passable(i, j, who = -1) {
    if (i < 0 || j < 0 || i >= this.size || j >= this.size) return false;
    const k = j * this.size + i;
    if (who >= 100) return this.afloat[k] >= (who >= 200 ? 2 : 1); if (who >= 50) who -= 50;
    return (this.terrain[k] !== T_WATER || (this.deck !== null && this.deck[k] > 0)) && (this.block[k] === 0 || this.side[k] === who + 9 || (this.pals !== null && who >= 0 && this.side[k] > 8 && this.pals[who][this.side[k] - 9]));
  }
  // Where a boat floats: 1 with water all round the tile, 2 with water two tiles wide all round it, 0 elsewhere (land, fords, rocks, a bridge of boats, the shallows along the bank).
  // Made when first asked for, and anew when something was set into the water. A battle that lays or takes away a bridge itself sets map.deep = null.
  get afloat() {
    if (this.deep) return this.deep; const N = this.size, out = this.deep = new Uint8Array(N * N), herd = this.shoal = new Uint8Array(N * N), wet = (i, j) => i < 0 || j < 0 || i >= N || j >= N || this.out[j * N + i] || (this.terrain[j * N + i] === T_WATER && !this.block[j * N + i] && !herd[j * N + i] && !this.low(j * N + i));
    for (const m of (this.flora ? this.flora.marks : [])) if (m.name === 'buffalo') for (let j = Math.floor(m.y - HERD); j <= m.y + HERD; j++) for (let i = Math.floor(m.x - HERD); i <= m.x + HERD; i++) if (this.inside(i, j) && Math.hypot(i + 0.5 - m.x, j + 0.5 - m.y) < HERD) herd[j * N + i] = 1; // buffalo lie in the river (js/flora.js, js/life.js): no hull ever comes over them
    const round = (i, j, r) => { for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) if (!wet(i + x, j + y)) return false; return true; };
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (this.inside(i, j) && round(i, j, 1)) out[j * N + i] = round(i, j, 2) ? 2 : 1;
    const lies = (i, j, l) => [[1, 0], [0, 1], [0.707, 0.707], [0.707, -0.707]].some(([c, s]) => wet(Math.floor(i + 0.5 + c * l), Math.floor(j + 0.5 + s * l)) && wet(Math.floor(i + 0.5 - c * l), Math.floor(j + 0.5 - s * l)));
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = j * N + i; if (out[k] > 1 && !lies(i, j, 3.6)) out[k] = 1; if (out[k] && !lies(i, j, 2.3)) out[k] = 0; } // a corner in which no boat could lie, whichever way it turns, is no water for boats
    return out;
  }
  shifted() { this.trails = this.holes = null; this.changed = (this.changed || 0) + 1; } // whoever changes terrain or block by himself says so: ways may have opened or closed
  low(k) { return this.deck !== null && this.deck[k] > 0 && this.bridges[this.deck[k] - 1][0] === 'wood'; } // a bridge of wood: no boat comes under it
  floor(k) { return this.deck !== null && this.deck[k] ? T_GRASS : this.terrain[k]; } // what is under the feet: the planks of a bridge give neither dust nor splashes
  dry(x, y) { const i = Math.floor(x), j = Math.floor(y); return this.inside(i, j) && this.terrain[j * this.size + i] !== T_WATER; } // land or ford: no place for a hull
  aground(x, y) { const i = Math.floor(x), j = Math.floor(y); return this.inside(i, j) && (this.terrain[j * this.size + i] !== T_WATER || this.low(j * this.size + i) || !!(this.afloat && this.shoal[j * this.size + i])); } // the same, and where animals lie in the water
  // How much room a great machine has on a tile: 2 free ground on all sides, 1 a way of two tiles, or a gate that is open to it, or just before one, 0 it is too narrow.
  room(i, j, who) {
    if (who >= 50) who -= 50; const N = this.size, at = (a, b) => (this.passable(i + a, j + b, who) ? 1 : 0), door = (a, b) => i + a >= 0 && j + b >= 0 && i + a < N && j + b < N && this.side[(j + b) * N + i + a] > 8 && at(a, b);
    if (!at(0, 0)) return 0; const n = at(0, -1), s = at(0, 1), w = at(-1, 0), e = at(1, 0), nw = at(-1, -1), ne = at(1, -1), sw = at(-1, 1), se = at(1, 1);
    if (n + s + w + e + nw + ne + sw + se === 8) return 2; if ((n && w && nw) || (n && e && ne) || (s && w && sw) || (s && e && se)) return 1;
    return door(0, 0) || door(0, -1) || door(0, 1) || door(-1, 0) || door(1, 0) ? 1 : 0;
  }
  passableAt(x, y, who) { return this.passable(Math.floor(x), Math.floor(y), who); }

  // A battle that has a land of its own (land.grow): no river, no ore; its forests, crags, bare earth and starts are laid out by the battle.
  // Every function gets places on the old 72-tile square, as everywhere in js/missions/, and may use nothing but them and rnd.
  // grow(x, y, rnd): 'tree', 'stone', 'berry' ... or null. earth(x, y): bare earth? keep(x, y): no wells, carts or cattle there. starts: two places. roads: rows of points, trodden paths.
  // water(x, y): 1 deep water, 2 a ford. sights: [name, x, y], wells, carts, hay and cattle where the battle wants them (js/flora.js).
  // Real country (js/lands.js) fills all this from measured heights, and adds map.steep (nobody can walk there), high, relief, shade, bank, flow, rivers and north.
  // soil: [r, g, b], how the colour of bare earth differs from the usual one (js/ground.js).
  layOut(seed) {
    const N = this.size, { earth, starts, water } = this.land, grow = (x, y, r) => this.land.grow(x, y, r), rnd = mulberry32(seed), at = (v) => v + 0.5 - this.off;
    this.fords = []; this.starts = starts.map(([x, y]) => ({ x: x + this.off, y: y + this.off }));
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const k = this.idx(i, j); this.variant[k] = Math.floor(rnd() * 256);
      if (!this.inside(i, j)) continue;
      if (earth && earth(at(i), at(j))) this.terrain[k] = T_DIRT;
      const w = water ? water(at(i), at(j)) : 0; if (w) { this.terrain[k] = w === 2 ? T_FORD : T_WATER; continue; }
      const type = grow(at(i), at(j), rnd);
      if (type) this.nodes.push({ type, i, j });
    }
    if (!this.land.real) return;
    relief(this.land, this); clearings(this);
    for (let k = 0; k < N * N; k++) if (this.steep[k] && !this.out[k]) this.block[k]++; // stays when the tree on it is felled
  }

  generate(seed) {
    if (this.land.lay) { this.land.lay(this, seed); return; } // an open match in a real region: js/regions.js
    if (this.move) { layWide(this, seed, () => new GameMap(this.area, seed, this.land, this.battle, true)); return; }
    if (this.land.grow) { this.layOut(seed); return; }
    const N = this.size, rnd = mulberry32(seed);
    const used = new Uint8Array(N * N);
    const A = this.area, open = !this.battle, wide = N / 72;
    const fords = this.land.fords || (!open ? [-40, 0, 40] : A > 110 ? [-66, -33, 0, 33, 66] : A > 80 ? [-42, -14, 14, 42] : [-30, 0, 30]);
    // the middle of the river: in an open match it runs slantwise across the land, between the two kingdoms
    const bed = (w) => 2.2 * Math.sin(w * 0.13) + 1.2 * Math.sin(w * 0.31 + 1) + (open ? w * 0.34 + 3.5 * Math.sin(w * 0.055) : 0);
    this.fords = fords.map((f) => ({ f, x: (N + bed(f) + f) / 2, y: (N + bed(f) - f) / 2 })); // the middle of each
    // Terrain: a river across the middle with three fords.
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const k = this.idx(i, j), d = i + j - (N - 1), w = i - j;
      const off = Math.abs(d - bed(w));
      this.variant[k] = Math.floor(rnd() * 256);
      if (this.land.dry && off <= 3.2) { // the bed of a stream that has no water in this season
        this.terrain[k] = T_DIRT;
      } else if (off <= 2.1) {
        const nearFord = fords.some((f) => Math.abs(w - f) <= 3);
        this.terrain[k] = nearFord ? T_FORD : T_WATER;
        used[k] = 1;
      } else if (off <= 3.2) {
        this.terrain[k] = T_DIRT; used[k] = 1;
      } else {
        this.terrain[k] = T_GRASS;
      }
    }
    const { W, H } = this, u = (0.58 * H - 0.46 * W) / 2, v = (0.58 * H + 0.46 * W) / 2; // you at the lower left, the other kingdom at the upper right
    const base = open ? { x: Math.round(N / 2 + u), y: Math.round(N / 2 + v) } : { x: A - 15 + this.off, y: A - 15 + this.off };
    this.starts = [base, { x: N - 1 - base.x, y: N - 1 - base.y }];
    const mirror = (i, j) => [N - 1 - i, N - 1 - j];
    const free = (i, j) => this.inside(i, j) && Math.abs(i - j) < this.W - 1 && Math.abs(i + j + 1 - N) < this.H - 1 && !used[this.idx(i, j)];
    const nearBase = (i, j, r) => Math.hypot(i - base.x, j - base.y) < r;
    const nearFord = (i, j) => fords.some((f) => Math.abs(i - j - f) <= 5) && Math.abs(i + j - (N - 1) - bed(i - j)) < 12;
    const put = (type, i, j) => {
      if (!free(i, j)) return false;
      const [mi, mj] = mirror(i, j);
      if (!free(mi, mj)) return false;
      used[this.idx(i, j)] = 1; used[this.idx(mi, mj)] = 1;
      this.nodes.push({ type, i, j }, { type, i: mi, j: mj });
      return true;
    };
    const blob = (type, ci, cj, count) => {
      let placed = 0, tries = 0, pts = [[ci, cj]];
      while (placed < count && tries++ < count * 30) {
        const [pi, pj] = pts[Math.floor(rnd() * pts.length)];
        const ni = pi + Math.floor(rnd() * 3) - 1, nj = pj + Math.floor(rnd() * 3) - 1;
        if (type === 'tree' && nearBase(ni, nj, 6.5)) continue;
        if (nearFord(ni, nj)) continue;
        if (put(type, ni, nj)) { placed++; pts.push([ni, nj]); }
      }
    };
    // Dirt patch under each base.
    for (let j = -5; j <= 5; j++) for (let i = -5; i <= 5; i++) {
      if (Math.hypot(i, j) < 5.2 - rnd()) for (const s of this.starts) {
        if (this.inside(s.x + i, s.y + j)) this.terrain[this.idx(s.x + i, s.y + j)] = T_DIRT;
      }
    }
    // Keep the base area clear for the Royal Hall.
    for (let j = -3; j <= 3; j++) for (let i = -3; i <= 3; i++) {
      used[this.idx(base.x + i, base.y + j)] = 1;
      const [mi, mj] = mirror(base.x + i, base.y + j);
      used[this.idx(mi, mj)] = 1;
    }
    // Guaranteed starting resources around the base.
    const ring = (r, a) => [Math.round(base.x + Math.cos(a) * r), Math.round(base.y + Math.sin(a) * r)];
    // turned so that fruit, stone and iron never stand straight behind the tall hall, where they would be hidden
    const a0 = 5.12 + (rnd() - 0.5) * 1.2;
    blob('berry', ...ring(6.5, a0), 6);
    blob('berry', ...ring(10, a0 + 2.6), 5);
    blob('stone', ...ring(9, a0 + 1.3), 4);
    blob('iron', ...ring(10, a0 + 3.9), 4);
    blob('tree', ...ring(9.5, a0 + 5.1), 28);
    blob('tree', ...ring(10.5, a0 + 2.0), 22);
    // The wider map: forests, extra mines and groves on this side, mirrored to the other.
    for (let n = 0; n < Math.round(26 * wide * wide); n++) {
      const i = Math.floor(rnd() * N), j = Math.floor(rnd() * N);
      if (i + j - bed(i - j) < N + 3 || nearBase(i, j, 11)) continue;
      blob('tree', i, j, 14 + Math.floor(rnd() * 26));
    }
    for (let n = 0; n < Math.round(7 * wide * wide); n++) {
      const i = Math.floor(rnd() * N), j = Math.floor(rnd() * N);
      if (i + j - bed(i - j) < N + 4 || nearBase(i, j, 13)) continue;
      blob(['stone', 'iron', 'berry'][n % 3], i, j, 4 + Math.floor(rnd() * 2));
    }
    // Sprinkle dirt for variety.
    for (let n = 0; n < Math.round(60 * wide * wide); n++) {
      const i = Math.floor(rnd() * N), j = Math.floor(rnd() * N), r = 1 + rnd() * 2.5;
      for (let y = -3; y <= 3; y++) for (let x = -3; x <= 3; x++) {
        if (Math.hypot(x, y) < r && this.inside(i + x, j + y) && this.terrain[this.idx(i + x, j + y)] === T_GRASS) {
          this.terrain[this.idx(i + x, j + y)] = T_DIRT;
        }
      }
    }
  }

  // Stepped tanks that a battle has set out (land.sights): stone all round, where the old maps show a pool. The pool goes, and people walk round the tank.
  tanks() {
    this.tank = new Set(); const N = this.size, dry = (x, y, r) => { for (let j = Math.floor(y - r); j <= y + r; j++) for (let i = Math.floor(x - r); i <= x + r; i++) if (this.inside(i, j) && this.terrain[j * N + i] >= T_WATER) this.terrain[j * N + i] = T_DIRT;
      if (this.wash) for (let j = Math.floor(y - r) - 2; j <= y + r + 2; j++) for (let i = Math.floor(x - r) - 2; i <= x + r + 2; i++) if (this.inside(i, j) && ![-1, 0, 1].some((b) => [-1, 0, 1].some((a) => this.terrain[(j + b) * N + i + a] >= T_WATER))) this.wash[j * N + i] = 0; }; this.deep = null; // and the painted edge of the pool with it, else a dark rim shows behind the stones
    for (const [name, x, y] of this.land.sights || []) { const m = /^kund([xy]?)_/.exec(name); if (!m) continue; const a = x + this.off, b = y + this.off, w = m[1] === 'x' ? 4 : m[1] ? 2 : 3, h = m[1] === 'y' ? 4 : m[1] ? 2 : 3; dry(a, b, 3.4); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const p = Math.floor(a - w / 2 + 0.01) + i, q = Math.floor(b - h / 2 + 0.01) + j; this.setBlock(p, q, 1, 0, true); this.tank.add(this.idx(p, q)); } }
  }
  setBlock(tx, ty, size, id, on) {
    this.shifted();
    for (let j = ty; j < ty + size; j++) for (let i = tx; i < tx + size; i++) {
      if (!this.inside(i, j)) continue;
      const k = this.idx(i, j); if (this.terrain[k] === T_WATER) this.deep = null; // the water for boats is measured anew only when something changed in it
      if (on) { this.block[k]++; this.occ[k] = id; }
      else { if (this.block[k] > 0) this.block[k]--; if (this.occ[k] === id) this.occ[k] = 0; }
    }
  }
  setOcc(tx, ty, size, id, on) {
    for (let j = ty; j < ty + size; j++) for (let i = tx; i < tx + size; i++) {
      if (!this.inside(i, j)) continue;
      const k = this.idx(i, j);
      if (on) this.occ[k] = id; else if (this.occ[k] === id) this.occ[k] = 0;
    }
  }

  areaFree(tx, ty, size) {
    for (let j = ty; j < ty + size; j++) for (let i = tx; i < tx + size; i++) {
      if (!this.inside(i, j)) return false;
      const k = this.idx(i, j);
      if (this.terrain[k] === T_WATER || this.terrain[k] === T_FORD || (this.deck !== null && this.deck[k] > 0) || this.block[k] || this.occ[k]) return false;
    }
    return true;
  }

  // Nearest passable tile to (i, j), searching outward in rings.
  // field: whoever is put on the field of a battle, or at its very edge, stands on the field and not on the country round it (js/bigland.js).
  onField(i, j) { return !this.core || (i >= 0 && j >= 0 && i < this.size && j < this.size && !!this.core[j * this.size + i]); }
  nearestPassable(i, j, maxR = 12, who = -1, field = false) {
    const own = field && this.core && [0, -2, 2].some((a) => [0, -2, 2].some((b) => this.onField(i + a, j + b)));
    if (this.passable(i, j, who) && (!own || this.onField(i, j))) return [i, j];
    for (let r = 1; r <= maxR; r++) {
      let best = null, bd = 1e9;
      for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) {
        if (Math.max(Math.abs(x), Math.abs(y)) !== r) continue;
        if (this.passable(i + x, j + y, who >= 100 ? who : -1) && (!own || this.onField(i + x, j + y))) {
          const d = x * x + y * y;
          if (d < bd) { bd = d; best = [i + x, j + y]; }
        }
      }
      if (best) return best;
    }
    return null;
  }

  lineClear(x0, y0, x1, y1, who) {
    const dx = x1 - x0, dy = y1 - y0, len = Math.hypot(dx, dy);
    const steps = Math.ceil(len / 0.2), great = who >= 50 && who < 100; let was = -1;
    for (let s = 1; s < steps; s++) {
      const t = s / steps, x = x0 + dx * t, y = y0 + dy * t;
      if (great) { const k = Math.floor(y) * this.size + Math.floor(x); if (k !== was) { was = k; this.work += 1; if (this.room(Math.floor(x), Math.floor(y), who) < 2) return false; } continue; } // its body needs the tiles on both sides
      // check a small cross so paths do not shave building corners
      if (!this.passableAt(x, y, who) || !this.passableAt(x + 0.22, y, who) || !this.passableAt(x - 0.22, y, who) ||
          !this.passableAt(x, y + 0.22, who) || !this.passableAt(x, y - 0.22, who)) { this.work += s / 6; return false; }
    }
    this.work += steps / 6; return true; // work: what the search for ways has cost in this step, counted in searched tiles (BUSY in js/game.js)
  }

  // A* from world point (sx, sy). Goal is either a world point {x, y} or a rectangle
  // {tx, ty, size} (stop on any passable tile touching it). Returns a list of waypoints; this.reached tells whether they lead all the way.
  // breach: may go through the other side's buildings, each of which costs as many steps as breach(id) says; returns the id of the first one in the way instead, or 0.
  // On a large land (js/bigland.js) whoever starts and ends on the field of the battle keeps to the field, as if it were alone: nobody goes round a pass that the edge of the old
  // land closed. Only the player's people, when there is no way for them on the field, look for one round it.
  findPath(sx, sy, goal, who = -1, breach = null) {
    const own = (x, y) => this.core[Math.max(0, Math.min(this.size - 1, Math.floor(y))) * this.size + Math.max(0, Math.min(this.size - 1, Math.floor(x)))], w = goal.size === undefined ? 0 : (goal.w || goal.size) / 2, h = goal.size === undefined ? 0 : (goal.h || goal.size) / 2;
    if (!this.core || !own(sx, sy) || !own(w ? goal.tx + w : goal.x, h ? goal.ty + h : goal.y)) return this.seek(sx, sy, goal, who, breach, false);
    const way = this.seek(sx, sy, goal, who, breach, true); if (this.reached || breach || (who >= 0 && who % 50)) return way;
    const round = this.seek(sx, sy, goal, who, breach, false); return this.reached ? round : way;
  }
  seek(sx, sy, goal, who, breach, tight) {
    const great = who >= 50 && who < 100, me = great ? who - 50 : who;
    const N = this.size, core = tight ? this.core : null, foe = (k) => breach && this.side[k] > 0 && (this.side[k] & 7) !== me + 1 && !(this.pals && me >= 0 && this.pals[me][(this.side[k] & 7) - 1]);
    let si = Math.floor(sx), sj = Math.floor(sy);
    this.reached = false;
    if (!this.passable(si, sj, who)) {
      const p = this.nearestPassable(si, sj, 4, who);
      if (!p) return [];
      [si, sj] = p;
    }
    let rx0, ry0, rx1, ry1, exact = null;
    if (goal.size !== undefined) {
      rx0 = goal.tx - 1; ry0 = goal.ty - 1; rx1 = goal.tx + (goal.w || goal.size); ry1 = goal.ty + (goal.h || goal.size);
      if (goal.walkable) { rx0 = rx1 = Math.floor(goal.tx + goal.size / 2); ry0 = ry1 = Math.floor(goal.ty + goal.size / 2); }
    } else {
      let gi = Math.floor(goal.x), gj = Math.floor(goal.y);
      exact = { x: goal.x, y: goal.y };
      if (!this.passable(gi, gj, who)) {
        const p = this.nearestPassable(gi, gj, 12, who);
        if (!p) { // deep in a wood, in rock or in a lake. The player's people go as near to it as they can, and do not stand there as if nobody had heard the order
          const q = me === 0 && !breach && this.nearestPassable(gi, gj, 80, who); if (!q) return [];
          const way = this.seek(sx, sy, { x: q[0] + 0.5, y: q[1] + 0.5 }, who, null, tight); this.reached = false; return way;
        }
        [gi, gj] = p; exact = { x: gi + 0.5, y: gj + 0.5 };
      }
      rx0 = rx1 = gi; ry0 = ry1 = gj;
    }
    const h = (i, j) => {
      const dx = i < rx0 ? rx0 - i : i > rx1 ? i - rx1 : 0;
      const dy = j < ry0 ? ry0 - j : j > ry1 ? j - ry1 : 0;
      return Math.max(dx, dy) + 0.414 * Math.min(dx, dy);
    };
    if (exact && !breach && this.lineClear(sx, sy, exact.x, exact.y, who)) { this.reached = true; return [exact]; } // straight on: nothing to search
    const band = this.steep && !breach && exact ? this.join(sx, sy, exact, who, tight) : null;
    if (band) return this.pull(sx, sy, band, who);
    // Is there a way at all? The areas of the land know it at once, for the whole troop. If not, he goes to the place nearest to the goal that can be reached.
    const area = this.areas(me, tight, breach ? foe : null), home = area[sj * N + si]; let there = false;
    for (let j = Math.max(0, ry0); j <= ry1 && j < N && !there; j++) for (let i = Math.max(0, rx0); i <= rx1 && i < N; i++) if (area[j * N + i] === home) { there = true; break; }
    if (!there && home) {
      if (breach) return 0;
      const end = this.nearestIn(area, home, rx0, ry0, rx1, ry1, si, sj); if (!end) return [];
      const way = this.seek(sx, sy, { x: end[0] + 0.5, y: end[1] + 0.5 }, who, null, tight); this.reached = false; return way;
    }
    const part = breach && exact ? this.areas(me, tight, null)[ry0 * N + rx0] : 0; // on which side of the walls the goal lies
    if (breach) for (const q of this.holes || []) if (q.who === who && q.tight === tight && q.home === home && (exact && q.exact ? Math.hypot(q.x - rx0, q.y - ry0) < 6 && q.part === part : q.x === rx0 && q.y === ry0 && q.x1 === rx1 && q.y1 === ry1) && Math.abs(this.now - q.t) < 3 && Math.hypot(q.sx - sx, q.sy - sy) < 6) { this.reached = q.reached; return q.first; } // a comrade beside him has just looked for the weakest place
    const run = ++this._run, g = this._g, parent = this._parent, stamp = this._stamp, closed = this._closed;
    const cost = great ? (this._cost ??= new Float32Array(N * N)) : null, seen = great ? (this._costOf ??= new Uint32Array(N * N)) : null; // great: a tile beside a wall costs a little more, a narrow one as much as a long way round
    const squeeze = (i, j, k) => { if (seen[k] !== run) { seen[k] = run; cost[k] = [NARROW, 1.5, 0][this.room(i, j, me)]; this.work += 1; } return cost[k]; };
    const most = great ? 16000 : this.steep ? Math.max(7000, 1.6 * (tight ? this.old.W * this.old.H : this.W * this.H)) : 7000; // round real hills the way can be long
    const known = this._known ??= new Int32Array(N * N), open = (i, j) => { // each tile is asked about by all its neighbours, but looked at only once
      if (i < 0 || j < 0 || i >= N || j >= N) return false; const k = j * N + i, was = known[k]; if (was === run) return true; if (was === -run) return false;
      const yes = (!core || !!core[k]) && (this.passable(i, j, who) || (!!breach && this.inside(i, j) && !!foe(k))); known[k] = yes ? run : -run; return yes;
    };
    let heap = this._heap ??= new Int32Array(4096), hf = this._hf ??= new Float64Array(4096), len = 0;
    const push = (k, f) => {
      if (len === heap.length) { const a = new Int32Array(len * 2), b = new Float64Array(len * 2); a.set(heap); b.set(hf); heap = this._heap = a; hf = this._hf = b; }
      let n = len++;
      while (n > 0) { const p = (n - 1) >> 1; if (hf[p] <= f) break; heap[n] = heap[p]; hf[n] = hf[p]; n = p; }
      heap[n] = k; hf[n] = f;
    };
    const pop = () => {
      const top = heap[0], lk = heap[--len], lf = hf[len];
      if (len > 0) {
        let n = 0;
        for (;;) { let c = 2 * n + 1; if (c >= len) break; if (c + 1 < len && hf[c + 1] < hf[c]) c++; if (hf[c] >= lf) break; heap[n] = heap[c]; hf[n] = hf[c]; n = c; }
        heap[n] = lk; hf[n] = lf;
      }
      return top;
    };
    const step = (nk, k, i, j, by) => { // onto a neighbour
      if (closed[nk] === run) return;
      const ng = g[k] + by + (breach && !this.passable(i, j, who) ? breach(this.occ[nk]) : 0) + (great ? squeeze(i, j, nk) : 0);
      if (stamp[nk] !== run || ng < g[nk]) { g[nk] = ng; parent[nk] = k; stamp[nk] = run; push(nk, ng + h(i, j)); }
    };
    const sk = sj * N + si;
    g[sk] = 0; parent[sk] = -1; stamp[sk] = run;
    push(sk, h(si, sj));
    let bestK = sk, bestH = h(si, sj), found = -1, expanded = 0;
    while (len) {
      const k = pop();
      if (closed[k] === run) continue;
      closed[k] = run;
      const i = k % N, j = (k - i) / N, hk = h(i, j);
      if (hk === 0) { found = k; break; }
      if (hk < bestH) { bestH = hk; bestK = k; }
      if (++expanded > most) break;
      const west = open(i - 1, j), east = open(i + 1, j), north = open(i, j - 1), south = open(i, j + 1);
      if (north) { if (west && open(i - 1, j - 1)) step(k - N - 1, k, i - 1, j - 1, 1.414); step(k - N, k, i, j - 1, 1); if (east && open(i + 1, j - 1)) step(k - N + 1, k, i + 1, j - 1, 1.414); }
      if (west) step(k - 1, k, i - 1, j, 1); if (east) step(k + 1, k, i + 1, j, 1);
      if (south) { if (west && open(i - 1, j + 1)) step(k + N - 1, k, i - 1, j + 1, 1.414); step(k + N, k, i, j + 1, 1); if (east && open(i + 1, j + 1)) step(k + N + 1, k, i + 1, j + 1, 1.414); }
    }
    this.work += expanded; this.reached = found >= 0;
    if (breach) {
      let first = 0;
      if (found >= 0) for (let k = found; k !== -1; k = parent[k]) if (!this.passable(k % N, Math.floor(k / N), who)) first = this.occ[k];
      (this.holes ??= []).unshift({ who, tight, sx, sy, home, part, exact: !!exact, x: rx0, y: ry0, x1: rx1, y1: ry1, first, reached: this.reached, t: this.now }); this.holes.length = Math.min(12, this.holes.length);
      return first;
    }
    if (great && found < 0) return this.seek(sx, sy, goal, me, null, tight); // no broad way within reach: the way everybody takes
    const end = found >= 0 ? found : bestK;
    const pts = [];
    for (let k = end; k !== -1; k = parent[k]) pts.push({ x: (k % N) + 0.5, y: Math.floor(k / N) + 0.5 });
    pts.reverse();
    if (found >= 0 && exact) pts[pts.length - 1] = exact;
    if (this.steep && exact && pts.length > 12) { (this.trails ??= []).unshift({ who, tight, pts, x: exact.x, y: exact.y, all: found >= 0 }); this.trails.length = Math.min(6, this.trails.length); }
    return this.pull(sx, sy, pts, who);
  }
  // The connected areas of the land for one side (who): every tile that can be walked on has the number of its area, from 1 on; from one tile to another there is a way only if the numbers are the same.
  // Laid out when first asked for, and anew when something was set up or fell (setBlock counts it in `changed`), at most three times a second.
  // foe: buildings of the other side count as open ground (for whoever breaks through).
  areas(who, tight, foe) {
    const N = this.size, key = `${who}${tight ? 't' : ''}${foe ? 'b' : ''}`, now = this.now, at = this.changed || 0; let a = (this.zones ??= new Map()).get(key);
    if (a && now >= a.t && now - a.t < 20 && (a.at === at || (now > a.t && now - a.t < 0.3))) return a.tiles;
    if (!a) this.zones.set(key, a = { tiles: new Uint16Array(N * N) });
    a.t = now; a.at = at; this.work += N * N / 30; const L = a.tiles, core = tight ? this.core : null, row = this._row ??= new Int32Array(N * N), { terrain, block, side, deck } = this, deep = who >= 100 ? this.afloat : null, least = who >= 200 ? 2 : 1, simple = !deep && !this.pals, out = this.out; let n = 0;
    for (let k = 0; k < N * N; k++) { // 65535: open ground without a number yet
      const yes = simple ? ((terrain[k] !== T_WATER || (deck !== null && deck[k] > 0)) && (block[k] === 0 || side[k] === who + 9)) || (!!foe && side[k] > 0 && !out[k] && (side[k] & 7) !== who + 1) : deep ? deep[k] >= least : this.passable(k % N, (k / N) | 0, who) || (!!foe && !this.out[k] && !!foe(k)); L[k] = yes && (!core || core[k]) ? 65535 : 0;
    }
    for (let s = 0; s < N * N; s++) {
      if (L[s] !== 65535) continue; if (n < 65534) n++; let q = 0, end = 1; row[0] = s; L[s] = n;
      while (q < end) { const k = row[q++], i = k % N; if (i > 0 && L[k - 1] === 65535) { L[k - 1] = n; row[end++] = k - 1; } if (i < N - 1 && L[k + 1] === 65535) { L[k + 1] = n; row[end++] = k + 1; } if (k >= N && L[k - N] === 65535) { L[k - N] = n; row[end++] = k - N; } if (k + N < N * N && L[k + N] === 65535) { L[k + N] = n; row[end++] = k + N; } }
    }
    return L;
  }
  // The tile of that area nearest to a rectangle, and among equals the one nearest to (si, sj). The same for everybody who asks within a few seconds from the same area.
  nearestIn(area, home, x0, y0, x1, y1, si, sj) {
    const N = this.size; let best = null, low = 1e9, near = 1e9;
    const look = (i, j) => { if (i < 0 || j < 0 || i >= N || j >= N || area[j * N + i] !== home) return; const dx = i < x0 ? x0 - i : i > x1 ? i - x1 : 0, dy = j < y0 ? y0 - j : j > y1 ? j - y1 : 0, d = Math.max(dx, dy) + 0.414 * Math.min(dx, dy); if (d > low) return; const e = Math.hypot(i - si, j - sj); if (d < low || e < near) { low = d; near = e; best = [i, j]; } };
    for (let r = 1; r < N && r <= low; r++) { for (let i = x0 - r; i <= x1 + r; i++) { look(i, y0 - r); look(i, y1 + r); } for (let j = y0 - r + 1; j < y1 + r; j++) { look(x0 - r, j); look(x1 + r, j); } }
    return best;
  }
  // In hill country a troop goes round by the same pass: whoever starts and ends close to somebody who has just found his way follows him, instead of searching the hills again.
  // Gives the way as a list of tiles, or null. (The six last ways are remembered until something is built or falls.)
  join(sx, sy, goal, who, tight = false) {
    for (const r of this.trails || []) {
      const { pts } = r, last = pts.length - 1;
      if (r.who !== who || r.tight !== tight || Math.hypot(pts[0].x - sx, pts[0].y - sy) > 12 || Math.hypot(r.x - goal.x, r.y - goal.y) > 12) continue; // as broad as eighty men in rows
      let a = Math.min(12, last >> 1), b = Math.max(last - 12, (last >> 1) + 1);
      while (a >= 0 && !this.lineClear(sx, sy, pts[a].x, pts[a].y, who)) a--;
      if (r.all) while (b <= last && !this.lineClear(pts[b].x, pts[b].y, goal.x, goal.y, who)) b++; else b = this.lineClear(r.x, r.y, goal.x, goal.y, who) ? last : last + 1; // where he could not get through, neighbours cannot either
      if (a < 0 || b > last || pts.some((p, k) => k >= a && k <= b && !this.passableAt(p.x, p.y, who))) continue;
      this.reached = r.all;
      return r.all ? [...pts.slice(a, b + 1), goal] : pts.slice(a);
    }
    return null;
  }
  // String-pull: drop waypoints that can be skipped in a straight line.
  pull(sx, sy, pts, who) {
    const out = [];
    let ax = sx, ay = sy, n = 0;
    while (n < pts.length) {
      let far = n;
      for (let m = Math.min(pts.length - 1, n + 14); m > n; m--) {
        if (this.lineClear(ax, ay, pts[m].x, pts[m].y, who)) { far = m; break; }
      }
      if (!n && !far && pts.length > 1 && who >= 50 && who < 100 && this.lineClear(ax, ay, pts[1].x, pts[1].y, who - 50)) far = 1; // in a gate a great machine does not first go back to the middle of the tile on which it is
      out.push(pts[far]); ax = pts[far].x; ay = pts[far].y; n = far + 1;
    }
    return out;
  }
}
