// How a town of each age is laid out, after excavated plans and old texts (docs/places/towns.md). Used for the village one begins with and for all the computer builds.
// Everything is counted from the hall: a tiles forward, towards the road out of the town, and b tiles to the side.
//   Gram: houses close together at the edge of an open place, narrow lanes, fields on the other side of the hall, the potters at the end of the village.
//   Nagar: two streets that cross at the hall, straight rows of houses, the market on the main street, soldiers by the gate, a tank.
//   Kila: the same, with the soldiers' yards and towers drawn round it like an inner wall.   Shahi: a long bazaar street from the gate to the hall.
import { BUILDINGS } from './data.js';
import { mulberry32, T_WATER, T_FORD } from './map.js';

const FRONT = 11, SIDE = 7.5; // how far the streets go
export class Town {
  constructor(map, land, owner) {
    this.map = map; this.land = land; const s = map.starts[owner]; this.x = s.x; this.y = s.y; this.owner = owner; this.age = land.age;
    const w = land.way, q = w[owner ? Math.max(0, w.length - 13) : Math.min(w.length - 1, 12)], dx = q[0] - s.x, dy = q[1] - s.y; // where the road leaves
    this.f = Math.abs(dx) > Math.abs(dy) ? [Math.sign(dx), 0] : [0, Math.sign(dy)]; this.c = [-this.f[1], this.f[0]]; this.angle = Math.atan2(this.f[1], this.f[0]);
  }
  local(x, y) { x -= this.x; y -= this.y; return [x * this.f[0] + y * this.f[1], x * this.c[0] + y * this.c[1]]; }
  world(a, b) { return [this.x + a * this.f[0] + b * this.c[0], this.y + a * this.f[1] + b * this.c[1]]; }
  // Ground that is kept free of woods and rocks for the town and its first fields.
  holds(x, y) { const [a, b] = this.local(x, y); return (a > -3.5 && a < FRONT + 1 && Math.abs(b) < SIDE) || (a <= -3 && a > -9 && Math.abs(b) < 4); }
  // A highway comes in along the nearest street, not across the houses.
  enter(row) {
    const near = ([x, y]) => Math.hypot(x - this.x, y - this.y), turn = (r) => { // r begins at the hall
      let n = 0; while (n < r.length && near(r[n]) < 16) n++;
      if (n === 0 || n === r.length) return r;
      const p = r[n - 1], q = r[n]; let t = 0; while (t < 1 && near([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]) < 16) t += 0.05;
      const at = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t], [a, b] = this.local(...at), way = Math.abs(a) >= Math.abs(b) || a > 5 ? [Math.sign(a) * FRONT, 0] : [0, Math.sign(b) * 9];
      return [[this.x, this.y], this.world(...way), at, ...r.slice(n)];
    };
    return near(row[0]) < 4 ? turn(row) : near(row[row.length - 1]) < 4 ? turn(row.slice().reverse()).reverse() : row;
  }
  streets() {
    if (this.age === 1) return [[this.world(3, 0), this.world(6, 4), this.world(8, 6)]]; // a lane to the potters
    return [[this.world(0, -SIDE), this.world(0, SIDE)], [this.world(7, -SIDE), this.world(7, SIDE)]];
  }
  // How badly a building would stand there; the less the better. null: in the middle of a street.
  worth(type, tx, ty, size, houses, age) {
    const [a, b] = this.local(tx + size / 2, ty + size / 2), r = Math.hypot(a, b), h = size / 2, side = Math.abs(b), inTown = r < FRONT + 3;
    if (inTown && ((a > 0 && side < h + 0.6) || (age > 1 && Math.abs(a) < h + 0.6))) return null; // the main street, and the one across it
    const street = Math.min(a > 0 ? side - h : 9, age > 1 ? Math.abs(a) - h : 9, age > 1 ? Math.abs(a - 7) - h : 9), behind = a < -1;
    switch (type) {
      case 'house': return r * 0.6 + (behind ? 5 : 0) + (age === 1 ? 0.7 * Math.min(6, ...houses.map((q) => Math.max(0, Math.hypot(q.x - tx - h, q.y - ty - h) - 2.6))) : 0.9 * Math.min(4, Math.abs(street - 0.8)));
      case 'farm': return r + (behind ? 0 : a < 3 ? 2.5 : 7) - (houses.fields.some((q) => Math.abs(q.x - tx - h) + Math.abs(q.y - ty - h) < size + 0.5) ? 2.5 : 0); // behind the hall, where the houses end
      case 'market': return Math.abs(a - 7) * 0.8 + Math.abs(side - h - 0.7) * 1.4;
      case 'barracks': case 'range': case 'stable': return Math.abs(a - 9) * 0.6 + Math.abs(side - 6) * 0.6 + (behind ? 4 : 0);
      case 'elephantpen': return Math.abs(r - 11) * 0.8 + (behind ? 2 : 0) + Math.max(0, 6 - side) * 0.4;
      case 'tower': return Math.abs(r - (age >= 3 ? 10.5 : 9.5)) + 2.2 * houses.towers.filter((q) => Math.hypot(q.x - tx - h, q.y - ty - h) < 9).length + (houses.towers.length ? 0 : Math.max(0, 6 - a) * 0.5 + side * 0.3);
      default: return r;
    }
  }
  // The best place for a building near the hall, or null. ok(tx, ty, size): may it stand there?
  best(game, type, age, ok = () => true, most = 15) {
    const size = BUILDINGS[type].size, mine = game.ents.filter((e) => e.kind === 'building' && e.owner === this.owner && !e.dead), houses = mine.filter((e) => e.type === 'house'); houses.towers = mine.filter((e) => e.type === 'tower');
    const jit = (x, y) => ((Math.imul(x * 73 + y * 179 + this.map.nodes.length, 2654435761) >>> 16) & 255) / 255 * (age === 1 ? 0.9 : 0.25); let best = null, low = 1e9; const field = type === 'farm'; houses.fields = mine.filter((e) => e.type === 'farm');
    for (let ty = this.y - most; ty <= this.y + most; ty++) for (let tx = this.x - most; tx <= this.x + most; tx++) {
      if (Math.abs(tx + size / 2 - this.x) < 2.9 + size / 2 && Math.abs(ty + size / 2 - this.y) < 2.9 + size / 2) continue; // the open place before the hall
      const v = this.worth(type, tx, ty, size, houses, age); if (v === null || v + jit(tx, ty) >= low) continue;
      if (!(field ? this.map.areaFree(tx, ty, size) : this.map.areaFree(tx - 1, ty - 1, size + 2)) || !ok(tx, ty, size)) continue; // with a lane round it, but fields lie side by side
      low = v + jit(tx, ty); best = [tx, ty];
    }
    return best;
  }
  // What stands there when the match begins, besides the hall.
  settle(game) { for (const type of [null, ['house', 'house'], ['house', 'house', 'house', 'market'], ['house', 'house', 'house', 'market', 'tower'], ['house', 'house', 'house', 'house', 'market', 'tower']][this.age]) { const at = this.best(game, type, this.age); if (at) game.addBuilding(type, this.owner, at[0], at[1], true); } }
}

// Wells, tanks, hay and carts of the two towns, for js/flora.js: [name, x, y].
export function sightsOf(map, land) {
  const N = map.size, out = [], full = new Set(map.nodes.map((o) => o.j * N + o.i)), free = (x, y, r) => { for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const i = Math.floor(x) + a, j = Math.floor(y) + b, k = j * N + i; if (!map.inside(i, j) || map.terrain[k] === T_WATER || map.terrain[k] === T_FORD || full.has(k) || out.some((o) => Math.floor(o[1]) === i && Math.floor(o[2]) === j)) return false; } return true; };
  for (const t of land.towns) {
    const near = (name, r, spots) => { for (const [a, b] of spots) { const [x, y] = t.world(a, b); if (free(x + 0.5, y + 0.5, r)) { out.push([name, Math.floor(x) + 0.5, Math.floor(y) + 0.5]); return; } } };
    near('well', 0, [[4, 4], [4, -4], [-4, 4], [-4, -4]].filter(([a, b]) => { const [x, y] = t.world(a, b); return !(x > t.x && y > t.y); })); // on the open place, not where the people stand
    near('pond', 2, [[3, 10], [3, -10], [-3, 10], [-3, -10], [9, 10], [9, -10], [-8, 9], [-8, -9], [0, 13], [0, -13]]);
    near('haystack', 0, [[-7, 5], [-7, -5], [-5, 6], [-5, -6]]);
  }
  return out;
}
