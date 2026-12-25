// The campaign of Peshwa Bajirao. Stories: docs/writing/bajirao.json (they are spoken: whoever changes one must have it recorded again). The ground: docs/places/<chapter>.md.
// Palkhed, February 1728. There was hardly a battle: the Nizam hurried after the Peshwa, his guns fell behind, and at Palkhed he had no water. So in the game: first ride before him, never too near and never
// out of his sight, until the guns are far behind; then keep every party with water bags from coming home. His camp itself is not attacked: there the Nizam is as strong as ever.
import { UNITS } from '../data.js';
import dry from '../lands/palkhed.js';
import tal from '../lands/jaitpur.js';
import { O, put, raise, clear, mend, mine, say, soldiers, health, hero, hunt, leave, clock } from './kit.js';
import { many, far, know, mapped, ping, spot, calm, off } from './pratap_land.js';
import { begin, ramparts } from './shivaji_land.js';

const NIZAM = ['Marathas', 'Hyderabad'], NIZAM_FLAGS = ['peshwa', 'hyderabad'];
const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' ? 2.6 : 1.5) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const made = {}, at = (type, speed, atk = 1) => (speed = Math.round(speed * 10) / 10, atk = Math.round(atk * 10) / 10, made[`${type} ${speed} ${atk}`] ||= { ...UNITS[type], speed, atk: UNITS[type].atk * atk });
const orders = (g, n) => (u, p, slack, attack) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3)) && --n >= 0) g.cmdMove([u], p.x, p.y, attack); }; // at most n new ways a second
const village = (g, list) => { for (const [x, y] of list) { const b = raise(g, 'house', 0, O + x, O + y); if (b) { b.style = 2; calm(b); } } };

// ================================================================ 1. Palkhed
export const CAMP = spot(58.5, 71), START = spot(120, 59), WATER = [
  { name: 'the ford of the Shivna', at: spot(33.5, 34.5) }, { name: 'the well of Karanjgaon', at: spot(31, 94) }, { name: 'the well of Ballali', at: spot(90, 65) }, { name: 'the ford near Pimpalgaon', at: spot(68.5, 29.5) },
];
const RIVER = [[27, 35], [36, 30], [46, 30], [51, 33], [60, 34], [70, 32], [76, 26]].map(([x, y]) => [O + x, O + y]);
const SIGHT = 22, HURRY = 14.5, PACE = [0.85, 1.25], GUNSPEED = [0.78, 0.73, 0.68, 0.62], LEFT = 15, GIVEUP = 170, THIRST = 180, SIP = 38, LAST = 390; // how far they see him; this near before him they think that they have him, and hurry; tiles a second, calm and in a hurry; a gun this far from the camp has stayed behind; seconds
const PARTY = [[0], [1], [2], [3], [0, 2], [1, 3], [3, 2], [0, 1]], EVERY = 26, FULL = 28; // FULL: so long the well of the village lasts

export const palkhed = {
  names: NIZAM, flags: NIZAM_FLAGS, weather: 'fair', nobuild: true, notrain: true,
  land: dry.with({ starts: [[103, 60], [120, 59]], wells: 0, sights: [['well', 63.5, 83.5], ['well', 31.5, 94.5], ['well', 90.5, 65.5], ['well', 63.5, 46.5], ['cart', 29.5, 90.5], ['haystack', 86.5, 59.5], ['haystack', 44.5, 47.5]] }),
  story: 'You are <b>Peshwa Bajirao</b>, first minister of the Marathas, twenty-seven years old. The Nizam sits in your own town, Pune, with his great guns, and has set up a rival king there. You will not go to him. You will go to the places that he loves. Your men have no guns and no wagons, only horses, spears and a little grain in a bag. When he hears where you are, he will come running, and guns do not run. Near Palkhed lies dry, broken land. Bring him there.',
  hint: 'Lead the Nizam from place to place until his guns are left behind, then shut him in at Palkhed.',

  setup(g) {
    begin(g, { phase: 'ride', L: { ...START }, seen: 0, guns: [1, 2, 3, 4].map((k) => ({ x: START.x + 1 + k * 1.8, y: START.y + 1 })), thirst: 0, n: 0, next: 0, home: 0, said: 0 });
    clear(g, (e) => far(e, CAMP) < 8 || WATER.some((w) => far(e, w.at) < 5) || far(e, START) < 7);
    village(g, [[60, 80], [63, 79], [59, 84], [66, 82], [64, 87], [61, 87], [28, 91], [32, 90], [28, 95], [33, 97], [87, 58], [90, 59], [92, 62], [40, 43], [43, 43], [40, 47], [63, 43], [65, 46], [79, 33], [82, 31], [83, 34]]);
    put(g, 'bajirao', 0, O + 103, O + 60); ranks(g, 'marathahorse', 0, O + 98, O + 60, 26, 5);
    put(g, 'nizam', 1, START.x, START.y); ranks(g, 'nizamhorse', 1, START.x - 3, START.y, many(g, 18), 6); ranks(g, 'swordsman', 1, START.x + 2, START.y - 4, many(g, 12), 6); ranks(g, 'matchlockman', 1, START.x + 2, START.y + 4, many(g, 12), 6);
    g.task.guns.forEach((p, k) => { for (const M of put(g, 'cannon', 1, p.x, p.y)) { M.gun = k; M.fled = true; M.firm = 1; M.cooldown = 1e9; } });
    mine(g, 1).forEach((u, k) => { if (u.type !== 'cannon') { u.camp = 1; const a = k * 2.4, r = u.def.hero ? 0 : 1.6 + Math.sqrt(k) * 0.85; u.ox = Math.cos(a) * r; u.oy = Math.sin(a) * r; } });
    know(g, dry.open); mapped(g); for (const p of g.players) p.popCap = 260;
  },

  judge(g) {
    const T = g.task, P = hero(g, 'bajirao', 'Peshwa Bajirao'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), all = mine(g, 1), foes = all.filter((u) => u.gun === undefined && !u.fled), N = foes.find((u) => u.type === 'nizam'), guns = all.filter((u) => u.gun >= 0), go = orders(g, 26), near = (p, r) => own.some((o) => far(o, p) < r);
    const done = (end, over) => { T.end = end; g.over = over; };
    if (!P) return done('peshwa', 'defeat');

    // ---- the ride: his army follows the banner of the Peshwa, and the guns follow his army
    if (T.phase === 'ride') {
      if (T.said < 1 && g.time > 3) { T.said = 1; say(g, 'The Nizam has seen your banner. Ride before him, near enough that he hurries after you, and never so near that he catches you.'); ping(g, T.L); }
      if (T.said < 2 && g.time > 14) { T.said = 2; say(g, 'Do not stop for his guns. Ride on. He must come to the dry stream beds of Palkhed, and his cannon must not.'); ping(g, CAMP); }
      const d = far(P, T.L); if (d < SIGHT) { T.seen = g.time; T.to = { x: P.x, y: P.y }; }
      const lost = g.time - T.seen > 7, tired = g.time > GIVEUP || g.time - T.seen > 32; let to = T.to || T.L; if (tired) to = WATER[3].at; else if (lost) to = T.L;
      const w = far(T.L, to); if (w > 1.5) { const s = Math.min(w, PACE[d < HURRY ? 1 : 0] * dt), way = (T.way ||= []); T.L.x += ((to.x - T.L.x) / w) * s; T.L.y += ((to.y - T.L.y) / w) * s; const e = way[way.length - 1]; if (!e || far(e, T.L) > 3) way.push({ x: T.L.x, y: T.L.y }); }
      T.guns.forEach((G, k) => { const way = T.way || []; G.leg ||= 0; const aim = way[G.leg]; if (!aim) return; const q = far(G, aim), s = Math.min(q, GUNSPEED[k] * dt); if (q > 0.01) { G.x += ((aim.x - G.x) / q) * s; G.y += ((aim.y - G.y) / q) * s; } if (far(G, aim) < 0.6 && G.leg < way.length - 1) G.leg++; });
      T.behind = T.guns.filter((G) => far(G, T.L) > LEFT).length; if (T.behind > (T.told || 0)) { T.told = T.behind; say(g, ['He is in a hurry. Some of his guns have stayed behind.', 'Two of his great guns stand far back on the road.', 'Three guns are out of sight now.', 'He is far ahead of all his cannon.'][T.behind - 1]); }
      if (tired && T.said < 3) { T.said = 3; say(g, 'The Nizam has had enough of this chase. He turns to the river!', true); ping(g, WATER[3].at); }
      if (off(T.L.x, T.L.y, RIVER) < 4) return done('river', 'defeat');
      if (far(T.L, CAMP) < 8) {
        T.phase = 'ring'; T.t = g.time; T.next = g.time + 24; T.gone = { ...T.L }; T.L = { ...CAMP }; T.big = 4 - T.behind; for (const M of guns) if (T.guns[M.gun].x !== undefined && far(T.guns[M.gun], CAMP) > LEFT) M.lost = 1;
        ranks(g, 'marathahorse', 0, O + 38, O + 40, 12, 6); put(g, 'ranojishinde', 0, O + 38, O + 44); ranks(g, 'marathahorse', 0, O + 86, O + 68, 12, 6); put(g, 'malharrao', 0, O + 86, O + 72); ranks(g, 'marathahorse', 0, O + 42, O + 98, 12, 6);
        for (const M of guns) if (M.lost) leave(g, M);
        say(g, T.big ? `He pitches his tents, and ${T.big === 4 ? 'all his guns are' : T.big > 1 ? `${T.big} guns are` : 'one gun is'} still with him. The men who go for water will be braver. Close the ring, but stay away from the camp!` : 'He pitches his tents, and all his guns are far behind. Ranoji Shinde and Malhar Rao Holkar are here. Close the ring!');
        for (const v of WATER) ping(g, v.at); for (const [x, y] of [[56, 69], [61, 69], [58, 74], [54, 72], [62, 73]]) calm(raise(g, 'camp', 1, O + x, O + y));
      }
    }

    // ---- the ring: parties go for water. Each of them has carriers and guards
    if (T.phase === 'ring') {
      if (g.time > T.t + FULL) T.thirst += dt; const left = THIRST - T.thirst, mins = T.thirst / THIRST;
      if (T.said < 5 && mins > 0.3) { T.said = 5; say(g, 'No water in his camp. Hold the ring and wait.'); }
      if (T.said < 6 && mins > 0.6) { T.said = 6; say(g, 'The well of Palkhed is empty. His horses stand with hanging heads.'); }
      if (g.time > T.next && T.thirst < THIRST - 14) {
        const final = mins > 0.72 && !T.break; T.next = g.time + (final ? 45 : EVERY); const list = final ? [T.n % 2 ? 0 : 3] : PARTY[T.n++ % PARTY.length]; if (final) T.break = 1;
        for (const k of list) {
          const W = WATER[k], w = far(CAMP, W.at), x = CAMP.x + ((W.at.x - CAMP.x) / w) * 6, y = CAMP.y + ((W.at.y - CAMP.y) / w) * 6;
          for (const u of [...put(g, 'watercarrier', 1, x, y, 4, 2), ...put(g, 'nizamhorse', 1, x, y + 1, many(g, final ? 16 : 5 + (T.n >> 2)) + T.big, 4), ...put(g, 'swordsman', 1, x, y - 1, many(g, final ? 10 : 4), 4), ...(final ? put(g, 'matchlockman', 1, x + 1, y, many(g, 8), 4) : [])]) { u.party = k; u.run = T.n + (final ? 50 : 0); }
          ping(g, { x, y });
        }
        say(g, final ? `He tries with all his strength to reach ${WATER[list[0]].name}!` : list.length > 1 ? `Two parties leave the camp: to ${WATER[list[0]].name} and to ${WATER[list[1]].name}.` : `Men with water bags leave the camp. They go to ${WATER[list[0]].name}.`, true);
      }
      if (T.home >= 4 || g.time > T.t + LAST) return done('water', 'defeat');
      if (left <= 0) return done('won', 'victory');
    }

    // ---- the men
    for (const u of all) {
      if (u.gun >= 0) { const G = T.guns[u.gun], c = T.phase === 'ring'; if (c) { const to = { x: CAMP.x + [4, -4, 4, -4][u.gun], y: CAMP.y + [4, -4, -4, 4][u.gun] }; const d = at('cannon', 1); if (u.def !== d) u.def = d; go(u, to, 1.5, false); u.load = (u.load ?? 3 + u.gun) - dt; const prey = own.filter((o) => far(o, u) < 18 && far(o, u) > 2); if (u.load <= 0 && prey.length) { u.load = 4; g.shoot(u, prey[Math.floor(g.time * 7) % prey.length], UNITS.cannon); } } else { const d = at('cannon', GUNSPEED[u.gun] * 1.6); if (u.def !== d) u.def = d; go(u, G, 1.6, false); } continue; }
      if (u.fled) { if (far(u, CAMP) < 5) leave(g, u); else go(u, CAMP, 3, false); continue; }
      if (u.camp) { // the army itself
        const p = { x: T.L.x + u.ox, y: T.L.y + u.oy }, d = T.phase === 'ride' && !near(u, 8) ? at(u.type, Math.min(UNITS[u.type].speed, far(u, p) > 6 ? 3 : 2)) : UNITS[u.type]; if (u.def !== d) u.def = d;
        const reach = T.phase === 'ride' ? 13 : 9.5; if (far(u, T.L) > reach || !near(u, 6)) { if (u.order && u.order.t === 'attack' && far(u, T.L) > reach) u.order = null; go(u, p, 2.2, false); } else { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); } continue;
      }
      const W = WATER[u.party]; if (!W) continue;
      if (u.type === 'watercarrier') {
        const guard = foes.some((o) => o.run === u.run && o.party === u.party && o.type !== 'watercarrier' && far(o, u) < 9); if (near(u, 2.6) || (!guard && near(u, 9))) { u.fled = true; u.order = null; u.def = at('watercarrier', 2.8); if (!T.dry || g.time > T.dry + 6) { T.dry = g.time; T.stop = (T.stop || 0) + 1; say(g, 'The bags stay empty. The carriers run back to the camp.'); } continue; }
        if (!u.full) { if (far(u, W.at) < 4.5) { u.fill = (u.fill || 0) + dt; if (u.order) u.order = null; if (u.fill > 8) u.full = 1; } else go(u, W.at, 3.5, false); } else if (far(u, CAMP) < 5) { leave(g, u); if (!T.drink || g.time > T.drink + 12) { T.drink = g.time; T.home++; T.thirst = Math.max(0, T.thirst - SIP); say(g, T.home > 2 ? 'Again water has reached the camp. Once more, and he has got through the worst!' : 'Water has reached his camp. The ring has a hole!', true); } } else go(u, CAMP, 3, false);
        continue;
      }
      const weak = at(u.type, 2.6 - 0.6 * T.thirst / THIRST, 0.85 - 0.45 * T.thirst / THIRST); // thirst takes their strength, more every minute
      if (near(u, 8)) { if (g.time - (u.set || -9) > 6) { u.set = g.time; u.def = weak; } if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; }
      const mate = foes.filter((o) => o.type === 'watercarrier' && o.run === u.run && o.party === u.party); if (!mate.length) { u.fled = true; continue; } u.set = 0; const d = at(u.type, 1.8); if (u.def !== d) u.def = d; go(u, { x: mate[0].x + (u.id % 5) - 2, y: mate[0].y + (u.id % 3) - 1 }, 2.5, false);
    }
    for (const u of own) if (u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 7 && WATER.some((w) => far(u, w.at) < 9)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.03 * dt); // your own horses drink
    if (own.length < 5) return done('men', 'defeat');
  },

  rings: (g) => (g.task.phase === 'ride' ? [{ x: CAMP.x, y: CAMP.y, r: 5 }] : WATER.map((w) => ({ x: w.at.x, y: w.at.y, r: 4.5 }))),

  tasks(g) {
    const T = g.task, out = [], P = mine(g, 0, 'bajirao')[0];
    if (T.phase === 'ride') {
      const d = P ? far(P, T.L) : 0; out.push({ text: 'Lead the Nizam to Palkhed', bar: Math.max(0, 1 - far(T.L, CAMP) / far(START, CAMP)) }, `Guns left behind: ${T.behind || 0} of 4`);
      if (g.time - T.seen > 4) out.push({ text: 'He does not see your banner', bad: true }); else if (d < 8) out.push({ text: 'He is too near!', bad: true });
    } else out.push({ text: `His army is without water: ${clock(Math.max(0, THIRST - T.thirst))} to go`, bar: T.thirst / THIRST }, { text: `Water that reached him: ${T.home} of 4`, bad: T.home > 1 });
    out.push(`Keep Peshwa Bajirao safe${health(P)}`); return out;
  },

  truth: '<b>What happened in 1728:</b> Peshwa Bajirao rode through Berar, Khandesh and Gujarat and threatened the rich town of Burhanpur. The Nizam, thirty years older and a famous general, hurried after him without his heavy guns. On 25 February he was surrounded near Palkhed, without water or food. There was little fighting. On 6 March he signed a peace, dropped the rival king, and accepted the right of the Marathas to a share of the Deccan’s taxes. Two centuries later Field Marshal Montgomery called the campaign a masterpiece. The villages paid for it. The Peshwa’s riders lived by plunder, and the Nizam’s army laid waste the country around Pune.',
  ending(g) {
    if (g.over === 'victory') return ['The Nizam asks for terms', 'The Nizam asks for terms, and there was hardly a battle. Give his men water.'];
    return [{ peshwa: 'The Peshwa must leave the field', men: 'Too few are left' }[g.task.end] || 'The Nizam has found water', 'The Nizam’s guns found you, or he found water. Ride further next time, and turn later.'];
  },
};

// ================================================================ 2. Jaitpur: a ring round the ring. Four roads feed the camp of Bangash; a road is shut while five of your men stand at its post. He wastes away the faster
// the more roads are shut. But every man at a post is missing before the fort, and against the son who comes from the north: the whole battle is the question of who stays and who goes.
const BANGASH = spot(16, 46.4), FORTGATE = spot(54, 43.5), COMES = spot(80, 101), SON = [[45, -16], [45, -4], [45.5, 9], [42, 26], [33, 38], [24, 46]].map(([x, y]) => spot(x, y));
export const POSTS = [
  { name: 'the northern road', at: spot(14, 24), from: [[21, 6], [14, 24]] }, { name: 'the road to Kulpahar', at: spot(42, 26), from: [[45, -14], [45, 9], [42, 26], [30, 40]] },
  { name: 'the road to Nowgong', at: spot(49, 68), from: [[63, 112], [62, 95], [49, 68], [32, 55]] }, { name: 'the western road', at: spot(24, 76), from: [[31, 106], [26, 88], [24, 76]] },
];
const NEED = 5, NEAR = 6.5, FAST = 175, SIEGE = 165, SONS = 180, PATIENCE = 510; // men at a post; seconds with every road shut until he gives in; how long the fort holds out; when the son comes; the rains

export const jaitpur = {
  names: ['Marathas', 'Mughals'], flags: ['peshwa', 'mughal'], weather: 'fair', nobuild: true, notrain: true,
  land: tal.with({ starts: [[80, 101], [16, 46.4]], wells: 0, sights: [['well', 36.5, 52.5], ['well', 43.5, 42.5], ['market', 41, 47.5], ['haystack', 28.5, 60.5], ['haystack', 46.5, 78.5], ['shrine', 47.5, 56.5]] }),
  story: 'An old man has written to you. As a youth Maharaja Chhatrasal rose against the emperor with thirty men, and he made Bundelkhand free. Now he is almost eighty, and the emperor’s general Muhammad Khan Bangash has shut him in at Jaitpur. He is, he writes, like the elephant that the crocodile caught by the leg. Come, Peshwa Bajirao, and save my honour. It is far, and nobody expects you on the eastern road. Close a ring around Bangash. He has a brave son who will come to help him.',
  hint: 'Shut Bangash in from outside, free Maharaja Chhatrasal, and be ready when the son comes with fresh troops.',

  setup(g) {
    begin(g, { held: [0, 0, 0, 0], hunger: 0, fort: 1, carts: 0, next: 70, sally: 88, n: 0, m: 0, said: 0 });
    clear(g, (e) => far(e, BANGASH) < 12 || POSTS.some((p) => far(e, p.at) < 6) || far(e, FORTGATE) < 6 || far(e, COMES) < 6 || tal.plan.wall.some(([x, y]) => Math.hypot(e.x - O - x, e.y - O - y) < 2) || SON.some((p) => far(e, p) < 3) || off(e.x, e.y, SON.map((p) => [p.x, p.y])) < 2);
    ramparts(g, tal); for (const b of g.ents) if (b.kind === 'building' && b.owner === 0) calm(b);
    const t = raise(g, 'town', 0, O + 59, O + 37); if (t) { t.style = 3; calm(t); }
    village(g, [[29, 57], [31, 60], [33, 56], [35, 58], [36, 54], [38, 51], [38, 47], [43, 49], [44, 45], [45, 41], [42, 39], [47, 43], [48, 39], [49, 36], [39, 43], [34, 62]]);
    const E = BANGASH; for (const [x, y] of [[-4, -4], [0, -6], [4, -4], [-6, 1], [-4, 5], [1, 6], [5, 4]]) calm(raise(g, 'camp', 1, E.x + x, E.y + y));
    for (let k = 0; k < 40; k++) { const a = (k / 40) * 6.283, x = Math.floor(E.x + Math.cos(a) * 10.5), y = Math.floor(E.y + Math.sin(a) * 10.5); if ([0, 1.35, 4.6, 6.283].some((d) => Math.abs(a - d) < 0.36)) continue; if (g.canPlace(0, 'wall', x, y, true)) { const w = g.addBuilding('wall', 1, x, y, true); w.style = 1; calm(w); } } // he "entrenched himself"
    put(g, 'bajirao', 0, COMES.x, COMES.y); ranks(g, 'marathahorse', 0, COMES.x - 6, COMES.y - 4, 66, 11);
    put(g, 'bangash', 1, E.x, E.y); const home = [...ranks(g, 'mughalhorse', 1, E.x, E.y - 2, many(g, 20), 5), ...ranks(g, 'swordsman', 1, E.x + 2, E.y + 1, many(g, 18), 6), ...ranks(g, 'matchlockman', 1, E.x + 6, E.y - 3, many(g, 10), 3)]; for (const u of [...home, ...mine(g, 1, 'bangash')]) { u.camp = 1; u.ox = u.x - E.x; u.oy = u.y - E.y; }
    POSTS.forEach((p, k) => { for (const u of [...ranks(g, 'swordsman', 1, p.at.x, p.at.y, many(g, 4), 4), ...ranks(g, 'mughalhorse', 1, p.at.x, p.at.y + 2, many(g, 2), 3)]) u.post = { ...p.at }; });
    for (const u of [...ranks(g, 'swordsman', 1, FORTGATE.x, FORTGATE.y - 2, many(g, 12), 4), ...ranks(g, 'mughalhorse', 1, FORTGATE.x - 6, FORTGATE.y - 2, many(g, 6), 3), ...ranks(g, 'matchlockman', 1, FORTGATE.x - 2, FORTGATE.y + 3, many(g, 8), 4)]) { u.siege = 1; u.post = { ...FORTGATE }; }
    know(g, tal.open); mapped(g); for (const p of g.players) p.popCap = 260;
  },

  judge(g) {
    const T = g.task, P = hero(g, 'bajirao', 'Peshwa Bajirao'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), go = orders(g, 26), near = (p, r) => own.some((o) => far(o, p) < r), done = (end, over) => { T.end = end; g.over = over; };
    if (!P) return done('peshwa', 'defeat'); if (own.length < 6) return done('men', 'defeat');
    if (T.said < 1 && g.time > 3) { T.said = 1; say(g, 'You came without a road and without carts. Bangash is looking the other way.'); for (const p of POSTS) ping(g, p.at); }
    if (T.said < 2 && g.time > 14) { T.said = 2; say(g, 'A sign from Maharaja Chhatrasal: he is still holding out.'); ping(g, FORTGATE); }

    for (const u of own) if (u.type === 'marathahorse') { const d = far(u, P) < 13 ? at(u.type, UNITS[u.type].speed, 1.4) : UNITS[u.type]; if (u.def !== d) u.def = d; } // where he is, they ride like ten

    // ---- the four roads
    POSTS.forEach((p, k) => { const us = own.filter((u) => far(u, p.at) < NEAR).length, them = foes.filter((u) => far(u, p.at) < 5).length, h = us >= NEED && them < 3 ? 1 : 0; if (h && !T.held[k] && !(T.told ||= [0, 0, 0, 0])[k]) { T.told[k] = 1; say(g, `You hold ${p.name}.`); } if (!h && T.held[k] && T.told[k] < 3 && g.time > (T.warn || 0)) { T.warn = g.time + 15; T.told[k]++; say(g, `${p.name[0].toUpperCase() + p.name.slice(1)} is open again!`, true); ping(g, p.at); } T.held[k] = h; });
    const shut = T.held.reduce((a, b) => a + b, 0); T.hunger = Math.min(1, T.hunger + ([0, 0.05, 0.25, 0.6, 1][shut] * (T.son === 2 ? 1.7 : 1) * dt) / FAST);
    if (shut === 4 && T.said < 3) { T.said = 3; say(g, 'The ring is closing. No carts may pass.'); }

    // ---- the fort
    const siege = foes.filter((u) => u.siege);
    if (!T.free) {
      if (siege.length > 2) { T.fort -= dt / SIEGE; if (T.fort < 0.35 && !T.weak) { T.weak = 1; say(g, 'Maharaja Chhatrasal cannot hold the gate much longer!', true); ping(g, FORTGATE); } if (T.fort <= 0) return done('fort', 'defeat'); if (Math.floor(g.time / 5) !== Math.floor((g.time - dt) / 5)) g.shoot(siege[0], tal.plan.wall.map(([x, y]) => ({ x: O + x, y: O + y, r: 0.5 }))[12], UNITS.matchlockman); }
      else if (near(FORTGATE, 9)) {
        T.free = g.time; for (const u of siege) { u.siege = 0; } put(g, 'chhatrasal', 0, FORTGATE.x, FORTGATE.y); ranks(g, 'guardsman', 0, FORTGATE.x - 2, FORTGATE.y - 3, 10, 5); ranks(g, 'archer', 0, FORTGATE.x - 2, FORTGATE.y + 3, 10, 5);
        say(g, 'Maharaja Chhatrasal is free. He is asking for you.'); ping(g, FORTGATE); say(g, 'His men of Bundelkhand come out of the gate. They can hold a road for you. Your riders fight best where you are.');
      }
    }

    // ---- the son
    if (g.time > SONS && !T.son) {
      T.son = 1; const s = SON[0]; put(g, 'qaimkhan', 1, s.x, s.y + 2).forEach((u) => { u.son = 1; }); for (const u of [...ranks(g, 'mughalhorse', 1, s.x, s.y - 2, many(g, 15), 5), ...ranks(g, 'warelephant', 1, s.x, s.y + 4, g.difficulty === 'easy' ? 1 : 2, 2), ...ranks(g, 'swordsman', 1, s.x, s.y + 7, many(g, 6), 4)]) u.son = 1;
      say(g, 'Riders in the north! Qaim Khan is coming to help his father.', true); ping(g, SON[2]);
    }
    if (T.son === 1 && T.said < 5 && g.time > SONS + 8) { T.said = 5; say(g, 'Part of the ring must turn round. Choose who stays.'); ping(g, POSTS[1].at); }
    const son = soldiers(g, 1).filter((u) => u.son), Q = son.find((u) => u.type === 'qaimkhan'); if (T.son === 1) {
      T.many ||= son.length; if (!Q || son.length < T.many * 0.52) { T.son = 2; T.back = g.time; say(g, 'Qaim Khan is going back.'); say(g, 'In the camp of Bangash they have seen it. They lose hope.'); for (const u of son) { u.fled = true; u.order = null; u.def = at(u.type, 3.2); } }
      else if (son.filter((u) => far(u, BANGASH) < 11).length > 3) return done('son', 'defeat');
    }

    // ---- carts and sorties
    if (g.time > T.next && T.hunger < 0.93) {
      const k = [1, 3, 0, 2][T.n++ % 4], W = POSTS[k]; T.next = g.time + 38; const [x, y] = W.from[0]; for (const u of [...put(g, 'supplycart', 1, O + x, O + y, 2, 2), ...put(g, 'carter', 1, O + x + 1, O + y + 1, 2, 2)]) { u.fled = true; u.road = k; u.leg = 0; u.t0 = g.time; } for (const u of put(g, 'mughalhorse', 1, O + x, O + y + 2, many(g, 3), 4)) { u.road = k; u.leg = 0; }
      say(g, `Grain carts for Bangash are on ${W.name}.`, true); ping(g, W.at);
    }
    const camp = foes.filter((u) => u.camp && !u.def.hero); if (g.time > T.sally && camp.length > 12) {
      const held = POSTS.map((p, k) => k).filter((k) => T.held[k]), k = T.son === 1 ? 1 : held.length ? held.sort((a, b) => own.filter((u) => far(u, POSTS[a].at) < NEAR).length - own.filter((u) => far(u, POSTS[b].at) < NEAR).length)[0] : T.m % 4; T.m++; T.sally = g.time + 48;
      for (const u of camp.sort((a, b) => far(a, POSTS[k].at) - far(b, POSTS[k].at)).filter((u) => u.type !== 'matchlockman').slice(0, many(g, 5) + Math.min(3, T.m >> 1))) { u.camp = 0; u.post = { ...POSTS[k].at }; }
      say(g, `Bangash sends men against ${POSTS[k].name}.`, true); ping(g, POSTS[k].at);
    }

    // ---- the men
    const weak = 1 - 0.45 * T.hunger;
    for (const u of mine(g, 1)) {
      if (u.type === 'supplycart' || u.type === 'carter') {
        const way = POSTS[u.road].from, last = u.leg >= way.length, to = last ? BANGASH : { x: O + way[u.leg][0], y: O + way[u.leg][1] }; if (u.gone) { if (far(u, { x: O + way[0][0], y: O + way[0][1] }) < 4 || g.time > u.gone + 40) leave(g, u); continue; }
        if (near(u, 2.8) && !foes.some((o) => far(o, u) < 5)) { u.gone = g.time; if (u.type === 'supplycart') { T.took = (T.took || 0) + 1; leave(g, u); if (!(g.time < T.tk + 6)) { T.tk = g.time; say(g, 'The carts are yours, and the oxen too. The drivers may go home.'); } } else { u.order = null; g.cmdMove([u], O + way[0][0], O + way[0][1], false); } continue; }
        if (far(u, to) < 2.5) { if (last) { leave(g, u); if (u.type === 'supplycart') { T.carts++; T.hunger = Math.max(0, T.hunger - 0.07); if (!(g.time < T.fed + 6)) { T.fed = g.time; say(g, 'Grain has reached the camp of Bangash!', true); } } } else u.leg++; } else { const d = at(u.type, 1.7); if (u.def !== d) u.def = d; go(u, to, 1.5, false); } continue;
      }
      if (u.fled) { if (u.son) { if (far(u, SON[0]) < 5 || g.time > T.back + 45) leave(g, u); else go(u, SON[0], 3, false); } continue; }
      if (u.camp) { const p = { x: BANGASH.x + u.ox, y: BANGASH.y + u.oy }, d = at(u.type, UNITS[u.type].speed, weak); if (u.def !== d) u.def = d; if (far(u, BANGASH) > 12 || !near(u, 6.5)) { if (u.order && u.order.t === 'attack' && far(u, BANGASH) > 12) u.order = null; go(u, p, 2, false); } else { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); } continue; }
      if (u.siege && !T.free) { const d = at(u.type, UNITS[u.type].speed, 0.6); if (u.def !== d) u.def = d; } // they look the other way, at the fort
      if (near(u, 8)) { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; }
      if (u.son || u.road >= 0) { const way = u.son ? SON : POSTS[u.road].from.map(([x, y]) => ({ x: O + x, y: O + y })); u.leg ||= 0; const to = way[u.leg] || BANGASH; if (far(u, to) < 4) u.leg++; else { const d = at(u.type, 1.7); if (u.def !== d) u.def = d; go(u, to, 2, false); } if (u.road >= 0 && far(u, BANGASH) < 9) { u.road = -1; u.camp = 1; u.ox = (u.id % 7) - 3; u.oy = (u.id % 5) - 2; } continue; }
      if (u.def.speed < UNITS[u.type].speed) u.def = UNITS[u.type]; if (u.post && far(u, u.post) > 4) go(u, u.post, 3, false);
    }
    for (const u of own) if (u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 7 && (POSTS.some((p, k) => T.held[k] && far(u, p.at) < NEAR + 2) || (T.free && far(u, FORTGATE) < 9))) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.05 * dt);
    if (T.free && T.son === 2 && T.hunger >= 1) return done('won', 'victory');
    if (g.time > PATIENCE) return done('time', 'defeat');
  },

  rings: (g) => POSTS.map((p, k) => ({ x: p.at.x, y: p.at.y, r: NEAR - 1, good: !!g.task.held[k] })).concat(g.task.free ? [] : [{ x: FORTGATE.x, y: FORTGATE.y, r: 6 }]),

  tasks(g) {
    const T = g.task, out = [];
    out.push(T.free ? { text: 'Maharaja Chhatrasal is free', done: true } : { text: 'Free Maharaja Chhatrasal', bar: Math.max(0, T.fort), bad: T.fort < 0.35 });
    out.push(`Roads shut: ${T.held.reduce((a, b) => a + b, 0)} of 4 (5 men each)`, { text: 'Hunger in the camp of Bangash', bar: T.hunger });
    if (T.son === 1) out.push({ text: 'Stop Qaim Khan before he reaches his father', bad: true }); else if (T.son === 2) out.push({ text: 'Qaim Khan is beaten', done: true });
    out.push(`Keep Peshwa Bajirao safe${health(mine(g, 0, 'bajirao')[0])}`); return out;
  },

  truth: '<b>What happened in 1729:</b> Maharaja Chhatrasal had already lost Jaitpur, but he got away and met Peshwa Bajirao in March. In the game you must still free him. Together they shut in Bangash. His son Qaim Khan came with fresh troops and was beaten. Then Bangash held Jaitpur for months while his men starved. In May the Peshwa went home before the rains. The Maharaja kept up the siege, and in August let Bangash go, who promised never to attack Bundelkhand again and kept his word. The Maharaja gave the Peshwa about a third of his lands. And he gave him Mastani, by most accounts his daughter by a Muslim mother. The Peshwa’s family never accepted her.',
  ending(g) {
    if (g.over === 'victory') return ['Bundelkhand is free', 'Maharaja Chhatrasal is free, and Bundelkhand with him. Bangash may go home if he keeps the peace.'];
    return [{ peshwa: 'The Peshwa must leave the field', men: 'Too few are left', son: 'Father and son have met', time: 'The rains are here' }[g.task.end] || 'Jaitpur has fallen', 'The help came too late for Maharaja Chhatrasal. Close the ring faster, and keep riders ready for the son.'];
  },
};
