// Animals that may be food: herds of chital deer and stray sheep. They are real things of an open match, with ids, saved and the same for both sides.
// Only the kinds named here can be food. Cow, ox, buffalo, peafowl, langur, blackbuck, dog and the wild birds are no part of the rules at all: they live
// in js/life.js, only for the eye and the ear, so no order can reach them. fair() below turns away everything else (tools/tests/herds.mjs watches over it).
// Deer: run from people and are shot with the bow; the food is taken from the body, which slowly spoils.
// Sheep: follow whoever finds them and graze by his Royal Hall until somebody uses them there.
import { mulberry32, T_WATER, T_FORD } from './map.js';

// amount: food. pace, flee: tiles a second at a walk and on the run; it gathers speed and slows down again, never from one moment to the next (EASE, tiles a second in a second). shy: how near people may come. sheet: the picture (tools/blender/life.py)
const deer = { family: 'deer', amount: 140, hp: 10, pace: 0.55, flee: 2.9, shy: 3.3, roam: 2.6, radius: 0.34, rate: 1.4, desc: 'Shy: it runs from people. Villagers hunt it with the bow and carry the food home.' };
const sheep = { family: 'sheep', amount: 100, hp: 5, pace: 0.45, flee: 1.95, shy: 0, roam: 1.5, radius: 0.28, rate: 0.95, desc: 'Follows whoever finds it to their Royal Hall, where villagers can use it for food.' };
export const BEASTS = {
  chital: { ...deer, name: 'Chital Stag', sheet: 'chital' },
  hind: { ...deer, name: 'Chital Hind', sheet: 'hind' },
  sheep_a: { ...sheep, name: 'Sheep', sheet: 'sheep_a' },
  sheep_b: { ...sheep, name: 'Horned Sheep', sheet: 'sheep_b' },
};
export const BOW = { projectile: 'arrow', atk: 5 }; const SHOT = 4.4, EVERY = 2.1; // the villager's hunting bow: how far, and how many seconds between two arrows
const EASE = 3.4, AMBLE = 1.15; // below AMBLE it walks, above it runs
const FRESH = 8, SPOIL = 0.3; // a body keeps for this long, then loses so much food a second
const FIND = 3.4, HOME = 7.5; // how near one must come to find a sheep; how near its hall it is content to stay
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);

export class Herds {
  constructor(game) { this.g = game; }

  // ------------------------------------------------------------ where they live
  // The same for both sides: every animal has its twin at the mirrored place, as the trees and quarries have.
  settle() {
    if (this.g.map.land.graze) { this.g.map.land.graze(this.g); return; } // an own map says itself where they live
    const g = this.g, map = g.map, N = map.size, rnd = mulberry32(g.seed * 31 + 17), [a, b] = map.starts, twin = (x, y) => [N - x, N - y];
    const open = (x, y) => { const i = Math.floor(x), j = Math.floor(y); for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) if (!this.free(i + u, j + v)) return false; return true; };
    const way = (s, x, y) => { map.findPath(s.x + 4.5, s.y + 4.5, { x, y }, -1); return map.reached; }, taken = [];
    // in real country the other side's place is not the mirrored one, but just as far from its hall
    const other = (d) => { let x = -9, y = -9; for (let t = 0; t < 40 && !(open(x, y) && Math.hypot(x - a.x, y - a.y) >= d + 8 && way(b, x, y)); t++) { const w = rnd() * Math.PI * 2; x = b.x + 0.5 + Math.cos(w) * d; y = b.y + 0.5 + Math.sin(w) * d; } return [x, y]; };
    const place = (types, from, to) => {
      for (let t = 0; t < 400; t++) {
        const w = rnd() * Math.PI * 2, d = from + rnd() * (to - from), x = a.x + 0.5 + Math.cos(w) * d, y = a.y + 0.5 + Math.sin(w) * d, [mx, my] = map.land.open ? other(d) : twin(x, y);
        if (!open(x, y) || !open(mx, my) || Math.hypot(x - b.x, y - b.y) < d + 8 || Math.hypot(mx - a.x, my - a.y) < d + 7.9 || taken.some((q) => Math.hypot(q[0] - x, q[1] - y) < 5) || !way(a, x, y) || !way(b, mx, my)) continue;
        taken.push([x, y]);
        const herd = g.nextId, spots = types.map((type, n) => { for (let k = 0; k < 30; k++) { const v = rnd() * 6.283, r = n ? 0.7 + rnd() * 0.8 : 0, px = x + Math.cos(v) * r, py = y + Math.sin(v) * r; if (this.free(Math.floor(px), Math.floor(py)) && (map.land.open || this.free(Math.floor(N - px), Math.floor(N - py)))) return [type, px, py]; } return [type, x, y]; });
        for (const [type, px, py] of spots) this.add(type, px, py, herd, x, y);
        for (const [type, px, py] of spots) this.add(type, ...(map.land.open ? this.free(Math.floor(mx + px - x), Math.floor(my + py - y)) ? [mx + px - x, my + py - y] : [mx, my] : twin(px, py)), herd + types.length, mx, my);
        return;
      }
    };
    place(['sheep_a', 'sheep_a'], 5.5, 7);
    place(['sheep_b', 'sheep_a'], 9.5, 12);
    place(['sheep_a', 'sheep_b'], 18, 25);
    place(['chital', 'hind', 'hind', 'hind'], 14, 18);
    place(['chital', 'hind', 'hind', 'hind'], 24, 32);
    // a third and a fourth kingdom: the same animals just as far from their halls
    for (const s of map.starts.slice(2, g.sides)) for (const [types, from, to] of [[['sheep_a', 'sheep_a'], 5.5, 7], [['sheep_b', 'sheep_a'], 9.5, 12], [['sheep_a', 'sheep_b'], 18, 25], [['chital', 'hind', 'hind', 'hind'], 14, 18]]) for (let t = 0; t < 400; t++) {
      const w = rnd() * Math.PI * 2, d = from + rnd() * (to - from), x = s.x + 0.5 + Math.cos(w) * d, y = s.y + 0.5 + Math.sin(w) * d;
      if (!open(x, y) || map.starts.some((o) => o !== s && Math.hypot(x - o.x, y - o.y) < d + 8) || taken.some((q) => Math.hypot(q[0] - x, q[1] - y) < 5) || !way(s, x, y)) continue;
      taken.push([x, y]); const herd = g.nextId; types.forEach((type, n) => { const v = rnd() * 6.283, r = n ? 0.7 + rnd() * 0.8 : 0, px = x + Math.cos(v) * r, py = y + Math.sin(v) * r; this.add(type, ...(this.free(Math.floor(px), Math.floor(py)) ? [px, py] : [x, y]), herd, x, y); }); break;
    }
  }
  free(i, j) { const m = this.g.map, k = j * m.size + i; return m.inside(i, j) && !m.block[k] && !m.occ[k] && m.terrain[k] !== T_WATER && m.terrain[k] !== T_FORD; }
  // Not on the foot of a building: its plinth and steps reach to the edge of its tiles, and an animal is as long as half a tile.
  roomy(x, y, r = 0.6) {
    const m = this.g.map;
    for (let j = Math.floor(y - r); j <= Math.floor(y + r); j++) for (let i = Math.floor(x - r); i <= Math.floor(x + r); i++) {
      const id = m.inside(i, j) && m.occ[m.idx(i, j)], b = id && this.g.byId.get(id);
      if (b && b.kind === 'building' && !b.def.walkable && Math.hypot(Math.max(i - x, 0, x - i - 1), Math.max(j - y, 0, y - j - 1)) < r) return false;
    }
    return true;
  }
  // The nearest man who has been struck in the last seconds, if a fight is so near.
  fight(e, r = 8) { const g = this.g; let u = null, fd = r; g.forUnitsNear(e.x, e.y, r, (v) => { if (v.lastHit === undefined || g.time - v.lastHit > 4) return; const d = far(v, e); if (d < fd) { fd = d; u = v; } }); return u; }
  add(type, x, y, herd, hx, hy) {
    const def = BEASTS[type], e = this.g.add({ kind: 'beast', type, def, owner: -1, x, y, px: x, py: y, hx, hy, herd, hp: def.hp, amount: def.amount, body: false, of: -1, lead: 0, turns: 0, dir: 0, an: 'graze', t: 0, left: 0, walked: 0, look: 0, calm: 0, path: null, pathI: 0, fast: false });
    e.dir = Math.floor(this.luck(e) * 8); e.left = 1 + this.luck(e) * 5; e.look = this.luck(e) * 0.3;
    return e;
  }
  // The next number of this animal's own row of chances: it depends on nothing but the match, the animal and what it has done before.
  luck(e) { return mulberry32((this.g.seed * 7919 + e.id * 104729 + e.turns++ * 1299721) | 0)(); }

  // ------------------------------------------------------------ what may be done to them
  // Is this an animal of the match that people may take for food?
  fair(e) { return !!e && e.kind === 'beast' && !!BEASTS[e.type] && e.def === BEASTS[e.type] && !e.dead && e.amount > 0 && this.g.byId.get(e.id) === e; }
  hall(owner, x, y) {
    let best = null, bd = 1e9;
    for (const b of this.g.active) if (b.kind === 'building' && b.type === 'town' && b.owner === owner && b.built && !b.dead) { const d = Math.hypot(b.x - x, b.y - y); if (d < bd) { bd = d; best = b; } }
    return best;
  }

  // ------------------------------------------------------------ their day
  step(e, dt) {
    e.px = e.x; e.py = e.y; e.t += dt;
    if (e.body) { if (e.t > FRESH) e.amount -= SPOIL * dt; if (e.amount <= 0) e.dead = true; return; }
    e.look -= dt;
    if (e.look <= 0) { e.look = 0.3; if (e.def.family === 'deer') this.watch(e); else this.follow(e); }
    if (e.path) { this.move(e, dt); return; }
    if (e.t > e.left) this.rest(e);
  }
  rest(e) {
    const r = this.luck(e), v = this.luck(e) * Math.PI * 2, d = this.luck(e) * e.def.roam;
    e.path = null; e.fast = false; e.t = 0; e.an = r < 0.6 ? 'graze' : 'stand'; e.left = r < 0.6 ? 5 + d * 3 : 2 + d;
    if (r > 0.8 && !(e.calm > this.g.time) && this.g.time > (e.stay ??= 20 + (e.id * 37) % 160)) { e.stay = this.g.time + 90 + (e.id * 53 + e.turns * 17) % 120; /* a few steps every two to three minutes */ const x = e.hx + Math.cos(v) * d, y = e.hy + Math.sin(v) * d; if (Math.hypot(x - e.x, y - e.y) > 0.5 && this.roomy(x, y) && this.straight(e, x, y)) this.go(e, [{ x, y }], false); }
    else if (r > 0.72) e.dir = (e.dir + (r > 0.76 ? 1 : 7)) % 8;
  }
  go(e, path, fast, beside = 0) { if (!path.length) return; if (!e.path) e.v = 0; e.path = path; e.pathI = 0; e.fast = fast; e.beside = beside; if (!fast || e.an !== 'run') e.an = 'walk'; e.t = 0; }
  straight(e, x, y) { return this.free(Math.floor(x), Math.floor(y)) && this.g.map.lineClear(e.x, e.y, x, y, e.of); }
  move(e, dt) {
    let left = 0; for (let i = e.pathI, x = e.x, y = e.y; i < e.path.length && left < 2; i++) { const w = e.path[i]; left += Math.hypot(w.x - x, w.y - y); x = w.x; y = w.y; }
    const most = e.fast ? Math.min(e.def.flee, e.beside || 9) : e.def.pace, v = Math.min(most, Math.sqrt(2 * EASE * left) + 0.25), was = Math.min(e.v || 0, e.def.flee);
    e.v = v > was ? Math.min(v, Math.max(was, 0.3) + EASE * dt) : Math.max(v, was - EASE * 1.6 * dt);
    if (e.fast) e.an = e.v > (e.an === 'run' ? AMBLE - 0.2 : AMBLE) ? 'run' : 'walk';
    let rem = e.v * dt;
    while (rem > 0 && e.path) {
      const w = e.path[e.pathI], dx = w.x - e.x, dy = w.y - e.y, d = Math.hypot(dx, dy), on = Math.min(d, rem);
      if (d > 1e-6) {
        const nx = e.x + dx / d * on, ny = e.y + dy / d * on, map = this.g.map;
        if (!map.passableAt(nx, ny, e.of) && map.passableAt(e.x, e.y, e.of)) { this.stop(e); return; } // something was built there
        this.g.face(e, dx, dy); e.x = nx; e.y = ny; e.walked += on; rem -= on;
      }
      if (d <= on + 1e-6 && ++e.pathI >= e.path.length) { this.stop(e); return; }
    }
  }
  stop(e) { e.path = null; e.fast = false; e.v = e.beside = 0; e.an = 'stand'; e.t = 0; e.left = 0.6 + this.luck(e) * 2; }
  // Something was built on the spot: it walks off.
  clear(e) {
    if (this.g.map.passableAt(e.x, e.y, e.of)) return false;
    const p = this.g.map.nearestPassable(Math.floor(e.x), Math.floor(e.y), 8);
    if (p) { e.hx = p[0] + 0.5; e.hy = p[1] + 0.5; this.go(e, [{ x: e.hx, y: e.hy }], true); } return !!p;
  }

  // Deer: when somebody comes near, the whole herd is off.
  watch(e) {
    if (this.clear(e)) return;
    let foe = null, fd = e.def.shy;
    this.g.forUnitsNear(e.x, e.y, fd, (u) => { const d = far(u, e); if (!u.dead && d < fd) { fd = d; foe = u; } });
    if (!foe) foe = this.fight(e);
    if (foe) { if (!e.fast) this.scare(e, foe.x, foe.y); }
    else if (!e.path && this.g.time > e.calm && Math.hypot(e.x - e.hx, e.y - e.hy) > e.def.roam + 1) { const p = this.g.map.findPath(e.x, e.y, { x: e.hx + this.luck(e) - 0.5, y: e.hy + this.luck(e) - 0.5 }); if (this.g.map.reached) this.go(e, p, false); else { e.hx = e.x; e.hy = e.y; } }
  }
  scare(e, x, y, alone) {
    let best = null, bv = -1e9; const a0 = Math.atan2(e.y - y, e.x - x), long = 5.5 + this.luck(e) * 2;
    for (let n = 0; n < 16; n++) { // away from him, but not for ever farther from home
      const w = n * Math.PI / 8, d = long * (n % 2 ? 0.8 : 1), gx = e.x + Math.cos(w) * d, gy = e.y + Math.sin(w) * d, v = Math.cos(w - a0) * 6 - Math.max(0, Math.hypot(gx - e.hx, gy - e.hy) - 7) * 1.1 - (this.roomy(gx, gy) ? 0 : 6) + this.luck(e);
      if (v > bv && this.straight(e, gx, gy)) { bv = v; best = { x: gx, y: gy }; }
    }
    if (best) this.go(e, [best], true);
    e.calm = this.g.time + 9 + this.luck(e) * 4;
    if (!alone) for (const o of this.g.active) if (o.kind === 'beast' && o !== e && o.herd === e.herd && !o.body && !o.dead && !o.fast && far(o, e) < 7) this.scare(o, x, y, true);
  }

  // Sheep: whose they are, and where they go.
  follow(e) {
    const g = this.g; if (this.clear(e)) return; // first out of the house, then all else
    let own = false, foe = null, fd = FIND;
    g.forUnitsNear(e.x, e.y, FIND + 1.6, (u) => { const d = far(u, e); if (u.dead || u.fled) return; if (u.owner === e.of) own = true; else if (d < fd) { fd = d; foe = u; } });
    if (foe && !own) { e.of = foe.owner; e.lead = foe.id; e.path = null; e.t = 0; e.left = 1; g.events.push({ type: 'found', owner: e.of, x: e.x, y: e.y }); }
    if (e.hold > g.time) return;
    const war = this.fight(e);
    if (war && (this.quiet(e, war) || e.calm > g.time)) return;
    if (e.of < 0) return;
    const hall = this.hall(e.of, e.x, e.y), u = g.byId.get(e.lead);
    if (hall && far(hall, e) < HOME) { if (e.lead) { e.lead = 0; this.pen(e, hall); } return; }
    if (u && !u.dead && u.order && u.anim === 'walk' && far(u, e) < 11) { // after its finder, a little to one side
      const off = far(u, e), v = Math.min(e.def.flee, Math.max(0.7, (off - 0.7) * 1.5)); if (off < 1.05) { if (e.path) this.stop(e); return; } // the nearer, the slower: it keeps beside him and does not run and stop by turns
      const w = e.id * 2.4, x = u.x + Math.cos(w) * 0.8, y = u.y + Math.sin(w) * 0.8;
      if (this.straight(e, x, y)) this.go(e, [{ x, y }], true, v); else if (!e.path || e.t > 1.2) this.go(e, g.map.findPath(e.x, e.y, { x: u.x, y: u.y }, e.of), true, v);
    } else if (hall && !e.path && g.time > e.calm) { // nobody leads it: it goes to the hall by itself
      e.lead = 0; this.go(e, g.map.findPath(e.x, e.y, g.rect(hall), e.of), true);
      if (!g.map.reached) { e.path = null; e.an = 'stand'; e.calm = g.time + 6; }
    }
  }
  // Men fight near by: it walks off, but not far from its hall, and waits until it is over.
  quiet(e, war) {
    const g = this.g, hall = e.of >= 0 && this.hall(e.of, e.x, e.y), was = far(war, e); if (e.path && e.fast && e.calm > g.time) return true; let best = null, bv = was + 1;
    for (let n = 0; n < 16; n++) { const w = n * Math.PI / 8, d = n % 2 ? 3.2 : 5, x = e.x + Math.cos(w) * d, y = e.y + Math.sin(w) * d, v = Math.min(10, Math.hypot(x - war.x, y - war.y)) - (hall ? Math.max(0, Math.hypot(x - hall.x, y - hall.y) - 9) * 1.5 : 0) + this.luck(e) * 0.3; if (v > bv && this.roomy(x, y) && this.straight(e, x, y)) { bv = v; best = { x, y }; } }
    e.calm = g.time + 10; if (!best) return false; e.hx = best.x; e.hy = best.y; this.go(e, [best], true); return true;
  }
  pen(e, hall) { // its place on the grass round the hall
    for (let n = 0; n < 24; n++) { const w = this.luck(e) * Math.PI * 2, r = 3.6 + this.luck(e) * 1.6, x = hall.x + Math.cos(w) * r, y = hall.y + Math.sin(w) * r; if (Math.hypot(x - e.x, y - e.y) > 6 || !this.roomy(x, y) || !this.straight(e, x, y)) continue; e.hx = x; e.hy = y; this.go(e, [{ x, y }], true); return; }
    e.hx = e.x; e.hy = e.y; this.stop(e);
  }

  // ------------------------------------------------------------ the villager's work; o is his order: { t: 'gather', res: 'food', id, beast: family }
  work(u, o, dt) {
    const g = this.g, e = g.byId.get(o.id);
    if (o.aim) { o.aim.t -= dt; if (o.aim.t <= 0) { const t = g.byId.get(o.aim.id); o.aim = null; if (this.fair(t) && !t.body) this.loose(u, t); } }
    if (!this.fair(e) || (e.def.family === 'sheep' && e.of >= 0 && e.of !== u.owner)) { this.next(u, o); return; }
    o.x = e.x; o.y = e.y; const d = far(u, e);
    if (e.body) {
      o.bow = false;
      if (d > (o.close === e.id && u.anim === 'carve' ? 1.9 : 0.85)) { this.come(u, o, dt, e, 1.5); return; } // once at it he is not put off by a push
      u.path = null; o.fail = 0; o.close = e.id;
      if (g.outside(u)) return;
      g.face(u, e.x - u.x + 0.01, e.y - u.y); g.setAnim(u, 'carve');
      if (!u.carry || u.carry.res !== 'food') u.carry = { res: 'food', n: 0 }; u.carry.meat = true; // a bundle in leaves
      const take = Math.min(e.def.rate * dt, e.amount);
      e.amount -= take; u.carry.n += take;
      if (e.amount <= 0) e.dead = true;
    } else if (e.def.family === 'deer') {
      o.bow = true;
      if (d > SHOT || !g.map.passableAt(u.x, u.y, u.owner)) { this.come(u, o, dt, e, 0.7); return; }
      u.path = null; o.fail = 0; g.face(u, e.x - u.x, e.y - u.y);
      if (u.cooldown <= 0) { u.cooldown = EVERY; u.anim = 'attack'; u.animT = 0; u.blow = (u.blow || 0) + 1; o.aim = { id: e.id, t: 0.32 }; }
      else if (u.anim !== 'attack') g.setAnim(u, 'guard');
    } else {
      o.bow = false;
      const hall = this.hall(u.owner, e.x, e.y);
      if (hall && far(hall, e) > HOME) { // he brings it home first
        if (d > 2.6) { this.come(u, o, dt, e, 1); return; }
        e.lead = u.id;
        const r = g.rect(hall); if (g.walk(u, dt, r, o.to !== hall.id)) { u.path = null; if ((o.fail = (o.fail || 0) + 1) > 5) this.next(u, o); } o.to = hall.id;
        return;
      }
      if (d > (o.close === e.id && u.anim === 'carve' ? 1.9 : 0.85)) { if (d < 3) { e.hold = g.time + 2; if (e.path) this.stop(e); } this.come(u, o, dt, e, 1); return; }
      u.path = null; o.fail = 0; o.close = e.id; e.hold = g.time + 2; if (e.path) this.stop(e);
      g.face(u, e.x - u.x + 0.01, e.y - u.y); g.setAnim(u, 'carve');
      if ((o.knife = (o.knife || 0) + dt) > 0.9) { o.knife = 0; this.fell(e); }
    }
  }
  // Walks up to an animal; every now and then he looks where it has gone.
  come(u, o, dt, e, every) {
    o.look = (o.look || 0) - dt; const again = o.look <= 0 || o.to !== e.id; if (again) { o.look = every; o.to = e.id; }
    const w = u.id * 2.4, side = e.def.family === 'sheep' || e.body ? 0.75 : 0, x = e.x + Math.cos(w) * side, y = e.y + Math.sin(w) * side; // each to his own side of it
    if (this.g.walk(u, dt, this.g.map.passableAt(x, y, u.owner) ? { x, y } : { x: e.x, y: e.y }, again && !(o.hold > 0))) { u.path = null; if (side && far(u, e) < 1.9) { o.close = e.id; this.g.setAnim(u, 'carve'); return; } if (u.short && (o.fail = (o.fail || 0) + 1) > 3) { o.fail = 0; o.id = 0; this.next(u, o); } }
  }
  loose(u, t) {
    const g = this.g, d = far(u, t);
    g.projectiles.push({ sx: u.x, sy: u.y, sz: 0.8, x: u.x, y: u.y, z: 1, tx: t.x, ty: t.y, id: t.id, t: 0, dur: Math.max(0.12, d / 13), def: BOW, owner: u.owner, srcId: u.id });
    g.events.push({ type: 'hunt', x: u.x, y: u.y });
  }
  // An arrow has reached it. Called for every arrow that finds an animal: nothing but a deer or a sheep of the match can be hurt.
  hit(e, def, src) {
    if (!this.fair(e) || e.body) return;
    e.hp -= def.atk;
    if (e.hp <= 0) this.fell(e, src); else if (src) this.scare(e, src.x, src.y);
  }
  fell(e, src) {
    e.body = true; e.path = null; e.an = 'dead'; e.t = 0; e.hp = 0; this.clear(e);
    this.g.events.push({ type: 'fell', x: e.x, y: e.y, family: e.def.family });
    if (src) for (const o of this.g.active) if (o.kind === 'beast' && o.herd === e.herd && !o.body && !o.dead && far(o, e) < 9) { this.scare(o, src.x, src.y); break; }
  }
  // What comes after: another body, another of the same herd, and when there is none any food close by.
  next(u, o) {
    const reach = o.beast === 'deer' ? 13 : 16, crowd = (e) => { let n = 0; this.g.forUnitsNear(e.x, e.y, 2, (v) => { if (v !== u && !v.dead && v.order && v.order.id === e.id) n++; }); return n < 4; };
    const t = this.near(u, o.beast, reach, o.x, o.y, crowd) || this.near(u, o.beast, reach, o.x, o.y); u.path = null; o.aim = null; o.bow = false; o.knife = 0; o.to = 0;
    if (t) { o.id = t.id; o.fail = 0; } else { o.id = 0; delete o.beast; }
  }
  // The best animal of a family for this villager within reach of (x, y): bodies first, then the nearest. Sheep of the other side are left alone.
  near(u, family, reach, x = u.x, y = u.y, test = null) {
    let best = null, bd = 1e9;
    for (const e of this.g.ents) {
      if (e.kind !== 'beast' || e.dead || e.amount <= 0 || e.def.family !== family || (family === 'sheep' && e.of >= 0 && e.of !== u.owner) || Math.hypot(e.x - x, e.y - y) > reach || (test && !test(e))) continue;
      const d = far(u, e) - (e.body ? 40 : 0);
      if (d < bd) { bd = d; best = e; }
    }
    return best;
  }
  // The computer's choice for a villager who is to bring food: two or three to an animal, sheep by the hall first, and deer only in the early game.
  choice(v, vills, town) {
    const g = this.g; if (g.mission) return null;
    const busy = (e) => vills.reduce((n, w) => { const o = w !== v && w.order && (w.order.t === 'gather' ? w.order : w.order.then); return n + (o && o.id === e.id ? 1 : 0); }, 0);
    const fresh = this.near(v, 'sheep', 12, town.x, town.y, (e) => e.body && busy(e) < 3) || this.near(v, 'deer', 24, town.x, town.y, (e) => e.body && e.amount > 25 && busy(e) < 3);
    if (fresh) return fresh;
    const stores = g.active.filter((b) => b.kind === 'building' && b.owner === v.owner && b.built && b.def.dropsite && !b.dead); // a long way with every basket is not worth it
    let cut = 0; for (const w of vills) if (w.order && w.order.beast) cut++;
    if (cut >= 5) return null;
    return this.near(v, 'sheep', 14, town.x, town.y, (e) => !e.body && busy(e) < 2)
      || (g.time < 700 && vills.length >= 7 && !this.danger(v.owner) ? this.near(v, 'deer', 21, town.x, town.y, (e) => !e.body && busy(e) < 2 && stores.some((b) => far(b, e) < 12)) : null);
  }
  danger(owner) { const g = this.g; return g.active.some((e) => e.owner === owner && e.type === 'villager' && e.lastHit && g.time - e.lastHit < 25); }
}
