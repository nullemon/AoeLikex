// Emperor Rajaraja Chola, third battle: The River Behind Him, beyond the Tungabhadra, about 1003 to 1008. Story: docs/writing/rajaraja.json; the ground: docs/places/satyashraya.md.
// Two tasks, one after the other. First: King Satyashraya's spearmen open their ranks for an elephant that comes alone and strike it from the side; with men on foot beside it they cannot, and it
// tramples them. So elephants and foot soldiers go in together. Then, when his banner goes back, he gathers them again behind you: the way home is one ford, riders make for it, and every body
// that follows is larger than the last. Half of the army must come over, the emperor among them.
import river from '../lands/satyashraya.js';
import { put, raise, clear, mend, mine, say, soldiers, hero, hunt, leave, alive, station, guard, retreat } from './kit.js';
import { UNITS } from '../data.js';
import { many, far, begin, know, mapped, ping, spot, near, calm } from './pratap_land.js';
import { lead, glades } from './chola_lead.js';

const M = river.marks, mark = (n) => spot(...M[n]), at = (s, d) => spot(55 + (s + d) / 2, 55 + (s - d) / 2); // s: steps down the screen from the middle of the land, d: to the right
export const FORD = mark('Ford'), CAMP = mark('Camp'), VAN = mark('Van'), SECOND = at(-33, 3), LINE = mark('Line'), SOUTH = mark('South'), NORTH = at(-84, 0), BANK = at(31, -3), VILLAGES = ['Village1', 'Village2', 'Village3'].map(mark);
const WINGS = [at(14, -72), at(2, 72)]; // where the riders for the ford come from
const ALONE = 3, BESIDE = 6.5, REACH = 2.6, FLANK = { easy: 9, standard: 13, hard: 13 }, TRAMPLE = { easy: 6.2, standard: 5.1, hard: 6 }, ENOUGH = 0.36, IDLE = 300;
// ALONE: with fewer men on foot than this within BESIDE of it, an elephant among spears (within REACH) is alone. FLANK: what each spear then costs it in a second. TRAMPLE: what it costs each spearman when it is not alone. ENOUGH: the part of his line at which the king draws back. IDLE: when he comes himself
const DUST = 12, RIDERS = { easy: 16, standard: 10, hard: 10 }, AGAIN = { easy: 60, standard: 52, hard: 42 }, BODIES = [[12, 12], [44, 15], [74, 18], [102, 21], [128, 24]], MORE = 24; // seconds after the banner went back: [when, how many]; after the list another body every MORE seconds, each larger
const LESS = { easy: 0.75, standard: 0.78, hard: 0.925 }; // his three lines are a tenth thinner below Hard: a person who moves the army with one order loses more men than the practice player
const WING = 15, WINGMEN = { spear: 4, horse: 4, archer: 2 }; // the two wings that close in when his line gives way: how far to the side of it they stand, and who they are
const OPEN = 2.5, RANKS = UNITS.chalukyaspear, BROKEN = { ...RANKS, armor: 0, name: 'Chalukya Spearman, ranks broken', face: 'chalukyaspearbroken', desc: 'An elephant with men beside it has broken his rank. For a few moments swords and arrows reach him.', brief: 'His rank is broken. Strike now.' }; // OPEN: seconds until a broken rank has closed again
const LONG = 3.5, TUSK = 1.35; // everybody stands so many times longer than elsewhere, so that a line can be seen to open and close; an elephant of the Cholas that much longer again
const PACE = { ...UNITS.elephant, speed: UNITS.cholaguard.speed }; // the elephants of the Cholas go at the pace of the men beside them, so that one order keeps them together
const sturdy = (g) => { for (const u of g.ents) if (u.kind === 'unit' && !u.dead && u.owner === 0 && u.type === 'elephant' && u.def !== PACE) u.def = PACE; for (const u of g.ents) if (u.kind === 'unit' && !u.dead && !u.long) { u.long = 1; const k = LONG * (u.owner === 0 && u.def.cls === 'elephant' ? TUSK : u.def.hero || u.cut ? 0.6 : 1); u.maxHp = Math.round(u.maxHp * k); u.hp = Math.round(u.hp * k); } };
const HOUSES = [[-3, -2], [1, -4], [3, 1], [-2, 3], [-5, 1]];
const ranks = (g, type, o, p, n, wide, gap = 1.4) => Array.from({ length: n }, (_, k) => put(g, type, o, p.x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, p.y + Math.floor(k / wide) * gap)).flat();
// a line across the screen: along d, which is x - y
const across = (g, type, o, c, n, wide, back = 0) => Array.from({ length: n }, (_, k) => { const i = (k % wide) - (Math.min(n, wide) - 1) / 2, r = Math.floor(k / wide) + back; return put(g, type, o, c.x + i * 0.9 - r * 0.9, c.y - i * 0.9 - r * 0.9); }).flat();

export const satyashraya = {
  places: { FORD, CAMP, VAN, SECOND, LINE, SOUTH, BANK, NORTH }, // for the practice players
  names: ['Cholas', 'Chalukyas'], flags: ['chola', 'chalukya'], weather: 'hot', nobuild: true, notrain: true, most: 80,
  land: river.with({ starts: [M.Camp, M.Line], wells: 0, sights: [['cart', M.Camp[0] + 4, M.Camp[1] + 3], ['cart', M.Camp[0] + 6, M.Camp[1] + 1], ['cart', M.Camp[0] + 5, M.Camp[1] + 5], ['well', M.Village1[0] + 1, M.Village1[1] + 5], ['well', M.Village2[0] + 5, M.Village2[1]], ['haystack', M.Village3[0] - 5, M.Village3[1] + 4]], keep: (x, y) => Math.hypot(x - M.Camp[0], y - M.Camp[1]) < 12 || Math.hypot(x - M.Ford[0], y - M.Ford[1]) < 10 || Math.hypot(x - M.Van[0], y - M.Van[1]) < 12 || Math.hypot(x - M.Line[0], y - M.Line[1]) < 15 }),
  story: 'North of the river Tungabhadra began the land of King Satyashraya of the Western Chalukyas. Emperor Rajaraja Chola had crossed it. His elephants were the best in the south, and at first nobody could stop them. Now he was far from home, the carts were heavy with what the army had taken, and behind him lay the river. King Satyashraya had gathered his spearmen. They had learnt to open their ranks and let an elephant run through. Emperor Rajaraja Chola wanted to show him the strength of the Cholas once. Then the men had to come back over the water.',
  hint: 'Send elephants and foot soldiers together against the spears, then hold the ford until all are across.',
  truth: '<b>What happened beyond the Tungabhadra:</b> Chola inscriptions say that King Satyashraya fled. King Satyashraya’s side tells it differently. A stone from his land speaks of an army of 900,000 men that destroyed the country and killed people who carried no weapons. Then, it says, he drove the Cholas away and took their carts. The number is impossible. The complaint is not, for armies of that time lived on the land they crossed. Emperor Rajaraja Chola’s son Prince Rajendra Chola led one of these campaigns. King Satyashraya won back the land north of the river, and the south of it stayed with the Cholas. Both kings called themselves winners.',

  setup(g) {
    begin(g, { part: 1, said: {}, alone: 0, first: 0, need: 0, host: 0, van0: 0, n: 0, riders: 0 }); for (const p of g.players) p.popCap = 300;
    clear(g, (e) => far(e, CAMP) < 10 || far(e, VAN) < 10 || far(e, SECOND) < 11 || far(e, LINE) < 13 || far(e, FORD) < 8 || far(e, SOUTH) < 6 || VILLAGES.some((v) => far(e, v) < 7));
    glades(g); // no closed spots in the woods: see chola_lead.js
    for (const v of VILLAGES) for (const [x, y] of HOUSES) { const b = raise(g, 'house', 1, Math.floor(v.x) + x * 1.6, Math.floor(v.y) + y * 1.6); if (b) Object.assign(calm(b), { style: 2 }); } // empty: nobody lives here now, and nobody can harm the houses
    know(g, river.open); mapped(g);
    const K = put(g, 'rajaraja', 0, CAMP.x, CAMP.y + 1)[0]; K.umbrella = true;
    across(g, 'cholaguard', 0, { x: CAMP.x - 4, y: CAMP.y - 4 }, 24, 12); across(g, 'swordsman', 0, { x: CAMP.x - 1.5, y: CAMP.y - 1.5 }, 16, 8, 0); across(g, 'archer', 0, { x: CAMP.x + 1.5, y: CAMP.y + 1.5 }, 14, 7, 1);
    for (let k = 0; k < 6; k++) put(g, 'elephant', 0, CAMP.x - 2 + (k - 2.5) * 2.4, CAMP.y - 2 - (k - 2.5) * 2.4);
    g.task.first = soldiers(g, 0).length; g.task.need = Math.ceil(g.task.first / 2);
    // the spearmen who watch the road, and behind them the king with his line
    for (const u of station([...across(g, 'chalukyaspear', 1, VAN, many(g, 16 * LESS[g.difficulty]), 8), ...across(g, 'archer', 1, { x: VAN.x - 2.5, y: VAN.y - 2.5 }, many(g, 5 * LESS[g.difficulty]), 5)])) u.van = 1;
    for (const u of station([...across(g, 'chalukyaspear', 1, SECOND, many(g, 24 * LESS[g.difficulty]), 12), ...across(g, 'archer', 1, { x: SECOND.x - 2.6, y: SECOND.y - 2.6 }, many(g, 8 * LESS[g.difficulty]), 8)])) u.van = 2;
    const main = [...across(g, 'chalukyaspear', 1, LINE, many(g, 22 * LESS[g.difficulty]), 11), ...across(g, 'guardsman', 1, { x: LINE.x - 2.6, y: LINE.y - 2.6 }, many(g, 5), 5, 1), ...across(g, 'archer', 1, { x: LINE.x - 5, y: LINE.y - 5 }, many(g, 7 * LESS[g.difficulty]), 7)];
    const S = put(g, 'satyashraya', 1, LINE.x - 6, LINE.y - 6)[0]; S.umbrella = true; for (const u of station([...main, S])) u.host = 1; g.task.host = main.length; g.task.van0 = mine(g, 1).filter((u) => u.van === 1).length; sturdy(g);
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, K = hero(g, 'rajaraja', 'Emperor Rajaraja Chola'), done = (end, how) => { T.end = end; g.over = how; }, dt = g.time - (T.at ?? g.time); T.at = g.time; mend(g); sturdy(g);
    lead(g, K); // he does not fight alone: see chola_lead.js
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, us = soldiers(g, 0), foes = mine(g, 1).filter((u) => !u.fled);
    if (!K && !(T.over && T.over.names.includes('rajaraja'))) return done('king', 'defeat');
    if (g.time > 3) once('river', 'The river is behind us now. Remember the ford.', FORD); if (g.time > 16) once('long', 'These are picked men in heavy armour on both sides. A line holds long here, and arrows alone will not break it.'); if (g.time > 9) once('where', 'King Satyashraya’s spearmen stand across the road to the north, in three lines.', VAN);
    if (VILLAGES.some((v) => near(g, 0, v, 9).length)) once('empty', 'The villages here are empty. The people have fled from the war.');

    // ---- elephants and spears
    let alone = 0; const spears = foes.filter((u) => u.type === 'chalukyaspear');
    for (const E of us) if (E.def.cls === 'elephant') {
      const by = spears.filter((u) => far(u, E) < REACH); if (by.length < 2) { E.lone = 0; continue; }
      const beside = us.filter((u) => u.def.cls === 'inf' && far(u, E) < BESIDE).length;
      if (beside < ALONE) { alone++; E.lone = 1; E.lastHit = g.time; E.hp -= FLANK[lvl] * Math.min(by.length, 4) * dt; once('spears', 'Spears! Do not send the elephants in alone.', E, true); if (E.hp <= 0) g.kill(E); }
      else { E.lone = 0; for (const u of by) { if (u.broken === g.time) continue; u.broken = g.time; u.hp -= TRAMPLE[lvl] * dt; u.lastHit = g.time; if (u.hp <= 0) g.kill(u); } once('close', 'The elephants have broken their line. Foot soldiers, follow before it closes!', E); }
    }
    T.alone = alone; for (const u of spears) { const d = u.broken !== undefined && g.time < u.broken + OPEN ? BROKEN : RANKS; if (u.def !== d) u.def = d; } // closed ranks turn swords and arrows; broken ones do not

    if (T.part === 1) return this.advance(g, T, K, us, foes, once, done);
    this.home(g, T, K, us, foes, once, done);
  },

  // ---- to the king's line
  advance(g, T, K, us, foes, once, done) {
    if (us.length < T.need) return done('few', 'defeat');
    const van = foes.filter((u) => u.van === 1), second = foes.filter((u) => u.van === 2), host = foes.filter((u) => u.host), S = host.find((u) => u.type === 'satyashraya'), men = host.filter((u) => u !== S);
    for (const [body, r] of [[van, 13], [second, 14], [host, T.comes ? 99 : 15]]) { const woken = body.some((u) => g.time - (u.lastHit || -99) < 4) || body.some((u) => near(g, 0, u, r === 99 ? 99 : 9).length); if (woken) hunt(g, body.filter((u) => near(g, 0, u, r).length)); else guard(g, body, 6); }
    if (!T.comes && g.time > IDLE && van.length >= T.van0 * 0.7) { T.comes = 1; once('comes', 'King Satyashraya will not wait any longer. His whole line is coming down the road!', LINE, true); }
    if (T.comes && K) for (const u of host) if (!u.order) g.cmdMove([u], K.x, K.y, true);
    if (!T.wings && (men.length <= T.host * ENOUGH || !S)) { // his line gives way, and the two wings that waited behind the villages close in from both sides
      T.wings = g.time; say(g, 'His line gives way. But his wings are closing in from both sides: turn and meet them!', true);
      for (const k of [-1, 1]) { const p = { x: LINE.x + k * WING, y: LINE.y - k * WING + 5 }; ping(g, p); for (const u of [...ranks(g, 'chalukyaspear', 1, p, many(g, WINGMEN.spear), 5), ...ranks(g, 'horseman', 1, { x: p.x - 2, y: p.y - 2 }, many(g, WINGMEN.horse), 4, 1.9), ...ranks(g, 'archer', 1, { x: p.x - 4, y: p.y - 4 }, many(g, WINGMEN.archer), 5)]) u.wing = 1; }
      T.wing0 = foes.length ? mine(g, 1).filter((u) => u.wing).length : 0;
    }
    const wing = foes.filter((u) => u.wing); if (T.wings) hunt(g, wing, K || null, 60);
    if (T.wings && g.time > T.wings + 8 && wing.length <= T.wing0 * 0.3) { // that is enough for him, today
      T.part = 2; T.t2 = g.time; say(g, 'King Satyashraya’s banner is going back. That is enough.'); ping(g, S || LINE);
      for (const u of mine(g, 1)) { u.fled = true; u.home = g.time; u.order = null; }
    }
  },

  // ---- and back over the water
  home(g, T, K, us, foes, once, done) {
    const t = g.time - T.t2, lvl = g.difficulty;
    for (const u of mine(g, 1)) if (u.home) { if (far(u, NORTH) < 6 || g.time > u.home + 40) leave(g, u); else if (!u.order || u.order.t !== 'move') g.cmdMove([u], NORTH.x, NORTH.y, false); }
    if (t > DUST) once('dust', 'Dust behind us. King Satyashraya has gathered his men again.', LINE, true);
    // one body after another, each larger than the last
    const next = BODIES[T.n] || [BODIES[BODIES.length - 1][0] + MORE * (T.n - BODIES.length + 1), BODIES[BODIES.length - 1][1] + 3 * (T.n - BODIES.length + 1)];
    if (t > next[0]) {
      T.n++; const n = many(g, next[1]), from = us.some((u) => far(u, LINE) < 26) ? NORTH : LINE, h = Math.round(n * 0.35), s = Math.round(n * 0.4);
      for (const u of [...ranks(g, 'horseman', 1, from, h, 5, 1.9), ...ranks(g, 'chalukyaspear', 1, { x: from.x - 3, y: from.y - 3 }, s, 6), ...ranks(g, 'archer', 1, { x: from.x - 5, y: from.y - 5 }, n - h - s, 6)]) u.chase = 1;
      if (T.n > 1) { say(g, T.n === 2 ? 'Another band of his men is on the road behind us.' : 'More of them, and more each time. Do not stay!', true); ping(g, from); }
    }
    if (t > RIDERS[lvl] + T.riders * AGAIN[lvl]) { T.riders++; say(g, T.riders === 1 ? 'Riders on both sides. They are making for the ford!' : 'More riders are making for the ford!', true); for (const w of WINGS) { ping(g, w); for (const u of ranks(g, 'horseman', 1, w, many(g, T.riders === 1 ? 7 : 4), 4, 1.9)) u.cut = 1; } }
    for (const u of foes) if (u.cut && !u.order) { if (far(u, BANK) > 5 && !near(g, 0, u, 7).length) g.cmdMove([u], BANK.x + (u.id % 5) - 2, BANK.y + (u.id % 3) - 1, true); }
    hunt(g, foes.filter((u) => u.cut && near(g, 0, u, 9).length)); hunt(g, foes.filter((u) => u.chase), K || null, 14);
    if (near(g, 0, BANK, 13).length && (near(g, 1, BANK, 13).length || t > 60)) once('ford', 'Hold the ford! The carts can stay where they are.', FORD, true);
    const R = retreat(g, 'over', { to: SOUTH, r: 5.5, need: T.need, who: ['rajaraja'] }); T.safe = R.safe;
    if (R.safe >= 1) once('first', 'The first men are over. The south bank is ours.', SOUTH);
    if (R.done) return done('home', 'victory');
    if (R.safe >= T.need && !T.said.king) once('king', 'Half of the army is over. Now bring Emperor Rajaraja Chola across!', K || SOUTH, true);
    if (R.lost || R.safe + R.left < T.need) return done('river', 'defeat');
  },

  rings(g) { const T = g.task, out = soldiers(g, 0).filter((u) => u.lone).map((u) => ({ x: u.x, y: u.y, r: 1.6, bad: true })); if (T.part === 2) out.push({ ...SOUTH, r: 5.5 }, { ...BANK, r: 4, bad: near(g, 1, BANK, 8).length > 0 }); return out; },
  tasks(g) {
    const T = g.task, K = mine(g, 0, 'rajaraja')[0], us = soldiers(g, 0), home = !K && T.over && T.over.names.includes('rajaraja'), king = { text: `Protect Emperor Rajaraja Chola${K ? ` (${Math.round((K.hp / K.maxHp) * 100)}%)` : home ? ' (over the river)' : ''}`, bar: K ? K.hp / K.maxHp : home ? 1 : 0 };
    if (T.part === 1) { const foes = mine(g, 1).filter((u) => !u.fled && u.type !== 'satyashraya'), left = Math.max(0, foes.length - Math.floor(T.host * ENOUGH)); T.all = Math.max(T.all || 0, left); return [{ text: `Beat the army of King Satyashraya: ${left} more`, bar: 1 - left / (T.all || 1) }, ...(T.alone ? [{ text: `Elephants alone among the spears: ${T.alone}`, bad: true }] : []), { text: `Your men: ${us.length}, and ${T.need} must come home`, bad: us.length < T.need * 1.3 }, king]; }
    return [{ text: `Bring half of the army back over the river: ${T.safe || 0} of ${T.need}`, bar: (T.safe || 0) / T.need }, { text: `Still north of the river: ${us.length}`, bad: us.length + (T.safe || 0) < T.need * 1.25 }, ...(T.alone ? [{ text: `Elephants alone among the spears: ${T.alone}`, bad: true }] : []), king];
  },
  risks: (g) => { const K = mine(g, 0, 'rajaraja')[0], T = g.task, n = soldiers(g, 0).length + (T.safe || 0); return [...(K ? [alive('Emperor Rajaraja Chola', K)] : []), { text: `Men left: ${n}. Needed: ${T.need}`, bad: n < T.need * 1.3, more: true }]; },

  ending(g) {
    if (g.over === 'victory') return ['Over the water', 'The Cholas were across, wet and tired. The river was the border again, as it was before.'];
    if (g.task.end === 'king') return ['Emperor Rajaraja Chola is wounded', 'Emperor Rajaraja Chola was wounded north of the river, and his guards carried him to the ford. Keep him behind the spearmen, and bring him over before the last men.'];
    if (g.task.end === 'few') return ['Too few are left', 'Too few of the Cholas were left to fight on. Elephants and foot soldiers must go against the spears together.'];
    return ['The river behind them', 'More of the Cholas were lost in the river than to the spears. Next time turn back while the ford is still free.'];
  },
};
