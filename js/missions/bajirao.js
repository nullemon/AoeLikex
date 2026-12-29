// The campaign of Peshwa Bajirao. Stories: docs/writing/bajirao.json (they are spoken: whoever changes one must have it recorded again). The ground: docs/places/<chapter>.md.
// Palkhed, February 1728. There was hardly a battle: the Nizam hurried after the Peshwa, his guns fell behind, and at Palkhed he had no water. So in the game: first ride before him, never too near and never
// out of his sight, until the guns are far behind; then keep every party with water bags from coming home. His camp itself is not attacked: there the Nizam is as strong as ever.
import { UNITS } from '../data.js';
import dry from '../lands/palkhed.js';
import tal from '../lands/jaitpur.js';
import city from '../lands/delhi.js';
import lake from '../lands/bhopal.js';
import { O, put, raise, clear, mend, mine, say, soldiers, health, hero, hunt, leave, clock, alive, atLeast, until } from './kit.js';
import { many, far, know, mapped, ping, spot, calm, off } from './pratap_land.js';
import { begin, ramparts } from './shivaji_land.js';

const NIZAM = ['Marathas', 'Hyderabad'], NIZAM_FLAGS = ['peshwa', 'hyderabad'];
const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' ? 2.6 : 1.5) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const made = {}, at = (type, speed, atk = 1) => (speed = Math.round(speed * 10) / 10, atk = Math.round(atk * 10) / 10, made[`${type} ${speed} ${atk}`] ||= { ...UNITS[type], speed, atk: UNITS[type].atk * atk });
const orders = (g, n) => (u, p, slack, attack) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3)) && --n >= 0) g.cmdMove([u], p.x, p.y, attack); }; // at most n new ways a second
const hardy = (g, k) => { if (g.difficulty === 'hard') for (const u of soldiers(g, 0)) if (!u.def.hero) u.hp = u.maxHp = Math.round(u.maxHp * k); }; // on Hard the own riders hold out a little longer against so many
const HOLD = { palkhed: 1.6, delhi: 1.75, bhopal: 2.2 }; // on Medium the own riders hold out so much longer: a slow hand gives one order where a quick one gives ten
const lasting = (g, k, easy = false) => { if (g.difficulty === 'standard' || (easy && g.difficulty === 'easy')) for (const u of soldiers(g, 0)) if (!u.def.hero && !u.lasts) { u.lasts = 1; const n = Math.round(u.maxHp * k); u.hp = Math.round(u.hp * n / u.maxHp); u.maxHp = n; } };
const soft = (g, n) => many(g, n * ({ standard: 0.7, hard: 0.805 }[g.difficulty] || 1)); // the parties for water: a fifth fewer on Hard, for all four roads are long
const village = (g, list) => { for (const [x, y] of list) { const b = raise(g, 'house', 0, O + x, O + y); if (b) { b.style = 2; calm(b); } } };

// ================================================================ 1. Palkhed
export const CAMP = spot(58.5, 71), START = spot(120, 59), WATER = [
  { name: 'the ford of the Shivna', at: spot(33.5, 34.5) }, { name: 'the well of Karanjgaon', at: spot(31, 94) }, { name: 'the well of Ballali', at: spot(90, 65) }, { name: 'the ford near Pimpalgaon', at: spot(68.5, 29.5) },
];
const RIVER = [[27, 35], [36, 30], [46, 30], [51, 33], [60, 34], [70, 32], [76, 26]].map(([x, y]) => [O + x, O + y]);
const SIGHT = 22, HURRY = 14.5, PACE = [0.85, 1.25], GUNSPEED = [0.78, 0.73, 0.68, 0.62], LEFT = 15, GIVEUP = 170, WAITS = { easy: 75, standard: 60, hard: 40 }, THIRST = 180, SIP = 38, LAST = 390; // how far they see him; this near before him they think that they have him, and hurry; tiles a second, calm and in a hurry; a gun this far from the camp has stayed behind; seconds
const PARTY = [[0], [1], [2], [3], [0, 2], [1, 3], [3, 2], [0, 1]], EVERY = 26, FULL = 28; // FULL: so long the well of the village lasts

export const palkhed = {
  names: NIZAM, flags: NIZAM_FLAGS, weather: 'fair', nobuild: true, notrain: true,
  village: { hall: 'camp', guard: 0.9, lead: 1.8, res: { food: 1700, wood: 500, stone: 100, iron: 100 }, most: 85, foe: 'Nizam Asaf Jah', raises: { camp: ['villager'], stable: ['marathahorse'] } },
  land: dry.with({ starts: [[103, 60], [120, 59]], wells: 0, sights: [['well', 63.5, 83.5], ['well', 31.5, 94.5], ['well', 90.5, 65.5], ['well', 63.5, 46.5], ['cart', 29.5, 90.5], ['haystack', 86.5, 59.5], ['haystack', 44.5, 47.5]] }),
  story: '<b>Peshwa Bajirao</b>, first minister of the Marathas, was twenty-seven years old. The Nizam sat in the Peshwa’s own town, Pune, with his great guns, and had set up a rival king there. The Peshwa did not go to him. He went to the places that the Nizam loved. His men had no guns and no wagons, only horses, spears and a little grain in a bag. When the Nizam heard where he was, he would hurry after him, and heavy guns cannot hurry. Near Palkhed lay dry, broken land. Bring him there.',
  hint: 'Gather, build and train soldiers first. Lead Nizam Asaf Jah from place to place until his guns are left behind, then shut him in at Palkhed.',

  setup(g) {
    begin(g, { phase: 'ride', L: { ...START }, seen: 0, guns: [1, 2, 3, 4].map((k) => ({ x: START.x + 1 + k * 1.8, y: START.y + 1 })), thirst: 0, n: 0, next: 0, home: 0, said: 0 });
    clear(g, (e) => far(e, CAMP) < 8 || WATER.some((w) => far(e, w.at) < 5) || far(e, START) < 7);
    village(g, [[60, 80], [63, 79], [59, 84], [66, 82], [64, 87], [61, 87], [28, 91], [32, 90], [28, 95], [33, 97], [87, 58], [90, 59], [92, 62], [40, 43], [43, 43], [40, 47], [63, 43], [65, 46], [79, 33], [82, 31], [83, 34]]);
    const B = put(g, 'bajirao', 0, O + 103, O + 60)[0]; B.firm = 1; if (g.difficulty === 'hard') B.hp = B.maxHp = Math.round(B.maxHp * 1.8); /* he rides before the guns of the Nizam, and nobody can take his place */ ranks(g, 'marathahorse', 0, O + 98, O + 60, 26, 5);
    put(g, 'nizam', 1, START.x, START.y); ranks(g, 'nizamhorse', 1, START.x - 3, START.y, many(g, 18), 6); ranks(g, 'swordsman', 1, START.x + 2, START.y - 4, many(g, 12), 6); ranks(g, 'matchlockman', 1, START.x + 2, START.y + 4, many(g, 12), 6);
    g.task.guns.forEach((p, k) => { for (const M of put(g, 'cannon', 1, p.x, p.y)) { M.gun = k; M.fled = true; M.firm = 1; M.cooldown = 1e9; } });
    mine(g, 1).forEach((u, k) => { if (u.type !== 'cannon') { u.camp = 1; const a = k * 2.4, r = u.def.hero ? 0 : 1.6 + Math.sqrt(k) * 0.85; u.ox = Math.cos(a) * r; u.oy = Math.sin(a) * r; } });
    hardy(g, 1.2); know(g, dry.open); mapped(g); for (const p of g.players) p.popCap = 260;
  },

  judge(g) {
    const T = g.task, P = hero(g, 'bajirao', 'Peshwa Bajirao'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    lasting(g, HOLD.palkhed); const own = soldiers(g, 0), all = mine(g, 1), foes = all.filter((u) => u.gun === undefined && !u.fled), N = foes.find((u) => u.type === 'nizam'), guns = all.filter((u) => u.gun >= 0), go = orders(g, 26), near = (p, r) => own.some((o) => far(o, p) < r);
    const done = (end, over) => { T.end = end; g.over = over; };
    if (!P) return done('peshwa', 'defeat');

    // ---- the ride: his army follows the banner of the Peshwa, and the guns follow his army
    if (T.phase === 'ride') {
      T.home0 ||= { x: P.x, y: P.y }; if (!T.rode && (far(P, T.home0) > 3 || near(T.L, 13) || g.time > WAITS[g.difficulty])) { T.rode = Math.max(1, g.time); say(g, 'Nizam Asaf Jah has seen the Peshwa’s banner, and his army is on the road. Ride before it, inside the wide ring so that he sees the banner, and never so near that he catches it.'); ping(g, T.L); } // he sets out when the Peshwa rides, or after a while: time to look round
      if (T.said < 1 && g.time > 2) { T.said = 1; if (!T.rode) say(g, 'The Nizam is still striking his tents. There is time to look round: he sets out when Peshwa Bajirao rides, or in about a minute.', false, T.L); }
      if (T.said < 2 && T.rode && g.time > T.rode + 11) { T.said = 2; say(g, 'Do not stop for his guns. Ride on. He must come to the dry stream beds of Palkhed, and his cannon must not.'); ping(g, CAMP); }
      const d = far(P, T.L); if (d < SIGHT || !T.rode) { T.seen = g.time; T.to = { x: P.x, y: P.y }; }
      const lost = g.time - T.seen > 7, tired = g.time > (T.rode || g.time) + GIVEUP || g.time - T.seen > 32; let to = T.to || T.L; if (tired) to = WATER[3].at; else if (lost) to = T.L;
      if (T.rode && !tired && !T.blind && g.time - T.seen > 3) { T.blind = 1; say(g, 'The Nizam has lost sight of the banner. Ride back towards him until he sees it again, or he will turn to the river!', true, T.L); } else if (T.blind && d < SIGHT - 2) T.blind = 0;
      const w = far(T.L, to); if (w > 1.5 && T.rode) { const s = Math.min(w, PACE[d < HURRY ? 1 : 0] * dt), way = (T.way ||= []); T.L.x += ((to.x - T.L.x) / w) * s; T.L.y += ((to.y - T.L.y) / w) * s; const e = way[way.length - 1]; if (!e || far(e, T.L) > 3) way.push({ x: T.L.x, y: T.L.y }); }
      T.guns.forEach((G, k) => { const way = T.way || []; G.leg ||= 0; const aim = way[G.leg]; if (!aim) return; const q = far(G, aim), s = Math.min(q, GUNSPEED[k] * dt); if (q > 0.01) { G.x += ((aim.x - G.x) / q) * s; G.y += ((aim.y - G.y) / q) * s; } if (far(G, aim) < 0.6 && G.leg < way.length - 1) G.leg++; });
      T.behind = T.guns.filter((G) => far(G, T.L) > LEFT).length; if (T.behind > (T.told || 0)) { T.told = T.behind; say(g, ['He is in a hurry. Some of his guns have stayed behind.', 'Two of his great guns stand far back on the road.', 'Three guns are out of sight now.', 'He is far ahead of all his cannon.'][T.behind - 1]); } else if (T.behind < (T.told || 0)) { T.told = T.behind; say(g, 'He has halted too long: some of his guns have caught up with him again. Ride on!', true); }
      if (tired && T.said < 3) { T.said = 3; say(g, 'The Nizam has had enough of this chase. He turns to the river!', true); ping(g, WATER[3].at); }
      if (off(T.L.x, T.L.y, RIVER) < 4) return done('river', 'defeat');
      if (far(T.L, CAMP) < 8) {
        T.phase = 'ring'; T.t = g.time; T.next = g.time + 24; T.gone = { ...T.L }; T.L = { ...CAMP }; T.big = 4 - T.behind; for (const M of guns) if (T.guns[M.gun].x !== undefined && far(T.guns[M.gun], CAMP) > LEFT) M.lost = 1;
        ranks(g, 'marathahorse', 0, O + 38, O + 40, 12, 6); put(g, 'ranojishinde', 0, O + 38, O + 44); ranks(g, 'marathahorse', 0, O + 86, O + 68, 12, 6); put(g, 'malharrao', 0, O + 86, O + 72); ranks(g, 'marathahorse', 0, O + 42, O + 98, 12, 6);
        for (const M of guns) if (M.lost) leave(g, M);
        T.calm = g.time + 7; say(g, T.big ? `He pitches his tents, and ${T.big === 4 ? 'all his guns are' : T.big > 1 ? `${T.big} guns are` : 'one gun is'} still with him. The men who go for water will be braver. Ranoji Shinde and Malhar Rao Holkar have come with 36 riders. Close the ring, but stay away from the camp!` : 'He pitches his tents, and all his guns are far behind. Ranoji Shinde and Malhar Rao Holkar have come with 36 riders. Close the ring!');
        for (const v of WATER) ping(g, v.at); for (const [x, y] of [[56, 69], [61, 69], [58, 74], [54, 72], [62, 73]]) calm(raise(g, 'camp', 1, O + x, O + y));
      }
    }

    // ---- the ring: parties go for water. Each of them has carriers and guards
    if (T.phase === 'ring') {
      if (g.time > T.t + FULL) T.thirst += dt; const left = THIRST - T.thirst, mins = T.thirst / THIRST;
      if (T.calm && g.time > T.calm) { T.calm = 0; say(g, 'Put a troop of riders at each of the four rings. Bring the Peshwa away from the tents, and keep him behind his men: he need not fight at the water.'); }
      if (T.said < 5 && mins > 0.3) { T.said = 5; say(g, 'No water in his camp. Hold the ring and wait.'); }
      if (T.said < 6 && mins > 0.6) { T.said = 6; say(g, 'The well of Palkhed is empty. His horses stand with hanging heads.'); }
      if (g.time > T.next && T.thirst < THIRST - 14) {
        const final = mins > 0.72 && !T.break; T.next = g.time + (final ? 45 : EVERY); const list = final ? [T.n % 2 ? 0 : 3] : PARTY[T.n++ % PARTY.length]; if (final) T.break = 1;
        for (const k of list) {
          const W = WATER[k], w = far(CAMP, W.at), x = CAMP.x + ((W.at.x - CAMP.x) / w) * 6, y = CAMP.y + ((W.at.y - CAMP.y) / w) * 6;
          for (const u of [...put(g, 'watercarrier', 1, x, y, 4, 2), ...put(g, 'nizamhorse', 1, x, y + 1, soft(g, final ? 16 : 5 + (T.n >> 2)) + T.big, 4), ...put(g, 'swordsman', 1, x, y - 1, soft(g, final ? 10 : 4), 4), ...(final ? put(g, 'matchlockman', 1, x + 1, y, soft(g, 8), 4) : [])]) { u.party = k; u.run = T.n + (final ? 50 : 0); }
          ping(g, { x, y });
        }
        say(g, final ? `He tries with all his strength to reach ${WATER[list[0]].name}!` : list.length > 1 ? `Two parties leave the camp: to ${WATER[list[0]].name} and to ${WATER[list[1]].name}.` : `Men with water bags leave the camp. They go to ${WATER[list[0]].name}.`, true);
      }
      if (T.home >= 4 || g.time > T.t + LAST) return done('water', 'defeat');
      if (left <= 0 && T.break && !all.some((u) => u.run >= 50 && !u.fled && !u.dead)) return done('won', 'victory'); // his last great attempt must be over
    }

    // ---- the men
    for (const u of all) {
      if (u.gun >= 0) { const G = T.guns[u.gun], c = T.phase === 'ring'; if (c) { const to = { x: CAMP.x + [4, -4, 4, -4][u.gun], y: CAMP.y + [4, -4, -4, 4][u.gun] }; const d = at('cannon', 1); if (u.def !== d) u.def = d; go(u, to, 1.5, false); u.load = (u.load ?? 3 + u.gun) - dt; const prey = own.filter((o) => far(o, u) < 18 && far(o, u) > 2); if (u.load <= 0 && prey.length) { u.load = 4; g.shoot(u, prey[Math.floor(g.time * 7) % prey.length], UNITS.cannon); } } else { const d = at('cannon', GUNSPEED[u.gun] * 1.6); if (u.def !== d) u.def = d; go(u, G, 1.6, false); } continue; }
      if (u.fled) { if (far(u, CAMP) < 5) leave(g, u); else go(u, CAMP, 3, false); continue; }
      if (u.camp && T.phase === 'ring' && g.difficulty !== 'hard' && g.time < T.t + 25 && !(g.time - (u.lastHit || -99) < 6)) { if (u.order && u.order.t === 'attack') u.order = null; go(u, { x: T.L.x + u.ox, y: T.L.y + u.oy }, 2.2, false); continue; } // his men are busy with the tents: time for the Peshwa to ride out of their reach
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
      const mate = foes.filter((o) => o.type === 'watercarrier' && o.run === u.run && o.party === u.party); if (!mate.length) { u.fled = true; u.order = null; u.path = null; continue; } u.set = 0; const d = at(u.type, 1.8); if (u.def !== d) u.def = d; go(u, { x: mate[0].x + (u.id % 5) - 2, y: mate[0].y + (u.id % 3) - 1 }, 2.5, false);
    }
    for (const u of own) if (u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 7 && WATER.some((w) => far(u, w.at) < 9)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.03 * dt); // your own horses drink
    if (own.length < 5) return done('men', 'defeat');
  },

  rings: (g) => (g.task.phase === 'ride' ? [{ x: CAMP.x, y: CAMP.y, r: 5, name: 'Palkhed' }, { x: g.task.L.x, y: g.task.L.y, r: SIGHT - 1, name: 'Nizam Asaf Jah' }] : WATER.map((w) => ({ x: w.at.x, y: w.at.y, r: 4.5, name: w.name.replace(/^the /, '').replace(/^./, (c) => c.toUpperCase()) }))),

  tasks(g) {
    const T = g.task, out = [], P = mine(g, 0, 'bajirao')[0];
    if (T.phase === 'ride') {
      const d = P ? far(P, T.L) : 0; out.push({ text: 'Lead Nizam Asaf Jah to Palkhed', bar: Math.max(0, 1 - far(T.L, CAMP) / far(START, CAMP)) }, `Guns left behind: ${T.behind || 0} of 4`);
      if (g.time - T.seen > 4) out.push({ text: 'He does not see the banner', bad: true }); else if (d < 8) out.push({ text: 'He is too near!', bad: true });
    } else out.push({ text: `His army is without water: ${clock(Math.max(0, THIRST - T.thirst))} to go`, bar: T.thirst / THIRST }, { text: `Water that reached him: ${T.home} of 4`, bad: T.home > 1 });
    out.push(`Keep Peshwa Bajirao safe${health(P)}`); return out;
  },
  risks: (g) => { const T = g.task, d = off(T.L.x, T.L.y, RIVER); return [alive('Peshwa Bajirao', mine(g, 0, 'bajirao')[0]), T.phase === 'ride' ? d < 12 && { text: `Nizam to the river: ${Math.max(0, Math.round(d - 4))} steps`, bad: true, more: true } : { text: `Water ${T.home} of 4`, bad: T.home > 1 }, T.phase !== 'ride' && until('Time', T.t + LAST - g.time, true), atLeast(soldiers(g, 0).length, 5, true)]; },

  truth: '<b>What happened in 1728:</b> Peshwa Bajirao rode through Berar, Khandesh and Gujarat and threatened the rich town of Burhanpur. The Nizam, thirty years older and a famous general, hurried after him without his heavy guns. In the last days of February he was surrounded near Palkhed, without water or food. There was, by most accounts, little fighting. On 6 March he signed a peace, dropped the rival king, and accepted the right of the Marathas to a share of the Deccan’s taxes. Two centuries later Field Marshal Montgomery called the campaign a masterpiece. The villages paid for it. The Peshwa’s riders took their food from the land, and the Nizam’s army destroyed the country around Pune.',
  ending(g) {
    if (g.over === 'victory') return ['The Nizam asks for peace', 'Nizam Asaf Jah asked for peace, and there was hardly a battle. The Peshwa’s men gave his soldiers water.'];
    return [{ peshwa: 'Peshwa Bajirao must leave the field', men: 'Too few are left' }[g.task.end] || 'The Nizam has found water', g.task.phase === 'ride' && g.task.end !== 'river' ? 'Nizam Asaf Jah’s army caught the riders in the open. Next time: ride off as soon as it comes near, and never halt before it.' : 'Nizam Asaf Jah was not shut in at Palkhed, and the plan had failed. Next time: ride further, and turn later.'];
  },
};

// ================================================================ 2. Jaitpur: a ring round the ring. Four roads feed the camp of Bangash; a road is shut while five of your men stand at its post. He wastes away the faster
// the more roads are shut. But every man at a post is missing before the fort, and against the son who comes from the north: the whole battle is the question of who stays and who goes.
const BANGASH = spot(16, 46.4), FORTGATE = spot(54, 43.5), COMES = spot(80, 101), SON = [[45, -16], [45, -4], [45.5, 9], [42, 26], [33, 38], [24, 46]].map(([x, y]) => spot(x, y));
export const POSTS = [
  { name: 'the northern road', at: spot(14, 24), from: [[21, 6], [14, 24]] }, { name: 'the road to Kulpahar', at: spot(42, 26), from: [[45, -14], [45, 9], [42, 26], [30, 40]] },
  { name: 'the road to Nowgong', at: spot(49, 68), from: [[63, 112], [62, 95], [49, 68], [32, 55]] }, { name: 'the western road', at: spot(24, 76), from: [[31, 106], [26, 88], [24, 76]] },
];
const JOINS = { easy: 40, standard: 16, hard: 20 }; // seconds that Qaim Khan has to stand in his father’s camp until the two armies are one
const NEED = 5, NEAR = 6.5, FAST = 175, SIEGE = 165, SONS = { easy: 195, standard: 210, hard: 180 }, PATIENCE = { easy: 540, standard: 600, hard: 510 }, SALLY = { easy: 62, standard: 76, hard: 54 }, DUG = 2; // men at a post; seconds with every road shut until he gives in; how long the fort holds out; when the son comes; the rains; seconds between two sorties; how much harder the camp fights behind its earth wall while it still has bread

export const jaitpur = {
  names: ['Marathas', 'Mughals'], flags: ['peshwa', 'mughal'], weather: 'fair', nobuild: true, notrain: true,
  village: { hall: 'camp', guard: 0.7, hard: { guard: 0.85 }, lead: 1.3, res: { food: 2000, wood: 500, stone: 100, iron: 100 }, most: 100, comes: 'The ride to Jaitpur begins', near: 'The scouts have seen the ring round Jaitpur. One minute more.', here: 'The scouts have seen the ring round Jaitpur. It is time to ride.', raises: { camp: ['villager'], stable: ['marathahorse'] } },
  land: tal.with({ starts: [[80, 101], [16, 46.4]], wells: 0, sights: [['well', 36.5, 52.5], ['well', 43.5, 42.5], ['market', 41, 47.5], ['haystack', 28.5, 60.5], ['haystack', 46.5, 78.5], ['shrine', 47.5, 56.5]] }),
  story: 'An old man had written to Peshwa Bajirao. As a youth Maharaja Chhatrasal rose against the emperor with thirty men, and he made Bundelkhand free. Now he was almost eighty, and the emperor’s general Muhammad Khan Bangash had shut him in at Jaitpur. He wrote that he was like the elephant that the crocodile caught by the leg. “Come, Peshwa Bajirao,” the letter said, “and save my honour.” It was far, and nobody expected the Peshwa on the eastern road. Close a ring around Bangash. He has a brave son who will come to help him.',
  hint: 'Gather, build and train soldiers first. Shut Nawab Muhammad Khan Bangash in from outside, free Maharaja Chhatrasal, and be ready when the son comes with fresh troops.',

  setup(g) {
    begin(g, { held: [0, 0, 0, 0], hunger: 0, fort: 1, carts: 0, next: 70, sally: 88, n: 0, m: 0, said: 0 });
    clear(g, (e) => far(e, BANGASH) < 12 || POSTS.some((p) => far(e, p.at) < 6) || far(e, FORTGATE) < 6 || far(e, COMES) < 6 || tal.plan.wall.some(([x, y]) => Math.hypot(e.x - O - x, e.y - O - y) < 2) || SON.some((p) => far(e, p) < 3) || off(e.x, e.y, SON.map((p) => [p.x, p.y])) < 2);
    ramparts(g, tal); for (const b of g.active) if (b.kind === 'building' && b.owner === 0) calm(b);
    const t = raise(g, 'town', 0, O + 59, O + 37); if (t) { t.style = 3; calm(t); }
    village(g, [[29, 57], [31, 60], [33, 56], [35, 58], [36, 54], [38, 51], [38, 47], [43, 49], [44, 45], [45, 41], [42, 39], [47, 43], [48, 39], [49, 36], [39, 43], [34, 62]]);
    const E = BANGASH; for (const [x, y] of [[-4, -4], [0, -6], [4, -4], [-6, 1], [-4, 5], [1, 6], [5, 4]]) calm(raise(g, 'camp', 1, E.x + x, E.y + y));
    for (let k = 0; k < 40; k++) { const a = (k / 40) * 6.283, x = Math.floor(E.x + Math.cos(a) * 10.5), y = Math.floor(E.y + Math.sin(a) * 10.5); if ([0, 1.35, 4.6, 6.283].some((d) => Math.abs(a - d) < 0.36)) continue; if (g.canPlace(0, 'wall', x, y, true)) { const w = g.addBuilding('wall', 1, x, y, true); w.style = 1; calm(w); } } // he "entrenched himself"
    put(g, 'bajirao', 0, COMES.x, COMES.y)[0].firm = 1; ranks(g, 'marathahorse', 0, COMES.x - 6, COMES.y - 4, 66, 11); hardy(g, 1.2);
    put(g, 'bangash', 1, E.x, E.y); const home = [...ranks(g, 'mughalhorse', 1, E.x, E.y - 2, many(g, 20), 5), ...ranks(g, 'swordsman', 1, E.x + 2, E.y + 1, many(g, 18), 6), ...ranks(g, 'matchlockman', 1, E.x + 6, E.y - 3, many(g, 10), 3)]; for (const u of [...home, ...mine(g, 1, 'bangash')]) { u.camp = 1; u.ox = u.x - E.x; u.oy = u.y - E.y; }
    POSTS.forEach((p, k) => { for (const u of [...ranks(g, 'swordsman', 1, p.at.x, p.at.y, many(g, 4), 4), ...ranks(g, 'mughalhorse', 1, p.at.x, p.at.y + 2, many(g, 2), 3)]) u.post = { ...p.at }; });
    for (const u of [...ranks(g, 'swordsman', 1, FORTGATE.x, FORTGATE.y - 2, many(g, 12), 4), ...ranks(g, 'mughalhorse', 1, FORTGATE.x - 6, FORTGATE.y - 2, many(g, 6), 3), ...ranks(g, 'matchlockman', 1, FORTGATE.x - 2, FORTGATE.y + 3, many(g, 8), 4)]) { u.siege = 1; u.post = { ...FORTGATE }; }
    know(g, tal.open); mapped(g); for (const p of g.players) p.popCap = 260;
  },

  judge(g) {
    const T = g.task, P = hero(g, 'bajirao', 'Peshwa Bajirao'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), go = orders(g, 26), near = (p, r) => own.some((o) => far(o, p) < r), done = (end, over) => { T.end = end; g.over = over; };
    if (!P) return done('peshwa', 'defeat'); if (own.length < 6) return done('men', 'defeat');
    if (T.said < 1 && g.time > 3) { T.said = 1; say(g, 'The Peshwa came without a road and without carts. Nawab Muhammad Khan Bangash is looking the other way.'); for (const p of POSTS) ping(g, p.at); }
    if (T.said < 2 && g.time > 14) { T.said = 2; say(g, 'A sign from Maharaja Chhatrasal: he is still holding out.'); ping(g, FORTGATE); }

    for (const u of own) if (u.type === 'marathahorse') { const d = far(u, P) < 13 ? at(u.type, UNITS[u.type].speed, 1.4) : UNITS[u.type]; if (u.def !== d) u.def = d; } // where he is, they ride like ten

    // ---- the four roads
    POSTS.forEach((p, k) => { const us = own.filter((u) => far(u, p.at) < NEAR).length, them = foes.filter((u) => far(u, p.at) < 5).length, h = us >= NEED && them < 3 ? 1 : 0; if (h && !T.held[k] && !(T.told ||= [0, 0, 0, 0])[k]) { T.told[k] = 1; say(g, `${p.name[0].toUpperCase() + p.name.slice(1)} is held.`); } if (!h && T.held[k] && T.told[k] < 3 && g.time > (T.warn || 0)) { T.warn = g.time + 15; T.told[k]++; say(g, `${p.name[0].toUpperCase() + p.name.slice(1)} is open again!`, true); ping(g, p.at); } T.held[k] = h; });
    const shut = T.held.reduce((a, b) => a + b, 0); T.hunger = Math.min(1, T.hunger + ([0, 0.05, 0.25, 0.6, 1][shut] * (T.son === 2 ? 1.7 : 1) * dt) / FAST);
    if (shut === 4 && T.said < 3) { T.said = 3; say(g, 'The ring is closing. No carts may pass.'); }

    // ---- the fort
    const siege = foes.filter((u) => u.siege);
    if (!T.free) {
      if (siege.length > 2) { T.fort -= dt / SIEGE; if (T.fort < 0.35 && !T.weak) { T.weak = 1; say(g, 'Maharaja Chhatrasal cannot hold the gate much longer!', true); ping(g, FORTGATE); } if (T.fort <= 0) return done('fort', 'defeat'); if (Math.floor(g.time / 5) !== Math.floor((g.time - dt) / 5)) g.shoot(siege[0], tal.plan.wall.map(([x, y]) => ({ x: O + x, y: O + y, r: 0.5 }))[12], UNITS.matchlockman); }
      else if (near(FORTGATE, 9)) {
        T.free = g.time; for (const u of siege) { u.siege = 0; } put(g, 'chhatrasal', 0, FORTGATE.x, FORTGATE.y); ranks(g, 'guardsman', 0, FORTGATE.x - 2, FORTGATE.y - 3, 12, 6); ranks(g, 'archer', 0, FORTGATE.x - 2, FORTGATE.y + 3, 12, 6);
        say(g, 'Maharaja Chhatrasal is free. He is asking for the Peshwa.'); ping(g, FORTGATE); say(g, 'His men of Bundelkhand come out of the gate. They can hold a road for us. Your riders fight best beside the Peshwa.');
      }
    }

    // ---- the son
    if (g.time > SONS[g.difficulty] && !T.son) {
      T.son = 1; const s = SON[0]; put(g, 'qaimkhan', 1, s.x, s.y + 2).forEach((u) => { u.son = 1; }); for (const u of [...ranks(g, 'mughalhorse', 1, s.x, s.y - 2, many(g, { easy: 15, standard: 11, hard: 11 }[g.difficulty]), 5), ...ranks(g, 'warelephant', 1, s.x, s.y + 4, g.difficulty === 'hard' ? 2 : 1, 2), ...ranks(g, 'swordsman', 1, s.x, s.y + 7, many(g, g.difficulty === 'easy' ? 6 : 4), 4)]) u.son = 1;
      say(g, 'Riders in the north! Qaim Khan is coming to help his father.', true); ping(g, SON[2]);
    }
    if (T.son === 1 && T.said < 5 && g.time > SONS[g.difficulty] + 8) { T.said = 5; say(g, 'Part of the ring must turn round. Choose who stays.'); ping(g, POSTS[1].at); }
    const QK = mine(g, 1, 'qaimkhan')[0], his = soldiers(g, 1).filter((u) => u.son && u !== QK).length; if (T.son === 1 && QK && his > (T.many || 0) * 0.6 && (QK.fled || QK.hp < QK.maxHp * 0.55)) { QK.fled = false; QK.hp = QK.maxHp * 0.55; if (!T.shield) { T.shield = 1; say(g, 'His riders close round Qaim Khan. Break them first.'); } }
    const son = soldiers(g, 1).filter((u) => u.son), Q = son.find((u) => u.type === 'qaimkhan'); if (T.son === 1) {
      T.many ||= son.length; if (!Q || son.length < T.many * 0.52) { T.son = 2; T.back = g.time; say(g, 'Qaim Khan is going back.'); say(g, 'In the camp of the Nawab they have seen it. They lose hope.'); T.join = g.time + 12; for (const u of son) { u.fled = true; u.order = null; u.def = at(u.type, 3.2); } }
      else if (son.filter((u) => far(u, BANGASH) < 11).length > 3) { // he is in the camp: a short while is left to drive him out again
        T.joins = (T.joins || 0) + dt; if (!T.near) { T.near = 1; say(g, 'Qaim Khan has reached the camp of his father. Drive him back at once, before their armies are one!', true); ping(g, BANGASH); }
        if (T.joins > JOINS[g.difficulty]) return done('son', 'defeat');
      }
    }

    // ---- carts and sorties
    if (g.time > T.next && T.hunger < 0.93) {
      const k = [1, 3, 0, 2][T.n++ % 4], W = POSTS[k]; T.next = g.time + 38; const [x, y] = W.from[0]; for (const u of [...put(g, 'supplycart', 1, O + x, O + y, 2, 2), ...put(g, 'carter', 1, O + x + 1, O + y + 1, 2, 2)]) { u.fled = true; u.road = k; u.leg = 0; u.t0 = g.time; } for (const u of put(g, 'mughalhorse', 1, O + x, O + y + 2, many(g, 3), 4)) { u.road = k; u.leg = 0; }
      say(g, `Grain carts for the Nawab are on ${W.name}.`, true); ping(g, W.at);
    }
    const camp = foes.filter((u) => u.camp && !u.def.hero); if (g.time > T.sally && camp.length > 12) {
      const held = POSTS.map((p, k) => k).filter((k) => T.held[k]), k = T.son === 1 ? 1 : held.length ? held.sort((a, b) => own.filter((u) => far(u, POSTS[a].at) < NEAR).length - own.filter((u) => far(u, POSTS[b].at) < NEAR).length)[0] : T.m % 4; T.m++; T.sally = g.time + SALLY[g.difficulty];
      for (const u of camp.sort((a, b) => far(a, POSTS[k].at) - far(b, POSTS[k].at)).filter((u) => u.type !== 'matchlockman').slice(0, many(g, 5) + Math.min(2, T.m >> 1))) { u.camp = 0; u.post = { ...POSTS[k].at }; }
      say(g, `The Nawab sends men against ${POSTS[k].name}.`, true); ping(g, POSTS[k].at);
    }

    // ---- the men
    const weak = 1 - 0.45 * T.hunger, close = own.filter((u) => far(u, BANGASH) < 14).length, storm = close > 34; // a whole army before the earth wall; a troop that only rides past is not worth his powder
    if (close > 3 && g.time > (T.past || 0)) { T.past = g.time + 45; say(g, storm ? 'His camp has an earth wall and many guns. Do not storm it: close the roads, and hunger does it.' : 'Too near the camp of the Nawab! Ride round it in a wide circle.', true); }
    for (const u of mine(g, 1)) {
      if (u.type === 'supplycart' || u.type === 'carter') {
        const way = POSTS[u.road].from, last = u.leg >= way.length, to = last ? BANGASH : { x: O + way[u.leg][0], y: O + way[u.leg][1] }; if (u.gone) { if (far(u, { x: O + way[0][0], y: O + way[0][1] }) < 4 || g.time > u.gone + 40) leave(g, u); continue; }
        if (near(u, 2.8) && !foes.some((o) => far(o, u) < 5)) { u.gone = g.time; if (u.type === 'supplycart') { T.took = (T.took || 0) + 1; leave(g, u); if (!(g.time < T.tk + 6)) { T.tk = g.time; say(g, 'The carts are ours, and the oxen too. The drivers may go home.'); } } else { u.order = null; g.cmdMove([u], O + way[0][0], O + way[0][1], false); } continue; }
        if (far(u, to) < 2.5) { if (last) { leave(g, u); if (u.type === 'supplycart') { T.carts++; T.hunger = Math.max(0, T.hunger - 0.07); if (!(g.time < T.fed + 6)) { T.fed = g.time; say(g, 'Grain has reached the camp of the Nawab!', true); } } } else u.leg++; } else { const d = at(u.type, 1.7); if (u.def !== d) u.def = d; go(u, to, 1.5, false); } continue;
      }
      if (u.fled) { if (u.son) { if (far(u, SON[0]) < 5 || g.time > T.back + 45) leave(g, u); else go(u, SON[0], 3, false); } continue; }
      if (u.camp) { const p = { x: BANGASH.x + u.ox, y: BANGASH.y + u.oy }, d = at(u.type, UNITS[u.type].speed, weak * (storm ? 1 + DUG * Math.max(0, 1 - T.hunger * 1.3) : g.difficulty === 'standard' ? 0.7 : 1)); if (u.def !== d) u.def = d; if (far(u, BANGASH) > 12 || !near(u, 6.5)) { if (u.order && u.order.t === 'attack' && far(u, BANGASH) > 12) u.order = null; go(u, p, 2, false); } else { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); } continue; }
      if (u.siege && !T.free) { const d = at(u.type, UNITS[u.type].speed, 0.6); if (u.def !== d) u.def = d; } // they look the other way, at the fort
      if (near(u, 8)) { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; }
      if (u.son || u.road >= 0) { const way = u.son ? SON : POSTS[u.road].from.map(([x, y]) => ({ x: O + x, y: O + y })); u.leg ||= 0; const to = way[u.leg] || BANGASH; if (far(u, to) < 4) u.leg++; else { const d = at(u.type, 1.7); if (u.def !== d) u.def = d; go(u, to, 2, false); } if (u.road >= 0 && far(u, BANGASH) < 9) { u.road = -1; u.camp = 1; u.ox = (u.id % 7) - 3; u.oy = (u.id % 5) - 2; } continue; }
      if (u.def.speed < UNITS[u.type].speed) u.def = UNITS[u.type]; if (u.post && far(u, u.post) > 4) go(u, u.post, 3, false);
    }
    for (const u of own) if (u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 7 && (POSTS.some((p, k) => T.held[k] && far(u, p.at) < NEAR + 2) || (T.free && far(u, FORTGATE) < 9))) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.05 * dt);
    if (T.join && g.time > T.join) { // the son is beaten, and the country takes heart: whoever has paid dearly for it can still shut the four roads
      T.join = 0; const n = Math.max(6, Math.min(24, 40 - own.length)); for (const u of put(g, 'marathahorse', 0, FORTGATE.x - 2, FORTGATE.y - 3, n, 6)) u.dir = 4; ping(g, FORTGATE); say(g, `${n} riders of Bundelkhand come to the Peshwa. With them the four roads can be shut again.`);
    }
    if (T.son === 2 && camp.length < 9 && !T.empty) { T.empty = 1; T.hunger = Math.max(T.hunger, 0.9); say(g, 'Hardly anybody is left in the camp of Nawab Muhammad Khan Bangash. He asks for peace.'); }
    if (T.empty) T.hunger = Math.min(1, T.hunger + dt / 25);
    if (T.free && T.son === 2 && T.hunger >= 1) return done('won', 'victory');
    if (g.time > PATIENCE[g.difficulty]) return done('time', 'defeat');
  },

  rings: (g) => POSTS.map((p, k) => ({ x: p.at.x, y: p.at.y, r: NEAR - 1, name: 'Road', good: !!g.task.held[k] })).concat(g.task.free ? [] : [{ x: FORTGATE.x, y: FORTGATE.y, r: 6, name: 'Fort gate' }]),

  tasks(g) {
    const T = g.task, out = [];
    out.push(T.free ? { text: 'Maharaja Chhatrasal is free', done: true } : { text: 'Free Maharaja Chhatrasal', bar: Math.max(0, T.fort), bad: T.fort < 0.35 });
    out.push(`Roads shut: ${T.held.reduce((a, b) => a + b, 0)} of 4 (5 men each)`, { text: 'Hunger in the camp of Nawab Muhammad Khan Bangash', bar: T.hunger });
    if (T.son === 1) out.push({ text: 'Stop Qaim Khan before he reaches his father', bad: true }); else if (T.son === 2) out.push({ text: 'Qaim Khan is beaten', done: true });
    out.push(`Keep Peshwa Bajirao safe${health(mine(g, 0, 'bajirao')[0])}`); return out;
  },
  risks: (g) => { const T = g.task; return [!T.free && { text: `Fort ${Math.max(0, Math.round(T.fort * 100))}%`, bad: T.fort < 0.35 }, T.son === 1 && { text: 'Stop Qaim Khan!', bad: true }, alive('Peshwa Bajirao', mine(g, 0, 'bajirao')[0]), until('Rains', PATIENCE[g.difficulty] - g.time, true), atLeast(soldiers(g, 0).length, 6, true)]; },

  truth: '<b>What happened in 1729:</b> Maharaja Chhatrasal had already lost Jaitpur, but he got away and met Peshwa Bajirao in March. In the game he must still be freed. Together they shut in Bangash. His son Qaim Khan came with fresh troops and was beaten. Then Bangash held Jaitpur for months while his men starved. In May the Peshwa went home before the rains. The Maharaja kept up the siege, and in August let Bangash go, who promised never to attack Bundelkhand again and kept his word. The Maharaja gave the Peshwa about a third of his lands. And Mastani came to live with the Peshwa; by most accounts she was the Maharaja’s daughter, and her mother was a Muslim. The Peshwa’s family never accepted her.',
  ending(g) {
    if (g.over === 'victory') return ['Bundelkhand is free', 'Maharaja Chhatrasal was free, and Bundelkhand with him. Nawab Muhammad Khan Bangash could go home if he kept the peace.'];
    return [{ peshwa: 'Peshwa Bajirao must leave the field', men: 'Too few are left', son: 'Father and son have met', time: 'The rains are here' }[g.task.end] || 'Jaitpur has fallen', 'The help came too late for Maharaja Chhatrasal. Next time: close the ring faster, and keep riders ready for the son.'];
  },
};

// ================================================================ 3. Before Delhi: beat whoever comes out of the gate, and be gone in time. The force of the city is stronger than you beside its cannon and weaker far away from them.
// So: show your banner before the wall until the gate opens, fall back over the fields, give the sign when they are far from their guns, and then ride south before the three armies have closed the road.
const GATE = spot(10, 57), MALCHA = spot(48, 85), OUT = spot(88, 105), TRENCH = [[14.5, 60], [19.5, 65], [23.5, 71], [27.5, 76]].map(([x, y]) => spot(x, y)), REACH = 8.5, LURE = spot(49, 81);
export const SHOW = [spot(29, 44), spot(37, 60), spot(9, 84)], WINGS = [spot(62, 72), spot(38, 100)];
const DEEP = 17, SURPRISE = 24, LONGEST = 145, FEAST = 560, SHUT = 790, REST = 62; // so far from the guns the sign is good; seconds that it helps; the gate opens at the latest; the armies set out; the last road is shut
// Inside the wall: the main street from the Lahori gate to the palace, a street from the palace to the Delhi gate, one across from the Kashmiri to the Turkman gate, and the market place inside the Ajmeri gate.
const STREETS = [[-2.7, 46, 0.7, 61], [2, 41.8, 14, 43.6], [-11, 51.2, -2, 52.6], [0, 49.2, 11, 50.4], [2.6, 50.6, 7.6, 56.4]];
const DELHI = [
  ['town', -3, 41], ['storehouse', 8, 40, 3], ['house', 10, 40], ['house', 12, 40, 3], // the palace; the Rajghat stairs
  ['house', 2, 45, 3], ['house', 4, 45], ['house', 2, 47], ['house', 4, 47, 3], ['house', 9, 45, 3], ['house', 11, 45], // between the street to the Delhi gate and the one to the Turkman gate
  ['market', 3, 51], ['house', 2, 56, 3], // the market place
  ['barracks', -7, 47], ['house', -6, 45, 3], ['house', -10, 48, 3], ['house', -10, 54], ['house', -8, 54, 3], ['house', -6, 54], ['house', -6, 57, 3], ['house', 1, 59], // west of the main street, and by the gates
];
const guns = (p) => Math.min(...TRENCH.map((t) => far(t, p)));

export const delhi = {
  names: ['Marathas', 'Mughals'], flags: ['peshwa', 'mughal'], weather: 'fair', folk: true, nobuild: true, notrain: true,
  village: { hall: 'camp', guard: 0.7, lead: 1.3, res: { food: 2000, wood: 500, stone: 100, iron: 100 }, most: 100, comes: 'The ride to Delhi begins', near: 'The scouts have seen the walls of Delhi. One minute more.', here: 'The road to Delhi is open. It is time to ride.', raises: { camp: ['villager'], stable: ['marathahorse'] }, camp: { at: [84, 31], king: [], name: 'the camp of the Mughal army', men: ['mughalbow', 'matchlockman', 'swordsman'] } },
  land: city.with({ starts: [[48, 85], [12, 58]], wells: 0, paved: STREETS, sights: [['well', 7, 51.6], ['well', 24.5, 44.5], ['well', 33.5, 70.5], ['well', 48.5, 81.5], ['haystack', 48.5, 55.5], ['haystack', 80.5, 58.5], ['fruittree', 28.5, 81.5], ['fruittree', 30.5, 81.5], ['fruittree', 29.5, 79.5]] }),
  story: 'Three of the emperor’s generals were looking for Peshwa Bajirao near Mathura. They were sitting at a feast, because they had heard that he was beaten and had run away. But he had ridden round them. In front of him lay Delhi. He had seen it once as a young man, riding with his father. He could have taken it. He did not want to: if he burnt Delhi, he would get nothing, but if he only frightened it, the emperor might give him Malwa. Beat whatever comes out of the gate. Then ride, before the feast is over.',
  hint: 'Gather, build and train soldiers first. Then beat the force that comes out of the gate, and be gone before the armies return.',

  setup(g) {
    begin(g, { phase: 'show', shown: [0, 0, 0], at: [0, 0, 0], said: 0, load: [2, 3, 4, 5] });
    clear(g, (e) => city.plan.wall.some(([x, y], k, W) => off(e.x - O, e.y - O, [[x, y], W[(k + 1) % W.length]]) < 1.6) || [MALCHA, GATE, OUT, ...SHOW, ...WINGS].some((p) => far(e, p) < 6) || TRENCH.some((t) => far(e, t) < 3) || far(e, spot(26, 70)) < 6);
    ramparts(g, city, 1); for (const b of g.active) if (b.kind === 'building') calm(b);
    for (const [type, x, y, style] of DELHI) { const b = raise(g, type, 1, O + x, O + y); if (b) { if (style) b.style = style; calm(b); } }
    for (const [x, y] of [[9, 66], [12, 67], [14, 65], [10, 70], [1, 65], [-2, 66], [3, 68], [34, 72], [36, 70], [58, 42], [60, 44], [49, 87], [51, 85]]) { const b = raise(g, 'house', 1, O + x, O + y); if (b) { b.style = 2; calm(b); } }
    for (let k = 0; k < 4; k++) for (const [d, e] of [[k, 0], [k, 4], [0, k], [4, k + 1]]) if (g.canPlace(0, 'wall', O + 41 + d, O + 38 + e, true)) { const w = g.addBuilding('wall', 1, O + 41 + d, O + 38 + e, true); w.style = 3; calm(w); } // the old fort by the river, half empty
    put(g, 'bajirao', 0, MALCHA.x, MALCHA.y)[0].firm = 1; ranks(g, 'marathahorse', 0, MALCHA.x + 1, MALCHA.y + 3, 22, 6);
    put(g, 'malharrao', 0, WINGS[0].x, WINGS[0].y); ranks(g, 'marathahorse', 0, WINGS[0].x, WINGS[0].y + 2, 13, 5); put(g, 'ranojishinde', 0, WINGS[1].x, WINGS[1].y); ranks(g, 'marathahorse', 0, WINGS[1].x, WINGS[1].y + 2, 13, 5); for (const u of soldiers(g, 0)) if (!u.def.hero) u.hp = u.maxHp = Math.round(u.maxHp * ({ hard: 1.25 }[g.difficulty] || 1));
    TRENCH.forEach((p, k) => { for (const M of put(g, 'cannon', 1, p.x, p.y)) { M.gun = k; M.fled = true; M.firm = 1; M.cooldown = 1e9; M.pin = { x: M.x, y: M.y }; } for (const u of put(g, 'matchlockman', 1, p.x + 1, p.y + 1, many(g, 3), 3)) { u.trench = k; } });
    know(g, city.open); mapped(g); for (const p of g.players) p.popCap = 260;
  },

  act(g, key) {
    const T = g.task; if (key !== 'sign' || T.phase !== 'chase' || T.sign) return;
    const force = soldiers(g, 1).filter((u) => u.city), deep = force.filter((u) => guns(u) > DEEP).length, own = soldiers(g, 0);
    if (deep < force.length * 0.6) { T.early = g.time; T.home = g.time + 14; say(g, 'Too early! They see the wings and ride back to their guns.', true); return; }
    T.sign = g.time; T.phase = 'turn'; say(g, 'Now turn! Let Malhar Rao Holkar and Ranoji Shinde charge!'); g.events.push({ type: 'horn', x: MALCHA.x, y: MALCHA.y });
    const mid = { x: force.reduce((s, u) => s + u.x, 0) / force.length, y: force.reduce((s, u) => s + u.y, 0) / force.length }; for (const u of own) if (!(u.type === 'bajirao') && far(u, mid) < 60) g.cmdMove([u], mid.x + (u.id % 5) - 2, mid.y + (u.id % 3) - 1, true); ping(g, mid);
  },
  acts: (g) => (g.task.phase === 'chase' ? [{ key: 'sign', label: 'Give the sign to turn' }] : []),

  judge(g) {
    const T = g.task, P = hero(g, 'bajirao', 'Peshwa Bajirao'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    lasting(g, HOLD.delhi, true); const own = soldiers(g, 0), go = orders(g, 26), near = (p, r) => own.some((o) => far(o, p) < r), done = (end, over) => { T.end = end; g.over = over; };
    if (!P) return done('peshwa', 'defeat'); if (own.length < 8) return done('men', 'defeat');
    if (own.some((u) => far(u, GATE) < 3.2)) return done('gate', 'defeat');
    if (T.said < 1 && g.time > 3) { T.said = 1; say(g, 'Delhi. Nobody expected the Peshwa here.'); say(g, 'Ride with the banner before the wall, out of reach of the cannon. The court must see that the Peshwa is alive.'); for (const p of SHOW) ping(g, p); }
    if (T.said < 2 && g.time > 15) { T.said = 2; say(g, 'No fire and no man through the gate. That is an order.'); ping(g, GATE); }

    // ---- the banner before the wall
    if (T.phase === 'show') {
      SHOW.forEach((p, k) => { if (!T.shown[k] && far(P, p) < 5) { T.at[k] += dt; if (T.at[k] > 16) { T.shown[k] = 1; say(g, ['They have seen the banner from the Delhi Gate. Drums in the palace!', 'On the roofs people are pointing at the banner.', 'The western gates have seen it too.'][k]); } } });
      const n = T.shown.reduce((a, b) => a + b, 0); if (n === 3 || g.time > LONGEST) {
        T.phase = 'come'; T.t = g.time; say(g, 'The gate is opening. Young riders in scarlet and gold. Beside their guns they are strong: do not ride at them. Wait at the ring in the fields until they follow.'); ping(g, LURE);
        const f = ranks(g, 'mughalhorse', 1, GATE.x + 3, GATE.y + 3, many(g, g.difficulty === 'standard' ? 21 : 26), 6); for (const u of f) u.city = 1; T.many = f.length; T.wave = 1;
      }
    }
    if (T.phase === 'rest' && g.time > T.w + REST) { // the second time they are wiser
      T.phase = 'come'; T.t = g.time; T.sign = T.ripe = 0; if (!T.guard) { // first the riders of the palace, as rash as the young ones
        T.guard = 1; const f = [...ranks(g, 'mughalhorse', 1, GATE.x + 3, GATE.y + 3, many(g, 14), 6), ...ranks(g, 'mughalbow', 1, GATE.x + 3, GATE.y + 8, many(g, 5), 5)]; for (const u of f) u.city = 1; T.many = f.length; say(g, 'The gate opens again. Now the riders of the palace come out, to do better than the young ones. Wait for them at the ring.'); ping(g, LURE); return;
      }
      T.wave = 2; say(g, 'The gate opens for the third time. Mir Hasan Khan himself, with old soldiers. Draw him to the same ring. He follows only while he sees the riders close before him.'); ping(g, GATE);
      const f = [...put(g, 'mirhasankhan', 1, GATE.x + 2, GATE.y + 3), ...put(g, 'shivsingh', 1, GATE.x + 4, GATE.y + 3), ...ranks(g, 'mughalhorse', 1, GATE.x + 3, GATE.y + 4, many(g, g.difficulty === 'standard' ? 20 : 28), 7), ...ranks(g, 'mughalbow', 1, GATE.x + 3, GATE.y + 9, many(g, 6), 6)]; for (const u of f) u.city = 1; T.many = f.length;
    }
    const foes = soldiers(g, 1), force = foes.filter((u) => u.city), meet = spot(26, 69);
    if (T.phase === 'come' && (g.time > T.t + 34 || force.some((u) => near(u, 9)))) { T.phase = 'chase'; T.c = g.time; say(g, T.wave === 1 ? 'Fall back a little. Let them come away from their guns.' : 'Keep them in sight behind you, and ride for the ring. Too far ahead, and they turn back to their guns.'); }
    if ((T.phase === 'chase' || T.phase === 'turn') && force.length < T.many * 0.36) {
      T.phase = T.wave === 1 ? 'rest' : 'away'; T.w = g.time; say(g, T.wave === 1 ? (T.guard ? 'The riders of the palace turn round too. Let them go, and gather your men. More riders have come up from the camp.' : 'The young riders have had enough. Let them go home, and gather your men. More riders have come up from the camp.') : 'They are beaten. The road to the gate is theirs: let them go.'); for (const u of force) { u.fled = true; u.order = null; u.def = at(u.type, 3.6); }
      ranks(g, 'marathahorse', 0, MALCHA.x + 2, MALCHA.y + 4, T.wave === 1 ? 12 : 10, 6);
    }

    if (T.phase === 'rest' || T.phase === 'away') for (const u of own) if (guns(u) > 14 && g.time - (u.lastHit || -99) > 5) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.012 * dt); // water from the wells of Malcha

    // ---- the three armies
    if (!T.feast && (g.time > FEAST || (T.phase === 'away' && g.time > T.w + 48))) {
      T.feast = g.time; say(g, 'The feast at Mathura is over. The armies are coming.', true); ping(g, spot(98, 24));
      [[97, 30], [101, 34], [92, 26]].forEach(([x, y], k) => { for (const u of [...ranks(g, 'mughalhorse', 1, O + x, O + y, many(g, 11), 4), ...ranks(g, 'rajput', 1, O + x, O + y + 5, many(g, 3), 3)]) { u.army = k; u.leg = 0; } });
    }
    if (T.feast && !T.road && g.time > T.feast + 9) { T.road = 1; say(g, T.phase !== 'away' ? 'The road to the south will soon be shut. Beat the riders of the city quickly: before that they would follow the Peshwa on the road.' : 'The road to the south is still open. Ride! At least 8 men, and more than half of all who are left, must reach the ring with Peshwa Bajirao.'); if (T.phase === 'away') ping(g, OUT); }
    if (T.phase === 'away' && !T.clash) { // Badshahpur: the riders of the Wazir on the road south
      T.clash = g.time; for (const u of [...ranks(g, 'mughalhorse', 1, O + 74, O + 95, many(g, 8), 5), ...ranks(g, 'warelephant', 1, O + 77, O + 97, 1, 2), ...ranks(g, 'matchlockman', 1, O + 76, O + 93, many(g, 3), 5)]) { u.army = 3; u.leg = 0; }
      T.wazir = soldiers(g, 1).filter((u) => u.army === 3).length; T.behind = 0; say(g, 'Riders of the Wazir stand on the road at Badshahpur. Break through with the attack march (Q), so that the men strike on the way.', true); ping(g, spot(74, 95));
    }
    const bar = foes.filter((u) => u.army === 3); if (T.clash && g.time > T.clash + 1 && !T.behind && bar.length <= T.wazir * 0.4) { // the second line of the Wazir
      T.behind = g.time; const f = [...ranks(g, 'mughalhorse', 1, O + 82, O + 104, many(g, 5), 5), ...ranks(g, 'mughalbow', 1, O + 84, O + 106, many(g, 3), 4)]; for (const u of f) { u.army = 3; u.leg = 0; } T.wazir = bar.length + f.length; ping(g, spot(82, 104)); say(g, 'A second troop of the Wazir comes up behind them.', true);
    } else if (T.behind && !T.van && bar.length <= T.wazir * 0.35) { // the foremost of the three armies
      T.van = g.time; const f = [...ranks(g, 'mughalhorse', 1, O + 97, O + 88, many(g, 6), 5), ...ranks(g, 'rajput', 1, O + 99, O + 91, many(g, 4), 4)]; for (const u of f) { u.army = 3; u.leg = 0; } T.wazir = bar.length + f.length; ping(g, spot(97, 88)); say(g, 'The foremost riders of the three armies have caught up. Beat them off, then the road is free!', true);
    } else if (T.van && !T.free && bar.length <= T.wazir * 0.35) { T.free = 1; say(g, 'They give way. The road to the south is free!'); ping(g, OUT); }
    if (T.phase === 'away' && T.free && far(P, OUT) < 8 && own.filter((u) => far(u, OUT) < 12).length >= Math.max(8, own.length * 0.6)) return done('won', 'victory');
    if (g.time > (T.feast || FEAST) + SHUT - FEAST) return done('late', 'defeat');

    // ---- the men
    const lured = T.wave === 2 && T.phase === 'chase' && force.length > 0 && (() => { let best = 99; for (const u of force) if (guns(u) < 34) for (const o of own) best = Math.min(best, far(u, o)); return best < 16; })(); // the second force stays together: all follow, or all turn back
    if (T.wave === 2 && T.phase === 'chase') { if (lured) T.held = g.time; else if (g.time > Math.max(T.held || 0, T.c, T.told || 0) + 9 && force.length) { T.told = g.time + 14; say(g, 'They do not follow. Ride nearer to them, then fall back slowly.'); ping(g, meet); } } // or nobody knows why nothing happens
    const POSTS_ = [[spot(88, 60), spot(70, 92)], [spot(94, 66), spot(80, 98)], [spot(74, 60), spot(62, 88)], [spot(74, 95), spot(74, 95)]];
    for (const u of mine(g, 1)) {
      if (u.gun >= 0) { if (u.pin) { u.x = u.pin.x; u.y = u.pin.y; } T.load[u.gun] -= dt; const prey = own.filter((o) => far(o, u) < REACH); if (T.load[u.gun] <= 0 && prey.length) { T.load[u.gun] = 3.2; g.shoot(u, prey[Math.floor(g.time * 7) % prey.length], UNITS.cannon); if (!T.shot) { T.shot = 1; say(g, 'Too near the cannon in the trench!', true); } } continue; }
      if (u.fled) { if (far(u, GATE) < 5 || g.time > (T.w || 0) + 40) leave(g, u); else go(u, GATE, 3, false); continue; }
      if (u.trench >= 0) { if (far(u, TRENCH[u.trench]) > 3) { if (u.order && u.order.t === 'attack') u.order = null; go(u, TRENCH[u.trench], 2, false); } continue; }
      if (u.army >= 0) { if (near(u, 9)) { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; } const way = POSTS_[u.army], to = way[Math.min(u.leg, 1)]; if (far(u, to) < 5) { if (u.leg < 1) u.leg++; } else { const d = at(u.type, 2.7); if (u.def !== d) u.def = d; go(u, { x: to.x + (u.id % 7) - 3, y: to.y + (u.id % 5) - 2 }, 3, false); } continue; }
      if (!u.city) continue;
      if (T.phase === 'come') { go(u, { x: meet.x + (u.id % 7) - 3, y: meet.y + (u.id % 5) - 2 }, 3, false); continue; }
      const mid = g.difficulty !== 'hard', stun = T.sign && g.time < T.sign + SURPRISE + (mid ? 6 : 0), atk = stun ? (mid ? 0.35 : 0.5) : guns(u) < DEEP ? (mid ? 1.6 : 1.3) : 1, /* on Easy and Medium the turn is worth more, and a fight without it costs more */ d = at(u.type, stun ? 2.4 : 3.3, atk); if (u.def !== d) u.def = d;
      if (T.home > g.time) { if (u.order && u.order.t === 'attack') u.order = null; go(u, meet, 5, false); continue; }
      const prey = own.reduce((b, o) => (!b || far(o, u) < far(b, u) ? o : b), null), dist = far(prey, u);
      if (dist < 7 || T.phase === 'turn') { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); } else if ((T.wave === 2 ? lured : dist < 27 && guns(u) < 34)) go(u, { x: prey.x + (u.id % 5) - 2, y: prey.y + (u.id % 3) - 1 }, 3, false); else go(u, meet, 6, false);
    }
    if (T.phase === 'chase' && !T.ripe && force.filter((u) => guns(u) > DEEP).length > force.length * 0.6) { T.ripe = 1; say(g, 'They are far from their guns now, and in no order. Give the sign!'); }
  },

  rings: (g) => g.task.village?.t0 === null ? [] : (g.task.phase === 'show' ? SHOW.filter((p, k) => !g.task.shown[k]).map((p) => ({ x: p.x, y: p.y, r: 5, name: 'Show the banner' })) : g.task.phase === 'away' ? [{ x: OUT.x, y: OUT.y, r: 8, name: 'The road south' }] : g.task.phase === 'come' || g.task.phase === 'chase' ? [{ x: LURE.x, y: LURE.y, r: 5, name: 'Draw them to here' }] : []).concat(g.task.phase === 'show' || soldiers(g, 0).some((u) => guns(u) < REACH + 9) ? TRENCH.map((t) => ({ x: t.x, y: t.y, r: REACH, bad: true, small: true })) : []), // how far the cannon reach, for whoever comes near

  tasks(g) {
    const T = g.task, out = [], P = mine(g, 0, 'bajirao')[0], force = soldiers(g, 1).filter((u) => u.city);
    if (T.phase === 'show') out.push(`Show the banner before the wall: ${T.shown.reduce((a, b) => a + b, 0)} of 3`, { text: 'Peshwa Bajirao carries it. He must stay in each ring for a while', bar: Math.min(1, Math.max(0, ...SHOW.map((p, k) => (!T.shown[k] && P && far(P, p) < 5 ? T.at[k] / 16 : 0)))) });
    else if (T.phase === 'rest') out.push({ text: T.guard ? 'The riders of the palace are beaten' : 'The young riders are beaten', done: true }, `Gather your men out of reach of the cannon. They bind their wounds. The gate opens again in ${clock(Math.max(0, T.w + REST - g.time))}`);
    else if (T.phase === 'away') { const own = soldiers(g, 0), need = Math.max(8, Math.ceil(own.length * 0.6)), here = own.filter((u) => far(u, OUT) < 12).length; out.push({ text: 'The force of the city is beaten', done: true }, T.free ? { text: 'The road is free', done: true } : T.van ? 'Beat off the foremost riders of the three armies' : 'Break the riders of the Wazir on the road', 'Bring Peshwa Bajirao to the ring in the south', { text: `Men there with him: ${here} of ${need}`, bar: Math.min(1, here / need) }); }
    else { out.push({ text: T.wave === 1 ? T.guard ? 'Beat the riders of the palace' : 'Beat the young riders' : 'Beat the force of Mir Hasan Khan', bar: 1 - force.length / T.many }); if (T.phase === 'come') out.push(T.wave > 1 ? 'Not beside their guns: ride near them, let them follow you, and go back to the ring' : 'Not beside their guns: wait at the ring until they follow'); if (T.phase === 'chase') { const m = force.length ? force.filter((u) => guns(u) > DEEP).length / force.length : 0; out.push({ text: m > 0.6 ? 'They are far from their guns: give the sign!' : 'Draw them away from their guns, to the ring', bar: Math.min(1, m / 0.6) }); } }
    out.push('Send no man through the city gate'); if (T.feast) out.push({ text: `The last road is shut in ${clock(Math.max(0, T.feast + SHUT - FEAST - g.time))}`, bad: true });
    out.push(`Keep Peshwa Bajirao safe${health(P)}`); return out;
  },
  risks: (g) => { const T = g.task; return [alive('Peshwa Bajirao', mine(g, 0, 'bajirao')[0]), atLeast(soldiers(g, 0).length, 8, true), { text: 'Not through the gate!' }, until('Road shut', (T.feast || FEAST) + SHUT - FEAST - g.time, !T.feast)]; },

  truth: '<b>What happened in 1737:</b> Peshwa Bajirao made a journey of ten days in two days and camped outside Delhi. First his men robbed the crowd at a festival outside the city; by a Mughal history they killed people too. Next Mir Hasan Khan came out with some thousands of riders and was beaten near Rikabganj. The Peshwa wrote that he had thought of burning the suburbs, but gave up the idea. He did not enter the city. He slipped away after a clash at Badshahpur. But all had seen how weak the empire was. Two years later Nader Shah of Persia took Delhi, and his soldiers killed many thousands of its people.',
  ending(g) {
    if (g.over === 'victory') return ['Delhi has seen Peshwa Bajirao', 'The court had seen the Peshwa, and the city stood unhurt. Nobody would say again that Peshwa Bajirao ran away.'];
    return [{ peshwa: 'Peshwa Bajirao must leave the field', men: 'Too few are left', gate: 'A man at the gate' }[g.task.end] || 'The armies have closed in', g.task.end === 'gate' || g.task.end === 'late' ? 'The great prize had cost the Peshwa too much. Next time: stay outside the gate, and leave sooner.' : 'The great prize had cost the Peshwa too much. Next time: draw them far from their guns, and let all three troops charge together.'];
  },
};

// ================================================================ 4. Bhopal: the best guns in India, beaten by leaving them alone. First stop every sack of grain on three roads. Then the Nizam marches out in a square with cannon at its corners: whoever
// rides at it falls, whoever loses sight of it lets it go. He turns back when your riders stay round him, just out of reach, and nothing comes through to feed him.
const TOWN = spot(52, 60), GOAL = spot(21, 5), ROADS = [
  { name: 'the road from the north', way: [[21, 5], [21, 13], [28, 33], [34, 50], [40, 56]] }, { name: 'the road from Raisen', way: [[110, 47], [102, 49], [88, 49], [76, 49], [72, 57], [68, 59]] }, { name: 'the road along the lake', way: [[1, 68], [14, 68], [24, 65], [34, 64]] },
], GRASS = [spot(37, 30), spot(20, 39), spot(52, 5)], BATTERIES = [[35, 60], [37, 52], [54, 46], [66, 38], [74, 45], [71, 56]].map(([x, y]) => spot(x, y)), CORNERS = [[-5, -5], [5, -5], [-5, 5], [5, 5]];
export const NIZAMS = { REACH: 10, NEAR: 15.5, WIDE: 24 }; // his guns reach so far; round the marching square: where your riders are safe, and where he still feels them
const EAT = 230, OUTGO = 175, STEP = 0.5, LIMIT = { easy: 14, standard: 12, hard: 8 }; // seconds for his stores; he marches out at the latest; tiles a second; so many carts are enough for him

export const bhopal = {
  names: NIZAM, flags: NIZAM_FLAGS, weather: 'fair', nobuild: true, notrain: true,
  village: { hall: 'camp', guard: 0.7, lead: 1.6, res: { food: 2000, wood: 500, stone: 100, iron: 100 }, most: 110, foe: 'Nizam Asaf Jah', camp: { at: [28, 62] }, /* west of the town: the land's own place lies beside Malhar Rao Holkar and the road out */ raises: { camp: ['villager'], stable: ['marathahorse'] } },
  land: lake.with({ starts: [[78, 15], [52, 60]], wells: 0, sights: [['well', 49.5, 65.5], ['well', 60.5, 61.5], ['well', 45.5, 60.5], ['fire', 80.5, 12.5], ['haystack', 36.5, 29.5], ['haystack', 38.5, 31.5], ['haystack', 19.5, 38.5], ['haystack', 21.5, 40.5], ['haystack', 51.5, 4.5], ['haystack', 53.5, 6.5]] }),
  story: 'The emperor had called for the old Nizam, the man whom Peshwa Bajirao had caught at Palkhed. He was back with a great army and the best guns in India. This time he would not leave them behind. So the Peshwa let him keep them. He could wait. The Nizam had gone into Bhopal, with the lake at his back, and felt safe there. The Peshwa’s brother Chimaji stood on the Tapti and let no help come from the south. Now keep every sack of grain out of that town.',
  hint: 'Gather, build and train soldiers first. Stay out of reach of the guns, and take away the grass, the grain and the road.',

  setup(g) {
    begin(g, { phase: 'shut', food: 1, came: 0, stopped: 0, n: 0, next: 16, grass: [0, 0, 0], load: BATTERIES.map((_, k) => k), said: 0, sortie: 92 });
    clear(g, (e) => lake.plan.wall.some(([x, y], k, W) => off(e.x - O, e.y - O, [[x, y], W[(k + 1) % W.length]]) < 1.6) || ROADS.some((r) => off(e.x - O, e.y - O, r.way) < 2.2) || BATTERIES.some((b) => far(e, b) < 4) || GRASS.some((b) => far(e, b) < 4) || [[78, 15], [21, 13], [102, 50], [65, 42]].some(([x, y]) => far(e, spot(x, y)) < 6));
    ramparts(g, lake, 1); for (const b of g.active) if (b.kind === 'building') calm(b);
    for (const [type, x, y, style] of [['town', 31, 73, 0], ['town', 46, 60, 3], ['market', 51, 58, 3], ['storehouse', 59, 74, 3]]) { const b = raise(g, type, 1, O + x, O + y); if (b) { if (style) b.style = style; calm(b); } }
    for (const [x, y] of [[48, 53], [51, 52], [46, 56], [55, 55], [58, 57], [61, 58], [44, 67], [42, 63], [57, 61], [63, 62], [66, 63], [50, 68], [51, 64], [55, 65], [60, 66], [64, 67], [68, 67], [42, 68], [45, 71], [49, 70], [53, 69], [58, 70], [62, 71], [66, 71], [50, 73], [40, 71]]) { const b = raise(g, 'house', 1, O + x, O + y); if (b) { b.style = 2; calm(b); } }
    for (const [x, y] of [[62, 39], [65, 41], [61, 43], [68, 43], [64, 46], [69, 48]]) calm(raise(g, 'camp', 1, O + x, O + y)); for (const [x, y] of [[80, 11], [76, 11]]) calm(raise(g, 'camp', 0, O + x, O + y));
    put(g, 'bajirao', 0, O + 78, O + 16)[0].firm = 1; ranks(g, 'marathahorse', 0, O + 77, O + 19, 44, 9); put(g, 'malharrao', 0, O + 22, O + 14); ranks(g, 'marathahorse', 0, O + 22, O + 17, 16, 6); put(g, 'ranojishinde', 0, O + 101, O + 47); ranks(g, 'marathahorse', 0, O + 101, O + 50, 16, 6); hardy(g, 1.5);
    BATTERIES.forEach((p, k) => { for (const M of put(g, 'cannon', 1, p.x, p.y)) { M.gun = k; M.fled = true; M.firm = 1; M.cooldown = 1e9; M.pin = { x: M.x, y: M.y }; } for (const u of ranks(g, 'matchlockman', 1, p.x, p.y + 2, many(g, 3), 3)) { u.post = { ...p }; u.wall = 1; } });
    know(g, lake.open); mapped(g); for (const p of g.players) p.popCap = 260;
  },

  judge(g) {
    const T = g.task, P = hero(g, 'bajirao', 'Peshwa Bajirao'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    lasting(g, HOLD.bhopal, true); const own = soldiers(g, 0), go = orders(g, 28), near = (p, r) => own.some((o) => far(o, p) < r), done = (end, over) => { T.end = end; g.over = over; }, all = mine(g, 1);
    if (!P) return done('peshwa', 'defeat'); if (own.length < 10) return done('men', 'defeat');
    if (T.said < 1 && g.time > 3) { T.said = 1; say(g, 'He is in Bhopal. Close the roads.'); for (const r of ROADS) ping(g, spot(...r.way[1])); }
    if (T.said < 2 && g.time > 13) { T.said = 2; say(g, 'Not so near! His guns reach further than our spears.'); say(g, 'Your men fight best beside a captain: the Peshwa, Malhar Rao Holkar or Ranoji Shinde.'); }

    const lead = own.filter((u) => u.def.hero); for (const u of own) if (u.type === 'marathahorse') { const d = lead.some((h) => far(h, u) < 12) ? at(u.type, UNITS[u.type].speed, 1.4) : UNITS[u.type]; if (u.def !== d) u.def = d; } // near a captain they ride like ten

    // ---- grain: trains of carts from three sides, with men to guard them
    if (g.time > T.next && T.phase !== 'back') {
      const k = T.phase === 'march' ? 0 : [0, 1, 2, 0, 1, 2, 0, 1][T.n % 8], R = ROADS[k].way, x = O + R[0][0], y = O + R[0][1], n = T.n++; T.next = g.time + (T.phase === 'march' ? 48 : 27);
      for (const u of [...put(g, 'supplycart', 1, x, y, 2, 2), ...put(g, 'carter', 1, x + 1, y + 1, 2, 2)]) { u.fled = true; u.road = k; u.leg = 0; u.train = n; }
      for (const u of [...ranks(g, n % 2 ? 'rajput' : 'nizamhorse', 1, x, y + 1, many(g, 4 + Math.min(3, n >> 2)), 4), ...ranks(g, 'swordsman', 1, x, y - 1, many(g, 2), 3)]) { u.road = k; u.leg = 0; u.train = n; }
      say(g, n === 0 ? 'Grain carts from the north. Stop them.' : `Grain carts on ${ROADS[k].name}.`, true); ping(g, spot(...R[1]));
    }

    // ---- grass: carry it off before his horses eat it
    GRASS.forEach((p, k) => { if (T.grass[k] >= 0 && own.filter((u) => far(u, p) < 4 && !u.housed).length > 3) { T.grass[k] += dt; if (T.grass[k] > 8) { T.grass[k] = -1; T.food = Math.max(0, T.food - 0.09); const left = T.grass.filter((v) => v >= 0).length; say(g, left ? 'Your men tie the grass behind their saddles. His horses will not have it.' : 'No grass left. His elephants and horses are hungry.'); } } });

    // ---- the sharp fight, and the march
    if (T.phase === 'shut') {
      T.food = Math.max(0, T.food - dt / EAT);
      if (g.time > T.sortie) { T.sortie = 1e9; const s = spot(38, 52); for (const u of [...ranks(g, 'nizamhorse', 1, s.x - 3, s.y - 3, many(g, g.difficulty === 'hard' ? 13 : 10), 4), ...ranks(g, 'rajput', 1, s.x - 6, s.y, many(g, 4), 2)]) u.raid = 1; say(g, 'His riders come out to open the northern road!', true); ping(g, s); }
      if (g.time > OUTGO || T.food < 0.2) {
        T.phase = 'march'; T.t = g.time; T.C = spot(37, 53); T.leg = 0; T.next = g.time + 22; T.heart = 0.62 + T.food * 0.6; T.full = T.heart; T.load = [1, 2, 3, 4]; for (const u of all) if (u.wall || u.gun >= 0) { if (far(u, T.C) < 14) leave(g, u); }
        const M = [], add = (list) => { for (const u of list) { u.sq = 1; u.ox = u.x - T.C.x; u.oy = u.y - T.C.y; M.push(u); } }; add(put(g, 'nizam', 1, T.C.x, T.C.y)); add(ranks(g, 'matchlockman', 1, T.C.x, T.C.y - 4, 10, 5)); add(ranks(g, 'swordsman', 1, T.C.x, T.C.y + 3, 12, 6)); add(ranks(g, 'nizamhorse', 1, T.C.x - 4, T.C.y - 1, 6, 2)); add(ranks(g, 'rajput', 1, T.C.x + 4, T.C.y - 1, 6, 2));
        CORNERS.forEach(([x, y], k) => { for (const u of put(g, 'cannon', 1, T.C.x + x, T.C.y + y)) { u.corner = k; u.fled = true; u.firm = 1; u.cooldown = 1e9; } });
        say(g, 'He is coming out, slowly, with guns on every side.'); ping(g, T.C); T.charge = g.time + 26;
      }
    }
    if (T.phase === 'march' && g.difficulty !== 'hard') for (const u of own) { // whoever chases a rider towards the guns, or stands where they come, draws back by himself; an order of the player to attack holds
      const d = far(u, T.C); if (d < NIZAMS.REACH + 3 && d > 0.5 && (!u.order || (u.order.t === 'attack' && u.order.auto && !u.order.resume))) g.cmdMove([u], T.C.x + (u.x - T.C.x) / d * 17, T.C.y + (u.y - T.C.y) / d * 17, false);
    }
    if (T.phase === 'march') {
      if (T.said < 3 && g.time > T.t + 6) { T.said = 3; say(g, 'Do not charge the guns. Stay between the two rings, best on the road before him: there no grain gets through either.'); }
      const way = [[34, 48], [30, 38], [26, 26], [21, 13], [21, 5]].map(([x, y]) => spot(x, y)), to = way[Math.min(T.leg, 4)], d = far(T.C, to), round = own.filter((u) => { const r = far(u, T.C); return r > 8 && r < NIZAMS.WIDE; }).length, push = Math.min(1, round / 22);
      const hard = g.difficulty === 'hard', s = STEP * ({ standard: 0.8, hard: 1.3 }[g.difficulty] || 1) * (1 - 0.45 * push) * dt; /* on Hard he marches faster, keeps his courage longer and sends his riders out more often */ if (d < 1) T.leg++; else { T.C.x += ((to.x - T.C.x) / d) * s; T.C.y += ((to.y - T.C.y) / d) * s; }
      const inside = own.filter((u) => far(u, T.C) < 8).length; if (inside > 4) { T.heart = Math.min(T.full, T.heart + 0.01 * dt); if (!(g.time < T.fool + 14)) { T.fool = g.time; say(g, 'Inside the small ring their guns are strong, and every attack gives them courage. Come out, between the two rings!', true); } }
      T.push = push; T.heart -= dt * (0.0008 + 0.0062 * push) * (hard ? 1.1 : 1);
      if (push < 0.3) { T.alone = (T.alone || 0) + dt; if (T.alone > 9 && !(g.time < (T.fool || -99) + 14)) { T.alone = 0; say(g, 'He marches as he likes. Close in round him, between the two rings!', true); ping(g, T.C); } } else T.alone = 0;
      if (g.time > T.charge) { T.charge = g.time + (hard ? 36 : 38); const prey = own.reduce((b, o) => (!b || far(o, T.C) < far(b, T.C) ? o : b), null), a = Math.atan2(prey.y - T.C.y, prey.x - T.C.x); for (const u of ranks(g, 'nizamhorse', 1, T.C.x + Math.cos(a) * 5, T.C.y + Math.sin(a) * 5, many(g, hard ? 5 : 6), 3)) u.raid = 1; say(g, 'Riders come out between his cannon. Draw them away and meet them out of reach of the guns.'); }
      if (far(T.C, GOAL) < 3) return done('gone', 'defeat');
      const N = soldiers(g, 1).find((u) => u.type === 'nizam'); if (N && g.difficulty === 'standard') N.hp = N.maxHp; else if (N && T.heart > T.full * 0.4) { N.fled = false; N.hp = Math.max(N.hp, N.maxHp * 0.5); } /* on Medium the riders hold out longer, but riding at the guns is still no way to win */ if (T.heart <= 0 || !N) { T.phase = 'back'; T.b = g.time; say(g, 'He is turning back to the town. It will not be long.'); ping(g, T.C); }
    }
    if (T.phase === 'back' && g.time > T.b + 12) return done('won', 'victory');
    if (T.came >= LIMIT[g.difficulty]) return done('fed', 'defeat');

    // ---- the men
    const foes = soldiers(g, 1), fire = (u, k, every) => { T.load[k] -= dt; const prey = own.filter((o) => far(o, u) < NIZAMS.REACH); if (T.load[k] <= 0 && prey.length) { T.load[k] = every; g.shoot(u, prey[Math.floor(g.time * 7) % prey.length], UNITS.cannon); } };
    for (const u of all) {
      if (u.dead) continue;
      if (u.gun >= 0) { u.x = u.pin.x; u.y = u.pin.y; if (T.phase === 'shut') fire(u, u.gun, 3); continue; }
      if (u.corner >= 0) { const k = u.corner, p = { x: T.C.x + CORNERS[k][0], y: T.C.y + CORNERS[k][1] }, home = T.phase === 'back' ? spot(40, 54) : p, d = at('cannon', T.phase === 'back' ? 1.2 : 1); if (u.def !== d) u.def = d; go(u, home, 1, false); if (T.phase === 'march') fire(u, k, 1.7); continue; }
      if (u.type === 'supplycart' || u.type === 'carter') {
        const way = ROADS[u.road].way.map(([x, y]) => ({ x: O + x, y: O + y })), last = u.leg >= way.length - 1, to = T.phase === 'march' && u.road === 0 ? T.C : way[Math.min(u.leg, way.length - 1)]; if (u.gone) { if (far(u, way[0]) < 4 || g.time > u.gone + 40) leave(g, u); else go(u, way[0], 3, false); continue; }
        if (near(u, 2.8) && !foes.some((o) => o.train === u.train && far(o, u) < 7)) { if (u.type === 'supplycart') { leave(g, u); if (T.last !== u.train) { T.last = u.train; T.stopped++; say(g, 'The grain is ours. The drivers may go home.'); } } else { u.gone = g.time; u.order = null; } continue; }
        if (near(u, 6.5)) { if (u.order) { u.order = null; u.path = null; } continue; } // the drivers halt when riders are so near
        if (far(u, to) < (to === T.C ? 6 : 2.5)) { if (last || to === T.C) { leave(g, u); if (u.type === 'supplycart') { T.came++; T.food = Math.min(1, T.food + 0.07); if (T.heart) T.heart = Math.min(1.2, T.heart + 0.08); if (T.fed !== u.train) { T.fed = u.train; say(g, 'Grain has reached the Nizam!', true); } } } else u.leg++; } else { const d = at(u.type, 1.8); if (u.def !== d) u.def = d; go(u, to, 1.5, false); } continue;
      }
      if (u.fled) continue;
      if (u.wall) { if (far(u, u.post) > 5) { if (u.order && u.order.t === 'attack') u.order = null; go(u, u.post, 3, false); } continue; }
      if (u.sq) { const back = T.phase === 'back', p = back ? { x: O + 40 + (u.id % 5) - 2, y: O + 55 + (u.id % 3) - 1 } : { x: T.C.x + u.ox, y: T.C.y + u.oy }, d = back ? at(u.type, 1.6) : (made[`square ${u.type}`] ||= { ...UNITS[u.type], speed: 1.4, atk: UNITS[u.type].atk * 1.7, armor: (UNITS[u.type].armor || 0) + 5 }); if (u.def !== d) u.def = d; if (back || far(u, p) > 6 || !near(u, 6)) { if (u.order && u.order.t === 'attack') u.order = null; go(u, p, 1.6, false); } else { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); } continue; }
      if (near(u, 8)) { if (u.train >= 0 && !near(u, 6) && foes.length > 90) continue; if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; }
      if (u.train >= 0) { const way = ROADS[u.road].way, to = T.phase === 'march' && u.road === 0 ? T.C : spot(...way[Math.min(u.leg, way.length - 1)]); if (far(u, to) < 5) { if (u.leg >= way.length - 1 || to === T.C) leave(g, u); else u.leg++; } else { const d = at(u.type, 1.8); if (u.def !== d) u.def = d; go(u, to, 2, false); } continue; }
      if (u.raid) { if (u.def.speed < 2) u.def = UNITS[u.type]; const prey = own.reduce((b, o) => (!b || far(o, u) < far(b, u) ? o : b), null); go(u, T.phase === 'shut' ? spot(25, 22) : prey, 3, false); }
    }
    for (const u of own) if (u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 8) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.012 * dt);
  },

  rings: (g) => (g.task.phase === 'shut' ? GRASS.filter((p, k) => g.task.grass[k] >= 0).map((p) => ({ x: p.x, y: p.y, r: 4, name: 'Grass' })) : g.task.phase === 'march' ? [{ x: g.task.C.x, y: g.task.C.y, r: NIZAMS.NEAR }, { x: g.task.C.x, y: g.task.C.y, r: NIZAMS.WIDE }] : []),

  tasks(g) {
    const T = g.task, out = [];
    if (T.phase === 'shut') out.push({ text: 'Food in Bhopal', bar: T.food }, `Grass carried off: ${T.grass.filter((v) => v < 0).length} of 3`);
    else if (T.phase === 'march') out.push({ text: 'Courage of his army', bar: Math.max(0, Math.min(1, T.heart / T.full)) }, T.push > 0.75 ? { text: 'Your riders are all round him', done: true } : 'Keep 22 riders between the two rings');
    else out.push({ text: 'The Nizam turns back', done: true });
    out.push({ text: `Grain carts that came through: ${T.came} of ${LIMIT[g.difficulty]}`, bad: T.came > 3 }); out.push(`Keep Peshwa Bajirao safe${health(mine(g, 0, 'bajirao')[0])}`); return out;
  },
  risks: (g) => { const T = g.task; return [{ text: `Carts through ${T.came} of ${LIMIT[g.difficulty]}`, bad: T.came > 3 }, alive('Peshwa Bajirao', mine(g, 0, 'bajirao')[0]), T.phase === 'march' && { text: `He escapes in ${Math.max(0, Math.round(far(T.C, GOAL) - 3))} steps`, bad: far(T.C, GOAL) < 12, more: true }, atLeast(soldiers(g, 0).length, 10, true)]; },

  truth: '<b>What happened at Bhopal:</b> hunger decided it. There was a sharp fight on 24 December 1737, and the Nizam’s guns did great harm. But no grain and no help came through. He tried to march away under the cover of his cannon, some three miles a day, and still could not get free. In January 1738, at Doraha, he promised Peshwa Bajirao Malwa and five million rupees. Rajputs and Bundelas had fought in his ranks. One account says that the Marathas spoiled the water; the letters that we read do not. The Peshwa died on 28 April 1740 by the Narmada, of a sudden fever, aged thirty-nine. He left heavy debts.',
  ending(g) {
    if (g.over === 'victory') return ['The Nizam asks for peace again', 'Nizam Asaf Jah asked for peace. Peshwa Bajirao had beaten the best guns in India by leaving them alone.'];
    return [{ peshwa: 'Peshwa Bajirao must leave the field', men: 'Too few are left', fed: 'Bhopal has food for months' }[g.task.end] || 'The Nizam has got away', 'The guns broke through. Next time: do not ride at them; ride at what feeds them.'];
  },
};
