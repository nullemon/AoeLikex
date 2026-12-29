// The campaign of Samrat Chandragupta Maurya. Stories: docs/writing/chandragupta.json (they are spoken: whoever changes one must have it recorded again). Facts and sources: docs/campaigns.md,
// "Chandragupta Maurya"; the ground: docs/places/<chapter>.md.
// The Hot Dish, about 322 BCE. A legend, and the game says so: the first attack went straight at the capital and failed. Nobody can win here, one can only get away. Three roads lead from Pataliputra
// to the hills. On each stand three woods. The chariots of the king go wherever they see most men in the open, and a wood hides only so many: so the army must go in three parts, and one part walks
// while the chariots look at another. Behind them, slowly, comes the host, and it does go into the woods.
import { UNITS } from '../data.js';
import plain from '../lands/hotdish.js';
import edge from '../lands/pataliputra.js';
import indus from '../lands/seleucus.js';
import { O, put, raise, clear, mend, mine, say, soldiers, health, hero, hunt, guard, station, leave, fort, alive, atLeast } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, calm, near, off } from './pratap_land.js';

const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' || UNITS[type].cls === 'chariot' ? 2.8 : 1.5) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const paces = new Map(), at = (type, speed) => { const k = type + speed; if (!paces.has(k)) paces.set(k, { ...UNITS[type], speed }); return paces.get(k); }, pace = (u, speed) => { const d = speed ? at(u.type, speed) : UNITS[u.type]; if (u.def !== d) u.def = d; };
const roads = {}, roadDef = (type, hid, tired) => (roads[type + hid + tired] ||= { ...UNITS[type], speed: ['inf', 'archer'].includes(UNITS[type].cls) ? (tired ? 0.6 : MARCH) : UNITS[type].speed, armor: (UNITS[type].armor || 0) + (hid ? 20 : 0) });
const walk = (g, u, p, slack = 2.5) => { if (far(u, p) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3)) g.cmdMove([u], p.x, p.y, false); };

// ================================================================ 1. The Hot Dish
export const ROADS = [
  { name: 'Western road', line: plain.road('west'), woods: [[33, 51], [32.5, 68], [38, 85.5]], end: spot(...plain.marks.Barabar), huts: [[46, 79], [48.5, 82], [47, 86]] },
  { name: 'Middle road', line: plain.road('middle'), woods: [[48.6, 44], [57.5, 64.5], [70, 78.5]], end: spot(...plain.marks.Jethian), huts: [[71, 68], [74, 70], [76.5, 73]] },
  { name: 'Eastern road', line: plain.road('east'), woods: [[64.5, 38], [76, 52.5], [91, 65.4]], end: spot(...plain.marks.Rajgir), huts: [[95.5, 55], [98, 58], [92, 54]] },
].map((r) => ({ ...r, woods: r.woods.map(([x, y]) => spot(x, y)) }));
export const WOOD = 6, ROOM = { easy: 34, standard: 28, hard: 26 }; // how far a wood reaches; how many men it hides
const CITY = { x0: 26, y0: 2, x1: 57, y1: 15, gates: [31, 41, 51] }, DOORS = CITY.gates.map((x) => spot(x + 2, 18.5)), WOODS = ROADS.flatMap((r) => r.woods), FIELD = spot(43, 25), DRINK = spot(44, 36); // DRINK: where the horses of the chariots are watered
const CARS = { easy: [2, 1], standard: [7, 3], hard: [8, 5] }, HOST = { easy: 0.45, standard: 0.55, hard: 0.6 }, MARCH = 1.05, COMES = { easy: 140, standard: 125, hard: 115 }, STARTS = { easy: 200, standard: 195, hard: 180 }; // chariots and riders in each of two troops; how fast the host walks; how fast tired men walk; when the chariots come out; when the host sets out
const HUNT = { easy: 62, standard: 78, hard: 92 }, FIRST = { easy: 40, standard: 46, hard: 56 }, WATER = { easy: 72, standard: 60, hard: 48 }, LATE = 14, LEG = 30, // FIRST: the first hunt is short, so that nobody sits four minutes in the first wood; LATE: the second troop rides and drinks so much later; LEG: about so many seconds a rested man needs from one wood to the next (said in the tasks)
   TRACK = { easy: 4, standard: 7, hard: 9 }, BREATH = { easy: 34, standard: 29, hard: 27 }; // how long the chariots stay out; how long their horses drink; how many men search a wood; how long a man can walk before he is tired
// Two fights that the legend does not tell, and they are ours: at first the vanguard of the king, before the army sees what stands behind it; at last his riders, who have gone round and stand across the ways into the hills
const VAN = [[{ spearman: 9, swordsman: 8 }, 'Their vanguard comes out! Stand together before the gates and beat it.'], [{ swordsman: 9, horseman: 6, archer: 5 }, 'More of them, with riders and bows. Hold together!'], [{ spearman: 10, swordsman: 10 }, 'A third body, and the drums inside do not stop.']], VANS = { easy: 0.8, standard: 0.88, hard: 0.88 }, BAR = { easy: 0.22, standard: 0.26, hard: 0.26 }; // BAR: so many of them for each man on that road
const OUTS = { easy: 80, standard: 78, hard: 78 }; // before that no chariot comes out: tired men need so long to the first wood
const SHARP = { easy: 1, standard: 2.3, hard: 3 }, keen = {}, swiftDef = (g, type) => (keen[type + g.difficulty] ||= { ...UNITS[type], atk: UNITS[type].atk * SHARP[g.difficulty], speed: 3.8 }); // the best chariots of the king
const roadOf = (u) => { const d = ROADS.map((r) => off(u.x - O, u.y - O, r.line)); return d.indexOf(Math.min(...d)); };
const wooded = (x, y) => WOODS.some((w) => { const d = Math.hypot(x + O - w.x, y + O - w.y); return d > 3.1 && d < WOOD + 0.8; }), glade = (x, y) => WOODS.some((w) => Math.hypot(x + O - w.x, y + O - w.y) <= 3.1);
// Who is hidden: in each wood the innermost men, as many as it holds
export const hide = (g) => { const us = soldiers(g, 0); for (const u of us) u.hid = 0; for (const w of WOODS) us.filter((u) => far(u, w) < WOOD).sort((a, b) => far(a, w) - far(b, w) || a.id - b.id).slice(0, ROOM[g.difficulty]).forEach((u) => { u.hid = 1; }); return us; };

export const hotdish = {
  names: ['Mauryas', 'Nandas'], flags: ['maurya', 'magadha'], weather: 'fair', folk: true,
  village: { guard: 0.75, hard: { foes: 1, guard: 0.9 }, most: 110, camp: { king: [] }, comes: 'The march to the gates', near: 'The gates of the capital are shut and quiet. One minute more.', here: 'The army stands before the gates of the capital.', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer', 'longbowman'], stable: ['horseman'] } },
  land: plain.with({
    starts: [[43, 25], [41, 9]], wells: 0, soil: [1.0, 0.98, 0.86],
    grow(x, y, rnd) { if ('~=d#'.includes(plain.kind(x, y))) return plain.grow.call(this, x, y, rnd); if (wooded(x, y)) return rnd() < (ROADS.some((r) => off(x, y, r.line) < 1.5) ? 0.04 : 0.4) ? 'tree' : null; return glade(x, y) ? null : plain.grow.call(this, x, y, rnd); },
    keep: (x, y) => wooded(x, y) || glade(x, y) || Math.hypot(x - 43, y - 25) < 9,
    sights: [['well', 38, 11], ['cart', 49.5, 13.5], ['well', 73.5, 74.5], ['haystack', 69, 66], ['well', 50.5, 85], ['haystack', 44, 76.5], ['well', 95, 59], ['cart', 100.5, 55.5]],
  }),
  story: '<b>Chandragupta Maurya</b> wanted to be king. He was young, and nobody can say for certain where he came from. His teacher Chanakya believed that he could bring down the Nanda king, the richest man in the world. He had gathered soldiers, forest people and men who had once fought against Alexander. And because he was young, he marched straight at the capital. In front of him was Pataliputra. Now the gates opened, and the army that came out did not end. This battle could not be won. Everything could still be lost.',
  hint: 'Do not fight for the city, but bring the men back to the hills by three different roads.',

  setup(g) {
    begin(g, { safe: 0, names: [], said: 0, need: 0, next: 0, troop: [0, 1].map(() => ({ on: -1, idle: 0, dry: false, till: 0 })), lag: 0, grip: 0, met: 0, smoke: 0 }); for (const p of g.players) { p.age = 2; p.popCap = 400; }
    fort(g, { x0: O + CITY.x0, y0: O + CITY.y0, x1: O + CITY.x1, y1: O + CITY.y1, gates: CITY.gates.map((x) => ['s', x - CITY.x0]) });
    for (const [k, x, y] of [['town', 40, 4], ['market', 34, 9], ['barracks', 48, 5], ['elephantpen', 53, 5], ['storehouse', 29, 5], ['house', 34, 4], ['house', 36, 6], ['house', 45, 11], ['house', 29, 10], ['house', 38, 11], ['house', 46, 4], ['house', 54, 10], ['house', 49, 10], ['house', 32, 4]]) raise(g, k, 1, O + x, O + y);
    for (const r of ROADS) for (const [x, y] of r.huts) raise(g, 'house', 1, O + x, O + y);
    for (const b of g.active) if (b.kind === 'building') calm(b); know(g, plain.open); mapped(g); clear(g, (e) => far(e, FIELD) < 9 || WOODS.some((w) => far(e, w) < 3.1));
    const C = put(g, 'chandragupta', 0, FIELD.x, FIELD.y - 1)[0]; C.umbrella = true; const K = put(g, 'chanakya', 0, FIELD.x + 1.5, FIELD.y - 0.5)[0]; K.fled = true; K.with = C.id;
    ranks(g, 'swordsman', 0, FIELD.x, FIELD.y - 5, 18, 9); ranks(g, 'spearman', 0, FIELD.x - 9, FIELD.y - 3, 18, 6, 1.4); ranks(g, 'archer', 0, FIELD.x + 9, FIELD.y - 3, 12, 6, 1.4); ranks(g, 'longbowman', 0, FIELD.x + 9, FIELD.y, 12, 6, 1.4); ranks(g, 'horseman', 0, FIELD.x - 1, FIELD.y + 3, 11, 6);
    for (const u of soldiers(g, 0)) if (!u.def.hero) u.firm = 1; // they do not run out of a wood after the first chariot
    g.task.first = soldiers(g, 0).length; g.task.need = Math.ceil(g.task.first / 2);
  },

  judge(g) {
    const T = g.task, C = hero(g, 'chandragupta', 'Chandragupta Maurya'), K = mine(g, 0, 'chanakya')[0], lvl = g.difficulty, done = (end, over) => { T.end = end; g.over = over; }; mend(g);
    const us = hide(g), foes = soldiers(g, 1), now = T.back ? g.time - T.back + 14 : 0; for (const u of us) { const c = u.hid && !foes.some((o) => !o.swift && far(o, u) < 5), rest = u.hid && !u.path; u.tire = Math.max(0, Math.min(BREATH[lvl] + 8, (u.tire || 0) + (u.path ? 1 : u.hid ? -0.42 : -0.15))); if (rest && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 6) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * ({ easy: 0.014, standard: 0.014 }[lvl] || 0.011)); const d = roadDef(u.type, c, u.tire > BREATH[lvl]); if (u.def !== d) u.def = d; } // among the trees the arrows of the chariots do little
    if (T.said < 1 && g.time > 24) { T.said = 1; say(g, 'The gates are opening. Count them, if you can.', true); ping(g, DOORS[1]); }
    if (T.said < 2 && now > 15) { T.said = 2; say(g, 'The vanguard is beaten, and behind it the army of the king comes out. Elephants, a whole row of them! This was a mistake.', true); }
    if (T.said < 3 && now > 23) { T.said = 3; say(g, 'Back! Not on one road, on all three.'); for (const r of ROADS) ping(g, r.woods[0]); }
    if (!T.behind && now > 30 && C && far(C, FIELD) < 8 && !(C.path && C.path.length) && us.filter((u) => far(u, FIELD) > 14).length > us.length * 0.4) { T.behind = 1; say(g, 'Chandragupta Maurya and Chanakya are still at the gates. Click his picture, and then a wood.', true, C); ping(g, C); } // the button Army and a frame leave him out
    if (!T.hides && now > 56 && us.some((u) => u.hid)) { T.hides = 1; say(g, `A wood hides ${ROOM[lvl]} men from the chariots. It does not hide them from the soldiers on foot, who come later.`); }

    // ---- the vanguard: the retreat begins when it is beaten
    if (!T.back && g.time > 28) {
      const V = foes.filter((u) => u.van), few = V.length <= (T.vans || 0) * 0.25;
      if ((T.van || 0) < VAN.length && (!T.van || few || g.time > T.vanAt + 70)) { const [men, words] = VAN[T.van || 0]; let k = 0; for (const [type, n] of Object.entries(men)) for (let m = Math.round(n * VANS[lvl]); m > 0; m--) { const D = DOORS[k++ % 3]; for (const u of put(g, type, 1, D.x + (k % 4) - 1.5, D.y, 1)) u.van = 1; } T.van = (T.van || 0) + 1; T.vanAt = g.time; T.vans = mine(g, 1).filter((u) => u.van && !u.fled).length; say(g, words, true); ping(g, DOORS[1]); }
      else if (T.van >= VAN.length && (few || g.time > T.vanAt + 90)) { T.back = g.time; T.need = Math.ceil(soldiers(g, 0).length * (lvl === 'hard' ? 0.5 : 0.42)); } // the vanguard has cost some already
    }
    hunt(g, foes.filter((u) => u.van));

    // ---- the host. It comes out of three gates and does not end; more of it goes where more of you are. It walks slowly and goes through everything.
    const count = [0, 0, 0]; for (const u of us) { count[u.road = roadOf(u)]++; u.dust = u.hid ? 0 : (u.dust || 0) + 1; }
    if (g.time > T.next && now > 14 && foes.length < 130) {
      const first = !T.next; T.next = g.time + (now < STARTS[lvl] ? 22 : 12);
      ROADS.forEach((r, k) => { const n = first ? 12 : Math.round(3 + 9 * count[k] / Math.max(1, us.length)), D = first || now > STARTS[lvl] ? DOORS[k] : { x: DOORS[k].x + (T.next % 3) * 2 - 2, y: DOORS[k].y - 1 }, men = [...ranks(g, 'spearman', 1, D.x, D.y, many(g, n >> 1), 5), ...ranks(g, 'swordsman', 1, D.x, D.y + 2, many(g, n - (n >> 1)), 5), ...(first || T.next % 27 < 9 ? put(g, 'elephant', 1, D.x, D.y + 1, first ? 2 : 1, 2) : []), ...(first ? ranks(g, 'archer', 1, D.x, D.y - 1, many(g, 5), 5) : [])]; for (const u of men) { u.host = k; u.leg = 1; if (now < STARTS[lvl]) u.fled = true; } });
    }
    if (now > STARTS[lvl] && !T.off) { T.off = 1; for (const u of mine(g, 1)) if (u.host !== undefined) u.fled = false; say(g, 'Now the whole army is outside. It is coming!', true); ping(g, DOORS[1]); }
    const halt = g.time % 30 > 9; // they march a little and wait for the elephants
    for (const u of foes) if (u.host !== undefined && T.off) {
      const near = us.some((o) => far(o, u) < 5); pace(u, near ? 0.7 : HOST[lvl]);
      if (!u.track && g.time > (T.warn || 0)) { const k = WOODS.findIndex((w) => far(w, u) < WOOD + 11 && us.filter((o) => far(o, w) < WOOD).length > 3); if (k >= 0 && !(T.warned ||= {})[k]) { T.warned[k] = 1; T.warn = g.time + 6; say(g, `Their soldiers on foot are close to a wood on the ${ROADS[Math.floor(k / 3)].name.toLowerCase()}. They go in among the trees. Leave it for the next one!`, true); ping(g, WOODS[k]); } }
      if (near) { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; }
      const L = ROADS[u.host].line; if (u.leg < L.length) { const p = spot(...L[u.leg]); if (far(u, p) < 5) u.leg++; else if (halt) u.order = null; else if (!u.order) g.cmdMove([u], p.x + (u.id % 5) - 2, p.y + (u.id % 3) - 1, true); }
    }

    // ---- two troops of chariots and riders: each goes to a road where many men are in the open, both to the same one only when most of the army is there, and never into the trees
    const [cars, ride] = CARS[lvl], all = foes.filter((u) => u.swift), open = us.filter((u) => u.dust > (all.some((c) => far(c, u) < 20) ? 0 : 4) && !DOORS.some((d) => far(d, u) < 6) && far(u, ROADS[u.road].end) > 10), // among the rocks at the foot of the hills no chariot can drive
      bring = (type, n, t) => { for (const u of ranks(g, type, 1, DOORS[t * 2].x, DOORS[t * 2].y + (type === 'chariot' ? 0 : 4), n, 4)) { u.swift = 1; u.troop = t; } };
    if (!T.out && (now > COMES[lvl] || (now > OUTS[lvl] && us.filter((u) => u.hid).length >= us.length * 0.75) || (now > OUTS[lvl] && us.some((u) => u.def.cls !== 'cav' && far(u, DOORS[1]) > 26 && !ROADS.some((q) => far(u, q.woods[0]) < 11) && far(u, ROADS[u.road].end) < far(ROADS[u.road].woods[0], ROADS[u.road].end))))) { // whoever goes on past the first woods brings them out sooner
      T.out = 1; T.hunt = g.time; T.troop.forEach((q, t) => { q.till = g.time + FIRST[lvl] + t * LATE; }); T.more = g.time + 14; for (const t of [0, 1]) { bring('chariot', cars, t); bring('horseman', ride, t); } say(g, 'Their chariots are fast on the plain. Get into the trees!', true); ping(g, DOORS[0]); ping(g, DOORS[2]); }
    if (T.out) for (const t of [0, 1]) {
      const swift = mine(g, 1).filter((u) => u.swift && u.troop === t && !u.fled), Q = T.troop[t], other = T.troop[1 - t]; if (g.time > T.more + t) { if (t) T.more = g.time + 14; if (swift.length < cars + ride) bring(swift.filter((q) => q.type === 'chariot').length < cars ? 'chariot' : 'horseman', 1, t); } if (!swift.length) { Q.on = -1; continue; }
      const X = swift.reduce((s, u) => s + u.x, 0) / swift.length, Y = swift.reduce((s, u) => s + u.y, 0) / swift.length, M = { x: X, y: Y }, on = (k) => (Q.dry ? [] : open.filter((u) => u.road === k)); // dry: the horses drink, and nobody hunts
      if (g.time > Q.till) { Q.dry = !Q.dry; Q.till = g.time + (Q.dry ? WATER : HUNT)[lvl]; Q.on = -1; if (Q.dry) say(g, T.troop[1 - t].dry ? 'All the chariots are at the river now. Go!' : 'Half of the chariots ride back to the river to water the horses.'); else { if (!t) T.hunt = g.time; say(g, 'The horses have drunk. The chariots are coming again!', true); ping(g, M); } }
      if (Q.on < 0 || !on(Q.on).length) { // they stay on a road as long as they see somebody there
        const best = [0, 1, 2].filter((k) => (k !== other.on || count[k] > us.length * 0.6) && on(k).length).sort((a, b) => (on(b).length - Math.min(...on(b).map((u) => far(u, M))) / 5) - (on(a).length - Math.min(...on(a).map((u) => far(u, M))) / 5))[0];
        if (best !== undefined) { Q.on = best; say(g, `Chariots on the ${ROADS[best].name.toLowerCase()}!`, true); ping(g, on(best)[0]); }
      }
      const prey = Q.on < 0 ? [] : on(Q.on), aim = prey.sort((a, b) => far(a, M) - far(b, M))[0] || null; Q.idle = aim ? 0 : Q.idle + 1; if (Q.idle > 8) Q.on = -1;
      for (const u of swift) {
        const d = swiftDef(g, u.type); if (u.def !== d) u.def = d; const o = u.order && u.order.t === 'attack' && g.byId.get(u.order.id), wood = WOODS.find((w) => far(w, u) < WOOD + 4.8);
        if (aim) { const by = open.filter((q) => far(q, u) < 9).sort((a, b) => far(a, u) - far(b, u))[0] || aim; if (!o || o.hid || o.dead) { if (far(u, by) < 14) g.cmdAttack([u], by); else walk(g, u, by, 3); } }
        else if (Q.dry) walk(g, u, { x: DRINK.x + t * 8 - 4, y: DRINK.y - t * 5 }, 7);
        else if (wood) { if (!u.order || u.order.t !== 'move') { const d = far(u, wood) || 1; g.cmdMove([u], wood.x + ((u.x - wood.x) / d) * 12 + (u.id % 3), wood.y + ((u.y - wood.y) / d) * 12 + (u.id % 4), false); } } // nobody to be seen: they ride away from the trees and wait
        else if (o) u.order = null;
      }
    }

    // ---- trackers on foot and on horse look into the fullest wood once in every hunt: there you must fight, and nobody may run out after them
    if (T.out && !T.troop[0].dry && g.time > T.hunt + 20 && T.sought !== T.hunt) {
      T.sought = T.hunt; const full = (w) => us.filter((u) => far(u, w) < WOOD).length, W = [...WOODS].sort((a, b) => full(b) - full(a))[0]; if (full(W) > 5) { const k = ROADS.findIndex((q) => q.woods.includes(W)), men = [...ranks(g, 'swordsman', 1, W.x - 8, W.y - 12, TRACK[lvl] >> 1, 4), ...ranks(g, 'horseman', 1, W.x - 4, W.y - 14, TRACK[lvl] - (TRACK[lvl] >> 1), 4)]; for (const u of men) { u.track = 1; u.goal = { x: W.x, y: W.y }; } say(g, `Trackers! They are looking into the wood on the ${ROADS[k].name.toLowerCase()}. Fight them, but stay among the trees.`, true); ping(g, W); }
    }
    for (const u of foes) if (u.track && !u.order) { if (us.some((o) => far(o, u) < 8)) hunt(g, [u]); else if (far(u, u.goal) > 3) g.cmdMove([u], u.goal.x, u.goal.y, true); else u.host = u.host ?? roadOf(u), u.leg = u.leg || 2, u.track = 0; }

    // ---- Chanakya walks beside his pupil until he falls behind. Then somebody on a horse must fetch him, and he follows that rider.
    if (K) {
      let W = g.byId.get(K.with); if (W && (W.dead || W.off)) { W = null; K.with = 0; }
      if (T.lag === 0 && now > 62 && ((C && far(C, K) > 7) || now > 240)) { T.lag = 1; K.with = 0; W = null; K.order = null; T.lagged = g.time; }
      if (T.lag === 1 && g.time > T.lagged + 1) { T.lag = 2; say(g, 'Chanakya has fallen behind. Somebody fetch him!', true); ping(g, K); }
      if (T.lag >= 2 && !W) { const horse = us.some((u) => u.def.cls === 'cav'), r = us.filter((u) => (u.def.cls === 'cav' || !horse) /* with no rider left, anybody may fetch him */ && far(u, K) < 2.4).sort((a, b) => far(a, K) - far(b, K))[0]; if (r) { K.with = r.id; W = r; if (!T.met) { T.met = 1; say(g, horse ? 'He is on the horse, behind the rider. “You are late,” he says.' : 'He walks between two soldiers. “You are late,” he says.'); } } }
      pace(K, W && T.lag >= 2 ? (W.def.cls === 'cav' ? 3.9 : 2.6) : T.lag ? 0 : 2.6); if (W) walk(g, K, W, 1.2);
      const by = T.back ? foes.filter((u) => far(u, K) < 2.2).length : 0, own = us.filter((u) => far(u, K) < 4.5).length; T.grip = by && own < 2 ? T.grip + 1 : 0;
      if (T.grip === 1) { say(g, 'They are all round Chanakya!', true); ping(g, K); }
      if (T.grip > 6) return done('teacher', 'defeat');
    }
    if (C && !T.smoke && ROADS.some((r) => far(C, r.woods[2]) < 9)) { T.smoke = g.time; say(g, 'Smoke in the forest. A village, and a woman is cooking.'); ping(g, C); for (const u of us) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.3); }
    if (T.smoke > 0 && g.time > T.smoke + 6) { T.smoke = -1; say(g, 'Her child has burnt its fingers. “You are like the king,” she says. “Eat from the edge!”'); }

    // ---- the riders of the king stand across each way into the hills
    if (T.back) ROADS.forEach((r, k) => {
      T.bar ??= [0, 0, 0]; const on = us.filter((u) => u.road === k && far(u, r.woods[2]) < WOOD);
      if (!T.bar[k] && on.length > 3) {
        const n = Math.max(4, Math.round(count[k] * BAR[lvl])), b = { x: r.end.x + (r.woods[2].x - r.end.x) * 0.12, y: r.end.y + (r.woods[2].y - r.end.y) * 0.12 }, men = station([...ranks(g, 'horseman', 1, b.x, b.y, n >> 1, 5), ...ranks(g, 'swordsman', 1, b.x, b.y - 1, n - (n >> 1), 5)]); for (const u of men) u.bar = k + 1; T.bar[k] = men.length;
        say(g, `Riders of the king have gone round the woods. They stand across the ${r.name.toLowerCase()}, before the hills. Rest among the trees, then break through together!`, true); ping(g, b);
      }
    });
    { const B = mine(g, 1).filter((u) => u.bar && !u.fled); /* asked anew: those who came in this second are not in foes */ for (const u of B) if (!u.order && us.some((o) => far(o, u) < 7)) hunt(g, [u]); guard(g, B, 8);
      ROADS.forEach((r, k) => { const M = B.filter((u) => u.bar === k + 1); if (T.bar && T.bar[k] > 0 && M.length <= T.bar[k] * 0.3) { T.bar[k] = -1; for (const u of M) { u.fled = true; u.gone = 1; g.cmdMove([u], u.x + 9, u.y - 14, false); } say(g, `The ${r.name.toLowerCase()} is open. Up into the hills!`); ping(g, r.end); } });
      for (const u of mine(g, 1)) if (u.gone && (!u.order || ++u.gone > 14)) leave(g, u); }
    const shut = (k) => !(T.bar && T.bar[k] < 0);

    // ---- into the hills
    for (const u of [...us, ...(K ? [K] : [])]) if (ROADS.some((r, k) => far(u, r.end) < (u === K ? 6 : 4.5) && !shut(k))) { if (u.type !== 'chanakya') T.safe++; if (u.def.hero) T.names.push(u.type); u.off = 1; leave(g, u); if (!T.hills) { T.hills = 1; say(g, 'The hills. How many are we?'); } }
    const left = us.filter((u) => !u.dead).length, both = T.names.includes('chandragupta') && T.names.includes('chanakya');
    if (!C && !T.names.includes('chandragupta')) return done('king', 'defeat');
    if (T.safe >= T.need && both) return done('won', 'victory');
    if (T.safe + left < T.need || (!left && !both)) return done('men', 'defeat');
  },

  rings: (g) => [...WOODS.map((w) => ({ x: w.x, y: w.y, r: WOOD, ...(g.time < STARTS[g.difficulty] + 40 && ROADS.some((q) => q.woods[0] === w) ? { name: 'First wood' } : { name: 'Wood' }) })), ...ROADS.map((r) => ({ x: r.end.x, y: r.end.y, r: 4, name: 'The hills' }))],

  tasks(g) {
    const T = g.task, us = soldiers(g, 0), K = mine(g, 0, 'chanakya')[0]; if (!T.back) { const n = soldiers(g, 1).filter((u) => u.van).length; return [T.van ? { text: `Beat their vanguard: ${n} still fight`, bar: 1 - n / Math.max(1, T.vans) } : 'Stand together before the gates', `Your men: ${us.length}`, 'Keep Chandragupta Maurya safe']; }
    const out = [{ text: `In the hills: ${T.safe} of ${T.need}`, bar: Math.min(1, T.safe / T.need) }];
    ROADS.forEach((r, k) => { const on = us.filter((u) => u.road === k), n = on.filter((u) => !u.hid).length, full = on.filter((u) => !u.hid && !u.path && WOODS.some((w) => far(u, w) < WOOD)).length, here = T.troop.some((q) => q.on === k), tired = on.filter((u) => u.tire > 14).length > on.length / 3; if (on.length) out.push({ text: `${['West', 'Middle', 'East'][k]}: ${on.length} men, ${n} in sight${full ? ', the wood is full' : here && n ? ', hunted' : tired ? ', tired' : ', rested'}`, bad: here && n > 0 }); });
    if (T.out) { const dry = T.troop.filter((q) => q.dry), back = Math.max(0, Math.round(Math.min(...T.troop.map((q) => q.till)) - g.time)), wait = Math.max(0, Math.round(Math.max(...T.troop.map((q) => (!q.dry ? q.till - g.time : q.till - g.time <= LATE ? q.till - g.time + HUNT[g.difficulty] : 0)))));
      if (dry.length === 2) out.push({ text: `Chariots drink for ${back} s: run to the next wood`, bar: back / (WATER[g.difficulty] - LATE) }, `The run takes about ${LEG} s. Whoever is late stays`); else out.push({ text: `Chariots hunt, ${dry.length ? 'half' : 'all'} of them: stay hidden ${wait} s`, bad: true }, `Then run: ${WATER[g.difficulty] - LATE} s. The way takes ${LEG} s`);
    } else out.push(`Go to the first woods. Each hides ${ROOM[g.difficulty]} men`);
    ROADS.forEach((r, k) => { const n = T.bar && T.bar[k] > 0 ? soldiers(g, 1).filter((u) => u.bar === k + 1).length : 0; if (n) out.push({ text: `${n} stand across the ${r.name.toLowerCase()}`, bad: true }); });
    if (T.off) out.push({ text: 'Their foot soldiers search every wood', bad: true });
    if (T.names.includes('chanakya')) out.push('Chanakya is safe'); else out.push(K && T.lag >= 2 && !K.with ? { text: 'A rider must fetch Chanakya', bad: true } : 'Bring Chanakya to the hills');
    out.push(T.names.includes('chandragupta') ? 'Chandragupta Maurya is safe in the hills' : 'Bring Chandragupta Maurya to the hills'); return out;
  },
  risks: (g) => { const T = g.task, C = mine(g, 0, 'chandragupta')[0]; return [...(C ? [alive('Chandragupta Maurya', C)] : []), atLeast(T.safe + soldiers(g, 0).length, T.need, true)]; },

  truth: '<b>What happened about 322 BCE:</b> we do not know. No one who was there has left a word. The first defeat is a legend, written down many centuries later. It says that Chandragupta Maurya, on the run, heard a woman scold her child. The child had burnt its fingers in the middle of a hot dish. “You are like the king,” she said. “Eat from the edge!” So he began again, at the borders. It is a good story, and it may even be true. That he was young, that he had little and that he won is told by Greek and Roman writers as well.',
  ending(g) {
    if (g.over === 'victory') return ['Away, and alive', 'Chandragupta Maurya had lost a battle and kept an army. In the evening Chanakya asked what he had learnt.'];
    if (g.task.end === 'king') return ['Chandragupta Maurya is wounded and carried away', 'Without Chandragupta Maurya nobody marched against the Nanda king again. Next time: keep him inside the trees while the chariots hunt.'];
    if (g.task.end === 'teacher') return ['Chanakya is a prisoner', 'The soldiers of the king had caught the teacher, and with him the plan. Next time: send a rider to him as soon as he lags behind.'];
    return ['The army is gone', 'The army was gone, and with it the men who had believed in Chandragupta Maurya. Next time: go from wood to wood, and only while the horses of the chariots drink.'];
  },
};

// ================================================================ 2. From the Edge, about 321 BCE. The ground: docs/places/pataliputra.md.
// The army of the Nandas is too strong, but it has to eat. Six villages send their grain to the city. Each one that turns sends it to your camp instead, and gives men who guard it.
// The general Bhaddasala sends troops to whichever village has fewest guards. The less bread there is in the city, the more of his men go home. When all six are with you he must come out and fight.
const made = new Map(), called = (u, name, desc) => { const k = u.type + name; if (!made.has(k)) made.set(k, { ...UNITS[u.type], name, desc, speed: u.type === 'supplycart' ? 1.5 : UNITS[u.type].speed }); if (u.def !== made.get(k)) u.def = made.get(k); }; // the same figure under its own name
export const VILLAGES = [
  { name: 'Palm village', at: [70, 88], men: { spearman: 6, archer: 4 } }, { name: 'Pond village', at: [37, 84], men: { spearman: 6, swordsman: 5 } }, { name: 'Mango village', at: [84, 60], men: { spearman: 7, swordsman: 4, archer: 5 } },
  { name: 'Ford village', at: [45, 58], men: { spearman: 8, swordsman: 6, archer: 6 } }, { name: 'Village by the Son', at: [19, 48], men: { spearman: 7, swordsman: 7, archer: 4 } }, { name: 'Village by the Ganges', at: [71, 17], men: { swordsman: 8, spearman: 7, archer: 5, chariot: 2 } },
].map((v) => ({ ...v, at: spot(...v.at) }));
const WALLS = { x0: 21, y0: 0, x1: 58, y1: 12, gate: 37 }, GATE = spot(WALLS.gate + 2, 15.5), POST = spot(38, 21), PALACE = spot(39.5, 7.5);
export const CAMP = spot(56, 74); export { PALACE, POST };
const REST = { easy: 330, standard: 250, hard: 220 }, RAID = { easy: 72, standard: 66, hard: 64 }, TALKS = { easy: 16, standard: 30, hard: 30 }, EATS = 0.55, CART = 5, NEAR = 7.5; // how long he lets you be when nothing happens (counted from the last village); seconds between two of his troops; how long you talk with a village before it turns; bread a second; bread in a cart; how far a village reaches
const TRUST = { easy: 6, standard: 5, hard: 5 }; // so many villages may be lost again before nobody opens the door to you
const small = (name) => name.replace(/^[A-Z]/, (c) => c.toLowerCase()), aimOf = (T) => T.v.map((v, i) => i).filter((i) => T.v[i].mine).sort((a, b) => far(VILLAGES[a].at, POST) - far(VILLAGES[b].at, POST))[0]; // where the whole army goes
const flag = (g, v, owner) => { for (const b of g.active) if (b.kind === 'building' && !b.dead && b.type === 'house' && b.owner !== owner && far(b, v.at) < 10) { g.stand(b, false); b.owner = owner; g.stand(b, true); } }; // the houses show whose village it is
const hutsAt = [[-5, -4], [-1, -6], [4, -5], [5, 2], [-6, 2], [1, 5]];

export const pataliputra = {
  names: ['Mauryas', 'Nandas'], flags: ['maurya', 'magadha'], weather: 'fair', nobuild: true, notrain: true, folk: true,
  village: { guard: 0.65, most: 110, comes: 'The march begins', near: 'The villages at the edge of the realm are waiting. One minute more.', here: 'The army is on the march.', raises: { town: ['villager'], barracks: ['spearman', 'swordsman', 'guardsman'], range: ['archer', 'longbowman'], stable: ['horseman'], elephantpen: ['elephant'] } },
  land: edge.with({
    starts: [[56, 74], [39, 8]], wells: 0, soil: [1.02, 1.0, 0.88],
    grow(x, y, rnd) { if ('~=d#'.includes(edge.kind(x, y))) return edge.grow.call(this, x, y, rnd); const d = Math.min(...VILLAGES.map((v) => Math.hypot(x + O - v.at.x, y + O - v.at.y))); return d > 8.5 && d < 12 && off(x, y, edge.road('main')) > 3 && rnd() < 0.16 ? 'tree' : edge.grow.call(this, x, y, rnd); },
    keep: (x, y) => Math.hypot(x - 56, y - 74) < 10 || Math.hypot(x - 38, y - 22) < 10 || VILLAGES.some((v) => Math.hypot(x + O - v.at.x, y + O - v.at.y) < 8),
    sights: VILLAGES.flatMap((v) => [['well', v.at.x - O + 2.5, v.at.y - O - 1.5], ['haystack', v.at.x - O - 3.5, v.at.y - O + 4.5]]).concat([['well', 33, 9], ['cart', 46, 9.5]]),
  }),
  story: 'This time Chandragupta Maurya began at the edge. He did not even look at the great city. He took a village, and left people there who held it. Then he took the next one. Every village that turned to him sent its grain to his camp and not to King Dhana Nanda. The king’s taxes were high, and few people, we are told, were sorry. In Pataliputra his general Bhaddasala still had the bigger army. But an army has to eat, every day.',
  hint: 'Gather, build and train soldiers first. Take the villages round the city one after another and leave guards in each, before you go near the walls.',

  setup(g) {
    begin(g, { bread: 100, v: VILLAGES.map(() => ({ mine: 0, grip: 0, cart: 0 })), said: {}, gain: 0, raid: 0, first: 0, lost: 0, out: 0, won: 0, came: 0 }); for (const p of g.players) { p.age = 2; p.popCap = 300; }
    fort(g, { x0: O + WALLS.x0, y0: O + WALLS.y0, x1: O + WALLS.x1, y1: O + WALLS.y1, gates: [['s', WALLS.gate - WALLS.x0]] });
    for (const [k, x, y] of [['town', 38, 2], ['market', 31, 7], ['barracks', 46, 3], ['elephantpen', 52, 3], ['storehouse', 26, 3], ['house', 31, 2], ['house', 34, 3], ['house', 27, 8], ['house', 46, 8], ['house', 50, 8], ['house', 54, 8], ['house', 23, 8], ['house', 43, 2]]) raise(g, k, 1, O + x, O + y);
    for (const v of VILLAGES) for (const [x, y] of hutsAt) raise(g, 'house', 1, Math.floor(v.at.x) + x, Math.floor(v.at.y) + y);
    for (const b of g.active) if (b.kind === 'building') calm(b);
    for (const [x, y] of [[-8, -4], [-8, 1], [7, -5], [8, 0], [5, 6], [-4, 7]]) calm(raise(g, 'camp', 0, Math.floor(CAMP.x) + x, Math.floor(CAMP.y) + y));
    know(g, edge.open); mapped(g); clear(g, (e) => far(e, CAMP) < 8 || far(e, POST) < 9 || VILLAGES.some((v) => far(e, v.at) < 6));
    const C = put(g, 'chandragupta', 0, CAMP.x, CAMP.y)[0]; C.umbrella = true; const K = put(g, 'chanakya', 0, CAMP.x - 3, CAMP.y + 3)[0]; K.fled = true;
    ranks(g, 'swordsman', 0, CAMP.x, CAMP.y - 6, 16, 8); ranks(g, 'spearman', 0, CAMP.x - 8, CAMP.y - 4, 16, 6, 1.4); ranks(g, 'archer', 0, CAMP.x + 8, CAMP.y - 4, 12, 6, 1.4); ranks(g, 'longbowman', 0, CAMP.x, CAMP.y - 2.5, 10, 5, 1.4); ranks(g, 'horseman', 0, CAMP.x, CAMP.y + 3, 10, 5);
    VILLAGES.forEach((v, k) => { let row = -1; for (const [t, n] of Object.entries(v.men)) for (const u of station(ranks(g, t, 1, v.at.x, v.at.y + (row += 1.6), many(g, n), 6, 1.4))) u.v = k; });
    const B = put(g, 'bhaddasala', 1, POST.x, POST.y - 2)[0]; B.umbrella = true;
    const host = [B, ...ranks(g, 'elephant', 1, POST.x, POST.y + 6, 7, 7, 3), ...ranks(g, 'chariot', 1, POST.x, POST.y + 2.5, many(g, 6), 6, 3), ...ranks(g, 'spearman', 1, POST.x - 10, POST.y, many(g, 24), 6), ...ranks(g, 'swordsman', 1, POST.x + 10, POST.y, many(g, 24), 6), ...ranks(g, 'archer', 1, POST.x, POST.y - 5, many(g, 20), 10)]; for (const u of station(host)) u.host = 1;
    g.task.first = host.length;
  },

  judge(g) {
    const T = g.task, C = hero(g, 'chandragupta', 'Chandragupta Maurya'), lvl = g.difficulty, done = (end, over) => { T.end = end; g.over = over; }; mend(g);
    const once = (key, text, at, bad) => { if (T.said[key]) return; T.said[key] = 1; say(g, text, bad); if (at) ping(g, at); };
    if (!C) return done('king', 'defeat');
    let us = soldiers(g, 0), foes = soldiers(g, 1); const host = foes.filter((u) => u.host); let B = host.find((u) => u.type === 'bhaddasala');

    // ---- the villages
    T.v.forEach((v, k) => {
      const V = VILLAGES[k], my = us.filter((u) => far(u, V.at) < NEAR).length, his = foes.filter((u) => far(u, V.at) < NEAR + 1).length;
      if (!v.mine) { v.grip = my >= 6 && !his ? v.grip + 1 : Math.max(0, v.grip - 1); if (v.grip === 2) { T.gain = Math.max(T.gain, g.time - 60); once('talk', 'The Nanda soldiers are gone. Now sit down with the people. It takes a while before they trust us.', V.at); } if (v.grip > TALKS[lvl] || T.won) {
        v.mine = 1; v.grip = 0; T.gain = g.time; flag(g, V, 0);
        if (!T.won) { if (!v.gave) { v.gave = 1; for (const u of station(ranks(g, 'spearman', 0, V.at.x, V.at.y + 1, 6, 6))) u.keeps = 1, called(u, 'Man of the Village', 'He has a spear since this morning, and he will not give his village back.'); } for (const u of us) if (far(u, V.at) < 12) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.35);
          if (!T.said.first) once('first', 'The first village. Leave ten men here, and thank the people.', V.at); else say(g, `The ${V.name.replace(/^[A-Z]/, (c) => c.toLowerCase())} is with us. Six of its men take up spears, but alone they cannot hold it. Leave ten of ours.`); T.raid ||= g.time + 26; }
      } } else { v.grip = his >= 2 && !my ? v.grip + 1 : 0; if (v.grip === 1) { say(g, `Nobody guards the ${V.name.replace(/^[A-Z]/, (c) => c.toLowerCase())}!`, true); ping(g, V.at); }
        if (v.grip > 7) { v.mine = 0; v.grip = 0; T.lost++; flag(g, V, 1); say(g, T.lost === TRUST[lvl] - 1 ? `The ${small(V.name)} is lost too. If it happens once more, nobody will open the door to us.` : `The ${small(V.name)} is lost again. Its grain goes to the city.`, true); ping(g, V.at); for (const u of station(foes.filter((u) => far(u, V.at) < NEAR + 1))) { u.v = k; u.host = 0; u.raid = 0; } } }
      if (g.time > (v.cart ||= 6 + k * 6)) { v.cart = g.time + 40; if (!T.won) { const [c] = put(g, 'supplycart', 1, V.at.x, V.at.y + 3); if (c) { c.fled = true; c.v = k; c.to = v.mine ? 'camp' : 'city'; } } }
    });
    const held = T.v.filter((v) => v.mine).length;
    if (held >= 4 && !T.half) T.half = g.time + 25;
    if (T.half > 1 && g.time > T.half && !T.out && !T.won) {
      T.half = 1; const k = T.v.map((v, i) => i).filter((i) => T.v[i].mine).sort((a, b) => far(VILLAGES[a].at, POST) - far(VILLAGES[b].at, POST))[0]; let n = 0;
      if (k !== undefined) { for (const u of host) if (!u.def.hero && !u.raid && (u.type === 'elephant' ? u.id % 7 < 3 : n < T.first * 0.26)) { if (u.type !== 'elephant') n++; u.raid = 1 + k; u.post = null; } say(g, `Half of his army is coming out! It is going to the ${VILLAGES[k].name.replace(/^[A-Z]/, (c) => c.toLowerCase())}.`, true); ping(g, VILLAGES[k].at); T.raid = g.time + 80; }
    }
    if (held === 6 && !T.six && !T.won) { T.six = g.time; once('six', 'Six villages. In the city bread is getting expensive.'); }

    // ---- the grain: a cart goes to the city, or, when its village has turned or one of your men stops it, to your camp
    for (const c of mine(g, 1, 'supplycart')) {
      called(c, 'Grain Cart', 'The grain of one village. Ride up to it, and the driver turns round and takes it to our camp. Nobody harms him or his animals.');
      if (c.to === 'city' && (T.v[c.v].mine || us.some((u) => far(u, c) < 2.4))) { c.to = 'camp'; c.order = null; once('cart', 'A cart with taxes for the city. It has just changed its road.', c); }
      const goal = c.to === 'city' ? { x: GATE.x, y: GATE.y } : CAMP; if (far(c, goal) < 3.2) { leave(g, c); if (c.to === 'city') T.bread = Math.min(100, T.bread + CART); else { T.came++; for (const u of us) if (far(u, CAMP) < 14) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.3); if (T.came % 2 === 0 && us.length < 110) { ranks(g, T.came % 4 ? 'swordsman' : 'archer', 0, CAMP.x, CAMP.y - 3, 5, 5); if (T.said.fed && g.time > (T.told5 || -99) + 90) { T.told5 = g.time; say(g, 'More men have come to the camp. They wait there for orders.'); ping(g, CAMP); } } once('fed', 'The first grain is in the camp. Where there is food, men come to join us.', CAMP); } } else walk(g, c, goal, 2);
    }

    // before he has come out with everything his guard does not let him be wounded: they close around him and lead him back to the gate
    const he = mine(g, 1, 'bhaddasala')[0]; if (he && !T.out && !T.won && (he.fled || he.hp < he.maxHp * 0.5)) { he.fled = false; he.hp = he.maxHp * 0.5; B = he; once('guard', 'The guard closes around General Bhaddasala. He is not beaten while his army stands before the city: take the villages first.', POST, true); }
    if (he) he.behind = !T.out && !T.won && he.hp <= he.maxHp * 0.51;
    // ---- Bhaddasala: hunger thins his army; troops of it go for the village with fewest guards; at last he comes out with everything
    if (!T.won) {
      T.bread = Math.max(0, T.bread - EATS); const full = Math.round(T.first * (0.4 + 0.6 * Math.min(1, T.bread / 60)));
      if (!T.out && host.length < full && Math.round(g.time) % { easy: 9, standard: 9, hard: 7 }[lvl] === 0) for (const u of station(put(g, ['spearman', 'swordsman', 'archer'][Math.round(g.time / 4) % 3], 1, POST.x + (Math.round(g.time) % 17) - 8, POST.y - 1))) u.host = 1; // as long as there is bread, others come for those who fell
      if (T.bread < 60) {
        const may = Math.round(T.first * (0.4 + 0.6 * T.bread / 60)), at = host.filter((u) => !u.def.hero && !u.raid && u.type !== 'elephant'); if (host.length > may && at.length && !us.some((u) => far(u, at[at.length - 1]) < 10)) { leave(g, at[at.length - 1]); once('hunger', 'Soldiers are leaving the city by night. They are hungry.', POST); }
      }
      if (T.raid && !T.out && g.time > T.raid && held) {
        T.raid = g.time + RAID[lvl] * (1 - 0.07 * held); const worth = (k) => near(g, 0, VILLAGES[k].at, 9).length + far(VILLAGES[k].at, POST) / 14, k = T.v.map((v, i) => i).filter((i) => T.v[i].mine).sort((a, b) => worth(a) - worth(b))[0], at = host.filter((u) => !u.raid && !u.def.hero);
        const men = [...at.filter((u) => u.type === 'swordsman').slice(0, many(g, 5)), ...at.filter((u) => u.type === 'spearman').slice(0, many(g, 4))]; if (men.length > 4) { for (const u of men) { u.raid = 1 + k; u.post = null; } if (!T.said.wants) once('wants', 'General Bhaddasala wants the village back. Do not let him have it!', VILLAGES[k].at, true); else { say(g, `His men are marching to the ${VILLAGES[k].name.replace(/^[A-Z]/, (c) => c.toLowerCase())}!`, true); ping(g, VILLAGES[k].at); } }
      }
      const slow = g.time > T.gain + REST[lvl]; if (!T.out && ((T.six && held === 6 && g.time > T.six + 30 && (T.bread < 20 || g.time > T.six + 120)) || slow)) { T.out = g.time; T.late = slow ? 1 : 0; { const k = aimOf(T); T.goes = held && !T.late ? k : -1; say(g, T.goes < 0 ? 'General Bhaddasala is coming out with all that he has. He is looking for Chandragupta Maurya!' : `General Bhaddasala is coming out with all that he has, to the ${small(VILLAGES[k].name)}. Bring every man there, and keep Chandragupta Maurya behind them.`, true); ping(g, POST); if (T.goes >= 0) ping(g, VILLAGES[k].at); } for (const u of host) { u.post = null; u.raid = 0; } if (slow && held < 3) for (const [type, n] of [['swordsman', 22], ['spearman', 22], ['archer', 14], ['elephant', 5]]) for (const u of ranks(g, type, 1, POST.x + (type === 'archer' ? 9 : -9), POST.y + (type === 'spearman' ? 3 : 0), Math.round(n * (3 - held) / 2), 8)) u.host = 1; } // whoever lets the villages wait has the whole country against him
      if (T.out) { for (const u of host) if (!u.order) { const close = us.some((o) => far(o, u) < 13); if (close) hunt(g, [u]); else { const k = T.late ? undefined : aimOf(T); if (k !== undefined && k !== T.goes) { T.goes = k; say(g, `General Bhaddasala turns to the ${small(VILLAGES[k].name)}!`, true); ping(g, VILLAGES[k].at); } const p = k !== undefined ? VILLAGES[k].at : C; g.cmdMove([u], p.x + (u.id % 7) - 3, p.y + (u.id % 5) - 2, true); } } }
      else { guard(g, host.filter((u) => !u.raid), 14); const close = host.filter((u) => !u.raid && us.some((o) => far(o, u) < 12)); if (close.length) hunt(g, host.filter((u) => !u.raid && us.some((o) => far(o, POST) < 20))); }
      for (const u of host) if (u.raid && !u.order) { const at = VILLAGES[u.raid - 1].at, o = us.find((q) => far(q, u) < 8); if (o) g.cmdAttack([u], o); else if (far(u, at) > 4) g.cmdMove([u], at.x + (u.id % 5) - 2, at.y + (u.id % 3), true); }
      guard(g, foes.filter((u) => !u.host && u.post), 9);
      if (T.out && soldiers(g, 1).filter((u) => u.host).length < T.first * (B ? 0.14 : 0.35)) {
        T.won = g.time; once('beaten', 'General Bhaddasala is wounded and is led from the field. His men lay down their arms.', POST); for (const u of soldiers(g, 1)) leave(g, u); for (const e of g.ents) if (!e.dead && e.type === 'gate_x') { g.stand(e, false); e.dead = true; }
        once('gate', 'The gate of the palace is open. Nobody is to take anything!', PALACE);
      }
    }
    us = soldiers(g, 0); if (T.won && far(C, PALACE) < 5) return done('won', 'victory');
    if (T.lost >= TRUST[lvl] && !T.won) return done('villages', 'defeat');
    if (us.length < 14 && !T.won) return done('men', 'defeat');
    if (T.gain && !held) { T.none = (T.none || 0) + 1; if (T.none > 25) return done('villages', 'defeat'); } else T.none = 0;
  },

  rings: (g) => (g.task.won ? [{ x: PALACE.x, y: PALACE.y, r: 5, name: 'Palace' }] : VILLAGES.map((v, k) => ({ x: v.at.x, y: v.at.y, r: NEAR, bad: !g.task.v[k].mine, name: v.name.replace('Village by the ', '').replace(' village', '') }))),

  tasks(g) {
    const T = g.task, us = soldiers(g, 0), held = T.v.filter((v) => v.mine).length, C = mine(g, 0, 'chandragupta')[0], out = [];
    if (T.won) return ['General Bhaddasala is beaten', 'Bring Chandragupta Maurya into the palace'];
    out.push({ text: `Villages with us: ${held} of 6`, bar: held / 6 }); out.push({ text: `Bread in the city: ${Math.round(T.bread)}%`, bar: T.bread / 100 }); out.push(`Army of General Bhaddasala: ${soldiers(g, 1).filter((u) => u.host).length} men`);
    out.unshift(T.out ? { text: `Beat General Bhaddasala in the field${T.goes >= 0 && !T.late ? `: he goes to the ${small(VILLAGES[T.goes].name)}` : ''}`, bad: true } : held === 6 ? 'Gather the men: General Bhaddasala must come out soon' : `Take the next village: the ${small(VILLAGES.map((v, k) => k).filter((k) => !T.v[k].mine).sort((a, b) => far(VILLAGES[b].at, POST) - far(VILLAGES[a].at, POST)).map((k) => VILLAGES[k].name)[0])}`);
    const calmly = []; VILLAGES.forEach((v, k) => { if (T.v[k].mine) { const at = us.filter((u) => far(u, v.at) < NEAR + 1.5), own = at.filter((u) => !u.keeps).length, n = at.length, raid = mine(g, 1).filter((u) => u.raid === k + 1).length; if (own >= 6 && !raid) calmly.push(v.name.replace('Village by the ', '').replace(' village', '')); else out.push({ text: `${v.name.split(' ').at(v.name.startsWith('Village') ? -1 : 0)}: ${own} of ours, ${n - own} of its men${raid ? `, ${raid} coming` : ''}`, bad: own < 6 || raid > n }); } else if (T.v[k].grip > 1) out.push(`${v.name.split(' ').at(v.name.startsWith('Village') ? -1 : 0)}: talking, ${Math.max(0, TALKS[g.difficulty] - T.v[k].grip)} s`); });
    if (calmly.length) out.push(`Well guarded: ${calmly.join(', ')}`); return out;
  },
  risks: (g) => { const T = g.task, C = mine(g, 0, 'chandragupta')[0]; return [...(C ? [alive('Chandragupta Maurya', C)] : []), ...(T.won ? [] : [{ text: `Villages lost ${T.lost}, at most ${TRUST[g.difficulty] - 1}`, bad: T.lost >= TRUST[g.difficulty] - 2 && T.lost > 0, more: true }]), ...(T.out || T.won ? [] : [{ text: `General Bhaddasala waits ${Math.max(0, Math.round((T.gain + REST[g.difficulty] - g.time) / 10) * 10)} s`, bad: T.gain + REST[g.difficulty] - g.time < 60, more: true }])]; },

  truth: '<b>What happened at Pataliputra:</b> Samrat Chandragupta Maurya overthrew the Nandas and founded the house of the Mauryas. That much is sure. How he did it is not. A Buddhist book names the general Bhaddasala and counts the dead in numbers that no field could hold. A stage play, written some eight hundred years later, is full of spies, forged letters and poison girls. It has shaped the story ever since. Greek writers say that the last Nanda was not loved, and that people spoke badly of his family. We hear that only from people who had no reason to speak for him.',
  ending(g) {
    if (g.over === 'victory') return ['The palace is open', 'The palace was taken, and now the people looked at Chandragupta Maurya as they had once looked at the Nanda king. He had to rule well.'];
    return [{ king: 'Chandragupta Maurya is wounded and carried away', villages: 'Nobody trusts him any more' }[g.task.end] || 'The army is gone', { king: 'Without Chandragupta Maurya the villages went back to the Nanda king. Next time: keep him behind his soldiers when General Bhaddasala comes out.', villages: 'The villages were left without guards, and the Nanda king took them back one by one. Next time: hold what is won before taking more.' }[g.task.end] || 'Too few men were left to hold a single village. Next time: do not meet the army of General Bhaddasala before hunger has thinned it.'];
  },
};

// ================================================================ 3. Five Hundred Elephants, 305 to 303 BCE. The ground: docs/places/seleucus.md.
// No battle is proven, only a treaty. So nobody has to be beaten here. Columns come to three crossings; where they see enough elephants and men they stand for a while and turn back without a blow.
// Where they see too few they come over, and every man who falls, on either side, makes the war more bitter. Whoever goes over the river after them does the same. In the end two kings must sit at one table.
const slope = ([x, y], [nx, ny], name) => ({ name, at: spot(x, y), n: [nx, ny], near: spot(x + nx * 9, y + ny * 9), far: spot(x - nx * 7.5, y - ny * 7.5) });
export const CROSS = [slope(indus.marks.Hund, [0.8, 0.6], 'Upper crossing'), slope(indus.marks.Middle, [0.8, 0.6], 'Middle crossing'), slope(indus.marks.Attock, [0.98, -0.2], 'Lower crossing')];
export const HOME = spot(70, 64), TENT = spot(57, 55), THEIRS = spot(27, 36), SEEN = 8.5;
const NEED = { easy: 0.55, standard: 0.7, hard: 0.95 }, LEAST = { easy: 1, standard: 2, hard: 3 }, ANGER = { easy: 1.1, standard: 1.1, hard: 1.7 }, STARE = 15, PATIENCE = { easy: 26, standard: 28, hard: 10 }, GAP = { easy: 34, standard: 34, hard: 10 }; // how much they must see; so many elephants at least; what one dead man costs; how long they stand and look; how long they wait before they come over when they see too few; the rest between two tries
const WEARY = { easy: 0.7, standard: 0.7, hard: 1 }, SPENT = 45, HELD = { easy: 62, standard: 62, hard: 40 }, LAST = { easy: 50, standard: 45, hard: 36 }; // HELD: so many seconds he may hold a crossing before his whole army follows; LAST: so long before the last try, which goes for all three, the ferrymen tell of it // how fast a marching elephant tires (from 100 down); below SPENT it is slow and counts only 2
// one after another. A column with a second place turns there at the last moment: such a column has left its baggage in the camp, and whoever listens to the ferrymen knows it. 0 is up the river, 2 down; on every second land the two are changed.
const PLAN = [{ to: [[0]], need: 16 }, { to: [[2, 1]], need: 22 }, { to: [[0], [2]], need: 22 }, { to: [[1, 0]], need: 26 }, { to: [[2], [1, 0]], need: 22 }, { to: [[0, 1], [2, 1]], need: 28 }, { to: [[0], [1], [2]], need: 15 }];
export const need = (g, k) => PLAN[k] ? Math.round(PLAN[k].need * NEED[g.difficulty]) : 0;
export const seen = (g, c) => { const us = near(g, 0, CROSS[c].near, SEEN), el = us.filter((u) => u.def.cls === 'elephant').length; return { el, all: Math.floor(us.reduce((s, u) => s + (u.def.hero ? 6 : u.def.cls === 'elephant' ? (u.weary ? 2 : 4) : 0.5), 0)) }; };
const over = (u) => { const c = CROSS.reduce((a, b) => (far(u, b.at) < far(u, a.at) ? b : a)); return (u.x - c.at.x) * c.n[0] + (u.y - c.at.y) * c.n[1] < -5; }; // he stands on the other bank

export const seleucus = {
  names: ['Mauryas', 'King Seleucus'], flags: ['maurya', 'seleucid'], weather: 'fair', nobuild: true, notrain: true, folk: true,
  village: { guard: 0.7, keep: ['elephant'], most: 100, foe: 'King Seleucus', raises: { town: ['villager'], barracks: ['spearman', 'swordsman', 'guardsman'], range: ['archer', 'longbowman'], stable: ['horseman'], elephantpen: ['elephant'] } },
  land: indus.with({
    starts: [[70, 64], [27, 36]], wells: 0, soil: [1.1, 1.02, 0.8],
    keep: (x, y) => Math.hypot(x - 70, y - 64) < 11 || Math.hypot(x - 27, y - 36) < 11 || CROSS.some((c) => Math.hypot(x + O - c.at.x, y + O - c.at.y) < 15),
    sights: [['well', 88, 62], ['haystack', 91, 64], ['well', 62, 96], ['cart', 64, 98]],
  }),
  story: 'Seleucus was one of Alexander’s generals. Now he called himself king, and he wanted back what Alexander had once held on the Indus. But now it belonged to Samrat Chandragupta Maurya. Seleucus had crossed the river with soldiers who had marched through half the world. But he had another enemy at home in the west, and he could not stay long. Every week cost him more than it cost the Samrat. Do not destroy him. Show him at three crossings that the Samrat is too strong, and then have a tent put up.',
  hint: 'Gather, build and train soldiers first. Hold the three crossings with elephants, let his army live, and wait until he sends a messenger.',

  setup(g) {
    begin(g, { step: -1, next: 77, mirror: g.seed % 2, cols: [], anger: 0, safe: [0, 0, 0], said: {}, dead: 0, lost: [0, 0, 0] }); for (const p of g.players) { p.age = 2; p.popCap = 300; }
    for (const [x, y] of [[4, -7], [8, -3], [8, 3], [3, 7], [-2, 9]]) calm(raise(g, 'camp', 0, Math.floor(HOME.x) + x, Math.floor(HOME.y) + y));
    for (const [x, y] of [[-8, -4], [-4, -8], [2, -9], [-9, 1], [-7, 6], [-1, 8]]) calm(raise(g, 'camp', 1, Math.floor(THEIRS.x) + x, Math.floor(THEIRS.y) + y));
    for (const [x, y] of [[87, 58], [91, 60], [85, 62], [60, 93], [64, 94], [61, 98]]) calm(raise(g, 'house', 0, O + x, O + y));
    know(g, indus.open); mapped(g); clear(g, (e) => far(e, HOME) < 9 || far(e, THEIRS) < 9 || CROSS.some((c) => far(e, c.near) < 8 || far(e, c.far) < 7));
    const C = put(g, 'chandraguptaking', 0, HOME.x - 3, HOME.y - 2)[0]; C.umbrella = true; const K = put(g, 'chanakya', 0, HOME.x + 3, HOME.y - 1)[0]; K.fled = true;
    ranks(g, 'elephant', 0, HOME.x - 8, HOME.y - 6, 9, 5, 3); ranks(g, 'spearman', 0, HOME.x - 10, HOME.y + 3, 14, 7, 1.4); ranks(g, 'swordsman', 0, HOME.x + 1, HOME.y - 11, 14, 7, 1.4); ranks(g, 'archer', 0, HOME.x - 9, HOME.y + 7, 12, 6, 1.4); ranks(g, 'horseman', 0, HOME.x + 1, HOME.y + 3, 8, 4);
    for (const c of CROSS) put(g, 'ferryman', 0, c.near.x - c.n[0] * 2 - c.n[1] * 7, c.near.y - c.n[1] * 2 + c.n[0] * 7)[0].fled = true;
    const S = put(g, 'seleucus', 1, THEIRS.x, THEIRS.y)[0]; S.fled = true; S.umbrella = true; for (const u of ranks(g, 'companion', 1, THEIRS.x + 4, THEIRS.y + 1, 4, 2)) { called(u, 'Horseman of King Seleucus', 'He has ridden here from Babylon.'); u.fled = true; u.guard = 1; }
  },

  judge(g) {
    const T = g.task, C = hero(g, 'chandraguptaking', 'Samrat Chandragupta Maurya'), S = mine(g, 1, 'seleucus')[0], lvl = g.difficulty, done = (end, over) => { T.end = end; g.over = over; }; mend(g);
    const once = (key, text, at, bad) => { if (T.said[key]) return; T.said[key] = 1; say(g, text, bad); if (at) ping(g, at); }, all = mine(g, 1), us = soldiers(g, 0);
    for (const u of all) if (u.type === 'phalangite') called(u, 'Pikeman of King Seleucus', 'His pike is longer than three men. He has marched through half the world and would like to go home.'); else if (u.type === 'companion') called(u, 'Horseman of King Seleucus', 'He has ridden here from Babylon.');
    if (!C) return done('king', 'defeat');
    if (g.time > 25) once('show', `Show them the elephants, some at every crossing. ${LEAST[lvl]} are the least that he takes seriously.`); if (g.time > 25 && !T.shown) { T.shown = 1; for (const c of CROSS) ping(g, c.near); }
    // ---- bitterness: the dead of both sides, and every man of yours on his bank
    const fallen = (T.sum ?? 0), now = us.length + all.filter((u) => u.col !== undefined).length + (T.home || 0); if (T.sum === undefined || T.fresh) T.sum = now; else if (now < fallen) { T.anger += (fallen - now) * ANGER[lvl]; T.dead += fallen - now; T.sum = now; } T.fresh = 0;
    const across = us.filter(over).length; T.across = across && !T.talk ? (T.across || 0) + 1 : 0; if (T.across > 3) { T.anger += 1.2; if (T.across % 12 === 4) say(g, 'We stand on his bank. Come back, or this will never end!', true); }
    T.anger = Math.max(0, Math.min(100, T.anger)); if (T.anger >= 50) once('bitter', 'Too many have died. Another fight like this, and nobody will want to talk.', null, true); if (T.anger >= 100) return done('bitter', 'defeat');

    // ---- elephants tire on the march and rest where they stand
    for (const u of us) if (u.type === 'elephant') { u.wind = Math.max(0, Math.min(100, (u.wind ?? 100) + (u.path ? -WEARY[lvl] * 1.9 : 1.1))); u.weary = u.weary ? u.wind < SPENT + 20 : u.wind < SPENT; u.breath = u.wind; pace(u, u.weary ? 1.15 : 0); if (u.weary) once('weary', 'The elephants are tired. A tired one frightens nobody. Let them stand and drink, and do not march them further than you must.', u, true); }

    // ---- the ferrymen say in time where he will try next: so the elephants can walk slowly and rest before he is there. On Hard nobody says it
    if (lvl !== 'hard' && !T.talk && !T.cols.length && T.step < 5 && T.told !== T.step + 1 && g.time > T.next - GAP[lvl] + 4) {
      T.told = T.step + 1; T.tell = PLAN[T.told].to.map(([c]) => (T.mirror ? 2 - c : c)); say(g, `The ferrymen see boats in the reeds. Next he will try ${T.tell.map((c) => `the ${CROSS[c].name.toLowerCase()}`).join(' and ')}. Send elephants there now, and let them rest.`, true); for (const c of T.tell) ping(g, CROSS[c].near);
    }
    // ---- the columns
    if (!T.talk && !T.cols.length && g.time > T.next) {
      T.step++; T.tell = null; const P = PLAN[T.step]; if (!P) T.talk = g.time; else {
        const side = (c) => (T.mirror ? 2 - c : c); P.to.forEach(([c0, c1], k) => { const c = side(c0), X = THEIRS.x - 7 - k * 6, Y = THEIRS.y - 12 + k * 7, men = [...ranks(g, 'phalangite', 1, X, Y, many(g, 16), 6, 1.3), ...ranks(g, 'companion', 1, X + 3, Y + 5, many(g, 6), 6), ...ranks(g, 'archer', 1, X, Y - 3, many(g, 5), 6, 1.3)]; for (const u of men) { u.col = k; u.fled = true; } T.cols.push({ to: c, turn: c1 === undefined ? null : side(c1), phase: 'march', good: 0, bad: 0, t: g.time }); }); T.fresh = 1;
        const where = T.cols.map((q) => `the ${CROSS[q.to].name.toLowerCase()}`).join(' and '), light = T.cols.filter((q) => q.turn !== null).length;
        if (T.step === 0) say(g, `He is trying ${where}. We have less than half a minute.`, true); else if (T.cols.length === 3) say(g, 'Now he tries all three at once. Divide the elephants!', true);
        else { say(g, `${T.cols.length === 2 ? 'Two columns are marching' : 'They are marching'} to ${where}!`, true); if (!light) say(g, 'The ferrymen say: they have all their baggage with them.'); else say(g, T.cols.length === light ? 'The ferrymen say: their baggage is still in the camp. Men who leave their baggage mean to turn round on the way.' : `The ferrymen say: only the column to the ${CROSS[T.cols.find((q) => q.turn === null).to].name.toLowerCase()} has its baggage with it.`); }
        for (const q of T.cols) ping(g, CROSS[q.to].near);
      }
    }
    T.cols.forEach((q, k) => {
      const men = all.filter((u) => u.col === k), P = PLAN[T.step], K = CROSS[q.to]; if (q.phase === 'gone') return;
      if (q.phase === 'march') {
        if (q.turn !== null && men.length && Math.min(...men.map((u) => far(u, K.far))) < (q.to === 1 ? 7 : lvl === 'hard' ? 9 : 14)) { q.to = q.turn; q.turn = null; say(g, `They turn! It was a trick. They are going to the ${CROSS[q.to].name.toLowerCase()}!`, true); ping(g, CROSS[q.to].near); }
        const at = CROSS[q.to].far; for (const u of men) walk(g, u, { x: at.x + (u.id % 7) * 0.8 - 2.4, y: at.y + (u.id % 5) * 0.8 - 1.6 }, 2.5); if (men.filter((u) => far(u, at) < 6).length > men.length * 0.75) { q.phase = 'stare'; once('hedge', 'Long spears on the other bank. They stand like a hedge.', at); } return;
      }
      const see = seen(g, q.to), ok = see.all >= need(g, T.step) && see.el >= LEAST[lvl]; q.good = ok ? q.good + 1 : 0; q.bad = ok ? 0 : q.bad + 1;
      if (q.phase === 'stare') {
        if (q.bad > PATIENCE[lvl]) { q.phase = 'fight'; for (const u of men) { u.fled = false; u.order = null; } say(g, `They see too few of us at the ${K.name.toLowerCase()}. They are coming over!`, true); ping(g, K.near); }
        else if (q.good >= STARE) q.phase = 'back';
        else if (q.bad === 2 && lvl !== 'hard') { say(g, `They look over at the ${K.name.toLowerCase()} and see too few of us. Send the nearest elephants, quickly!`, true); ping(g, K.near); }
      } else if (q.phase === 'fight') {
        for (const u of men) if (!u.order) { if (us.some((o) => far(o, u) < 12)) hunt(g, [u]); else if (far(u, K.near) > 4) g.cmdMove([u], K.near.x + (u.id % 5) - 2, K.near.y + (u.id % 3) - 1, true); }
        const his = men.filter((u) => far(u, K.near) < SEEN).length, my = us.filter((u) => far(u, K.near) < SEEN + 2).length; T.lost[q.to] = his >= 4 && my < 4 ? T.lost[q.to] + 1 : 0; if (T.lost[q.to] === 4) say(g, `He holds the ${K.name.toLowerCase()}. Drive him back, or show him the elephants!`, true); if (T.lost[q.to] > (T.step ? HELD[g.difficulty] : 62)) return done('crossing', 'defeat');
        if (q.good >= 7 || men.length < 5) { q.phase = 'back'; q.blood = 1; }
      }
      if (q.phase === 'back') {
        if (!q.turned) { q.turned = 1; T.safe[q.to] = 1; T.lost[q.to] = 0; if (!q.blood) T.anger = Math.max(0, T.anger - 8); for (const u of men) { u.fled = true; u.order = null; } if (!T.said.back) once('back', 'Let them go back over the water. Do not follow.', K.far); else if (T.step === 1) once('horses', 'Their horses will not go near the elephants.', K.far); else say(g, `They are leaving the ${K.name.toLowerCase()}.`); }
        for (const u of men) if (far(u, THEIRS) < 7) { T.home = (T.home || 0) + 1; leave(g, u); } else walk(g, u, THEIRS, 3); if (!men.some((u) => !u.dead && far(u, K.far) < 14 )) q.phase = 'gone';
      }
    });
    if (T.cols.length && T.cols.every((q) => q.phase === 'gone')) { T.cols = []; for (const u of all) if (u.col !== undefined && !u.dead) { T.home = (T.home || 0) + 1; leave(g, u); } T.next = g.time + (T.step === 5 ? LAST[lvl] : GAP[lvl]); if (T.step === 0) once('one', 'The first crossing is safe. He is trying the second.'); if (T.step === 5) { once('last', 'The ferrymen say: he is gathering every man. Next he will try all three crossings at once. Put elephants at each of them now.', null, true); for (const c of CROSS) ping(g, c.near); } }

    // ---- the tent
    if (T.talk) {
      once('west', 'A messenger from the west has reached his camp. He looks worried.', THEIRS); if (g.time > T.talk + 7) { if (!T.tent) { T.tent = 1; const b = calm(raise(g, 'camp', 0, Math.floor(TENT.x), Math.floor(TENT.y))); if (b) b.white = 1; } once('tent', 'A white tent on the bank. King Seleucus wants to talk.', TENT); }
      if (T.tent && S) {
        const many2 = us.filter((u) => u !== C && far(u, TENT) < 10).length; T.crowd = many2; const wait = many2 > 6; if (wait && far(S, TENT) < 26) { T.stands ||= g.time; if (g.time > T.stands + 40) { if (!T.back) { T.back = 1; say(g, 'The soldiers have understood. They go back to the camp by themselves.'); } for (const u of us) if (u !== C && !u.order && far(u, TENT) < 11) g.cmdMove([u], HOME.x + (u.id % 7) - 3, HOME.y + (u.id % 5) - 2, false); } }
        if (wait && far(S, TENT) < 26) once('crowd', 'He has stopped. There are too many soldiers at the tent. Send them away.', S, true);
        for (const u of [S, ...all.filter((q) => q.guard)]) { if (wait && far(u, TENT) < 24) u.order = null; else walk(g, u, { x: TENT.x - 3 - (u === S ? 0 : 3 + (u.id % 3)), y: TENT.y - 2 + (u === S ? 0 : (u.id % 4) - 2) }, 1.5); }
        if (far(S, TENT) < 5.5 && far(C, TENT) < 6) return done('won', 'victory');
      }
    }
  },

  rings: (g) => { const T = g.task; return T.tent ? [{ x: TENT.x, y: TENT.y, r: 5, name: 'Tent of the talks' }] : CROSS.map((c, k) => ({ x: c.near.x, y: c.near.y, r: SEEN, name: c.name, bad: T.cols.some((q) => q.to === k && q.phase !== 'gone' && q.phase !== 'back') || !!(T.tell && T.tell.includes(k)) })); },

  tasks(g) {
    const T = g.task, us3 = soldiers(g, 0), out = [];
    const late = (q) => (q.phase === 'stare' ? `, ${Math.max(0, PATIENCE[g.difficulty] - q.bad)} s` : '');
    if (!T.talk) CROSS.forEach((c, k) => { const q = T.cols.find((o) => o.to === k && o.phase !== 'gone' && o.phase !== 'back'), s = seen(g, k), n = need(g, T.step); const nm = c.name.split(' ')[0]; out.push(q ? { text: s.el < LEAST[g.difficulty] ? `${nm}: needs ${LEAST[g.difficulty]} elephants${late(q)}` : `${nm}: seen ${s.all}, need ${n}${s.all < n ? late(q) : ''}`, bar: Math.min(1, s.all / n), bad: s.all < n || s.el < LEAST[g.difficulty] } : T.tell && T.tell.includes(k) ? { text: s.el < LEAST[g.difficulty] ? `${nm}: he comes next, needs ${LEAST[g.difficulty]} elephants` : `${nm}: he comes next, strength ${s.all} of ${need(g, T.step + 1)}`, bar: Math.min(1, s.all / need(g, T.step + 1)), bad: s.all < need(g, T.step + 1) || s.el < LEAST[g.difficulty] } : `${nm}: ${s.all ? `strength ${s.all}${s.el < LEAST[g.difficulty] ? ', too few elephants' : ''}` : 'empty'}`); });
    else if (!T.tent) out.push('Wait for his answer'); else { out.push('Bring the Samrat to the tent'); if (T.crowd > 6) out.push({ text: `Men at the tent: ${T.crowd}, at most 6`, bad: true }); }
    if (!T.talk) { T.lost.forEach((n, k) => { if (n > 3) out.push({ text: `He holds the ${CROSS[k].name.toLowerCase()}: ${Math.max(0, (T.step ? HELD[g.difficulty] : 62) - n)} s to drive him back`, bar: 1 - n / (T.step ? HELD[g.difficulty] : 62), bad: true }); });
      if (T.step === 5 && !T.cols.length && T.said.last) out.push({ text: `All three at once in ${Math.max(0, Math.round(T.next - g.time))} s: elephants to each`, bad: true });
      const el = us3.filter((u) => u.type === 'elephant'), w = el.filter((u) => u.weary).length; out.push({ text: `Elephants: ${el.length - w} fresh, ${w} tired`, bad: w > el.length / 2 }); out.push('An elephant counts 4, a tired one 2', 'A man counts a half, the Samrat 6'); } out.push({ text: `Bitterness: ${Math.round(T.anger)}%`, bar: T.anger / 100, bad: T.anger > 50 }); return out;
  },
  risks: (g) => { const C = mine(g, 0, 'chandraguptaking')[0]; return [...(C ? [alive('Samrat Chandragupta Maurya', C)] : []), { text: `Dead on both sides: ${g.task.dead}`, bad: g.task.anger > 50 }]; },

  truth: '<b>What happened on the Indus:</b> there was a war, and it ended with a treaty. Whether there was a great battle nobody knows. Greek writers say that Seleucus gave up lands in the west and that the families were joined by a marriage. Who married whom they do not tell. In return he received five hundred elephants, and they helped him to win his great battle at home two years later. His envoy Megasthenes lived at Pataliputra and wrote a book about India. Only pieces of it are left. No Indian source mentions the war at all.',
  ending(g) {
    if (g.over === 'victory') return ['A treaty on the Indus', 'Two kings sat at one table. One went home with elephants, and the other kept the land.'];
    if (g.task.end === 'bitter') return ['Nobody wants to talk', 'The war had become so bitter that nobody wanted to talk. Next time: stop him, but leave him a way home.'];
    if (g.task.end === 'crossing') return ['He is over the river', 'His whole army was coming over the Indus. Next time: send elephants to every crossing before his men are there.'];
    return ['Samrat Chandragupta Maurya is wounded and carried away', 'Without him there was nobody who could make peace. Next time: send elephants to every crossing before his men are there, and keep the Samrat behind them.'];
  },
};
