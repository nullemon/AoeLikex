// Shivaji Maharaj, The Crown: Salher, early 1672. Two armies that must come together below a hungry fort. Facts and sources: docs/campaigns.md, section 6; the ground: docs/places/salher.md.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, led, health, hero, station, leave, alive } from './kit.js';
import { far, know, ping, go, near, calm } from './pratap_land.js';
import { begin, tiles, tough, hillstone, homes } from './shivaji_land.js';
import valley from '../lands/salher.js';

const M = valley.marks, CAMP = tiles(M.Camp), WEST = tiles(M.West), EAST = tiles(M.East), FAR = tiles(M.Far), FORT = tiles(M.Fort), PATH = tiles(M.Path), LINES = [[-8, 7], [8, 8], [-8, -8]].map(([x, y]) => ({ x: CAMP.x + x, y: CAMP.y + y })); // the horse lines on three sides of the camp: west, south, north; each body of riders is drawn away by itself
const RING = 13, RIDERS = 8, FOOT = 10, TOGETHER = { easy: 150, standard: 110, hard: 60 }; // how far from its middle one is at the camp; so many of each army count as having come, and within so many seconds of each other
const CHASE = { easy: 27, standard: 30, hard: 36 }, GALLOP = { easy: 45, standard: 55, hard: 110 }; // so many tiles from the camp, and their horses can do no more; nor can they after so many seconds of galloping: every chase ends
const FOOD = { easy: 1260, standard: 1080, hard: 840 }, REST = { easy: 270, standard: 210, hard: 115 }, FORCE = { easy: 0.58, standard: 0.68, hard: 0.84 }, lot = (g, n) => Math.max(1, Math.round(n * FORCE[g.difficulty])); // seconds until the fort is hungry; how long they rest
const LOADING = 250, RICE = 6, ENOUGH = 4, GATE = { x: M.Gate[0] + O, y: M.Gate[1] + O + 3.5 }; // seconds until the rice of the camp is on the carts; so many carts, so many must come to the gate
const SOUTH = tiles(M.South), AGAIN = [{ t: 18, from: SOUTH, men: { mughalhorse: 9, spearman: 6 } }, { t: 70, from: FAR, men: { mughalhorse: 12 } }, { t: 122, from: SOUTH, men: { mughalhorse: 8, mughalbow: 5 } }, { t: 172, from: FAR, men: { mughalhorse: 9, spearman: 5 } }, { t: 216, from: SOUTH, men: { mughalhorse: 6, spearman: 4 } }, { t: 217, from: FAR, men: { mughalhorse: 6, mughalbow: 3 } }]; // the beaten gather once more, at the end on two sides at once
const TENTS = [[-3, -8], [2, -8], [7, -6], [8, 0], [7, 6], [1, 8], [-8, -3], [-1, -3]];
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const rides = (u) => u.def.cls === 'cav', centre = (list) => ({ x: list.reduce((a, u) => a + u.x, 0) / list.length, y: list.reduce((a, u) => a + u.y, 0) / list.length });

export const salher = {
  places: { PATH, CAMP, WEST, EAST, FAR, RING }, // for the practice players
  names: ['Marathas', 'Mughals'], flags: ['maratha', 'mughal'], nobuild: true, notrain: true, weather: 'fair',
  village: { standard: { war: { tire: 700 } }, hard: { war: { camp: 0.28, least: 9, part: 0.18, most: 26, gap: 200 } }, /* with camps that can be reached the war may be a little stiffer than GENTLER in goon.js */ posts: [[48, 92], [13, 145], [76, 100]], /* the camps of the war afterwards. Left to the ground, the near one lay behind the main one, and every man on his way to it walked past the main camp's guard, one after the other */ at: [55, 98], /* a fixed place: left to chance it stood beside the tents of the enemy on Hard */ guard: 0.55, field: [28, 87], /* beside Prataprao Gujar: the middle between the two armies lies in the enemy's camp */ most: 100, heed: true, foe: 'Ikhlas Khan', raises: { town: ['villager'], barracks: ['mavala'], range: ['archer'], stable: ['marathahorse'] } },
  land: valley.with({ woods: 'hills', starts: [M.West, M.Camp], keep: (x, y) => Math.hypot(x - M.Camp[0], y - M.Camp[1]) > 11 && Math.hypot(x - M.West[0], y - M.West[1]) > 6 }),
  story: 'Salher was the highest hill fort of Shivaji Maharaj, and a large army of the emperor lay around it. Food was running short inside. The Maharaj had written to two men. Both of them were on the way. <b>Prataprao Gujar</b> was bringing the horsemen, and <b>Moropant Pingle</b>, who was the Maharaj’s first minister as well as a soldier, was bringing the foot soldiers. Neither was strong enough alone. Ikhlas Khan’s riders were brave and quick to give chase. Let Prataprao turn away. Then come together at the camp, both at the same moment.',
  hint: 'Gather, build and train soldiers first. Let Prataprao Gujar draw the enemy riders away, then strike the camp with both armies at once.',
  truth: '<b>What happened at Salher:</b> the army around the fort was beaten at the end of January or in early February 1672. Ikhlas Khan was wounded and captured with about thirty officers. The Rajput chief Amar Singh Chandawat died on his side, and Suryaji Kakde, a friend of Shivaji Maharaj’s youth, on the other. The oldest chronicle says that the captured leaders were sent home with horses and robes. It counts 10,000 dead on both sides together; other books give other figures, and none can be trusted. That Prataprao pretended to flee is told by later Maratha writers. Soon the neighbouring fort of Mulher fell too.',

  setup(g) {
    begin(g, { food: 100, H: LINES.map(() => ({ is: 'camp' })), rode: 0, foot: 0, held: 0 }); know(g, (x, y) => valley.open(x, y) / 2);
    clear(g, (e) => far(e, CAMP) < 12 || far(e, WEST) < 6 || far(e, EAST) < 4.5 || far(e, FORT) < 7 || far(e, PATH) < 6);
    // the wall across the ridge, with the gate of the fort; the rest is rock
    const gy = Math.round(M.Gate[1]) + 1; clear(g, (e) => (Math.abs(e.y - O - gy) < 2 && Math.abs(e.x - O - M.Gate[0]) < 9) || Math.hypot(e.x - O - M.Gate[0] - 1, e.y - O - gy - 3) < 4.5);
    if (g.canPlace(0, 'gate_x', O + Math.round(M.Gate[0]) - 2, O + gy, true)) g.addBuilding('gate_x', 0, O + Math.round(M.Gate[0]) - 2, O + gy, true); for (const d of [-1, 1]) for (let k = 0; k < 9; k++) { const x = Math.round(M.Gate[0]) + (d < 0 ? -3 - k : 2 + k); if (valley.open(x + 0.5, gy + 0.5) > 0.6 || !g.canPlace(0, 'wall', O + x, O + gy, true)) break; g.addBuilding('wall', 0, O + x, O + gy, true); } // on both sides as far as the rock
    for (const e of g.active) if (e.kind === 'building') calm(e); const at = [Math.round(FORT.x), Math.round(FORT.y)]; const hall = calm(raise(g, 'town', 0, at[0] - 2, at[1] - 3)); if (hall) hall.style = 2; const store = calm(raise(g, 'storehouse', 0, at[0] - 4, at[1] + 2)); if (store) store.style = 2;
    for (const [x, y] of TENTS) calm(raise(g, 'camp', 1, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y));

    const lead = (list, band) => { for (const u of list) u.band = band; return list; };
    lead([...put(g, 'prataprao', 0, WEST.x, WEST.y), ...put(g, 'marathahorse', 0, WEST.x, WEST.y + 1, 26, 6)], 1);
    lead([...put(g, 'moropant', 0, EAST.x, EAST.y), ...put(g, 'suryajikakde', 0, EAST.x + 1, EAST.y), ...put(g, 'mavala', 0, EAST.x, EAST.y + 1, 26, 6), ...put(g, 'archer', 0, EAST.x + 2, EAST.y - 3, 10, 5)], 2);
    for (const u of put(g, 'archer', 0, M.Gate[0] + O, O + gy - 3, 5, 5)) { u.keeps = 1; u.fled = true; } // the watch of the fort
    LINES.forEach((L, k) => { for (const u of [...(k ? [] : put(g, 'ikhlaskhan', 1, L.x, L.y)), ...put(g, 'mughalhorse', 1, L.x, L.y + 1, lot(g, 12), 4)]) u.horse = k + 1; });
    station([...put(g, 'guardsman', 1, CAMP.x + 3, CAMP.y + 3, lot(g, 11), 5), ...put(g, 'spearman', 1, CAMP.x + 4, CAMP.y - 4, lot(g, 12), 5), ...put(g, 'matchlockman', 1, CAMP.x - 4, CAMP.y - 6, lot(g, 12), 5), ...put(g, 'camelgun', 1, CAMP.x, CAMP.y, 3, 3)]);
    for (const u of mine(g, 0)) if (u.def.hero) { u.maxHp = Math.round(u.maxHp * 1.9); u.hp = u.maxHp; }
    // the post that shuts the path up to the gate; in the fort a few hungry men wait for it to fall
    for (const [x, y] of [[-4, 1], [2, 4], [-3, 5]]) calm(raise(g, 'camp', 1, Math.round(PATH.x) + x, Math.round(PATH.y) + y));
    for (const u of station([...put(g, 'spearman', 1, PATH.x + 1, PATH.y + 2, lot(g, 10), 5), ...put(g, 'matchlockman', 1, PATH.x, PATH.y, lot(g, 10), 5), ...put(g, 'guardsman', 1, PATH.x + 2, PATH.y, lot(g, 5), 5)])) u.below = 1;
    for (const u of put(g, 'mavala', 0, M.Gate[0] + O, O + gy - 5, 12, 6)) { u.keeps = 2; u.fled = true; }
    g.task.n = soldiers(g, 1).filter((u) => u.horse).length; hillstone(g); homes(g, [['house', 34, 43], ['cistern', 37, 42]]);
  },

  judge(g) {
    tough(g, 1.06);
    const T = g.task, P = hero(g, 'prataprao', 'Prataprao Gujar'), Q = hero(g, 'moropant', 'Moropant Pingle'), us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 80; mend(g);
    if (!P || !Q) { T.end = P ? 'moropant' : 'prataprao'; g.over = 'defeat'; return; }
    const once = (key, text, bad) => { if (!(T.told ??= {})[key]) { T.told[key] = 1; say(g, text, bad); } };
    const riders = us.filter(rides), foot = us.filter((u) => !rides(u)), horse = foes.filter((u) => u.horse), post = foes.filter((u) => u.below && !u.runs), guard = foes.filter((u) => !u.horse && !u.below && !u.again), bodies = T.H.map((h, k) => { const list = horse.filter((u) => u.horse === k + 1); return { h, k, list, C: list.length ? centre(list) : CAMP }; }).filter((b) => b.list.length);
    if (g.time > 3) once('smoke', 'From the wall: smoke in the west. Our riders are coming!'); if (g.time > 14) once('turn', 'Let Prataprao Gujar ride up, strike, and turn away.');
    if (!mine(g, 0, 'suryajikakde').length) once('kakde', guard.some((u) => u.type === 'camelgun') ? 'Suryaji Kakde is wounded and carried away. The guns on the camels are still firing.' : 'Suryaji Kakde is wounded and carried away.', true);
    for (const u of riders) if (far(u, WEST) < 8 && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 6) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.03 * dt); // fresh horses wait there

    // ---- both armies at the camp at the same moment
    const near1 = riders.filter((u) => far(u, CAMP) < RING).length >= RIDERS, near2 = foot.filter((u) => far(u, CAMP) < RING).length >= FOOT, gone = bodies.every((b) => far(b.C, CAMP) > RING + 5);
    if (near1 && gone) T.rode = g.time; if (near2) T.foot = g.time; if (near2 && !T.hit) T.hit = g.time;
    if (!T.shock && T.rode && T.foot && Math.abs(T.rode - T.foot) < TOGETHER[g.difficulty] && (near1 || near2) && gone) {
      T.shock = g.time; ping(g, CAMP); say(g, 'Now, both together!'); guard.forEach((u, k) => { u.hp = Math.max(1, Math.round(u.hp * 0.62)); if (k % 3 === 0 && u.type !== 'camelgun') u.runs = 1; }); for (const u of us) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.15);
    }

    // ---- the emperor's horse: it cannot see anybody run away
    const hunters = (list, prey, reach) => { for (const u of list) { if (u.order && u.order.t === 'attack' && !g.byId.get(u.order.id)?.dead && far(u, g.byId.get(u.order.id) || u) < reach) continue; const t = prey.filter((v) => far(u, v) < reach).sort((a, b) => far(u, a) - far(u, b))[0]; if (t) g.cmdAttack([u], t); else if (prey.length) { const v = prey.reduce((a, b) => (far(u, b) < far(u, a) ? b : a)); go(g, [u], v); } } };
    T.H.forEach((h, k) => { if (!horse.some((u) => u.horse === k + 1)) h.is = 'gone'; }); // nobody is left of them
    for (const { h, k, list, C } of bodies) {
      const away = far(C, CAMP), L = LINES[k];
      if (h.is === 'camp') {
        const seen = riders.filter((u) => far(u, L) < 11);
        if (near2 || (T.shock && us.some((u) => far(u, L) < 11))) { h.is = 'fight'; once('early', 'Ikhlas Khan’s riders are still in the camp, and they charge at our foot soldiers!', true); }
        else if (seen.length > 3 || (seen.length && list.some((u) => u.lastHit && g.time - u.lastHit < 3))) { h.is = 'chase'; h.lost = 0; h.since = g.time; ping(g, L); for (const u of list) u.order = null; }
        else for (const u of list) if (far(u, L) > 6) go(g, [u], L); else still(u);
      } else if (h.is === 'chase') {
        const close = riders.filter((u) => far(u, C) < 26); if (away > 14) once('follow', 'They are following. Let them come far.');
        if (close.length) { h.lost = 0; hunters(list, close, 9); } else h.lost ||= g.time;
        const spent = away > CHASE[g.difficulty] || (away > RING + 5 && g.time > h.since + GALLOP[g.difficulty]);
        if (!spent && g.time > h.since + GALLOP[g.difficulty] * 1.7) h.is = 'back'; // they never came far from their tents
        else if (spent || (h.lost && g.time > h.lost + 6)) {
          h.is = 'rest'; h.until = g.time + (spent ? REST[g.difficulty] : 8); for (const u of list) { u.order = null; u.path = null; }
          if (spent) { ping(g, C); if (bodies.some((b) => b.h.is === 'camp')) once('one', 'These horses are tired. But other riders still stand in the camp.'); }
        } else if (T.hit && g.time > T.hit + (g.difficulty === 'hard' ? 14 : 30) && away > 6) h.is = 'back';
      } else if (h.is === 'rest') {
        for (const u of list) { const t = riders.find((v) => far(u, v) < 3); if (t && u.lastHit && g.time - u.lastHit < 3) g.cmdAttack([u], t); else still(u); }
        if (T.hit) h.until = Math.min(h.until, T.hit + (g.difficulty === 'hard' ? 40 : 70) + 12 * k); // they see the smoke of the camp
        if (g.time > h.until) { h.is = 'back'; if (away > RING) once('back' + k + Math.floor(g.time / 60), k ? 'Tired riders are coming back to the camp!' : 'Ikhlas Khan turns round. He is riding back to the camp!', true); }
      } else if (h.is === 'back') { for (const u of list) { if (u.order && u.order.t === 'wait') u.order = null; if (u.order?.t !== 'attack' || !u.lastHit || g.time - u.lastHit > 4) go(g, [u], L); } if (far(C, L) < 6) h.is = us.some((u) => far(u, CAMP) < 17) ? 'fight' : 'camp'; }
      else { hunters(list, us, 13); if (!us.some((u) => far(u, CAMP) < 24)) h.is = 'back'; }
    }
    if (gone && bodies.length) once('trees', 'Moropant Pingle’s foot soldiers are in the trees. The camp is almost empty.');
    const K = mine(g, 1, 'ikhlaskhan')[0]; if (K && K.fled && !T.taken) { T.taken = 1; ping(g, K); say(g, 'Ikhlas Khan is taken. Treat him with respect.'); horse.forEach((u, k) => { if (k % 2) u.runs = 1; }); }
    if (K && K.fled) still(K);

    // ---- the camp
    const OUT = tiles(M.South); for (const u of foes) if (u.runs) { u.scanT = 3; if (far(u, OUT) < 5) leave(g, u); else go(g, [u], OUT); }
    for (const u of [...guard, ...post]) { if (u.runs) continue; const home = u.below ? PATH : CAMP; const t = us.filter((v) => far(u, v) < u.def.range + (T.hit ? 9 : 5) && far(v, home) < RING + 4).sort((a, b) => far(u, a) - far(u, b))[0]; if (t) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } else if (far(u, u.post) > 3) { if (!u.order || u.order.t !== 'move') g.cmdMove([u], u.post.x, u.post.y, false); } }
    const inCamp = foes.filter((u) => !u.runs && far(u, CAMP) < RING), ours = near(g, 0, CAMP, 10).filter((u) => !u.keeps);
    T.held = ours.length >= 8 && inCamp.length <= 2 ? T.held + dt : 0; const slow = !led(g) && g.time > 240; if (slow) once('nobody', 'From the wall: we see nobody coming to help us. The rice goes fast now!', true);
    T.food = Math.max(0, T.food - (100 / FOOD[g.difficulty]) * dt * (slow ? 2 : 1));
    if (T.food < 40) once('food', 'From the wall: we have eaten the last of the rice. Make haste!', true);
    if (!T.won && T.held > 8 && horse.filter((u) => !u.runs).length < T.n * 0.45) { T.won = g.time; ping(g, PATH); say(g, 'The camp is ours! Load the rice for the hungry fort, and hold the place.'); for (const u of horse) if (!u.fled) { u.horse = 0; u.below = 1; u.post = { x: PATH.x + 3, y: PATH.y + 4 }; u.order = null; } }
    if (T.won && !T.path) { // the second half: rice for the fort is loaded, and the beaten come back for their camp
      const wave = AGAIN[T.wave ||= 0]; T.load = Math.min(1, (T.load || 0) + (ours.length >= 8 && inCamp.length < 8 ? dt / LOADING : 0));
      for (const u of ours) if (u.hp < u.maxHp && g.time - (u.lastHit || -99) > 5) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.02 * dt); // water, food and rest in the taken camp
      if (wave && g.time > T.won + wave.t) { T.wave++; ping(g, wave.from); if (T.wave < 6) say(g, T.wave === 1 ? 'The riders who fled have gathered again. They want their camp back!' : T.wave === 5 ? 'They are coming from two sides!' : 'They are coming once more. Hold the camp!', true); for (const [type, n] of Object.entries(wave.men)) for (const u of put(g, type, 1, wave.from.x, wave.from.y, lot(g, n), 5)) { u.again = 1; u.hp = Math.round(u.maxHp * 0.75); } }
      if (T.load >= 1 && T.wave >= AGAIN.length && inCamp.length < 4) { T.path = g.time; ping(g, PATH); say(g, 'The rice is on the carts. Now open the path to the gate!'); put(g, 'packload', 0, CAMP.x - 5, CAMP.y + 5, RICE, 2).forEach((u) => Object.assign(u, { fled: true, rice: 1 })); }
    }
    for (const u of foes) if (u.again) { const t = us.filter((v) => far(u, v) < 9).sort((a, b) => far(u, a) - far(u, b))[0]; if (t) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } else go(g, [u], CAMP); }
    if (T.path && !T.out && us.some((u) => far(u, PATH) < 14)) { T.out = g.time; say(g, 'The men of Salher are coming down to help!'); for (const u of mine(g, 0)) if (u.keeps === 2) { u.fled = false; u.keeps = 0; u.band = 3; g.cmdMove([u], PATH.x, PATH.y - 3, false); } }
    if (T.path) { // the carts go by themselves; with an enemy near they stand
      if (post.length <= 2 && !T.free) { T.free = 1; for (const u of post) u.runs = 1; say(g, 'The path is open. Bring the rice up to the gate!'); }
      for (const u of mine(g, 0, 'packload')) { if (far(u, GATE) < 2.6) { leave(g, u); T.home = (T.home || 0) + 1; T.food = Math.min(100, T.food + 12); continue; } if (!T.free && far(u, PATH) < 17 || foes.some((v) => !v.runs && !v.fled && far(u, v) < 6)) { if (u.order) g.cmdStop([u]); } else go(g, [u], GATE); }
      if (T.home >= ENOUGH) { g.over = 'victory'; return; }
    }
    if (T.food <= 0) { T.end = 'hunger'; g.over = 'defeat'; } else if (us.length < 12) { T.end = 'beaten'; g.over = 'defeat'; }
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'prataprao')[0], Q = mine(g, 0, 'moropant')[0], left = soldiers(g, 1).filter((u) => !u.runs && !u.below && (u.horse || far(u, CAMP) < RING + 4)).length;
    const H = T.H.filter((h, k) => soldiers(g, 1).some((u) => u.horse === k + 1)), n = (...is) => H.filter((h) => is.includes(h.is)).length, tired = H.filter((h) => h.is === 'rest').map((h) => h.until - g.time);
    const men = [{ text: 'Food in Salher', bar: T.food / 100 }, { text: `Prataprao Gujar${health(P)}`, bar: P ? P.hp / P.maxHp : 0 }, { text: `Moropant Pingle${health(Q)}`, bar: Q ? Q.hp / Q.maxHp : 0 }];
    if (T.path) return [T.free ? `Rice at the gate: ${T.home || 0} of ${ENOUGH} carts` : `Open the path. Enemies left: ${soldiers(g, 1).filter((u) => u.below && !u.runs).length}`, ...men];
    if (T.won) return [{ text: 'Hold the camp: loading rice', bar: T.load || 0 }, ...men];
    return [`Enemies at the camp: ${left}`, ...[n('camp', 'fight') && `Riders in the camp: ${n('camp', 'fight')} of 3`, n('chase') && `Riders following Prataprao Gujar: ${n('chase')} of 3. Their horses tire in ${clock(Math.max(0, Math.min(...H.filter((h) => h.is === 'chase').map((h) => (h.since || 0) + GALLOP[g.difficulty] - g.time))))}`, tired.length && `Tired riders: ${tired.length} (${clock(Math.max(0, Math.min(...tired)))})`, n('back') && `Riders coming back: ${n('back')} of 3`].filter(Boolean), T.shock ? 'Both armies struck together' : 'Strike with both armies at once', ...men];
  },
  risks: (g) => [{ text: `Food in Salher ${Math.ceil(g.task.food)}%`, bad: g.task.food < 30 }, alive('Prataprao Gujar', mine(g, 0, 'prataprao')[0]), alive('Moropant Pingle', mine(g, 0, 'moropant')[0])],
  rings: (g) => (g.task.path ? [{ x: PATH.x, y: PATH.y, r: 9, name: 'Path to the fort', bad: !g.task.free }] : [{ x: CAMP.x, y: CAMP.y, r: RING, name: 'His camp', bad: !g.task.won }]),

  ending(g) {
    const T = g.task; if (g.over === 'victory') return ['The gates of Salher open', 'The two armies met in the middle of the camp, and the gates of Salher opened. The emperor’s great camp was taken.'];
    return { prataprao: ['Prataprao Gujar is wounded and carried away', 'His riders scattered over the hills, and nobody drew the enemy away any more.'], moropant: ['Moropant Pingle is wounded and carried away', 'His men carried him back into the trees. The fort waited in vain.'] }[T.end] || ['Each alone', 'The two armies came one after the other, and each was beaten alone. There was no more food in Salher.'];
  },
};
