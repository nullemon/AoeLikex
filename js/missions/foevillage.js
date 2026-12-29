// THE ENEMY'S VILLAGE. The owner's rule (29 December 2026): the enemy has a village like the player's, and everything the player has. His people cut wood, dig stone and gold, pick fruit and work fields; what they
// carry home is what he has, and out of it he builds and trains. So it is worth a raid: without workers nothing new is built and nobody new is trained, and without barracks the guard fills up only half as fast.
//   grow(g, C, crew, at, base, begun)   once a second for a camp of js/missions/foecamp.js. C: its notes (C.vill: how far it is), crew: its workers
//   pace(g, C)                          1, or 0.5 when the barracks he had built are gone
import { put } from './kit.js';
import { BUILDINGS } from '../data.js';

const PLAN = ['mill', 'farm', 'house', 'barracks', 'farm', 'range', 'house', 'farm', 'stable', 'smithy', 'farm', 'house', 'tower', 'market']; // in this order, one after the other
const CREW = { easy: 9, standard: 11, hard: 13 }, SMALL = 7, EVERY = { easy: 75, standard: 60, hard: 50 }, FOOD = 50; // the most workers of the main village and of a camp of the war; seconds between two buildings at the least; what a new worker eats
const KEEP = 60; // so much wood stays in the store
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const danger = (g, C) => g.time - (C.alarm || C.until || -99) < 25;

function room(g, type, at, turn) { // free level ground beside the houses: fields nearer, everything with a lane round it
  const m = g.map, s = BUILDINGS[type].size, first = type === 'farm' ? 8 : 9;
  for (let r = first; r < 20; r++) for (let k = 0; k < 16; k++) {
    const a = (turn + k * 5) * Math.PI / 8, x = Math.round(at.x + Math.cos(a) * r - s / 2), y = Math.round(at.y + Math.sin(a) * r - s / 2);
    if (Math.abs(x + s / 2 - at.x) < 3 + s / 2 && y + s > at.y - 2 && y < at.y + 8) continue; // the way out of the door stays free
    if (!m.inside(x - 1, y - 1) || !m.inside(x + s, y + s) || !m.areaFree(x - 1, y - 1, s + 2)) continue;
    let level = true; for (let j = y; j < y + s && level; j++) for (let i = x; i < x + s; i++) if (m.steep?.[m.idx(i, j)] || !m.passable(i, j)) { level = false; break; }
    if (level) return [x, y];
  }
  return null;
}

// What he lacks for the next building: two of his people go for it, also farther out; where the country has none, he gets it for wood.
function fetch(g, V, r, crew, at, p) {
  if (crew.filter((u) => u.order?.res === r).length > 1 || g.time < (V.ask ?? 0)) return; V.ask = g.time + 20;
  const n = r === 'food' ? null : g.ents.filter((e) => e.kind === 'node' && e.res === r && !e.dead && far(e, at) < 34).sort((a, b) => far(a, at) - far(b, at))[0];
  const u = n && (crew.find((q) => !q.order) || crew.find((q) => q.order?.t === 'gather' && q.order.res !== r && !q.carry)); if (u) { g.cmdGather([u], n); return; }
  if (!n && r !== 'wood' && p.res.wood > 300) { p.res.wood -= 150; p.res[r] += 75; }
}
export function grow(g, C, crew, at, base) {
  const V = (C.vill ||= { n: 0, next: g.time + 45, ids: [], what: [] }), p = g.players[1], hall = g.byId.get(C.hall); if (!hall || hall.dead) return;
  const mine = V.ids.map((id) => g.byId.get(id)).filter((b) => b && !b.dead), site = mine.find((b) => !b.built);
  for (const b of mine) if (b.built && b.type === 'farm' && !crew.some((u) => u.order && u.order.id === b.id)) { const u = crew.find((q) => q.order && q.order.t === 'gather' && q.order.res !== 'food' && !q.carry) || crew.find((q) => !q.order); if (u && crew.filter((q) => q.order?.res === 'food').length < Math.ceil(crew.length / 2)) g.cmdGather([u], b); } // one on every field, and the other half of them in the woods
  if (hall.pitched) for (const b of mine) if (b.built && b.type === 'house' && !b.pitched) b.pitched = 'tentsmall' + hall.pitched.slice(hall.pitched.lastIndexOf('_')); // an army that lives in tents
  if (danger(g, C) || !crew.length) return;
  if (site) { if (!crew.some((u) => u.order && u.order.t === 'build' && u.order.id === site.id)) g.cmdBuild(crew.slice().sort((a, b) => far(a, site) - far(b, site)).slice(0, 2), site); return; }
  const most = base === 1 ? CREW[g.difficulty] || CREW.standard : SMALL;
  if (crew.length < most && p.res.food >= FOOD && g.time > (V.child ?? 0)) { V.child = g.time + 40; p.res.food -= FOOD; for (const u of put(g, 'villager', 1, at.x, at.y + 1)) u.base = base; }
  if (g.time < V.next) return;
  const lost = V.ids.map((id, k) => [g.byId.get(id), V.what[k]]).find(([b, t]) => (!b || b.dead) && t !== 'farm'), type = lost ? lost[1] : PLAN[V.n]; if (!type || (base !== 1 && !lost && V.n > 5)) return; // what was burnt down is built again first
  const cost = g.costFor(1, type); for (const r in cost) if (p.res[r] < cost[r] + (r === 'wood' ? KEEP : 0)) { fetch(g, V, r, crew, at, p); return; }
  V.next = g.time + (EVERY[g.difficulty] || 60); const spot = room(g, type, hall, (g.nextId + V.n * 3) % 16); if (!spot) { if (!lost) V.n++; return; }
  for (const r in cost) p.res[r] -= cost[r];
  const b = g.addBuilding(type, 1, spot[0], spot[1], false); b.base = base; b.seen = g.players[0].explored[Math.floor(b.y) * g.map.size + Math.floor(b.x)] ? hall.seen : false;
  if (lost) { const k = V.ids.findIndex((id, q) => V.what[q] === type && (!g.byId.get(id) || g.byId.get(id).dead)); V.ids[k] = b.id; } else { V.n++; V.ids.push(b.id); V.what.push(type); }
  g.cmdBuild(crew.slice().sort((a, c) => far(a, b) - far(c, b)).slice(0, 2), b);
}
export const yards = (g, C) => ((C.vill && C.vill.ids) || []).map((id) => g.byId.get(id)).filter((b) => b && !b.dead && b.built && b.def.trains);
export const pace = (g, C) => (C.vill && (C.vill.what || []).some((t) => BUILDINGS[t].trains) && !yards(g, C).length ? 0.5 : 1);
// Where a new man comes from: out of the barracks if there are any, else from the hall.
export const gate = (g, C) => { const l = yards(g, C), b = l[g.nextId % (l.length || 1)]; return b ? { x: b.x, y: b.y + b.size / 2 + 1 } : C.at; };
