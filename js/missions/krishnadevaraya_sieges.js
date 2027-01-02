// The campaign of Emperor Krishnadevaraya, second part: the sieges. Stories: docs/writing/krishnadevaraya.json. Facts and sources: docs/campaigns.md, "Krishnadevaraya"; the ground: docs/places/<chapter>.md.
import { UNITS } from '../data.js';
import hill from '../lands/udayagiri.js';
import { O, put, raise, clear, mend, mine, say, soldiers, hero, guard, station, leave, fort, alive, atLeast, clock } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, calm, cheer } from './pratap_land.js';

const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' ? 2.8 : 1.4) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const made = new Map(), called = (u, name, desc, more) => { const k = u.type + name + (more ? JSON.stringify(more) : ''); if (!made.has(k)) made.set(k, { ...UNITS[u.type], name, desc, brief: desc.split('. ')[0].replace(/\.?$/, '.'), ...more }); if (u.def !== made.get(k)) u.def = made.get(k); }; // the same figure under its own name
const walk = (g, u, p, slack = 2.5) => { if (far(u, p) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3)) g.cmdMove([u], p.x, p.y, false); };
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length }), men = (g, o = 0) => soldiers(g, o).filter((u) => !u.def.unarmed), by = (g, o, p, r) => men(g, o).filter((u) => far(u, p) < r);

// ================================================================ 2. The Road Up the Rock, 1513 to 1514
// A mountain, a fort on top, and no road. Stonecutters break one rock after another; those above roll stones on whoever works, and only a wall of shields keeps them off. Meanwhile grain goes into the
// fort on the northern slope, by two paths. The hungrier the fort, the fewer stand at the gate in the end; and if nobody stops the grain, the siege can never end.
const U = hill.marks, U_ = (n) => spot(...U[n]), WAY = ['Start', 'B1', 'B2', 'B3', 'B4', 'B5', 'Gate'].map(U_), along = (a, b, t) => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
export const RESTS = (k) => (k ? FACES[k - 1].foot : START); // where the wounded rest on the road below
export const FACES = [[0, 0.8], [1, 0.5], [2, 0.5], [3, 0.5], [4, 0.5], [5, 0.35]].map(([k, t]) => { const a = WAY[k], b = WAY[k + 1], at = along(a, b, t), l = far(a, b), n = { x: (b.x - a.x) / l, y: (b.y - a.y) / l }; return { ...at, n, foot: { x: at.x - n.x * 2.6, y: at.y - n.y * 2.6 } }; }); // where a rock bars the way, and where one stands to break it
export const CAMP = U_('Camp'), GATE = U_('Gate'), DOOR = U_('Postern'), START = U_('Start');
export const PATHS = [{ name: 'gully path', line: hill.road('gully path').map(([x, y]) => spot(x, y)), watch: U_('Gully') }, { name: 'ridge path', line: hill.road('ridge path').map(([x, y]) => spot(x, y)).concat([DOOR]), watch: U_('Ridge') }];
const TOP = { x0: 23, y0: 15, x1: 39, y1: 31 }, REACH = 3.3, CUTTERS = 12;
const WORK = { easy: 520, standard: 700, hard: 700 }, ROLL = { easy: 19, standard: 12, hard: 11 }, SACK = { easy: 7, standard: 5.5, hard: 5.5 }, EATEN = { easy: 0.17, standard: 0.125, hard: 0.12 }, EVERY = { easy: 48, standard: 40, hard: 38 }, GUARDS = { easy: 2, standard: 4, hard: 4 }, FEW = { easy: 2, standard: 3, hard: 3 }, HELD = { easy: 0.25, standard: 0.4, hard: 0.42 }, ADDED = { easy: 0.45, standard: 0.5, hard: 0.75 }, FRESH = { easy: 24, standard: 42, hard: 24 };
// WORK: seconds of one man for one rock. ROLL: seconds between two falls of stones. SACK: what a carrier brings, in hundredths of the store. EATEN: a second. EVERY: seconds between two groups of carriers. GUARDS: with the first of them. FEW: stonecutters hit by one fall when nobody shields them. HELD: men at the gate for each hundredth of food. ADDED: guards more with every group. FRESH: spearmen, and as many swordsmen, who come up the finished road

export const udayagiri = {
  names: ['Vijayanagara', 'Odisha'], flags: ['vijayanagara', 'ganga'], weather: 'fair', nobuild: true, notrain: true, folk: false,
  walkin: true,
  village: { hall: 'camp', guard: 0.7, keep: ['stonecutter'], most: 95, comes: 'Work on the road begins', near: 'The stonecutters have looked at the rock. It will not be long.', here: 'The stonecutters are ready to begin.', raises: { camp: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['horseman'] } },
  land: hill.with({
    starts: [U.Camp, U.Fort], wells: 0, soil: [1.12, 0.95, 0.78],
    keep: (x, y) => Math.hypot(x + O - CAMP.x, y + O - CAMP.y) < 12 || (x > 15 && x < 45 && y > 8 && y < 40),
    sights: [['well', 90, 78], ['haystack', 94.5, 79.5], ['cart', 86, 92], ['well', 36, 18]],
  }),
  story: 'The fort of Udayagiri stands on a mountain near the eastern coast. It belonged to the king of Odisha, and ten thousand men held it. Only one path led up, so narrow that people had to walk it one behind the other. No ladder helped here, and no brave charge. But Emperor Krishnadevaraya was before the mountain. He had time, and he had stonecutters. If there was no road to the gate, he would build one. The men above could see every stone that he moved.',
  hint: 'Gather, build and train soldiers first. Protect the stonecutters, build the road upward piece by piece, and keep food from reaching the fort.',

  setup(g) {
    begin(g, { face: 0, done: 0, food: 58, next: 72, group: 0, roll: g.time + 60, fall: null, said: {}, out: 0, first: 0, in: 0 }); for (const p of g.players) { p.age = 4; p.popCap = 300; }
    for (const [x, y] of [[-8, 6], [-4, 9], [2, 10], [8, 6], [10, 0], [9, -6]]) calm(raise(g, 'camp', 0, Math.floor(CAMP.x) + x, Math.floor(CAMP.y) + y));
    for (const [x, y] of [[92, 74], [96, 76], [91, 80], [95, 82], [99, 79]]) calm(raise(g, 'house', 0, O + x, O + y));
    fort(g, { x0: O + TOP.x0, y0: O + TOP.y0, x1: O + TOP.x1, y1: O + TOP.y1, gates: [['s', 4], ['e', 3]] });
    for (const [k, x, y] of [['tower', 25, 27], ['tower', 32, 27], ['tower', 36, 17], ['barracks', 33, 22], ['storehouse', 29, 18], ['house', 25, 18], ['house', 26, 23], ['house', 33, 17]]) raise(g, k, 1, O + x, O + y);
    for (const b of g.active) if (b.kind === 'building') calm(b); know(g, hill.open); mapped(g);
    clear(g, (e) => far(e, CAMP) < 11 || far(e, START) < 5 || WAY.some((a, k) => k && [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1].some((t) => far(e, along(WAY[k - 1], a, t)) < 3.4)) || PATHS.some((p) => p.line.some((a, k) => k && [0, 0.2, 0.4, 0.6, 0.8, 1].some((t) => far(e, along(p.line[k - 1], a, t)) < 3))));
    FACES.forEach((f, k) => { for (let j = -6; j <= 6; j++) for (let i = -6; i <= 6; i++) { const x = Math.floor(f.x) + i, y = Math.floor(f.y) + j, dx = x + 0.5 - f.x, dy = y + 0.5 - f.y; if (Math.abs(dx * f.n.x + dy * f.n.y) < 1.15 && Math.abs(dx * f.n.y - dy * f.n.x) < 5 && g.map.passable(x, y)) g.addNode('stone', x, y).face = k + 1; } });
    const K = put(g, 'krishnadevaraya', 0, CAMP.x + 1, CAMP.y - 1)[0]; K.umbrella = true;
    ranks(g, 'stonecutter', 0, CAMP.x - 5, CAMP.y - 5, CUTTERS, 6); ranks(g, 'spearman', 0, CAMP.x - 9, CAMP.y, 16, 8); ranks(g, 'swordsman', 0, CAMP.x + 3, CAMP.y - 8, 14, 7); ranks(g, 'archer', 0, CAMP.x - 8, CAMP.y + 4, 14, 7); ranks(g, 'horseman', 0, CAMP.x + 3, CAMP.y + 3, 10, 5); ranks(g, 'elephant', 0, CAMP.x + 5, CAMP.y - 3, 2, 2);
    station(ranks(g, 'archer', 1, DOOR.x - 1, DOOR.y, many(g, 5), 5)); g.task.first = CUTTERS; this.dress(g);
  },
  dress(g) { for (const u of mine(g, 1)) if (u.sack) called(u, 'Carrier with a sack of rice', 'He is carrying rice up to the fort, for people who are hungry. He carries no weapon. Stand in his way, and he turns back.', { speed: 1.5 }); },

  // The rock the men are working on: all its pieces go at once, when the work is done
  judge(g) {
    const T = g.task, lvl = g.difficulty, K = hero(g, 'krishnadevaraya', 'Emperor Krishnadevaraya'), done = (end, over) => { T.end = end; g.over = over; }; mend(g); this.dress(g);
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, us = men(g), cut = mine(g, 0, 'stonecutter').filter((u) => !u.fled), all = mine(g, 1), F = FACES[T.face];
    if (!K) return done('king', 'defeat'); if (us.length < 9) return done('spent', 'defeat'); if (cut.length < CUTTERS / 2 && F) return done('cutters', 'defeat'); if (T.food >= 100) return done('grain', 'defeat');
    if (g.time > 6) once('path', 'One path, one man wide. We shall not go that way.', START); if (g.time > 24) once('begin', 'The first rock bars the way. Send the stonecutters there, and at least 6 spearmen or swordsmen close beside them: their shields keep the stones off.', FACES[0].foot);
    for (const u of [...us, ...cut]) if (u.hp < u.maxHp && !u.path && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * (far(u, CAMP) < 13 ? 0.02 : !F || far(u, F) > 9 ? 0.013 : 0.003)); // rest heals: best in the camp, well on the road below, hardly under the stones
    for (const u of mine(g, 0, 'stonecutter')) if (u.fled) { u.gone ??= g.time; walk(g, u, CAMP, 4); if (g.time > u.gone + 30 || far(u, CAMP) < 5) leave(g, u); } // hurt, and led away

    // ---- the work
    if (F) {
      const on = cut.filter((u) => far(u, F) < 7), rocks = g.ents.filter((e) => e.kind === 'node' && e.face === T.face + 1 && !e.dead); let hands = 0;
      for (const u of on) {
        if (u.carry) u.carry = null; const o = u.order; if (o && o.t === 'move') continue;
        const r = rocks.slice().sort((a, b) => far(a, u) + (a.id * u.id % 5) * 0.3 - far(b, u) - (b.id * u.id % 5) * 0.3)[0]; if (!r) { if (far(u, F) < 4.6 && !u.path) hands++; continue; } /* the villagers have carried off its stones: what is left is smoothed */ r.amount = 350;
        if (!o || o.t !== 'gather' || !rocks.some((e) => e.id === o.id)) { u.order = { t: 'gather', id: r.id, res: 'stone', x: r.x, y: r.y }; u.path = null; } if (far(u, F) < 4.6 && !u.path) hands++;
      }
      T.hands = hands; const big = T.face >= 4 ? us.filter((u) => u.type === 'elephant' && far(u, F) < 6).length : 0; T.work = (T.work || 0) + hands + big * 3 + (K && far(K, F) < 7 ? hands * 0.2 : 0);
      if (T.work >= WORK[lvl]) {
        for (const r of rocks) { r.amount = 0; g.exhaust(r); } g.events.push({ type: 'collapse', x: F.x, y: F.y, owner: 0, size: 3 }); for (const u of on) { u.order = null; u.path = null; } T.work = 0; T.face++; T.fall = null; T.roll = Math.max(T.roll, g.time + 12);
        if (T.face === 1) once('split', 'The first rock is split. Clear the stones away!', FACES[1].foot); else if (T.face === 4) once('wide', 'The road is wide enough for an elephant now.', FACES[4].foot); else if (T.face === 5) once('bend', 'The last bend. The gate is in front of us.', FACES[5].foot); else if (T.face < 6) say(g, `Rock ${T.face} is gone. On to the next one!`); else say(g, 'The road is open, all the way to the gate!'); if (FACES[T.face]) ping(g, FACES[T.face].foot);
      }
    }
    // ---- stones from above
    const slope = [...us, ...cut].filter((u) => far(u, CAMP) > 24 && WAY.some((a, k) => k && [0, 0.25, 0.5, 0.75, 1].some((t) => far(u, along(WAY[k - 1], a, t)) < 4.5)) && far(u, START) > 9);
    if (T.fall && g.time >= T.fall.t) {
      const P = T.fall, hit = slope.filter((u) => far(u, P) < REACH), shields = hit.filter((u) => u.def.cls === 'inf'), wall = shields.length >= 6; T.fall = null; let hurt = 0, took = 0; hit.sort((a, b) => far(a, P) - far(b, P));
      for (const u of hit) { const own = u.type === 'stonecutter', n = wall ? (own ? 0 : u.def.cls === 'inf' ? 9 : 16) : own ? 34 : 30; if (!n || (own && hurt >= FEW[lvl]) || (wall && ++took > 5)) continue; // behind a wall of shields only the first few feel it
        g.damage({ atk: n + (u.def.armor || 0), cls: 'gun' }, 1, null, u); if (own) hurt++; }
      g.events.push({ type: 'collapse', x: P.x, y: P.y, owner: 1, size: 2 }); if (hurt) say(g, `${hurt === 1 ? 'A stonecutter is' : hurt + ' stonecutters are'} hit. ${shields.length ? `Only ${shields.length} spearmen and swordsmen` : 'No spearmen or swordsmen'} stood close to them, and 6 are needed.`, true); else if (wall && cut.some((u) => far(u, P) < REACH)) once('wall', 'The shields hold. The stonecutters go on.');
    }
    if (F && T.food > 0 && g.time > T.roll && slope.length) {
      const on = slope.filter((u) => u.type === 'stonecutter' && far(u, F) < 6), who = on.length ? mid(on) : slope[Math.floor(g.rnd() * slope.length)]; T.fall = { x: who.x, y: who.y, t: g.time + 4 }; T.roll = g.time + ROLL[lvl] * (T.food < 20 ? 1.5 : 1) * (1 - T.face * 0.04); once('stones', 'Stones from above! They fall on the red ring. At least 6 spearmen or swordsmen must stand in it with the stonecutters.', who, true); ping(g, who);
    }

    // ---- grain on the northern slope
    T.food = Math.max(0, T.food - EATEN[lvl]); if (!T.food) once('empty', 'No smoke from their kitchens today. They are running out of food.', GATE); if (T.food > 78) once('full', 'The fort is filling up with grain. Stop the carriers!', DOOR, true);
    if (F && g.time > 12 && once('paths', 'Their grain comes up the northern slope by two paths, the gully and the ridge. On each a ring marks where the men can wait for the carriers.', PATHS[0].watch)) { ping(g, PATHS[1].watch); for (const q of PATHS) ping(g, q.line[0]); }
    if (F && g.time > T.next) {
      T.next = g.time + EVERY[lvl]; T.group++; const both = T.group % 4 === 0, first = (T.group + (g.seed % 2) + (T.group > 4 ? Math.floor(g.rnd() * 2) : 0)) % 2;
      for (const w of both ? [0, 1] : [first]) {
        const L = PATHS[w].line, a = L[0], n = Math.round(GUARDS[lvl] + (T.group - 1) * ADDED[lvl]); T.gang = (T.gang || 0) + 1; const kinds = ['spearman', 'swordsman', 'archer'], list = [];
        for (const u of ranks(g, 'carter', 1, a.x, a.y, both ? 2 : 3, 3)) { u.sack = 1; list.push(u); } for (let k = 0; k < n; k++) list.push(...put(g, kinds[k % 3], 1, a.x + (k % 4) - 1.5, a.y + 1 + Math.floor(k / 4)));
        for (const u of list) { u.gang = T.gang; u.way = w; u.leg = 1; }
      }
      if (!once('sacks', `Carriers with sacks on the ${PATHS[first].name}. Stop them at the ring there.`, PATHS[first].watch, true)) say(g, both ? 'Carriers on both paths!' : `Carriers on the ${PATHS[first].name}, with ${Math.round(GUARDS[lvl] + (T.group - 1) * ADDED[lvl])} guards.`, true); if (both) for (const p of PATHS) ping(g, p.watch); else ping(g, PATHS[first].watch);
    }
    for (const u of all) {
      if (!u.gang) continue; const L = PATHS[u.way].line;
      if (u.home) { walk(g, u, L[0], 3); if (far(u, L[0]) < 5 || g.time > u.home + 50) leave(g, u); continue; }
      const pals = all.filter((o) => o.gang === u.gang && !o.home), load = pals.filter((o) => o.sack), foe = by(g, 0, u, 7)[0];
      if (!u.sack && (foe || !load.length)) { if (foe && !u.order) g.cmdAttack([u], foe); else if (!foe && !load.length) { u.home = g.time; u.fled = true; } if (foe) continue; if (u.home) continue; }
      if (u.sack) { const close = by(g, 0, u, 3).length, help = pals.some((o) => !o.sack && far(o, u) < 6); if (close >= 2 && !help) { u.home = g.time; u.fled = true; u.order = null; T.kept = (T.kept || 0) + 1; once('kept', 'The carriers put down their sacks and go home. Nobody touches them.', u); continue; } if (by(g, 0, u, 6).length && help) { u.order = null; u.path = null; continue; } }
      const q = L[Math.min(u.leg, L.length - 1)]; if (far(u, q) < 3) { if (u.leg >= L.length - 1) { if (u.sack) { T.food = Math.min(100, T.food + SACK[lvl]); T.in++; once('in', 'Grain has reached the fort. They will hold out longer.', DOOR, true); } leave(g, u); continue; } u.leg++; } if (u.sack || !u.order || u.order.t === 'move') walk(g, u, L[Math.min(u.leg, L.length - 1)], 2);
    }
    guard(g, all.filter((u) => u.post && !u.gate), 6);

    // ---- the gate
    if (!F && !T.fresh) { T.fresh = 1; for (const [k, n, y] of [['spearman', FRESH[lvl], 0], ['swordsman', FRESH[lvl], 4], ['archer', FRESH[lvl] >> 1, 8]]) for (const u of ranks(g, k, 0, START.x, START.y + y, n, 6)) walk(g, u, FACES[5].foot); say(g, 'Fresh men are coming up the new road. Wait for them, and then go to the gate together!'); ping(g, START); }
    if (!F && !T.out && by(g, 0, GATE, 9).length >= Math.min(18, Math.ceil(us.length * 0.5))) {
      T.out = g.time; for (const u of all) if (u.gang && !u.home) { u.home = g.time; u.fled = true; } const n = Math.round(T.food * HELD[lvl]);
      const list = ranks(g, 'guardsman', 1, GATE.x + 1, GATE.y - 2, 4 + Math.ceil(n / 3), 6).concat(ranks(g, 'archer', 1, GATE.x + 2, GATE.y - 3, 2 + Math.floor(n / 3), 6)); for (const u of list) u.gate = 1; T.host = list.length; T.line = g.time; say(g, T.food < 5 ? `The gate opens. They have nothing left to eat, and still ${list.length} men come out to fight!` : `The gate opens, and ${list.length} men come out to fight!`, true); ping(g, GATE);
    }
    if (T.out) {
      let host = mine(g, 1).filter((u) => u.gate && !u.fled); const few = host.length <= T.host * 0.3;
      if (!T.uncle && (few || g.time > T.line + 45)) { // the commander himself, with the last who can stand
        T.uncle = g.time; const n = Math.round(T.food * HELD[lvl]), R = put(g, 'rautaraya', 1, GATE.x + 2, GATE.y - 1)[0], last = [R, ...ranks(g, 'swordsman', 1, GATE.x + 1, GATE.y, 6 + Math.ceil(n / 3), 6), ...ranks(g, 'guardsman', 1, GATE.x + 1, GATE.y - 2, 3, 3)]; for (const u of last) u.gate = 1; host = [...host, ...last]; T.host = host.length; say(g, `Now Tirumala Rautaraya himself comes out with his last ${last.length - 1} men!`, true); ping(g, GATE);
      }
      for (const u of host) if (!u.order) { const foe = by(g, 0, u, 20).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); }
      if (T.uncle && host.length <= T.host * 0.4 && !host.some((u) => u.type === 'rautaraya')) { for (const u of mine(g, 1)) { u.fled = true; u.order = null; } return done('gate', 'victory'); }
    }
  },
  acts(g) { const T = g.task, F = FACES[T.face], idle = F && mine(g, 0, 'stonecutter').filter((u) => !u.fled && far(u, F) > 7 && !(u.order && u.order.t === 'move')).length; const cover = F && men(g).filter((u) => u.def.cls === 'inf' && far(u, F) < REACH + 2).length < 6; return [...(cover ? [{ key: 'cover', label: `Shields to rock ${T.face + 1}` }] : []), ...(idle ? [{ key: 'on', label: `Stonecutters to rock ${T.face + 1}` }] : [])]; },
  act(g, key) { const F = FACES[g.task.face]; if (key === 'cover' && F) g.cmdMove(men(g).filter((u) => u.def.cls === 'inf').sort((a, b) => far(a, F) - far(b, F)).slice(0, 12), F.foot.x, F.foot.y, false); if (key === 'on' && F) g.cmdMove(mine(g, 0, 'stonecutter').filter((u) => !u.fled), F.foot.x, F.foot.y, false); },

  rings(g) { const T = g.task, F = FACES[T.face], out = []; if (T.fall) out.push({ x: T.fall.x, y: T.fall.y, r: REACH, bad: true }); if (F) out.push({ ...F.foot, r: 2.6, name: 'Cut the way here' }); else if (!T.out) out.push({ ...GATE, r: 7, name: 'Gate' }); if (F) for (const p of PATHS) out.push({ ...p.watch, r: 4, name: p.name[0].toUpperCase() + p.name.slice(1), bad: mine(g, 1).some((u) => u.sack && !u.home && PATHS[u.way] === p) }, { x: p.line[0].x, y: p.line[0].y, r: 2.5, bad: true, small: 1 }); return out; }, // also where each path begins below: there the carriers come from
  tasks(g) {
    const T = g.task, F = FACES[T.face], cut = mine(g, 0, 'stonecutter').filter((u) => !u.fled), out = [], W = WORK[g.difficulty];
    if (F) { out.push({ text: `Rock ${T.face + 1} of ${FACES.length}: ${Math.round(((T.work || 0) / W) * 100)}%`, bar: (T.work || 0) / W }); const s = by(g, 0, F.foot, REACH + 0.6).filter((u) => u.def.cls === 'inf').length; out.push({ text: `Spearmen and swordsmen beside them: ${s}, need 6`, bad: s < 6 && T.hands > 0 }); }
    else out.push(T.out ? g.over === 'victory' ? 'The gate is open' : { text: T.uncle ? 'Beat Tirumala Rautaraya and his last men at the gate' : 'Beat the men at the gate', bad: true } : 'Bring the army to the gate');
    out.push({ text: `Food in the fort: ${Math.round(T.food)}%`, bar: T.food / 100, bad: T.food > 75 }); if (F) { const near = cut.filter((u) => far(u, F) < 7).length; out.push({ text: `Stonecutters: ${cut.length}, at the rock: ${near}. At least ${CUTTERS / 2} needed`, bad: !near || cut.length < CUTTERS / 2 + 3 }); }
    if (F) PATHS.forEach((p, w) => { const n = mine(g, 1).filter((u) => u.gang && u.way === w && !u.home), s = n.filter((u) => u.sack).length; if (s) out.push({ text: `${w ? 'Ridge' : 'Gully'} path: ${s} sack${s > 1 ? 's' : ''}, ${n.length - s} guard${n.length - s === 1 ? '' : 's'}`, bad: true }); }); return out;
  },
  risks: (g) => { const K = mine(g, 0, 'krishnadevaraya')[0]; const T = g.task, F = FACES[T.face], n = mine(g, 0, 'stonecutter').filter((u) => !u.fled).length; return [K && alive('Emperor Krishnadevaraya', K), F && { text: `Stonecutters ${n}, least ${CUTTERS / 2}`, bad: n < CUTTERS / 2 + 3 }, { text: `Food in the fort ${Math.round(T.food)}%`, bad: T.food > 75 }]; },

  truth: '<b>What happened at Udayagiri:</b> Emperor Krishnadevaraya lay before the fort for a year or more. The Portuguese horse trader Nuniz wrote that he had great boulders broken and wide roads made where only one man could walk before. He says that the fort was too strong to be taken except by hunger, and then that it was taken by force. The king of Odisha’s uncle, Tirumala Rautaraya, commanded the fort and was taken prisoner; a stone at Udayagiri names him. Nuniz speaks of an aunt of the king, who was treated with respect. The emperor brought the image of the deity from the temple on the hill to his capital, and built a new temple for it. Its ruins still stand at Hampi.',
  ending(g) {
    if (g.over === 'victory') return ['The road has reached the gate', 'The road had reached the gate, and the fort was taken. Those inside ate first.'];
    if (g.task.end === 'grain') return ['The fort is full', 'So much grain had come in by the northern slope that they could laugh at any siege. Next time: put men on both paths, and keep them there.'];
    if (g.task.end === 'cutters') return ['No stonecutters are left', 'The stonecutters were gone, and the mountain was as steep as before. Next time: give them shields before giving them orders.'];
    if (g.task.end === 'spent') return ['Too few are left', 'Nobody was left to hold a shield. Next time: let the wounded rest in the camp, and send others in their place.'];
    return ['Emperor Krishnadevaraya is wounded and carried away', 'An emperor is not needed where stones fall. Next time: let him watch from below.'];
  },
};

// ================================================================ 3. The Eastern Gate, 1515
// A wall that has won for weeks, and an army that wants to go home. By day: hold the barrier before the camp against those who come out of the western gate, and see that the pay chests reach the camp
// by the western road. When Timmarasu has his gold, he comes back with a man who knows a door. By night: everybody who is loud stays loud at the barrier, and a few men on foot go round the hill.
import ridge from '../lands/kondavidu.js';
const V = ridge.marks, V_ = (n) => spot(...V[n]);
export const TENTS = V_('Camp'), DITCH = V_('Ditch'), FRONT = V_('Front'), HALL = V_('Hall'), EAST = V_('Door'), VALE = V_('Valley'), MOUTH = V_('Mouth'), ROUND = V_('Round'), BEND = V_('Bend'), HAMLET = V_('Village'), WEST = V_('West'), ROADS = V_('Road'), POST = V_('Outpost');
const KEEP = { x0: 68, y0: 42, x1: 82, y1: 80 }, WGATE = spot(68, 58), EGATE = spot(82, 55), NEAR = 14, AT = 3.6;
export const FRONT_GATE = { x: WGATE.x - 3, y: WGATE.y };
export const PARTY = 8, LOUD = 14, ESCORT = ['horseman', 'spearman'];
const loudest = (g) => Math.min(LOUD, Math.max(8, Math.floor(men(g).length * 0.4))); // who has lost many men needs fewer to be loud: otherwise nobody would be left for the door
const GOLD = { easy: 4, standard: 5, hard: 5 }, STAY = { easy: 330, standard: 300, hard: 195 }, MORE = { easy: 50, standard: 45, hard: 34 }, CHEST = { easy: 48, standard: 48, hard: 46 }, RAID = { easy: 3, standard: 5, hard: 5 }, OUT = { easy: 5, standard: 7, hard: 7 }, GROW = { easy: 0.5, standard: 1.15, hard: 1.25 }, AGAIN = { easy: 56, standard: 48, hard: 47 }, QUIET = { easy: 30, standard: 22, hard: 18 }, GUARD = { easy: 8, standard: 11, hard: 12 }, EXTRA = { easy: 4, standard: 9, hard: 11 }, BARRED = { easy: 50, standard: 80, hard: 90 };
// GOLD: chests Timmarasu needs. STAY: seconds the army will stay without news. MORE: seconds a chest buys. CHEST: seconds between two chests. RAID: riders who come for the second chest. OUT: men of the first
// sortie; GROW: more with each. AGAIN: seconds between two sorties. QUIET: so many on foot may be near the door by night. GUARD: the prince's guard. EXTRA: who joins it when nobody is loud at the barrier. BARRED: seconds the door stays barred after an alarm

const CAMPLOST = 45; // seconds the enemy must hold the camp of Kondavidu before the day is lost
export const kondavidu = {
  names: ['Vijayanagara', 'Odisha'], flags: ['vijayanagara', 'ganga'], weather: 'fair', nobuild: true, notrain: true, folk: false,
  village: { standard: { war: { tire: 700, camp: 0.17 } }, hall: 'camp', guard: 0.6, most: 95, comes: 'The siege begins', near: 'The ring round the hill is nearly closed. It will not be long.', here: 'The ring round the hill is closed. The siege begins.', raises: { camp: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['horseman'] } },
  land: ridge.with({
    starts: [V.Camp, V.Fort], wells: 0, soil: [1.1, 0.96, 0.78],
    keep: (x, y) => Math.hypot(x + O - TENTS.x, y + O - TENTS.y) < 13 || Math.hypot(x + O - DITCH.x, y + O - DITCH.y) < 9 || (x > KEEP.x0 - 3 && x < KEEP.x1 + 3 && y > KEEP.y0 - 3 && y < KEEP.y1 + 3) || Math.hypot(x + O - HAMLET.x, y + O - HAMLET.y) < 7,
    sights: [['well', 38, 26], ['haystack', 44.5, 31.5], ['cart', 27, 63], ['well', 75, 61]],
  }),
  story: 'Behind the hills of Kondavidu sat a son of the king of Odisha, with the best men of his land. For weeks the emperor’s soldiers had run against the walls, and the walls had won. The men were tired, and some already looked towards home. Emperor Krishnadevaraya had to find another way. His minister Timmarasu had no new cannon for him. He had a purse. “Every wall was built by somebody,” he said, “and somebody remembers where the small doors are.” Hold the camp while he asks.',
  hint: 'Gather, build and train soldiers first. Hold the camp and gather gold, buy the way to the eastern gate, and go in by night.',
  night: (g) => { const T = g.task || {}; return T.dark ? Math.max(0, Math.min(0.85, (g.time - T.dark) / 25)) : 0; },

  setup(g) {
    begin(g, { gold: 0, left: STAY[g.difficulty], chest: 38, chests: 0, wave: 0, next: 66, said: {}, deal: 0, dark: 0, open: 0, alarm: 0, lost: 0, alone: 0, hall: 0 }); for (const p of g.players) { p.age = 4; p.popCap = 300; }
    for (const [x, y] of [[-9, -5], [-5, -9], [1, -10], [-10, 2], [-7, 7], [-1, 9]]) calm(raise(g, 'camp', 0, Math.floor(TENTS.x) + x, Math.floor(TENTS.y) + y));
    for (const [x, y] of [[-3, -2], [1, -3], [-2, 2], [3, 1], [0, 4]]) calm(raise(g, 'house', 0, Math.floor(HAMLET.x) + x, Math.floor(HAMLET.y) + y));
    fort(g, { x0: O + KEEP.x0, y0: O + KEEP.y0, x1: O + KEEP.x1, y1: O + KEEP.y1, gates: [['w', 14], ['e', 11]] });
    for (const [k, x, y] of [['tower', 70, 53], ['tower', 70, 61], ['town', 73, 65], ['barracks', 72, 47], ['storehouse', 77, 45], ['house', 71, 51], ['house', 78, 50], ['house', 72, 73], ['house', 77, 72], ['house', 75, 76]]) raise(g, k, 1, O + x, O + y);
    for (const b of g.active) if (b.kind === 'building') { calm(b); if (b.type.startsWith('gate') && far(b, EGATE) < 4) b.door = 1; } know(g, ridge.open); mapped(g);
    for (let y = -9; y <= 9; y++) if (Math.abs(y) > 2) { const x = Math.floor(DITCH.x), j = Math.floor(DITCH.y) + y; if (g.canPlace(0, 'wall', x, j, true)) { const w = g.addBuilding('wall', 0, x, j, true); w.style = 7; calm(w); } } // the barrier along the ditch, with a way through in the middle
    clear(g, (e) => far(e, TENTS) < 12 || far(e, DITCH) < 8 || far(e, FRONT) < 6 || far(e, HAMLET) < 6 || [[WEST, TENTS], [TENTS, DITCH], [DITCH, FRONT], [TENTS, BEND], [BEND, ROUND], [ROUND, MOUTH], [MOUTH, VALE], [VALE, EAST], [POST, ROADS]].some(([a, b]) => [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1].some((t) => far(e, along(a, b, t)) < 3.2)));
    const K = put(g, 'krishnadevarayafoot', 0, TENTS.x, TENTS.y - 1)[0]; K.umbrella = true; const M = put(g, 'timmarasu', 0, TENTS.x - 3, TENTS.y + 2)[0]; M.fled = true;
    ranks(g, 'spearman', 0, TENTS.x + 5, TENTS.y - 6, 14, 7); ranks(g, 'swordsman', 0, TENTS.x + 5, TENTS.y - 1, 14, 7); ranks(g, 'archer', 0, TENTS.x + 5, TENTS.y + 4, 14, 7); ranks(g, 'horseman', 0, TENTS.x - 6, TENTS.y - 4, 10, 5); ranks(g, 'elephant', 0, TENTS.x - 3, TENTS.y + 6, 2, 2);
    for (const u of [...ranks(g, 'swordsman', 0, FRONT.x - 2, FRONT.y - 1, 6, 3), ...ranks(g, 'spearman', 0, FRONT.x - 2, FRONT.y + 2, 4, 2)]) u.hp = Math.round(u.maxHp * 0.45); // those who ran against the wall this morning
    for (const u of [...station(ranks(g, 'archer', 1, O + KEEP.x0 + 2.5, O + 52, many(g, 5), 1)), ...station(ranks(g, 'archer', 1, O + KEEP.x0 + 2.5, O + 61, many(g, 5), 1))]) u.watch = 1; // the watch on the western wall
    const P = put(g, 'virabhadra', 1, HALL.x + 1, HALL.y + 4)[0]; P.fled = true; P.umbrella = true; station([P]); for (const u of station(ranks(g, 'guardsman', 1, HALL.x + 1, HALL.y + 6, GUARD[g.difficulty], 7))) u.hall = 1; g.task.hall = GUARD[g.difficulty]; this.dress(g);
  },
  dress(g) {
    for (const u of g.active) if (u.kind === 'unit' && !u.dead) { if (u.old) called(u, 'Old man of Kondavidu', 'He carried stones for this wall when he was young. He knows where the masons went in and out.', { unarmed: true }); /* unarmed: he is no worker of the camp, and the bar below does not count him */ else if (u.raid) called(u, 'Rider from the southern fort', 'He rides for the king of Odisha, from the small fort on the next hill. He wants the chest, not a fight.'); }
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, K = hero(g, 'krishnadevarayafoot', 'Emperor Krishnadevaraya'), done = (end, over) => { T.end = end; g.over = over; }; mend(g); this.dress(g);
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, us = men(g), all = mine(g, 1), M = mine(g, 0, 'timmarasu')[0];
    if (!K) return done('king', 'defeat'); if (us.length < 10) return done('spent', 'defeat');
    if (g.time > 5) once('failed', 'The attack has failed again. Bring the wounded back.', FRONT, true); if (g.time > 11) once('plan', 'Foot soldiers to the ditch, riders and some spearmen to the chests on the western road. There is a button for the guard of the chests.', DITCH); if (g.time > 22) once('asks', 'Minister Timmarasu is asking for gold. He does not say what it is for.', ROADS);
    for (const u of us) if (u.hp < u.maxHp && !u.path && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * (far(u, TENTS) < 13 ? 0.02 : 0.005)); // rest heals, best in the camp

    // ---- the pay chests on the western road
    if (!T.deal) {
      if (g.time > T.chest && mine(g, 0, 'paychest').filter((c) => !c.led).length < 2) { T.chest = g.time + CHEST[lvl]; T.chests++; const c = put(g, 'paychest', 0, WEST.x, WEST.y)[0]; if (c) { c.fled = true; c.pay = T.chests; once('chest', 'The pay chests are coming by the western road. See that they reach the camp.', ROADS); ping(g, WEST);
        if (T.chests > 1) { const n = RAID[lvl] + Math.min(4, Math.floor((T.chests - 2) * 1.5)), r = ranks(g, 'horseman', 1, POST.x, POST.y, n, 4); for (const u of r) { u.raid = c.id; } if (!once('raid', 'Riders from the small fort in the south! They are after the chest.', POST, true)) say(g, `${n} riders from the south are after the chest.`, true); ping(g, POST); } } }
      T.left = Math.max(0, T.left - 1); if (T.left < 60) once('tired', 'The men are tired of this wall. Some are packing already.', TENTS, true); if (T.left <= 0) return done('home', 'defeat');
    }
    for (const c of mine(g, 0, 'paychest')) {
      if (c.led) { walk(g, c, POST, 3); if (far(c, POST) < 5 || g.time > c.led + 40) leave(g, c); continue; }
      const own = by(g, 0, c, 6).length, foes = all.filter((u) => !u.fled && far(u, c) < 4.5).length;
      if (far(c, TENTS) < 8) { leave(g, c); T.gold++; T.left = Math.min(STAY[lvl], T.left + MORE[lvl]); say(g, `A chest has reached the camp: ${T.gold} of ${GOLD[lvl]}.`); for (const u of all) if (u.raid === c.id) u.raid = -1; continue; }
      if (foes && !own) { c.alone = (c.alone || 0) + 1; if (c.order) g.cmdStop([c]); if (c.alone > 7) { c.led = g.time; T.lost++; say(g, 'A chest is led away to the south. It will pay other soldiers now.', true); ping(g, c); for (const u of all) if (u.raid === c.id) u.raid = -1; } }
      else { c.alone = 0; if (foes || !own) { if (c.order) g.cmdStop([c]); if (!own && !foes && g.time > (T.wait || 0)) { T.wait = g.time + 30; say(g, `A chest is waiting ${far(c, TENTS) < 20 ? 'just outside the camp' : 'on the western road'}. It goes on only with soldiers beside it.`, true); ping(g, c); } } else walk(g, c, TENTS, 3); }
    }
    for (const u of all) if (u.raid) { // riders: to the chest; when it is gone, home
      const c = u.raid > 0 && g.byId.get(u.raid); if (!c || c.dead || c.led) { u.fled = true; walk(g, u, POST, 3); u.gone ??= g.time; if (far(u, POST) < 5 || g.time > u.gone + 40) leave(g, u); continue; }
      const foe = by(g, 0, u, 6).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], foe); } else walk(g, u, c, 2.5);
    }

    // ---- those who come out of the western gate
    if (!T.open && g.time > T.next) {
      T.next = g.time + AGAIN[lvl] * (T.dark ? 1.6 : 1); /* in the dark they come out less often */ T.wave++; const n = Math.round(OUT[lvl] + Math.min(T.wave - 1, 5) * GROW[lvl]), kinds = ['spearman', 'swordsman', 'archer'], list = []; for (let k = 0; k < n; k++) list.push(...put(g, kinds[k % 3], 1, WGATE.x + 3 + (k % 3), WGATE.y - 2 + Math.floor(k / 3) % 5));
      if (T.wave > 3 && lvl !== 'easy') list.push(...put(g, 'elephant', 1, WGATE.x + 5, WGATE.y)); for (const u of list) u.sortie = T.wave; g.cmdMove(list, DITCH.x, DITCH.y, true);
      if (!once('sortie', 'They are coming out against our camp. Hold the ditch!', DITCH, true)) say(g, `The western gate opens again: ${list.length} men are coming out.`, true); ping(g, WGATE);
    }
    const out = all.filter((u) => u.sortie && !u.fled);
    for (const u of out) { if (T.open) { u.fled = true; u.sortie = 0; u.back = g.time; continue; } if (!u.order) { const foe = by(g, 0, u, 14).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); else if (far(u, TENTS) > 4) g.cmdMove([u], TENTS.x, TENTS.y, true); } }
    for (const u of all) if (u.back) { walk(g, u, { x: WGATE.x + 4, y: WGATE.y }, 2); if (far(u, WGATE) < 6 || g.time > u.back + 40) leave(g, u); }
    const inCamp = out.filter((u) => far(u, TENTS) < 8).length, ours = by(g, 0, TENTS, 10).length; T.alone = inCamp > 2 && ours < inCamp ? T.alone + 1 : Math.max(0, T.alone - 2); if (T.alone === 4) { say(g, 'They are among the tents, and they are more than our men there. Send soldiers back to the camp!', true); ping(g, TENTS); } if (T.alone > CAMPLOST) return done('camp', 'defeat'); // the camp is lost only when three or more of them stand in it, outnumber our men there, and do so for most of a minute
    guard(g, all.filter((u) => u.post && !u.hall && !u.sortie), 5);

    // ---- Timmarasu and his purse
    if (!T.deal && T.gold >= GOLD[lvl]) { T.deal = g.time; T.step = 1; once('purse', 'Minister Timmarasu has what he asked for. He walks to the village, alone. Hold the camp until he is back.', HAMLET); }
    if (T.step === 1 && M) { walk(g, M, HAMLET, 2); if (far(M, HAMLET) < 3.5 || g.time > T.deal + 40) { T.step = 2; T.talk = g.time + 20; } }
    if (T.step === 2 && g.time > T.talk) { T.step = 3; const o = put(g, 'villager', 0, HAMLET.x + 1, HAMLET.y + 1)[0]; if (o) { o.fled = true; o.old = 1; } }
    if (T.step === 3) { const o = mine(g, 0).find((u) => u.old), home = { x: TENTS.x - 3, y: TENTS.y + 2 }; if (M) walk(g, M, home, 2); if (o) walk(g, o, { x: home.x + 1.5, y: home.y + 1 }, 2); if (!M || far(M, home) < 4 || g.time > T.talk + 45) { T.step = 4; T.dark = g.time; once('old', 'An old man knows a door in the east. He says that nobody guards it.', EAST); T.told = g.time + 7; } }
    if (T.step === 4 && g.time > T.told) once('dark', 'Wait for the dark. No torches.', VALE);
    const night = T.dark && g.time > T.dark + 24; if (night && once('night', 'It is dark. A few men on foot go round the hill. All the others stay at the ditch and make noise.', ROUND)) ping(g, DITCH);

    // ---- the two buttons: riders who stay beside the chests, and a party that goes round the hill. A word of the player to one of them ends it for him
    const mineNow = (u, k) => { if (u[k] && u.order && !u.order.auto && u.order !== u.told && u.order.resume !== u.told) u[k] = 0; /* a fight on the way (resume) is no new word */ return u[k]; }, send = (u, p, slack, attack) => { if (far(u, p) > slack && (!u.order || (u.order === u.told && Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3))) { g.cmdMove([u], p.x, p.y, attack); u.told = u.order; } };
    const chest = T.deal ? null : mine(g, 0, 'paychest').filter((c) => !c.led).sort((q, w) => far(q, TENTS) - far(w, TENTS))[0];
    for (const u of us) if (mineNow(u, 'ride')) { if (T.deal) { u.ride = 0; send(u, { x: DITCH.x - 3, y: DITCH.y }, 4, true); } else send(u, chest ? { x: chest.x + 1, y: chest.y + 2 } : ROADS, 3.5, true); }
    const party = us.filter((u) => mineNow(u, 'round')); if (party.length) {
      const way = [BEND, ROUND, MOUTH, VALE, EAST]; for (const u of party) { if (T.open) { // they go in together, not one after another: the first ones wait at the gate, those who come later in the valley
        if (u.leg === way.length - 1 && !u.go) { const here = party.filter((q) => !q.go && q.leg === way.length - 1); if (g.time > T.open + 14 || here.every((q) => far(q, EAST) < 5)) for (const q of here) q.go = 1; }
        if ((u.leg || 0) === 3 && !u.go && far(u, VALE) < 5) { const back = party.filter((q) => !q.go); u.wait ??= g.time; if (g.time > u.wait + 25 || back.every((q) => (q.leg || 0) >= 3 && far(q, VALE) < 6)) for (const q of back) if ((q.leg || 0) >= 3) q.go = 1; }
        if (u.go) { send(u, HALL, 4, true); continue; }
      }
      u.leg = Math.min(u.leg || 0, way.length - 1); if (far(u, way[u.leg]) < 5 && u.leg < way.length - 1 && !(u.leg === 3 && (T.open || T.alarm || party.some((q) => (q.leg || 0) < 3)))) u.leg++; if (T.alarm && u.leg > 2) u.leg = 2; send(u, way[u.leg], u.leg === way.length - 1 ? 1.5 : 3, false); }
    }

    // ---- the door in the east
    if (T.step === 4 && !T.open) {
      const close = by(g, 0, EAST, NEAR), loud = close.filter((u) => u.def.cls !== 'inf' && u.def.cls !== 'archer'), noise = by(g, 0, DITCH, 12).length; T.noise = noise; if (noise >= loudest(g)) T.rang = g.time; /* the watch goes on looking west for a while: a fight at the tents in the same moment does not undo the noise */ if (night && noise < loudest(g)) once('hush', 'It is too quiet at the ditch. Let more men be loud there, before the others reach the door.', DITCH, true);
      if (T.alarm) { if (!close.length) T.alarm = Math.max(0, T.alarm - 1); if (!T.alarm) say(g, 'It is quiet again above the eastern gate.'); }
      else if (close.length && (!night || loud.length || close.length > QUIET[lvl])) {
        T.alarm = BARRED[lvl]; T.alarms = (T.alarms || 0) + 1; say(g, !night ? 'They have seen men in the valley by daylight. The door in the east is barred.' : loud.length ? 'Hooves on the stones! They have heard it, and the door in the east is barred.' : 'Too many feet. They have heard it, and the door in the east is barred.', true); ping(g, EAST);
        const list = ranks(g, 'guardsman', 1, EGATE.x - 3, EGATE.y, Math.round(EXTRA[lvl] * 0.7), 3); for (const u of list) { u.hall = 1; u.post = { x: u.x, y: u.y }; } T.hall += list.length;
      } else if (night && close.filter((u) => far(u, EAST) < AT).length >= PARTY) {
        T.open = g.time; for (const b of g.ents) if (b.door && !b.dead) { g.stand(b, false); b.dead = true; } once('open', 'The eastern gate is open! Quietly, one after another.', EAST);
        T.hall = all.filter((u) => u.hall).length; /* those who stand there now */ if (g.time < T.rang + 25) { T.sleep = 1; say(g, 'All eyes are on the noise in the west, and the guard at the hall is still asleep. Go in now, before they have put on their armour!'); } else { say(g, 'Nobody is loud at the ditch tonight, and the watch has looked east. More men stand at the hall.', true); const list = ranks(g, 'guardsman', 1, HALL.x - 4, HALL.y + 5, EXTRA[lvl], 5); for (const u of list) { u.hall = 1; u.post = { x: u.x, y: u.y }; } T.hall += list.length; }
      }
    }
    if (T.open) {
      const guards = all.filter((u) => u.hall), dazed = T.sleep && g.time < T.open + { easy: 80, standard: 60, hard: 35 }[lvl]; for (const u of guards) if (u.type === 'guardsman') { if (dazed) called(u, 'Royal Guard, half asleep', 'He was woken a moment ago and has not found his armour yet.', { atk: 6, armor: 0 }); else if (u.def !== UNITS.guardsman) u.def = UNITS.guardsman; } for (const u of guards) if (!u.order) { const foe = by(g, 0, u, 12).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); }
      const loud = by(g, 0, DITCH, 12).length >= loudest(g); T.still = loud ? 0 : (T.still || 0) + 1; if (T.still > 8 && !T.turned) { T.turned = g.time; if (T.noise >= loudest(g)) { say(g, 'It has grown quiet at the ditch. The archers on the western wall turn round.', true); ping(g, HALL); } } // while the ditch is loud, the watch on the western wall looks west and sees nothing behind it
      for (const u of g.ents) if (u.watch && !u.dead && u.kind === 'unit') { if (!T.turned) { u.fled = true; u.order = null; } else { u.fled = false; if (!u.order) { const foe = by(g, 0, u, 30).filter((o) => o.x > O + KEEP.x0).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); } } }
      guard(g, guards, 14);
      if (guards.length <= Math.max(2, T.hall * 0.3)) { for (const u of all) { u.fled = true; u.order = null; } say(g, 'The prince has laid down his sword. Nobody is to touch him.'); return done('prince', 'victory'); }
      const inside = us.filter((u) => u.x > O + KEEP.x0 || far(u, EAST) < 9).length; T.empty = inside ? 0 : (T.empty || 0) + 1; if (T.empty > 45) return done('door', 'defeat');
    } else guard(g, all.filter((u) => u.hall), 7);
  },

  acts(g) {
    const T = g.task, out = [], us = men(g), night = T.dark && g.time > T.dark + 24; if (!T.deal && us.filter((u) => u.ride).length < 11 && us.some((u) => ESCORT.includes(u.type) && !u.ride)) out.push({ key: 'ride', label: 'Guard for the chests: riders and spearmen' });
    if (night && !T.open && us.filter((u) => u.round).length < PARTY) out.push({ key: 'round', label: 'Send men on foot round the hill to the eastern gate' }); if (T.open && !us.some((u) => u.round && !u.go) && us.some((u) => u.def.cls === 'inf' && !u.round && far(u, HALL) > 14)) out.push({ key: 'more', label: 'Send more men round the hill' }); return out;
  },
  act(g, key) {
    const us = men(g); if (!this.acts(g).some((a) => a.key === key)) return; if (key === 'ride') { const free = us.filter((u) => ESCORT.includes(u.type) && !u.ride).sort((a, b) => (b.type === 'horseman') - (a.type === 'horseman') || b.hp - a.hp); for (const u of free.slice(0, 18 - us.filter((q) => q.ride).length)) { u.ride = 1; u.order = null; } return; }
    const foot = us.filter((u) => u.def.cls === 'inf' && !u.round && u.hp > u.maxHp * 0.4).sort((a, b) => (b.type === 'swordsman') - (a.type === 'swordsman') || b.hp - a.hp), n = Math.max(PARTY + 2, Math.min(16, us.length - loudest(g) - 3)) - (key === 'round' ? us.filter((u) => u.round).length : 0);
    for (const u of foot.slice(0, key === 'more' ? 12 : n)) { u.round = 1; u.leg = 0; u.order = null; } say(g, key === 'more' ? 'More men go round the hill. They gather in the valley and go in together.' : 'They go round the hill, quietly, and wait for each other in the valley. All the others stay at the ditch and are loud.', false, ROUND);
  },

  rings(g) {
    const T = g.task, out = []; if (T.open) return [{ ...HALL, r: 6, name: 'The hall', bad: true }]; out.push({ ...DITCH, r: 6, name: 'Ditch', bad: mine(g, 1).some((u) => u.sortie && !u.fled && far(u, DITCH) < 14) });
    for (const c of mine(g, 0, 'paychest')) if (!c.led) out.push({ x: c.x, y: c.y, r: 3, name: 'Pay chest', bad: mine(g, 1).some((u) => u.raid === c.id) }); if (T.step === 4) out.push({ ...EAST, r: AT, name: 'East door', bad: !!T.alarm }); return out;
  },
  tasks(g) {
    const T = g.task, lvl = g.difficulty, out = [], foes = mine(g, 1), n = foes.filter((u) => u.sortie && !u.fled).length;
    if (T.open) return [{ text: `The prince’s guard: ${foes.filter((u) => u.hall && !u.fled).length} men`, bad: true }, 'Take Prince Virabhadra alive'];
    if (!T.deal) { out.push({ text: `Gold for Minister Timmarasu: ${T.gold} of ${GOLD[lvl]}`, bar: T.gold / GOLD[lvl] }); out.push({ text: `The army stays for ${clock(T.left)}`, bad: T.left < 60 }); const c = mine(g, 0, 'paychest').filter((u) => !u.led).length; if (c) out.push({ text: 'A chest is on its way: ride beside it', bad: foes.some((u) => u.raid > 0) }); } if (T.alone > 3) out.push({ text: 'They hold the camp: drive them out', bar: T.alone / CAMPLOST, bad: true });
    else if (T.step < 4) out.push('Hold the camp. He is asking.');
    else if (g.time < T.dark + 24) out.push('Wait for the dark');
    else { out.push(T.alarm ? { text: `The door is barred: ${clock(T.alarm)}`, bad: true } : { text: `At the door: ${by(g, 0, EAST, AT).length} of ${PARTY}, on foot`, bar: Math.min(1, by(g, 0, EAST, AT).length / PARTY) }); out.push({ text: `Loud at the ditch: ${T.noise || 0}, need ${loudest(g)}`, bad: (T.noise || 0) < loudest(g) }); }
    if (n) out.push({ text: `Out of the western gate: ${n}`, bad: true }); if (T.alone > 3) out.push({ text: 'They are among the tents!', bad: true }); return out;
  },
  risks: (g) => { const K = mine(g, 0, 'krishnadevarayafoot')[0]; return [...(K ? [alive('Emperor Krishnadevaraya', K)] : []), { text: 'Do not lose the camp', bad: g.task.alone > 3 }]; },

  truth: '<b>What happened at Kondavidu:</b> the fort fell on 23 June 1515. The door in the east is a later story; no old book that we searched knows it. The stones of the time say that hunger came first, and that the emperor then had wooden platforms built as high as the walls, so that his soldiers climbed in on all sides. They give the credit to Timmarasu. Prince Virabhadra was taken prisoner, and his life was spared. A stone of 1516 names him as governor of a district under the emperor. One account, that of Nuniz, says that he later took his own life; the stones know nothing of it. The war went on far to the north. In the end a daughter of the king of Odisha was married to Emperor Krishnadevaraya, and he gave the land north of the river Krishna back.',
  ending(g) {
    if (g.over === 'victory') return ['The door in the east', 'Kondavidu was taken, and most of its people slept through the attack. Minister Timmarasu had a little gold left.'];
    if (g.task.end === 'camp') return ['The camp is lost', 'The camp was lost, and the secret of the eastern gate with it. Next time: hold the ditch first; the door will not run away.'];
    if (g.task.end === 'door') return ['The door is shut again', 'Those who went in were too few, and nobody came after them. Next time: send enough swords round the hill, and keep the watch looking west.'];
    if (g.task.end === 'home') return ['The army goes home', 'The men had run against the wall for weeks, and no pay had come. Next time: put riders on the western road, and bring every chest into the camp.'];
    if (g.task.end === 'spent') return ['Too few are left', 'The wall had won again. Next time: do not send the men against it; hold the ditch, and let Minister Timmarasu ask.'];
    return ['Emperor Krishnadevaraya is wounded and carried away', 'The emperor had gone in with the first men. Next time: keep him behind the swords, in the dark as by day.'];
  },
};

// ================================================================ 4. Raichur, May 1520
// Three batteries of guns behind trenches. The guns of a battery fire all together at whoever comes into their reach in numbers, and then they are silent for a long time. Whoever is hit runs, unless the Emperor is near.
// So: a few men forward to draw the fire, the others outside its reach; then everybody at once, before the guns are loaded again. When Bijapur runs for the river it is let go.
// Then the fort: archers on its wall, and marksmen with long guns who shoot further than they do.
import doab from '../lands/raichur.js';
const R = doab.marks, R_ = (n) => spot(...R[n]), unit = (a, b) => { const l = far(a, b) || 1; return { x: (b.x - a.x) / l, y: (b.y - a.y) / l }; };
export const LEAGUER = R_('Camp'), FIELD = R_('Field'), LINE = R_('Line'), GUNS = R_('Guns'), TENT = R_('Tent'), FORD = R_('Ford'), OVER = R_('Far'), TOWN = R_('Fort');
const AHEAD = unit(FIELD, GUNS), SIDE = { x: -AHEAD.y, y: AHEAD.x }, off = (p, a, s) => ({ x: p.x + AHEAD.x * a + SIDE.x * s, y: p.y + AHEAD.y * a + SIDE.y * s });
const CITY = { x0: Math.round(R.Fort[0]) - 8, y0: Math.round(R.Fort[1]) - 6, x1: Math.round(R.Fort[0]) + 8, y1: Math.round(R.Fort[1]) + 8 };
export const GUNREACH = 10, NGUNS = 10, BATS = [[-12, -9.5, 3], [-12, 9.5, 3], [2, 0, 4]], BAT = BATS.map(([a, d]) => off(GUNS, a, d)), BEFORE = BATS.map(([a, d]) => off(GUNS, a - 17, d)), DOORWAY = spot(CITY.x0 + 8, CITY.y0 - 3), SAFE = off(GUNS, -34, 0), WALLREACH = 7.5, LONG = 9.5, ATGATE = 20;
const LOAD = { easy: 70, standard: 58, hard: 40 }, FIRST = { easy: 4, standard: 6, hard: 6 }, HELP = 5, /* so many groups come over the river as help */ BREAK = { easy: 10, standard: 14, hard: 24 }, ADVANCE = { easy: 180, standard: 160, hard: 115 }, CROSS = { easy: 90, standard: 75, hard: 50 }, ONWALL = { easy: 18, standard: 24, hard: 24 }, RIDE = { easy: 3, standard: 4, hard: 3 }, SECOND = { easy: 1.4, standard: 1.6, hard: 2.6 }, STAND = [{ bijapurhorse: 8, spearman: 9, archer: 5 }, { swordsman: 12, spearman: 6, archer: 7 }, { savar: 6, swordsman: 9, archer: 5 }];
// SECOND: how strong the second line of the Emperor is. STAND: the three lines before the tents of Ismail Adil Shah. LOAD: seconds the guns need. FIRST: so many men in their reach, and they fire. BREAK: seconds a man runs who was hit. ADVANCE: after so long without a shot Bijapur attacks the camp. CROSS: seconds between two groups who come over the river
// while guns still stand. ONWALL: archers on the wall of the fort. RIDE: horsemen who ride out of the fort against the marksmen

export const raichur = {
  names: ['Vijayanagara', 'Bijapur'], flags: ['vijayanagara', 'bijapur'], weather: 'fair', nobuild: true, notrain: true, folk: false,
  walkin: { skip: ['figueiredo', 'matchlockman'] },
  village: { standard: { war: { tire: 700 } }, hard: { war: { men: 5, part: 0.15, more: 0.35, most: 22, camp: 0.22, least: 7, gift: 1.6 } }, hall: 'camp', guard: 0.65, most: 110, foe: 'Sultan Ismail Adil Shah', raises: { camp: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['horseman'], elephantpen: ['elephant'] } },
  land: doab.with({
    starts: [R.Camp, R.Tent], wells: 0, soil: [1.1, 0.95, 0.72],
    keep: (x, y) => Math.hypot(x + O - LEAGUER.x, y + O - LEAGUER.y) < 12 || Math.hypot(x + O - GUNS.x, y + O - GUNS.y) < 17 || Math.hypot(x + O - TENT.x, y + O - TENT.y) < 9 || (x > CITY.x0 - 9 && x < CITY.x1 + 6 && y > CITY.y0 - 12 && y < CITY.y1 + 5),
    sights: [['well', 75, 60], ['haystack', 68, 61], ['cart', 66, 55], ['well', 80, 88], ['cart', 37, 24]],
  }),
  story: 'Two rivers hold the land of Raichur between them, and for two hundred years kings had fought over it. The camp of Emperor Krishnadevaraya lay before the fort. Now Ismail Adil Shah of Bijapur had come over the river Krishna with hundreds of cannon. His men had dug trenches in the open fields. There were Muslims in the emperor’s army, and Portuguese in both. This was about land, not about faith. The guns would speak first. After that they would be silent for a long time.',
  hint: 'Gather, build and train soldiers first. Do not send all the men into the first shots of the guns, and charge while the gunners are loading.',

  setup(g) {
    const lvl = g.difficulty; begin(g, { said: {}, b: BATS.map(() => ({ held: 1, fired: 0, aim: 0, told: 0 })), volleys: 0, cross: 0, adv: 0, rout: 0, town: 0, first: 0, guns: NGUNS, clear: 0, gate: 0, rides: 0 }); for (const p of g.players) { p.age = 4; p.popCap = 400; }
    for (const [x, y] of [[6, -7], [10, -2], [9, 5], [3, 9], [-5, 9], [-10, 4]]) calm(raise(g, 'camp', 0, Math.floor(LEAGUER.x) + x, Math.floor(LEAGUER.y) + y));
    for (const [x, y] of [[-6, -5], [-1, -7], [5, -5], [7, 0]]) calm(raise(g, 'camp', 1, Math.floor(TENT.x) + x, Math.floor(TENT.y) + y));
    fort(g, { x0: O + CITY.x0, y0: O + CITY.y0, x1: O + CITY.x1, y1: O + CITY.y1, gates: [['n', 6], ['s', 6]] });
    for (const [k, x, y] of [['town', 6, 6], ['market', 11, 9], ['storehouse', 2, 9], ['barracks', 12, 2], ['house', 2, 3], ['house', 1, 6], ['house', 12, 6], ['house', 1, 12], ['house', 10, 12], ['house', 13, 12], ['tower', 3, 1], ['tower', 12, -1]]) raise(g, k, 1, O + CITY.x0 + x, O + CITY.y0 + y);
    for (const [a, d, n] of BATS) for (let k = 0; k < n; k++) { const p = off(GUNS, a - 3.2, d + (k - (n - 1) / 2) * 3.1), t = Math.abs(SIDE.x) > Math.abs(SIDE.y) ? 'trench_x' : 'trench_y', x = Math.floor(p.x), y = Math.floor(p.y); clear(g, (e) => e.x > x && e.x < x + 2 && e.y > y && e.y < y + 2); if (g.canPlace(1, t, x, y, true)) g.addBuilding(t, 1, x, y, true); } // the trenches before the guns
    for (const b of g.active) if (b.kind === 'building') calm(b); know(g, doab.open); mapped(g);
    clear(g, (e) => far(e, LEAGUER) < 11 || far(e, GUNS) < 16 || far(e, TENT) < 8 || far(e, FIELD) < 8 || far(e, DOORWAY) < 9 || [[LEAGUER, FIELD], [FIELD, LINE], [TENT, FORD], [LEAGUER, DOORWAY]].some(([a, b]) => [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1].some((t) => far(e, along(a, b, t)) < 4)));
    const K = put(g, 'krishnadevaraya', 0, LEAGUER.x, LEAGUER.y - 1)[0]; K.umbrella = true;
    ranks(g, 'spearman', 0, LEAGUER.x - 8, LEAGUER.y - 7, 20, 10); ranks(g, 'swordsman', 0, LEAGUER.x - 8, LEAGUER.y - 3, 20, 10); ranks(g, 'archer', 0, LEAGUER.x - 7, LEAGUER.y + 1, 16, 8); ranks(g, 'horseman', 0, LEAGUER.x + 3, LEAGUER.y + 3, 14, 7); ranks(g, 'elephant', 0, LEAGUER.x - 6, LEAGUER.y + 6, 4, 4);
    BATS.forEach(([a, d, n], b) => { for (let k = 0; k < n; k++) { const p = off(GUNS, a, d + (k - (n - 1) / 2) * 2.9), u = put(g, 'siegegun', 1, p.x, p.y)[0]; if (u) { u.gun = b + 1; u.fled = true; u.known = 1; u.firm = 1; u.dir = 3; } } }); // known: the scouts have told of the guns, so that nobody has to look for them in the dark
    const field = []; const row = (type, n, a, s0, gap, b) => { for (let k = 0; k < n; k++) { const p = off(GUNS, a, s0 + (k - (n - 1) / 2) * gap); for (const u of put(g, type, 1, p.x, p.y)) { u.bat = b; field.push(u); } } };
    BATS.forEach(([a, d], b) => { row('spearman', many(g, b === 2 ? 5 : 3), a - 5.6, d, 1.6, b + 1); row('swordsman', many(g, b === 2 ? 4 : 3), a - 4.4, d, 1.7, b + 1); row('archer', many(g, b === 2 ? 3 : 2), a + 1.8, d, 2.2, b + 1); }); row('bijapurhorse', many(g, 2), -6, -24, 1.9, 0); row('bijapurhorse', many(g, 2), -6, 24, 1.9, 0);
    for (const u of field) u.field = 1; station(field);
    const I = put(g, 'ismailadil', 1, TENT.x + 1, TENT.y + 3)[0]; I.umbrella = true; station([I]); for (const u of station(ranks(g, 'savar', 1, TENT.x + 1, TENT.y + 5, many(g, 4), 4))) u.field = 1; I.field = 1; g.task.first = field.length + many(g, 4) + 1;
    for (let k = 0; k < ONWALL[lvl]; k++) { const u = put(g, 'archer', 1, O + CITY.x0 + 1.5 + (k % 9) * 1.7, O + CITY.y0 + 1.5 + Math.floor(k / 9) * 1.2)[0]; if (u) { u.wall = 1; u.firm = 1; u.maxHp = u.hp = 80; station([u]); } }
    this.dress(g);
  },
  dress(g) {
    for (const u of g.active) if (u.kind === 'unit' && !u.dead) {
      if (u.gun) called(u, 'Gun of Bijapur', 'One of the great guns of Bijapur. It throws a stone ball far into a crowd, and then its men need a long time to load it again.', { cooldown: LOAD[g.difficulty], range: GUNREACH + 2.5, atk: 30, splash: 2.2, speed: 0.01, hp: 150, los: GUNREACH + 3 });
      else if (u.wall) called(u, 'Archer on the wall', 'He stands behind the stones of the wall of Raichur. Arrows and swords hardly reach him there; a ball from a long gun does.', { range: WALLREACH, armor: 17, hp: 80, atk: 3, los: WALLREACH + 1 });
      else if (u.long) called(u, 'Portuguese marksman', 'One of twenty men with long guns who came with the horse trader Cristovão de Figueiredo. He shoots farther than any bow.', { range: LONG, atk: 26, los: LONG + 1, hp: 60 });
    }
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, K = hero(g, 'krishnadevaraya', 'Emperor Krishnadevaraya'), done = (end, over) => { T.end = end; g.over = over; }; mend(g); this.dress(g);
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, us = men(g), broke = mine(g, 0).filter((u) => u.broke), all = mine(g, 1), guns = all.filter((u) => u.gun), I = all.find((u) => u.type === 'ismailadil');
    if (!K) return done('king', 'defeat'); if (us.length + broke.length < (T.town ? ATGATE : 14)) return done(T.town ? 'few' : 'spent', 'defeat'); // a city does not open its gate to a handful
    if (g.time > 6) once('trenches', 'Trenches in the fields, and guns behind them.', GUNS); if (g.time > 24) once('reach', `Three rows of guns, and each reaches as far as its red ring. Send ${FIRST[lvl] + 2} fast men into one ring, and keep all the others outside it.`, off(GUNS, -GUNREACH, 0));
    for (const u of us) if (u.hp < u.maxHp && !u.path && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * (far(u, LEAGUER) < 13 ? 0.02 : 0.014));
    for (const u of broke) { if (g.time > u.broke || (K && far(u, K) < 9)) { u.fled = false; u.broke = 0; u.order = null; } else walk(g, u, FIELD, 5); } // who was hit runs back, until he has his breath again or sees the Emperor

    // ---- the guns
    T.guns = guns.length; const NAME = ['western', 'eastern', 'rear'];
    if (!T.rout) T.b.forEach((B, b) => {
      const mine_ = guns.filter((q) => q.gun === b + 1); B.n = mine_.length; if (!mine_.length) { if (!B.gone) { B.gone = 1; if (guns.length) { say(g, `The ${NAME[b]} guns are taken.`); cheer(g, 0.25); } } return; }
      const inReach = us.filter((u) => far(u, BAT[b]) < GUNREACH - 0.3), close = us.some((u) => mine_.some((q) => far(u, q) < 4.5)); B.in = inReach.length;
      if (B.held) {
        if (inReach.length >= FIRST[lvl] || close) { if (!B.aim) { B.aim = g.time + (T.volleys ? 2.5 : 4); if (!T.volleys) once('toowell', 'The first line is among the trenches, inside the reach of the guns. They will fire now: call everybody else back.', BAT[b]); } } else if (!inReach.length) B.aim = 0;
        if (B.aim && g.time >= B.aim) { B.held = 0; B.aim = 0; B.fired = g.time; B.told = 0; T.volleys++; T.last = b; for (const q of mine_) { q.fled = false; q.cooldown = 0; q.scanT = 0; q.order = null; } }
      } else {
        if (!B.told && g.time > B.fired + 1.6) { // the balls have landed
          B.told = 1; const hit = us.filter((u) => !u.def.hero && !u.fled && far(u, BAT[b]) < GUNREACH + 1 && !(K && far(u, K) < 9)), n = hit.length, long = Math.min(LOAD[lvl] - 4, BREAK[lvl] + n * 0.6); for (const u of hit) { u.fled = true; u.broke = g.time + long; u.order = null; } { const under = us.filter((u) => !u.def.hero && far(u, BAT[b]) < GUNREACH + 1), part = Math.min(0.5, 0.08 + under.length * 0.012); for (const u of under) u.hp = Math.max(u.maxHp * 0.08, u.hp - u.maxHp * part); } // the balls wound as well: a few men in reach lose little, a whole army in one heap loses half its strength at one stroke, also beside the emperor // a crowd runs longer than a few: fear grows with those who share it
          if (!once('volley', 'All the guns at once! The first line is breaking.', BAT[b], true)) say(g, `The ${NAME[b]} guns have fired. ${n ? (n === 1 ? 'One man is' : n + ' men are') + ' running.' : 'Nobody runs.'}`, !!n);
          for (const u of all) if (u.field && u.def.cls === 'cav' && u.type !== 'savar' && !u.fled) { u.charge = g.time; const p = off(BAT[b], -8, 0); g.cmdMove([u], p.x, p.y, true); }
        }
        if (g.time > B.fired + 3.5) once('silent', 'The guns are silent. They need time to load. Now!', BAT[b]);
        if (g.time > B.fired + LOAD[lvl] - 0.5) { if (!us.some((u) => far(u, BAT[b]) < GUNREACH + 1.5)) { B.held = 1; for (const q of mine_) q.fled = true; say(g, `The ${NAME[b]} guns are loaded again.`, true); ping(g, BAT[b]); } else if (g.time > B.fired + LOAD[lvl] + 1) { B.fired = g.time; B.told = 0; T.volleys++; } }
      }
    });
    if (!T.rout && T.volleys && K && guns.length && K.order && K.order.x !== undefined && BAT.some((p) => far(K, p) < GUNREACH + 2 && far(K.order, p) < far(K, p))) once('rides', 'The emperor himself is riding forward. Who rides with him?', K);
    if (!guns.length && !T.rout) once('taken', 'All the guns are taken. Not one of them will fire again today.', GUNS);
    for (const u of all) if (u.charge && g.time > u.charge + 28) { u.charge = 0; if (u.post) g.cmdMove([u], u.post.x, u.post.y, false); }

    // ---- Bijapur's line; more men come over the river while guns still stand; and whoever waits too long is attacked
    const field = all.filter((u) => u.field && !u.fled);
    if (!T.rout) {
      for (const u of field) if (!u.order && !u.adv) { const foe = by(g, 0, u, u.def.cls === 'cav' ? 9 : 7).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); }
      guard(g, field.filter((u) => !u.charge && !u.adv), 7);
      if (!T.adv && guns.length && g.time > (T.volleys ? Math.max(...T.b.map((B) => B.fired)) + ADVANCE[lvl] * 0.6 : ADVANCE[lvl])) { // nobody comes: Bijapur does not sit behind its guns for ever
        T.adv = g.time; say(g, 'Bijapur has waited long enough. Its whole line is coming forward, and more men are crossing the river!', true); ping(g, LINE); }
      if ((T.adv || (T.volleys && guns.length)) && g.time > T.cross) { T.cross = g.time + (T.adv ? 22 : CROSS[lvl]); if (T.crossed !== undefined && (T.adv || T.crossed < HELP)) { const home = BAT[[2, 0, 1].find((b) => T.b[b].n) ?? 2]; const list = [...ranks(g, 'bijapurhorse', 1, FORD.x + AHEAD.x * -4, FORD.y + AHEAD.y * -4, T.adv ? 5 : 2, 5), ...ranks(g, 'swordsman', 1, FORD.x + AHEAD.x * -6, FORD.y + AHEAD.y * -6, T.adv ? 5 : 3, 5)]; for (const u of list) { u.field = 1; u.adv = T.adv ? 1 : 0; u.post = { x: home.x - AHEAD.x * 4 + (u.id % 7) - 3, y: home.y - AHEAD.y * 4 + (u.id % 5) - 2 }; g.cmdMove([u], u.post.x, u.post.y, true); } T.first += list.length; T.crossed++; if (!T.adv) { say(g, T.crossed < HELP ? 'More men are crossing the river to them. Do not wait!' : 'The last of their help is crossing the river. No more men will come, unless their whole line attacks.', true); ping(g, FORD); } } T.crossed ??= 0; }
      if (T.adv) for (const u of field) { u.adv = 1; if (!u.order && !u.gun) { const foe = by(g, 0, u, 16).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); else g.cmdMove([u], LEAGUER.x, LEAGUER.y, true); } }
      const own2 = (P, k) => { const n = SECOND[lvl] * k; ranks(g, 'spearman', 0, P.x - 2, P.y, Math.round(10 * n), 5); ranks(g, 'swordsman', 0, P.x - 2, P.y + 3, Math.round(10 * n), 5); ranks(g, 'horseman', 0, P.x + 6, P.y, Math.round(6 * n), 3); };
      if (I && (guns.length || (T.stand || 0) < 3 || field.length > T.first * 0.35)) { I.fled = false; I.hp = Math.max(I.hp, I.maxHp * 0.6); } // his own wound does not send his army home
      if (!guns.length && (T.stand || 0) < 3 && (!T.stand || (field.length <= T.first * 0.4 && g.time > T.st + 38))) { // when the guns are lost Bijapur still stands before its tents, in three lines
        const n = T.stand || 0; T.stand = n + 1; T.st = g.time; let row = 0; for (const [type, m] of Object.entries(STAND[n])) for (const u of ranks(g, type, 1, TENT.x - AHEAD.x * (6 - 2 * row), TENT.y - AHEAD.y * (6 - 2 * row++), many(g, m), 6)) { u.field = 1; u.post = { x: u.x, y: u.y }; }
        T.first = mine(g, 1).filter((u) => u.field && !u.fled).length; ping(g, TENT); cheer(g, n ? 0.3 : 0.5); if (!n) own2(off(GUNS, -12, 0), 1); else own2(off(GUNS, -12, 0), 0.5);
        say(g, n === 1 ? 'Behind the first line stands a second, and it does not give way.' : n ? 'The household riders of Sultan Ismail Adil Shah are the last who still stand. One more time, all together!' : 'Sultan Ismail Adil Shah draws up a new line before his tents. The emperor’s second line has come up. Gather, and then forward!', true);
      }
      if (!guns.length && T.stand > 2 && g.time > T.st + 12 && field.length <= T.first * 0.35) {
        T.rout = g.time; for (const u of all) if (u.field || u.gun) { u.fled = true; u.order = null; u.run = g.time; } for (const u of mine(g, 0)) if (u.broke) { u.fled = false; u.broke = 0; } for (const u of us) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.15);
        once('river', 'They are running into the river. Enough! Let them go.', FORD);
      }
    }
    for (const u of all) if (u.run) { if (u.gun) continue; const over = u.over || far(u, FORD) < 4; u.over = over; walk(g, u, over ? OVER : FORD, 2); if (far(u, OVER) < 4 || g.time > u.run + 70) leave(g, u); }

    // ---- the fort
    const wall = all.filter((u) => u.wall), long = mine(g, 0).filter((u) => u.long || u.type === 'figueiredo');
    if (!T.clear) for (const u of long) if (!u.order && !u.fled) { const t = wall.filter((w) => !w.fled && far(w, u) < LONG + 0.6).sort((a, b) => far(a, u) - far(b, u))[0]; if (t) g.cmdAttack([u], t); } // a marksman who stands in reach shoots at the wall without being told: the archers stand behind the stones, where his own eyes did not find them
    if (T.rout && !T.town && g.time > T.rout + 20) { T.town = g.time; put(g, 'figueiredo', 0, LEAGUER.x + 2, LEAGUER.y - 4); for (const u of ranks(g, 'matchlockman', 0, LEAGUER.x + 2, LEAGUER.y - 2, lvl === 'hard' ? 12 : 9, 5)) u.long = 1; for (const u of mine(g, 0)) if (u.kind === 'unit') u.hp = u.maxHp; /* twenty days lie between the battle and this morning */ { const n = SECOND[lvl]; ranks(g, 'spearman', 0, LEAGUER.x - 8, LEAGUER.y - 6, Math.round(10 * n), 5); ranks(g, 'swordsman', 0, LEAGUER.x - 8, LEAGUER.y - 2, Math.round(8 * n), 4); } this.dress(g); once('long', 'Twenty Portuguese with long guns want to see the fort.', LEAGUER); T.ride = g.time + 30; }
    if (T.town) {
      if (g.time > T.town + 7) once('wall', 'Archers stand behind the stones of the wall of Raichur. The red ring shows how far their arrows fly. Put the marksmen at its edge: the long guns reach farther. Keep everybody else outside.', DOORWAY);
      for (const u of wall) { const gun = long.filter((o) => far(o, u) < WALLREACH - 1.5).sort((a, b) => far(a, u) - far(b, u))[0]; if (gun) { if (u.aim !== gun.id) { u.aim = gun.id; g.cmdAttack([u], gun); } } else if (!u.order) { u.aim = 0; const foe = by(g, 0, u, WALLREACH + 0.5).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); } } // a marksman who comes within bowshot is the first they shoot at
      if (!T.clear && wall.length > ONWALL[lvl] / 4 && g.time > T.ride && T.rides < 4 && long.length) { T.rides++; T.ride = g.time + 34; const list = ranks(g, 'bijapurhorse', 1, DOORWAY.x, DOORWAY.y + 5, RIDE[lvl], 3); for (const u of list) { u.sally = 1; } say(g, 'Horsemen ride out of the gate, straight at the marksmen. Stand before them!', true); ping(g, DOORWAY); }
      for (const u of all) if (u.sally && !u.fled && (!u.order || u.order.t !== 'attack')) { const foe = [...long].sort((a, b) => far(a, u) - far(b, u))[0] || by(g, 0, u, 30)[0]; if (foe) g.cmdAttack([u], foe); }
      for (const u of long) if (u.fled && u.def.hero && u.hp > u.maxHp * 0.6) u.fled = false; // Figueiredo went back hurt; when he has rested he takes his gun again
      if (!T.clear && g.time > T.town + 5 && !long.some((u) => !u.fled || u.def.hero)) return done('wall', 'defeat'); // no long gun is left, and nothing else reaches the men behind the wall
      if (!T.clear && wall.length <= ONWALL[lvl] / 4) { T.clear = g.time; for (const u of all) if (u.wall || u.sally) { u.fled = true; u.order = null; } once('clear', 'Nobody shows himself on the wall any more. Bring the men to the gate.', DOORWAY); }
      if (T.clear) { const n = by(g, 0, DOORWAY, 7).length; T.gate = n >= ATGATE ? T.gate + 1 : 0; if (T.gate > 10) { say(g, 'A white flag at the gate.'); return done('flag', 'victory'); } }
    }
  },

  rings(g) { const T = g.task, out = []; if (!T.rout) T.b.forEach((B, b) => { if (B.n) out.push({ ...BAT[b], r: GUNREACH, name: 'His guns', bad: !!B.held }); }); if (T.town) out.push({ ...DOORWAY, r: T.clear ? 7 : WALLREACH + 3, name: 'City gate', bad: !T.clear }); return out; },
  tasks(g) {
    const T = g.task, lvl = g.difficulty, all = mine(g, 1), out = [];
    if (!T.rout) {
      T.b.forEach((B, b) => { const n = ['West', 'East', 'Rear'][b]; out.push(!B.n && B.gone ? `${n} guns: taken` : B.held ? { text: `${n} guns: loaded${B.in ? `, ${B.in} men in, they fire at ${FIRST[lvl]}` : ''}`, bad: true } : { text: `${n} guns: silent ${clock(Math.max(0, B.fired + LOAD[lvl] - g.time))}`, bar: Math.max(0, Math.min(1, (B.fired + LOAD[lvl] - g.time) / LOAD[lvl])) }); });
      out.push({ text: `${T.stand ? 'The line before the tents' : 'Bijapur’s line'}: ${all.filter((u) => u.field && !u.fled).length} men` }); const b = mine(g, 0).filter((u) => u.broke).length; if (b) out.push({ text: `Running from the guns: ${b}. They do not listen yet`, bad: true });
      if (T.volleys && !T.adv && T.b.some((B) => B.n)) out.push(T.crossed >= HELP ? 'All the help from over the river has come' : `Help from over the river: ${T.crossed || 0} of ${HELP} groups`);
      if (!T.volleys && !T.adv) out.push({ text: `Bijapur attacks in ${clock(Math.max(0, ADVANCE[lvl] - g.time))}`, bad: ADVANCE[lvl] - g.time < 40 }); if (T.adv) out.push({ text: 'Their whole line is coming', bad: true });
      if (men(g).length + b >= 28) out.push('At least 14 men must live');
    } else if (!T.town) out.push('Let them go over the river');
    else if (!T.clear) { out.push({ text: `Archers on the wall: ${all.filter((u) => u.wall).length} of ${ONWALL[g.difficulty]}`, bad: true }); out.push({ text: `Marksmen: ${mine(g, 0).filter((u) => u.long || u.type === 'figueiredo').length}` }); }
    else { const n = by(g, 0, DOORWAY, 7).length; out.push({ text: `Men at the gate: ${Math.min(n, ATGATE)} of ${ATGATE}`, bar: Math.min(1, n / ATGATE) }); }
    return out;
  },
  risks: (g) => { const K = mine(g, 0, 'krishnadevaraya')[0]; const n = men(g).length + mine(g, 0).filter((u) => u.broke).length, least = g.task.town ? ATGATE : 14; return [K && alive('Emperor Krishnadevaraya', K), atLeast(n, least, n < least * 2)]; },

  truth: '<b>What happened at Raichur:</b> the guns broke the first line, and the men fled. The emperor had those who ran struck down by his own soldiers. Then he rode in himself, and the battle turned. More than sixteen thousand of his men died, says Nuniz, who did not count the dead of Bijapur; many drowned in the river, women and boys among them. At last he stopped it and said that people were dying who were not to blame. The fort fell twenty days later, after Portuguese shots had cleared the wall. The city was promised safety. There was robbery all the same, says Nuniz, and later some were punished.',
  ending(g) {
    if (g.over === 'victory') return ['Raichur opens its gate', 'The people of Raichur had been promised their houses and their goods. Now the emperor had to make his soldiers keep his word.'];
    if (g.task.end === 'few') return ['Too few are left', 'The battle was won, but too few were left to take a city. Next time: draw the fire of the guns with a few men, not with the whole army.'];
    if (g.task.end === 'wall') return ['The wall has held', 'The archers on the wall had shot down whoever came near. Next time: let the long guns clear the wall first, and keep the horsemen of the fort away from them.'];
    if (g.task.end === 'king') return ['Emperor Krishnadevaraya is wounded and carried away', 'The emperor had ridden in before the guns were silent. An emperor turns a battle when he comes at the right moment, not at the first.'];
    return ['The field belongs to Bijapur', 'The guns had time to load again, and the field belonged to Bijapur. Next time: wait until all the guns have fired, then do not wait at all.'];
  },
};
