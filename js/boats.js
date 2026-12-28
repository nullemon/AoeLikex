import { UNITS } from './data.js';
// Boats: how they lie in the water, turn, keep clear of each other and of the bank. Everything here concerns only units whose def has `boat`; js/game.js asks for it.
// def.boat: 1 a boat that goes wherever there is a tile of water all round it, 2 a ship that needs two. long, beam: tiles, with the oars. turn: seconds for an eighth of a circle.
// Where they may go: map.passable(i, j, owner + 100 * def.boat), see js/map.js.
// No `splash`: a ball from a boat harms only what it was aimed at, never people or animals that happen to be near.
// blind: a small boat that lies closer than this to its side is safe from its guns. room: men on foot it carries. arc: eighths of a circle to either side of the bow within which its guns bear; 4: they stand along the sides, too. crew: heads seen in the water when it is lost.
export const BOATS = {
  bachari: { name: 'War Boat', cls: 'boat', boat: 1, long: 4.7, beam: 1.6, turn: 0.35, speed: 2.6, hp: 260, atk: 26, armor: 1, range: 7.5, cooldown: 4, los: 11, pop: 3, cost: {}, time: 30, radius: 0.6, space: 1, own: true, room: 8, arc: 1, crew: 6, projectile: 'ball', sound: 'cannon', bonus: { building: 2 } },
  kosa: { name: 'Kosa', cls: 'boat', boat: 1, long: 4.7, beam: 1.6, turn: 0.35, speed: 2.4, hp: 260, atk: 26, armor: 1, range: 7.5, cooldown: 4, los: 11, pop: 3, cost: {}, time: 30, radius: 0.6, space: 1, own: true, room: 8, arc: 1, crew: 6, projectile: 'ball', sound: 'cannon', bonus: { building: 2 } },
  galbat: { name: 'Galbat', cls: 'boat', boat: 1, long: 5.6, beam: 1.9, turn: 0.45, speed: 2.4, hp: 320, atk: 30, armor: 1, range: 8, cooldown: 4, los: 11, pop: 3, cost: {}, time: 36, radius: 0.7, space: 1.1, own: true, room: 10, arc: 1, crew: 6, projectile: 'ball', sound: 'cannon', bonus: { building: 2 } },
  rivghurab: { name: 'Ghurab', cls: 'boat', boat: 1, long: 6.3, beam: 1.5, turn: 0.7, speed: 1.7, hp: 620, atk: 55, armor: 2, range: 9, blind: 3.6, cooldown: 5, los: 12, pop: 5, cost: {}, time: 50, radius: 0.9, space: 1.4, own: true, room: 12, arc: 4, crew: 6, projectile: 'ball', sound: 'cannon', bonus: { building: 3 } },
};
Object.assign(UNITS, BOATS);
const EIGHTH = Math.PI / 4;
export const via = (u) => (u.def.boat ? u.owner + 100 * u.def.boat : u.owner); // the number with which a unit asks the map
const ax = (u) => Math.cos(u.dir * EIGHTH), ay = (u) => Math.sin(u.dir * EIGHTH);
// the bow, the middle and the stern: the middles of the three circles a boat consists of
export const points = (u) => { const l = u.def.long / 2 - u.def.beam / 2; return [[u.x + ax(u) * l, u.y + ay(u) * l], [u.x, u.y], [u.x - ax(u) * l, u.y - ay(u) * l]]; };

const GATHER = 1.9, EASE = 1.3; // tiles a second, each second: how fast a boat gathers way and loses it
const ENDS = 0.12; // so much of bow and stern may hang over the bank
// Does it lie free at x, y with its bow towards dir: both ends, and the hull between them, over water?
export function lies(map, def, x, y, dir) { const l = def.long / 2 - ENDS, c = Math.cos(dir * EIGHTH) * l, s = Math.sin(dir * EIGHTH) * l; for (const k of [1, 0.9, 0.8, 0.7, 0.58, 0.45]) if (map.aground(x + c * k, y + s * k) || map.aground(x - c * k, y - s * k)) return false; return true; } // not only the tips: the hull may not lie across the corner of a bank either

// Turns one eighth at a time towards the angle a. Returns how many eighths are still missing. It leaves its direction only when another fits clearly better: no wavering between two.
export function turnTo(g, u, a) {
  const off = Math.atan2(Math.sin(a - u.dir * EIGHTH), Math.cos(a - u.dir * EIGHTH)) / EIGHTH;
  if (Math.abs(off) < 0.62) return 0;
  const way = off > 0 ? 1 : 7, since = g.time - (u.turned ?? -9); if (since < 1.5 && u.swung && u.swung !== way && Math.abs(off) < 1.1) return 0; // not back again at once
  if (since >= u.def.turn) {
    const next = (u.dir + way) % 8; // it never swings bow or stern over the bank: there it backs or slides off first (u.pinned tells sail so)
    if (!lies(g.map, u.def, u.x, u.y, next) && lies(g.map, u.def, u.x, u.y, u.dir)) {
      if (g.time - (u.pinned ?? -9) > 0.3) u.held = g.time; u.pinned = g.time; u.pinTo = next;
      let k = 2; while (k < Math.abs(off) + 0.62 && !lies(g.map, u.def, u.x, u.y, (u.dir + way * k) % 8)) k++;
      if (g.time - u.held < (k < Math.abs(off) + 0.62 ? 2.5 : 4)) return Math.abs(off); // in a narrow river, or hemmed in by others, no such place may be free: then it swings through where the far side of the turn is clear, its bow for a moment over the shallows; and after four seconds in any case, for apart() has pushed it back just as often as it was poled off
    }
    u.dir = next; u.turned = g.time; u.swung = way;
  }
  return Math.abs(off);
}

// One step along the way. True when the way is finished.
export function sail(g, u, dt) {
  if (!u.path || u.pathI >= u.path.length) return true;
  const map = g.map, who = via(u), aim = u.path[u.pathI], last = u.pathI === u.path.length - 1, dx = aim.x - u.x, dy = aim.y - u.y, d = Math.hypot(dx, dy);
  if (u.lieX === undefined || Math.hypot(u.x - u.lieX, u.y - u.lieY) > 0.5) { u.lieX = u.x; u.lieY = u.y; u.lie = u.tries = 0; }
  else if ((u.lie += dt) > 3) { // for three seconds it has not come away from here: near its place it stays where it is, else it looks for the way again, and after half a minute it stays too
    u.lie = 0; u.tries++; u.shove = g.time + 6; if (u.tries > 2) u.slip = g.time + 5; if (Math.hypot(u.goal.x - u.x, u.goal.y - u.y) < u.def.long * 1.2 || u.tries > 10) { u.path = null; return true; }
    g.pathTo(u, u.goal); return !u.path.length;
  }
  if (last && u.lie > 0.8 && d < u.def.long * 0.8 && g.active.some((v) => v !== u && v.def.boat && !v.dead && !v.path && Math.hypot(v.x - aim.x, v.y - aim.y) < (v.def.long + u.def.beam) / 2)) { u.path = null; return true; } // somebody lies there already: beside him is near enough
  if (d < 0.05 || (!last && d < 0.6)) { u.pathI++; return u.pathI >= u.path.length; } // round a bend it need not touch the very point
  const off = d > 0.4 ? turnTo(g, u, Math.atan2(dy, dx)) : 0, want = Math.min(g.speedOf(u) * (off < 0.62 ? 1 : off < 1.2 ? 0.6 : u.pinned === g.time ? 0.4 : off < 2.2 ? 0.25 : 0.08) * (u.slow ?? 1), last ? 0.25 + Math.sqrt(2 * EASE * d) : 99);
  if (u.pinned === g.time) { // it lies along the bank and cannot swing its bow round here: it is poled off sideways to the nearest water where it can
    let to = null; for (const r of [0.5, 1, 1.5, 2.2, 3]) { for (let e = 0; e < 8 && !to; e++) { const px = u.x + Math.cos(e * EIGHTH) * r, py = u.y + Math.sin(e * EIGHTH) * r; if (map.passableAt(px, py, who) && lies(map, u.def, px, py, u.pinTo)) to = [px - u.x, py - u.y, r]; } if (to) break; }
    if (to) { const st = Math.min(to[2], 0.8 * dt * (u.slow ?? 1)), nx = u.x + (to[0] / to[2]) * st, ny = u.y + (to[1] / to[2]) * st; if (map.passableAt(nx, ny, who) && lies(map, u.def, nx, ny, u.dir)) { u.x = nx; u.y = ny; u.vel = 0.3; return false; } }
  }
  u.vel = want > (u.vel || 0) ? Math.min(want, (u.vel || 0) + GATHER * dt) : Math.max(want, u.vel - EASE * 2 * dt); const go = Math.min(d, u.vel * dt); // a boat has weight: it gathers way, and it runs out before its place
  const x = u.x + (dx / d) * go, y = u.y + (dy / d) * go;
  const free = lies(map, u.def, u.x, u.y, u.dir), ok = (p, q) => map.passableAt(p, q, who) && (!free || lies(map, u.def, p, q, u.dir)); // where it lies clear it never pushes bow or stern onto the bank
  if (ok(x, y) || !map.passableAt(u.x, u.y, who)) { u.x = x; u.y = y; }
  else if (Math.abs(dx) > 0.1 && ok(x, u.y)) u.x = x; else if (Math.abs(dy) > 0.1 && ok(u.x, y)) u.y = y; // along the shallows
  else if (last && d < u.def.long) { u.path = null; return true; } // its place lies too near the bank for its length: near enough
  else if (g.time - (u.sought ?? -9) > 0.5) { u.sought = g.time; g.pathTo(u, u.goal); return !u.path.length; }
  return false;
}

// Two of one troop, close together: if their places are better the other way round, they change them. So whoever lies in front moves on to the place farther in, and nobody has to squeeze past those who have arrived.
function trade(g, u, v) {
  const free = (b) => !b.order || ((b.order.t === 'move' || b.order.t === 'amove') && !b.order.then), sq = (b, p) => (b.x - p.x) ** 2 + (b.y - p.y) ** 2, p = u.goal, q = v.goal;
  if (!p || !q || !free(u) || !free(v) || sq(u, p) + sq(v, q) - sq(u, q) - sq(v, p) < 6) return;
  if (!g.map.lineClear(u.x, u.y, q.x, q.y, via(u)) || !g.map.lineClear(v.x, v.y, p.x, p.y, via(v))) return; // round an island the straight distance says nothing
  for (const [b, to, o] of [[u, q, v.order || u.order], [v, p, u.order || v.order]]) { b.order = { ...o, x: to.x, y: to.y }; b.bound = undefined; b.lie = b.tries = 0; g.pathTo(b, { x: to.x, y: to.y }); }
}

// After all have moved: boats that touch are set apart, whoever meets another gives way to his right, whoever comes up behind another slows down, and bow and stern are kept off the bank.
export function apart(g, boats) {
  const map = g.map, n = boats.length, P = boats.map(points), wx = new Float64Array(n), wy = new Float64Array(n);
  boats.forEach((u, a) => {
    u.slow = 1; if (!u.path) u.vel = 0; if (u.out) landing(g, u);
    if (!u.path && u.bound === undefined && !lies(map, u.def, u.x, u.y, u.dir)) { // it does not lie with its bow on the bank: it turns, or drifts a little aside
      const k = [1, 7, 2, 6, 3, 5].find((e) => lies(map, u.def, u.x, u.y, (u.dir + e) % 8)); if (k) u.bound = (u.dir + k) % 8;
      else out: for (const r of [0.4, 0.8, 1.2, 1.6, 2.2, 2.8]) for (let e = 0; e < 8; e++) { const c = Math.cos(e * EIGHTH), s = Math.sin(e * EIGHTH); if (map.passableAt(u.x + c * r, u.y + s * r, via(u)) && [0, 1, 2, 3].some((t) => lies(map, u.def, u.x + c * r, u.y + s * r, (u.dir + t) % 8))) { wx[a] += c * 0.06; wy[a] += s * 0.06; break out; } }
    }
    if (!u.path && u.bound !== undefined && !turnTo(g, u, u.bound * EIGHTH)) u.bound = undefined;
  });
  for (let a = 0; a < n; a++) for (let b = a + 1; b < n; b++) {
    const u = boats[a], v = boats[b], ex = v.x - u.x, ey = v.y - u.y, reach = (u.def.long + v.def.long) / 2, far = Math.hypot(ex, ey); if (far > reach + 2.5) continue;
    const mu = u.def.long * u.def.beam, mv = v.def.long * v.def.beam, room = (u.def.beam + v.def.beam) / 2; let ku = mv / (mu + mv), kv = 1 - ku;
    const own = u.owner === v.owner, su = own && u.path && !v.path && u.shove > g.time, sv = own && v.path && !u.path && v.shove > g.time; if (su !== sv) { ku = su ? 0.1 : 0.9; kv = 1 - ku; } // a comrade who lies idle in the way of one that cannot get past gives way, be he ever so heavy
    if (far < reach + room && !(own && ((u.path && u.slip > g.time) || (v.path && v.slip > g.time)))) /* if even that does not help, it slips past along his side */ for (const p of P[a]) for (const q of P[b]) {
      let dx = q[0] - p[0], dy = q[1] - p[1], d = Math.hypot(dx, dy); if (d >= room) continue;
      if (d < 0.01) { dx = Math.cos(u.id * 2.4); dy = Math.sin(u.id * 2.4); d = 1; }
      const k = (room - d) * 0.5 / d; wx[a] -= dx * k * ku; wy[a] -= dy * k * ku; wx[b] += dx * k * kv; wy[b] += dy * k * kv;
    }
    if (u.trip && u.trip === v.trip && u.def.boat === v.def.boat && Math.abs(u.def.long - v.def.long) < 1 && u.owner === v.owner && (u.path || v.path) && far < reach + 1) trade(g, u, v);
    for (const [m, s, o, sx, sy] of [[a, u, v, ex, ey], [b, v, u, -ex, -ey]]) {
      if (!s.path) continue;
      const hx = ax(s), hy = ay(s), on = sx * hx + sy * hy, side = sy * hx - sx * hy; if (on <= 0 || on > reach + 2.5 || Math.abs(side) > room) continue; // side > 0: he lies to the right
      if (o.path && hx * ax(o) + hy * ay(o) > 0.5) { s.slow = Math.min(s.slow, Math.max(0.12, Math.min(1, (on - reach * 0.95) / 1.2))); continue; }
      s.slow = Math.min(s.slow, 0.65); const w = side > 0.3 && !o.path ? -0.02 : 0.02; wx[m] -= hy * w; wy[m] += hx * w;
    }
  }
  for (let a = 0; a < n; a++) {
    const u = boats[a], who = via(u), l0 = u.def.long / 2 - ENDS;
    for (const e of [l0, -l0]) { const px = u.x + ax(u) * e, py = u.y + ay(u) * e; if (!map.aground(px, py)) continue; let nx = 0, ny = 0; for (let e = 0; e < 8; e++) { const c = Math.cos(e * EIGHTH), s = Math.sin(e * EIGHTH); if (!map.aground(px + c, py + s)) { nx += c; ny += s; } } const l = Math.hypot(nx, ny); if (l > 0.1) { wx[a] += (nx / l) * 0.03; wy[a] += (ny / l) * 0.03; } }
    const l = Math.hypot(wx[a], wy[a]); if (l < 0.002) continue; const k = Math.min(1, 0.07 / l), x = u.x + wx[a] * k, y = u.y + wy[a] * k; // tiles in one step of 1/30 second
    const free = lies(map, u.def, u.x, u.y, u.dir), ok = (p, q) => map.passableAt(p, q, who) && (!free || lies(map, u.def, p, q, u.dir)); // nobody is pushed onto the bank
    if (ok(x, y)) { u.x = x; u.y = y; } else if (ok(x, u.y)) u.x = x; else if (ok(u.x, y)) u.y = y;
  }
}

// ------------------------------------------------------------ fighting
const NEAR = 1.3, GRASP = 2.6, SWIM = 0.75; // tiles from the side of a boat: a sword reaches a boat that lies at the bank; men step on board; tiles a second in the water
// How far a point is from the side of a boat: its hull is a line with a width.
export function off(u, x, y) { const l = u.def.long / 2 - u.def.beam / 2, dx = x - u.x, dy = y - u.y, a = Math.max(-l, Math.min(l, dx * ax(u) + dy * ay(u))); return Math.hypot(dx - a * ax(u), dy - a * ay(u)) - u.def.beam / 2; }
export const bow = (u) => ({ x: u.x + (ax(u) * u.def.long) / 2, y: u.y + (ay(u) * u.def.long) / 2 });
// Can e do anything to v at all? Whoever has only a sword reaches a boat only at the bank; nobody harms men who swim for their lives; and a boat does not chase people far inland.
export function reaches(e, v, far) {
  if (v.swim || (e.def && e.def.boat && v.def.cls === 'villager')) return false; // a boat's gun is never turned on people without arms
  if (v.def.boat) return e.kind === 'building' || !!e.def.projectile || off(v, e.x, e.y) < NEAR;
  return !e.def.boat || off(e, v.x, v.y) < far + 2.5;
}
// A boat attacks: it comes within reach, brings its gun to bear, and fires.
const AFAR = 3; // from afar a small boat's gun does little to the high side of a great ship: it fires so many times slower than from under its side
export function battle(g, u, o, dt, t, far) {
  if (!o.auto && !o.resume && t.def.blind && u.def.boat && u.def.long < 5.5) far = Math.min(far, t.def.blind - 0.8); // sent at a great ship, a small boat goes in under its side before it fires
  const d = g.dist(u, t), quit = () => { u.order = o.resume || null; u.path = null; u.scanT = 3; };
  if (d <= far + (u.path ? 0 : 0.4)) {
    u.path = null; const a = Math.atan2(t.y - u.y, t.x - u.x), to = [0, 1, 7].map((k) => (Math.round(a / EIGHTH) + 16 + k) % 8).find((k) => lies(g.map, u.def, u.x, u.y, k));
    if (u.def.arc < 4 && to !== undefined && u.anim !== 'attack') turnTo(g, u, to * EIGHTH); // never with the bow onto the bank
    const miss = Math.abs(Math.atan2(Math.sin(a - u.dir * EIGHTH), Math.cos(a - u.dir * EIGHTH))) / EIGHTH;
    if (miss > u.def.arc + 0.55 && (to !== undefined || miss > 2.1)) { if (u.anim !== 'attack' || u.animT > 0.6) g.setAnim(u, 'idle'); return; }
    if (u.def.blind && t.def.boat && t.def.long < 5.5 && d < u.def.blind) { // too close under its side: its great guns cannot be brought down on a small boat. Left to itself it fires at somebody farther off
      let best = null, bd = 1e9; if (o.auto || o.resume) g.forUnitsNear(u.x, u.y, far + 3, (v) => { if (v.owner === u.owner || v.dead || v.fled || v.housed || v.swim || v.def.cls === 'villager') return; const q = g.dist(u, v); if (q > far || (v.def.boat && v.def.long < 5.5 && q < u.def.blind) || q >= bd) return; bd = q; best = v; });
      if (best) o.id = best.id; else if (u.anim !== 'attack' || u.animT > 0.6) g.setAnim(u, 'idle'); return;
    }
    if (u.cooldown <= 0) { u.cooldown = u.def.cooldown * (0.9 + 0.2 * g.rnd()) * (t.def.blind && u.def.boat && u.def.long < 5.5 && d >= t.def.blind ? AFAR : 1); u.anim = 'attack'; u.animT = 0; u.blow = (u.blow || 0) + 1; u.swing = { id: t.id, t: 0.16 }; } else if (u.anim !== 'attack' || u.animT > 0.6) g.setAnim(u, 'idle');
    return;
  }
  if ((u.firm && (o.auto || o.resume)) || (o.auto && d > u.def.los + 5)) { quit(); return; }
  if ((u.repathT -= dt) <= 0 || !u.path || u.pathI >= u.path.length) {
    u.repathT = 0.8 + g.rnd() * 0.6; g.pathTo(u, { x: t.x, y: t.y }); const end = u.path[u.path.length - 1] || u, gap = g.dist({ ...u, x: end.x, y: end.y }, t);
    if (gap > far) { if (o.auto || o.resume || !u.path.length) { quit(); return; } u.repathT = 2.5; } // no water within reach of it
  }
  g.setAnim(u, 'walk'); g.follow(u, dt);
}

// ------------------------------------------------------------ sinking: nobody drowns
// The bank nearest to a place in the water, where the land has bridges: a swimmer does not climb up a pier.
const shore = (map, i, j, far, who) => { let best = null, bd = 1e9; for (let r = 0; r <= far && r * r <= bd; r++) for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) if (Math.max(Math.abs(a), Math.abs(b)) === r && a * a + b * b < bd && map.passable(i + a, j + b, who) && map.dry(i + a + 0.5, j + b + 0.5)) { bd = a * a + b * b; best = [i + a, j + b]; } return best; };
const ground = (g, x, y, owner, far = 30) => { const p = g.map.deck ? shore(g.map, Math.floor(x), Math.floor(y), far, owner) : g.map.nearestPassable(Math.floor(x), Math.floor(y), far, owner); return p && !g.map.dry(p[0] + 0.5, p[1] + 0.5) ? null : p && { x: p[0] + 0.5, y: p[1] + 0.5 }; };
// The crew are only pictures: `swim` of what is left of the boat holds from where to where each of them swims. The soldiers on board swim ashore as themselves, with half their strength.
export function founder(g, u, wreck) {
  const c = ax(u), s = ay(u), b = u.def.beam / 2 + 0.25, at = (k) => { const a = ((k % 2 ? 1 : -1) * (0.15 + 0.7 * ((k * 0.618) % 1)) * u.def.long) / 2, q = (k >> 1) % 2 ? b : -b; return { x: u.x + a * c - q * s, y: u.y + a * s + q * c }; };
  wreck.swim = Array.from({ length: u.def.crew }, (_, k) => { const p = at(k), q = ground(g, p.x, p.y, u.owner) || { x: p.x + (k % 2 ? 5 : -5), y: p.y + 3 }; return [p.x, p.y, q.x, q.y].map((v) => Math.round(v * 100) / 100); });
  (u.guests || []).forEach((v, k) => { const p = at(k + u.def.crew), q = ground(g, p.x, p.y, v.owner); if (!q) return; step(g, v, p); v.hp = Math.max(1, Math.min(v.hp, v.maxHp / 2)); v.swim = q; v.order = null; });
  u.guests = [];
}
export const swam = (w, k, t) => { const [x, y, a, b] = w.swim[k], d = Math.hypot(a - x, b - y), late = 0.5 + k * 0.17, go = Math.max(0, (t - late) * SWIM); return t < late || go >= d ? null : { left: (d - go) / SWIM, x: x + ((a - x) * go) / d, y: y + ((b - y) * go) / d, dir: ((Math.round(Math.atan2(b - y, a - x) / EIGHTH) % 8) + 8) % 8 }; }; // where swimmer k of a wreck is t seconds after the loss; null: not yet, or ashore; left: seconds until he has ground under his feet
export function paddle(g, u, dt) {
  const dx = u.swim.x - u.x, dy = u.swim.y - u.y, d = Math.hypot(dx, dy), go = SWIM * dt; u.px = u.x; u.py = u.y; u.animT += dt; g.setAnim(u, 'walk');
  if (d <= go) { u.x = u.swim.x; u.y = u.swim.y; delete u.swim; g.setAnim(u, 'idle'); return; }
  u.dir = ((Math.round(Math.atan2(dy, dx) / EIGHTH) % 8) + 8) % 8; u.x += (dx / d) * go; u.y += (dy / d) * go;
}

// ------------------------------------------------------------ on board and ashore. Those on board are in u.guests, as those in a hall are
const step = (g, v, p) => { v.x = v.px = p.x; v.y = v.py = p.y; v.path = v.swing = null; v.anim = 'idle'; v.animT = 0; delete v.housed; if (g.byId.get(v.id) !== v) { g.ents.push(v); g.byId.set(v.id, v); } };
export const boards = (u, b) => !!b.def.room && !b.dead && b.owner === u.owner && !u.swim && ['villager', 'inf', 'archer'].includes(u.def.cls);
// Men go to the boat, and if it lies idle it comes to the bank to meet them. Returns how many go.
export function board(g, units, b) {
  const go = units.filter((u) => boards(u, b)).slice(0, b.def.room - (b.guests || []).length); if (!go.length) return 0;
  for (const u of go) { u.order = { t: 'board', id: b.id }; u.path = null; }
  const x = go.reduce((s, u) => s + u.x, 0) / go.length, y = go.reduce((s, u) => s + u.y, 0) / go.length; if (!b.order && !go.some((u) => off(b, u.x, u.y) < 6 && ground(g, b.x, b.y, u.owner, 3))) g.cmdMove([b], x, y);
  return go.length;
}
// Over the planks of a Boat Yard of their own: he stands at it on the land, the boat lies before it.
const planks = (g, u, b) => g.active.some((w) => w.def.wharf && w.owner === u.owner && w.built && !w.dead && g.dist(u, w) < 1.5 && g.dist(b, w) < 3.5);
export function goAboard(g, u, o, dt) {
  const b = g.byId.get(o.id); if (!b || !boards(u, b) || (b.guests || []).length >= b.def.room) { if (b && !b.dead) g.events.push({ type: 'noroom', owner: u.owner }); u.order = null; u.path = null; return; }
  if (off(b, u.x, u.y) <= GRASP || planks(g, u, b)) { u.housed = true; u.order = u.path = u.swing = null; (b.guests = b.guests || []).push(u); return; }
  if ((u.repathT -= dt) <= 0) { u.repathT = 1 + g.rnd() * 0.5; let best = null, bd = 1e9; for (const [x, y] of points(b)) { const p = ground(g, x, y, u.owner, 14), d = p && Math.hypot(p.x - x, p.y - y) * 3 + Math.hypot(p.x - u.x, p.y - u.y) * 0.2; if (p && d < bd) { bd = d; best = p; } } if (best && Math.hypot(best.x - u.x, best.y - u.y) > 0.4) g.pathTo(u, best); }
  if (u.path && u.pathI < u.path.length) { g.setAnim(u, 'walk'); if (g.follow(u, dt)) u.path = null; } else g.setAnim(u, 'idle'); // he waits on the bank for it
}
// Everybody on board steps onto the bank, nearest to x, y first, and goes on towards it: one man after another (STEP seconds apart), not all in one moment. Returns how many go ashore.
const STEP = 0.16;
const ashore = (g, b, x, y, all) => {
  const men = b.guests || [], spots = [], R = Math.ceil(b.def.long / 2 + GRASP); if (!men.length) return 0;
  for (let j = Math.floor(b.y) - R; j <= b.y + R; j++) for (let i = Math.floor(b.x) - R; i <= b.x + R; i++) if (g.map.passable(i, j, b.owner) && g.map.dry(i + 0.5, j + 0.5) && off(b, i + 0.5, j + 0.5) <= GRASP) spots.push({ x: i + 0.5, y: j + 0.5 });
  if (!spots.length) return -1;
  spots.sort((p, q) => Math.hypot(p.x - x, p.y - y) - Math.hypot(q.x - x, q.y - y));
  const n = all ? men.length : 1, k0 = b.out ? b.out.n : 0, go = men.splice(0, n);
  go.forEach((v, k) => { const p = spots[(k0 + k) % spots.length], r = Math.floor((k0 + k) / spots.length) * 0.3; step(g, v, { x: p.x + r, y: p.y - r * 0.5 }); v.order = null; });
  if (g.map.dry(x, y) && Math.hypot(spots[0].x - x, spots[0].y - y) > 1.5) g.cmdMove(go, x, y);
  return go.length;
};
export function land(g, b, x = b.x, y = b.y) {
  const n = (b.guests || []).length; if (!n) return 0; b.out = null;
  if (ashore(g, b, x, y) < 0) { if (b.owner === 0) g.events.push({ type: 'say', bad: 1, text: 'Too far from the bank for the men to land' }); return 0; }
  if (b.guests.length) b.out = { x, y, t: g.time + STEP, n: 1 };
  return n;
}
// called every tick: the next man steps out. A boat that is sent away meanwhile keeps whoever is still on board.
export function landing(g, b) {
  const o = b.out; if (!o || g.time < o.t) return;
  if (b.path || !b.guests || !b.guests.length || ashore(g, b, o.x, o.y) < 0) { b.out = null; return; }
  o.n++; o.t = g.time + STEP; if (!b.guests.length) b.out = null;
}
