// Maharaja Marthanda Varma, Kayamkulam: Kollam and Kayamkulam, 1742 to 1747. Texts: docs/writing/marthanda.json (they are spoken: whoever changes one must have it recorded again).
// Facts and sources: docs/campaigns.md, "Marthanda Varma"; the ground: docs/places/kayamkulam.md.
// Three steps. A few men test the lines of Kollam and come back: nobody gets in there today. Then De Lannoy drills the Nair swordsmen in the yard, one group of twelve at a time, two minutes each,
// while Kollam's men come out of the gate at the batteries and the yard. Then north, to the open field before Krishnapuram: Kayamkulam's army stands in three lines, and waits only so long.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, leave, alive, until } from './kit.js';
import { far, know, mapped, ping, calm } from './pratap_land.js';
import { begin, tiles, ramparts, quarter, homes, tough } from './shivaji_land.js';
import coast from '../lands/kayamkulam.js';

const M = coast.marks, CAMP = tiles(M.Camp), YARD = tiles(M.DrillYard), GATE = tiles([86.5, 34.6]), TEST = tiles([86.5, 31.2]), SOUTHB = tiles(M.SouthBattery), EASTB = tiles(M.EastBattery), FIELD = tiles([41, 42]), HOME = tiles([35, 59]);
const ROAD = [M.Camp, [62, 13], [43, 20], [41, 32], [41, 38.5]]; // the way north, as the practice players and the army of Kayamkulam walk it
const TESTR = 5, TESTMEN = 6, TESTSECS = { easy: 5, standard: 6, hard: 8 }, YARDR = 4.6, GROUP = 12, LEAST = 6, DRILL = 120, GROUPS = 3; // the ring before the gate, how many must stand in it and how long; the yard; men to a group, the fewest he takes, seconds with each, groups in all
const OPEN = 400, MARCH = { easy: 600, standard: 545, hard: 520 }, GAP = { easy: 55, standard: 50, hard: 40 }, BREAK = 0.34, PEACE = 25; // when Kayamkulam's army comes into the open, and when it marches itself; seconds between its lines; the part of a line that still stands when it goes back
// Kollam's men come out at the batteries and the yard. t: seconds after the walls were tested
const SALLIES = [{ t: 75, k: 6, a: 2 }, { t: 160, k: 8, a: 3 }, { t: 245, k: 10, a: 3 }, { t: 325, k: 10, a: 4 }];
const LINES = [{ y: 47, k: 20, a: 8 }, { y: 52, k: 27, a: 10 }, { y: 57, k: 22, a: 9, raja: 1 }]; // the three lines before Krishnapuram
const FORCE = { easy: 0.7, standard: 0.95, hard: 1.15 }, many = (g, n) => Math.max(1, Math.round(n * FORCE[g.difficulty]));
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const nearest = (list, u) => { let best = null, d = 1e9; for (const v of list) { const q = far(u, v); if (q < d) { d = q; best = v; } } return best; };
const TAKES = ['De Lannoy takes the first group.', 'De Lannoy takes the second group.', 'De Lannoy takes the third group.'];
const READY = ['The first group is ready. It fires as one.', 'The second group is ready.', 'The third group is ready. Now go north, to the open field before Krishnapuram.'];
const BACK = ['Their first line is going back.', 'Their second line is going back.'];
const NEED = { easy: 2, standard: 2, hard: 3 }, LATER = { easy: 45, standard: 35, hard: 0 }, SECOND = { easy: 0.8, standard: 0.8, hard: 1 }, POSTS = { easy: 1, standard: 1, hard: 0 }; // groups that must be drilled before the muskets fire by ranks; so much later Kollam's men come out; the part of the second line that stands there; whether a man goes back to his place after a fight
const GUARD = { easy: 1, standard: 1, hard: 0 }, HARD = 1.15, RANKS = { easy: 1.6, standard: 1.6, hard: 0.8 }; // with all three groups drilled one fires while two load: so much sooner is a musket ready again

export const kayamkulam = {
  places: { CAMP, YARD, TEST, GATE, SOUTHB, EASTB, FIELD, ROAD: ROAD.map(tiles), YARDR, TESTR, GROUP, GROUPS }, // for the practice players
  names: ['Travancore', 'Kayamkulam'], flags: ['travancore', 'kayamkulam'],
  nobuild: true, notrain: true, weather: 'fair', most: 90,
  land: coast.with({
    starts: [M.Camp, M.OpenField], sights: [['campfire', 80.5, 12.5], ['campbales', 84.5, 7.5], ['campspears', 67.5, 5.5], ['pots', 72.5, 6.5], ['haystack', 66.5, 11.5], ['cart', 80.5, 24.5], ['well', 76.5, 20.5], ['campfire', 39.5, 62.5], ['campspears', 44.5, 61.5], ['well', 84.5, 44.5]],
    keep: (x, y) => [M.Camp, M.DrillYard, M.OpenField, M.SouthBattery, M.EastBattery, [86.5, 32], [41, 44], [41, 58]].some(([a, b]) => Math.hypot(x - a, y - b) < 9) || (x > 71 && x < 91 && y > 28 && y < 53),
  }),
  story: 'The Dutch were quieter now, but the ruler of Kollam and Kayamkulam was not. His captain Achyuta Variyar held the walls of Kollam, and his men fought for their house as the men of Travancore fought for theirs. Maharaja Marthanda Varma knew that sword, spear and bow would not be enough. In the yard stood De Lannoy, who had come here as a soldier of the Dutch. He was teaching the Maharaja’s men to load on one word and to fire on the next. De Lannoy needed time. Then the army would go north.',
  hint: 'Let De Lannoy drill the men in groups, because drilled groups fire together.',
  truth: '<b>What happened from 1742 to 1747:</b> in May 1742 the Maharaja’s soldiers burnt temples, churches and palaces in Kayamkulam. Then the attack on Kollam failed, and Travancore reportedly lost 6,000 men. In September the ruler of Kollam made peace and promised to pay money to Maharaja Marthanda Varma. The war came back. De Lannoy drilled the Maharaja’s guard, and in 1747 he brought guns against Kollam. On 10 October the lines fell after half a year, and Achyuta Variyar died defending them. The great open battle in this game is invented: a siege ended the war. In 1753 the Dutch promised to help none of the Maharaja’s enemies. The Maharaja had made one state out of many, by force, bribes and prisons, and the old ruling families paid for it. In 1750 he dedicated his kingdom to Padmanabha, the deity of the great temple at Trivandrum.',
  setup(g) {
    begin(g, { test: 0, tested: 0, base: 0, groups: 0, drill: 0, sally: 0, came: [], open: 0, out: 0, outAt: 0, broke: 0, brokeAt: 0, first: [], yield: 0, won: 0, rush: 0, rushed: 0, told: {} }); know(g, coast.open);
    clear(g, (e) => far(e, CAMP) < 8 || far(e, YARD) < 7 || far(e, TEST) < 8 || far(e, SOUTHB) < 4 || far(e, EASTB) < 4 || (e.x > O + 31 && e.x < O + 52 && e.y > O + 36 && e.y < O + 63) || (e.x > O + 72 && e.x < O + 90 && e.y > O + 29 && e.y < O + 52));
    ramparts(g, coast, 1); for (const e of g.ents) if (e.kind === 'building') { calm(e); if (/^(wall|gate)/.test(e.type)) e.style = 9; } // the lines of Kollam: palm trunks, sand and stones. Nobody gets in today, and nobody breaks them
    homes(g, [['keralahouse', 75, 32], ['keralahouse2', 78, 32], ['keralahouse', 75, 38], ['keralahouse2', 84, 39], ['keralahouse', 86, 44], ['keralahouse2', 82, 46], ['storehouse', 77, 36], ['keralahouse', 85, 48]], 1);
    quarter(g, [[74, 16, 2, 2], [79, 20, 1, 2], [2, 65, 3, 3], [9, 70, 2, 2]]); // Quilon de Sima, and the town of Kayamkulam far behind the field: nobody fights there
    homes(g, [['keralahouse', 22, 51], ['keralahouse2', 25, 51], ['keralahouse', 22, 54], ['storehouse', 25, 54]], 1); // where the palace of Krishnapuram stands; it is never stormed
    for (const [x, y] of [[-4, -3], [1, -5], [4, -1], [-5, 2], [2, 3]]) calm(raise(g, 'camp', 0, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y));
    for (const [x, y] of [[33, 60], [37, 62], [45, 62], [49, 60]]) calm(raise(g, 'camp', 1, O + x, O + y));
    mapped(g);
    // Kollam: Achyuta Variyar and the archers behind the lines. Nobody can strike them, and they do not come out
    for (const u of [...put(g, 'achyuta', 1, GATE.x - 1, GATE.y + 4), ...put(g, 'wallarcher', 1, GATE.x - 2.5, GATE.y + 3, many(g, 9), 5)]) { u.fled = true; u.firm = 1; u.post = { x: u.x, y: u.y }; }
    // Kayamkulam: three lines before Krishnapuram
    LINES.forEach((L, n) => {
      const part = n === 1 ? SECOND[g.difficulty] : 1, k = many(g, L.k * part), wide = Math.ceil(k / 2), men = [...put(g, 'kollamnair', 1, O + 41, O + L.y, k, 1).map((u, i) => { u.x = O + 41.5 + ((i % wide) - (wide - 1) / 2) * 0.95; u.y = O + L.y + Math.floor(i / wide) * 1.05; return u; }), ...put(g, 'archer', 1, O + 41, O + L.y + 2, many(g, L.a * part), 1).map((u, i, all) => { u.x = O + 41.5 + (i - (all.length - 1) / 2) * 1.1; u.y = O + L.y + 2.3; return u; })];
      for (const u of men) { u.line = n + 1; u.firm = 1; u.post = { x: u.x, y: u.y }; u.dir = 6; } g.task.first.push(men.length);
    });
    for (const u of put(g, 'kayamraja', 1, O + 41.5, O + 60.5)) { u.fled = true; u.firm = 1; u.post = { x: u.x, y: u.y }; } // behind his lines. He is never struck: when they give way he sends for terms
    // Travancore: the camp, the yard, the batteries
    put(g, 'marthanda', 0, CAMP.x, CAMP.y); put(g, 'ramayyan', 0, CAMP.x + 2, CAMP.y); for (const u of put(g, 'delannoy', 0, YARD.x, YARD.y - YARDR + 0.6)) { u.fled = true; u.post = { x: u.x, y: u.y }; }
    put(g, 'nair', 0, CAMP.x - 5, CAMP.y + 3, GROUP * GROUPS, 9); put(g, 'nairarcher', 0, CAMP.x - 11, CAMP.y + 1, 12, 4); put(g, 'maravar', 0, CAMP.x + 5, CAMP.y + 3, 8, 4);
    for (const [p, dx] of [[SOUTHB, -1.2], [SOUTHB, 1.2], [EASTB, 0]]) for (const u of put(g, 'stockadegun', 0, p.x + dx, p.y)) { u.dir = 2; u.post = { x: u.x, y: u.y }; }
    for (const u of mine(g, 0)) if (u.def.hero) { u.maxHp = Math.round(u.maxHp * (g.difficulty === 'easy' ? 1.5 : 1.2)); u.hp = u.maxHp; }
    g.events.push({ type: 'tour', places: [TEST, YARD, CAMP], stay: true });
  },

  judge(g) {
    tough(g, HARD); mend(g);
    const T = g.task, lvl = g.difficulty, dt = g.time - (T.at ?? g.time); T.at = g.time; const K = hero(g, 'marthanda', 'Maharaja Marthanda Varma'), us = soldiers(g, 0).filter((u) => u.type !== 'stockadegun'), foes = soldiers(g, 1);
    const once = (key, text, at, bad) => { if (T.told[key]) return false; T.told[key] = 1; say(g, text, bad); if (at) ping(g, at); return true; }, end = (why, over) => { T.end = why; g.over = over; };
    if (T.won) { if (g.time > T.won + 4) end('', 'victory'); return; }
    if (!K) return end('king', 'defeat');
    for (const u of mine(g, 0, 'ramayyan')) if (u.fled) { if (!u.gone) { u.gone = g.time + 4; say(g, 'Ramayyan Dalawa is wounded and is led away.', true); } else if (g.time > u.gone) leave(g, u); }
    for (const u of us) if (u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.008); // rest heals
    for (const u of mine(g, 0, 'stockadegun')) if (u.order && u.order.t !== 'attack') u.order = null; // the guns of the batteries stay where they are
    const D = mine(g, 0, 'delannoy')[0]; if (D) { D.fled = true; D.hp = D.maxHp; if (far(D, D.post) > 1.2) { if (!D.order || D.order.t !== 'move') g.cmdMove([D], D.post.x, D.post.y, false); } else still(D); }

    if (POSTS[lvl]) for (const u of us) { // on Easy and Standard a man remembers where he was sent and goes back there when his fight is over: nobody stays under the walls of Kollam only because he ran after somebody
      if (u.def.hero) continue; const o = u.order;
      if (o && (o.t === 'move' || o.t === 'amove') && !o.auto && o.x !== undefined) u.place = [o.x, o.y];
      else if (u.place && (!o || o.t === 'wait' || (o.auto && far(u, GATE) < 9)) && Math.hypot(u.x - u.place[0], u.y - u.place[1]) > 5 && (far(u, GATE) < 9 || !foes.some((v) => !v.fled && far(v, u) < 7))) { g.cmdMove([u], u.place[0], u.place[1], false); once('place', 'The men go back to their place when a fight is over.'); }
    }
    // ---- the lines of Kollam: they shoot at whoever comes near, and nobody reaches them
    for (const u of mine(g, 1)) if (u.type === 'wallarcher' || u.type === 'achyuta' || u.type === 'kayamraja') { u.fled = true; const t = u.type === 'wallarcher' && nearest(us.filter((v) => far(v, u) < 8.4), u); if (t) { if (!u.order || u.order.id !== t.id) g.cmdAttack([u], t); } else if (far(u, u.post) > 1) { if (!u.order || u.order.t !== 'move') g.cmdMove([u], u.post.x, u.post.y, false); } else still(u); }
    if (g.time > 14) once('guns', 'Three guns of Travancore stand in the two batteries before the Sima gate. Kollam’s men will come out at them. Archers and Maravars beside the guns keep them firing.', SOUTHB) && ping(g, EASTB);
    if (g.time > 3) once('go', 'Send a few men to the Sima gate of Kollam and see how the walls answer. A few, not all.', TEST);
    const before = us.filter((u) => far(u, TEST) < TESTR).length; T.before = before;
    if (us.some((u) => far(u, TEST) < 9.5)) once('walls', 'The walls of Kollam are strong. Achyuta Variyar is on them.', GATE, true);
    if (!T.tested) {
      if (before >= TESTMEN) T.test += dt;
      if (T.test >= TESTSECS[lvl]) { T.tested = g.time; say(g, 'Nobody gets in today. The men are called back before more are hurt.', true); ping(g, CAMP); }
    } else {
      if (g.time > T.tested + 7) once('lannoy', 'De Lannoy asks for two minutes with every group.', YARD);
      if (g.time > T.tested + 13) once('how', NEED[lvl] < GROUPS ? 'Put twelve Nair swordsmen in the drill yard and leave them there. Two groups must be drilled, and a third is better. The archers and the Maravars keep Kollam’s men away from the yard and the batteries.' : 'Put twelve Nair swordsmen in the drill yard and leave them there. All the swordsmen are needed for the drill. The archers and the Maravars keep Kollam’s men away from the yard and the batteries.', YARD);
      if (us.some((u) => u.order && u.order.t === 'attack' && !u.order.auto && (g.byId.get(u.order.id) || {}).kind === 'building')) once('nogate', 'The gate and the walls of Kollam cannot be broken today. Bring the men away from them.', GATE, true);
      const under = us.filter((u) => far(u, TEST) < TESTR + 3);
      if (g.time > T.tested + 16 && g.time < T.tested + 60 && under.length >= 3) once('stay', 'Your men are still under the walls, and the arrows do not stop. Bring them away.', TEST, true);
      if (g.time > T.tested + 24 && g.time < T.tested + 60 && under.length >= 10 && !T.rush) { T.rush = 1; const men = [...put(g, 'kollamnair', 1, GATE.x, GATE.y - 1.5, many(g, 18), 6), ...put(g, 'archer', 1, GATE.x, GATE.y - 0.5, many(g, 5), 5)]; for (const u of men) u.sally = 9; T.rushed = men.length; say(g, 'The Sima gate opens, and Kollam’s men fall on those who stayed under the wall!', true); ping(g, GATE); } // who stays is not only shot at
    }
    if (!T.base && (T.tested || g.time > 70)) T.base = g.time;

    // ---- the drill: one group at a time, two minutes, and nobody near who wants to stop it
    if (T.tested && T.groups < GROUPS) {
      const raw = mine(g, 0, 'nair').filter((u) => !u.fled), k = T.groups + 1; let group = raw.filter((u) => u.drill === k);
      for (const u of group) if (far(u, YARD) > YARDR + 9) u.drill = 0; group = group.filter((u) => u.drill === k);
      if (group.length < GROUP) { const more = raw.filter((u) => !u.drill && far(u, YARD) < YARDR).slice(0, GROUP - group.length); if (group.length || more.length >= Math.min(LEAST, raw.length)) { for (const u of more) u.drill = k; if (!group.length && more.length) { T.drill = 0; say(g, TAKES[k - 1]); ping(g, YARD); } group = raw.filter((u) => u.drill === k); } }
      if (group.length) {
        const here = group.filter((u) => far(u, YARD) < YARDR + 0.8), foe = foes.some((u) => far(u, YARD) < 8);
        if (foe) { if (!T.stopped) { T.stopped = 1; say(g, 'Kollam’s men are at the yard. The drill has stopped.', true); ping(g, YARD); } }
        else { T.stopped = 0; if (here.length === group.length) { T.drill += dt; for (const u of here) still(u); } else if (T.drill > 3) once('gone' + k, 'Men of the group have left the yard. De Lannoy waits for them.', YARD, true); }
        if (T.drill > 25) once('load' + k, 'The men load and wait for the word.', YARD);
        if (T.drill >= DRILL) {
          for (const u of group) { const [m] = put(g, 'guardmusket', 0, u.x, u.y); if (m) { m.squad = k; m.hp = Math.max(1, Math.round(m.maxHp * u.hp / u.maxHp)); } leave(g, u); }
          T.groups = k; T.drill = 0; ping(g, YARD); say(g, READY[k - 1]); if (k === NEED[lvl] && k < GROUPS) { ping(g, FIELD); say(g, 'Two groups are drilled. Now one fires while the other loads. The army can go north, to the open field before Krishnapuram. A third group makes the line stronger.'); } if (k === GROUPS) { ping(g, FIELD); say(g, 'All three groups are drilled. Now one fires while two load.'); }
        }
      } else T.stopped = 0;
    }
    // a drilled group fires together: whoever has loaded waits a moment for the others
    for (let k = 1; k <= T.groups; k++) { const sq = mine(g, 0, 'guardmusket').filter((u) => u.squad === k), late = sq.filter((u) => u.cooldown > 0.05 && u.cooldown < 1.3); if (late.length) { const w = Math.max(...late.map((u) => u.cooldown)); for (const u of sq) if (u.cooldown < w && u.cooldown < 1.3) u.cooldown = w; } }

    if (T.groups >= NEED[lvl]) for (const u of mine(g, 0, 'guardmusket')) if (u.cooldown > 0.3) u.cooldown = Math.max(0.3, u.cooldown - dt * RANKS[lvl]); // fire by ranks

    // ---- Kollam's men come out of the gate
    const s = SALLIES[T.sally];
    if (s && T.base && !T.out && g.time > T.base + s.t + LATER[lvl]) {
      T.sally++; const men = [...put(g, 'kollamnair', 1, GATE.x, GATE.y - 1.5, many(g, s.k), 5), ...put(g, 'archer', 1, GATE.x, GATE.y - 0.5, many(g, s.a), 5)]; for (const u of men) u.sally = T.sally; T.came.push(men.length);
      say(g, T.sally === 1 ? 'Kollam’s men are coming out of the Sima gate, at the batteries!' : T.sally === SALLIES.length ? 'Kollam’s men are coming out once more, more than before.' : 'Kollam’s men are coming out of the gate again.', true); ping(g, GATE);
    }
    const guns = mine(g, 0, 'stockadegun');
    for (let k = 1; k <= 9; k++) { if (k > T.sally && k < 9) continue; const body = foes.filter((u) => u.sally === k); if (body.length && body.length <= (k === 9 ? T.rushed : T.came[k - 1]) * 0.4) { for (const u of body) { u.fled = true; u.home = g.time; u.order = null; } say(g, 'Kollam’s men go back behind their lines.'); } }
    for (const u of mine(g, 1)) if (u.home) { const to = u.sally ? GATE : HOME; if (far(u, to) < 3.5 || g.time > u.home + 50) leave(g, u); else if (!u.order || u.order.t !== 'move') g.cmdMove([u], to.x, to.y, false); }
    for (const u of foes) if (u.sally) {
      if (u.order && u.order.t === 'attack' && !u.order.auto) continue; const t = nearest(us.filter((v) => far(v, u) < 9), u) || nearest(guns.filter((v) => far(v, u) < 12), u);
      if (t) g.cmdAttack([u], t); else if (!u.order) { const to = guns.length && far(u, YARD) > 26 ? nearest(guns, u) : us.some((v) => far(v, YARD) < 12) ? YARD : CAMP; g.cmdMove([u], to.x + (u.id % 3) - 1, to.y + (u.id % 2), true); }
    }

    // ---- the open field before Krishnapuram: three lines, one after another
    const lines = [1, 2, 3].map((n) => foes.filter((u) => u.line === n)), north = us.filter((u) => far(u, FIELD) < 30);
    if (!T.open && (g.time > OPEN || north.length)) { T.open = g.time; say(g, 'Kayamkulam’s army is coming into the open.', north.length > 0); ping(g, FIELD); if (!north.length) say(g, 'Kayamkulam’s army stands in three lines before Krishnapuram. It will soon march.'); }
    const struck = (n) => lines[n - 1].some((u) => u.lastHit && g.time - u.lastHit < 3), touch = (n) => struck(n) || lines[n - 1].some((u) => us.some((v) => far(v, u) < 9.5));
    if (T.out < 3 && ((T.out === 0 && (touch(1) || g.time > MARCH[lvl])) || (T.out > 0 && (g.time > T.outAt + GAP[lvl] || (T.broke >= T.out && g.time > T.brokeAt + 14) || struck(T.out + 1))))) {
      T.out++; T.outAt = g.time; T.open ||= g.time; if (T.out === 1) { say(g, north.length ? 'Their first line is coming on.' : 'Kayamkulam’s army is marching on the camp!', true); ping(g, lines[0][0] || FIELD); } else say(g, T.out === 2 ? 'Their second line is coming on.' : 'Their last line is coming on. The Raja of Kayamkulam watches from behind it.', true);
    }
    for (let n = 1; n <= 3; n++) {
      const L = lines[n - 1];
      if (n > T.out) { for (const u of L) { if (far(u, u.post) > 1.5) { if (!u.order || u.order.t !== 'move') g.cmdMove([u], u.post.x, u.post.y, false); } else still(u); } continue; }
      if (T.broke < n && n <= T.out && L.length <= T.first[n - 1] * BREAK) { // a line that has lost two men of three goes back
        T.broke = Math.max(T.broke, n); T.brokeAt = g.time; for (const u of L) { u.fled = true; u.home = g.time; u.order = null; }
        if (n < 3) { say(g, BACK[n - 1]); ping(g, FIELD); } continue;
      }
      for (const u of L) { if (u.order && u.order.t === 'attack' && !u.order.auto && g.byId.get(u.order.id) && !g.byId.get(u.order.id).dead) continue; const t = nearest(us, u); if (!t) continue; if (far(t, u) < 11) g.cmdAttack([u], t); else if (!u.order || u.order.t !== 'amove' || Math.hypot(u.order.x - t.x, u.order.y - t.y) > 6) g.cmdMove([u], t.x, t.y, true); }
    }
    if (!T.yield && T.out === 3 && !lines.some((L) => L.length)) { T.yield = g.time; for (const u of foes) if (u.line) { u.fled = true; u.home = g.time; u.order = null; } say(g, 'Their line is giving way. Offer them peace.'); ping(g, HOME); }
    if (T.yield && g.time > T.yield + PEACE) { T.won = g.time; say(g, 'A man comes from the Raja of Kayamkulam. He asks for terms.'); return; }

    if (GUARD[lvl] && K && !K.fled) { // on Easy and Standard his guard does not leave the Maharaja in the front rank: under half his strength, with enemies about him, he is drawn back to the men behind
      if (!T.drawn && K.hp < K.maxHp * 0.5 && foes.some((u) => !u.fled && far(u, K) < 7)) { T.drawn = g.time; say(g, 'The guard draws the Maharaja back behind the line.', true); }
      if (T.drawn && g.time < T.drawn + 14) { const back = us.filter((u) => u !== K && !foes.some((v) => !v.fled && far(v, u) < 5)).sort((a, b) => far(a, K) - far(b, K))[0], to = back || ROAD.map(tiles)[ROAD.length - 2]; if (far(K, to) > 2 && (!K.order || K.order.t !== 'move' || Math.hypot(K.order.x - to.x, K.order.y - to.y) > 4)) g.cmdMove([K], to.x, to.y, false); }
      if (T.drawn && g.time > T.drawn + 60) T.drawn = 0;
    }
    if (us.length < 10) return end('few', 'defeat');
  },

  acts(g) { const T = g.task; return T.yield && !T.won ? [{ key: 'peace', label: 'Offer peace' }] : []; },
  act(g, key) { const T = g.task; if (key === 'peace' && T.yield && !T.won) { T.won = g.time; say(g, 'Peace is offered, and the Raja of Kayamkulam takes it.'); } },

  rings(g) {
    const T = g.task, out = [];
    if (!T.tested) out.push({ ...TEST, r: TESTR, bad: T.before > 0 });
    else if (T.groups < GROUPS && mine(g, 0, 'nair').length) out.push({ ...YARD, r: YARDR, bad: !!T.stopped });
    if (T.open && !T.yield) out.push({ ...FIELD, r: 7 });
    if (!T.out && T.sally < SALLIES.length && (g.time < 60 || T.tested)) out.push({ ...SOUTHB, r: 3 }, { ...EASTB, r: 3 });
    return out;
  },
  tasks(g) {
    const T = g.task, K = mine(g, 0, 'marthanda')[0], lvl = g.difficulty, out = [];
    out.push(T.tested ? 'The walls of Kollam are tested: nobody gets in today' : { text: `Test the walls of Kollam: ${Math.min(T.before || 0, TESTMEN)} of ${TESTMEN} men before the Sima gate`, bar: T.test / TESTSECS[lvl] });
    if (T.tested || T.groups) out.push({ text: `Drill the men with De Lannoy: ${T.groups} of ${GROUPS} groups ready${NEED[lvl] < GROUPS ? ' (two are enough)' : ''}${T.drill > 0 ? `, this one in ${clock(Math.max(0, DRILL - T.drill))}` : ''}`, bar: (T.groups + T.drill / DRILL) / GROUPS, bad: !!T.stopped });
    else out.push('Drill the men with De Lannoy');
    out.push(T.yield ? 'Kayamkulam’s line has given way: offer peace' : T.out ? { text: `Win the open battle and make Kayamkulam give up: ${T.broke} of 3 lines broken`, bar: T.broke / 3 } : `Win the open battle: Kayamkulam marches on the camp in ${clock(Math.max(0, MARCH[lvl] - g.time))}`);
    out.push({ text: `Maharaja Marthanda Varma${health(K)}`, bar: K ? K.hp / K.maxHp : 0 });
    return out;
  },
  risks: (g) => { const T = g.task; return [alive('Maharaja Marthanda Varma', mine(g, 0, 'marthanda')[0]), !T.out && until('Kayamkulam marches', MARCH[g.difficulty] - g.time)]; },

  ending(g) {
    if (g.over === 'victory') return ['Kayamkulam yields', 'Kayamkulam had yielded. Now the Maharaja ruled its people too, and he owed them the same care as his own.'];
    return [{ king: 'Maharaja Marthanda Varma is wounded and carried away', few: 'Too few are left' }[g.task.end] || 'The day is lost', g.task.groups >= NEED[g.difficulty] ? 'The drill was not at fault. The men were scattered when they met the lines, and too few stood together when the last line came on.' : 'Courage alone was not enough. Give De Lannoy more time with the men before they go north.']; // all three groups drilled: the given text would blame the drill wrongly
  },
};
