// The campaign of Rani Durgavati of Garha. Stories: docs/writing/durgavati.json (they are spoken: whoever changes one must have it recorded again). The ground: docs/places/<chapter>.md.
// Baz Bahadur, between 1555 and 1560. Her soldiers live at home. They come only when they have seen the Rani, and then they walk to the pass by themselves. Three attacks come up the pass, and she is
// needed there too: so which villages, and when must she be back? Whoever was visited before the third attack also sends men into the woods behind the enemy, and they close the pass.
import { UNITS } from '../data.js';
import hills from '../lands/bazbahadur.js';
import { O, put, raise, clear, mend, mine, say, soldiers, health, hero, hunt, leave, clock } from './kit.js';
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
  { at: spot(47, 25), men: { gondarcher: 20 }, say: 'Twenty archers from the hills want to follow you.' },
  { at: spot(71, 51.5), men: { spearman: 12, swordsman: 6 }, say: 'They have heard of the attack here too. The men are already putting on their shoes.' },
  { at: spot(86, 17), men: { spearman: 12, swordsman: 10, gondarcher: 6, elephant: 2 }, say: 'Singrampur is the largest village, and it brings two elephants.' },
];
const HOMES = [[[28, 40], [33, 39], [35, 43]], [[44, 22], [48, 21], [51, 24], [44, 27], [49, 28]], [[67, 49], [71, 47], [75, 50], [67, 54], [72, 55]], [[80, 13], [84, 11], [88, 13], [92, 16], [80, 18], [90, 20], [84, 22], [88, 23]]];
const FORT = { wall: [[45, 69], [51, 69], [51, 73], [54, 73], [54, 81], [42, 81], [42, 73], [45, 73]], houses: [[46, 70], [49, 70], [44, 74], [44, 79], [51, 75], [47, 79]] };
const COMES = [90, 185, 340], ATTACK = [ // when; who comes up the road; who takes the path round the ridge
  [{ malwarider: 9, spearman: 12, archer: 7 }, null],
  [{ malwarider: 8, swordsman: 13, archer: 8 }, { malwarider: 8, swordsman: 5 }],
  [{ bazbahadur: 1, malwarider: 17, swordsman: 16, spearman: 12, archer: 13, elephant: 2 }, { malwarider: 9 }],
];

export const bazbahadur = {
  names: NAMES, flags: FLAGS, weather: 'fair', nobuild: true, notrain: true,
  land: hills.with({ starts: [[35, 62], [15, 88]], wells: 0, sights: [['well', 31.5, 43.5], ['well', 47.5, 24.5], ['well', 71.5, 51.5], ['well', 86.5, 15.5], ['cart', 88.5, 18.5], ['haystack', 78.5, 32.5], ['haystack', 57.5, 19.5]] }),
  story: 'You are <b>Rani Durgavati</b>, born a Chandel princess and now the Rani of Garha. Your husband is dead and your son is still young, so you rule for him over forests, hills and thousands of villages. Many of them are Gond villages. Baz Bahadur, the new Sultan of Malwa, thinks that this will be easy. He is young, and he loves music. Your soldiers live at home in their villages. They will come if they see you. Ride to them, and bring them to the pass in time.',
  hint: 'Visit the villages on your elephant to gather men, then wait for the attackers in the pass.',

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
    if (T.s === 'up' && !led && R && !T.told && foes.some((u) => far(u, PASS) < 12)) { T.told = 1; say(g, 'The men at the pass look round for the Rani. Without her they lose heart. Ride back!', true); ping(g, PASS); }
    for (const u of own) { const d = far(u, PASS) > HOLD || u === R ? UNITS[u.type] : led ? onHeight(u.type) : T.s === 'up' ? unled(u.type) : UNITS[u.type]; if (u.def !== d) u.def = d; }

    // a village that has seen the Rani sends its men to the pass
    VILLAGES.forEach((v, k) => {
      if (T.seen[k] >= 1 || !R || far(R, v.at) > SEEN) return;
      if (!T.seen[k]) say(g, 'Stay for a moment, so that everybody can see you and fetch his weapons.');
      T.seen[k] = Math.min(1, T.seen[k] + dt / STAY); if (T.seen[k] < 1) return;
      say(g, v.say); let n = 0;
      for (const [type, m] of Object.entries(v.men)) for (const u of put(g, type, 0, v.at.x + (n - 4) * 0.6, v.at.y + 2 + n / 6, m, 6)) { n++; T.all++; g.cmdMove([u], REST.x + (u.id % 7) - 3, REST.y + (u.id % 5) - 2, true); }
    });

    // the three attacks. wait -> up -> run -> wait ...
    if (T.s === 'wait' && g.time > T.t) {
      const [men, round] = ATTACK[T.wave++]; T.s = 'up'; T.t0 = g.time; T.told = 0;
      for (const [set, way] of [[men, 0], [round, 1]]) for (const [type, n] of Object.entries(set || {})) for (const u of put(g, type, 1, WEST.x + way * -2, WEST.y, UNITS[type].hero ? 1 : many(g, n), 7)) { u.way = way; u.leg = 0; }
      T.hp = mine(g, 1).filter((u) => !u.fled).reduce((s, u) => s + u.hp, 0); ping(g, ROAD[0]);
      say(g, ['Let them climb. Stay hidden among the trees.', 'They come again, and some of them take the path round the ridge, to be behind you!', 'Sultan Baz Bahadur comes himself, with everybody he has.'][T.wave - 1], T.wave > 1);
    }
    own = soldiers(g, 0); foes = mine(g, 1);
    const last = T.wave === 3, sultan = foes.find((u) => u.type === 'bazbahadur'), up = foes.filter((u) => !u.fled), hp = up.reduce((s, u) => s + u.hp, 0);
    if (T.s === 'up' && last && !T.shut && up.filter((u) => far(u, PASS) < 13).length > up.length * 0.3) {
      T.shut = 1; const n = T.seen.filter((v) => v >= 1).length; say(g, 'They are in the pass now. Close it behind them!'); ping(g, ROAD[1]);
      if (n) for (const [x, y] of [[25, 61], [37, 71]]) for (const u of [...put(g, 'swordsman', 0, O + x, O + y, n * 2, 4), ...put(g, 'gondarcher', 0, O + x, O + y - 1, n * 2, 4)]) { T.all++; g.cmdMove([u], ROAD[2].x, ROAD[2].y, true); }
    }
    if (T.s === 'up' && (hp < T.hp * (last ? 0.22 : 0.3) || (last && !sultan) || (sultan && sultan.fled))) {
      T.s = last ? 'won' : 'run'; T.t0 = g.time; T.t = Math.max(COMES[T.wave] || 0, g.time + 45); for (const u of foes) { u.fled = true; u.order = null; }
      say(g, last ? 'Sultan Baz Bahadur turns his horse. His army runs down the pass after him.' : T.wave === 1 ? 'The first attack is beaten. They will come again.' : 'The second attack is beaten. Now is the time to visit another village.');
    }
    if (T.s === 'run' && (!foes.length || g.time > T.t)) T.s = 'wait'; // a rider who lost his way home does not hold up the next attack

    let ways = 12; const go = (u, p, slack, attack) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - p.x, u.order.y - p.y) > 4)) && --ways >= 0) g.cmdMove([u], p.x, p.y, attack); };
    for (const u of foes) {
      if (u.fled) { if (far(u, WEST) < 7) leave(g, u); else go(u, WEST, 3, false); continue; }
      if (u === sultan && hp > T.hp * 0.5 && g.time < T.t0 + 75 && !own.some((o) => far(o, u) < 5)) { go(u, ROAD[1], 3, false); continue; } // he watches from below until half of his army is beaten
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

  rings: (g) => [{ x: PASS.x, y: PASS.y, r: HOLD }, ...VILLAGES.filter((v, k) => g.task.seen[k] < 1).map((v) => ({ x: v.at.x, y: v.at.y, r: SEEN }))],

  tasks(g) {
    const T = g.task, out = [], n = T.seen.filter((v) => v >= 1).length, R = mine(g, 0, 'durgavati')[0];
    if (T.alone > 0) out.push({ text: `They hold the pass: ${Math.ceil(ALONE - T.alone)}`, bad: true });
    out.push(T.s === 'up' ? { text: `Beat back attack ${T.wave} of 3 at the pass`, bad: true } : T.s === 'won' ? 'The pass is yours' : `Attack ${T.wave + 1} of 3 at the pass in ${clock(Math.max(0, T.t - g.time))}`);
    const here = T.seen.findIndex((v) => v > 0 && v < 1); if (here >= 0) out.push({ text: 'The men of the village are fetching their weapons', bar: T.seen[here] });
    out.push({ text: `Villages visited: ${n} of 4`, bar: n / 4 }, { text: `More than half must live: ${T.all - T.lost} of ${T.all}`, bar: 1 - T.lost / T.all }, `Keep Rani Durgavati safe${health(R)}`); return out;
  },

  truth: '<b>What happened between 1555 and 1560:</b> Rani Durgavati beat Baz Bahadur. The historian Ferishta tells how. Gond foot soldiers held the top of a pass and drew the army of Malwa into an ambush. The Sultan escaped alone. Most of the prisoners, Ferishta says, were killed. Abul Fazl, court writer of the emperor Akbar, adds that she always won against him. We do not know the exact year or place. We chose the pass below her fort of Singorgarh. The village visits and the three attacks are our invention. In 1561 Akbar’s army first drove Baz Bahadur out of Malwa. After that the Mughal empire was her neighbour.',
  ending(g) {
    if (g.over === 'victory') return ['The pass is yours', 'The pass is still yours, and the army of Malwa is gone. In the villages they will tell this story for a long time.'];
    return [{ rani: 'The Rani must leave the field', men: 'Too many are lost' }[g.task.end] || 'The pass is lost', 'The pass is open, and the riders of Malwa are in the valley. You came too late, or with too few.'];
  },
};
