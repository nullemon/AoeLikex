// Lachit Borphukan, 1: Itakhuli, the fort above the river at Guwahati, November 1667. Stories: docs/writing/lachit.json (they are spoken: whoever changes one must have it recorded again).
// Facts and sources: docs/campaigns.md, "Lachit Borphukan"; the ground: docs/places/itakhuli.md.
// A night and a morning. By night Bagh Hazarika and eight men with pots climb the river side of the hill and pour water into the six guns: five pots to a gun, and more water only at the bank below.
// Guards with lamps walk their rounds; whoever is looked at for too long wakes the fort. In the morning every gun that is still dry fires at whoever comes near the wall. Ladders go to the eastern wall,
// the land gate is opened from inside, and all this before the ships from down the river land fresh men. Those come by the west gate all the same and have to be beaten back.
// Dry guns do not end the day at once: when they have torn the ranks the army falls back out of their reach and must come again, and the ships do not wait.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, hero, leave, alive, until, health } from './kit.js';
import { far, know, mapped, ping, calm, go } from './pratap_land.js';
import { begin, tiles, ramparts, march } from './shivaji_land.js';
import country from '../lands/itakhuli.js';

const M = country.marks, W = country.plan.wall, CAMP = tiles(M['Sarania camp']), LATASIL = tiles(M.Latasil), LANDING = tiles(M.Landing), HALL = tiles([37.5, 37.5]);
const FOOT = tiles([31.3, 34]), TOP = tiles([35.2, 33.8]), BANK = tiles([30.2, 31.2]); // where they climb, where they stand when they are up, and where the pots are filled
const LADDER = tiles([47, 35.5]), OVER = tiles([43.3, 35.5]), GATE = tiles([45.5, 39]), GATE_IN = tiles([43.2, 39]), WEST = tiles([26.5, 41]), READY = tiles([63, 37]);
const GUNS = [[36.6, 30.8], [39.7, 31.5], [30.8, 37.4], [31, 43.5], [43.4, 34.2], [43.6, 43.8]].map(tiles); // two over the river to the north, two to the west, one over the land gate, one over the town. The number is ours
const ROUNDS = [[[38.4, 31.2], [42.6, 36], [41.5, 43], [36, 43.4]], [[36.5, 39.2], [40.5, 44], [35, 44.2]]]; // two pairs with a lamp
const GROVE = [[34, 30], [34, 31], [34, 32]];
const FIRES = [[38.2, 41.6], [35.4, 41.2]];
const DAWN = 400, POTS = { easy: 3, standard: 3, hard: 5 }, POUR = 8, FILL = 5, RUNG = 4.5, STEP = 1.0, BAR = 6, REACH = 16, AGAIN = 22, SECOND = 35; // seconds of night; pots to a gun; seconds to pour one, to fill one, for one man up the slope, for one man up a ladder, to open the gate; how far a gun reaches
const WARY = { easy: 9, standard: 7, hard: 3.5 }, CRIES = { easy: 4, standard: 3, hard: 2 }, SAILS = 50, LAND = { easy: 200, standard: 170, hard: 105 }, BACK = { easy: 0.6, standard: 0.6, hard: 0.45 }, GIVE = { easy: 0.3, standard: 0.3, hard: 0.25 }, RIDERS = { easy: 0, standard: 2, hard: 3 }, FALL = { easy: 5, standard: 5, hard: 6 }, WAKES = { easy: [0, 4, 40, 85], standard: [0, 4, 32, 70], hard: [0, 4, 26, 56] }, REST = { easy: 13, standard: 12, hard: 8 }; // seconds a guard looks before he cries out; how many cries the fort sleeps through; how long after sunrise the sails are seen, and the ships land; how long a round rests at each corner. FALL: so many men lost to the guns, and the army falls back for AGAIN seconds; WAKES: when the three bodies of the garrison are out of their quarters; SECOND: the second ship after the first
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
export const inFort = (u) => { const x = u.x - O - 0.5, y = u.y - O - 0.5; let c = false; for (let k = 0, j = W.length - 1; k < W.length; j = k++) { const [a, b] = W[k], [p, q] = W[j]; if ((b > y) !== (q > y) && x < a + (p - a) * (y - b) / (q - b)) c = !c; } return c; };
const WET = ['', 'One gun is full of water. It will not speak tomorrow.', 'Two guns are full of water.', 'Three guns are full of water.', 'Four guns are full of water.', 'Five guns are full of water.', 'All six guns are full of water.'];
const DRY = ['', 'One gun is dry and will fire at whoever comes near. Keep the army out of reach until the land gate is open.', 'Two guns are dry and will fire at whoever comes near. Keep the army out of reach until the land gate is open.', 'Three guns are dry and will fire at whoever comes near. Keep the army out of reach until the land gate is open.',
  'Four guns are dry and will fire at whoever comes near. Keep the army out of reach until the land gate is open.', 'Five guns are dry and will fire at whoever comes near. Keep the army out of reach until the land gate is open.', 'All six guns are dry and will fire at whoever comes near. Keep the army out of reach until the land gate is open.'];

const FORCE = { easy: 0.72, standard: 0.9, hard: 1 }, some = (g, n) => Math.max(1, Math.round(n * FORCE[g.difficulty])); // Hard has the same men as Standard and less time: a storm swings on small numbers, seconds are gentler
const TOUGH = { easy: 0.4, standard: 0.5, hard: 1 }; // so much of every wound reaches Lachit Borphukan: a slow hand does not lose the day by one arrow
const landAt = (g) => g.task.landAt || g.task.dawn + LAND[g.difficulty]; // the ships come sooner when the fort has fallen
export const itakhuli = {
  places: { ROUNDS: ROUNDS.map((r) => r.map(tiles)), CAMP, LATASIL, LANDING, HALL, FOOT, TOP, BANK, LADDER, OVER, GATE_IN, WEST_IN: tiles([34.5, 40.8]), READY, GUNS, FIRES: FIRES.map(tiles), REST, POTS, inFort }, // for the practice players
  names: ['Ahoms', 'Mughals'], flags: ['ahom', 'mughal'], nobuild: true, notrain: true, weather: 'fair', most: 80,
  land: country.with({ starts: [M['Sarania camp'], M.Itakhuli], soil: [0.96, 0.94, 0.78], sights: [['well', 36.5, 41.5], ['pots', 62.5, 14.5], ['campfire', 66.5, 16.5], ['campbales', 86.5, 57.5], ['campspears', 81.5, 60.5], ['campfire', 84.5, 61.5], ['haystack', 51.5, 47.5], ['cart', 47.5, 50.5], ['well', 50.5, 44.5]],
    keep: (x, y) => Math.hypot(x - 37, y - 37) < 13 || Math.hypot(x - M['Sarania camp'][0], y - M['Sarania camp'][1]) < 9 || Math.hypot(x - M.Latasil[0], y - M.Latasil[1]) < 6 || Math.hypot(x - 63, y - 37) < 7 }),
  story: '<b>Lachit Borphukan</b> was the Ahom king’s new governor of the west. The king gave him a sword with a golden hilt. When Lachit Borphukan’s father was young he was not a free man, and later he commanded an army. Nearly five years before, the Mughals had made the old king give up Guwahati and send his own daughter to them. Now their guns on the hill of Itakhuli ruled the river. An officer called Bagh Hazarika knew a way up in the dark. All that he needed was water.',
  hint: 'Send a few men up the hill by night to wet the guns, then storm the fort before enemy ships bring help.',
  truth: '<b>What happened in November 1667:</b> the Ahoms took Itakhuli by night, after two months of fighting around Guwahati. Most of the Mughal soldiers in the fort were killed. Assamese chronicles say that the Mughal governor, Firuz Khan, was chased to the Manas river and captured. A Mughal book says that he died fighting. An old chronicle says that spies had poured water into the mouths of the guns. It does not name them. That Bagh Hazarika, a Muslim of Assam, did it is told by tradition, and is argued about today. In December the emperor Aurangzeb heard the news. He gave the task of winning Guwahati back to Raja Ram Singh of Amber, who was in disgrace: Shivaji Maharaj had escaped from Agra while in his care. On the hill of Itakhuli the Sukreswar temple stands today. It was built about 1744, and in 1667 it was not there.',

  setup(g) {
    begin(g, { dawn: DAWN, guns: GUNS.map(() => ({ w: 0, p: 0, h: 0 })), seen: 0, loud: 0, day: 0, open: 0, bar: 0, rung: 0, step: 0, over: 0, first: 0, near: [], fallen: 0, again: 0, told: {} }); know(g, country.open);
    clear(g, (e) => (far(e, HALL) < 15 && far(e, TOP) > 1.8) || far(e, CAMP) < 9 || far(e, LATASIL) < 6 || far(e, READY) < 6 || far(e, FOOT) < 4 || far(e, BANK) < 4 || far(e, LADDER) < 5);
    for (const [x, y] of GROVE) if (g.map.passable(O + x, O + y)) g.addNode('tree', O + x, O + y); // where the Sukreswar temple stands today: trees, and nobody walks or fights there
    ramparts(g, country, 1); for (const e of g.ents) if (e.kind === 'building') { calm(e); if (far(e, GATE) < 3 && e.def.door) e.land = 1; } // nobody hacks at earth and timber: over the wall, or through an open gate
    calm(raise(g, 'barracks', 1, O + 36, O + 36)); /* low roofs, a little away from the wall: a high hall here hid the way up from whoever looks at the hill */ for (const [type, x, y] of [['house', 34, 39], ['house', 41, 43], ['storehouse', 34, 42]]) calm(raise(g, type, 1, O + x, O + y));
    for (const [x, y] of FIRES) { const b = calm(raise(g, 'beacon', 1, Math.floor(O + x), Math.floor(O + y))); if (b) b.lit = true; }
    for (const [x, y] of [[-3, -5], [3, -5], [-5, 0], [5, 1]]) calm(raise(g, 'camp', 0, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y)); calm(raise(g, 'camp', 0, Math.round(LATASIL.x) + 2, Math.round(LATASIL.y) - 3));
    GUNS.forEach((p, k) => { const [u] = put(g, 'fortgun', 1, p.x, p.y); Object.assign(u, { fled: true, firm: 1, gun: k + 1, dir: [1, 1, 5, 5, 3, 3][k] }); }); // fled: it cannot be broken, only wetted or taken
    // the garrison: asleep but for the watch at the gates and two rounds
    const sleep = (wave, type, x, y, n, wide, post) => put(g, type, 1, O + x, O + y, some(g, n), wide).forEach((u, i) => { u.gar = 1; u.firm = 1; u.sleeps = wave; u.day = { x: O + post[0] + (post[2] ? 0 : i % wide), y: O + post[1] + (post[2] ? i * post[2] : Math.floor(i / wide)) }; });
    sleep(1, 'spearman', 41, 35, 7, 3, [42.3, 34.2, 0.9]); sleep(2, 'swordsman', 38.5, 42, 8, 3, [38.5, 41]); sleep(2, 'matchlockman', 39.5, 39.5, 6, 3, [39.5, 39.5]); // the wall, the huts in the yard, and with the faujdar at the hall
    sleep(3, 'guardsman', 40.5, 36.5, 3, 3, [39.8, 36.4]); sleep(3, 'swordsman', 37.4, 39.2, 6, 2, [36, 40]); sleep(3, 'spearman', 36, 44.3, 5, 4, [34, 37]);
    put(g, 'firuzkhan', 1, O + 40.5, O + 38.5).forEach((u) => { u.gar = 1; u.firm = 1; u.sleeps = 3; u.day = { x: u.x, y: u.y }; });
    for (const [x, y] of [[43.4, 38.6], [31, 40.6], [38.6, 43.4]]) put(g, 'spearman', 1, O + x, O + y, 2, 2).forEach((u) => { u.gar = 1; u.firm = 1; u.watch = 1; u.hold = 1; u.post = { x: u.x, y: u.y }; u.day = u.post; });
    ROUNDS.forEach((r, k) => put(g, 'swordsman', 1, O + r[0][0], O + r[0][1], 2, 2).forEach((u, n) => { u.gar = 1; u.firm = 1; u.watch = 1; u.round = k; u.leg = 1; u.lamp = n ? 0 : 1; u.day = { x: O + 38 + k * 2, y: O + 39.5 + n }; }));
    g.task.first = mine(g, 1).filter((u) => u.gar).length;
    // the Ahoms: the band at Latasil, the army at Sarania
    put(g, 'baghhazarika', 0, LATASIL.x - 1, LATASIL.y + 2).forEach((u) => { u.band = 1; u.up = 0; u.pot = 1; }); put(g, 'potbearer', 0, LATASIL.x - 1, LATASIL.y + 3, 8, 4).forEach((u) => { u.band = 1; u.up = 0; u.pot = 1; });
    put(g, 'lachit', 0, CAMP.x, CAMP.y + 1); put(g, 'swordsman', 0, CAMP.x - 3, CAMP.y + 3, 22, 8); put(g, 'spearman', 0, CAMP.x - 3, CAMP.y + 7, 14, 8); put(g, 'archer', 0, CAMP.x - 3, CAMP.y + 10, 14, 8); put(g, 'matchlockman', 0, CAMP.x - 2, CAMP.y + 13, 8, 8);
    mapped(g); g.events.push({ type: 'tour', places: [CAMP, HALL, FOOT, LATASIL], stay: true });
  },
  night: (g) => 0.55 * Math.max(0, Math.min(1, (g.task.dawn - g.time) / (g.task.dawn < DAWN ? 6 : 40))),
  lights: (g) => [...g.ents.filter((e) => !e.dead && e.lit).map((e) => ({ x: e.x, y: e.y, r: 2.6 })), ...mine(g, 1).filter((u) => u.lamp).map((u) => ({ x: u.x, y: u.y, r: 2.4 })), ...mine(g, 0).filter((u) => u.def.hero).map((u) => ({ x: u.x, y: u.y, r: 1.6 })), { x: CAMP.x, y: CAMP.y + 3, r: 5 }],

  judge(g) {
    mend(g); g.players[0].popCap = 80;
    const T = g.task, lvl = g.difficulty, dt = g.time - (T.at ?? g.time), L = hero(g, 'lachit', 'Lachit Borphukan'), end = (why, how) => { T.end = why; g.over = how; }; T.at = g.time;
    const once = (key, text, at, bad) => { if (T.told[key]) return false; T.told[key] = 1; say(g, text, bad); if (at) ping(g, at); return true; };
    const us = soldiers(g, 0), band = us.filter((u) => u.band), army = us.filter((u) => !u.band), all = mine(g, 1), gar = all.filter((u) => u.gar && !u.fled), guns = all.filter((u) => u.gun).sort((a, b) => a.gun - b.gun), inside = us.filter(inFort);
    if (T.won) { for (const u of all) if (!u.gun) { u.fled = true; if (far(u, LANDING) < 6 || g.time > T.won + 30) leave(g, u); else go(g, [u], far(u, WEST) < 4 || !inFort(u) ? LANDING : WEST); } if (g.time > T.won + 5) end('', 'victory'); return; }
    if (!L) return end('lachit', 'defeat');
    if (L.hp < (T.lhp ?? L.hp)) L.hp = T.lhp - (T.lhp - L.hp) * TOUGH[lvl]; T.lhp = L.hp;
    for (const u of mine(g, 0, 'potbearer')) { // a man with a water pot never bleeds and falls like a soldier: struck, he drops the pot and runs. He takes no further part
      if (!u.fled && u.hp < u.maxHp) { u.hp = u.maxHp; u.pot = -1; u.fled = true; u.ran = g.time; if (inFort(u) || u.up) { const q = g.map.nearestPassable(Math.floor(FOOT.x) - 1, Math.floor(FOOT.y)); if (q) { u.x = q[0] + 0.5; u.y = q[1] + 0.5; u.path = null; } } u.up = 0; u.order = null; once('struck', 'A man with a pot is struck. He drops it and runs down the hill.', u, true); }
      if (u.ran) { u.hp = u.maxHp; if (far(u, LATASIL) > 3 && (!u.order || u.order.t !== 'move' || far(u.order, LATASIL) > 3)) g.cmdMove([u], LATASIL.x, LATASIL.y, false); }
    }
    for (const u of mine(g, 0)) if (u.band && u.fled && u.def.hero) { if (once('bagh', 'Bagh Hazarika is wounded and is led away.', u, true)) u.gone = g.time + 4; else if (g.time > u.gone) leave(g, u); }
    if (g.time > 3) once('night', 'Night. The watch fires on the hill are burning low.', HALL);
    if (g.time > 7) once('how', 'Put the men with the pots at the foot of the hill. They climb one by one.', FOOT); if (g.time > 20) once('light', 'The ladders for the army will be ready at first light.'); if (band.some((u) => u.up === 2)) once('tip', 'Send the men with full pots to a gun while the lamp of the round is far away. In the dark nobody sees them. Near a fire or a lamp they are seen.', GUNS[0]);

    // ---- the slope on the river side: one man at a time, up or down
    if (!T.loud && band.some((u) => far(u, FOOT) < 9)) once('slope', 'Bagh Hazarika is on the slope. Nobody in the fort has heard him.');
    for (const u of band) { if (u.up === 1 && (far(u, TOP) > 2.4 || g.time > u.came + 6)) u.up = 2; if (u.up === -1 && (far(u, FOOT) > 3.6 || g.time > u.came + 6)) u.up = 0; }
    T.rung += dt; if (T.rung > RUNG) {
      const first = (list, at) => list.sort((a, b) => (b.type === 'baghhazarika') - (a.type === 'baghhazarika') || far(a, at) - far(b, at))[0], down = first(band.filter((u) => u.up === 2 && far(u, TOP) < 1.6), TOP), up = first(band.filter((u) => u.up === 0 && far(u, FOOT) < 2.6), FOOT), u = down || up;
      if (u) { const to = down ? FOOT : TOP, n = (T.over++) % 6, p = down ? g.map.nearestPassable(Math.floor(to.x - (n % 3)), Math.floor(to.y - 1 + Math.floor(n / 3))) : [0, 1, 2, 3, 4, 5].map((q) => [Math.floor(to.x) + ((n + q) % 3), Math.floor(to.y) + Math.floor(((n + q) % 6) / 3)]).find(([a, b]) => g.map.passable(a, b)); if (p) { u.x = p[0] + 0.5; u.y = p[1] + 0.5; u.path = null; u.order = null; u.up = down ? -1 : 1; u.came = g.time; T.rung = 0; if (!down) once('up', 'The first man is over the wall. Beside a gun that nobody watches, the pots are poured out.', GUNS[0]); } }
    }

    // ---- pots and guns
    const awake = gar.filter((u) => !u.sleeps), full = band.filter((u) => u.pot);
    if (!T.day && !T.loud) for (const u of band) { // an empty pot finds its own way: down the slope, to the water, and back to the foot. Where the full pots go is the player's order
      const idle = !u.order || u.order.t === 'wait'; if (u.pot === 0) u.own = 1;
      if (!u.own || !idle) continue;
      if (u.pot === 0 && u.up === 2 && far(u, TOP) > 1.2) { g.cmdMove([u], TOP.x, TOP.y, false); once('self', 'Men whose pots are empty go down to the water by themselves and come back to the foot of the hill.'); }
      else if (u.pot === 0 && u.up === 0 && far(u, BANK) > 2) g.cmdMove([u], BANK.x + (u.id % 3) * 0.5 - 0.5, BANK.y, false);
      else if (u.pot === 1 && u.up === 0) { if (far(u, FOOT) > 2) g.cmdMove([u], FOOT.x, FOOT.y, false); else u.own = 0; }
      else if (u.pot === 1) u.own = 0;
    }
    for (const u of band) if (u.pot === 0 && far(u, BANK) < 2.8) { u.fill = (u.fill || 0) + dt; if (u.fill > FILL) { u.pot = 1; u.fill = 0; } }
    if (!T.day && band.some((u) => u.pot === 0) && !full.length) once('empty', 'The pots are empty. There is water at the bank below the wall.', BANK);
    let fresh = 0; GUNS.forEach((p, k) => {
      const G = T.guns[k]; if (G.wet || G.taken) return; const watched = awake.some((u) => far(u, p) < 2.8), by = full.filter((u) => far(u, p) < 2.1 && inFort(u));
      if (!T.day && !watched && by.length) { G.p += dt * Math.min(2, by.length); if (G.p >= POUR) { G.p = 0; by[0].pot = 0; G.w++; if (G.w >= POTS[lvl]) { G.wet = 1; fresh++; ping(g, p); } } } else G.p = 0;
      const mine_ = army.filter((u) => far(u, p) < 2.6).length, theirs = gar.some((u) => far(u, p) < 2.8); G.h = mine_ >= 2 && !theirs ? G.h + dt : 0; if (G.h > 3) { G.taken = 1; say(g, 'A gun is taken. It is silent now.'); ping(g, p); }
    });
    const wet = T.guns.filter((G) => G.wet).length, silent = T.guns.filter((G) => G.wet || G.taken).length;
    if (fresh) say(g, WET[wet]);

    // ---- the watch by night
    if (!T.loud) {
      const watch = gar.filter((u) => u.watch), fires = g.ents.filter((e) => e.lit && !e.dead); // a round with its lamp sees two and a half tiles into the dark, the watch at a gate looks outward and sees less, and whoever stands by a fire is seen from afar
      let eye = null; for (const u of us) { if (!inFort(u) && (u.band || far(u, HALL) > 13)) continue; if (!u.band && !T.day && far(u, HALL) < 15) { eye = u; break; } const lit = fires.some((e) => far(u, e) < 3.2), k = (u.type === 'baghhazarika' ? 0.7 : 1) * (u.band ? 1 : 3), w = watch.find((v) => far(u, v) < (lit ? 7 : v.round === undefined ? 1.6 : 2.5) * k); if (w) { eye = w; break; } }
      if (g.time < (T.grace || 0)) eye = null; T.seen = eye ? T.seen + dt : Math.max(0, T.seen - dt * 0.6);
      if (eye && T.seen > 1) once('eye', 'A guard is looking this way. The men must get out of the light.', eye, true);
      if (gar.some((u) => u.lastHit && g.time - u.lastHit < 2)) T.seen = 99; // steel is heard far in the night
      if (T.seen > WARY[lvl] && T.seen < 90 && (T.cries = (T.cries || 0) + 1) <= CRIES[lvl]) { T.seen = 0; T.grace = g.time + 6; say(g, T.cries < CRIES[lvl] ? 'A guard has cried out. The fort stirs in its sleep.' : 'A guard has cried out again. Once more, and the fort is awake.', true); if (eye) ping(g, eye); }
      if (T.seen > WARY[lvl]) { T.loud = g.time; ping(g, HALL); say(g, wet ? 'They have seen your men! The fort is awake. No more water will reach a gun tonight.' : 'They have seen your men! The fort is awake, and every gun is dry.', true); }
      for (const u of watch) if (u.round !== undefined) { const r = ROUNDS[u.round], p = tiles(r[u.leg]); if (far(u, p) < 1.6) { u.rest = (u.rest || 0) + dt; if (u.rest > REST[lvl]) { u.rest = 0; u.leg = (u.leg + 1) % r.length; } } if (!u.rest && (!u.order || u.order.t !== 'move')) { const q = tiles(r[u.leg]); g.cmdMove([u], q.x + (u.lamp ? 0 : 0.8), q.y, false); } u.scanT = 3; } else { if (far(u, u.post) > 2 && !u.order) g.cmdMove([u], u.post.x, u.post.y, false); still(u); }
      for (const u of gar) if (u.sleeps) still(u); for (const u of band) { u.scanT = 3; }
      if (T.day) { const near = army.find((u) => far(u, HALL) < 21); if (near) { T.loud = g.time; ping(g, HALL); say(g, 'Drums on the hill. They have seen the army coming.', true); } } // by day nobody comes near unseen
    }
    if (!T.day && g.time > T.dawn) {
      T.day = 1; say(g, 'Morning. Count the guns that stay silent.'); ping(g, HALL); say(g, 'The ladders are ready. Bring the army to the eastern wall.'); ping(g, LADDER);
      if (silent < GUNS.length) once('dry', DRY[GUNS.length - silent], null, true);
    }
    // ---- awake: to their places, and at whoever is inside
    if (T.loud) {
      for (const u of gar) if (u.sleeps && g.time > T.loud + WAKES[lvl][u.sleeps] + ((u.id * 37) % 100) / 100 * 5) { u.sleeps = 0; u.order = null; } else if (u.sleeps && (us.some((v) => far(v, u) < 2.2) || u.lastHit && g.time - u.lastHit < 2)) { u.sleeps = 0; u.order = null; } else if (u.sleeps) still(u); // nobody is struck in his sleep
      for (const u of gar) {
        if (u.sleeps || u.relief === 1 || u.sally) continue; u.post = u.day; if (u.order && u.order.t === 'attack' && !u.order.auto) continue;
        const t = inside.filter((v) => far(v, u) < (T.open || inside.length >= 10 ? 22 : u.hold ? 6 : 14)).sort((a, b) => far(a, u) - far(b, u))[0];
        if (t) g.cmdAttack([u], t); else if (far(u, u.post) > (u.order && u.order.t === 'attack' ? 9 : 2.2) && (!u.order || u.order.t !== 'move')) g.cmdMove([u], u.post.x, u.post.y, false);
      }
      // the guns that are dry
      for (const u of guns) {
        const G = T.guns[u.gun - 1], t = G.wet || G.taken || g.time < T.loud + 5 || (g.time < T.again && g.time > T.again - AGAIN + 1.5) ? null : army.filter((v) => !inFort(v) && far(v, u) < REACH && far(v, u) > 4.5).sort((a, b) => !!a.def.hero - !!b.def.hero || far(a, u) - far(b, u))[0]; // the ranks first, not the one man in them
        if (!t) { u.order = null; if (G.wet || G.taken) u.cooldown = Math.max(u.cooldown, 1.5); } else if (!u.order || u.order.id !== t.id) { g.cmdAttack([u], t); if (once('fire', 'The dry guns fire from the hill!', u, true)) T.fired = 1; }
      }
      // what the guns cost: after so much the army falls back out of reach, the guns let it go, and it comes again later
      const dry = guns.filter((u) => !T.guns[u.gun - 1].wet && !T.guns[u.gun - 1].taken), under = dry.length && g.time > T.loud + 5 ? army.filter((v) => !inFort(v) && dry.some((u) => far(v, u) < REACH)) : [];
      for (const [id, hp, max] of T.near) { const v = g.byId.get(id); T.fallen += Math.max(0, hp - (v && !v.dead ? v.hp : 0)) / max; } T.near = under.map((v) => [v.id, v.hp, v.maxHp]); // counted in men: wounds too, for the wounded die at the wall
      if (!T.open && T.fallen >= FALL[lvl] && under.length) {
        T.fallen = 0; T.again = g.time + AGAIN; T.near = []; say(g, T.day ? 'The dry guns tear the ranks. The army falls back out of their reach.' : 'The guns fire into the dark, and there are no ladders before first light. The army falls back.', true); ping(g, READY);
        for (const v of under) { v.order = null; g.cmdMove([v], READY.x + ((v.id * 7) % 9) - 4, READY.y + ((v.id * 3) % 7) - 3, false); }
      }
    }

    // ---- ladders at the eastern wall, and the gate from inside
    const foot = T.day && g.time > T.again ? army.filter((u) => !u.in && !u.def.hero && far(u, LADDER) < 2.6 && !inFort(u)) : []; // Lachit Borphukan does not go up a ladder: he comes in by the gate if (foot.length) { once('ladders', 'The ladders stand at the eastern wall.', LADDER); T.loud ||= g.time; }
    T.step += dt; if (T.step > STEP && foot.length && !T.open) {
      foot.sort((a, b) => (a.def.hero ? 2 : a.def.projectile ? 1 : 0) - (b.def.hero ? 2 : b.def.projectile ? 1 : 0) || far(a, LADDER) - far(b, LADDER)); T.step = 0;
      for (const u of foot.slice(0, 3)) { const n = (T.over++) % 9, p = g.map.nearestPassable(Math.floor(OVER.x - (n % 3) * 0.99), Math.floor(OVER.y - 1.5 + Math.floor(n / 3) * 1.5)); if (p && inFort({ x: p[0] + 0.5, y: p[1] + 0.5 })) { u.x = p[0] + 0.5; u.y = p[1] + 0.5; u.path = null; u.order = null; u.in = 1; once('in', 'Men are over the wall. Open the land gate from inside!', GATE_IN); } } // three ladders
    }
    if (!T.open) {
      const by = inside.filter((u) => far(u, GATE_IN) < 3.4).length, held = gar.filter((u) => far(u, GATE_IN) < 3).length; T.bar = by >= 3 && by > held ? T.bar + dt : Math.max(0, T.bar - dt * 0.5);
      if (T.bar > BAR) { T.open = g.time; for (const e of g.ents) if (e.land && !e.dead) { g.stand(e, false); e.owner = 0; g.stand(e, true); } ping(g, GATE); say(g, 'The gate of Itakhuli is open.'); }
    }

    // ---- the ships: they land whether the fort stands or not, and their men come by the west gate
    if (T.day && g.time > landAt(g) - SAILS) once('sails', 'Sails down the river. Ships are bringing them help.', LANDING, true);
    if (!T.landed && T.day && g.time > landAt(g)) {
      if (!T.open && inside.length < 3) return end('ships', 'defeat');
      T.landed = g.time; const men = [...put(g, 'swordsman', 1, LANDING.x, LANDING.y, lvl === 'easy' ? 5 : 7, 4), ...put(g, 'matchlockman', 1, LANDING.x, LANDING.y + 2, lvl === 'easy' ? 3 : 4, 3)];
      for (const u of men) { u.gar = 1; u.relief = 1; u.day = { x: O + 34 + (u.id % 5), y: O + 40 + (u.id % 3) }; } T.ships = men.length; ping(g, LANDING); say(g, 'The ships have landed. Fresh men are marching to the west gate.', true);
    }
    if (T.landed && !T.landed2 && g.time > T.landed + SECOND) {
      T.landed2 = g.time; const men = [...put(g, 'savar', 1, LANDING.x, LANDING.y - 3, RIDERS[lvl], 2), ...put(g, 'spearman', 1, LANDING.x, LANDING.y - 2, 4 - RIDERS[lvl], 2), ...put(g, 'swordsman', 1, LANDING.x, LANDING.y, lvl === 'easy' ? 3 : 4, 4), ...put(g, 'matchlockman', 1, LANDING.x, LANDING.y + 2, 2, 2)];
      for (const u of men) { u.gar = 1; u.relief = 1; u.day = { x: O + 34 + (u.id % 5), y: O + 40 + (u.id % 3) }; } T.ships += men.length; ping(g, LANDING); say(g, 'A second ship lands its men. They follow the first to the west gate.', true);
    }
    for (const u of gar) if (u.relief === 1) { if (inFort(u) || u.leg >= 4) { u.relief = 2; u.firm = 1; u.order = null; } else if (!u.order || u.order.t !== 'attack' || !g.byId.get(u.order.id) || far(u, g.byId.get(u.order.id)) > 7) march(g, [u], [[19, 64], [24.6, 51.8], [26.5, 47], [27, 41], [32, 41]], true); }
    if (T.landed2 && g.time > T.landed2 + (T.fell ? 20 : 45) && !T.back && Math.floor(g.time) % 4 === 0 && Math.floor(g.time - dt) % 4 !== 0) { // help has come: nobody waits behind the wall any more. The men from the ships, and with them whoever still holds the fort, go for the army that is left, so that the day ends one way or the other
      const ours = mine(g, 0).filter((u) => !u.fled && u.type !== 'potbearer'); for (const u of gar) if ((u.relief === 2 || (!u.relief && !u.gun && !T.fell)) && (!u.order || u.order.t !== 'attack') && ours.length) { u.firm = 0; u.sleeps = 0; u.sally = 1; const t = ours.reduce((b, v) => (far(u, v) < far(u, b) ? v : b)); g.cmdMove([u], t.x, t.y, true); }
    }
    const fresh2 = mine(g, 1).filter((u) => u.relief && u.gar && !u.fled), fort = gar.filter((u) => !u.relief);
    if (T.landed2 && !T.back && fresh2.length <= T.ships * BACK[lvl]) { T.back = g.time; for (const u of fresh2) { u.out = 2; u.gar = 0; } say(g, 'The men from the ships turn back to the river.'); ping(g, WEST); }

    // ---- the end
    const K = all.find((u) => u.type === 'firuzkhan'); if (K && K.fled && !T.khan) { T.khan = g.time; say(g, 'Firuz Khan is wounded. He rides for the west gate.'); ping(g, K); }
    if (K && K.fled) { K.scanT = 3; if (far(K, LANDING) < 6 || g.time > T.khan + 40) leave(g, K); else go(g, [K], far(K, WEST) < 4 || !inFort(K) ? LANDING : WEST); }
    T.left = fort.length; if (!T.fell && (T.open || inside.length >= 5) && fort.length <= Math.max(4, T.first * (GIVE[lvl] + (T.khan ? 0.1 : 0)))) {
      T.fell = g.time; for (const u of fort) { u.out = 1; u.gar = 0; } say(g, 'The men of the fort lay down their arms.'); ping(g, HALL); if (!T.landed) T.landAt = Math.min(landAt(g), g.time + 22);
    }
    for (const u of all) if (u.out) { u.fled = true; u.scanT = 3; if (!u.outAt) u.outAt = g.time; if (far(u, LANDING) < 6 || g.time > u.outAt + 45) leave(g, u); else go(g, [u], u.out === 2 || far(u, WEST) < 4 || !inFort(u) ? LANDING : WEST); } // nobody strikes at men who go
    if (T.fell && T.back) { T.won = g.time; return; }
    if (army.length < 7) return end('few', 'defeat');
  },

  acts(g) { const T = g.task; return !T.day && g.time > 25 && T.dawn - g.time > 12 && !soldiers(g, 0).some((u) => u.band && inFort(u)) ? [{ key: 'dawn', label: 'Wait for the morning' }] : []; },
  act(g, key) { const T = g.task; if (key === 'dawn' && !T.day && T.dawn - g.time > 12) T.dawn = g.time + 8; },
  // A click on a wall or a roof of the fort, which nobody can attack, is meant for the ground behind it: the ring whose middle that wall or roof covers, or else the ground just behind it.
  aim(g, u, x, y) {
    const T = g.task, m = g.map, b = !T.aiming && m.inside(Math.floor(x), Math.floor(y)) && g.byId.get(m.occ[m.idx(Math.floor(x), Math.floor(y))]); if (u.owner !== 0 || !b || b.kind !== 'building' || b.owner !== 1 || !b.fled || b.dead || b.x !== x || b.y !== y) return false; // only an order to attack it comes with its very middle
    const h = b.size / 2 + 0.6, covers = (p) => { for (let d = 0; d <= 7; d += 0.25) if (Math.abs(p.x + d - b.x) < h && Math.abs(p.y + d - b.y) < h) return true; return false; };
    const ring = this.rings(g).filter(covers).sort((p, q) => far(p, u) - far(q, u))[0], spot = ring || [1.4, 2.2, 3].map((d) => ({ x: b.x - d, y: b.y - d })).find((p) => m.passable(Math.floor(p.x), Math.floor(p.y)));
    if (!spot) return false; T.aiming = 1; g.cmdMove([u], spot.x + (((u.id * 7) % 5) - 2) * 0.4, spot.y + (((u.id * 3) % 5) - 2) * 0.4, false); T.aiming = 0; return true;
  },
  rings(g) {
    const T = g.task, out = []; if (T.won) return out;
    GUNS.forEach((p, k) => { const G = T.guns[k]; if (!G.wet && !G.taken) out.push({ x: p.x, y: p.y, r: T.day || T.loud ? 1.2 : 2.1, bad: !!T.loud }); });
    if (!T.loud) { out.push({ ...FOOT, r: 2.6 }); if (mine(g, 0).some((u) => u.pot === 0)) out.push({ ...BANK, r: 2.8 }); if (mine(g, 0).some((u) => u.up === 2)) out.push({ ...TOP, r: 1.3 }); }
    if (!T.open && T.day) { out.push({ ...LADDER, r: 2.6 }); if (soldiers(g, 0).some(inFort) && T.loud) out.push({ ...GATE_IN, r: 3.4 }); }
    if (T.landed && !T.back) { const men = mine(g, 1).filter((u) => u.relief && u.gar && !u.fled); if (men.length) out.push({ x: men.reduce((a, u) => a + u.x, 0) / men.length, y: men.reduce((a, u) => a + u.y, 0) / men.length, r: 3.5, bad: true }); } // where the men from the ships are
    return out;
  },
  tasks(g) {
    const T = g.task, lvl = g.difficulty, L = mine(g, 0, 'lachit')[0], silent = T.guns.filter((G) => G.wet || G.taken).length, pots = mine(g, 0, 'potbearer').filter((u) => !u.ran), out = [];
    out.push(T.fell ? { text: 'Take the fort of Itakhuli', done: true } : { text: T.loud ? `Take the fort of Itakhuli: ${T.left ?? T.first} men hold it` : 'Take the fort of Itakhuli', bar: T.loud ? 1 - (T.left ?? T.first) / T.first : 0 });
    out.push(T.told.sails && !T.landed ? { text: `Be inside before enemy ships bring help: ${clock(Math.max(0, landAt(g) - g.time))}`, bad: landAt(g) - g.time < 60 } : T.landed ? { text: `Beat back the men from the ships: ${mine(g, 1).filter((u) => u.relief && u.gar).length}`, bad: !T.back, done: !!T.back } : 'Be inside before enemy ships bring help');
    out.push({ text: `Keep Lachit Borphukan alive${health(L)}`, bar: L ? L.hp / L.maxHp : 0 });
    out.push({ text: `Silent guns: ${silent} of ${GUNS.length}`, bar: silent / GUNS.length, bad: !!T.day && silent < 3 });
    if (!T.day) { if (!T.loud) { const G = T.guns.find((q) => q.w && !q.wet); out.push(`Pots: ${pots.filter((u) => u.pot).length} full, ${pots.filter((u) => !u.pot).length} empty${G ? `. In the gun: ${G.w} of ${POTS[g.difficulty]}` : ''}`); if (T.seen > 0.5) out.push({ text: 'A guard is looking', bar: Math.min(1, T.seen / WARY[lvl]), bad: true }); if (T.cries) out.push({ text: `Cries of the watch: ${T.cries} of ${CRIES[lvl] + 1}`, bad: true }); } out.push(`Morning in ${clock(Math.max(0, T.dawn - g.time))}`); }
    else if (!T.open) out.push(soldiers(g, 0).some(inFort) ? { text: 'Open the land gate from inside', bar: T.bar / BAR } : 'Ladders to the eastern wall');
    return out;
  },
  risks: (g) => { const T = g.task, lvl = g.difficulty; return [alive('Lachit Borphukan', mine(g, 0, 'lachit')[0]), !T.landed && until('Ships', landAt(g) - g.time)]; },

  ending(g) {
    if (g.over === 'victory') return ['Itakhuli is taken', 'Itakhuli was taken, and with it the river. The people of Guwahati could go home.'];
    if (g.task.end === 'few' && g.task.guns.filter((G) => G.wet || G.taken).length > 3) return ['Too few are left', 'Most of the guns were silent, but too many men fell at the walls. Bring the ladders to one place, go over the wall together, and open the gate from inside.'];
    return { lachit: ['Lachit Borphukan is wounded', 'Lachit Borphukan was wounded, and his guard carried him from the field. The army went back to its camp. Keep him away from the wall until the gate is open.'], ships: ['The ships have come', 'Fresh men came up from the landing before anybody was over the wall. Send the ladders at first light.'] }[g.task.end] || ['The guns still fire', 'The guns of Itakhuli still ruled the river. Bring more water next time, and come by night.'];
  },
};
