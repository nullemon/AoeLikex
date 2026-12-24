// The archers in the open top of the watchtowers: how they stand, draw and let go, and from where the arrows of a building leave.
// Pictures: tools/blender/tower_men.py. The men are drawn over the tower, and then once more what of the tower stands before them.
// Nothing here changes the game: when they draw is read from the tower's own cooldown.
import { TILE_W, TILE_H, volleyOf, reachOf } from './data.js';

const BASE = 'assets/sprites/', HW = TILE_W / 2, HH = TILE_H / 2, UP = 39.2;
export const LAG = 0.16; // seconds between two arrows of one volley, as in js/game.js
const TURN = Math.PI / 4;
const GONE = { 4: 1 }; // whose place falls away when the tower is broken
// Windows and terraces of the Royal Hall, in map pixels from its middle on the ground, for the four ages.
const HALL = {
  1: [[-59, -136], [-29, -121], [5, -105], [67, -112], [83, -115], [-75, -101], [100, -91]],
  2: [[-63, -108], [-40, -97], [-17, -128], [60, -117], [90, -107], [23, -87]],
  3: [[-62, -118], [-15, -108], [27, -71], [58, -81], [88, -111], [47, -148]],
  4: [[-61, -115], [27, -72], [87, -109], [4, -142], [64, -135], [51, -99]],
};

export class TowerMen {
  constructor(sprites) {
    this.sprites = sprites; this.m = null; this.state = new WeakMap(); this.fronts = new WeakMap();
    if (typeof Image === 'undefined') return;
    const load = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = BASE + src; });
    Promise.all([fetch(BASE + 'towermen.json').then((r) => r.json()), load('towermen.png'), load('towerfront.png')])
      .then(([m, men, front]) => { sprites.raw['towermen.png'] = men; this.front = front; this.m = m; }).catch(() => { /* the towers shoot on without them */ });
  }
  ageOf(e) { return Math.min(4, this.sprites.ages[e.owner] || 1); }
  harm(e) { const part = e.hp / e.maxHp; return part < 0.33 ? 2 : part < 0.66 ? 1 : 0; }

  // Whom each man looks at. Looked up a few times a second; a man keeps his last direction when nobody is left.
  watch(game, e, n) {
    let s = this.state.get(e);
    if (!s) this.state.set(e, (s = { next: 0, near: false, dir: [] }));
    if (game.time >= s.next || game.time < s.next - 1) {
      s.next = game.time + 0.2;
      const foes = game.foesOf(e, reachOf(e.type, game.players[e.owner].age) + e.size / 2 + 1.5, n); s.near = foes.length > 0;
      for (let k = 0; k < n; k++) {
        const t = foes[k];
        if (t) s.dir[k] = (Math.round(Math.atan2(t.y - e.y, t.x - e.x) / TURN) + 8) % 8;
        else if (s.dir[k] === undefined) { const [X, Y] = this.m.ages[this.ageOf(e)].stand[k]; s.dir[k] = (Math.round(Math.atan2(-Y, X) / TURN) + 8) % 8; } // at rest: outwards from where he stands
      }
    }
    return s;
  }
  // 0, 1: at rest; 2-4: arrow on the string, drawing, full draw; 5: let go; 6-8: the next arrow
  pose(game, e, k, near) {
    const since = e.def.cooldown - e.cooldown - k * LAG, left = e.cooldown + k * LAG;
    if (since < 0) return 4;
    if (since < 0.6 && e.cooldown > 0.45) return since < 0.1 ? 5 : since < 0.26 ? 6 : since < 0.43 ? 7 : 8;
    if (near) return left > 0.5 ? 2 : left > 0.32 ? 3 : 4;
    return Math.floor(game.time / 1.3 + e.id * 0.37 + k * 0.6) % 2;
  }
  // The men of a finished tower. f: the picture the tower was just drawn with.
  draw(R, ctx, game, e, f) {
    const age = this.ageOf(e), m = this.m && this.m.ages[age];
    if (!m || !f || !game) return;
    const n = Math.min(m.stand.length, volleyOf(e.type, game.players[e.owner].age)), s = this.watch(game, e, n), bad = f.file ? 0 : this.harm(e);
    for (const k of m.order) {
      if (k >= n || (bad === 2 && GONE[age] === k)) continue;
      const [x, y] = m.spot[k], c = m.frames[s.dir[k] * m.count + this.pose(game, e, k, s.near)];
      R.blit(ctx, { img: this.sprites.tintFrame('towermen.png', e.owner, c[0], c[1], c[2], c[3], 2, true), sx: 0, sy: 0, sw: c[2] + 2, sh: c[3] + 2, ax: c[4] + 1 - x, ay: c[5] + 1 - y, pixel: 2 }, e.sx, e.sy);
      R.blit(ctx, this.before(f, age, bad, k), e.sx, e.sy);
    }
  }
  // What of this picture of the tower stands before man k: cut out once and kept as long as the picture itself.
  before(f, age, bad, k) {
    let all = this.fronts.get(f.img); if (!all) this.fronts.set(f.img, (all = {}));
    const key = age + '|' + bad + '|' + k; if (all[key] !== undefined) return all[key];
    const [sx, sy, w, h, ox, oy] = this.m.ages[age].front[bad][k];
    if (!w) return (all[key] = null);
    const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = w; c.height = h;
    x.drawImage(f.img, f.sx + f.ax + ox, f.sy + f.ay + oy, w, h, 0, 0, w, h); x.globalCompositeOperation = 'destination-in'; x.drawImage(this.front, sx, sy, w, h, 0, 0, w, h);
    return (all[key] = { img: c, sx: 0, sy: 0, sw: w, sh: h, ax: -ox, ay: -oy, pixel: 2 });
  }

  // Where an arrow of this building starts, [x, y, z] in tiles: at the bow of the man who shot it, or at a window of the hall. Null: no better place known.
  start(game, e, p) {
    const age = this.ageOf(e), k = p.man || 0;
    if (e.type === 'tower') {
      const m = this.m && this.m.ages[age]; if (!m) return null;
      const i = GONE[age] === k && this.harm(e) === 2 ? 0 : k % m.stand.length, d = (Math.round(Math.atan2(p.ty - e.y, p.tx - e.x) / TURN) + 8) % 8, [X, Y, Z] = m.stand[i], [a, b, c] = m.nock[d], s = this.state.get(e);
      if (s) s.dir[i] = d;
      return [e.x + X + a, e.y - Y - b, Z + c]; // the model's y axis runs against the map's
    }
    if (e.type !== 'town') return null;
    const dx = p.tx - e.x, dy = p.ty - e.y, u = (dx - dy) * HW, v = (dx + dy) * HH, l = Math.hypot(u, v) || 1;
    const best = HALL[age].map(([x, y]) => ({ x, y, w: x * u / l + (y + 105) * 1.6 * v / l })).sort((a, b) => b.w - a.w), q = best[k % 3], s = 1; // s: how far in front of the hall's middle, x + y in tiles
    return [e.x + (s + q.x / HW) / 2, e.y + (s - q.x / HW) / 2, (s * HH - q.y) / UP];
  }
}
