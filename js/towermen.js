// The archers in the open top of the archer towers: how they stand, draw and let go, and from where the arrows of a building leave.
// Pictures: tools/blender/tower_men.py. The men are drawn over the tower, each without what the tower hides of him.
// Nothing here changes the game: when they draw is read from the tower's own cooldown.
import { TILE_W, TILE_H, PLAYERS, volleyOf, reachOf } from './data.js';
import { freshJson, freshImage, later, owe } from './fresh.js';
import { muzzle } from './fortworks.js';

const BASE = 'assets/sprites/', HW = TILE_W / 2, HH = TILE_H / 2, UP = 39.2;
export const LAG = 0.16; // seconds between two arrows of one volley, as in js/game.js
const TURN = Math.PI / 4;
// The watchman of a watchtower (type lookout), for the four ages: height of the floor, height of the screen round it, half its width, in tiles (STAND in tools/blender/lookout.py).
const WATCH = { 1: [2.30, 0.40, 0.40], 2: [2.30, 0.36, 0.42], 3: [2.40, 0.38, 0.42], 4: [2.46, 0.38, 0.42] };
const ROUND = [0, 1, 2, 1, 0, -1, -2, -1, 0, 0, 3, 4, 3, 0]; // how he turns his head and body while he looks about, in eighths of a circle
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
    this.sprites = sprites; this.m = null; this.state = new WeakMap(); this.made = new Map();
    if (typeof Image === 'undefined') return;
    owe(Promise.all([later(4, (more) => freshJson(BASE + 'towermen.json', more)), later(4, (more) => freshImage(BASE + 'towerfront.png', more)), later(4, (more) => sprites.open('towermen.png', true, more))])
      .then(([m, front]) => { this.front = front; this.m = m; }).catch(() => { /* the towers shoot on without them */ }));
  }
  ageOf(e) { return Math.min(4, this.sprites.ages[e.owner] || 1); }
  // Where they stand in this building; what they look like is the same everywhere.
  plan(type, age) {
    const m = this.m && this.m.ages[age]; if (!m || type !== 'fort') return m; if (!this.fort) { // the first fort of the match (docs/buildings/fort.md): the same men, one on each of its three near towers and one on the keep
      this.fort = {}; Promise.all([freshJson(BASE + 'fortmen.json'), freshImage(BASE + 'fortfront.png')]).then(([q, front]) => { this.fort = q; this.fortFront = front; }).catch(() => { this.fort = null; });
    }
    const f = this.fort.ages && this.fort.ages[age]; if (!f) return null;
    return f.whole || (f.whole = { ...m, ...f, sheet: this.fortFront, key: 'f' });
  }
  harm(e) { const part = e.hp / e.maxHp; return part < 0.33 ? 2 : part < 0.66 ? 1 : 0; }

  // Whom each man looks at. Looked up a few times a second; a man keeps his last direction when nobody is left.
  watch(game, e, n, m) {
    let s = this.state.get(e);
    if (!s) this.state.set(e, (s = { next: 0, near: false, dir: [] }));
    if (game.time >= s.next || game.time < s.next - 1 || s.dir.length < n) { // at once when a new age brings more men
      s.next = game.time + 0.2;
      const foes = game.foesOf(e, reachOf(e.type, game.players[e.owner].age) + e.size / 2 + 1.5, n); s.near = foes.length > 0;
      for (let k = 0; k < n; k++) {
        const t = foes[k];
        if (t) s.dir[k] = (Math.round(Math.atan2(t.y - e.y, t.x - e.x) / TURN) + 8) % 8;
        else if (s.dir[k] === undefined) { const [X, Y] = m.stand[k]; s.dir[k] = (Math.round(Math.atan2(-Y, X) / TURN) + 8) % 8; } // at rest: outwards from where he stands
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
    const age = this.ageOf(e), m = this.plan(e.type, age), gone = e.type === 'tower' ? GONE[age] : undefined;
    if (!m || !f || !game) return;
    const all = volleyOf(e.type, game.players[e.owner].age), down = e.quit === undefined ? 0 : Math.floor((game.time - e.quit) / 0.7), n = Math.min(m.stand.length, Math.max(all - down, game.bows(e))); if (n < 1) return; // one after the other they come down from a tower that burns badly
    const s = this.watch(game, e, n, m), bad = f.file ? 0 : this.harm(e);
    for (const k of m.order) {
      if (k >= n || (bad === 2 && gone === k)) continue;
      R.blit(ctx, this.man(e.owner, age, bad, k, s.dir[k] * m.count + this.pose(game, e, k, s.near), m), e.sx, e.sy);
    }
  }
  // The man on a watchtower: one of the archers, who stands in the middle of the stand and looks round. The screen in front hides his legs. He never draws his bow.
  // He has come down when the tower is badly broken, and he looks where enemies were last seen (e.saw, e.sawAt in js/game.js) while they are in sight.
  lookout(R, ctx, game, e, f) {
    const age = Math.min(4, +e.style || this.ageOf(e)), m = this.m && this.m.ages[age], W = WATCH[age];
    if (!m || !f || !game || !W || (!f.file && this.harm(e) === 2)) return;
    const [F, P, D] = W, alert = e.saw !== undefined && game.time - e.saw < 1.5 && e.sawAt, home = (e.id * 3 + (e.owner ? 1 : 5)) % 8;
    const dir = alert ? (Math.round(Math.atan2(e.sawAt[1] - e.y, e.sawAt[0] - e.x) / TURN) + 8) % 8 : (home + ROUND[Math.floor(game.time / 2.4 + e.id * 0.61) % ROUND.length] + 8) % 8;
    const man = this.watchman(e.owner, age, dir * m.count + (alert ? 0 : Math.floor(game.time / 1.3 + e.id * 0.37) % 2), F); if (!man) return;
    const y = e.sy + 2 * D * HH - (F + P) * UP; // the near corner of the screen's top edge; the edges rise from it to both sides
    ctx.save(); ctx.beginPath(); ctx.moveTo(e.sx - 64, e.sy - 400); ctx.lineTo(e.sx + 64, e.sy - 400); ctx.lineTo(e.sx + 64, y - 32); ctx.lineTo(e.sx, y); ctx.lineTo(e.sx - 64, y - 32); ctx.closePath(); ctx.clip();
    R.blit(ctx, man, e.sx, e.sy); ctx.restore();
  }
  watchman(owner, age, n, F) {
    const key = 'w' + owner + '|' + PLAYERS[owner].cloth + '|' + age + '|' + n; let f = this.made.get(key); if (f) return f;
    const [sx, sy, w, h, ax, ay] = this.m.ages[age].frames[n], from = this.sprites.tintFrame('towermen.png', owner, sx, sy, w, h, 2, true); if (!from) return null;
    f = { img: from, sx: 0, sy: 0, sw: w + 2, sh: h + 2, ax: ax + 1, ay: ay + 1 + Math.round(F * UP * 2), pixel: 2 };
    if (this.made.size > 240) this.made.clear();
    this.made.set(key, f); return f;
  }
  // One picture of man k, without what the tower hides of him. Made once for each pose and place.
  man(owner, age, bad, k, n, m) {
    const key = (m.key || '') + owner + '|' + PLAYERS[owner].cloth + '|' + age + '|' + bad + '|' + k + '|' + n; let f = this.made.get(key); if (f) return f;
    const [x, y] = m.spot[k], [sx, sy, w, h, ax, ay] = m.frames[n], [fx, fy, fw, fh, ox, oy] = m.front[bad][k];
    const from = this.sprites.tintFrame('towermen.png', owner, sx, sy, w, h, 2, true); if (!from) return null; // the sheet is still on its way
    const c = document.createElement('canvas'), q = c.getContext('2d'); c.width = w + 2; c.height = h + 2; f = { img: c, sx: 0, sy: 0, sw: w + 2, sh: h + 2, ax: ax + 1 - x, ay: ay + 1 - y, pixel: 2 };
    q.drawImage(from, 0, 0);
    if (fw) { q.globalCompositeOperation = 'destination-out'; q.drawImage(m.sheet || this.front, fx, fy, fw, fh, f.ax + ox, f.ay + oy, fw, fh); }
    if (this.made.size > 240) this.made.clear();
    this.made.set(key, f); return f;
  }

  // Where an arrow of this building starts, [x, y, z] in tiles: at the bow of the man who shot it, or at a window of the hall. Null: no better place known.
  start(game, e, p) {
    if (e.def.turns) return muzzle(e);
    const age = this.ageOf(e), k = p.man || 0;
    if (e.type === 'tower' || e.type === 'fort') {
      const m = this.plan(e.type, age); if (!m) return null;
      const i = e.type === 'tower' && GONE[age] === k && this.harm(e) === 2 ? 0 : k % m.stand.length, d = (Math.round(Math.atan2(p.ty - e.y, p.tx - e.x) / TURN) + 8) % 8, [X, Y, Z] = m.stand[i], [a, b, c] = m.nock[d], s = this.state.get(e);
      if (s) s.dir[i] = d;
      return [e.x + X + a, e.y - Y - b, Z + c]; // the model's y axis runs against the map's
    }
    if (e.type !== 'town') return null;
    const dx = p.tx - e.x, dy = p.ty - e.y, u = (dx - dy) * HW, v = (dx + dy) * HH, l = Math.hypot(u, v) || 1;
    const best = HALL[age].map(([x, y]) => ({ x, y, w: x * u / l + (y + 105) * 1.6 * v / l })).sort((a, b) => b.w - a.w), q = best[k % 3], s = 1; // s: how far in front of the hall's middle, x + y in tiles
    return [e.x + (s + q.x / HW) / 2, e.y + (s - q.x / HW) / 2 - (e.plan ? 1 : 0), (s * HH - q.y) / UP]; // with a court the hall itself stands a tile behind the middle of the plot
  }
}
