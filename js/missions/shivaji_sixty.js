// Shivaji Maharaj, The Crown: Sixty Men, Panhala, the night of 6 March 1673. A few men, four trumpets, and a fort that must believe in an army. Facts and sources: docs/campaigns.md, section 6; the ground: docs/places/panhala1673.md.
import { O, put, raise, clear, mend, mine, clock, say, atLeast, soldiers, health, hero, hunt, station, leave, alive, until } from './kit.js';
import { UNITS } from '../data.js';
import { many, far, know, mapped, ping, go, calm } from './pratap_land.js';
import { begin, tiles, tough, hillstone, homes } from './shivaji_land.js';
import hill from '../lands/panhala1673.js';

const M = hill.marks, FOOT = tiles(M.Foot), TOP = tiles(M.Top), GATE = tiles(M.Gate), INSIDE = tiles(M.Inside), HALL = tiles(M.Fort), OUT = tiles(M.Annaji);
const HAND = 2.6, DAWN = 720; // seconds for the next man on the rock; until morning
const SOUND = 12.5, APART = 9, SIDES = 3, BREATH = 48, MOVE = 5, NARROW = { easy: 30, standard: 24, hard: 15 }; // how far a trumpet frightens; closer together two sound like one; on so many sides it must sound; seconds until they can blow again; so far they must go before the next sound; so many get out of the gate at a time
const dawn = (g) => (g.difficulty === 'easy' ? DAWN + 300 : DAWN); // on Easy the night is longer
const COUNT = { easy: 190, standard: 135, hard: 62 }; // so long after the last trumpet those at the gate stay frightened
const WARY = { easy: 20, standard: 16, hard: 3 }; // seconds a watchman looks before he cries out
// First light at the gate. That those who had run out saw how few had come, turned back and had to be held off until Annaji Datto was up, is ours.
const GATEREST = 45, BACK = [{ t: 0, men: { swordsman: 7, spearman: 4 } }, { t: 48, men: { swordsman: 8, spearman: 5 } }, { t: 100, men: { swordsman: 10, spearman: 7 } }], COMES = 62, BACKS = { easy: 0.6, standard: 0.75, hard: 0.9 }, FIRST = { easy: 12, standard: 10, hard: 8 }; // seconds to gather at the gate; when they come back, and how many (nobody with a gun or a bow: he would shoot in from outside the shut gate, and nobody could get at him); when Annaji Datto's first men are up; how strong each level makes those who come back; how many he brings
const WARDS = [M.Q1, M.Q2, M.Q3, M.Q4, M.Q5, M.Q6], MEN = [{ swordsman: 7, spearman: 5 }, { swordsman: 8, matchlockman: 4 }, { spearman: 9, swordsman: 4 }, { swordsman: 8, matchlockman: 5 }, { spearman: 8, swordsman: 5 }, { swordsman: 8, spearman: 5 }]; // where the soldiers of the fort sleep
const ROUNDS = [[[45, 51], [39, 62], [51, 63]], [[62, 62], [52, 70], [64, 66]], [[37, 58], [36, 68], [44, 66]]]; // three pairs with a lamp, each on its round
const LAMPS = [[27, 74], [34, 74], [49, 60], [43, 53]];
const short = {}, dim = (type) => (short[type] ||= { ...UNITS[type], los: Math.min(UNITS[type].los, 5) });
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const want = (list) => Math.max(2, Math.min(SIDES, list.length)); // so many must stand well for a call
const horns = (g) => mine(g, 0).filter((u) => u.horn && u.up), fresh = (u) => !u.from || far(u, u.from) >= MOVE, good = (list) => list.filter((u) => fresh(u) && !list.some((v) => v !== u && far(u, v) < APART)); // trumpeters who stand by themselves, and not where they sounded last
const lit = (g, u) => g.ents.some((e) => e.lit && !e.dead && far(u, e) < 3.4) || mine(g, 1).some((v) => v.lamp && far(u, v) < 2.6);

// Until the first sound it is shown where nobody should walk: round every guard as far as he sees, and round the sleepers before their houses; only near our own men, so that the ground stays clear.
const dangers = (g) => { const up = mine(g, 0).filter((u) => u.up), by = (p) => up.some((u) => far(u, p) < 17), foes = mine(g, 1); return [...foes.filter((u) => u.is === 'watch' && (u.lamp || u.round === undefined) && by(u)).filter((u, k, l) => l.findIndex((v) => far(u, v) < 2) === k).map((u) => ({ x: u.x, y: u.y, r: u.lamp ? 4.5 : 3, bad: true, name: 'A guard' })), ...WARDS.map((w, k) => { const s = foes.filter((u) => u.ward === k + 1 && u.is === 'sleeps'); if (!s.length) return null; const x = s.reduce((a, u) => a + u.x, 0) / s.length, y = s.reduce((a, u) => a + u.y, 0) / s.length; return { x, y, r: Math.max(...s.map((u) => far(u, { x, y }))) + 1.8, bad: true, name: 'Soldiers asleep' }; }).filter((r) => r && by(r))]; };

export const panhala1673 = {
  places: { FOOT, TOP, GATE, INSIDE, HALL, WARDS: WARDS.map(tiles), good, horns, SOUND }, // for the practice players
  names: ['Marathas', 'Bijapur'], flags: ['maratha', 'bijapur'], nobuild: true, notrain: true, weather: 'fair',
  land: hill.with({ woods: 'hills', starts: [M.Foot, M.Fort], soil: [1.1, 0.87, 0.72], sights: [['well', 40.5, 62.5], ['neem_1', 53.5, 51.5], ['mango_2', 41.5, 57.5], ['peepal_2', 56.5, 64.5], ['haystack', 38.5, 71.5], ['tuft1', 49.4, 65.5], ['shrub', 60.5, 49.5]], keep: () => true }),
  story: 'Before <b>Kondaji Farzand</b> in the dark stood Panhala. Shivaji Maharaj had left this fort by night in 1660 and had wanted it back ever since. Annaji Datto waited in the forest with the main force. Kondaji Farzand took only sixty men with him, and a few trumpets. There were far more soldiers in the fort, but they were asleep, and nobody could count sixty men in the dark. When trumpets sound on every side at once, sixty can seem like thousands. Go up by the steep side.',
  hint: 'Spread your trumpeters around the fort, then sound them where the guards are thickest.',
  truth: '<b>What happened at Panhala:</b> Kondaji Farzand and sixty chosen men climbed the hill in the dark, each helping the next by the hand. At the top they blew their trumpets on different sides and charged. Kondaji Farzand killed the commander, the chief clerk Nagoji Pandit fled, and by day the fort was full of Shivaji Maharaj’s soldiers. Officials were beaten until they showed where money was hidden. Much of this comes from a poem of the time. Another old source says that some soldiers of the fort had agreed to help before. The Maharaj came about ten days later and stayed a month. Bijapur sent its general Bahlol Khan to win the fort back.',

  setup(g) {
    begin(g, { up: 0, hand: 0, seen: 0, blown: 0, n: 0 }); know(g, (x, y) => hill.open(x, y) / 2);
    clear(g, (e) => far(e, HALL) < 7 || far(e, FOOT) < 5 || far(e, TOP) < 4 || far(e, INSIDE) < 5 || WARDS.some((w) => far(e, tiles(w)) < 5) || Math.abs(e.y - O - 77.5) < 2);
    const x0 = Math.round(M.Gate[0]) - 2, y0 = 77; g.addBuilding('gate_x', 1, O + x0, O + y0, true); for (let x = 14; x < 54; x++) if ((x < x0 || x > x0 + 3) && hill.open(x + 0.5, y0 + 0.5) < 1.5 && g.canPlace(1, 'wall', O + x, O + y0, true)) g.addBuilding('wall', 1, O + x, O + y0, true);
    for (const e of g.active) if (e.kind === 'building') { calm(e); e.door = e.type === 'gate_x' ? 1 : 0; }
    const hall = calm(raise(g, 'town', 1, Math.round(HALL.x) - 2, Math.round(HALL.y) - 3)); if (hall) hall.style = 2;
    WARDS.forEach((w, k) => { const p = tiles(w); for (const [dx, dy] of [[-3, -3], [1, -3], [-3, 1]]) { const b = calm(raise(g, 'house', 1, Math.round(p.x) + dx, Math.round(p.y) + dy)); if (b) b.style = 2; } for (const [type, n] of Object.entries(MEN[k])) for (const u of station(put(g, type, 1, p.x + 1, p.y + (type === 'swordsman' ? 1 : 3), many(g, n), 4))) { u.ward = k + 1; u.is = 'sleeps'; } });
    for (const [x, y] of LAMPS) { const b = calm(raise(g, 'beacon', 1, O + x, O + y)); if (b) b.lit = true; }
    ROUNDS.forEach((r, k) => put(g, 'spearman', 1, O + r[0][0], O + r[0][1], 2, 2).forEach((u, n) => { u.round = k; u.leg = 1; u.is = 'watch'; u.lamp = n ? 0 : 1; }));
    for (const u of station(put(g, 'spearman', 1, INSIDE.x + 1, INSIDE.y + 1, many(g, 4), 4))) u.is = 'watch';
    for (const u of station([...put(g, 'killedar', 1, HALL.x + 2, HALL.y + 2), ...put(g, 'guardsman', 1, HALL.x + 2, HALL.y + 3, many(g, 6), 4)])) u.is = 'house';
    put(g, 'kondaji', 0, FOOT.x, FOOT.y); for (const u of put(g, 'trumpeter', 0, FOOT.x, FOOT.y + 1, 4, 4)) u.horn = u.single = 1; put(g, 'mavala', 0, FOOT.x, FOOT.y + 2, 16, 5);
    for (const u of soldiers(g, 0)) { u.maxHp = Math.round(u.maxHp * ({ easy: 1.35, standard: 1.25, hard: 1.35 }[g.difficulty] || 1)); u.hp = u.maxHp; } // sixty chosen men: they hold out longer than other men
    g.task.n = soldiers(g, 1).length; mapped(g); hillstone(g); homes(g, [['storehouse', 40, 49], ['cistern', 54, 67], ['house', 60, 47], ['house', 66, 55]], 1);
  },
  sounds: ['tutari'],
  village: { standard: { war: { men: 4, part: 0.11, more: 0.3, most: 18, camp: 0.17, gift: 1.7, tire: 700 } }, hard: { war: { rest: 270, gap: 230, men: 5, part: 0.12, more: 0.3, most: 19, camp: 0.18, least: 6, gift: 2, tire: 1200 } }, posts: [[124, -9], [94, -33], [157, 27], [76, -51]], /* on the village's side of the rock: left to the ground, two of the camps lay behind the rock, 200 steps away, and men came there one by one */ camp: false, /* nobody of his stands in the plain before the fort has fallen; afterwards he holds camps there (goon.js), and two ways lead down to them: `ways` in js/lands/panhala1673.js */ guard: 0.6, keep: ['trumpeter'], most: 90, comes: 'The night of the climb', near: 'The rock is dark and the fort is going to sleep. It will not be long.', here: 'It is dark enough. To the rock!', raises: { town: ['villager'], barracks: ['mavala'] } },
  night: (g) => (g.task.won ? 0.2 : 0.5),
  lights: (g) => [...g.ents.filter((e) => !e.dead && (e.lit || e.type === 'town')).map((e) => ({ x: e.x, y: e.y, r: e.type === 'beacon' ? 3.6 : 2.6 })), ...mine(g, 1).filter((u) => u.lamp).map((u) => ({ x: u.x, y: u.y, r: 2.4 }))],

  acts: (g) => { const T = g.task; return !T.won && !T.gate && horns(g).length && (horns(g).length >= SIDES || T.up >= 21 || T.alarm || T.calls) && !(g.time < T.blown + BREATH && T.blown) ? [{ key: 'trumpets', label: good(horns(g)).length >= want(horns(g)) ? 'Sound the trumpets' : `Trumpets: ${good(horns(g)).length} of ${want(horns(g))} stand well` }] : []; },
  act(g, key) {
    const T = g.task; if (key !== 'trumpets' || T.won || T.gate || (T.blown && g.time < T.blown + BREATH)) return; const all = horns(g), ok = good(all), apart = all.filter((u) => !all.some((v) => v !== u && far(u, v) < APART)).length >= want(all); if (!all.length) return; let out = NARROW[g.difficulty];
    if (ok.length < want(all)) { if (!(g.time < T.refused + 5)) { T.refused = g.time; say(g, apart ? 'They have heard these trumpets from there before. Walk each one out of his red ring before you sound them.' : 'Two trumpets in one place frighten nobody. Move them apart until their small rings do not touch.', true); for (const u of all) if (!ok.includes(u)) ping(g, u); } return; } // nobody blows a call that cannot work
    T.blown = g.time; T.calls = (T.calls || 0) + 1; all.forEach((u, k) => { ping(g, u); u.from = { x: u.x, y: u.y }; g.events.push({ type: 'horn', x: u.x, y: u.y, call: k, wait: [0, 0.45, 1, 1.5][k % 4] }); });
    const foes = mine(g, 1); T.last = [];
    let ran = 0; for (const u of foes) { if (u.is === 'house') continue; if (ok.some((h) => far(u, h) < SOUND)) { if (u.is === 'out') continue; if (u.is === 'gate') { if (out-- > 0) u.is = 'out'; else continue; } else u.is = 'runs'; u.fled = true; u.order = null; ran++; } else if (u.is === 'sleeps') { u.is = 'wakes'; u.wake = g.time + (g.difficulty === 'hard' ? 12 : 22) + (u.id * 37) % 14; } }
    T.alarm ||= g.time; if (!T.hall) T.hall = g.time + (g.difficulty === 'hard' ? 14 : 24); if (ran) { ping(g, INSIDE); say(g, 'They are running to the gate. They think we are an army.'); if (T.calls < 3) say(g, `Now change places. From the same spot a trumpet frightens nobody twice, and the men need ${BREATH} seconds for breath.`); }
  },

  judge(g) {
    tough(g, 1.1);
    const T = g.task, A = hero(g, 'kondaji', 'Kondaji Farzand'), us = soldiers(g, 0), foes = mine(g, 1), K = mine(g, 1, 'killedar')[0], dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 60; mend(g);
    if (!A) { T.end = 'kondaji'; g.over = 'defeat'; return; }
    const once = (key, text, bad) => { if (!(T.told ??= {})[key]) { T.told[key] = 1; say(g, text, bad); } }, high = us.filter((u) => u.up);
    for (const u of foes) if (u.def.los > 5) u.def = dim(u.type);

    // ---- up the rock, each helping the next by the hand
    const foot = us.filter((u) => !u.up && far(u, FOOT) < 7).sort((a, b) => (b === A) - (a === A) || far(a, FOOT) - far(b, FOOT));
    if (foot.length && g.time > 3) { T.hand += dt; if (T.hand > HAND) { T.hand = 0; const u = foot[0], p = g.map.nearestPassable(Math.floor(TOP.x + T.up % 5 - 2), Math.floor(TOP.y + Math.floor(T.up / 5) % 4)); if (p) { u.x = p[0] + 0.5; u.y = p[1] + 0.5; u.path = null; u.order = null; u.up = 1; T.up++; if (T.up === 1) { ping(g, TOP); say(g, 'Each man gives the next his hand. Help them all up.'); } } } }
    if (T.up >= 21) once('in', 'We are inside. Not a word. Spread the trumpeters, and keep away from the marked guards and from the soldiers asleep before their houses. It is enough if the large rings reach them.');

    // ---- the trumpets: when a trumpeter falls, a man beside him takes the trumpet up
    const lead = horns(g), own = lead.length + us.filter((u) => u.horn && !u.up).length; if (own < 4) { let u = null, at = null, d = g.difficulty === 'hard' ? 22 : 80; for (const p of T.fell || []) for (const v of high) if (!v.horn && !v.def.hero && far(v, p) < d && (own < 2 || g.difficulty === 'hard' || !lead.some((h) => far(h, v) < APART))) { d = far(v, p); u = v; at = p; } if (u) { u.horn = u.single = 1; T.fell.splice(T.fell.indexOf(at), 1); once('horn', 'A man of ours has picked up the trumpet.'); } }
    (T.fell ??= []); for (const [id, p] of Object.entries(T.where || {})) if (!us.some((u) => u.id === +id)) T.fell.push(p); T.where = Object.fromEntries(us.filter((u) => u.horn).map((u) => [u.id, { x: u.x, y: u.y }]));
    const ok = good(lead), heard = (p) => ok.some((h) => far(h, p) < SOUND - 1.5); T.hears = WARDS.filter((w) => heard(tiles(w))).length; if (!T.calls && T.hears >= 4 && ok.length >= SIDES) once('now', T.hears < WARDS.length ? 'Enough houses hear the trumpets. Those outside the rings will wake up and fight: bring them inside too, or sound now.' : 'Trumpets, now! All of you!');
    for (const u of us) if (u.horn && u.order && u.order.auto) g.cmdStop([u]); for (const u of us) if (u.horn) u.scanT = 3; // they do not fight unless told to

    // ---- before the first sound: the watch
    if (!T.alarm) {
      let eye = null, who = null; for (const u of high) { const R = lit(g, u) ? 5 : 2.3, w = foes.find((v) => v.is === 'watch' && far(u, v) < R) || foes.find((v) => v.is === 'sleeps' && far(u, v) < 1.8); if (w) { eye = w; who = u; break; } } T.who = who && who.id;
      T.seen = eye ? T.seen + dt : Math.max(0, T.seen - dt * 0.5); if (eye && g.time > (T.eyed || 0)) { T.eyed = g.time + 14; say(g, 'A guard is looking at this man. Away from him, and out of the light!', true, who); } if (foes.some((u) => u.lastHit && g.time - u.lastHit < 2)) T.cry = (T.cry || 0) + dt; if (T.cry > 4) T.seen = 99;
      if (T.seen > WARY[g.difficulty] && !T.warned) { T.warned = g.time; const p = eye || foes.find((u) => u.lastHit) || HALL; ping(g, p); T.alarm = g.time; T.hall = g.time + (g.difficulty === 'hard' ? 45 : 70); say(g, 'A guard cries out. The nearest houses are waking up! Three trumpeters apart, wherever they are, and sound the trumpets before they can count us!', true); for (const u of foes) if (u.is !== 'house' && (u.is === 'watch' || far(u, p) < (g.difficulty === 'hard' ? 14 : 11))) { u.is = u.is === 'watch' ? 'hunts' : 'wakes'; u.wake = g.time + (g.difficulty === 'hard' ? 5 : 24) + (u.id * 37) % 8; } else if (u.is === 'sleeps') { u.is = 'wakes'; u.wake = g.time + 45 + (u.id * 37) % 25; } }
      for (const u of us) if (u.up || far(u, FOOT) < 7) still(u);
    }

    // ---- what every man of the fort does
    const quiet = g.time - Math.max(T.blown, (g.difficulty !== 'hard' && T.duel) || 0); // without their commander it takes them longer to count us
    for (const u of foes) {
      if ((u.is === 'sleeps' || u.is === 'wakes' || u.is === 'watch') && u.lastHit && g.time - u.lastHit < 2) { u.is = 'hunts'; u.ready = 1; u.order = null; } // whoever is struck strikes back
      if (u.is === 'watch') { if (T.alarm) { u.is = 'hunts'; u.order = null; continue; } u.scanT = 3; if (u.round !== undefined) { const r = ROUNDS[u.round], p = tiles(r[u.leg]); if (far(u, p) < 1.8) u.leg = (u.leg + 1) % r.length; if (!u.order || u.order.t !== 'move') { const q = tiles(r[u.leg]); g.cmdMove([u], q.x, q.y, false); } } else still(u); }
      else if (u.is === 'sleeps') { if (T.alarm && foes.some((v) => v.lastHit && g.time - v.lastHit < 2 && far(u, v) < (T.n ? 11 : 60))) { u.is = 'wakes'; u.wake = g.time + 3 + (u.id * 37) % 7; } else still(u); } // steel is heard far in the night
      else if (u.is === 'wakes') { if (g.time > u.wake) { u.is = 'hunts'; u.order = null; } else still(u); }
      else if (u.is === 'runs') { u.scanT = 3; if (far(u, INSIDE) < 5) { u.is = 'gate'; u.order = null; } else go(g, [u], { x: INSIDE.x + (u.id % 7) - 3, y: INSIDE.y + (u.id % 3) }); }
      else if (u.is === 'gate') { still(u); if (quiet > COUNT[g.difficulty] + (u.id % 4) * ({ easy: 24, standard: 24 }[g.difficulty] || 14)) { /* not all in the same second: first the boldest */ u.is = 'hunts'; u.fled = false; u.ready = 0; u.order = null; once('count', 'Somebody at the gate has counted us! They are coming back. Sound the trumpets again.', true); } }
      else if (u.is === 'out') { T.open ||= g.time; u.scanT = 3; if (far(u, OUT) < 3.5) leave(g, u); else go(g, [u], OUT); }
      else if (u.is === 'house') { if (!T.hall || g.time < T.hall) still(u); else { if (K) once('house', 'The commander has come out with his sword drawn. Send Kondaji Farzand’s swordsmen against him and his guard: trumpeters cannot fight.', true, K); hunt(g, [u], A.up ? A : null, 40); } }
    }
    if (T.open) { once('open', 'They have opened the gate themselves and are running out!'); }
    // whoever has not been frightened first gathers at the hall, and then they come together
    const armed = foes.filter((u) => u.is === 'hunts'), CAMP = { x: HALL.x + 2, y: HALL.y + 5 }; for (const u of armed) if (!u.ready) { const v = us.find((w) => far(u, w) < 5); if (v || (T.rally && g.time > T.rally)) u.ready = 1; else if (far(u, CAMP) > 4) go(g, [u], CAMP); }
    if (armed.some((u) => !u.ready)) T.rally ??= g.time + 14; else T.rally = undefined; hunt(g, armed.filter((u) => u.ready), null);
    if (T.alarm) for (const u of high) if (u.hp < u.maxHp && !u.def.hero && !foes.some((v) => far(u, v) < 8)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.02 * dt);

    // ---- the end
    const inside = foes.filter((u) => u.is !== 'out').length; T.left = inside;
    if (!K && !T.duel) { T.duel = g.time; T.wait = g.time; say(g, 'The commander is beaten. His men have nobody to lead them now.'); for (const u of foes) if (u.is === 'hunts' && (g.difficulty === 'hard' ? u.id % 2 : u.id % 4)) { u.is = 'runs'; u.fled = true; u.order = null; } }
    if (T.gate || (T.duel && inside <= Math.ceil(T.n * 0.16))) {
      if (!T.gate) { T.gate = g.time; T.backs = 0; for (const u of foes) if (u.is !== 'out') { u.is = 'runs'; u.fled = true; u.order = null; } const b = raise(g, 'beacon', 0, Math.round(INSIDE.x) + 3, Math.round(INSIDE.y) - 3); if (b) { b.lit = true; calm(b); } ping(g, INSIDE); say(g, 'The fort is ours, and the signal burns for Annaji Datto. But it is growing light, and those outside can see how few we are. Bring everybody to the gate!'); }
    }
    if (T.gate) {
      const t = g.time - T.gate - GATEREST, w = BACK[T.backs], back = foes.filter((u) => u.is === 'back');
      for (const u of foes) if (!u.is || u.is === 'runs' || u.is === 'gate') u.is = 'out'; // whoever is still inside goes, too
      if (t < 0) { for (const u of us) if (!u.def.hero && u.hp < u.maxHp) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * (g.difficulty === 'hard' ? 0.01 : 0.02) * dt); }
      if (w && t > w.t) { T.backs++; for (const [type, n] of Object.entries(w.men)) for (const u of put(g, type, 1, OUT.x, OUT.y, Math.max(1, Math.round(n * BACKS[g.difficulty])), 4)) u.is = 'back'; ping(g, OUT); say(g, ['They are coming back up the road. Hold the gate until Annaji Datto is here!', 'More of them have found their courage again.', 'Now all of them come at once. This is the last time!'][T.backs - 1], true); return; }
      if (t > COMES && !T.came) { T.came = 1; const list = [...put(g, 'annajidatto', 0, TOP.x, TOP.y), ...put(g, 'mavala', 0, TOP.x, TOP.y + 1, FIRST[g.difficulty], 3)]; for (const u of list) { u.up = 1; g.cmdMove([u], INSIDE.x, INSIDE.y - 3, true); if (u.order) u.order.own = 1; } ping(g, TOP); say(g, 'Annaji Datto has come up by the rock with his first men. The main force is on the road.'); }
      hunt(g, back, null);
      if (!w && !back.length && !T.won) { T.won = g.time; for (const u of foes) { u.fled = true; u.order = null; } for (const e of g.ents) if (!e.dead && (e.type === 'gate_x' || e.type === 'wall')) { g.stand(e, false); e.owner = 0; g.stand(e, true); } say(g, 'They have gone down the hill for good. The main force is at the gate.'); for (const u of put(g, 'mavala', 0, OUT.x, OUT.y + 1, 10, 3)) { u.up = 1; g.cmdMove([u], INSIDE.x, INSIDE.y - 2, false); } }
      else if (T.won && g.time > T.won + 11) { g.over = 'victory'; return; }
      if (us.length < 4) { T.end = 'counted'; g.over = 'defeat'; }
    } else if (us.length < 4) { T.end = 'counted'; g.over = 'defeat'; } else if (g.time > dawn(g)) { T.end = 'dawn'; g.over = 'defeat'; }
  },

  tasks(g) {
    const T = g.task, A = mine(g, 0, 'kondaji')[0], K = mine(g, 1, 'killedar')[0], out = [], list = horns(g), ok = good(list).length, n = (is) => mine(g, 1).filter((u) => u.is === is).length;
    if (T.won) return ['Annaji Datto is coming in'];
    if (T.gate) {
      const t = g.time - T.gate - GATEREST, back = mine(g, 1).filter((u) => u.is === 'back').length; if (t < 0) out.push({ text: `Bring everybody to the gate: ${clock(-t)}`, bar: 1 + t / GATEREST }); else out.push(`Hold the gate: ${back} are in front of it`, T.backs < BACK.length ? `They have come back ${T.backs} of ${BACK.length} times` : 'This is the last time');
      if (!T.came) out.push(`Annaji Datto is up in ${clock(Math.max(0, COMES - t))}`); out.push(`Your men: ${soldiers(g, 0).length}, at least 4 must be left`, { text: `Kondaji Farzand${health(A)}`, bar: A ? A.hp / A.maxHp : 0 }); return out;
    }
    if (T.up < 21) out.push({ text: `They climb by themselves, one after another: ${T.up} of 21 men are up`, bar: T.up / 21 });
    if (T.blown && g.time < T.blown + BREATH) out.push({ text: `The trumpeters draw breath: ${clock(T.blown + BREATH - g.time)}`, bar: (g.time - T.blown) / BREATH });
    if (T.up >= 4) { // the rules in plain words, as long as they are needed
      out.push({ text: `Trumpeters who stand well: ${ok} of ${list.length}, needs ${want(list)}`, bad: ok < want(list) && !!T.calls });
      if (!T.calls) out.push((T.hears || 0) < WARDS.length ? { text: `Groups of houses that hear the trumpets: ${T.hears || 0} of ${WARDS.length}. The others will fight`, bad: (T.hears || 0) < 4 } : `All ${WARDS.length} groups of houses hear the trumpets`, 'A trumpet is heard as far as its large ring. Do not go up to the houses', 'The small rings must not touch: two so near sound like one');
      else if (list.some((u) => !fresh(u))) out.push(`Each walks ${MOVE} steps away from his old spot`); if (T.calls && list.some((u) => list.some((v) => v !== u && far(u, v) < APART))) out.push('The small rings must not touch: two so near sound like one');
    }
    if (T.seen > 0.4 && !T.alarm) out.push({ text: 'A guard is looking this way', bar: Math.min(1, T.seen / WARY[g.difficulty]), bad: true });
    if (T.alarm) out.push(`Soldiers in the fort: ${T.left ?? T.n}, they give up at ${Math.ceil(T.n * 0.16)}`);
    if (T.alarm) out.push(K ? { text: `First defeat the commander${health(K)}: swordsmen at him, Kondaji Farzand behind them. Until then keep the trumpeters back`, bar: K.hp / K.maxHp, bad: true } : 'The commander is beaten');
    const scared = n('gate') + n('runs'); const left = Math.max(0, COUNT[g.difficulty] - (g.time - Math.max(T.blown, (g.difficulty !== 'hard' && T.duel) || 0))); if (scared) out.push({ text: `${scared} in fear at the gate. ${K ? 'Then sound' : 'Sound'} there within ${clock(left)}, or they come back`, bar: left / COUNT[g.difficulty], bad: left < 30 });
    out.push({ text: `Kondaji Farzand${health(A)}`, bar: A ? A.hp / A.maxHp : 0 }); return out;
  },
  risks: (g) => [alive('Kondaji Farzand', mine(g, 0, 'kondaji')[0]), atLeast(soldiers(g, 0).length, 4), !g.task.gate && until('Morning', dawn(g) - g.time, true)],
  // On the ground: round every trumpeter how far he is heard (red: he would frighten nobody now), close round him the room he needs to himself (two that touch are too near: red), and where he sounded last a red ring that he must leave.
  rings: (g) => { const T = g.task, list = horns(g), ok = good(list); if (T.gate && !T.won) return [{ x: INSIDE.x, y: INSIDE.y, r: 5, name: 'Hold the gate' }]; if (T.won || !list.length) return []; return [...list.map((u) => ({ x: u.x, y: u.y, r: SOUND, bad: !!T.calls && !ok.includes(u) })), ...list.map((u) => ({ x: u.x, y: u.y, r: APART / 2, bad: list.some((v) => v !== u && far(u, v) < APART), small: 1 })), ...list.filter((u) => !fresh(u)).map((u) => ({ x: u.from.x, y: u.from.y, r: MOVE, bad: true, small: 1, name: 'Old spot' })), ...mine(g, 0).filter((u) => !T.alarm && T.who === u.id).map((u) => ({ x: u.x, y: u.y, r: 1.6, bad: true, name: 'Seen here' })), ...(T.alarm || T.calls || T.up < 4 ? [] : dangers(g)), ...(!T.alarm && !T.calls && ok.length ? WARDS.map(tiles).filter((p) => !ok.some((h) => far(h, p) < SOUND - 1.5)).map((p) => ({ x: p.x, y: p.y, r: 2.5, bad: true, small: 1, name: 'Not heard here' })) : []), ...(mine(g, 1).some((u) => u.is === 'gate' || u.is === 'runs') ? [{ x: INSIDE.x, y: INSIDE.y, r: 4, name: 'The gate' }] : []), ...mine(g, 1, 'killedar').filter(() => T.alarm).map((u) => ({ x: u.x, y: u.y, r: 1.6, bad: true, name: 'The commander' }))]; },

  ending(g) {
    const T = g.task; if (g.over === 'victory') return ['Panhala is taken', 'When the sun came up, the soldiers of the fort saw how few men had come. By then the gates were taken.'];
    return T.end === 'kondaji' ? ['Kondaji Farzand is wounded and carried away', 'Without him nobody knew the way back to the rock, and Panhala closed its gates again. Next time: keep him behind his men until the commander comes out.'] : T.end === 'dawn' ? ['It grows light', 'By daylight everybody could count the sixty, and Panhala closed its gates again. Next time: sound the trumpets again as soon as the men have breath.'] : ['Too few', 'Somebody inside kept calm and counted the sixty. Panhala closed its gates again. Next time: keep the trumpeters apart and away from the fighting, send the swordsmen against those who come out to fight, and sound the trumpets again before the frightened men can count.'];
  },
};
