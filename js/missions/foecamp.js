// THE ENEMY'S CAMP. The owner's rule (27 December 2026): the enemy has a home too, with a main house, houses, workers and a guard. Every battle with a village opening
// (js/missions/village.js) gets one, in the wide country on his side of the field. The battle can be won as it is written, and in two more ways:
//   their king: the leader of the enemy is badly wounded and carried away;      their home: the main house has fallen and nobody of the camp is left, neither guard nor worker. Then the enemy gives up.
// People of the camp carry base: 1. The kit's mine() and soldiers() leave them out, so that no battle counts them, sends them about or waits for them.
//
//   village: { foe..., camp: { at: [x, y],    where the main house stands, on the 72-tile square (default: the land's own `foe: [x, y]`, else an open place is looked for)
//                              hall: 'town',  or 'camp' (default 'town': the main house must be easily known); 'own': the hall the battle has given the enemy already
//                              guard: 12,     how many men on Medium
//                              men: ['spearman', 'archer'],   of what kind (default: as those who stand on the field)
//                              king: ['alexander'],           whose fall ends the battle (default: every leader of the enemy who has been seen; []: nobody's)
//                              name: 'the camp of the Mughal army' } }          camp: false: no camp
import { O, put, raise, say, guard } from './kit.js';
import { UNITS } from '../data.js';

const GUARD = 12, CREW = 8, SHARE = { easy: 0.6, standard: 1, hard: 1.4 }, STOCK = { easy: 3, standard: 6, hard: 10 }, HARDY = { easy: 1.6, standard: 2, hard: 2.4 }, AGAIN = { easy: 90, standard: 60, hard: 45 }; // men, workers; seconds until the main house has trained a new man; STOCK: for how many of them there are goods in store at the start, the workers bring more
const PLAN = [['house', 6, -4], ['house', 6, 0], ['house', 6, 4], ['house', -2, 7], ['house', 2, 7], ['storehouse', -7, 1], ['tower', 9, 8]]; // beside the main house
const ping = (g, at) => g.events.push({ type: 'land', x: at.x, y: at.y });
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const list = (g) => g.ents.filter((e) => e.base && !e.dead && !e.fled);

// FROM: tiles from the player's hall at the least; R: room round it; clear: from anybody of the player's.
// Open level ground on the enemy's side, far from the player's people, to which a way leads.
function place(g, home, FROM = 55, R = 8, clear = 42) {
  const map = g.map, mine = g.ents.filter((e) => e.owner === 0 && !e.dead && (e.kind === 'unit' || (e.kind === 'building' && !e.def.line))), foes = g.ents.filter((e) => e.owner === 1 && !e.dead && !e.def.passive), s = map.starts[1];
  const f = foes.length ? { x: foes.reduce((n, e) => n + e.x, 0) / foes.length, y: foes.reduce((n, e) => n + e.y, 0) / foes.length } : s || { x: map.size - home.x, y: map.size - home.y }, all = [];
  const L = map.land, apart = [...Object.values(L.marks || {}), ...(L.sights || []).map((p) => [p[1], p[2]])].filter((p) => Number.isFinite(p[0] + p[1])).map((p) => ({ x: p[0] + map.off, y: p[1] + map.off }));
  for (let y = R; y < map.size - R; y += 3) for (let x = R; x < map.size - R; x += 3) {
    if (!map.inside(x, y) || !map.passable(x, y)) continue; const c = { x, y }, d = far(c, home); if (d < FROM || mine.some((e) => far(e, c) < clear)) continue;
    let free = 0, n = 0, gone = false; for (let b = -R; b <= R && !gone; b += 2) for (let a = -R; a <= R; a += 2) { if (!map.inside(x + a, y + b)) { gone = true; break; } const i = map.idx(x + a, y + b); n++; if (map.passable(x + a, y + b) && !(map.steep && map.steep[i]) && !map.occ[i]) free++; }
    if (gone || free < n * 0.8) continue;
    all.push([free / n * 24 - far(c, f) * 0.45 - Math.max(0, d - 100) * 0.4 - (apart.some((p) => far(p, c) < 7) ? 8 : 0), c]);
  }
  all.sort((a, b) => b[0] - a[0]);
  const tried = []; for (const [, c] of all) { if (tried.some((q) => far(q, c) < 9)) continue; tried.push(c); if (tried.length > 14) break; map.findPath(home.x, home.y, { x: c.x + 0.5, y: c.y + 0.5 }); if (map.reached) return c; }
  return null;
}

export function pitch(g, K, home) { // home: the player's hall
  const C = K.camp; if (C === false || !home) return; const map = g.map, own = C?.hall === 'own' && g.ents.find((e) => e.kind === 'building' && e.owner === 1 && e.type === 'town' && !e.dead), named = C?.at || map.land.foe;
  const at = own ? { x: own.x, y: own.y } : named ? { x: O + named[0], y: O + named[1] } : place(g, home) || place(g, home, 42, 6, 30); if (!at) return;
  const type = C?.hall && C.hall !== 'own' ? C.hall : 'town', kinds = C?.men || [...new Set(g.ents.filter((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.def.hero && !e.def.unarmed && !e.def.boat && ['inf', 'archer'].includes(e.def.cls)).map((e) => e.type))].slice(0, 3);
  const hall = own || raise(g, type, 1, Math.round(at.x) - 2, Math.round(at.y) - 2); if (!hall) return; const mark = (e) => { if (e) e.base = 1; return e; }; mark(hall);
  if (!own) for (const [t, dx, dy] of PLAN) mark(raise(g, t, 1, Math.round(at.x) + dx, Math.round(at.y) + dy));
  const door = { x: hall.x, y: hall.y + (hall.h || hall.size || 4) / 2 + 2 };
  for (const u of put(g, 'villager', 1, door.x + 1, door.y + 1, CREW, 4)) mark(u);
  const n = Math.max(3, Math.round((C?.guard ?? GUARD) * (SHARE[g.difficulty] || 1))), men = kinds.length ? kinds : ['spearman', 'archer'];
  for (let k = 0; k < n; k++) { const a = k / n * 6.283, [u] = put(g, men[k % men.length], 1, door.x + Math.cos(a) * 5, door.y + 1 + Math.sin(a) * 4); if (u) { mark(u); u.post = { x: u.x, y: u.y }; } }
  g.task.foe = { hall: hall.id, at: { x: door.x, y: door.y }, n, men, new: 0, stock: STOCK[g.difficulty] || 6, kings: [], found: 0, name: C?.name || 'their camp' };
}

const KING = (g, K) => { const F = g.task.foe, one = K.camp && K.camp.king; if (one) return one; return F ? F.kings : []; };
export const kingOf = (g, K) => KING(g, K).filter((t) => !(g.task.hauled || []).includes(t)).map((t) => UNITS[t]?.name).filter(Boolean);

// Once a second. begun: the time of building is over.
export function tend(g, K, begun, left) {
  const F = g.task.foe; if (!F) return;
  for (const e of g.active) if (e.kind === 'unit' && e.owner === 1 && e.def.hero && !e.dead && !e.fled && !F.kings.includes(e.type)) F.kings.push(e.type);
  for (const e of g.active) if (e.kind === 'unit' && e.owner === 1 && e.def.hero && !e.dead && !e.hardy && KING(g, K).includes(e.type)) { const k = HARDY[g.difficulty] || 2; e.hardy = 1; e.maxHp = Math.round(e.maxHp * k); e.hp = Math.round(e.hp * k); } // with his fall the battle is won: he does not fall in the first minute
  const all = list(g), hall = g.byId.get(F.hall), stands = hall && !hall.dead, crew = all.filter((e) => e.type === 'villager'), men = all.filter((e) => e.kind === 'unit' && e.type !== 'villager');
  if (!F.found && (begun || left < K.half)) { // the scouts are back
    F.found = 1; const N = g.map.size, X = Math.floor(F.at.x), Y = Math.floor(F.at.y), seen = g.players[0].explored; for (let j = -9; j <= 9; j++) for (let i = -9; i <= 9; i++) if (g.map.inside(X + i, Y + j) && i * i + j * j < 86) seen[(Y + j) * N + X + i] = 1;
    for (const e of all) if (e.kind === 'building') e.seen = true; ping(g, F.at); say(g, `The scouts have found ${F.name}. If its main house falls and its people are beaten, the enemy gives up.`, false, F.at);
  }
  for (const u of crew) if (!u.order) { const n = g.ents.filter((e) => e.kind === 'node' && !e.dead && !e.def?.wet && far(e, F.at) < 22).sort((a, b) => far(a, u) - far(b, u))[u.id % 5]; if (n) g.cmdGather([u], n); }
  guard(g, men, 12);
  F.stock = (F.stock ?? 0) + crew.length / CREW / (AGAIN[g.difficulty] || 60); // all the workers together bring in as much as is trained; when they are gone, only what lies in store is left
  if (begun && stands && F.stock >= 1 && men.length < F.n && !men.concat(hall).some((e) => g.time - (e.lastHit ?? -99) < 10)) { F.new++; if (F.new >= (AGAIN[g.difficulty] || 60)) { F.new = 0; F.stock--; const [u] = put(g, F.men[g.nextId % F.men.length], 1, F.at.x, F.at.y); if (u) { u.base = 1; u.post = { x: u.x, y: u.y }; } } }
  if (!stands && !F.down) { F.down = 1; say(g, men.length ? 'Their main house has fallen. The guard still fights!' : crew.length ? 'Their main house has fallen. Only the workers are left.' : 'Their main house has fallen.', false, F.at); }
  if (F.down && Math.floor(g.time) % 8 === 0) { const u = all.find((e) => e.kind === 'unit'); if (u) ping(g, u); } // a ring shows where one of the last is
}
export function yields(g, K) { // 'king', 'camp' or nothing
  const F = g.task.foe; if (!F) return ''; const kings = KING(g, K), down = g.task.hauled || []; if (kings.length && kings.every((t) => down.includes(t))) return 'king';
  return F.down && !list(g).some((e) => e.kind === 'unit') ? 'camp' : ''; // the owner's rule: the main house and everybody of the camp
}
export function wayOut(g, K) { // the line under the goals
  const F = g.task.foe; if (!F) return null; const names = kingOf(g, K), left = F.down ? list(g).filter((e) => e.kind === 'unit').length : 0, house = F.down ? `nobody of their camp is left (${left} still there)` : 'their main house falls and nobody of their camp is left';
  return `They give up when ${names.length ? `${names.length > 1 ? `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]} are` : `${names[0]} is`} badly wounded, or when ` : ''}${house}`;
}
export function giveUp(g, K) { // the words of the last page
  const by = g.task.yield, names = KING(g, K).map((t) => UNITS[t]?.name).filter(Boolean);
  return by === 'king' ? ['The enemy gives up', `${names.length > 1 ? `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]} were` : `${names[0]} was`} badly wounded and carried away. The army did not fight on without its leader.`]
    : ['The enemy gives up', 'The main house had fallen, and nobody of the camp was left to fight or to work. The enemy had no home left in this country, and the fighting ended.'];
}
