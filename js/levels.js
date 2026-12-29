// The three levels of an open match, on the player's side: what he is given. How the rival plays on each is LEVELS in js/ai.js.
// The battles of the campaign keep their own tuning and get nothing of this. The key `standard` stays in code and in saved games; the player reads "Medium".
import { START_RES } from './data.js';

export const LEVEL_NAME = { easy: 'Easy', standard: 'Medium', hard: 'Hard' };
// one plain line each, under the three buttons of the first screen: [open match, battle of a campaign]
export const LEVEL_SAYS = {
  easy: ['More goods at the start, richer rocks and fields, a gentle rival.', 'A milder enemy, for a first try.'],
  standard: ['The usual start, and a rival who grows as you do.', 'The battle as it was planned.'],
  hard: ['Nothing extra, and a rival who comes early and in strength.', 'A stronger enemy, for those who know the battle.'],
};
// stock: what lies in the stores at the start. hands: villagers more than the usual seven (START). Within `near` tiles of the hall fruit groves, stone and gold hold `rich` times
// as much, one more rock of gold and one of stone stand in sight of the hall, and deer graze close by. field: how much more a rice field holds.
// Medium and Hard: nothing; the two sides of the land are alike.
export const GIFT = { easy: { stock: { food: 400, wood: 400, stone: 250, iron: 150 }, hands: 2, near: 15, rich: 1.5, field: 1.25 } };
export const giftOf = (game) => (!game.mission && GIFT[game.difficulty]) || null;

// ------------------------------------------------------------ with what every kingdom begins, the player and the computer alike
// Besides its hall, a soldier and the houses of its town (js/towns.js): seven villagers, a mill beside the hall, and within `near` tiles of the hall fruit, stone and gold,
// so many pieces of each. The land lays these out farther away on wide maps: then the nearest pieces are moved in, so that nobody has more than before.
export const START = { hands: 7, near: 9.5, goods: { berry: 6, stone: 4, iron: 4 } };
// How many steps it is on foot from i, j to every tile near it; for the side `who` its own gates are open.
export function onFoot(map, i0, j0, most = 26, who = -1) {
  const steps = new Map([[map.idx(i0, j0), 0]]), row = [[i0, j0]];
  for (let q = 0; q < row.length; q++) { const [i, j] = row[q], n = steps.get(map.idx(i, j)) + 1; if (n < most) for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = map.idx(i + a, j + b); if (map.inside(i + a, j + b) && !steps.has(k) && map.passable(i + a, j + b, who)) { steps.set(k, n); row.push([i + a, j + b]); } } }
  return steps;
}
// Gold and stone are never hidden: the trees that would stand before them, seen from where the player looks, were never there. Once, when a new match is laid out.
const BEFORE = [[1, 0], [0, 1], [1, 1], [1, 2], [2, 1], [2, 2], [3, 3]];
export function unveil(game) {
  const map = game.map, was = game.mission ? null : woods(game); let n = 0;
  for (const o of game.ents) if (o.kind === 'node' && (o.type === 'iron' || o.type === 'stone')) for (const [a, b] of BEFORE) {
    const e = map.inside(o.tx + a, o.ty + b) && game.byId.get(map.occ[map.idx(o.tx + a, o.ty + b)]); if (e && e.type === 'tree' && !e.dead) { game.stand(e, false); e.dead = true; game.byId.delete(e.id); n++; }
  }
  if (was) n += even(game, was);
  if (n) game.ents = game.ents.filter((e) => !(e.dead && e.type === 'tree'));
}
// Nobody loses more wood near his hall than the others by it: whoever kept more gives up as many trees, the ones farthest out in each ring, until the woods differ by no more than a tenth. A few trees more or less do not matter and are left.
const RINGS = [14, 20], woods = (game) => game.map.starts.slice(0, game.players.length).map((s) => RINGS.map((r) => game.ents.filter((e) => e.type === 'tree' && !e.dead && Math.hypot(e.x - s.x, e.y - s.y) < r).length));
function even(game, was) {
  let n = 0;
  for (let k = 0; k < RINGS.length; k++) {
    const now = woods(game), lost = now.map((w, p) => was[p][k] - w[k]), most = Math.max(...lost);
    now.forEach((w, p) => {
      const s = game.map.starts[p], d = (e) => Math.hypot(e.x - s.x, e.y - s.y); let give = Math.min(most - lost[p], w[k] - Math.ceil(1.1 * Math.min(...now.map((q) => q[k])))); if (give <= 0) return;
      for (const e of game.ents.filter((t) => t.type === 'tree' && !t.dead && d(t) < RINGS[k] && d(t) >= (RINGS[k - 1] || 0)).sort((a, b) => d(b) - d(a) || a.id - b.id).slice(0, give)) { game.stand(e, false); e.dead = true; game.byId.delete(e.id); n++; }
    });
  }
  return n;
}
// Tells how much of the two tiles by two whose middle is x, y stands behind trees and houses, which would hide it: 0 to 3.
export function cover(game) {
  const map = game.map, tall = new Set(); for (const e of game.ents) if (e.type === 'tree') tall.add(map.idx(e.tx, e.ty)); else if (e.kind === 'building') for (let k = 0, z = e.def.size || 2; k < z * z; k++) tall.add(map.idx(e.tx + k % z, e.ty + Math.floor(k / z)));
  return (x, y) => { let n = 0; for (let k = 0; k < 3; k++) for (const [a, b] of [[0, 0], [1, 0], [0, 1]]) if (tall.has(map.idx(x + k + a, y + k + b))) n += (3 - k) / 6; return n; };
}
// Called once for each side p when a new open match is laid out, after its hall, four villagers and houses stand; s: its place in map.starts.
export function outfit(game, p, s) {
  const map = game.map, town = map.land.towns && map.land.towns[p], hall = { x: s.x, y: s.y + 0.5 }, far = (e) => Math.hypot(e.x - hall.x, e.y - hall.y);
  const steps = onFoot(map, s.x - 1, s.y + 5), hid = cover(game); // on foot from the gateway
  // Two by two tiles near the hall: free ground with a lane round it, reached on foot without a long way round, not before the gateway, not hidden behind the hall, not on a street.
  // worth: the less the better. strict 0: a street and a narrow place will do.
  const spot = (worth, from, to) => {
    const R = Math.ceil(to) + 1;
    for (const strict of [2, 1, 0]) {
      let best = null, low = 1e9;
      for (let j = s.y - R; j <= s.y + R; j++) for (let i = s.x - R; i <= s.x + R; i++) {
        const x = i + 1 - hall.x, y = j + 1 - hall.y, d = Math.hypot(x, y), lane = strict ? 1 : 0;
        if (d < from || d > to || !map.areaFree(i - lane, j - lane, 2 + 2 * lane)) continue;
        if (game.ents.some((e) => e.kind === 'unit' && Math.abs(e.x - i - 1) < 1.6 && Math.abs(e.y - j - 1) < 1.6)) continue; // nobody is built in
        if ((y > 0 && y < 10 && Math.abs(x) < 4.5) || (x + y < 0 && Math.abs(x - y) < 6)) continue;
        if (map.steep && [0, 1, 2, 3].some((k) => map.steep[map.idx(i + (k & 1), j + (k >> 1))])) continue;
        if (![[0, -1], [1, -1], [0, 2], [1, 2], [-1, 0], [-1, 1], [2, 0], [2, 1]].some(([a, b]) => steps.get(map.idx(i + a, j + b)) <= d * 1.42 + (strict ? 9 : 14))) continue;
        if (strict > 1 && town && town.worth('mill', i, j, 2, Object.assign([], { fields: [], towers: [] }), 1) === null) continue;
        const v = worth(i + 1, j + 1, d); if (v < low) { low = v; best = [i, j]; }
      }
      if (best) return best;
    }
    return null;
  };
  const nodes = (type) => game.ents.filter((e) => e.kind === 'node' && e.type === type && !e.dead).sort((a, b) => far(a) - far(b));
  // the mill, close to the fruit
  const fruit = nodes('berry')[0] || hall, at = spot((x, y, d) => d * 0.6 + Math.hypot(x - fruit.x, y - fruit.y) * 0.6 + (map.areaFree(x - 3, y - 3, 6) ? 0 : 1.5) + hid(x, y) * 9, 5, 8) || spot((x, y, d) => d, 5, 12);
  if (at) game.addBuilding('mill', p, at[0], at[1], true);
  const gate = (e) => e.y > s.y + 3.5 && e.y < s.y + 7.5 && Math.abs(e.x - s.x) < 2.5 ? 1 : 0;
  // fruit, stone and gold: what lies farther away than `near` comes closer, on the side where it lay
  for (const [type, want] of map.land.own ? [] : Object.entries(START.goods)) { // on an own map they stay where its maker put them
    const good = (e) => far(e) <= START.near + 0.7 && !gate(e), all = nodes(type), have = all.filter(good).length, rest = all.filter((e) => !good(e)).sort((a, b) => gate(b) - gate(a)); if (have >= want && !(rest[0] && gate(rest[0]))) continue; // what stands before the gateway goes first
    const c = rest[0] || { x: hall.x + 1, y: hall.y + (type === 'iron' ? -1 : 1) }, a = Math.atan2(c.y - hall.y, c.x - hall.x), gone = new Set();
    const rocks = Object.keys(START.goods).filter((k) => k !== type).flatMap((k) => nodes(k).filter((e) => far(e) < 14)); // not a single heap with the others
    for (let left = Math.max(want - have, rest.filter(gate).length), m = 0; left > 0; left -= 4) {
      const q = spot((x, y, d) => { const t = Math.abs(Math.atan2(Math.sin(Math.atan2(y - hall.y, x - hall.x) - a), Math.cos(Math.atan2(y - hall.y, x - hall.x) - a))); return Math.abs(d - 8) + t * 2.2 + (rocks.some((e) => Math.hypot(e.x - x, e.y - y) < 4.2) ? 4 : 0) + hid(x, y) * 3; }, 6.5, START.near); if (!q) break;
      for (let k = 0; k < Math.min(4, left); k++) { const old = rest[m++]; if (old && far(old) < 26) { game.kill(old); game.byId.delete(old.id); gone.add(old); } game.addNode(type, q[0] + (k & 1), q[1] + (k >> 1)); }
    }
    if (gone.size) game.ents = game.ents.filter((e) => !gone.has(e));
  }
  // whoever was put into a fruit grove by the land stands beside it
  for (const u of game.ents) if (u.kind === 'unit' && u.owner === p && !map.passableAt(u.x, u.y, p)) { const q = map.nearestPassable(Math.floor(u.x), Math.floor(u.y), 6); if (q) { u.x = u.px = q[0] + 0.5; u.y = u.py = q[1] + 0.5; } }
  // the other villagers, beside the first four
  let n = game.ents.filter((e) => e.type === 'villager' && e.owner === p).length;
  for (const [i, j] of [[4, 3], [1, 5], [-2, 5], [4, 5], [2, 5], [5, 1], [5, 3], [-3, 5], [0, 6]]) if (n < START.hands && map.passable(s.x + i, s.y + j)) { game.addUnit('villager', p, s.x + i + 0.5, s.y + j + 0.5).dir = [3, 1, 2][n % 3]; n++; }
}

// Called for every game, new or loaded: what holds for the whole match.
export function level(game) { const gift = giftOf(game); if (gift) game.players[0].field = gift.field; }
// Called once, when a new open match is laid out, after the halls stand and before the animals come.
export function ease(game, herds = true) {
  const gift = giftOf(game); if (!gift) return;
  const map = game.map, s = map.starts[0], p = game.players[0], far = (e) => Math.hypot(e.x - s.x, e.y - s.y);
  for (const r in gift.stock) p.res[r] += gift.stock[r] - START_RES[r];
  for (const e of game.ents) if (e.kind === 'node' && e.type !== 'tree' && far(e) < gift.near) e.amount = Math.round(e.amount * gift.rich);
  // a free tile with free ground all round, not behind the tall hall (there: smaller x and y), nearest to d tiles from it at the angle a
  const spot = (d, a, room = 1) => {
    for (let r = 0; r < 5; r += 0.5) for (const t of [0, 0.3, -0.3, 0.6, -0.6, 0.9, -0.9]) for (const q of r ? [d + r, d - r] : [d]) {
      const i = Math.round(s.x + Math.cos(a + t) * q), j = Math.round(s.y + Math.sin(a + t) * q);
      if (q >= 6 && map.areaFree(i - room, j - room, 1 + 2 * room) && map.passable(i, j) && !(room && game.ents.some((e) => e.kind === 'unit' && Math.abs(e.x - i - 0.5) < 1 && Math.abs(e.y - j - 0.5) < 1))) return [i, j];
    }
    return null;
  };
  // the new rock stands on the way to the nearest rocks of its kind, so that whoever has used it up walks on to them by himself
  const rock = (type, d, a) => {
    const next = game.ents.filter((e) => e.kind === 'node' && e.type === type && far(e) < 26).sort((p, q) => far(p) - far(q))[0], at = spot(d, next ? Math.atan2(next.y - s.y, next.x - s.x) : a);
    if (at) game.addNode(type, at[0], at[1]).amount *= gift.rich;
  };
  rock('iron', 7.5, 0.35); rock('stone', 7.5, 1.25);
  for (let k = 0; k < gift.hands; k++) { const at = spot(6, [-0.45, 2.0][k % 2] + k * 0.1, 0); if (at) game.addUnit('villager', 0, at[0] + 0.5, at[1] + 0.5).dir = 3; }
  const at = herds && spot(11, 0.8, 1), herd = game.nextId;
  if (at) ['chital', 'hind', 'hind', 'hind'].forEach((type, n) => game.herds.add(type, at[0] + 0.5 + (n % 2) * 0.9, at[1] + 0.5 + (n >> 1) * 0.9, herd, at[0] + 0.5, at[1] + 0.5));
}
// Called after ease(): none of the player's people begins an open match behind a house or a tree. Whoever would takes the nearest open place from which a way leads to the hall: a clearing among trees may be shut on all sides.
export function inSight(game) {
  const map = game.map, own = game.ents.filter((e) => e.kind === 'unit' && e.owner === 0), s = map.starts[0], steps = onFoot(map, s.x - 1, s.y + 5, 60, 0);
  for (const u of own) {
    const x = Math.floor(u.x), y = Math.floor(u.y); if (!game.veiled(x, y)) continue; let best = null, low = 1e9;
    for (let j = y - 9; j <= y + 9; j++) for (let i = x - 9; i <= x + 9; i++) {
      const d = Math.hypot(i - x, j - y); if (d >= low || !map.inside(i, j) || !map.passable(i, j) || !steps.has(map.idx(i, j)) || map.occ[map.idx(i, j)] || game.veiled(i, j) || own.some((v) => v !== u && Math.hypot(v.x - i - 0.5, v.y - j - 0.5) < 0.9)) continue;
      low = d; best = [i + 0.5, j + 0.5];
    }
    if (best) { [u.x, u.y] = best; u.px = u.x; u.py = u.y; }
  }
}

// ------------------------------------------------------------ the same for a battle of the campaigns that begins with a hall or a camp and at least HANDS villagers
// A mill beside it, and within `near` tiles of it fruit, stone and gold. Nothing is added: what lies farther away is moved in. One rule for all battles; a battle names nothing.
// Never on a road, before a gate, close to a wall, on a place that the land names or shows (marks, sights), where somebody stands, or near the enemy.
export const HOME = { hands: 6, near: 11.5, goods: { berry: 6, stone: 4, iron: 4 } };
export function homestead(game, hands, keep = []) {
  const map = game.map, L = map.land, folk = game.ents.filter((e) => e.type === 'villager' && e.owner === 0 && !e.dead); if (hands < HOME.hands || !folk.length) return;
  const gap = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), hall = game.ents.filter((e) => (e.type === 'town' || e.type === 'camp') && e.owner === 0 && !e.dead && !e.fled).sort((a, b) => gap(a, folk[0]) - gap(b, folk[0]))[0]; if (!hall) return;
  const W = hall.w || hall.size, H = hall.h || hall.size, front = map.nearestPassable(Math.floor(hall.x), hall.ty + H, 6), far = (e) => gap(e, hall); if (!front) return;
  const steps = onFoot(map, front[0], front[1], 30), out = onFoot(map, front[0], front[1], 26, 0), hid = cover(game), foes = game.ents.filter((e) => e.owner === 1 && !e.dead && !e.fled && far(e) < 45);
  const spots = [...Object.values(L.marks || {}).map((p) => [p[0], p[1], 3.5]), ...(L.sights || []).map((p) => [p[1], p[2], 2.5])].map(([x, y, r]) => ({ x: x + map.off, y: y + map.off, r })).concat(keep, game.ents.filter((e) => e.kind === 'building' && (e.def.door || e.def.line)).map((e) => ({ x: e.x, y: e.y, r: e.def.door ? 5 : 2.5 }))).filter((p) => Number.isFinite(p.x + p.y) && far(p) > 5);
  const ways = (L.roads || []).flatMap((w) => { const l = (w.line || w).filter((p) => Array.isArray(p)); return l.slice(1).map((q, k) => [l[k][0] + map.off, l[k][1] + map.off, q[0] + map.off, q[1] + map.off]); });
  const offWay = (x, y, [a, b, c, d]) => { const l = (c - a) ** 2 + (d - b) ** 2 || 1, t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / l)); return Math.hypot(x - a - t * (c - a), y - b - t * (d - b)); };
  const spot = (worth, from, to) => {
    const R = Math.ceil(to) + 1, hx = Math.floor(hall.x), hy = Math.floor(hall.y);
    for (const lane of [1, 0]) {
      let best = null, low = 1e9;
      for (let j = hy - R; j <= hy + R; j++) for (let i = hx - R; i <= hx + R; i++) {
        const p = { x: i + 1, y: j + 1 }, x = p.x - hall.x, y = p.y - hall.y, d = Math.hypot(x, y); if (d < from || d > to || !map.areaFree(i - lane, j - lane, 2 + 2 * lane)) continue;
        if ((y > 0 && y < H / 2 + 6 && Math.abs(x) < W / 2 + 1) || (x + y < 0 && Math.abs(x - y) < W)) continue; // before the door, or behind the hall
        if (map.steep && [0, 1, 2, 3].some((k) => map.steep[map.idx(i + (k & 1), j + (k >> 1))])) continue;
        if (![[0, -1], [1, -1], [0, 2], [1, 2], [-1, 0], [-1, 1], [2, 0], [2, 1]].some(([a, b]) => steps.get(map.idx(i + a, j + b)) <= d * 1.42 + (lane ? 9 : 14))) continue;
        if (ways.some((w) => offWay(p.x, p.y, w) < 2.6) || spots.some((q) => gap(p, q) < q.r) || foes.some((e) => gap(p, e) < 14) || game.ents.some((e) => e.kind === 'unit' && Math.abs(e.x - p.x) < 1.6 && Math.abs(e.y - p.y) < 1.6)) continue;
        const v = worth(p.x, p.y, d) + (L.keep && L.keep(p.x - map.off, p.y - map.off) ? 3 : 0); if (v < low) { low = v; best = [i, j]; }
      }
      if (best) return best;
    }
    return null;
  };
  const nodes = (type) => game.ents.filter((e) => e.kind === 'node' && e.type === type && !e.dead).sort((a, b) => far(a) - far(b)), know = (x, y) => { const N = map.size, seen = game.players[0].explored; for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) if (map.inside(x + a, y + b)) seen[(y + b) * N + x + a] = 1; };
  if (!game.ents.some((e) => e.type === 'mill' && e.owner === 0 && !e.dead)) {
    const fruit = nodes('berry')[0], f = fruit && far(fruit) < 16 ? fruit : hall, at = spot((x, y, d) => d * 0.6 + Math.hypot(x - f.x, y - f.y) * 0.6 + hid(x, y) * 9, W / 2 + 2, 9) || spot((x, y, d) => d, W / 2 + 2, 14);
    if (at) { game.addBuilding('mill', 0, at[0], at[1], true).seen = true; know(...at); }
  }
  for (const [type, want] of Object.entries(HOME.goods)) {
    const all = nodes(type), free = all.filter((e) => far(e) <= HOME.near + 0.7 && [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => out.has(map.idx(e.tx + a, e.ty + b)))), near = all.filter((e) => far(e) <= HOME.near + 0.7 && free.some((q) => gap(e, q) < 2.3)), have = near.length, rest = all.filter((e) => !near.includes(e) && !foes.some((q) => gap(q, e) < 12)), gone = new Set(); if (have >= want || !rest.length) continue;
    const a = Math.atan2(rest[0].y - hall.y, rest[0].x - hall.x), others = Object.keys(HOME.goods).filter((k) => k !== type).flatMap((k) => nodes(k).filter((e) => far(e) < 16));
    for (let left = Math.min(want - have, rest.length), m = 0; left > 0; left -= 4) {
      const worth = (x, y, d) => { const t = Math.atan2(y - hall.y, x - hall.x) - a; return Math.abs(d - W / 2 - 5.5) + Math.abs(Math.atan2(Math.sin(t), Math.cos(t))) * 2.2 + (others.some((e) => Math.hypot(e.x - x, e.y - y) < 4.2) ? 4 : 0) + hid(x, y) * 3; }, q = spot(worth, W / 2 + 3, HOME.near) || spot(worth, W / 2 + 3, HOME.near + 3); if (!q) break; // a crowded fort: a little farther
      for (let k = 0; k < Math.min(4, left); k++) { const old = rest[m++]; game.kill(old); game.byId.delete(old.id); gone.add(old); game.addNode(type, q[0] + (k & 1), q[1] + (k >> 1)); } know(...q);
    }
    if (gone.size) game.ents = game.ents.filter((e) => !gone.has(e));
  }
}

// ------------------------------------------------------------ for the battles of the campaigns that begin with villagers and a small guard (the start kit)
// One rule for all of them, so that no battle needs its own three numbers. Nothing here is used by a battle until its start kit asks for it.
// stock: times the goods the battle gives at the start. quiet: times the seconds before the enemy first comes, and between his marches.
// force: times the size of what he sends. hands: villagers more or fewer than the battle names.
export const RULES = {
  easy: { stock: 1.5, quiet: 1.4, force: 0.75, hands: 2 },
  standard: { stock: 1, quiet: 1, force: 1, hands: 0 },
  hard: { stock: 0.8, quiet: 0.75, force: 1.2, hands: 0 },
};
export const rulesOf = (game) => RULES[game && game.difficulty] || RULES.standard;
// The goods of a start, by level: stockOf(game, { food: 300, wood: 200 }) gives 450 and 300 on Easy, 240 and 160 on Hard; rounded to tens.
export const stockOf = (game, base) => Object.fromEntries(Object.entries(base).map(([r, v]) => [r, Math.round(v * rulesOf(game).stock / 10) * 10]));
// When something of the enemy is due that the battle sets at `seconds` on Medium, and how many men a party of `n` has on this level (never fewer than one).
export const quietOf = (game, seconds) => Math.round(seconds * rulesOf(game).quiet);
export const forceOf = (game, n) => Math.max(1, Math.round(n * rulesOf(game).force));
// Called once, when a battle is laid out: nobody begins inside a house that stands where he was put. Whoever does stands beside it, each on a place of his own, the nearest first.
export function outdoors(game) {
  const map = game.map, at = (u) => map.idx(Math.floor(u.x), Math.floor(u.y)), taken = new Set(), shut = (u) => { const b = game.byId.get(map.occ[at(u)]); return b && b.kind === 'building' && !b.dead && !b.def.walkable && !b.def.door && map.block[at(u)]; };
  for (const u of game.ents) {
    if (u.kind !== 'unit' || u.dead || u.def.boat || u.up || u.on || u.housed || !shut(u)) continue;
    let best = null, low = 1e9; const X = Math.floor(u.x), Y = Math.floor(u.y);
    for (let j = Y - 9; j <= Y + 9; j++) for (let i = X - 9; i <= X + 9; i++) { const d = Math.hypot(i - X, j - Y); if (d < low && map.inside(i, j) && !taken.has(map.idx(i, j)) && map.passable(i, j, u.owner) && !map.occ[map.idx(i, j)]) { low = d; best = [i, j]; } }
    if (best) { taken.add(map.idx(...best)); u.x = u.px = best[0] + 0.5; u.y = u.py = best[1] + 0.5; }
  }
}
