// The campaign of Rani Durgavati of Garha. Stories: docs/writing/durgavati.json (they are spoken: whoever changes one must have it recorded again). The ground: docs/places/<chapter>.md.
// Baz Bahadur, between 1555 and 1560. Her soldiers live at home. They come only when they have seen the Rani, and then they walk to the pass by themselves. Three attacks come up the pass, and she is
// needed there too: so which villages, and when must she be back? Whoever was visited before the third attack also sends men into the woods behind the enemy, and they close the pass.
import { UNITS } from '../data.js';
import { T_FORD } from '../map.js';
import hills from '../lands/bazbahadur.js';
import valley from '../lands/narrai.js';
import gorge from '../lands/narrai2.js';
import { O, put, raise, clear, mend, mine, say, soldiers, health, hero, hunt, leave, clock, alive, atLeast, until, led, manned, unmanned } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, calm, off } from './pratap_land.js';

const NAMES = ['Garha', 'Malwa'], FLAGS = ['gondwana', 'malwa'];
const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' ? 2.6 : 1.5) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const faint = {}, unled = (type) => (faint[type] ||= { ...UNITS[type], atk: UNITS[type].atk * 0.7 });
const strong = {}, onHeight = (type) => (strong[type] ||= { ...UNITS[type], atk: UNITS[type].atk * 1.35, armor: (UNITS[type].armor || 0) + 3, range: UNITS[type].projectile ? UNITS[type].range + 1.5 : UNITS[type].range });

// ================================================================ 1. Baz Bahadur
export const PASS = spot(35, 62), WEST = spot(15, 88), REST = spot(41, 55), ROAD = [[20, 82], [26.5, 74.5], [31.6, 68], [35, 62]].map(([x, y]) => spot(x, y)), ROUND = [[9, 71], [11, 61], [20, 54.5], [24, 50], [31, 47], [38, 43.5], [42, 51], [36, 61]].map(([x, y]) => spot(x, y));
const HOLD = 8.5, SEEN = 6, STAY = 13, ALONE = 14; // STAY: seconds until the men of a village are ready; how far the height reaches; how near the Rani must come to a village; seconds the enemy must hold the pass alone
export const VILLAGES = [
  { at: spot(31, 43.5), men: { swordsman: 10, gondarcher: 6 }, say: 'The Rani is coming! The whole village runs to the road.' },
  { at: spot(47, 25), men: { gondarcher: 20 }, say: 'Twenty archers from the hills want to follow the Rani.' },
  { at: spot(71, 51.5), men: { spearman: 12, swordsman: 6 }, say: 'They have heard of the attack here too. The men are already putting on their shoes.' },
  { at: spot(86, 17), men: { spearman: 12, swordsman: 10, gondarcher: 6, ledelephant: 2 }, say: 'Singrampur is the largest village, and it brings two elephants.' },
];
const HOMES = [[[28, 40], [33, 39], [35, 43]], [[44, 22], [48, 21], [51, 24], [44, 27], [49, 28]], [[67, 49], [71, 47], [75, 50], [67, 54], [72, 55]], [[80, 13], [84, 11], [88, 13], [92, 16], [80, 18], [90, 20], [84, 22], [88, 23]]];
const FORT = { wall: [[45, 69], [51, 69], [51, 73], [54, 73], [54, 81], [42, 81], [42, 73], [45, 73]], houses: [[46, 70], [49, 70], [44, 74], [44, 79], [51, 75], [47, 79]] };
const COMES = [90, 242, 410], LATER = 42, ATTACK = [ // when; who comes up the road; who takes the path round the ridge
  [{ malwarider: 9, spearman: 12, archer: 7 }, null],
  [{ malwarider: 8, swordsman: 13, archer: 8 }, { malwarider: 8, swordsman: 5 }],
  [{ malwarider: 10, spearman: 12, archer: 8 }, { malwarider: 9 }],
], BEHIND = [ // the lines behind them, each LATER seconds after the one before; the Sultan comes with the very last
  [[{ swordsman: 5, archer: 2 }, null, 'More men are coming up behind them. Hold your ground!']],
  [[{ spearman: 8, archer: 3 }, null, 'A second line is climbing up the road.']],
  [[{ swordsman: 14, archer: 8 }, { malwarider: 6 }, 'The next line, and riders on the path round the ridge again!'], [{ bazbahadur: 1, malwarider: 14, swordsman: 12, ledelephant: 2 }, null, 'Sultan Baz Bahadur comes himself, with everybody he has.']],
];

export const bazbahadur = {
  names: NAMES, flags: FLAGS, weather: 'fair', nobuild: true, notrain: true,
  walkin: true,
  village: { standard: { war: { tire: 1100 } }, guard: 1, most: 90, foe: 'Sultan Baz Bahadur', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['gondarcher'] } },
  land: hills.with({ starts: [[35, 62], [15, 88]], wells: 0, sights: [['well', 31.5, 43.5], ['well', 47.5, 24.5], ['well', 71.5, 51.5], ['well', 86.5, 15.5], ['cart', 88.5, 18.5], ['haystack', 78.5, 32.5], ['haystack', 57.5, 19.5]] }),
  story: '<b>Rani Durgavati</b> was born a Chandel princess, and now she was the Rani of Garha. Her husband was dead and her son was still young, so she ruled for him over forests, hills and thousands of villages. Many of them were Gond villages. Baz Bahadur, the new Sultan of Malwa, thought that this would be easy. He was young, and he loved music. The Rani’s soldiers lived at home in their villages. They would come if they saw her. Ride to them, and bring them to the pass in time.',
  apart: 'Rani Durgavati does not go with the army. A click on her picture chooses her alone: lead her to the pass too, for her men need her there.',
  hint: 'Gather, build and train soldiers first. When the army is ready, visit the villages with the Rani’s elephant to gather men. Then wait in the pass, with the Rani beside her men: without her they lose heart.',

  setup(g) {
    begin(g, { wave: 0, s: 'wait', t: COMES[0], seen: VILLAGES.map(() => 0), came: 0, lost: 0, alone: 0, said: 0, shut: 0 });
    clear(g, (e) => far(e, PASS) < 7 || VILLAGES.some((v) => far(e, v.at) < 7) || far(e, WEST) < 6 || off(e.x, e.y, ROUND.map((p) => [p.x, p.y])) < 2.2);
    const W = FORT.wall, wall = (x, y) => { if (g.canPlace(0, 'wall', O + x, O + y, true)) calm(g.addBuilding('wall', 0, O + x, O + y, true)); };
    clear(g, (e) => e.x - O > 41 && e.x - O < 56 && e.y - O > 68 && e.y - O < 83);
    for (const [type, x, y] of [['gate_y', 42, 75], ['gate_x', 49, 81]]) if (g.canPlace(0, type, O + x, O + y, true)) calm(g.addBuilding(type, 0, O + x, O + y, true));
    W.forEach(([x, y], i) => { const [a, b] = W[(i + 1) % W.length]; for (let n = Math.max(Math.abs(a - x), Math.abs(b - y)), k = 0; k < n; k++) { const p = x + Math.sign(a - x) * k, q = y + Math.sign(b - y) * k; if (!(p === 42 && q > 74 && q < 79) && !(q === 81 && p > 48 && p < 53)) wall(p, q); } });
    for (const [x, y] of FORT.houses) calm(raise(g, 'house', 0, O + x, O + y));
    HOMES.forEach((row) => row.forEach(([x, y]) => calm(raise(g, 'house', 0, O + x, O + y)))); calm(raise(g, 'market', 0, O + 86, O + 19));
    for (const [x, y] of [[39, 55], [42, 57]]) calm(raise(g, 'camp', 0, O + x, O + y));
    put(g, 'durgavati', 0, O + 39, O + 58); ranks(g, 'gondarcher', 0, O + 36, O + 59, 10, 5); ranks(g, 'spearman', 0, O + 33, O + 64, 14, 7); ranks(g, 'swordsman', 0, O + 37, O + 62, 6, 3);
    g.task.all = soldiers(g, 0).length; know(g, hills.open); mapped(g); for (const p of g.players) p.popCap = 240;
  },

  judge(g) {
    const T = g.task, R = hero(g, 'durgavati', 'Rani Durgavati'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    let own = soldiers(g, 0), foes = mine(g, 1);
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'Your men are at home in four villages. Ride to those that you can reach, and be back at the pass in time.'); ping(g, VILLAGES[0].at); }
    if (T.said < 2 && g.time > COMES[0] - 25) { T.said = 2; say(g, 'Scouts report riders from Malwa in the valley.', true); ping(g, WEST); }
    const led = R && far(R, PASS) < HOLD + 3.5; // on the height they are strong, but only while she stands with them
    if (T.s === 'up' && !led && R && !R.housed && !T.told && foes.some((u) => far(u, PASS) < 12)) { T.told = 1; say(g, 'The men at the pass look round for the Rani. Without her they lose heart. Ride back!', true); ping(g, PASS); }
    T.away = T.s === 'up' && R && !led && !R.housed && foes.some((u) => far(u, PASS) < 14) ? (T.away || 0) + dt : 0; // who waits in vain for her goes home in the end
    if (T.away > 7) { const u = own.find((o) => o !== R && o.type !== 'ledelephant' && far(o, PASS) < 13); if (u) leave(g, u); if (!T.home) { T.home = 1; say(g, 'The Rani does not come. The first men leave the pass and go home to their villages.', true); } }
    for (const u of own) { const d = far(u, PASS) > HOLD || u === R ? UNITS[u.type] : led ? onHeight(u.type) : T.s === 'up' ? unled(u.type) : UNITS[u.type]; if (u.def !== d) u.def = d; }

    for (const u of own) if (u !== R) { const d = far(u, PASS); if (d < HOLD && !u.order && !u.kept) { u.firm = 1; u.kept = 1; } else if (u.kept && d > HOLD + 4) { delete u.firm; delete u.kept; } } // who stands in the pass holds his ground and does not run down to the enemy; the button for it still changes that

    // a village that has seen the Rani sends its men to the pass
    VILLAGES.forEach((v, k) => {
      if (T.seen[k] >= 1 || !R || far(R, v.at) > SEEN) return;
      if (!T.seen[k]) say(g, 'Stay for a moment, so that everybody can see the Rani and fetch his weapons.');
      T.seen[k] = Math.min(1, T.seen[k] + dt / STAY); if (T.seen[k] < 1) return;
      say(g, v.say); let n = 0;
      for (const [type, m] of Object.entries(v.men)) for (const u of put(g, type, 0, v.at.x + (n - 4) * 0.6, v.at.y + 2 + n / 6, m, 6)) { n++; T.all++; g.cmdMove([u], REST.x + (u.id % 7) - 3, REST.y + (u.id % 5) - 2, true); }
      if (T.seen.every((q) => q >= 1) && T.s !== 'up' && T.wave > 0) T.t = Math.min(T.t, g.time + 60);
    });

    // the three attacks, each in two or three lines. wait -> up -> run -> wait ...
    const climb = (men, round, part = 1) => { for (const [set, way] of [[men, 0], [round, 1]]) for (const [type, n] of Object.entries(set || {})) for (const u of put(g, type, 1, WEST.x + way * -2, WEST.y, UNITS[type].hero ? 1 : many(g, n * part), 7)) { u.way = way; u.leg = 0; if (!u.def.hero) T.hp += u.hp; } ping(g, ROAD[0]); };
    if (T.s === 'wait' && g.time > T.t) {
      const [men, round] = ATTACK[T.wave++]; T.s = 'up'; T.t0 = T.tl = g.time; T.told = 0; T.line = 0; T.hp = 0; climb(men, round);
      say(g, ['Let them climb. The men in the pass hold their ground and strike whoever comes up.', 'They come again, and some of them take the path round the ridge, to be behind us!', 'The whole army of Malwa is coming. The first line is on the road.'][T.wave - 1], T.wave > 1);
    }
    if (T.s === 'up' && BEHIND[T.wave - 1][T.line] && g.time > T.tl + LATER) { const [men, round, words] = BEHIND[T.wave - 1][T.line++]; T.tl = g.time; climb(men, round, g.difficulty === 'hard' ? 0.55 : 1); say(g, words, true); }
    own = soldiers(g, 0); foes = mine(g, 1);
    const last = T.wave === 3, sultan = foes.find((u) => u.type === 'bazbahadur'), up = foes.filter((u) => !u.fled), hp = up.reduce((s, u) => s + (u === sultan ? 0 : u.hp), 0), all3 = T.s === 'up' && !BEHIND[T.wave - 1][T.line] && g.time > T.tl + 24; // all3: every line has come
    if (sultan && (!all3 || hp > T.hp * 0.2)) { sultan.fled = false; sultan.hp = Math.max(sultan.hp, sultan.maxHp * 0.6); } // as long as his army stands, his wound alone decides nothing; in the end he gets away alone, as Ferishta tells
    if (T.s === 'up' && last && T.line > 1 && !T.shut && up.filter((u) => far(u, PASS) < 13).length > up.length * 0.3) {
      T.shut = 1; const n = T.seen.filter((v) => v >= 1).length; say(g, 'They are in the pass now. Close it behind them!'); ping(g, ROAD[1]);
      if (n) for (const [x, y] of [[25, 61], [37, 71]]) for (const u of [...put(g, 'swordsman', 0, O + x, O + y, n * 2, 4), ...put(g, 'gondarcher', 0, O + x, O + y - 1, n * 2, 4)]) { T.all++; g.cmdMove([u], ROAD[2].x, ROAD[2].y, true); }
      own = soldiers(g, 0); // the helpers count among the living at once
    }
    if (all3 && (last ? !sultan || sultan.fled : hp < T.hp * 0.25)) {
      T.s = last ? 'won' : 'run'; T.t0 = g.time; { const all = T.seen.every((v) => v >= 1); T.t = all ? g.time + 45 : Math.max(COMES[T.wave] || 0, g.time + 75); T.full = all; } for (const u of foes) { u.fled = true; u.order = null; }
      say(g, last ? 'Sultan Baz Bahadur turns his horse and escapes alone. What is left of his army runs down the pass.' : T.wave === 1 ? 'The first attack is beaten. They will come again.' : T.full ? 'The second attack is beaten. All four villages have sent their men. Gather everybody in the pass: the last attack comes soon.' : 'The second attack is beaten. Now is the time to visit another village.');
    }
    if (T.s === 'run' && (!foes.length || g.time > T.t)) T.s = 'wait'; // a rider who lost his way home does not hold up the next attack

    let ways = 12; const go = (u, p, slack, attack) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - p.x, u.order.y - p.y) > 4)) && --ways >= 0) g.cmdMove([u], p.x, p.y, attack); };
    for (const u of mine(g, 0)) if (u.fled && u !== R) { if (far(u, REST) < 5) leave(g, u); else go(u, REST, 3, false); } // a wounded elephant is led away
    for (const u of foes) {
      if (u.fled) { if (far(u, WEST) < 7) leave(g, u); else go(u, WEST, 3, false); continue; }
      if (u === sultan && hp > T.hp * 0.3 && g.time < T.tl + 45 && !own.some((o) => far(o, u) < 5)) { go(u, ROAD[1], 3, false); continue; } // he watches from below until half of his army is beaten
      const near = own.some((o) => far(o, u) < 7.5); if (near) { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; }
      const W = u.way ? ROUND : ROAD; while (u.leg < W.length && far(u, W[u.leg]) < 4.5) { u.leg++; u.order = null; }
      go(u, u.leg < W.length ? W[u.leg] : PASS, 2, true);
    }
    for (const u of own) if (u !== R && far(u, PASS) < 14 && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 6 && !foes.some((o) => !o.fled && far(o, u) < 10)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.035 * dt);

    T.lost = T.all - own.length; const foe = up.some((u) => far(u, PASS) < HOLD), us = own.some((u) => far(u, PASS) < HOLD); T.alone = foe && !us && T.s === 'up' ? T.alone + dt : 0;
    const done = (end, over) => { T.end = end; g.over = over; };
    if (!R) return done('rani', 'defeat');
    if (T.s === 'won') { if (g.time > T.t0 + 6) return done('won', 'victory'); return; }
    if (T.alone > ALONE) return done('pass', 'defeat');
    if (T.lost > T.all / 2) return done('men', 'defeat');
  },

  rings: (g) => [{ x: PASS.x, y: PASS.y, r: HOLD, name: 'Pass' }, ...VILLAGES.filter((v, k) => g.task.seen[k] < 1).map((v) => ({ x: v.at.x, y: v.at.y, r: SEEN, name: 'Village' }))],

  tasks(g) {
    const T = g.task, out = [], n = T.seen.filter((v) => v >= 1).length, R = mine(g, 0, 'durgavati')[0];
    if (T.alone > 0) out.push({ text: `They hold the pass: ${Math.ceil(ALONE - T.alone)}`, bad: true });
    out.push(T.s === 'up' ? { text: `Beat back attack ${T.wave} of 3 at the pass`, bad: true } : T.s === 'won' ? 'The pass is held' : `Attack ${T.wave + 1} of 3 at the pass in ${clock(Math.max(0, T.t - g.time))}`);
    const here = R ? T.seen.findIndex((v, k) => v > 0 && v < 1 && far(R, VILLAGES[k].at) <= SEEN) : -1; if (here >= 0) out.push({ text: 'The men of the village are fetching their weapons', bar: T.seen[here] });
    if (T.s !== 'won') out.push({ text: 'Rani Durgavati must stand with her men in the pass when the enemy comes', bad: T.s === 'up' && !!R && far(R, PASS) >= HOLD + 3.5 }); // led, as in judge
    out.push({ text: `Villages visited: ${n} of 4`, bar: n / 4 }, { text: `Alive: ${T.all - T.lost}. At least ${Math.ceil(T.all / 2)} must live`, bar: Math.min(1, 1 - T.lost / T.all) }, `Keep Rani Durgavati safe${health(R)}`); return out;
  },
  risks: (g) => { const T = g.task; return [T.alone > 0 && { text: `Pass lost in ${Math.ceil(ALONE - T.alone)}`, bad: true }, alive('Rani Durgavati', mine(g, 0, 'durgavati')[0]), atLeast(T.all - T.lost, Math.ceil(T.all / 2))]; },

  truth: '<b>What happened between 1555 and 1560:</b> Rani Durgavati beat Baz Bahadur. The historian Ferishta tells how. Gond foot soldiers held the top of a pass and drew the army of Malwa into a trap. The Sultan escaped alone. Most of the prisoners, Ferishta says, were killed. Abul Fazl, court writer of Padshah Akbar, adds that she always won against him. We do not know the exact year or place. We chose the pass below her fort of Singorgarh. The village visits and the three attacks are our invention. In 1561 the Padshah’s army first drove Baz Bahadur out of Malwa. After that the Mughal empire was her neighbour.',
  ending(g) {
    if (g.over === 'victory') return ['The pass is held', 'The pass was held, and the army of Malwa was gone. In the villages they told this story for a long time.'];
    return [{ rani: 'Rani Durgavati must leave the field', men: 'Too many are lost' }[g.task.end] || 'The pass is lost', 'The pass was open, and the riders of Malwa were in the valley. Too few had stood with the Rani in the pass.'];
  },
};

// ================================================================ 2. Narrai
// She said: do not hurry, let them come into the gorge, then we fall on them (Akbarnama). Here she is the bait herself: the riders follow only while they see her elephant. Whoever leads them slowly gets them
// all into the valley; at the end of the village she gives the sign, and those who hid in the woods come from four sides. Whoever hurries has the others outside, and they come later in good order.
export const MOUTH = spot(67.8, 62.6), SIGN = spot(81, 79), PLAIN = spot(50, 53), EVENING = 135, RUSH = [[20, { mughalhorse: 12, swordsman: 10, archer: 5 }], [76, { mughalhorse: 12, spearman: 8, swordsman: 8, archer: 6 }]];
const slow = {}, at = (type, speed, atk = 1) => (slow[`${type} ${speed} ${atk}`] ||= { ...UNITS[type], speed, atk: UNITS[type].atk * atk });
const CROWDED = { easy: 0.5, standard: 0.32, hard: 0.29 }, SECOND = { easy: 1, standard: 0.7, hard: 0.62 }; // how hard the riders strike while they are jammed in the gorge (troops stand close, so many of them reach somebody at once); how many come on foot afterwards
const TROOPS = 5, SIGHT = 16, EVERY = 5, GUNS = { easy: 440, standard: 410, hard: 360 }, WOODS = [[82, 62], [76, 82], [61, 67], [69, 56.5]], IN = [[72, 63.6], [77, 65], [81.5, 70]].map(([x, y]) => spot(x, y)); // seconds between two troops that ride in; the hidden places
const NARRAI = [[77, 68], [77, 72], [78, 75], [85, 66], [85, 69], [84, 73]], BARHA = [[47, 51], [51, 49], [55, 51], [49, 59], [53, 60]], CART = [[7.5, 17.1], [21.5, 31.3], [41.5, 46.9], [51.5, 54.9], [62.5, 60.3]].map(([x, y]) => spot(x, y));

export const narrai = {
  names: ['Garha', 'Mughals'], flags: ['gondwana', 'mughal'], weather: 'fair', nobuild: true, notrain: true,
  village: { guard: 0.6, keep: ['ledelephant'], most: 85, foe: 'Asaf Khan', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['gondarcher'] } },
  land: valley.with({ starts: [[81.8, 72], [50, 53]], wells: 0, sights: [['well', 81.5, 74.5], ['well', 53.5, 57.5], ['haystack', 45.5, 49.5], ['cart', 87.5, 63.5]] }),
  story: '<b>Rani Durgavati</b> was in danger. Asaf Khan, one of Padshah Akbar’s governors, had come with ten thousand horsemen. At first she had only five hundred men. Her minister Adhar advised her to wait. She answered that it is better to die with honour than to live in shame. Now about five thousand had gathered. Here at Narrai there were high hills all round, and two rivers, the Gaur and the Narmada. The way in was one narrow gorge. Asaf Khan’s cannon were still on the road. For one day he had none. Use this day.',
  hint: 'Gather, build and train soldiers first. Let the horsemen ride into the gorge, then fall on them from all sides before the cannon arrive.',

  setup(g) {
    begin(g, { in: 0, seen: -99, look: 0, sign: 0, said: 0, rout: 0 });
    clear(g, (e) => far(e, MOUTH) < 6 || off(e.x, e.y, [MOUTH, ...IN, SIGN].map((p) => [p.x, p.y])) < 5 || far(e, PLAIN) < 9 || off(e.x, e.y, CART.map((p) => [p.x, p.y])) < 2.5 || WOODS.some(([x, y]) => { const w = spot(x, y), to = [MOUTH, ...IN, SIGN].reduce((a, b) => (far(b, w) < far(a, w) ? b : a)); return far(e, w) < 4 || off(e.x, e.y, [[w.x, w.y], [to.x, to.y]]) < 1.8; })); // the hidden places have room to stand and a way out
    for (const [x, y] of [...NARRAI, ...BARHA]) calm(raise(g, 'house', 0, O + x, O + y)); for (const [x, y] of [[77, 84], [81, 85]]) calm(raise(g, 'camp', 0, O + x, O + y));
    put(g, 'durgavati', 0, O + 82, O + 74); ranks(g, 'spearman', 0, O + 81, O + 75, 14, 5); ranks(g, 'swordsman', 0, O + 81, O + 80, 8, 4); ranks(g, 'gondarcher', 0, O + 81, O + 82.5, 12, 5); ranks(g, 'ledelephant', 0, O + 83, O + 72, 2, 1);
    for (let k = 0; k < TROOPS; k++) for (const u of ranks(g, 'mughalhorse', 1, O + 62 - k * 4.8, O + 57.5 - k * 2.8, many(g, 12), 4)) u.troop = k;
    for (const u of [...ranks(g, 'spearman', 1, MOUTH.x - 1, MOUTH.y - 2, many(g, 8), 2), ...ranks(g, 'archer', 1, MOUTH.x - 4, MOUTH.y - 1, many(g, 7), 2)]) { u.post = { x: u.x, y: u.y }; u.firm = 1; }
    g.task.riders = mine(g, 1, 'mughalhorse').length;
    for (let k = 0; k < 3; k++) for (const u of put(g, 'cannon', 1, CART[0].x - k * 1.6, CART[0].y - k * 1.6)) { u.fled = true; u.gun = k; u.leg = 1; }
    know(g, valley.open); mapped(g); for (const p of g.players) p.popCap = 240;
  },

  judge(g) {
    const T = g.task, R = hero(g, 'durgavati', 'Rani Durgavati'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const guns = mine(g, 1, 'cannon'), foes = mine(g, 1).filter((u) => u.type !== 'cannon'), riders = foes.filter((u) => u.troop >= 0 && !u.fled);
    if (T.said < 1 && g.time > 3) { T.said = 1; say(g, 'They have taken the mouth of the gorge. Arjun Das is wounded there and carried away.', true); ping(g, MOUTH); }
    if (T.said < 2 && g.time > 11) { T.said = 2; if (!T.in) say(g, 'They do not trust the gorge. Lead the Rani towards them until they see her, then step back slowly through the village, but stay in their sight.', false, MOUTH); }
    if (R && R.order && !R.order.auto) T.led = 1; // the sign is given by the player, not by a wounded Rani who steps back
    if (!T.in && !T.sign && T.said < 2.5 && g.time > 45) { T.said = 2.5; say(g, 'The riders still wait outside the gorge. The Rani must show herself at the mouth, or they will come by themselves, and in good order.', true, MOUTH); }
    if (!T.in && !T.sign && g.time > 100) { T.in = 1; T.bold = 1; for (const u of riders) if (u.troop === 0) u.order = null; say(g, 'They are tired of waiting. The first troop rides in to look for the Rani!', true, MOUTH); }
    if (T.bold && !T.sign && R) T.seen = g.time;
    if (T.said < 3 && g.time > GUNS[g.difficulty] - 130) { T.said = 3; say(g, 'Far off, a slow line of dust. Those are the cannon.', true); const c = guns[0]; if (c) ping(g, c); }

    // they come in while they see her
    if (R && !R.housed && !T.sign) { // inside a house nobody sees her
      if (riders.some((u) => far(u, R) < SIGHT)) { T.seen = g.time; T.look += dt; }
      if (g.time - T.seen < 2 && T.in < TROOPS && T.look > T.in * EVERY) { if (!T.in++) say(g, 'They follow. Step back slowly with the Rani, but stay in their sight, until all of them are in.'); if (T.in === TROOPS) say(g, 'All of them are following now. Lead the Rani into the ring at the end of the village: that is the sign!', false, SIGN); for (const u of riders) if (u.troop === T.in - 1) u.order = null; }
      if (T.in && T.led && far(R, SIGN) < 4) {
        T.sign = g.time; say(g, 'Now! From the hills, from all sides!'); for (const u of riders) { u.order = null; if (u.troop < T.in) u.caught = 1; }
        for (const [x, y] of WOODS) for (const u of [...put(g, 'swordsman', 0, O + x, O + y, 6, 3), ...put(g, 'gondarcher', 0, O + x, O + y + 1, 6, 3)]) { const to = far(u, MOUTH) < 11 ? MOUTH : IN[1]; g.cmdMove([u], to.x, to.y, true); }
      }
    }
    if (T.sign && !T.late && T.in < TROOPS && g.time > T.sign + 24) { T.late = 1; for (let k = T.in; k < TROOPS; k++) for (const u of ranks(g, 'mughalhorse', 1, PLAIN.x + 2, PLAIN.y - 4 + k * 1.9, Math.max(3, 15 - many(g, 12)), 6)) u.troop = k; say(g, 'Not all of them had followed. The others come now, in good order!', true); ping(g, MOUTH); }

    const own = soldiers(g, 0); let ways = 14; const go = (u, p, slack, attack) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3)) && --ways >= 0) g.cmdMove([u], p.x, p.y, attack); };
    if (!T.rout && T.sign && (T.in >= TROOPS || T.late) && riders.length < T.riders * 0.3) { T.rout = g.time; for (const u of riders) { u.fled = true; u.order = null; } say(g, 'They are turning. After them, out of the gorge!'); ping(g, MOUTH); }
    if (T.sign && T.said < 4 && riders.length < T.riders * 0.6) { T.said = 4; say(g, 'The first riders are already looking for the way back.'); }
    for (const u of mine(g, 0)) if (u.fled && u !== R) { if (far(u, SIGN) < 6) leave(g, u); else go(u, SIGN, 3, false); }
    for (const u of foes) {
      if (u.fled) { if (far(u, PLAIN) < 6 || far(u, MOUTH) > 14) leave(g, u); else go(u, PLAIN, 3, false); continue; }
      const close = own.some((o) => far(o, u) < 6);
      if (u.post) { if (own.some((o) => far(o, u) < 7.5)) hunt(g, [u]); else if (!u.order && far(u, u.post) > 2) g.cmdMove([u], u.post.x, u.post.y, false); continue; }
      if (u.back && close) { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; }
      const inside = u.troop < T.in || T.late, d = T.sign && u.caught && g.time < T.sign + 32 ? at(u.type, 1.6, CROWDED[g.difficulty]) : T.late && !u.caught ? at(u.type, 3.4, 1.2) : !T.sign && u.x > MOUTH.x - 5 ? at(u.type, 0.6) : UNITS[u.type]; if (u.def !== d) u.def = d;
      if (close || (T.sign && inside && u.x > MOUTH.x)) { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; }
      if (u.back) { go(u, MOUTH, 2, true); continue; }
      if (!inside) continue;
      if (T.late && !u.caught) { go(u, IN[1], 3, true); continue; }
      if (R && g.time - T.seen < 6) { if (u.x < MOUTH.x) go(u, { x: MOUTH.x + 2, y: MOUTH.y + (u.id % 3) - 1 }, 1, false); else go(u, R, 5, false); } else if (u.order && u.order.t === 'move' && u.x > MOUTH.x) u.order = null;
    }
    guns.forEach((u) => { if (T.held) { u.order = null; return; } const left = CART.length - u.leg, d = at('cannon', 0.26 * 360 / GUNS[g.difficulty]); if (u.def !== d) u.def = d; if (u.leg < CART.length && far(u, CART[u.leg]) < 2.5) { u.leg++; u.order = null; } if (left && u.leg < CART.length) go(u, CART[u.leg], 1, false); });

    if (T.rout && !T.fresh && g.time > T.rout + 5) { // whoever paid dearly for the rout can still take the mouth of the gorge
      T.fresh = 1; const few = 30 - own.length; if (few > 0) { for (const [type, n] of [['swordsman', Math.ceil(few * 0.6)], ['gondarcher', Math.floor(few * 0.4)]]) if (n) for (const u of put(g, type, 0, SIGN.x, SIGN.y, n, 5)) g.cmdMove([u], MOUTH.x + 8, MOUTH.y + 3, true); say(g, 'More men come down from the hills, and gather with the Rani for the mouth of the gorge.'); }
    }
    if (T.second && !T.held && g.difficulty !== 'hard' && T.fresh < 4 && g.time > T.rout + 9 + 30 * T.fresh && own.length < 24) { // the fight for the mouth drags on: up to three times more men come
      T.fresh++; for (const [type, n] of [['swordsman', 7], ['gondarcher', 5]]) for (const u of put(g, type, 0, SIGN.x, SIGN.y, n, 5)) g.cmdMove([u], MOUTH.x + 5, MOUTH.y + 2, true); say(g, 'Twelve more men come from the villages on the hills, for the fight at the mouth of the gorge.');
    }
    if (T.rout && !T.second && g.time > T.rout + 9) { // the last thing he can send before the cannon are there
      T.second = 1; say(g, 'Asaf Khan sends men on foot, to hold the gorge for his cannon. Take it back before they stand firm!', true); ping(g, PLAIN);
      for (const [type, n, y] of [['swordsman', 14, 0], ['spearman', 16, 3], ['archer', 12, 6]]) for (const u of ranks(g, type, 1, PLAIN.x, PLAIN.y + y - 3, many(g, n * SECOND[g.difficulty]), 7)) { u.post = { x: MOUTH.x - 1 + (u.id % 5), y: MOUTH.y - 2 + (u.id % 4) }; }
    }
    const done = (end, over) => { T.end = end; g.over = over; };
    if (!R) return done('rani', 'defeat');
    if (T.second && !T.held && g.time > T.rout + 20 && foes.filter((u) => !u.fled).length < 5 && own.some((u) => far(u, MOUTH) < 9)) {
      T.held = g.time; T.rush = 0; ranks(g, 'gondarcher', 0, O + 77, O + 65, 10, 5); for (const u of foes) { u.fled = true; u.order = null; } say(g, 'The mouth of the gorge is ours again. Hold it until the evening!'); ping(g, MOUTH);
    }
    if (T.held) {
      if (T.rush < RUSH.length && g.time > T.held + RUSH[T.rush][0]) {
        const few = (g.difficulty === 'hard' ? 32 : 38) - own.length; if (few > 0) { for (const [type, n] of [['swordsman', Math.ceil(few / 2)], ['gondarcher', few >> 1]]) if (n) for (const u of put(g, type, 0, O + 77, O + 65, n, 4)) g.cmdMove([u], MOUTH.x + 2, MOUTH.y + 1, true); say(g, T.rush ? 'Men who were wounded in the morning have had their wounds bound, and come back to the mouth of the gorge.' : 'Men of the villages on the hills have heard the horns, and come to the mouth of the gorge.'); }
        say(g, T.rush ? 'They come once more, with everybody they can find.' : 'They want the gorge back before dark. Stand together where it is narrow!', true); ping(g, PLAIN);
        for (const [type, n] of Object.entries(RUSH[T.rush++][1])) for (const u of ranks(g, type, 1, PLAIN.x, PLAIN.y - 4, many(g, n * (g.difficulty === 'hard' ? 1 : 0.75)), 7)) u.back = 1;
      }
      for (const u of own) if (u.hp < u.maxHp && g.time - (u.lastHit || -99) > 6) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.03 * dt); // water and rest between the attacks
      for (const u of own) { const d = u.type !== 'durgavati' && far(u, MOUTH) < 8 ? onHeight(u.type) : UNITS[u.type]; if (u.def !== d) u.def = d; } // where it is narrow, only a few of them can fight at a time
      const theirs = foes.some((u) => !u.fled && far(u, MOUTH) < 6), ours = own.some((u) => far(u, MOUTH) < 9); T.alone = theirs && !ours ? (T.alone || 0) + dt : 0;
      if (T.alone > ALONE) return done('mouth', 'defeat');
      if (manned(g, foes.filter((u) => u.back && !u.fled)) && g.time > T.held + EVENING) return done('won', 'victory'); if (g.time > T.held + EVENING) unmanned(g, 'the gorge');
    } else if (g.time > GUNS[g.difficulty]) return done('guns', 'defeat');
    if (own.length < 6) return done('men', 'defeat');
  },

  rings: (g) => (g.task.sign ? (g.task.rout ? [{ x: MOUTH.x, y: MOUTH.y, r: 5, name: 'Mouth of the gorge' }] : ((l) => (l.length && !g.task.held ? [{ x: l.reduce((s, u) => s + u.x, 0) / l.length, y: l.reduce((s, u) => s + u.y, 0) / l.length, r: 6, bad: true }] : []))(mine(g, 1, 'mughalhorse').filter((u) => !u.fled && u.troop >= 0))) : [{ x: SIGN.x, y: SIGN.y, r: 4, name: 'Here the sign is given' }]),

  tasks(g) {
    const T = g.task, out = [], riders = mine(g, 1, 'mughalhorse').filter((u) => !u.fled && u.troop >= 0), left = Math.max(0, GUNS[g.difficulty] - g.time), R = mine(g, 0, 'durgavati')[0];
    if (!T.sign) { const n = riders.filter((u) => u.troop < T.in).length; out.push({ text: `Rani Durgavati shows herself and draws the riders into the gorge: ${n} of ${T.riders}`, bar: n / T.riders }); if (T.in && g.time - T.seen > 3) out.push({ text: 'They do not see the Rani any more, and stop', bad: true }); if (T.in) out.push(T.in < TROOPS ? 'Step back slowly with the Rani, stay in sight, until all of them follow. The other men wait at the ring' : 'Give the sign: lead the Rani into the ring at the end of the village'); }
    else out.push(T.held ? `Hold the mouth until evening: ${clock(Math.max(0, T.held + EVENING - g.time))}` : T.rout ? 'Take back the mouth of the gorge' : { text: `Drive the enemy out of the valley: ${riders.length} are left`, bar: 1 - riders.length / T.riders });
    if (T.alone > 0) out.push({ text: `They hold the mouth: ${Math.ceil(ALONE - T.alone)}`, bad: true }); if (!T.held) out.push({ text: `The cannon arrive in ${clock(left)}`, bad: left < 90 });
    out.push(`Keep Rani Durgavati safe${health(R)}`); return out;
  },
  risks: (g) => { const T = g.task; return [T.alone > 0 && { text: `Mouth lost in ${Math.ceil(ALONE - T.alone)}`, bad: true }, alive('Rani Durgavati', mine(g, 0, 'durgavati')[0]), !T.held && until('Cannon', GUNS[g.difficulty] - g.time), atLeast(soldiers(g, 0).length, 6, true)]; },

  truth: '<b>What happened at Narrai on the first day:</b> Rani Durgavati won. Abul Fazl, court writer on the other side, tells it like this. She rode her elephant in armour and told her men not to hurry. “Let the enemy come into the gorge,” she said, “then we fall on them.” About 300 Mughal soldiers died, and she chased the rest out of the valley. That evening she wanted to attack their camp by night. In the morning, she said, Asaf Khan would close the pass with his cannon. None of her officers agreed, and she gave way. The writer had no reason to make her look wise.',
  ending(g) {
    if (g.over === 'victory') return ['The valley is free', 'The valley was empty, and the enemy was outside it again. The cannon were still on the road, and the evening belonged to the Rani.'];
    return [{ rani: 'Rani Durgavati must leave the field', guns: 'The cannon are here', mouth: 'The mouth of the gorge is lost' }[g.task.end] || 'The valley is lost', 'The horsemen held the valley, and now the cannon were coming too. The way out was closed.'];
  },
};

// ================================================================ 3. The Second Day
// The council in the evening: go now, in the dark, with the few who follow, or wait for the morning, when all are there and his cannon too. By night the guns come along the road one after the other: fall on each
// from the wood and be gone before the riders are there. By day they shut the gorge, but they cannot shoot while their own men run back past them: then follow at their heels. Guns that were lost in the night are
// missing in the morning. And behind the Rani the river rises (told by Sleeman, 270 years later): after that nobody comes over the ford any more.
export const GATE = spot(41.3, 52.4), VILLAGE = spot(62, 65), CAMP = spot(11, 41.5), FORD = spot(67.5, 77), FOLK = spot(73, 83), WOOD = spot(47.5, 24), LINE = [[44, 54], [39.5, 50.3], [34, 47]].map(([x, y]) => spot(x, y));
const WAY = [[5, 32], [12, 36.8], [18.5, 41.3], [24.5, 42], [32.5, 46.7], [38, 50]].map(([x, y]) => spot(x, y)), COUNCIL = 40, STAND = { easy: 130, standard: 95, hard: 50 }, LOAD = { easy: 8, standard: 6.5, hard: 5 }, LATE = { easy: 16, standard: 12, hard: 5 }, HIDE = 7, JOIN = { easy: { swordsman: 6, gondarcher: 5 }, standard: { swordsman: 5, gondarcher: 4 }, hard: { swordsman: 3, gondarcher: 2 } }, START = [12, 70, 128], RUSHES = [28, 95, 165, 235, 305], RIVER = 130, LAST = 235, TAKE = 5, NAIL = 9, DAWN = 250; // seconds
const COME = [{ mughalhorse: 8, swordsman: 6, archer: 3 }, { mughalhorse: 9, swordsman: 6, spearman: 4, archer: 3 }, { mughalhorse: 10, swordsman: 7, spearman: 4, archer: 4 }, { mughalhorse: 9, swordsman: 8, spearman: 5, archer: 4 }, { mughalhorse: 11, swordsman: 8, spearman: 5, archer: 5 }];
const bank = {}, behind = (type) => (bank[type] ||= { ...UNITS[type], atk: UNITS[type].atk * 1.7, armor: (UNITS[type].armor || 0) + 6 }); // they stand behind a low bank of earth, as long as nobody runs through their line
const isGun = (u) => u.gun >= 0;

export const narrai2 = {
  names: ['Garha', 'Mughals'], flags: ['gondwana', 'mughal'], weather: 'fair', nobuild: true, notrain: true,
  // The battle opens with the village behind the gorge (js/missions/village.js): a few of the tired men stand, the others are called up and trained before the council.
  village: { at: [70, 66], keep: ['ledelephant'], res: { food: 1100, wood: 650, stone: 100, iron: 350 }, guard: 0.5, most: 85, comes: 'The council meets', near: 'The fires are lit. The officers are coming to the Rani: one minute more.', here: 'The officers sit down around the Rani.', dusk: 0.45, hard: { foes: 1.08 }, folk: [[73, 82, 4], [52, 57, 2]],
    raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['gondarcher'] } },
  night: (g) => { const T = g.task; return T.phase === 'day' ? Math.max(0, 0.85 - (g.time - T.day) / 25) : 0.85; },
  storm: (g) => { const T = g.task; return T.phase === 'day' ? Math.max(0, Math.min(0.6, (g.time - T.day - RIVER + 45) / 40)) : 0; },
  lights: (g) => [...g.ents.filter((e) => e.type === 'camp' && !e.dead).map((e) => ({ x: e.x, y: e.y, r: 4 })), ...g.ents.filter((e) => isGun(e) && !e.dead && !e.spent).map((e) => ({ x: e.x, y: e.y, r: 4.5 })), ...mine(g, 1).filter((u) => u.torch).map((u) => ({ x: u.x, y: u.y, r: 3 })), ...mine(g, 0, 'durgavati').map((e) => ({ x: e.x, y: e.y, r: 3 })), { x: VILLAGE.x + 1, y: VILLAGE.y + 2, r: 5 }],
  land: gorge.with({ starts: [[62.3, 66.3], [11.1, 41.7]], wells: 0, sights: [['well', 59.5, 68.5], ['well', 21.5, 44.5], ['cart', 66.5, 62.5], ['haystack', 27.5, 24.5]] }),
  story: 'It was evening, and the day’s victory was only a few hours old. <b>Rani Durgavati</b> sat with her officers around her. “The men are tired,” they said. “Let us wait for the morning.” She knew what the morning would bring, for the cannon were close. If she went now, she would go in the dark, with only those who would follow her. If she waited, all her men would be there. But Asaf Khan would have his guns at the mouth of the gorge. The Rani had to choose. Decide.',
  hint: 'Train men in the village first. Then choose between the night attack with few men and the morning battle against cannon.',

  setup(g) {
    begin(g, { phase: 'council', t: 0, gone: 0, there: 0, sent: 0, rush: 0, alarm: 0, said: 0, folk: 0, alone: 0 });
    clear(g, (e) => off(e.x, e.y, [...WAY, GATE, LINE[0], spot(53, 56), VILLAGE].map((p) => [p.x, p.y])) < 3.2 || far(e, VILLAGE) < 7 || off(e.x, e.y, [VILLAGE, FORD, FOLK].map((p) => [p.x, p.y])) < 2.5);
    for (const [x, y] of [[57, 62], [58, 66], [57, 70], [66, 61], [67, 65], [66, 69]]) calm(raise(g, 'house', 0, O + x, O + y)); for (const [x, y] of [[16, 38], [15, 45], [23, 47], [26, 38]]) calm(raise(g, 'house', 0, O + x, O + y));
    for (const [x, y] of [[60, 71], [63, 72]]) calm(raise(g, 'camp', 0, O + x, O + y)); for (const [x, y] of [[5, 39], [5, 43], [8, 46], [11, 48], [9, 42]]) calm(raise(g, 'camp', 1, O + x, O + y));
    put(g, 'durgavati', 0, O + 62, O + 63); ranks(g, 'swordsman', 0, O + 62, O + 65, 14, 5); ranks(g, 'gondarcher', 0, O + 62, O + 60, 14, 5); ranks(g, 'spearman', 0, O + 62, O + 68, 9, 5);
    know(g, gorge.open); mapped(g); for (const p of g.players) p.popCap = 260;
  },

  acts: (g) => (g.task.phase === 'council' ? [{ key: 'night', label: 'Attack tonight, with these few' }, { key: 'wait', label: 'Wait for the morning' }] : []),
  act(g, key) {
    const T = g.task; if (T.phase !== 'council') return;
    if (key === 'night') { T.phase = 'night'; T.t = g.time; say(g, 'Then we go now. The guns are still on the road, one behind the other. Take each of them in the dark, and hide in the wood before the riders come.'); ping(g, WAY[4]); }
    if (key === 'wait') { T.phase = 'wait'; T.t = g.time; T.there = 3; say(g, 'So they wait, and the fires burn down.'); }
  },

  judge(g) {
    const T = g.task, R = hero(g, 'durgavati', 'Rani Durgavati'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    let ways = 14; const go = (u, p, slack, attack) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3)) && --ways >= 0) g.cmdMove([u], p.x, p.y, attack); };
    if (T.said < 1 && g.time > 3 && T.phase === 'council') { T.said = 1; say(g, 'The council is silent. Everybody is looking at the Rani.'); }
    if (T.phase === 'council' && g.time > COUNCIL) this.act(g, 'wait');

    // ---- the night: three guns on the road
    if (T.phase === 'night') {
      if (T.sent < 3 && g.time > T.t + START[T.sent]) {
        const k = T.sent++, [M] = put(g, 'cannon', 1, WAY[0].x, WAY[0].y); M.gun = k; M.prize = 2; M.fled = true; M.leg = 1; M.firm = 1; M.cooldown = 1e9;
        for (const u of [...put(g, 'spearman', 1, M.x, M.y + 1.5, many(g, 5 + (g.difficulty === 'easy' ? 0 : k)), 3), ...put(g, 'swordsman', 1, M.x, M.y - 1.5, many(g, 3 + (g.difficulty === 'easy' ? k >> 1 : k)), 3)]) { u.guard = k; u.torch = u.id % 3 === 0 ? 1 : 0; }
        say(g, ['The first cannon sets out from the camp. Its men carry torches.', 'The second cannon is on the road.', 'The last cannon is on the road. After it comes the morning.'][k]); ping(g, M);
      }
      if (g.time > T.t + DAWN) for (const u of mine(g, 1)) { if (isGun(u) && !u.spent) { T.there++; u.spent = 1; } leave(g, u); }
      if (T.gone + T.there >= 3 && !T.wait2) { T.wait2 = g.time; if (!T.there) { T.clean = 1; say(g, 'No gun will stand at the pass this morning. Now back to the village, before it is light!', false, VILLAGE); ping(g, VILLAGE); } }
    }
    if ((T.phase === 'wait' && g.time > T.t + 14) || (T.wait2 && T.phase === 'night' && g.time > T.wait2 + 12)) this.morning(g);

    const A0 = mine(g, 1, 'khanofkara')[0], had = led(g), own = soldiers(g, 0), foes = mine(g, 1).filter((u) => !isGun(u) && !u.fled), all = mine(g, 1).filter((u) => !isGun(u)), guns = g.ents.filter((u) => isGun(u) && !u.dead && !u.spent), day = T.phase === 'day', D = day ? g.time - T.day : 0;
    // the guns: whoever stands beside one with three men, and nobody defends it, has it
    const running = day && all.filter((u) => u.fled && far(u, LINE[1]) < 9).length > 1;
    if (running && !T.told) { T.told = 1; say(g, 'Their own men are running back past the cannon, and the guns cannot shoot. After them!'); ping(g, GATE); }
    if (day) for (const u of g.ents) if (u.pin && !u.dead && (u.spent || D < LAST)) { u.x = u.pin.x; u.y = u.pin.y; } // the crowd does not push a dug-in gun away
    for (const M of guns) {
      const at3 = own.filter((u) => far(u, M) < 3.8 && u.def.cls !== 'archer').length >= 3 && !foes.some((u) => far(u, M) < 3.4) && had; M.take = at3 ? (M.take || 0) + dt : Math.max(0, (M.take || 0) - dt / 2);
      if (M.take >= (day ? NAIL : TAKE)) {
        T.gone++; M.spent = 1; if (!day) { leave(g, M); T.alarm = Math.max(T.alarm, g.time + LATE[g.difficulty]); T.spot = { x: M.x, y: M.y }; if (T.gone < 3) { for (const [type, n] of Object.entries(JOIN[g.difficulty])) for (const u of put(g, type, 0, WOOD.x, WOOD.y, n, 4)) u.late = 1; ping(g, WOOD); } } const left = 3 - T.gone - (day ? 0 : T.there);
        say(g, day ? (T.gone < 3 ? `A cannon is silent. They have driven an iron nail into its fuse hole.${T.off || !A0 || A0.fled ? '' : ' New men are marching from the camp to the other cannon. Back, out of the gorge, and wait for the next attack!'}` : 'The last cannon is silent!') : left ? 'The cannon lies in the ditch, and its oxen are led into the wood. Hide in the wood now, before their riders come! Men from the hills are waiting there to join.' : 'That was the last of them. Away!');
        if (day && T.gone < 3 && !T.off && A0 && !A0.fled) { const next = guns.filter((u) => u !== M && !u.spent); let q = 0; for (const u of [...put(g, 'spearman', 1, CAMP.x + 3, CAMP.y, many(g, 5), 5), ...put(g, 'swordsman', 1, CAMP.x + 3, CAMP.y + 2, many(g, 4), 5), ...put(g, 'archer', 1, CAMP.x + 2, CAMP.y - 2, many(g, 3), 5)]) { const N = next[q++ % next.length]; u.bank = u.post = { x: N.x - 1.5 + (q % 4), y: N.y + 1.5 - (q % 3) }; } }
        continue;
      }
      if (!day) {
        const escort = foes.filter((u) => u.guard === M.gun), busy = escort.some((u) => own.some((o) => far(o, u) < 6)); if (busy && !M.cried) { M.cried = 1; T.alarm = g.time + 22 + LATE[g.difficulty]; T.spot = { x: M.x, y: M.y }; }
        const d = at('cannon', 0.62); if (M.def !== d) M.def = d; if (busy || M.take || !escort.length) { M.order = null; M.path = null; continue; }
        if (far(M, WAY[M.leg]) < 2.2) { M.order = null; if (++M.leg >= WAY.length) { T.there++; M.spent = 1; leave(g, M); for (const u of escort) leave(g, u); say(g, 'A cannon has reached the pass.', true); ping(g, GATE); continue; } }
        go(M, WAY[M.leg], 1, false); continue;
      }
      M.cooldown = 1e9; M.load = (M.load ?? 3 + M.gun * 2) - dt; const prey = own.filter((u) => u !== R && far(u, M) < 9.5 && far(u, M) > 2);
      if (M.load <= 0 && prey.length > 1 && !running) { M.load = LOAD[g.difficulty]; g.shoot(M, prey[Math.floor(g.time * 7 + M.gun * 3) % prey.length], UNITS.cannon); }
      if (D > LAST) { const to = spot(49 + M.gun, 55 - M.gun), d2 = at('cannon', 0.7); if (M.def !== d2) M.def = d2; go(M, to, 1.5, false); }
    }
    if (T.alarm && g.time > T.alarm && T.phase === 'night') { // the riders come to the place, search for a while, and go home again
      T.alarm = 0; if (!T.ride || g.time > T.ride + 30) { T.ride = g.time; say(g, 'Horns in their camp. The riders are awake! Hide the men in the wood.', true, WOOD); ping(g, WOOD); for (const u of put(g, 'mughalhorse', 1, CAMP.x + 3, CAMP.y, many(g, 12), 4)) { u.search = 1; u.torch = u.id % 4 === 0 ? 1 : 0; } }
    }

    // ---- the day: three attacks out of the gorge
    if (day) {
      if (T.rush < COME.length && (D > RUSHES[T.rush] || (T.gone >= 3 && !T.up && g.time > T.gun3 + 8 && g.time > (T.rushAt || 0) + (T.rush > 2 ? 75 : T.clean ? 45 : 0)))) { const k = T.rush++; T.up = 1; T.rushAt = g.time; for (const [type, n] of Object.entries(COME[k])) for (const u of put(g, type, 1, GATE.x - 9, GATE.y - 4, many(g, n), 6)) u.rush = 1; T.full = foes.length ? mine(g, 1).filter((u) => u.rush && !u.fled).length : many(g, 26); say(g, ['They come out of the gorge. Let them come to us: near the cannon it is death.', 'They come again, and there are more of them.', 'The third attack. The Rani is riding Sarman, the best of her elephants.', 'Asaf Khan calls up the men who were left to guard his tents. A fourth attack!', 'They put everybody who can still stand into one more attack. Hold the village!'][k], true); ping(g, GATE); }
      const wave = mine(g, 1).filter((u) => u.rush && !u.fled); /* counted now: the new attack has just been put on the field */ if (T.up && wave.length < T.full * 0.45) { T.up = 0; for (const u of wave) { u.fled = true; u.order = null; } say(g, T.rush === 1 ? 'They turn and run. Follow at their heels: between their own men the cannon are silent!' : T.hurt ? 'They turn once more. Follow at their heels!' : 'Prince Bir Narayan has thrown them back again!'); ping(g, GATE); }
      const B = mine(g, 0, 'birnarayan')[0]; if (B && !T.hurt && (B.fled || D > RUSHES[2] - 12)) { T.hurt = g.time; B.fled = true; B.order = null; say(g, 'The prince is wounded. Bring him to safety.', true); }
      if (B && T.hurt) { const over = D < RIVER ? FOLK : spot(63, 72); if (far(B, over) < 2.5 && !B.safe) { B.safe = 1; if (D < RIVER) { leave(g, B); } } else if (!B.safe) go(B, over, 2, false); if (!T.left && g.time > T.hurt + 8) { T.left = 1; const go2 = own.filter((u) => !u.def.hero && far(u, B) < 30).slice(0, 6); for (const u of go2) leave(g, u); say(g, 'Many are leaving with him. Those who stay, stay with the Rani.'); } }
      if (D < RIVER && T.folk < 4 && D > 12 + T.folk * 30) { T.folk++; for (const u of [...put(g, 'gondarcher', 0, FOLK.x, FOLK.y, 4, 4), ...put(g, 'spearman', 0, FOLK.x, FOLK.y + 1, 4, 4)]) { u.late = 1; g.cmdMove([u], VILLAGE.x + (u.id % 5) - 2, VILLAGE.y + (u.id % 3), true); } if (T.folk === 1) say(g, 'Men from the villages in the south come over the ford. As long as the river is low, more will follow.'); }
      if (D > RIVER - 25 && T.said < 5) { T.said = 5; say(g, 'It has rained in the mountains. The river behind us is rising!', true); ping(g, FORD); }
      if (D > RIVER && T.said < 6) { T.said = 6; say(g, 'The river has risen. Nobody comes over the ford any more.', true); }
      if (D > LAST && T.said < 7) { T.said = 7; say(g, 'Now they pull the cannon forward, into the valley. There they stand without a bank of earth!', true); }
      for (const u of own) if (u.hp < u.maxHp && g.time - (u.lastHit || -99) > 7 && far(u, VILLAGE) < 12) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.035 * dt);
    }
    if (day && D > RIVER && !g.map.risen) { // the ford is under deep water. Kept on the map and not in the task, so that it is done again after loading
      g.map.risen = 1; for (let y = 71; y < 82; y++) for (let x = 60; x < 75; x++) { const i = Math.floor(O + x), j = Math.floor(O + y); if (g.map.terrain[j * g.map.size + i] === T_FORD && !g.active.some((e) => e.kind === 'unit' && !e.dead && Math.floor(e.x) === i && Math.floor(e.y) === j)) g.map.block[j * g.map.size + i]++; } g.map.shifted();
    }

    for (const u of mine(g, 0)) if (u.fled && u !== R && u.type === 'ledelephant') { if (far(u, spot(63, 72)) < 5) leave(g, u); else go(u, spot(63, 72), 3, false); }
    for (const u of all) {
      if (u.fled) { if (far(u, CAMP) < 9 || (u.rush && far(u, spot(27, 44)) < 5)) leave(g, u); else go(u, u.rush ? spot(27, 44) : CAMP, 3, false); continue; }
      if (u.bank) { const d = running ? UNITS[u.type] : behind(u.type); if (u.def !== d) u.def = d; }
      if (u.post && far(u, u.post) > 6) { if (!u.order || u.order.t !== 'move') g.cmdMove([u], u.post.x, u.post.y, false); continue; } // they do not let themselves be drawn away from the guns
      const close = own.some((o) => far(o, u) < (day ? (u.post ? 5.5 : 7) : u.search && far(o, WOOD) < HIDE ? 2.5 : 5.5)); if (close) { if (u.guard >= 0) u.def = at(u.type, UNITS[u.type].speed, 0.65); else if (u.search) u.def = UNITS[u.type]; // the men with the guns are taken by surprise
        if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; }
      if (u.guard >= 0) { const M = guns.find((m) => m.gun === u.guard); if (M) { const d = far(u, M) < 5 ? at(u.type, 1) : UNITS[u.type], a = u.id * 2.4, q = 2.4 + (u.id % 3) * 0.6; if (u.def !== d) u.def = d; go(u, { x: M.x + Math.cos(a) * q, y: M.y + Math.sin(a) * q }, 2, false); } else { u.guard = -1; u.fled = true; } continue; }
      if (u.search) { if (T.spot && g.time < T.ride + 32) go(u, T.spot, 4, false); else if (far(u, CAMP) < 6) leave(g, u); else go(u, CAMP, 3, false); continue; }
      if (u.rush) go(u, VILLAGE, 3, true); else if (u.post && !u.order && far(u, u.post) > 1.5) g.cmdMove([u], u.post.x, u.post.y, false);
    }

    for (const u of mine(g, 0)) if (u.type === 'birnarayan') u.late = 1; const done = (end, over) => { T.end = end; g.over = over; }, A = mine(g, 1, 'khanofkara')[0]; if (!had && A) { A.fled = false; A.hp = Math.max(A.hp, A.maxHp * 0.6); } // men who had no order do not drive him off
    if (!R) return done('rani', 'defeat');
    if (T.won) { if (g.time > T.won + 7 && (day || far(R, VILLAGE) < 9)) return done(T.clean ? 'night' : T.phase, 'victory'); return; }
    if (A && A.fled && !T.off) { T.off = 1; say(g, 'Asaf Khan is wounded, and his guard leads his elephant away. Nobody sends new men now. But the cannon still stand!'); }
    if (day && T.gone >= 3 && T.gun3 === undefined) { T.gun3 = g.time; if (T.rush < COME.length) { say(g, 'All cannon are silent! Now they come once more, with everybody they have. Back to the village!', true); ping(g, GATE); } }
    if (day && T.gone >= 3 && T.rush >= COME.length && !T.up) { T.won = g.time; T.up = 0; for (const u of foes) { u.fled = true; u.order = null; } say(g, T.off ? 'The army of Asaf Khan leaves the gorge.' : 'Asaf Khan turns his elephant. His army leaves the gorge.'); ping(g, GATE); return; }
    if (own.length < 5) return done('men', 'defeat');
    if (day && D > LAST + STAND[g.difficulty] && T.gone < 3) return done('guns', 'defeat');
  },

  morning(g) {
    const T = g.task, easy = g.difficulty === 'easy'; T.phase = 'day'; T.day = g.time; T.alarm = 0; T.gone = 3 - T.there; for (const u of mine(g, 1)) leave(g, u);
    mine(g, 0).forEach((u, k) => { const row = u.type === 'durgavati' ? [62, 65.5] : [58 + (k % 8) * 1.2, 69 + Math.floor(k / 8) * 1.2]; u.order = null; u.path = null; if (u.x < O + 54) { u.x = O + row[0]; u.y = O + row[1]; } u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.5); }); // the night is over: everybody is back at the fires
    ranks(g, 'spearman', 0, O + 61, O + 61, 12, 6); ranks(g, 'swordsman', 0, O + 62, O + 64, 10, 5); ranks(g, 'gondarcher', 0, O + 62, O + 67, 10, 5); ranks(g, 'ledelephant', 0, O + 58, O + 64, 2, 1); put(g, 'birnarayan', 0, O + 60, O + 63);
    for (let k = 0; k < T.there; k++) { const [M] = put(g, 'cannon', 1, LINE[k].x, LINE[k].y); M.gun = k; M.prize = 2; M.firm = 1; M.pin = { x: M.x, y: M.y }; M.fled = true; M.cooldown = 1e9; for (const u of [...ranks(g, 'spearman', 1, M.x - 1, M.y + 1.8, easy ? 5 : many(g, 4), 5), ...ranks(g, 'archer', 1, M.x - 2, M.y - 2, easy ? 4 : many(g, 3), 4)]) u.bank = u.post = { x: u.x, y: u.y }; }
    for (const u of [...put(g, 'khanofkara', 1, O + 30, O + 44.5), ...ranks(g, 'mughalhorse', 1, O + 28, O + 42, many(g, 6), 3)]) u.post = { x: u.x, y: u.y };
    if (T.there) say(g, 'The cannon stand at the pass. They were quicker than the Rani’s officers.', true); else { T.gun3 = g.time; say(g, 'No cannon stands at the pass. But Asaf Khan still has his army, and it is coming out of the gorge.', true); } ping(g, GATE);
  },

  rings: (g) => { const T = g.task; return [...g.ents.filter((u) => isGun(u) && !u.dead && !u.spent && g.shown(u)).map((u) => ({ x: u.x, y: u.y, r: 3.8, bad: !(u.take > 0), name: 'Cannon' })), ...(T.phase === 'night' ? (T.won ? [{ x: VILLAGE.x, y: VILLAGE.y, r: 8, name: 'Village' }] : [{ x: WOOD.x, y: WOOD.y, r: HIDE, name: 'Wood: hide here' }]) : [])]; },

  tasks(g) {
    const T = g.task, out = [], R = mine(g, 0, 'durgavati')[0], taking = g.ents.find((u) => isGun(u) && !u.dead && !u.spent && u.take > 0);
    if (T.phase === 'council') out.push(`Decide: attack by night or fight by day (${clock(Math.max(0, COUNCIL - g.time))})`);
    else if (T.phase === 'wait') out.push('The night passes');
    else if (T.phase === 'night' && T.won) out.push('Bring the Rani back to the village');
    else if (T.phase === 'night') { out.push({ text: `Take the cannon on the road: ${T.gone} of 3`, bar: T.gone / 3 }); out.push(`Morning in ${clock(Math.max(0, T.t + DAWN - g.time))}`); if (T.there) out.push({ text: `At the pass already: ${T.there}`, bad: true }); if (mine(g, 1).some((u) => u.search && !u.fled)) out.push({ text: 'Their riders are looking for the Rani', bad: true }); }
    else { const D = g.time - T.day; out.push({ text: `Silence the cannon at the gorge: ${T.gone} of 3`, bar: T.gone / 3 }); if (D < RIVER) out.push(`The river rises in ${clock(RIVER - D)}`); else out.push(D < LAST ? { text: `They bring the cannon forward in ${clock(LAST - D)}`, bad: true } : { text: 'The cannon are coming into the valley', bad: true }); }
    if (!taking && T.gone + (T.phase === 'night' ? T.there : 0) < 3 && (T.phase === 'night' || T.phase === 'day')) out.push('How: right-click on a cannon. Three men with swords or spears beside it, and no enemy near');
    if (T.phase === 'day' && T.gone >= 3) out.push('Beat back the last attack'); else if (T.phase === 'day') { const A = mine(g, 1, 'khanofkara')[0]; if (A && !A.fled) out.push(`If Asaf Khan is wounded${health(A)}, no new men come to the cannon`); }
    if (taking) out.push({ text: 'Your men are at the cannon', bar: Math.min(1, taking.take / (T.phase === 'day' ? NAIL : TAKE)) });
    out.push(`Keep Rani Durgavati safe${health(R)}`); return out;
  },
  risks: (g) => { const T = g.task; return [alive('Rani Durgavati', mine(g, 0, 'durgavati')[0]), atLeast(soldiers(g, 0).length, 5, true), T.phase === 'night' && until('Morning', T.t + DAWN - g.time), T.phase === 'day' && until('Cannon in the valley', LAST + STAND[g.difficulty] - (g.time - T.day), true)]; },

  truth: '<b>What happened on the second day:</b> they waited, and in the morning the cannon stood at the pass. Three times her son Bir Narayan drove the enemy back. Then he was wounded and led away, and many went with him. About 300 men stayed. Two arrows struck Rani Durgavati. Her faithful Adhar wanted to carry her away. She refused, and died by her own dagger rather than be captured. Two months later her son fell at Chauragarh, where the women chose to die in the fire, the jauhar. Asaf Khan hid most of the treasure from Padshah Akbar, who later made him give it up. A smaller Garha went back to her husband’s family.',
  ending(g) {
    if (g.over === 'victory') return [g.task.end === 'night' ? 'The cannon never arrived' : 'The cannon are silent', 'The three cannon were silent, and the gorge still belonged to Rani Durgavati. That evening nobody in the council said a word about caution.'];
    return [g.task.end === 'rani' ? 'Rani Durgavati must leave the field' : 'The gorge is lost', 'The gorge belonged to the cannon, and Rani Durgavati was led wounded from the field on her elephant.'];
  },
};
