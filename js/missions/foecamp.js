// THE ENEMY'S CAMP. The owner's rule (27 December 2026): the enemy has a home too, with a main house, houses, workers and a guard. Every battle with a village opening
// (js/missions/village.js) gets one, in the wide country on his side of the field. The battle can be won as it is written, and in two more ways:
//   their king: the leader of the enemy is badly wounded and carried away;      their home: the main house has fallen and nobody of the camp is left, neither guard nor worker. Then the enemy gives up.
// People of the camp carry base: 1. The kit's mine() and soldiers() leave them out, so that no battle counts them, sends them about or waits for them.
//
//   village: { foe..., camp: { at: [x, y],    where the main house stands, on the 72-tile square (default: the land's own `foe: [x, y]`, else an open place is looked for)
//                              hall: 'town',  or 'camp' (default 'town': the main house must be easily known); 'own': the hall the battle has given the enemy already
//                              guard: 16,     how many men on Medium
//                              men: ['spearman', 'archer'],   of what kind (default: as those who stand on the field)
//                              king: ['alexander'],           whose fall ends the battle (default: every leader of the enemy who has been seen; []: nobody's)
//                              weakens: 1,    under attack it gets weaker (js/missions/worn_camp.js)
//                              name: 'the camp of the Mughal army' } }          camp: false: no camp
import { O, put, raise, say, guard, hallName, roofOf } from './kit.js';
import { UNITS, BUILDINGS } from '../data.js';
import { grow, pace, gate } from './foevillage.js';
import { weakens, held, press, room, lineOf, SMALLER } from './worn_camp.js';

const GUARD = 16, CREW = 8, SHARE = { easy: 0.6, standard: 1, hard: 1.4 }, STOCK = { easy: 3, standard: 6, hard: 10 }, HARDY = { easy: 1.6, standard: 2, hard: 2.4 }, AGAIN = { easy: 90, standard: 60, hard: 45 }; // men, workers; seconds until the main house has trained a new man; STOCK: for how many of them there are goods in store at the start, the workers bring more
// Six camps. Each has the same five houses, one storehouse and one tower beside the main house; only where they stand, what lies between them and (tents) how they look differ.
// h: the houses, s: the store, t: the tower: the middle of each, in tiles from the middle of the main house. d: scenery, only for the eye (js/render.js). The door of the main house is at the +y side.
// tents: the houses are drawn as tents; lord: which of them is the commander's, mess: which the mess tent. All of a picture only: for the rules they stay houses.
export const LAYOUTS = {
  // tents in a ring, fires and fodder within
  riders: { tents: 1, lord: 2, mess: 3, h: [[-7.5, 0], [-6, -6], [0, -8.5], [6, -6], [7.5, 0]], s: [-9, 6], t: [9, 8], d: [['horseline', -5.5, -3], ['horseline', 5.5, -3], ['haystack', -3.5, -5.5], ['haystack', 3.5, -5.5], ['cookplace', -5, 2.5], ['cookplace', 5, 2.5], ['armsrack', -5, 5.5], ['armsrack', 5, 5.5], ['campbales', -10.5, 2]] },
  // one long side of houses, the carts drawn up in a line across from it
  road: { tents: 1, lord: 0, mess: 4, h: [[6, -9.5], [6, -6], [6, -3], [6, 0], [6, 3]], s: [-7, 1], t: [-7, -9], d: [['cart', -6, -7.5], ['horseline', -6, -4], ['haystack', -8.5, -3], ['cart', -6, 5], ['woodpile', -8, 4], ['cookplace', -5, 3], ['cookplace', -4.5, -8], ['armsrack', -4.5, 6], ['armsrack', 4.5, 6], ['pots', 4, -1.5]] },
  // a crescent of houses close together, their backs to the rock
  height: { turns: 1, tents: 1, lord: 2, mess: 3, h: [[-7, -2], [-6, -6], [0, -8], [6, -6], [7, -2]], s: [-3, -7], t: [9, 8], d: [['woodpile', -4.5, -4], ['woodpile', 3.5, -5], ['cookplace', -5, 1], ['cookplace', 5, 1], ['armsrack', 0, -5], ['armsrack', -8, 2], ['armsrack', 8, 2]] },
  // an old village taken over: two crooked clusters and one house apart, a well on the open side, cattle and hay
  village: { h: [[-6, -6], [-8.5, -3.5], [6, -7], [8.5, -5], [-9, 6]], s: [-3, -8], t: [9, 3], d: [['well', -7, 1.5], ['cow', -9, 1], ['buffalo', 7, -1], ['cow2', 8.5, -0.5], ['haystack', -10.5, -6], ['haystack', 3.5, -8.5], ['woodpile', -7, 8], ['pots', -5, -3.5], ['pots', 5, -5], ['cookplace', -5, 5], ['armsrack', 5, 6]] },
  // a king's camp: a wide straight street of houses that leads to the main house
  square: { tents: 1, lord: 4, mess: 1, h: [[-7, 2], [7, 2], [-7, 6], [7, 6], [0, -7.5]], s: [-7, 10], t: [7, 10], d: [['armsrack', -4.5, 4], ['armsrack', 4.5, 4], ['armsrack', -4.5, 8], ['armsrack', 4.5, 8], ['horseline', -6.5, -4.5], ['haystack', 7, -5], ['cookplace', -5.5, -0.8], ['cookplace', 5.5, -0.8], ['campbales', 0, -5]] },
  // by the water: the stores, bales and carts along the bank, the houses drawn back on both sides
  river: { turns: 1, tents: 1, lord: 4, mess: 2, h: [[-8, -1], [-8, 2.5], [8, -1], [8, 2.5], [-8, 6.5]], s: [0, -7.5], t: [9, -7], d: [['campbales', -5.5, -8], ['campbales', -3.5, -8], ['campbales', 3.5, -8], ['campbales', 5.5, -8], ['cart', -7, -6], ['cart', 4.5, -5], ['cookplace', -5.5, 1], ['woodpile', 5.5, 3], ['armsrack', -5, 6], ['armsrack', 5, 6]] },
};
const RIDERS = new Set(['mughal', 'timurid', 'ghurid', 'lodi', 'seleucid', 'macedon', 'bijapur', 'ahmadnagar', 'gujarat', 'hyderabad', 'bahmani', 'malwa']); // armies that come from far and live in tents
const WHITE = new Set([...RIDERS]), PITCHED = new Set(['horseline', 'cookplace', 'armsrack']); // white canvas for the armies from far, ochre for the rest; these pictures come in both
// Which camp stands in a battle: what the land round it and the enemy allow, and of those one by the battle's name, so that it is always the same one. Gives [name, how often it is turned a quarter].
function choose(g, K, c) {
  if (K.camp?.layout) return [K.camp.layout, 0];
  const map = g.map, N = map.size, foe = g.mission?.flags?.[1], near = (R, test) => { let n = 0, x = 0, y = 0; for (let b = -R; b <= R; b++) for (let a = -R; a <= R; a++) { const i = Math.floor(c.x) + a, j = Math.floor(c.y) + b; if (map.inside(i, j) && test(j * N + i, i, j)) { n++; x += a; y += b; } } return { n, turn: Math.abs(x) > Math.abs(y) ? (x > 0 ? 1 : 3) : y > 0 ? 2 : 0 }; }; // turn: brings the -y side of a layout towards what was found
  const water = near(19, (k) => map.terrain[k] === 2), rock = near(16, (k) => !!map.steep?.[k]), road = (map.land.roads || []).some((l) => l.some((p) => Math.hypot(p[0] + map.off - c.x, p[1] + map.off - c.y) < 11));
  const all = [...(RIDERS.has(foe) ? ['riders', 'riders', 'square'] : ['village', 'square']), ...(water.n > 25 ? ['river', 'river'] : []), ...(rock.n > 40 ? ['height', 'height'] : []), ...(road ? ['road'] : [])];
  let h = 2166136261; for (const ch of String(g.missionId)) h = Math.imul(h ^ ch.charCodeAt(0), 16777619) >>> 0;
  const name = all[(h >>> 7) % all.length]; return [name, name === 'river' ? water.turn : name === 'height' ? rock.turn : 0];
}
function lay(g, K, hall, base = 1) {
  const [name, turn] = choose(g, K, hall), L = LAYOUTS[name], dress = [];
  const at = ([x, y]) => { for (let q = 0; q < turn; q++) [x, y] = [-y, x]; if (Math.abs(x) < 6 && y > 3 && y < 12) y = -y; return { x: hall.x + x, y: hall.y + y }; }; // the way out of the door stays free
  const put1 = (type, p) => { const q = at(p), s = BUILDINGS[type].size; const b = raise(g, type, 1, q.x - s / 2, q.y - s / 2); if (b) b.base = base; return b; };
  const cloth = WHITE.has(g.mission?.flags?.[1]) ? '_white' : '_ochre';
  if (L.tents && hall.type === 'town') hall.pitched = 'tentcourt' + cloth; // the main house too: a royal tent court on the Royal Hall's plot, on the Royal Hall's plot, court and all
  L.h.forEach((p, k) => { const b = put1('house', p); if (b && L.tents) b.pitched = (k === L.lord ? 'tentlord' : k === L.mess ? 'tentmess' : k % 2 ? 'tentsmall2' : 'tentsmall') + cloth; });
  for (const b of [put1('storehouse', L.s), put1('tower', L.t)]) if (b && L.tents) { b.style = 1; b.plain = 1; }
  for (const [what, x, y] of L.d) { const q = at([x, y]); if (g.map.inside(Math.floor(q.x), Math.floor(q.y)) && g.map.passable(Math.floor(q.x), Math.floor(q.y))) dress.push([PITCHED.has(what) ? what + cloth : what, Math.round(q.x * 10) / 10, Math.round(q.y * 10) / 10]); }
  return { name, dress };
}
const ping = (g, at) => g.events.push({ type: 'land', x: at.x, y: at.y });
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const list = (g) => g.ents.filter((e) => e.base === 1 && !e.dead && !e.fled); // base 2 and more: the camps of the war afterwards (js/missions/goon.js)
const EARLY = 480; // whoever comes to the camp in the first eight minutes finds the first of the troops still close by: it is back at once
const NEAR = 24, WIDE = 30, QUIET = 20; // the camp is in danger when six soldiers of the player are so near it and the main house has been struck (many a battle leads past the camp: that alone is no attack); so far out its own men go to meet them; seconds without them until the danger is over

// The camp is attacked: its guard leaves the tents together, and half of the enemy's soldiers who are on the way or waiting turn back to defend it. Until the danger is over they take no orders from the
// battle (called: js/game.js, heeds), but it still counts them as its own; then they go on with what they did. Whoever already fights stays where he is, and so do leaders, guns and machines.
// Troops of his that are out in the country come back as well, one after the other, by the side that is turned away from the player's village. He does not give up as long as one of them is still on the way.
const TROOPS = { easy: 3, standard: 4, hard: 4 }, TROOP = { easy: 6, standard: 11, hard: 14 }, SOON = 40, EACH = 55; // how many, and how many men in each; seconds until the first, and between them
export function back(g, F) {
  const map = g.map, h = g.ents.find((e) => e.owner === 0 && e.kind === 'building' && ['town', 'camp'].includes(e.type) && !e.dead) || { x: map.size / 2, y: map.size / 2 }, w = Math.atan2(F.at.y - h.y, F.at.x - h.x);
  for (const d of [38, 32, 26, 20]) for (const t of [0, 0.5, -0.5, 1, -1, 1.5, -1.5]) { const x = F.at.x + Math.cos(w + t) * d, y = F.at.y + Math.sin(w + t) * d; if (!map.inside(Math.floor(x), Math.floor(y)) || !map.passable(Math.floor(x), Math.floor(y)) || g.ents.some((e) => e.owner === 0 && !e.dead && Math.hypot(e.x - x, e.y - y) < 12)) continue; map.findPath(x, y, { x: F.at.x, y: F.at.y }); if (map.reached) return { x, y }; }
  return F.at;
}
const fights = (g, u) => g.time - (u.lastHit ?? -99) < 5 || (u.order && u.order.t === 'attack');
const orders = (g, us, to) => { g.calling = 1; try { for (const u of us) { const f = to(u); if (!f) continue; if (f.id) { if (!u.order || u.order.t !== 'attack' || u.order.id !== f.id) g.cmdAttack([u], f); } else if (far(u, f) > 7 && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - f.x, u.order.y - f.y) > 6)) g.cmdMove([u], f.x + (u.id % 5) - 2, f.y + (u.id % 4) - 1, true); } } finally { g.calling = 0; } };
const nearest = (u, l) => l.reduce((m, e) => (!m || far(e, u) < far(m, u) ? e : m), null);
// Everybody has marched to the camp and nobody is left at home: said once in a battle, while they are still on the way.
function alone(g, F) {
  const home = g.ents.find((e) => e.kind === 'building' && e.owner === 0 && e.type === 'town' && !e.dead && !e.fled); if (!home) return;
  const army = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && !e.fled && !e.housed && e.type !== 'villager' && !e.def.unarmed), out = army.filter((e) => far(e, F.at) < far(e, home));
  if (army.length > 9 && out.length > army.length * 0.85 && army.filter((e) => far(e, F.at) < NEAR + 16).length > army.length / 3) { F.alone = 1; say(g, 'Nearly all soldiers are on the way to the camp. Leave some men in the village.', false, home); }
}
function defend(g, F, men, begun) {
  const foes = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && !e.fled && !e.housed && e.type !== 'villager' && !e.def.unarmed && far(e, F.at) < WIDE), close = foes.filter((e) => far(e, F.at) < (F.own ? 13 : NEAR)).length, hall = g.byId.get(F.hall), hit = g.time - (hall?.lastHit ?? -99) < 3, came = g.ents.filter((e) => e.called && !e.dead && !e.fled);
  if (begun && close > 5 && (hit || F.alarm)) { if (!F.alarm) say(g, 'The camp of the enemy calls for help. Some of his soldiers turn back to it.', false, F.at); F.alarm = F.until = g.time; if (F.more === undefined) { F.more = TROOPS[g.difficulty] || 4; F.due = g.time + (g.time < EARLY ? 0 : SOON); } }
  if (F.more > 0 && (F.alarm || F.down) && g.time > F.due) { const part = weakens(g) ? SMALLER[(TROOPS[g.difficulty] || 4) - F.more] : 1; F.more--; F.due = g.time + EACH; const at = back(g, F); F.men.forEach((type, k) => { for (const u of put(g, type, 1, at.x, at.y, Math.ceil(((TROOP[g.difficulty] || 11) * part - k) / F.men.length), 4)) { u.base = 1; u.post = { x: F.at.x + (u.id % 7) - 3, y: F.at.y + (u.id % 4) }; } }); say(g, F.more ? (part < 1 ? 'Another troop of the enemy comes back to defend the camp. It is smaller than the last.' : 'A troop of the enemy comes back to defend the camp. More are on the way.') : 'The last troop of the enemy comes back to defend the camp.', true, at); }
  if (!F.alarm) return false;
  if (g.time - F.until > QUIET && !(F.down && F.more > 0)) { F.alarm = 0; for (const u of g.ents) if (u.asked) u.asked = 0; for (const u of came) { u.called = 0; u.order = null; u.path = null; } return false; }
  for (const u of g.ents) { if (u.kind !== 'unit' || u.owner !== 1 || u.base || u.asked || u.dead || u.fled || u.housed || u.type === 'villager' || u.def.hero || u.def.unarmed || u.def.boat || u.def.passive || u.machine || !['inf', 'cav', 'archer'].includes(u.def.cls)) continue; if (fights(g, u)) continue; u.asked = 1; F.turn = (F.turn || 0) + 1; if (F.turn % 2) { u.called = 1; u.order = null; u.path = null; came.push(u); } } // every second one who is free
  orders(g, men, (u) => nearest(u, foes)); orders(g, came, (u) => (far(u, F.at) < WIDE && nearest(u, foes)) || F.at);
  return true;
}
const helpers = (g) => g.ents.filter((e) => e.called && !e.dead && !e.fled && far(e, g.task.foe.at) < 45);

// Is a place inside a fort, or beside an old hall of the enemy that nobody can strike? Two halls side by side, and only one counts: that is not understood.
export const walled = (g, c, near = 24) => { const S = new Set(); for (const e of g.active) { if (e.kind !== 'building' || e.dead) continue; if (e.type === 'town' && e.owner > 0 && e.fled && far(e, c) < near) return true; if (!(e.def.line || e.def.door) || far(e, c) > 60) continue; const dx = e.x - c.x, dy = e.y - c.y; if (Math.abs(dx) < 2.6) S.add(dy > 0 ? 's' : 'n'); if (Math.abs(dy) < 2.6) S.add(dx > 0 ? 'e' : 'w'); } return S.size > 2; }; // a wall in three of four directions: one side may be broken down
// FROM: tiles from the player's hall at the least; R: room round it; clear: from anybody of the player's.
// Open level ground on the enemy's side, far from the player's people, to which a way leads.
function place(g, home, FROM = 55, R = 8, clear = 42, others = [], from = home, level = 0.8, apart0 = 38, afield = false) { // afield: rather not inside a fort or beside an old hall; from: the way is looked for from there. level: how much of the ground must be free. others: camps that stand already, and are kept apart
  const map = g.map, mine = g.active.filter((e) => e.owner === 0 && !e.dead && (e.kind === 'unit' || (e.kind === 'building' && !e.def.line))), foes = g.active.filter((e) => e.owner === 1 && !e.dead && !e.def.passive), s = map.starts[1];
  const f = foes.length ? { x: foes.reduce((n, e) => n + e.x, 0) / foes.length, y: foes.reduce((n, e) => n + e.y, 0) / foes.length } : s || { x: map.size - home.x, y: map.size - home.y }, all = [];
  const L = map.land, apart = [...Object.values(L.marks || {}), ...(L.sights || []).map((p) => [p[1], p[2]])].filter((p) => Number.isFinite(p[0] + p[1])).map((p) => ({ x: p[0] + map.off, y: p[1] + map.off }));
  for (let y = R; y < map.size - R; y += 3) for (let x = R; x < map.size - R; x += 3) {
    if (!map.inside(x, y) || !map.passable(x, y)) continue; const c = { x, y }, d = far(c, home); if (d < FROM || others.some((o) => far(o, c) < apart0) || mine.some((e) => far(e, c) < clear)) continue;
    let free = 0, n = 0, gone = false; for (let b = -R; b <= R && !gone; b += 2) for (let a = -R; a <= R; a += 2) { if (!map.inside(x + a, y + b)) { gone = true; break; } const i = map.idx(x + a, y + b); n++; if (map.passable(x + a, y + b) && !(map.steep && map.steep[i]) && !map.occ[i]) free++; }
    if (gone || free < n * level) continue;
    all.push([free / n * 24 - far(c, f) * 0.45 - Math.max(0, d - 100) * 0.4 - (apart.some((p) => far(p, c) < 7) ? 8 : 0) - (afield && walled(g, c, 28) ? 80 : 0), c]);
  }
  all.sort((a, b) => b[0] - a[0]);
  const tried = []; for (const [, c] of all) { if (tried.some((q) => far(q, c) < 9)) continue; tried.push(c); if (tried.length > 14) break; map.findPath(from.x, from.y, { x: c.x + 0.5, y: c.y + 0.5 }); if (map.reached) return c; }
  return null;
}

export function pitch(g, K, home) { // home: the player's hall
  const C = K.camp; if (C === false || !home) return; const map = g.map, own = C?.hall === 'own' && g.active.find((e) => e.kind === 'building' && e.owner === 1 && e.type === 'town' && !e.dead), named = C?.at || map.land.foe;
  const at = own ? { x: own.x, y: own.y } : named ? { x: O + named[0], y: O + named[1] } : place(g, home) || place(g, home, 42, 6, 30); if (!at) return;
  const type = C?.hall && C.hall !== 'own' ? C.hall : 'town', kinds = C?.men || [...new Set(g.active.filter((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.def.hero && !e.def.unarmed && !e.def.boat && ['inf', 'archer'].includes(e.def.cls)).map((e) => e.type))].slice(0, 3);
  const hall = own || raise(g, type, 1, Math.round(at.x) - 2, Math.round(at.y) - 2); if (!hall) return; const mark = (e) => { if (e) e.base = 1; return e; }; mark(hall);
  const camp = own ? null : lay(g, K, hall);
  const door = { x: hall.x, y: hall.y + (hall.h || hall.size || 4) / 2 + 2 };
  for (const u of put(g, 'villager', 1, door.x + 1, door.y + 1, CREW, 4)) mark(u);
  const n = Math.max(3, Math.round((C?.guard ?? GUARD) * (SHARE[g.difficulty] || 1))), men = kinds.length ? kinds : ['spearman', 'archer'];
  for (let k = 0; k < n; k++) { const a = k / n * 6.283, [u] = put(g, men[k % men.length], 1, door.x + Math.cos(a) * 5, door.y + 1 + Math.sin(a) * 4); if (u) { mark(u); if (k < 2 && hall.pitched && hall.plan) { u.x = hall.tx + (k ? 4.5 : 1.5); u.y = hall.ty + 4.5; } u.post = { x: u.x, y: u.y }; } }
  const riders = [...new Set(g.ents.filter((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.def.hero && !e.def.unarmed && !e.machine && ['cav', 'elephant'].includes(e.def.cls)).map((e) => e.type))].slice(0, 3);
  g.task.foe = { riders, hall: hall.id, roof: hallName(hall), at: { x: door.x, y: door.y }, n, men, new: 0, stock: STOCK[g.difficulty] || 6, kings: [], found: 0, name: C?.name || 'their camp', layout: camp?.name, dress: camp?.dress, own: own ? 1 : 0 };
}

const work = (g, crew, at) => { for (const u of crew) if (!u.order) { const n = g.ents.filter((e) => e.kind === 'node' && !e.dead && !e.def?.wet && far(e, at) < 22).sort((a, b) => far(a, u) - far(b, u))[u.id % 5]; if (n) g.cmdGather([u], n); } };
// The battle's own places for these camps, village: { posts: [[x, y], ...] }: where the ground would otherwise put one camp behind another, so that every man on his way to it has to pass the first.
function post(g, K, home, others) {
  for (const [x, y] of (K && K.posts) || []) { const p = { x: O + x, y: O + y }; if (others.some((o) => far(o, p) < 26) || !g.canPlace(1, 'town', Math.round(p.x) - 2, Math.round(p.y) - 2, true) || g.active.some((e) => e.kind === 'building' && e.owner === 0 && !e.dead && !e.fled && far(e, p) < 24) || g.active.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && !e.fled && far(e, p) < 12).length > 5) continue; /* one man left behind there does not matter */ g.map.findPath(home.x, home.y, p); if (g.map.reached) return p; }
  return null;
}
// One more camp, for the war after the battle: on ground the player does not see just now. base: 2 and more. Gives its notes, or null when there is no room in this country.
export function outpost(g, K, base, home, others, men, n, walls = 2) { // n: men of the guard; walls: how much harder the main house is than usual
  const from = g.task.foe?.at || others[0] || home, at = post(g, K, home, others) || place(g, home, 50, 8, 34, others, from, 0.8, 38, K.afield) || place(g, home, 40, 7, 26, others, from, 0.8, 38, K.afield) || place(g, home, 32, 6, 22, others, from, 0.62, 26, K.afield); if (!at) return null;
  const hall = raise(g, 'town', 1, Math.round(at.x) - 2, Math.round(at.y) - 2); if (!hall) return null; hall.base = base;
  const camp = lay(g, { ...K, camp: null }, hall, base), door = { x: hall.x, y: hall.y + (hall.h || hall.size || 4) / 2 + 2 }; hall.maxHp = hall.hp = Math.round(hall.maxHp * walls);
  for (const u of put(g, 'villager', 1, door.x + 1, door.y + 1, 5, 4)) u.base = base;
  for (let k = 0; k < n; k++) { const a = k / n * 6.283, [u] = put(g, men[k % men.length], 1, door.x + Math.cos(a) * 5, door.y + 1 + Math.sin(a) * 4); if (u) { u.base = base; u.post = { x: u.x, y: u.y }; } }
  if (g.task.foe) (g.task.foe.dress ||= []).push(...camp.dress);
  return { base, hall: hall.id, roof: hallName(hall), at: { x: door.x, y: door.y }, n, men, new: 0, stock: STOCK[g.difficulty] || 6 };
}
// Once a second for such a camp: its people work, its guard keeps its place and goes for whoever comes near, and new men are trained as in the main camp.
export function keepPost(g, C) {
  const all = g.ents.filter((e) => e.base === C.base && !e.dead && !e.fled && e.kind === 'unit'), crew = all.filter((e) => e.type === 'villager'), men = all.filter((e) => e.type !== 'villager'), hall = g.byId.get(C.hall);
  if (!hall || hall.dead) return false; work(g, crew, C.at); grow(g, C, crew, C.at, C.base);
  const foes = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && !e.fled && !e.housed && !e.def.unarmed && far(e, C.at) < WIDE), hit = g.time - (hall.lastHit ?? -99) < 4, near = foes.filter((e) => far(e, C.at) < NEAR).length;
  if (near > 5 || (hit && near)) { orders(g, men, (u) => nearest(u, foes)); C.alarm = g.time; } else guard(g, men, 12);
  press(g, C, men, C.base);
  C.stock += Math.min(1, crew.length / 5) * pace(g, C) / (AGAIN[g.difficulty] || 60);
  if (C.stock >= 1 && men.length < Math.min(C.n, room(C)) && !held(g, C) && !men.concat(hall).some((e) => g.time - (e.lastHit ?? -99) < 10) && ++C.new >= (AGAIN[g.difficulty] || 60) / 2) { C.new = 0; C.stock--; const out = gate(g, C), [u] = put(g, C.men[g.nextId % C.men.length], 1, out.x, out.y); if (u) { u.base = C.base; u.post = { x: C.at.x + u.id % 7 - 3, y: C.at.y + u.id % 4 }; } }
  return true;
}

const KING = (g, K) => { const F = g.task.foe, one = K.camp && K.camp.king; if (one) return one; return F ? F.kings : []; };
const calls = (g, t) => g.task.foe?.called?.[t] || UNITS[t]?.name;
export const kingOf = (g, K) => KING(g, K).filter((t) => !(g.task.hauled || []).includes(t)).map((t) => calls(g, t)).filter(Boolean);

// Once a second. begun: the time of building is over.
export function tend(g, K, begun, left) {
  const F = g.task.foe; if (!F) return;
  for (const e of g.active) if (e.kind === 'unit' && e.owner === 1 && e.def.hero && !e.dead && !e.fled && !F.kings.includes(e.type)) { F.kings.push(e.type); if (e.def.name && e.def.name !== UNITS[e.type]?.name) (F.called ||= {})[e.type] = e.def.name.replace(/^A /, 'a '); } // one of a troop who is a prince for this battle has a name of his own
  for (const e of g.active) if (e.kind === 'unit' && e.owner === 1 && e.def.hero && !e.dead && !e.hardy && KING(g, K).includes(e.type)) { const k = HARDY[g.difficulty] || 2; e.hardy = 1; e.maxHp = Math.round(e.maxHp * k); e.hp = Math.round(e.hp * k); } // with his fall the battle is won: he does not fall in the first minute
  const all = list(g), hall = g.byId.get(F.hall), stands = hall && !hall.dead, crew = all.filter((e) => e.type === 'villager'), men = all.filter((e) => e.kind === 'unit' && e.type !== 'villager');
  if (!F.found && (begun || left < K.half || F.early)) { // the scouts are back
    F.found = 1; const N = g.map.size, X = Math.floor(F.at.x), Y = Math.floor(F.at.y), seen = g.players[0].explored; for (let j = -9; j <= 9; j++) for (let i = -9; i <= 9; i++) if (g.map.inside(X + i, Y + j) && i * i + j * j < 86) seen[(Y + j) * N + X + i] = 1;
    for (const e of all) if (e.kind === 'building') e.seen = true; ping(g, F.at); say(g, `The scouts have found ${F.name}. It is strong: first win the battle here.`, false, F.at);
  }
  work(g, crew, F.at); grow(g, F, crew, F.at, 1);
  if (!defend(g, F, men, begun)) guard(g, men, 12); if (begun) press(g, F, men, 1);
  if (begun && !F.alone && g.task.s !== 'alone') alone(g, F); // not while everybody steps back for a king to yield (Gagron)
  F.stock = (F.stock ?? 0) + Math.min(1, crew.length / CREW) * pace(g, F) / (AGAIN[g.difficulty] || 60); // all the workers together bring in as much as is trained; when they are gone, only what lies in store is left
  if (begun && stands && F.stock >= 1 && men.length < Math.min(F.n, room(F)) && !held(g, F) && !men.concat(hall).some((e) => g.time - (e.lastHit ?? -99) < 10)) { F.new++; if (F.new >= (AGAIN[g.difficulty] || 60)) { F.new = 0; F.stock--; const out = gate(g, F), [u] = put(g, F.men[g.nextId % F.men.length], 1, out.x, out.y); if (u) { u.base = 1; u.post = { x: F.at.x + u.id % 7 - 3, y: F.at.y + u.id % 4 }; } } }
  if (!stands && !F.down) { F.down = 1; say(g, `Their ${roofOf(g, F)} has fallen.${men.length ? ' The guard still fights!' : crew.length ? ' Only the workers are left.' : ''}`, false, F.at); }
  if (F.down && Math.floor(g.time) % 8 === 0) { const u = all.find((e) => e.kind === 'unit'); if (u) ping(g, u); } // a ring shows where one of the last is
}
export function yields(g, K) { // 'king', 'camp' or nothing
  const F = g.task.foe; if (!F) return ''; const kings = KING(g, K), down = g.task.hauled || []; if (kings.length && kings.every((t) => down.includes(t))) return 'king';
  return F.down && !list(g).some((e) => e.kind === 'unit') && !helpers(g).length && !(F.more > 0) ? 'camp' : ''; // the owner's rule: the main house and everybody of the camp, with those who came to help it
}
// The line while the camp is attacked in the first battle.
export const pressed = (g) => { const F = g.task.foe; return F && weakens(g) && held(g, F) ? lineOf(g, F, list(g).filter((e) => e.kind === 'unit' && e.type !== 'villager').length) : null; };
export function wayOut(g, K) { // the line under the goals
  const F = g.task.foe; if (!F) return null; const names = (g.mission.spares ? [] : kingOf(g, K)).map((n) => (/^(Commander|Captain|Governor|Lord|Keeper)\b/.test(n) ? 'the ' + n : n));
  return `Then comes the war for their camps${names.length ? `. It begins at once when ${names.length > 1 ? `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]} are` : `${names[0]} is`} badly wounded` : ''}`;
}
export function yielded(g, K) { // the same in one short line, when the war goes on
  const names = KING(g, K).map((t) => calls(g, t)).filter(Boolean); return g.task.yield === 'king' && names.length ? `${names.length > 1 ? `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]} were` : `${names[0]} was`} badly wounded and carried away` : 'The main camp of the enemy has fallen';
}
export function giveUp(g, K) { // the words of the last page
  const by = g.task.yield, names = KING(g, K).map((t) => calls(g, t)).filter(Boolean);
  return by === 'king' ? ['The enemy gives up', `${names.length > 1 ? `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]} were` : `${names[0]} was`} badly wounded and carried away. The army did not fight on without its leader.`]
    : ['The enemy gives up', `The ${roofOf(g, g.task.foe)} had fallen, and nobody of the camp was left to fight or to work. The enemy had no home left in this country, and the fighting ended.`];
}
