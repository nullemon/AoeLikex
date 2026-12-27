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
import { UNITS, BUILDINGS } from '../data.js';

const GUARD = 12, CREW = 8, SHARE = { easy: 0.6, standard: 1, hard: 1.4 }, STOCK = { easy: 3, standard: 6, hard: 10 }, HARDY = { easy: 1.6, standard: 2, hard: 2.4 }, AGAIN = { easy: 90, standard: 60, hard: 45 }; // men, workers; seconds until the main house has trained a new man; STOCK: for how many of them there are goods in store at the start, the workers bring more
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
function lay(g, K, hall) {
  const [name, turn] = choose(g, K, hall), L = LAYOUTS[name], dress = [];
  const at = ([x, y]) => { for (let q = 0; q < turn; q++) [x, y] = [-y, x]; if (Math.abs(x) < 6 && y > 3 && y < 12) y = -y; return { x: hall.x + x, y: hall.y + y }; }; // the way out of the door stays free
  const put1 = (type, p) => { const q = at(p), s = BUILDINGS[type].size; const b = raise(g, type, 1, q.x - s / 2, q.y - s / 2); if (b) b.base = 1; return b; };
  const cloth = WHITE.has(g.mission?.flags?.[1]) ? '_white' : '_ochre';
  L.h.forEach((p, k) => { const b = put1('house', p); if (b && L.tents) b.pitched = (k === L.lord ? 'tentlord' : k === L.mess ? 'tentmess' : k % 2 ? 'tentsmall2' : 'tentsmall') + cloth; });
  if (L.tents && hall.type === 'town') hall.pitched = 'tentcourt' + cloth; // the main house too: a royal tent court on the Royal Hall's plot, drawn once its pictures are there (js/sprites.js)
  put1('storehouse', L.s); put1('tower', L.t);
  for (const [what, x, y] of L.d) { const q = at([x, y]); if (g.map.inside(Math.floor(q.x), Math.floor(q.y)) && g.map.passable(Math.floor(q.x), Math.floor(q.y))) dress.push([PITCHED.has(what) ? what + cloth : what, Math.round(q.x * 10) / 10, Math.round(q.y * 10) / 10]); }
  return { name, dress };
}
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
  const camp = own ? null : lay(g, K, hall);
  const door = { x: hall.x, y: hall.y + (hall.h || hall.size || 4) / 2 + 2 };
  for (const u of put(g, 'villager', 1, door.x + 1, door.y + 1, CREW, 4)) mark(u);
  const n = Math.max(3, Math.round((C?.guard ?? GUARD) * (SHARE[g.difficulty] || 1))), men = kinds.length ? kinds : ['spearman', 'archer'];
  for (let k = 0; k < n; k++) { const a = k / n * 6.283, [u] = put(g, men[k % men.length], 1, door.x + Math.cos(a) * 5, door.y + 1 + Math.sin(a) * 4); if (u) { mark(u); u.post = { x: u.x, y: u.y }; } }
  g.task.foe = { hall: hall.id, at: { x: door.x, y: door.y }, n, men, new: 0, stock: STOCK[g.difficulty] || 6, kings: [], found: 0, name: C?.name || 'their camp', layout: camp?.name, dress: camp?.dress };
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
