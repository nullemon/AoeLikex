// THE VILLAGE OPENING (docs/campaign-start.md). A battle that carries `village: { ... }` begins like a campaign mission of the old kind: a hall or camp, a few villagers,
// some goods, at most a small guard. The player gathers, builds and trains; the battle itself, as it is written in its own file, begins when the time of grace is over
// or when the player says that the army is ready. js/game.js asks settle() for every battle; one without `village` comes back as it is.
//
//   village: {
//     at: [x, y],            (may be left out: then the kit looks for open ground with trees behind the army) where the hall stands, on the 72-tile square as everywhere in js/missions/ (without O). hall: 'town' (default), 'camp'; 'own': the hall that stands in the fort or town of this battle, with its houses; false: the battle has a village of its own, nothing is built
//                            A land that names a place for the town (`base: [x, y]`, 24 by 24 level tiles outside the field of battle, with wood, fruit, stone, gold and water near)
//                            is asked first (`base2` when it lies nearer to the army), and `at` is not needed: the town of TOWN stands there, and `nodes` only when the battle gives some
//     villagers: 8,          how many stand beside it
//     res: { food, wood, stone, iron },   the goods on Medium. What the levels make of goods, time, hands and the enemy is one rule for all battles: RULES in js/levels.js
//     guard: 0.4,            the share of the soldiers of setup() that stays (each kind for itself); the leaders always stay. gift: the same for men the battle brings later (default 0.7; 1 where a second army takes over)
//     keep: ['elephant'],    kinds that are not thinned out
//     grace: 360,            seconds on Medium before the battle begins by itself (default QUIET). The time a man needs from the town to the field is added by itself, so a
//                            larger land gives more time. field: [x, y] the place he has to reach (default: the middle of the guard)
//     foes: 1.3,             the enemy grows with the army that can be trained: so many times the soldiers the battle was written with, from the first and later (default 1; leaders come once).
//                            Hard adds its own part (RULES.force). The battle's own figures for the level hold as before; nothing here ever makes the enemy smaller
//     hard: { foes: 1.6 },   this battle's own figures on one level where the usual rule does not fit: res, grace, foes, villagers, guard (also easy: {...})
//                            war: {...} there: other figures for the war for the camps (PLAN in goon.js)
//     lead: 1.5,             in this battle the player's leader stands in the thick of it: so much hardier again than LEAD (not on Hard)
//     folk: [[x, y, n]],     villagers of the country who join when the player's people come near (default: three and two, somewhere behind the army; []: nobody)
//     nodes: [['berry', x, y, n]],   fruit, stone and gold beside the village (default: a few of each round the hall). Trees are never added: the woods of the land stay as they are
//     yards: [['house', dx, dy]],    what stands beside the hall from the start (default: two houses)
//     raises: { barracks: ['spearman'], camp: ['villager'] },   what each building trains here (default: what its age trains). Also on the battle itself as `raises`
//     most: 100,             the most people. At the start there is room for ROOM more than are there; after that houses make room, as in an open match
//     dusk: 0.45,            in a battle that begins in the dark: how dark it is at most while the village is built
//     foe: 'Alexander',      whose coming the panel counts down to. Or in the battle's own words: comes: 'The council meets', near: '...' (a minute before), here: '...' (when it begins)
//     tip: '...',            one more piece of advice, said while there is still time to follow it
//     heed: true,            the battle asks whether the army has had an order (led in kit.js): one given while the village is built counts too
//     life: false,           no small events while the village is built (js/missions/village_life.js)
//     hush: true,            men lie hidden near the enemy when the battle begins: nobody is let loose in the second before the battle's own rules look after them
//     final: ['caught'],     the few reasons to lose (task.end) that end it all the same: the king himself is taken. after(g) {}: the last touch when the war for the camps begins, before(g) {}: just before it, while task.end still says why
//     words: { terms: '...' },   how the news of a won battle is told for one task.end, instead of "The field is yours"
//     then(g) {}             the battle's own last touch after the village is laid out
//   }
// While the village is being built the battle's own clock stands at 0. From then on every function of the battle is asked with g.time counted from its beginning, and the
// moments at which men were last struck (lastHit) are counted the same way, so that a battle written without a village needs no change.
import { O, put, raise, mine, soldiers, clock, say, leave, led, lead as noted } from './kit.js';
import { chiefs } from './chief.js';
import { free, goOn, war, nobody, goals, dangers, due, last, only, fallen } from './goon.js';
import { walkIn } from './arrive.js';
import { BUILDINGS } from '../data.js';
import { pitch, tend, yields, wayOut, giveUp, yielded, pressed } from './foecamp.js';
import { live, lifeActs, lifeAct } from './village_life.js';
import { rulesOf, stockOf, quietOf, homestead } from '../levels.js';
import { health } from '../improve.js';

// A place for something in a land that names none: open ground, near `from` tiles away from `p`, not towards the enemy, to which there is a way that is not long; for a hall (wood) with trees near.
function place(g, p, from, to, room, wood) {
  const foes = g.active.filter((e) => e.owner === 1 && !e.dead && !e.def.passive), f = foes.length ? { x: foes.reduce((s, e) => s + e.x, 0) / foes.length, y: foes.reduce((s, e) => s + e.y, 0) / foes.length } : g.map.starts[1] || p, trees = wood ? g.ents.filter((e) => e.type === 'tree' && far(e, p) < to + 14) : [], all = [];
  for (let j = -to; j <= to; j += 2) for (let i = -to; i <= to; i += 2) {
    const d = Math.hypot(i, j), x = Math.floor(p.x) + i, y = Math.floor(p.y) + j, c = { x, y }; if (d < from || d > to || !g.map.inside(x, y) || !g.map.passable(x, y)) continue;
    let free = 0, n = 0; for (let b = -room; b <= room; b++) for (let a = -room; a <= room; a++) { n++; if (g.map.inside(x + a, y + b) && g.map.passable(x + a, y + b)) free++; }
    if (free < n * (wood ? 0.8 : 0.95)) continue; const near = Math.min(...foes.map((e) => far(e, c)), 40); if (near < (wood ? 24 : 20)) continue;
    all.push([free / n * 20 + Math.min(0, far(c, f) - far(p, f)) * 0.8 - d * 0.35 + near * 0.3 + (wood ? Math.min(20, trees.filter((t) => far(t, c) < 13).length) * 0.6 : 0), c]);
  }
  all.sort((a, b) => b[0] - a[0]);
  for (const [, c] of all.slice(0, 12)) { const w = g.map.findPath(p.x, p.y, { x: c.x + 0.5, y: c.y + 0.5 }) || []; if (g.map.reached && w.reduce((n, q, k) => n + (k ? far(q, w[k - 1]) : 0), 0) < far(p, c) * 2 + 12) return [c.x - O, c.y - O]; }
  return all.length ? [all[0][1].x - O, all[0][1].y - O] : [p.x - O, p.y - O];
}
// All that has to do with time and room stands here, for every battle.
const QUIET = 1200, PACE = 1.6; // seconds before the battle on Medium (the owner's rule, 27 December: 15 to 40 minutes to build; 15 on Hard, 20 on Medium, 28 on Easy; the button begins it earlier), and how many tiles a man on foot goes in a second, with a way that is not straight
const REACH = 90; // a place for a town that is further from the army than this is not taken: then the village stands behind the army, as in a land without one
const MOST = 100, ROOM = 20; // the most people, and for how many more there is room before the first new house
// Beside the hall when the land gives a place for a town: houses along two lanes, a store, an open square before the hall (tiles from the middle of the hall)
const TOWN = [['house', 6, -4], ['house', 6, -1], ['house', 6, 3], ['house', -4, 7], ['house', -1, 7], ['storehouse', -8, 0]];

const LEAD = { easy: 1.8, standard: 1.5, hard: 1.15 }; // how much more a leader of the player can bear: whoever watches a village and a battle sees too late that he is hurt
// Peace is made, and both sides put down their weapons: no man can be struck or sent any more (fled). That is not an army that has run away: when the battle ends, the own men stand to their arms again.
const truce = (g, f) => { const V = g.task.village, all = g.active.filter((u) => u.kind === 'unit' && u.owner === 0 && !u.dead && !u.fled); f(); const rest = all.filter((u) => u.fled && !u.dead); if (all.length && rest.length === all.length) V.truce = rest.map((u) => u.id); };
const GROW = { easy: 0.3, standard: 0.5, hard: 1 }; // where a battle is lost when only a share of the army is left: how much of every new man counts for that share
const WORK = ['berry', 'berry', 'tree', 'berry', 'tree', 'iron', 'berry', 'tree']; // what the first villagers are doing when the battle opens: a village at work, not a row of men who wait

const own = (g, K) => ({ ...K, ...K[g.difficulty] }); // the battle's entry with its own figures for this level
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const done = new WeakSet();
export const waiting = (g) => !!(g.task && g.task.village && g.task.village.t0 === null); // is the village still being built?

// n nodes of a kind on free ground as near as possible to a place
function heap(g, type, x, y, n) {
  const all = [];
  for (let j = -5; j <= 5; j++) for (let i = -5; i <= 5; i++) if (g.map.areaFree(x + i, y + j, 1) && g.map.passable(x + i, y + j) && !(g.map.steep && g.map.steep[g.map.idx(x + i, y + j)])) all.push([Math.hypot(i, j), x + i, y + j]);
  all.sort((a, b) => a[0] - b[0]);
  for (const [, i, j] of all.slice(0, n)) if (!g.active.some((e) => e.kind === 'unit' && Math.floor(e.x) === i && Math.floor(e.y) === j)) g.addNode(type, i, j);
}
function thin(g, units, share, keep) { // every kind for itself, evenly along the line
  const by = {};
  for (const u of units) if (!u.def.hero && !u.def.unarmed && !keep.includes(u.type)) (by[u.type] ||= []).push(u);
  for (const list of Object.values(by)) list.forEach((u, i) => { if (Math.ceil((i + 1) * share - 1e-9) === Math.ceil(i * share - 1e-9)) leave(g, u); });
  if (g.ents.some((e) => e.dead)) g.ents = g.ents.filter((e) => { if (e.dead) g.byId.delete(e.id); return !e.dead; });
}

// More of the enemy: of the men in `came` some get a comrade beside them, who has the same orders, the same party, everything the battle has written on the first.
const OWN = new Set(['id', 'x', 'y', 'px', 'py', 'path', 'pathI', 'goal', 'swing', 'carry', 'cooldown', 'scanT', 'repathT', 'lastHit', 'anim', 'animT', 'tx', 'ty', 'sx', 'sy', 'z', 'wx', 'wy', 'dead']);
// A man who is one of a kind gets none: he stands for himself in the battle's notes (by his number), has a name, leads, carries a letter, or is an engine. A twin of him would stand about with nobody's orders, or bar the path to the first one.
const numbers = (o, out = new Set()) => { if (typeof o === 'number') out.add(o); else if (o && typeof o === 'object') for (const k in o) numbers(o[k], out); return out; };
const notes = (g) => { const out = new Set(); for (const k in g.task) if (k !== 'village') numbers(g.task[k], out); return out; }; // not the village's own notes: its counters are numbers of the newest men
const alone = (u, noted) => noted.has(u.id) || !!u.name || !!u.lord || !!u.machine || u.def.cls === 'gun' || !!(u.rider && typeof u.rider === 'object');
export function swell(g, came, times) {
  const V = g.task.village; if (!(times > 1) || !came.length) return;
  const noted = notes(g);
  for (const u of came) {
    if (u.owner !== 1 || u.dead || u.fled || u.def.hero || u.def.unarmed) continue;
    V.more = (V.more || 0) + times - 1; // the extra man is still to come: the next ordinary one gets him
    if (alone(u, noted)) continue;
    for (; V.more >= 1; V.more--) mate(g, u);
  }
}
function mate(g, u) { // one more man like him, beside him, with the same orders
  const [c] = put(g, u.type, 1, u.x + (g.nextId % 3) - 1, u.y + (g.nextId % 2 ? 1 : -1)); if (!c) return;
  for (const k in u) if (!OWN.has(k)) c[k] = k !== 'def' && u[k] && typeof u[k] === 'object' ? JSON.parse(JSON.stringify(u[k])) : u[k];
  if (c.post) { const p = { x: u.post.x + c.x - u.x, y: u.post.y + c.y - u.y }; c.post = far(u, u.post) < 3 ? { x: c.x, y: c.y } : g.map.passableAt(p.x, p.y) ? { ...c.post, ...p } : c.post; } // beside his comrade, also when that one is on his way to a far place: else he stands for ever where he came from
}
// Two improvements bought: the enemy brings more, too: one squad on Medium, two on Hard. They come with his next men; if none come for three minutes, they stand with those who are nearest to his camp.
const SQUAD = 6, EXTRA = { standard: 1, hard: 2 };
function answer(g, came) {
  const V = g.task.village; if (V.t0 === null || V.answer === 0) return;
  if (V.answer === undefined) { if ((g.players[0].known || []).length < 2) return; V.answer = SQUAD * (EXTRA[g.difficulty] || 0); V.answerT = g.time; }
  const noted = came.length || g.time - V.answerT > 180 ? notes(g) : null; if (!noted) return;
  const men = (l) => l.filter((u) => u.owner === 1 && !u.dead && !u.fled && !u.def.hero && !u.def.unarmed && u.type !== 'villager' && !alone(u, noted)); let list = men(came);
  if (!list.length && g.time - V.answerT > 180) { const at = g.task.foe && g.task.foe.at; list = men(soldiers(g, 1)); if (at) list.sort((a, b) => far(a, at) - far(b, at)); list = list.slice(0, SQUAD); }
  for (let k = 0; list.length && V.answer > 0; k++) { mate(g, list[k % list.length]); V.answer--; }
}
const times = (g, K) => Math.max(1, K[g.difficulty] && K[g.difficulty].foes || (K.foes || 1) * rulesOf(g).force);

function found(g, all) {
  const K = own(g, all), p = g.players[0], home = K.hall === 'own' && g.active.find((e) => e.kind === 'building' && e.owner === 0 && e.type === 'town' && !e.dead), line = soldiers(g, 0), mid = line.length ? { x: line.reduce((s, u) => s + u.x, 0) / line.length, y: line.reduce((s, u) => s + u.y, 0) / line.length } : g.map.starts[0], L = g.map.land,
    base = home ? [home.x - O, home.y - O] : K.hall !== false && [L.base, L.base2].filter((b) => b && far({ x: O + b[0], y: O + b[1] }, mid) < REACH).sort((a, b) => far({ x: O + a[0], y: O + a[1] }, mid) - far({ x: O + b[0], y: O + b[1] }, mid))[0], [bx, by] = base || K.at || place(g, mid, 11, 30, 6, true), at = { x: O + bx, y: O + by }, guard = K.guard ?? 0.5;
  const before = [soldiers(g, 0).length, soldiers(g, 0).filter((u) => !u.def.hero).length]; thin(g, soldiers(g, 0), guard, K.keep || []);
  for (const k of ['all', 'n']) if (before.includes(g.task[k])) { g.task[k] = soldiers(g, 0).length; if (k === 'all') g.task.muster = 1; } // battles that count how many of their men are left: `all` grows with every man who is trained (muster), `n` stays with the guard
  if (home) for (const b of g.active) if (b.kind === 'building' && b.owner === 0 && b.fled && !b.def.line && !b.def.passive && far(b, home) < 16) { delete b.fled; b.cooldown = 0; b.seen = true; } // the hall and the houses that were only looked at come to life
  if (K.hall !== false && !home) { const b = raise(g, K.hall && K.hall !== 'own' ? K.hall : 'town', 0, Math.round(at.x) - 2, Math.round(at.y) - 2); if (b) b.seen = true; }
  for (const [type, dx, dy] of K.yards || (home ? [] : base ? TOWN : [['house', 5, -1], ['house', 5, 2]])) { const b = raise(g, type, 0, Math.round(at.x) + dx, Math.round(at.y) + dy); if (b) b.seen = true; }
  // The gold does not lie straight behind the hall (bx - n, by - n): there it looked like a heap on the roof.
  for (const [type, x, y, n] of K.nodes || (base && !home ? [] : [['berry', bx - 6, by + 3, 8], ['berry', bx + 6, by + 6, 8], ['iron', bx - 8, by - 4, 4], ['stone', bx + 4, by - 8, 3]])) heap(g, type, Math.round(O + x), Math.round(O + y), n);
  const lead = (LEAD[g.difficulty] || 1) * (g.difficulty === 'hard' ? 1 : K.lead || 1); for (const u of g.active) if (u.owner === 0 && u.kind === 'unit' && u.def.hero && !u.dead) { u.maxHp = Math.round(u.maxHp * lead); u.hp = Math.round(u.hp * lead); }
  if (K.villagers !== 0) put(g, 'villager', 0, at.x + 3, at.y + 4, (K.villagers ?? 8) + rulesOf(g).hands, 3);
  const folk = K.folk || [3, 2].map((n, k) => [...place(g, k ? at : mid, k ? 17 : 14, 30, 1, false), n]).filter(([x, y], k) => !k || far({ x, y }, { x: bx, y: by }) > 12);
  folk.forEach(([x, y, n], k) => { for (const u of put(g, 'countryfolk', 0, O + x, O + y, n, 2)) { u.fled = true; u.folk = k; } });
  Object.assign(p.res, { food: 0, wood: 0, stone: 0, iron: 0 }, stockOf(g, K.res || { food: 800, wood: 500 + (K.hall !== false && g.ents.filter((e) => e.type === 'tree' && !e.dead && far(e, at) < 16).length < 8 ? 500 : 0), stone: 100, iron: 200 })); // where no wood stands near, more lies in the yard
  const N = g.map.size; for (let j = -9; j <= 9; j++) for (let i = -9; i <= 9; i++) if (g.map.inside(Math.floor(at.x) + i, Math.floor(at.y) + j)) p.explored[(Math.floor(at.y) + j) * N + Math.floor(at.x) + i] = 1;
  const field = K.field ? { x: O + K.field[0], y: O + K.field[1] } : mid;
  homestead(g, mine(g, 0, 'villager').filter((u) => !u.fled).length - (K.villagers !== 0 ? rulesOf(g).hands : 0), [{ ...field, r: 5 }]); // a mill, and fruit, stone and gold near the hall: one rule for all battles, js/levels.js
  g.task.village = { t0: null, grace: quietOf(g, Math.max(QUIET, K.grace ?? 0)) + Math.round(far(at, field) / PACE), told: 0, cut: 0, room: 0 };
  g.recomputePopCap(0); g.task.village.room = Math.max(0, p.pop + ROOM - p.popCap); g.recomputePopCap(0);
  if (base && !home) g.task.village.camp = { x: field.x, y: field.y }; // the town lies away from the field: whoever is trained walks to the army by himself, unless the player sets another place
  swell(g, soldiers(g, 1), times(g, all));
  mine(g, 0, 'villager').filter((u) => !u.fled && !u.order).forEach((u, k) => { const t = WORK[k % WORK.length], n = g.ents.filter((e) => e.kind === 'node' && e.type === t && !e.dead && far(e, u) < 26).sort((a, b) => far(a, u) - far(b, u))[Math.floor(k / 3)]; if (n) g.cmdGather([u], n); });
  const like = {}; let sum = 0, n = 0; for (const u of soldiers(g, 0)) if (!u.def.hero) { like[u.type] = +(u.maxHp / u.def.hp).toFixed(3); sum += u.maxHp / u.def.hp; n++; } if (n && sum / n > 1.02) g.task.village.like = { ...like, any: +(sum / n).toFixed(3) };
  if (K.then) K.then(g);
  for (const u of chiefs(g)) { u.crown = 1; noted(g, u.type, u.def.name, u); } // from the first minute on the leader keeps away from the enemy and does not go with the army, not only when the battle begins
  pitch(g, K, at);
}

// The battle's own clock. stamps: also the moments at which men were struck, for the functions that decide something.
function under(g, f, stamps) {
  const V = g.task && g.task.village; if (!V || g.inBattle) return f();
  const real = g.time, off = V.t0 === null ? real : V.t0, shift = (d) => { if (stamps && off) for (const u of g.active) if (u.lastHit !== undefined) u.lastHit += d; };
  g.inBattle = true; g.time = real - off; shift(-off);
  try { return f(); } finally { shift(off); g.time = real; g.inBattle = false; }
}
function begin(g, K, early, blows) { // blows: your own men have attacked before the time was over
  const V = g.task.village; if (V.t0 !== null) return;
  if (!K.hush) for (const u of g.active) if (u.order && u.order.t === 'wait' && u.order.own) u.order = null;
  V.t0 = g.time; say(g, early ? 'The army is ready. The men take up their arms.' : (blows ? 'The first blows have fallen. ' : '') + (K.here || `${K.foe || 'The enemy'} is here. Every man to his place!`), !early);
}
function join(g, K) { // the people of the country come to whoever of the player's people is near
  const folk = mine(g, 0, 'countryfolk'); if (!folk.length) return;
  const near = g.active.filter((u) => u.kind === 'unit' && u.owner === 0 && !u.dead && !u.fled && u.type !== 'countryfolk');
  for (const k of new Set(folk.map((u) => u.folk))) {
    const group = folk.filter((u) => u.folk === k); if (!near.some((u) => far(u, group[0]) < 6)) continue;
    for (const u of group) { leave(g, u); put(g, 'villager', 0, u.x, u.y); }
    const yard = Object.keys(g.mission.raises || { barracks: 1 }).find((t) => t !== 'town' && t !== 'camp'), away = !g.active.some((b) => b.kind === 'building' && b.owner === 0 && !b.dead && !b.fled && b.def.trains && far(b, group[0]) < 26); // far from the village: nobody would know what they are good for there
    say(g, group.length > 1 ? `${group.length} villagers of the country have joined. ${away && yard ? `They can build here too, for example a ${BUILDINGS[yard].name.toLowerCase()} near the army.` : 'They wait there for work: the Idle button finds them.'}` : 'A villager of the country has joined.'); g.events.push({ type: 'land', x: group[0].x, y: group[0].y });
  }
  g.ents = g.ents.filter((e) => { if (e.dead) g.byId.delete(e.id); return !e.dead; });
}

// While the village is built, men of both sides who stand in sight of each other and have no order keep their places: the battle begins when the player wants it, not because two posts lie near.
function peace(g) {
  const men = g.active.filter((u) => u.kind === 'unit' && !u.dead && !u.fled && u.type !== 'villager'), side = [0, 1].map((o) => men.filter((u) => u.owner === o)), folk = mine(g, 0, 'villager');
  for (const u of men) if ((!u.order || u.order.auto || u.order.t === 'wait') && !(g.time - (u.lastHit ?? -99) < 8) && (u.owner ? [...side[0], ...folk] : side[1]).some((v) => far(u, v) < 15)) { u.path = null; u.order = null; if (!g.map.passable(Math.floor(u.x), Math.floor(u.y), u.owner)) g.outside(u); /* a house is being built where he stands */ if (!u.order) u.order = { t: 'wait', left: 1.6, own: 1 }; }
}
// needs: how strong an army should be before it goes, for battles in which the player is the one who attacks: { why, easy: [soldiers, elephants], standard, hard }
const need = (g, K) => K.needs[g.difficulty] || K.needs.standard, herd = (g) => soldiers(g, 0).filter((u) => u.def.cls === 'elephant').length;
const short = (g, K) => { if (!K.needs) return ''; const [men, tusks] = need(g, K), n = soldiers(g, 0).length, e = herd(g); return n >= men * 0.9 && e >= tusks - 1 ? '' : `It takes about ${men} soldiers, ${tusks} of them elephants. You have ${n}, and ${e || 'no'} elephant${e === 1 ? '' : 's'}.`; };
const asked = (g) => { const a = g.task.village.ask; return !!a && g.time - a.t < 12; }; // the button has asked, and still waits for the answer
const lords = (g) => g.active.filter((u) => u.kind === 'unit' && u.owner === 0 && u.def.hero && !u.dead && !u.fled);
// No villager is left, and no food to train one: without help nothing could be done any more, whatever wood and gold lie in the stores (the war for the camps has its own help, js/missions/goon.js).
function refill(g, V) {
  const p = g.players[0]; if (p.res.food >= 50 || g.time - (V.fed ?? -999) < 240) return;
  const hall = g.active.find((e) => e.kind === 'building' && e.owner === 0 && e.built && !e.dead && !e.fled && g.trains(e).includes('villager')); if (!hall || (hall.queue || []).length) return;
  if (g.active.some((e) => e.owner === 0 && !e.dead && !e.fled && (e.type === 'villager' || (e.guests && e.guests.some((u) => u.type === 'villager'))))) return;
  V.fed = g.time; p.res.food += 300; say(g, 'The people of the country bring food. Train villagers in the ' + hall.def.name + ' and begin again.', false, hall);
}
export function settle(out) { // the battle itself is changed, once: whoever holds it (js/campaigns.js, MISSIONS) holds the battle with its village
  if (!out || done.has(out)) return out;
  if (!out.village) { done.add(out); const judge = out.judge, keep = ['fallen', 'caught', 'brothers', 'teacher', 'king', ...(out.final || [])]; if (!out.lesson) out.judge = function (g) { judge.call(this, g); only(g, this, keep); }; return out; } // a raid: js/missions/goon.js
  const m = { ...out }, K = m.village; done.add(out); // m: the battle as it was written
  Object.assign(out, { nobuild: false, notrain: false, most: K.most || Math.max(MOST, m.most || 0), raises: K.raises || m.raises });
  for (const k of Object.keys(m)) if (typeof m[k] === 'function' && k !== 'setup') out[k] = (g, ...a) => under(g, () => m[k](g, ...a), k === 'act');
  out.setup = (g) => { m.setup(g); found(g, K); };
  out.judge = (g) => {
    const V = g.task.village; if (!V) return m.judge(g); // a game saved before the battle had a village
    for (const u of g.active) if (u.owner === 0 && u.kind === 'unit' && u.id >= (V.last || 0) && !u.dead && !u.def.unarmed && u.type !== 'villager') { // men who have been trained since the last look
      if (V.last && g.task.muster) { V.all = (V.all || 0) + (GROW[g.difficulty] || 1); if (V.all >= 1) { V.all--; g.task.all++; } } const k = V.last && ((V.like || {})[u.type] || (V.like || {}).any); if (k > 1 && !u.def.hero && u.maxHp === Math.round(u.def.hp * health(g.players[0], u.def))) u.hp = u.maxHp = Math.round(u.maxHp * k); // as hardy as the men the battle was written with
    }
    if (V.camp && !V.free) for (const b of g.active) if (b.kind === 'building' && b.owner === 0 && b.def.trains && !b.fled && !b.dead && b.type !== 'town' && b.type !== 'camp' && !b.sent) { b.sent = 1; if (!b.rally && g.active.some((u) => u.owner === 0 && u.kind === 'unit' && u.type !== 'villager' && !u.def.unarmed && !u.dead && !u.fled && !u.housed && Math.hypot(u.x - V.camp.x, u.y - V.camp.y) < 14)) { /* only while the army stands there */ g.cmdRally(b, V.camp.x, V.camp.y); b.rally.auto = 1; } }
    try { return look(g, V); } finally { V.last = g.nextId; }
  };
  const look = (g, V) => {
    join(g, K); const Q0 = own(g, K); Q0.half = V.grace / 2; if (!V.free || (g.task.foe && !g.task.foe.down)) tend(g, Q0, V.t0 !== null, V.grace - g.time);
    if (V.t0 === null) {
      peace(g); live(g, Q0, true); const left = V.grace - g.time; if (K.heed) led(g); if (K.tip && !V.tip && g.time > 25) { V.tip = 1; say(g, K.tip); }
      if (left <= 0 || g.active.filter((u) => u.kind === 'unit' && u.type !== 'villager' && u.lastHit !== undefined && g.time - u.lastHit < 8 && !u.dead).length > 3 || lords(g).length < (V.lords ??= lords(g).length) || lords(g).some((u) => u.hp < u.maxHp * 0.6 && g.time - (u.lastHit ?? -99) < 8)) begin(g, K, false, left > 0); // blows have fallen, or a leader is wounded: nobody waits any longer, and the battle's own rules look after him
      else { if (!V.full && left > 90 && g.players[0].pop >= g.popMostOf(0)) { V.full = 1; say(g, 'The army is as large as it can be. Buy improvements for it in the buildings, or press “The army is ready”.'); } // else he sits there for ten minutes and does not know that nothing more will come
        if (V.told < 1 && g.time > 2) { V.told = 1; const yard = Object.keys(out.raises || { barracks: 1 }).find((t) => t !== 'town' && t !== 'camp'), has = !yard || g.active.some((e) => e.kind === 'building' && e.owner === 0 && !e.fled && e.type === yard); say(g, `The villagers are at work. ${has ? '' : `Build a ${BUILDINGS[yard].name.toLowerCase()}. `}Train soldiers, and build houses for them. Keep your army at home while you train: if it goes out and fights, the battle begins at once.`); } if (V.told < 2 && left < 60) { V.told = 2; say(g, K.near || `${K.foe || 'The enemy'} is near. One minute more.`, true); } return; }
    }
    if (!V.free) refill(g, V);
    live(g, Q0, false); const first = g.nextId; if (V.free) war(g, V); else { if (V.done) { delete V.done; g.over = 'victory'; } else under(g, () => m.judge(g), true); if (g.over === 'defeat' && !fallen(g) && !nobody(g) && !(K.final || []).includes(g.task.end)) goOn(g, V, under(g, () => m.ending(g))[0], false, Q0); } if (!g.over && !V.truce && nobody(g)) { g.task.end = 'nobody'; g.over = 'defeat'; V.free ||= { t: g.time, next: 1e9 }; } /* js/missions/goon.js: every other reason to lose is only a setback */ g.recomputePopCap(0); /* some battles set the room every second */ const fresh = g.active.filter((u) => u.kind === 'unit' && u.owner === 1 && u.id >= first); swell(g, fresh, times(g, K)); answer(g, fresh); if (m.walkin) walkIn(g, first, m.walkin); /* new men are seen coming: js/missions/arrive.js */
    const Q = own(g, K), gift = Q.gift ?? 0.7, came = soldiers(g, 0).filter((u) => u.id >= first && !u.def.hero && !u.def.unarmed && !(K.keep || []).includes(u.type)); // men the battle itself brings: fewer of them, the others have to be trained
    if (gift < 1 && came.length) { for (const u of came) { V.cut += gift; if (V.cut >= 1) V.cut -= 1; else leave(g, u); } g.ents = g.ents.filter((e) => { if (e.dead) g.byId.delete(e.id); return !e.dead; }); }
    if (!V.free) { if (!g.over && (g.task.yield = yields(g, Q0))) { g.over = 'victory'; g.task.end = 'yield'; } if (g.over && V.truce) { for (const id of V.truce) { const u = g.byId.get(id); if (u && !u.dead) u.fled = false; } delete V.truce; } if (g.over === 'victory') goOn(g, V, g.task.yield ? yielded(g, Q0) : under(g, () => m.ending(g))[0], true, Q0); }
    if (V.free && !V.after) { V.after = 1; if (K.after) K.after(g); } // the battle is won: the war for his camps begins
  };
  out.ending = (g) => (free(g) || (g.over === 'defeat' && g.task.village && !(K.final || []).includes(g.task.end)) ? last(g) : /* lost only when the hall and the leader are both gone: these words, not those of the battle's own plan */ g.over === 'victory' && g.task.yield ? giveUp(g, own(g, K)) : under(g, () => m.ending(g)));
  out.count = (g) => { const V = g.task.village; if (V && V.free) return due(g); return V && V.t0 === null ? { text: K.comes || `${K.foe || 'The enemy'} comes`, left: Math.max(0, V.grace - g.time) } : null; }; // the clock at the top of the screen (js/ui.js)
  out.tasks = (g) => {
    const V = g.task.village; if (V && V.free) return goals(g); if (!V || V.t0 !== null) { const all = under(g, () => m.tasks(g)), way = wayOut(g, own(g, K)), hot = pressed(g); if (way) all.splice(Math.min(all.length, 8), 0, way); if (hot) all.push(hot); return all; }
    const left = V.grace - g.time;
    return ['Gather, build and train soldiers', { text: `${K.comes || `${K.foe || 'The enemy'} comes`} in ${clock(Math.max(0, left))}`, bad: left < 60, count: 1 }, K.needs ? { text: `Soldiers: ${soldiers(g, 0).length} of about ${need(g, K)[0]}, elephants: ${herd(g)} of about ${need(g, K)[1]}`, bad: false } : `Soldiers: ${soldiers(g, 0).length}`];
  };
  if (m.night && K.dusk !== undefined) out.night = (g) => { const dark = under(g, () => m.night(g)); return waiting(g) ? Math.min(K.dusk, dark) : dark; }; // light enough to work by while the village is built
  // The rain of a battle that has one: it does not fall on the building of the village from the first minute. It gathers some time before the battle, never at the same moment, or grows within a minute when the army is ready early.
  if (m.storm) out.storm = (g) => {
    const V = g.task && g.task.village; if (!V) return m.storm(g); const soon = 60 + (g.seed * 37 % 11) * 24, up = (t) => Math.max(0, Math.min(1, t / 75)), full = under(g, () => m.storm(g));
    if (V.t0 === null || g.time < V.t0) return full * up(g.time - (V.grace - soon)); return full * Math.max(up(V.t0 - (V.grace - soon)), up(g.time - V.t0));
  };
  out.risks = (g) => (waiting(g) ? [] : free(g) ? dangers(g) : m.risks ? under(g, () => m.risks(g)) : []);
  out.acts = (g) => (waiting(g) ? [{ key: 'village', label: asked(g) ? `Begin now, ${clock(g.task.village.ask.left)} early?` : 'The army is ready' }, ...lifeActs(g)] : free(g) ? [] : m.acts ? under(g, () => m.acts(g)) : []);
  out.sure = (g, key) => { // asked by the button (js/ui.js) before it does anything: with more than a minute left it asks once, in its own place
    if (key !== 'village' || !waiting(g)) return true; const V = g.task.village, left = V.grace - g.time, thin = short(g, K); if (asked(g) || (left <= 60 && !thin)) return true;
    if (thin) say(g, `${K.needs.why} ${thin} Press again to begin all the same.`, true);
    V.ask = { t: g.time, left }; return false;
  };
  // The night and the rain of a battle belong to it: in the war afterwards the day comes within two minutes.
  for (const k of ['night', 'storm']) if (out[k]) { const was = out[k]; out[k] = (g) => was(g) * (free(g) ? Math.max(0, 1 - (g.time - g.task.village.free.t) / 120) : 1); }
  if (m.rings) out.rings = (g) => (free(g) ? [] : under(g, () => m.rings(g)));
  out.act = (g, key) => { if (key === 'village') { if (waiting(g)) begin(g, K, true); } else if (key.startsWith('life:')) { if (waiting(g)) lifeAct(g); } else if (m.act && !waiting(g) && !free(g)) { truce(g, () => under(g, () => m.act(g, key), true)); const V = g.task.village; if (V && g.over === 'victory') { V.done = 1; g.over = null; } } }; // a button that ends the battle (the peace of Umberkhind): once the game is over nobody asks judge() any more, so the next look takes it up and the war for the camps begins
  return out;
}
