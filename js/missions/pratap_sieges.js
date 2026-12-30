// Three chapters of Maharana Pratap: Chittor (1), Kumbhalgarh (5) and The Last Hunt (7). Facts and sources: docs/campaigns.md, section 5. The others are in pratap.js.
// In all of them people without arms (masons, families, drivers) are never a target, and oxen run off unharmed.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave, fort, inside, hold, retreat, alive, atLeast, manned, unmanned } from './kit.js';
import plateau from '../lands/chittor.js';
import ridges from '../lands/kumbhalgarh.js';
import forest from '../lands/lasthunt.js';
import { force, calm, groves, many, far, spot, slant, NAMES, FLAGS, off, begin, know, mapped, cheer, wounded, ping, near, go } from './pratap_land.js';

// Day and night follow one another: { n: which day, from 0, dark, t: seconds since this day or night began, left: seconds until it ends }
const sun = (g, DAY, NIGHT) => { const c = DAY + NIGHT, n = Math.floor(g.time / c), t = g.time - n * c; return t < DAY ? { n, dark: false, t, left: DAY - t } : { n, dark: true, t: t - DAY, left: c - t }; };
const dusk = (g, DAY, NIGHT) => { const s = sun(g, DAY, NIGHT); return s.dark ? Math.min(1, s.t / 6, s.left / 5) : 0; }; // how dark the sky is
// A wall that follows the ground. rows: from y to y, from x to x, all that lies inside it; doors: gates in it or before it, four tiles wide. Gives every tile of the wall
const isIn = (rows) => (x, y) => rows.some(([a, b, c, d]) => y >= a && y < b + 1 && x >= c && x < d + 1);
const ringOf = (rows, doors) => { const inn = isIn(rows), out = []; for (let y = rows[0][0]; y <= rows[rows.length - 1][1]; y++) for (let x = 20; x < 90; x++) if (inn(x, y) && [-1, 0, 1].some((a) => [-1, 0, 1].some((b) => !inn(x + a, y + b))) && !doors.some(([t, i, j]) => (t === 'gate_x' ? y === j && x >= i && x < i + 4 : x === i && y >= j && y < j + 4))) out.push([x, y]); return out; };
const rampart = (g, ring, doors) => { for (const [type, x, y] of [...doors, ...ring.map((p) => ['wall', ...p])]) if (g.canPlace(0, type, O + x, O + y, true)) g.addBuilding(type, 0, O + x, O + y, true); };
// Siege guns shoot at the wall by day, each at the piece it has chosen until that falls. By night they are silent.
function batter(g, dark) {
  const guns = mine(g, 1, 'siegegun');
  for (const u of guns) {
    if (dark) { u.order = null; u.cooldown = 4; continue; }
    const t = u.order && u.order.t === 'attack' && g.byId.get(u.order.id);
    if (t && !t.dead && t.kind === 'building') continue;
    let best = null, bd = u.def.range;
    for (const w of g.active) if (w.owner === 0 && !w.dead && w.kind === 'building' && w.built && (w.type === 'wall' || w.def.door)) { const d = g.dist(u, w) - (w.hp < w.maxHp ? 1.5 : 0); if (g.dist(u, w) < u.def.range && d < bd) { bd = d; best = w; } }
    if (best) g.cmdAttack([u], best); else g.cmdStop([u]);
  }
  return guns;
}

// ================================================================ Chittor, October 1567 to February 1568
// The real plateau, docs/places/chittor.md: long and narrow like a fish, north to the upper right of the screen (smaller y), cliffs all round. The wall stands on its edge.
const DAY = 72, NIGHT = 52, NIGHTS = 5, HALL = spot(50, 42);
const ROWS = [[19, 23, 47, 61], [24, 28, 43, 64], [29, 35, 40, 65], [36, 46, 40, 68], [47, 53, 46, 68], [54, 65, 40, 67], [66, 75, 43, 67], [76, 82, 46, 68], [83, 93, 53, 70], [94, 99, 57, 70]]; // from y to y, from x to x; the recipe tools/geo/places/chittor.json has the same
export const inFort = isIn(ROWS);
const fromFort = (u) => Math.min(...ROWS.map(([a, b, c, d]) => Math.hypot(Math.max(c - u.x + O, 0, u.x - O - d - 1), Math.max(a - u.y + O, 0, u.y - O - b - 1))));
const DOORS = [['gate_x', 54, 19], ['gate_y', 68, 43], ['gate_y', 40, 36], ['gate_x', 33, 33], ['gate_x', 33, 29], ['gate_y', 31, 24], ['gate_x', 25, 29], ['gate_x', 25, 33], ['gate_y', 24, 36]]; // Lakhota Bari, Suraj Pol, and the western road from Ram Pol down to Padan Pol
export const RAMPART = ringOf(ROWS, DOORS); // every tile of the wall
// The covered trenches: pieces of two tiles, the first far out, the last at the foot of the wall. mouth: where the storming parties gather
const TRENCHES = [ // long: how many pieces; the northern one begins on this side of the river
  { name: 'eastern', type: 'trench_x', long: 12, at: (k) => [69 + 2 * (11 - k), 39], head: [70, 40], mouth: [90, 45], n: 4 },
  { name: 'northern', type: 'trench_y', long: 8, at: (k) => [51, 17 - 2 * (7 - k)], head: [52, 18], mouth: [61, 2], n: 0 },
];
const GUNS = [[79, 34], [79, 49], [57, 8]], DIG = { easy: 17, standard: 14, hard: 13 }; // seconds of daylight for one piece of trench
const TENTS = [[62, -9], [68, -5], [57, -6], [95, 42], [94, 49], [68, 112]]; // the great camp in the north-east, the battery before Suraj Pol, and Asaf Khan's in the south
// The town on the plateau, docs/places/chittor.md: a street four tiles wide from Ram Pol past the palace of Kumbha to the great square and on to Suraj Pol, a lane to the northern gate, another into the south.
// Free stay the square (52 to 61, 38 to 47), the drill ground beside the barracks, and the ground behind the eastern and the northern wall, where the gaps open and the masons work.
const CHITTOR = [
  ['stable', 42, 40], ['storehouse', 42, 44], ['market', 53, 49], ['barracks', 53, 53], // what belongs to the palace, and the market
  ['house', 42, 31], ['house', 51, 32], ['house', 54, 31], ['house', 51, 28], ['house', 54, 27], ['house', 61, 31], ['house', 46, 26], // north of the street, round the tank of Ratan Singh's palace
  ['house', 48, 55], ['house', 44, 56], ['house', 48, 59], ['house', 43, 60], ['house', 57, 62], // below the Gaumukh tank
  ['house', 62, 65], ['house', 45, 70], ['house', 54, 76], ['storehouse', 48, 78], ['house', 57, 88], // in the south, among the fields
  ['tower', 48, 21], ['tower', 63, 36], ['tower', 63, 49], ['tower', 60, 95],
];

// the commander who sits in his camp and is not part of the battle as it is written: base, see js/missions/foecamp.js
const lord = (g, type, x, y) => { for (const u of put(g, type, 1, O + x, O + y)) { u.base = 1; u.post = { x: u.x, y: u.y }; } };

export const chittor = {
  names: NAMES, flags: FLAGS, weather: 'haze', nobuild: true,
  village: { camp: { king: ['akbar'], men: ['swordsman', 'matchlockman'], name: 'the great camp of Padshah Akbar' }, then(g) { lord(g, 'akbar', 103, 11); }, hall: 'own', folk: [], villagers: 9, res: { food: 1200, wood: 600, stone: 200, iron: 500 }, guard: 0.6, most: 110, foe: 'The emperor’s army', raises: { town: ['villager'], barracks: ['swordsman', 'matchlockman'], stable: ['rajput'] } },
  land: plateau.with({ woods: 'hills', starts: [[50, 37], [78, 44]], soil: [1.04, 0.98, 0.88], keep: () => true, roads: [...plateau.roads, [[41, 37], [54, 37], [58, 34], [58, 26], [56, 20]], [[54, 37], [57, 44], [68, 45], [84, 45]], [[57, 47], [55, 52], [53, 58], [53, 68], [52, 77], [57, 84], [63, 94]]],
    sights: [['well', 51.5, 44.5], ['well', 52.5, 61.5], ['cart', 58.4, 48.2], ['cart', 47.5, 34.5], ['haystack', 51.5, 76.5], ['haystack', 48.6, 72.4], ['haystack', 58.4, 69.2], ['cow2', 49.2, 77.2], ['cow', 63.5, 81.5], ['peafan', 46.5, 68.8]] }),
  story: 'It was the winter of 1567. Padshah Akbar had come to Chittor with guns, miners and a very large army. Prince Pratap, the future Maharana, was not there. His father, Maharana Udai Singh, had gone to the hills, so that Mewar would still have a king if the fort fell. The fort was left to two captains, Jaimal Rathore and Patta Chundawat. By day the guns opened the wall. By night it could be closed again. Hold Chittor.',
  hint: 'Train men from the stores of the fort. Hold for five nights. By day stand in the gaps, by night let the masons close them.',

  setup(g) {
    begin(g, { trench: TRENCHES.map((t) => ({ ids: [], dig: 0, mined: -1, fuse: 0 })), wave: 0, phase: '', said: 0, glare: {} });
    clear(g, (e) => fromFort(e) < 1.5 || TRENCHES.some((t) => Math.hypot(e.x - O - t.mouth[0], e.y - O - t.mouth[1]) < 6 || off(e.x - O, e.y - O, [t.mouth, t.head]) < 4));
    rampart(g, RAMPART, DOORS);
    raise(g, 'town', 0, O + 47, O + 39); for (const [k, x, y] of CHITTOR) raise(g, k, 0, O + x, O + y);
    for (const u of [...put(g, 'jaimal', 0, O + 54, O + 23), ...put(g, 'patta', 0, O + 64, O + 42)]) if (g.difficulty === 'hard') u.hp = u.maxHp = Math.round(u.maxHp * 1.12); // on Hard everybody goes for the captains at once
    put(g, 'swordsman', 0, O + 63, O + 40, 11, 2); put(g, 'swordsman', 0, O + 52, O + 22, 11, 4); put(g, 'archer', 0, O + 63, O + 46, 6, 2); put(g, 'archer', 0, O + 56, O + 23, 6, 3); put(g, 'matchlockman', 0, O + 58, O + 30, 5, 3);
    for (const u of put(g, 'villager', 0, HALL.x + 1, HALL.y + 1, 6, 3)) u.fled = u.mason = true; // the masons: nobody aims at them
    for (const [x, y] of TENTS) raise(g, 'camp', 1, O + x, O + y);
    GUNS.forEach((p, k) => gun(g, k));
    TRENCHES.forEach((t, k) => { for (let n = 0; n < t.n; n++) dig(g, k); });
    know(g, (x, y) => (fromFort({ x: x + O, y: y + O }) < 12 ? 0 : 9)); mapped(g); for (const p of g.players) p.popCap = 60;
  },
  night: (g) => dusk(g, DAY, NIGHT),
  lights: (g) => (sun(g, DAY, NIGHT).dark ? g.active.filter((e) => e.owner === 0 && !e.dead && ((e.type === 'villager' && e.anim === 'build') || e.type === 'town')).concat(g.active.filter((e) => e.type === 'camp')).map((e) => ({ x: e.x, y: e.y, r: e.type === 'villager' ? 2.6 : 3.4 })) : []),

  judge(g) {
    const T = g.task, S = sun(g, DAY, NIGHT), dt = g.time - (T.now ?? g.time), J = hero(g, 'jaimal', 'Rao Jaimal Rathore', true), P = hero(g, 'patta', 'Rao Patta Chundawat', true), foes = soldiers(g, 1), masons = mine(g, 0, 'villager').filter((u) => u.mason), folk = mine(g, 0, 'villager'); T.now = g.time; g.players[0].popCap = 60;
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'By day you cannot reach their guns. When a piece of wall falls, stand in the gap. At night it is mended.'); }

    // the trenches grow by day; whoever breaks the head of one by night wins time
    TRENCHES.forEach((def, k) => {
      const t = T.trench[k]; t.ids = t.ids.map((id) => (g.byId.get(id) && !g.byId.get(id).dead ? id : 0)); const has = t.ids.filter(Boolean).length;
      if (t.has !== undefined && has < t.has) { say(g, `The men have broken a piece of the ${def.name} trench. They must dig it again.`); t.dig = 0; t.fuse = 0; } t.has = has;
      if (!S.dark && has < def.long) { t.dig += dt; if (t.dig > (DIG[g.difficulty] || 14)) { t.dig = 0; if (dig(g, k)) t.has++; if (t.has === def.long) t.mined = S.n, say(g, `The ${def.name} trench has reached the wall. Tomorrow they can blow it up.`, true); } }
      if (!S.dark && t.has === def.long && t.mined < S.n && S.t > (k ? 38 : 12) && !t.fuse) { t.fuse = g.time + 10; ping(g, spot(...def.head)); say(g, `Smoke at the end of the ${def.name} trench: gunpowder! Get your men away from the wall there!`, true); }
      if (t.fuse && g.time > t.fuse) { t.fuse = 0; t.mined = S.n; blast(g, spot(def.head[0] - (k ? 0 : 1.5), def.head[1] + (k ? 1.5 : 0))); say(g, 'The gunpowder has torn the wall open. Into the gap!', true); }
    });

    const guns = batter(g, S.dark);
    if (T.phase !== (S.dark ? 'night' : 'day')) { // sunset and sunrise
      const first = !T.phase; T.phase = S.dark ? 'night' : 'day';
      if (S.dark) { T.sent = 0; for (const u of masons) { u.order = null; u.path = null; } say(g, S.n ? 'Night falls. The guns are silent. Send the masons to a gap: they wait for your word.' : 'Night falls. Send the masons to a gap in the wall: from there they go on by themselves. Keep the captains away from their torches!'); T.glare = {}; }
      else if (!first) {
        const n = S.n, bare = !T.sent && RAMPART.some(([x, y]) => { const b = g.byId.get(g.map.occ[g.map.idx(O + x, O + y)]); return !b || b.dead || !b.built; }); if (bare && n < NIGHTS) { T.bare = (T.bare || 0) + 1; say(g, n === NIGHTS - 1 ? 'The wall has stood open every night. If nobody mends it this evening, the wall is lost.' : 'Nobody mended the wall in the night. Today more of them will come through the gaps.', true); } else if (bare && T.bare >= NIGHTS - 1) T.end = 'hall'; /* not one gap was mended in all the nights */ else if (!bare) T.bare = 0;
        if (n < NIGHTS) { put(g, 'swordsman', 0, HALL.x + 5, HALL.y - 1, g.difficulty === 'hard' ? 4 : 5, 3); put(g, 'archer', 0, HALL.x + 6, HALL.y + 3, g.difficulty === 'hard' ? 1 : 2, 2); say(g, `Morning. ${NIGHTS - n} more ${NIGHTS - n > 1 ? 'nights' : 'night'} to hold. ${g.difficulty === 'hard' ? 'Five' : 'Seven'} more men of the fort will fight.`); }
        for (const [u, type, name] of [[J, 'jaimal', 'Rao Jaimal Rathore'], [P, 'patta', 'Rao Patta Chundawat']]) if (!u && !T.back?.[type]) { (T.back ||= {})[type] = 1; const [q] = put(g, type, 0, HALL.x + 4, HALL.y + 4); q.hp = q.maxHp * 0.6; T['hero:' + type].weak = false; say(g, `${name} has had his wounds bound and stands among his men again. If he is wounded again, he must stay in the hall.`); } // once each
        if (guns.length < GUNS.length) { const k = GUNS.findIndex((p) => !guns.some((u) => far(u, spot(...p)) < 5)); if (k >= 0) { gun(g, k); say(g, 'They have brought up another gun in the night.', true); } }
        go(g, masons, { x: HALL.x + 1, y: HALL.y + 4 });
      }
    }
    // the storming parties come twice a day and go back at sunset
    if (!S.dark && T.wave < S.n * 2 + (S.t > 44 ? 2 : S.t > 17 ? 1 : 0)) {
      T.wave++; const k = T.wave % 2, at = spot(...TRENCHES[k].mouth), n = 4 + S.n * ({ easy: 2.7, hard: 1.75 }[g.difficulty] || 2.45) + (T.wave % 2 ? 0 : 1.5) + 1.2 * (T.bare || 0) * ((T.bare || 0) + 1); // the more nights a gap has stood open, the more dare to come
      for (const [type, share] of [['swordsman', 0.62], ['matchlockman', 0.24], [S.n > 2 ? 'savar' : 'rajput', 0.14 + 0.03 * S.n]]) for (const u of put(g, type, 1, at.x, at.y, many(g, n * share), 4)) u.storm = 1;
      ping(g, at); say(g, `Men are gathering at the ${TRENCHES[k].name} trench. They will attack the wall.`, true);
    }
    const storm = foes.filter((u) => u.storm);
    const held = manned(g, storm); if (S.dark && !held) { unmanned(g, 'the wall'); hunt(g, storm); } else if (S.dark) for (const u of storm) { const at = spot(...TRENCHES[u.id % 2].mouth); if (far(u, at) < 7) leave(g, u); else if (!near(g, 0, u, 3).length) go(g, [u], at); } else hunt(g, storm);
    // whoever goes out by day meets the horsemen of the camp
    const bold = soldiers(g, 0).filter((u) => fromFort(u) > 8);
    if (!S.dark && bold.length > 3 && g.time > (T.ride || 0)) {
      T.ride = g.time + 40; const at = [spot(92, 38), spot(60, -2), spot(10, 45), spot(66, 110)].sort((a, b) => far(a, bold[0]) - far(b, bold[0]))[0];
      for (const [type, n] of [['mughalhorse', 7], ['savar', 4], ['mughalbow', 4]]) for (const u of put(g, type, 1, at.x, at.y, many(g, n), 5)) u.storm = 1;
      ping(g, at); say(g, 'Horsemen ride out of the camp! By day the open ground is theirs. Back behind the wall!', true);
    }
    guard(g, foes.filter((u) => u.post && u.type !== 'siegegun'), 10);

    // the masons: by night every gap is begun again, and those without work go to the nearest
    if (S.dark) {
      for (const [x, y] of RAMPART) if (!g.map.occ[g.map.idx(O + x, O + y)] && g.canPlace(0, 'wall', O + x, O + y)) g.addBuilding('wall', 0, O + x, O + y, false);
      const open = g.active.filter((e) => e.type === 'wall' && e.owner === 0 && !e.dead && !e.built), torn = g.active.filter((e) => e.kind === 'building' && e.owner === 0 && !e.dead && e.built && e.hp < e.maxHp * 0.7);
      if (!T.sent && folk.some((u) => u.order && (u.order.t === 'build' || u.order.t === 'repair') && !u.order.own)) { T.sent = T.ever = 1; say(g, 'The masons light their torches and go to the wall.'); } // the repair is the player's deed: without his word the gaps stay open
      if (T.sent) for (const u of masons) if (!u.order || u.order.t !== 'build') { const list = open.length ? open : torn, b = list.reduce((m, e) => (!m || far(e, u) < far(m, u) ? e : m), null); if (b && !(u.order && u.order.t === 'move')) { g.cmdBuild([u], b); if (u.order) u.order.own = 1; } }
      cheer(g, 0.012);
      // the torches show whoever stands beside the gap to a marksman in the trench
      for (const u of [J, P]) if (u) {
        const lit = !u.housed && open.some((b) => far(b, u) < 5) && S.t > 8; T.glare[u.type] = lit ? (T.glare[u.type] || 0) + dt : 0;
        if (lit && !T.warned) { T.warned = 1; say(g, `The torches light up ${u.def.name}, and a marksman lies in the trench. Take the captains away from the gap!`, true); }
        if (T.glare[u.type] > 7) { T.glare[u.type] = 1; const from = TRENCHES.map((t) => spot(...t.head)).sort((a, b) => far(a, u) - far(b, u))[0]; g.shoot({ kind: 'building', id: 0, owner: 1, x: from.x + 3, y: from.y + 3 }, u, { projectile: 'ball', sound: 'matchlock', atk: 230 }); ping(g, u); say(g, `A shot out of the dark hits ${u.def.name}!`, true); }
      }
    }
    mend(g); wounded(g);
    const H = hold(g, 'heart', { secs: 1e6, spot: HALL, r: 7, grace: 15 }), hall = mine0(g, 'town');
    if (H.lost && !T.end) T.end = 'hall';
    if (!hall) T.end = 'hall';
    if (S.n >= NIGHTS && !T.ever) T.end = 'hall'; // nobody was ever sent to mend the wall: it is not held by luck
    if (T.end === 'hall') g.over = 'defeat'; else if (!J && !P) { T.end = 'captains'; g.over = 'defeat'; } else if (S.n >= NIGHTS && held) g.over = 'victory';
  },

  rings: (g) => RAMPART.filter(([x, y]) => { const b = g.byId.get(g.map.occ[g.map.idx(O + x, O + y)]); return !b || b.dead || !b.built; }).slice(0, 6).map(([x, y]) => ({ x: O + x + 0.5, y: O + y + 0.5, r: 1.5, bad: true })), // where the wall stands open

  tasks(g) {
    const T = g.task, S = sun(g, DAY, NIGHT), J = mine(g, 0, 'jaimal')[0], P = mine(g, 0, 'patta')[0], gaps = RAMPART.filter(([x, y]) => { const b = g.byId.get(g.map.occ[g.map.idx(O + x, O + y)]); return !b || b.dead || !b.built; }).length;
    const out = [{ text: S.dark ? `Night ${S.n + 1} of ${NIGHTS}: mend the wall. Morning in ${clock(S.left)}` : `Day ${S.n + 1}: hold the gaps. Night in ${clock(S.left)}`, bar: g.time / ((DAY + NIGHT) * NIGHTS) }];
    out.push(gaps ? `Open in the wall: ${gaps} ${gaps > 1 ? 'pieces' : 'piece'}` : 'The wall is whole'); if (S.dark && !T.sent && gaps) out.push({ text: 'The masons, the villagers of the fort, wait: send them to a gap', bad: true });
    TRENCHES.forEach((t, k) => out.push({ text: T.trench[k].has >= t.long ? `The ${t.name} trench is at the wall` : `The ${t.name} trench comes nearer`, bar: (T.trench[k].has || 0) / t.long, bad: true }));
    const up = [J && !J.fled && `Rao Jaimal Rathore${health(J)}`, P && !P.fled && `Rao Patta Chundawat${health(P)}`].filter(Boolean).join(', '); out.push(up ? `Keep a captain safe: ${up}` : 'Both captains are wounded');
    return out;
  },
  risks: (g) => [alive('Rao Jaimal Rathore', mine(g, 0, 'jaimal')[0]), alive('Rao Patta Chundawat', mine(g, 0, 'patta')[0]), alive('Hall', g.active.find((e) => !e.dead && e.owner === 0 && e.type === 'town'))].filter(Boolean),

  truth: '<b>What happened at Chittor:</b> the fort held for four months, from October 1567 to February 1568. The miners opened the wall, and the defenders closed it again. On the evening of 22 February Jaimal Rathore was watching over the masons by torchlight when Padshah Akbar himself, by the account of his own court, shot him from a trench. Some say that he died at once, others that he was carried into the last fight next morning. The women of the fort chose to die in the fire, the jauhar, rather than be captured. In the last fight an elephant struck Patta Chundawat down, and he was brought to the Padshah still breathing. He died soon after. Then about 30,000 people were killed, most of them not soldiers. It was told later that the Padshah set up statues of Jaimal and Patta at Agra. Some call this an honour, others an insult, and some doubt that the statues showed these two. Where Prince Pratap was during the siege, we could not find out. Four years later he became Maharana of a Mewar without Chittor.',
  ending(g) {
    if (g.over === 'victory') return ['Five nights held', g.task.bare ? 'Five nights, and the fort still stood. Not every gap was closed in time, but Rao Jaimal Rathore and Rao Patta Chundawat had held the wall.' : 'Five nights, and every morning the wall stood again. Rao Jaimal Rathore and Rao Patta Chundawat had closed every gap that the miners opened.'];
    return g.task.end === 'hall' ? ['The fort is lost', 'They were in the heart of the fort, and there was nobody left to drive them out.'] : ['Both captains are wounded and carried away', 'Both captains were carried from the wall, and nobody was left to say where the next gap must be closed.'];
  },
};
const mine0 = (g, type) => g.active.find((e) => e.kind === 'building' && e.owner === 0 && e.type === type && !e.dead);
// the next piece of a trench, or the first one that is missing
function dig(g, k) {
  const def = TRENCHES[k], t = g.task.trench[k]; let n = t.ids.findIndex((id) => !id); if (n < 0) n = t.ids.length; if (n >= def.long) return false;
  const [x, y] = def.at(n); for (const e of g.ents) if (e.kind === 'node' && !e.dead && Math.abs(e.x - O - x - 1) < 1.2 && Math.abs(e.y - O - y - 1) < 1.2) g.kill(e);
  if (!g.canPlace(1, def.type, O + x, O + y, true)) return false;
  const b = g.addBuilding(def.type, 1, O + x, O + y, true); b.seen = true; t.ids[n] = b.id; g.stepAside([b]); return true;
}
function gun(g, k) {
  const [x, y] = GUNS[k], all = [...put(g, 'siegegun', 1, O + x, O + y), ...put(g, 'swordsman', 1, O + x + 2, O + y + 2, many(g, 3), 2), ...put(g, 'matchlockman', 1, O + x + 3, O + y - 1, 1)];
  station(all); all[0].dir = k === 2 ? 2 : 4;
}
function blast(g, at) {
  for (const w of g.active) if (w.owner === 0 && !w.dead && w.kind === 'building' && (w.type === 'wall' || w.def.door) && g.dist({ kind: 'unit', x: at.x, y: at.y, def: { radius: 0 } }, w) < 2) g.kill(w);
  for (const u of soldiers(g, 0)) if (far(u, at) < 3.2) g.damage({ atk: 90, projectile: 'ball', cls: 'gun' }, 1, null, u);
  g.events.push({ type: 'collapse', x: at.x, y: at.y, owner: 0, size: 3 }, { type: 'land', x: at.x, y: at.y });
}

// ================================================================ Kumbhalgarh, October 1577 to April 1578
const LIGHT = 60, DARK = 46, REFUGE = [8, 29], NEED = 10, GAP = spot(43, 34); // GAP: where the horsemen enter the forest
// The real ridges, docs/places/kumbhalgarh.md: north to the upper right. The palace stands on the highest ridge in the west; there the forest falls away to Marwar.
const LOOP = [[21, 26, 60, 78], [27, 35, 54, 82], [36, 48, 49, 83], [49, 56, 49, 81]], POLS = [['gate_y', 49, 41], ['gate_x', 58, 56], ['gate_y', 83, 42]], WALL = ringOf(LOOP, POLS), inLoop = isIn(LOOP); // western gate, Ram Pol, Vijay Pol
const WATCH = [[34, 43], [33, 23], [23, 36], [14, 20]], EYES = { easy: 7, standard: 9, hard: 9 }; // the pickets, in the order in which they are called to the wall; how many men must be seen on the ramparts
const SEEN = [[78, 43], [64, 51]], CANNONS = [[92, 41], [68, 65]], STORM = [[100, 49], [78, 72]];
// The houses, docs/places/kumbhalgarh.md: all on the lower ground east of the palace, on terraces above the water, with streets four tiles wide.
// Free stay the square between the cistern and Vijay Pol (69 to 80, 36 to 47), the ground behind the eastern and the southern wall and the way to the western gate.
const KUMBHALGARH = [
  ['house', 63, 23], ['house', 68, 23], ['house', 74, 23], ['house', 57, 29], ['house', 62, 29], ['house', 68, 29], ['house', 73, 29], ['house', 57, 35], ['stable', 62, 35], // north of the cistern
  ['storehouse', 60, 48], ['house', 69, 49], ['house', 74, 50], ['tower', 79, 50], ['tower', 79, 33],
];

export const kumbhalgarh = {
  names: NAMES, flags: FLAGS, weather: 'hot', nobuild: true,
  village: { standard: { war: { tire: 1100 } }, hall: 'own', folk: [], guard: 0.7, most: 80, foe: 'Shahbaz Khan', raises: { town: ['villager'], barracks: ['swordsman', 'spearman'], range: ['bhil', 'archer'], stable: ['rajput'] }, camp: { men: ['swordsman', 'matchlockman'], name: 'the camp of Shahbaz Khan' } },
  land: ridges.with({ woods: 'hills', starts: [[69, 43], [100, 49]], keep: () => true, trees: { edge: 0.34, hill: 0.32 }, grow: groves(ridges), // forest on all sides
    roads: [...ridges.roads, [[59.5, 55], [60, 50], [59, 42], [66, 38], [66, 24]], [[66, 40], [74, 41], [83, 43.5]], [[55, 48], [59, 46]]], sights: [['well', 64.5, 33.4], ['cart', 65.5, 49.4], ['haystack', 78.4, 29.3], ['haystack', 60.6, 27.4]] }),
  story: 'Maharana Pratap was born behind these walls. Now Shahbaz Khan lay before them, and he did not go home when the season turned, as others did. The wall was good. The cistern was not. Every man who stayed here drank from it. Mewar could live without Kumbhalgarh; it could not live without its Maharana. Hold the wall long enough to be believed. Then take the forest path in the west by night, and take along all who can come.',
  hint: 'Gather, build and train soldiers first. Show the Maharana on the eastern and southern walls. Then slip out through the western gate by night.',

  setup(g) {
    begin(g, { water: 100, faith: 0.6, watch: WATCH.map(() => 0), wave: 0, phase: 'day', said: 0 });
    clear(g, (e) => inLoop(e.x - O, e.y - O) || (ridges.open(e.x - O, e.y - O) < 0 && e.x + e.y - 2 * O > 128)); rampart(g, WALL, POLS);
    for (const [x, y] of [[58, 69], [55, 82]]) calm(raise(g, 'gate_x', 1, O + x, O + y)); // Hanuman Pol and Aret Pol on the southern road: lost already
    g.task.tank = raise(g, 'cistern', 0, O + 65, O + 42).id; calm(raise(g, 'town', 0, O + 51, O + 47)); for (const [k, x, y] of KUMBHALGARH) raise(g, k, 0, O + x, O + y);
    put(g, 'pratap', 0, O + 74, O + 44); put(g, 'swordsman', 0, O + 80, O + 39, 7, 2); put(g, 'archer', 0, O + 80, O + 46, 6, 2); put(g, 'swordsman', 0, O + 68, O + 54, 4, 4); put(g, 'bhil', 0, O + 63, O + 54, 6, 4); put(g, 'rajput', 0, O + 59, O + 41, 6, 2); g.cmdStance(soldiers(g, 0), 1); // the garrison holds its ground: nobody runs out through the gates at the guns by himself
    CANNONS.forEach(([x, y], k) => { const all = [...put(g, 'siegegun', 1, O + x, O + y), ...put(g, 'swordsman', 1, O + x + 2, O + y + 2, many(g, 4), 2), ...put(g, 'matchlockman', 1, O + x + 3, O + y - 1, 2, 1)]; station(all); all[0].dir = k ? 6 : 4; });
    WATCH.forEach(([x, y], k) => { for (const u of station([...put(g, 'mughalhorse', 1, O + x, O + y, many(g, 5), 3), ...put(g, 'matchlockman', 1, O + x + 1, O + y + 1, many(g, 4), 2)])) u.eye = k; });
    station(put(g, 'shahbazkhan', 1, O + 101, O + 43))[0].dir = 4; raise(g, 'camp', 1, O + 102, O + 40); raise(g, 'camp', 1, O + 86, O + 71); know(g, ridges.open); mapped(g);
  },
  night: (g) => dusk(g, LIGHT, DARK),
  lights: (g) => (sun(g, LIGHT, DARK).dark ? [...g.ents.filter((e) => (e.lit || e.type === 'camp') && !e.dead).map((e) => ({ x: e.x, y: e.y, r: 3.6 }))] : []),

  judge(g) {
    const T = g.task, S = sun(g, LIGHT, DARK), dt = g.time - (T.now ?? g.time), P = hero(g, 'pratap', 'Maharana Pratap'), us = soldiers(g, 0), foes = soldiers(g, 1); T.now = g.time; g.players[0].popCap = 60;
    const within = (u) => inLoop(u.x - O, u.y - O), home = us.filter(within), away = us.filter((u) => !within(u)), known = !!T.known;
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'Show men in the east and south, but keep them some steps behind the wall: the guns shoot at whoever stands on it. If Shahbaz Khan thinks that the Maharana will fight, his guards leave the forest, one post each day.'); }

    // the cistern
    T.water = Math.max(0, T.water - Math.min(home.length, 26 + (home.length - 26) * 0.12) * dt * 0.0076); // a larger garrison is given less for each man
    const tank = g.byId.get(T.tank); if (tank) tank.dry = T.water < 18;
    if (T.said === 1 && T.water < 35) { T.said = 2; say(g, 'The cistern is almost empty. The fewer men stay, the longer it lasts.', true); }
    if (T.water <= 0) { if (T.said < 3) { T.said = 3; say(g, 'The water is gone. Whoever stays grows weaker. Go tonight!', true); } for (const u of home) if (u.hp > u.maxHp * 0.25) u.hp -= u.maxHp * 0.004 * dt; }
    else if (S.dark) for (const u of home) if (g.time - (u.lastHit || -99) > 6) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.008 * dt); // rest and water

    // what the enemy believes
    const men = home.filter((u) => u.x > O + 75 || u.y > O + 48).length, want = EYES[g.difficulty] || 9, fires = T.fires && g.time < T.fires; T.men = men;
    if (T.fires && !fires && !T.out) { T.out = 1; for (const e of g.ents) if (e.lit) e.lit = false; say(g, 'The fires on the wall have burnt down.'); }
    if (!known) {
      const seen = away.filter((u) => u.x < O + 48 && (!S.dark || foes.some((f) => far(f, u) < 6))).length; // only those on the western side: the others are fighting
      T.faith += dt * ((men >= want || fires ? 1 / 70 : -(want - men) / want / 75) - (S.dark ? Math.min(0.05, seen * 0.012) : Math.min(0.03, seen * 0.006)));
      T.faith = Math.min(1, T.faith);
      if (T.faith < 0.3 && !T.doubt) { T.doubt = 1; say(g, us.some((u) => u.x < O + 48) ? 'They have seen men on the western side, and they begin to wonder. Hurry, or go back behind the wall!' : 'They see few men in the east and south, and they begin to wonder. Show yourselves!', true); } else if (T.faith > 0.5) T.doubt = 0;
      if (T.faith <= 0) { T.known = g.time; T.faith = 0; say(g, 'They know! “The Maharana is leaving!” Horsemen ride for the forest. Every man for the western path!', true); }
    }
    // sunset and sunrise
    if (T.phase !== (S.dark ? 'night' : 'day')) {
      T.phase = S.dark ? 'night' : 'day'; const left = T.watch.filter((w) => !w).length;
      if (!S.dark && S.n && T.water > 0 && home.length) { put(g, 'bhil', 0, O + 54, O + 41, 4, 2); say(g, 'Four Bhils have climbed up to the fort in the night. They want to stay at the Maharana’s side.'); }
      if (S.dark) say(g, left === 4 ? 'Night. All the paths are still watched. It is better to wait.' : left === 3 ? 'Night. One of the four guard posts has gone. It is still dangerous out there.' : left === 2 ? 'Night. One guard post is left on each path. With luck and good men you could break through; tomorrow it is safer.' : left ? 'Night. The path along the foot of the hills is open now.' : 'Night. Nobody watches the forest any more.');
      else if (!known && left && T.faith > 0.45) { const n = T.watch.indexOf(0); T.watch[n] = 1; say(g, `Morning. Shahbaz Khan calls guards out of the forest to attack the wall. ${left - 1 ? `${left - 1} still ${left > 2 ? 'watch' : 'watches'}.` : 'The forest is free.'}`); ping(g, spot(...WATCH[n])); }
      else if (!known && left) say(g, 'Morning. He thinks that the Maharana may leave: his guards stay in the forest.', true);
    }
    for (const u of foes) if (u.eye !== undefined && T.watch[u.eye]) { u.post = null; const to = spot(...CANNONS[u.eye % 2]); if (far(u, to) < 26) leave(g, u); else { u.fled = true; go(g, [u], GAP); if (far(u, GAP) < 8) leave(g, u); } }
    for (const u of mine(g, 1)) if (u.fled && u.eye !== undefined && (far(u, GAP) < 9 || (u.gone = (u.gone || 0) + dt) > 14)) leave(g, u); // they have gone round the hill

    if (!S.dark && !known && !T.gone && S.left < 24 && T.watch.some(Boolean) && T.dusk !== S.n) { T.dusk = S.n; const n = T.watch.filter((w) => !w).length; const dry = T.water < 25; say(g, n > 1 && !dry ? `It will soon be dark. ${n === 2 ? 'Two' : 'Three'} guard posts still watch the forest. There is water left: one more day on the walls is safer.` : 'It will soon be dark. Gather the Maharana and more than ten men at the western gate, close together, and leave as soon as the night comes.', false, n > 1 && !dry ? spot(...WATCH[T.watch.indexOf(0)]) : spot(52.5, 43)); }

    // guns and storming parties
    batter(g, S.dark); const late = g.time > 6 * (LIGHT + DARK);
    if ((!S.dark && T.wave < S.n + (S.t > 18 ? 1 : 0)) || (late && g.time > (T.next || 0)) || (known && !T.rush)) {
      T.wave = Math.max(T.wave + 1, S.n); T.next = g.time + 45; if (known) T.rush = 1;
      const at = spot(...STORM[T.wave % 2]), n = (4 + Math.min(7, S.n) * 1.1 + (late || known ? 8 : 0)) * (g.difficulty === 'hard' ? 0.65 : 1);
      for (const [type, share] of [['swordsman', 0.6], ['matchlockman', 0.2], ['savar', 0.2]]) for (const u of put(g, type, 1, at.x, at.y, many(g, n * share), 4)) u.storm = 1;
      ping(g, at); say(g, late ? 'Shahbaz Khan sends everything he has against the wall.' : 'A storming party comes up the slope.', true);
    }
    if (known && !T.chase && away.length) { T.chase = 1; for (const u of put(g, 'mughalhorse', 1, GAP.x, GAP.y, many(g, 9), 3)) u.chase = 1; }
    if (known) for (const u of foes) if (u.eye !== undefined && !T.watch[u.eye]) { u.chase = 1; u.post = null; } // and the pickets join in
    const storm = foes.filter((u) => u.storm);
    if (S.dark && !late && !known) for (const u of storm) { const at = spot(...STORM[u.id % 2]); if (far(u, at) < 7) leave(g, u); else if (!near(g, 0, u, 3).length) go(g, [u], at); } else hunt(g, storm);
    hunt(g, foes.filter((u) => u.chase), P && !within(P) ? P : null, 40);
    guard(g, foes.filter((u) => u.post && u.type !== 'siegegun'), known ? 16 : 9);

    const khan = mine(g, 1, 'shahbazkhan')[0]; if (khan && khan.fled) { leave(g, khan); say(g, 'Shahbaz Khan is wounded and is led back to his camp. His officers go on with the siege.'); }

    // those who come through
    if (P && !T.gone && far(P, spot(...REFUGE)) < 5) { T.gone = 1; say(g, 'Maharana Pratap is in the western hills. Mewar has its Maharana. Bring the others after him!'); }
    const R = retreat(g, 'safe', { to: spot(...REFUGE), r: 4.5, need: NEED + 1, who: ['pratap'] }); T.through = R.safe;
    mend(g); wounded(g);
    if (!P && !R.done && !T.gone) { T.end = 'fallen'; g.over = 'defeat'; } else if (R.done) g.over = 'victory'; else if (R.lost) { T.end = T.gone ? 'alone' : 'few'; g.over = 'defeat'; }
  },
  rings(g) { const T = g.task, S = sun(g, LIGHT, DARK); if (T.village && T.village.t0 === null) return []; return [{ x: spot(...REFUGE).x, y: spot(...REFUGE).y, r: 4.5, name: 'The western hills' }, ...(!T.known && !T.gone && (!S.dark || T.watch.filter((w) => !w).length > 1) ? SEEN.map(([x, y]) => ({ x: O + x, y: O + y, r: 3, name: 'Be seen here' })) : []), ...(T.known ? [] : WATCH.filter((w, k) => !T.watch[k]).map((w) => ({ x: spot(...w).x, y: spot(...w).y, r: 4, bad: true, name: 'Guard post' }))), ...(!T.gone && (S.dark || (S.left < 24 && T.watch.some(Boolean))) ? [{ x: spot(52.5, 43).x, y: spot(52.5, 43).y, r: 2.6, name: 'The western gate' }] : [])]; },
  acts(g) { const T = g.task, S = sun(g, LIGHT, DARK); return S.dark && !T.fires && !T.known ? [{ key: 'fires', label: 'Light fires on the wall' }] : []; },
  act(g, key) {
    const T = g.task; if (key !== 'fires' || T.fires) return;
    T.fires = g.time + 75; for (const [x, y] of [[80, 31], [81, 47], [73, 54], [64, 54]]) { const b = raise(g, 'beacon', 0, O + x, O + y); if (b) { b.fled = true; b.lit = true; } }
    say(g, 'Fires burn along the wall, as if the whole fort were awake. For a short while nobody will miss the Maharana there.');
  },

  tasks(g) {
    const T = g.task, S = sun(g, LIGHT, DARK), left = T.watch.filter((w) => !w).length, P = mine(g, 0, 'pratap')[0], others = Math.max(0, (T.through || 0) - (T.gone ? 1 : 0));
    return [
      T.known || T.gone ? { text: T.gone ? 'Bring the others after the Maharana' : 'They know. Go to the western hills now, all together', bar: 0, bad: !T.gone } : { text: S.dark ? `Night: ${left > 1 ? 'the forest is still watched. Rest, and wait for the morning' : 'leave by the western gate'}. Morning in ${clock(S.left)}` : `Day: show the Maharana and his men in the east and south. Night in ${clock(S.left)}`, bar: T.faith, bad: T.faith < 0.3 }, // the bar: what the enemy believes
      { text: `Water in the cistern: ${Math.ceil(T.water)}%`, bar: T.water / 100, bad: T.water < 30 },
      T.gone ? 'Nobody needs to be seen on the walls now' : T.known ? 'They know that the Maharana is leaving' : `${T.faith < 0.3 ? 'They think the Maharana will leave' : 'They think he will stay'}. Men in the east and south: ${T.men || 0}, ${EYES[g.difficulty] || 9} needed`,
      `Guard posts in the forest: ${left} of 4`,
      ...(S.dark && !T.fires && !T.known && !T.gone && left < 2 ? ['Fires on the wall, lit only once, hide for 75 seconds that he leaves'] : []),
      T.gone ? `Maharana Pratap is safe. Others: ${others} of ${NEED}` : `Bring Maharana Pratap${health(P)} and ${NEED} men to the western hills. Safe: ${others}`,
    ];
  },
  risks: (g) => { const T = g.task, others = Math.max(0, (T.through || 0) - (T.gone ? 1 : 0)), n = soldiers(g, 0).filter((u) => u.type !== 'pratap').length; return [T.gone ? { text: 'Maharana Pratap is safe' } : alive('Maharana Pratap', mine(g, 0, 'pratap')[0]), { text: `Water ${Math.ceil(T.water)}%`, bad: T.water < 30 }, atLeast(others + n, NEED, true)]; },

  truth: '<b>What happened at Kumbhalgarh:</b> Shahbaz Khan laid siege to it in October 1577. The fort fell on 3 April 1578, by the usual account after about six months, though Padshah Akbar’s chronicle tells of a quick fall. A shortage of water is given as one reason; the chronicle tells of a large gun that burst inside the fort. Shahbaz Khan found the fort, but not Maharana Pratap: he had already got away. A Mughal book written much later says that he went in the clothes of a wandering holy man, so that nobody would know him, but this is not certain. The fires on the wall are our invention. Gogunda and Udaipur were taken too, and Shahbaz Khan came back to Mewar more than once in the following years. The Maharana was driven from refuge to refuge. Later Mewar told that he lived on bread made of grass seed; that is legend. It is more certain that his minister Bhamashah, a Jain, gave him money at the worst time. Some years later, most say in 1583, Kumbhalgarh was the Maharana’s again.',
  ending(g) {
    if (g.over === 'victory') return ['The nest is empty', 'When they broke the gate, there was a dry cistern, a cold hearth, and nobody they had come for.'];
    return { fallen: ['Maharana Pratap is wounded and carried away', 'His men carried him back behind the wall. Now there was no way out of the fort.'], alone: ['Maharana Pratap is alone', 'He had reached the hills, but too few had come with him to begin again.'], few: ['Too few are left', 'Too few men were left to go with the Maharana into the hills.'] }[g.task.end || 'fallen'];
  },
};

// ================================================================ The Last Hunt, 1584 to 1586
// The hills between Udaipur, Gogunda and Chavand, a whole country at about 800 m to a tile: docs/places/lasthunt.md. Six camps lie round it; the camp goes from one to the next. In the middle, at Zawar, the paths meet.
const GLADES = ['Awargarh', 'Ubeshwar', 'Girwa', 'Dhebar', 'Chavand', 'Parsad'].map((name) => ({ name, at: forest.marks[name] }));
const MIDST = forest.marks.Zawar, HOLDS = [{ name: 'Udaipur', at: forest.marks.Udaipur }, { name: 'Gogunda', at: forest.marks.Gogunda }]; // the two posts
const FRUIT = [[-4.5, -1.5], [-3.5, -3.5], [-1.5, -4.5], [3.5, -4]], SMOKE = { easy: 140, standard: 118, hard: 102 }, PATIENCE = 500;
const isFruit = (x, y) => GLADES.some(({ at: [a, b] }) => FRUIT.some(([i, j]) => Math.floor(a + i) + 0.5 === x && Math.floor(b + j) + 0.5 === y));
const COLUMN = [['rajput', 2], ['mughalhorse', 2], ['matchlockman', 2]], SWEEP = [2, 4, 5], OUT = spot(...forest.marks.Out);

// When both towns are free the soldiers of the smaller posts come once more. That he took back Mohi, Mandal and dozens of small posts is told; that their men gathered before Udaipur is ours.
const RALLY = [[{ mughalhorse: 5, swordsman: 6 }, 'The soldiers of the small posts have gathered on the plain. They want Udaipur back. Meet them before the town!'], [{ swordsman: 7, spearman: 5, matchlockman: 3 }, 'The men from Mohi and Mandal come behind them, on foot. These are the last!']], RALLIES = { easy: 0.8, standard: 1, hard: 0.95 }, RESTS = 28, WAITS = 170; // WAITS: seconds until the soldiers of a town that nobody attacks come out themselves

export const lasthunt = {
  names: NAMES, flags: FLAGS, weather: 'haze', nobuild: true,
  land: forest.with({ woods: 'hills', starts: [GLADES[0].at, MIDST], keep: () => true, trees: { edge: 0.2, hill: 0.16, plain: 0.03 }, grow(x, y, rnd) { return isFruit(x, y) ? 'berry' : forest.grow.call(this, x, y, rnd); } }),
  story: 'Once more an army came for Maharana Pratap, and once more a Rajput led it: Jagannath Kachhwaha of Amber. He had three columns and good guides, and Udaipur and Gogunda were in Mughal hands. The Maharana had a camp in the hills between there and Chavand, some families who trusted him, and one skill, to be somewhere else when they came. Light the fires, gather the grain, and move before the smoke betrays the camp. If Jagannath goes home without the Maharana, nobody else will be sent. Then both towns can be free again.',
  hint: 'Gather, build and train soldiers first. Then move the camp before its smoke is seen.',
  village: { standard: { war: { tire: 700 } }, hall: false, at: [35, 63], guard: 1, most: 80, folk: [], gift: 1, comes: 'The three columns set out', near: 'The Bhils on the hilltops have seen dust. It will not be long.', here: 'Three columns are in the hills. From now on every fire can be seen.', raises: { camp: ['villager', 'bhil', 'mewarhorse'], barracks: ['spearman', 'swordsman'], range: ['bhil'], stable: ['mewarhorse', 'rajput'] }, camp: { king: ['jagannath'], name: 'the camp of Jagannath Kachhwaha' } },

  setup(g) {
    begin(g, { at: 0, smoke: 0, patience: 1, lost: 0, moves: 0, cols: SWEEP.map((n) => ({ to: n, wait: -40, n: 0 })), said: 0, posts: HOLDS.map(() => ({ n: 0 })) });
    g.players[1].age = 4; g.players[0].res.food = { easy: 280, hard: 320 }[g.difficulty] || 200; know(g, forest.open); pitch(g);
    const at = spot(...GLADES[0].at); for (const u of put(g, 'villager', 0, at.x - 1, at.y - 3, 5, 5)) u.fled = u.family = true;
    for (const u of put(g, 'pratap', 0, at.x + 3, at.y + 1)) if (g.difficulty === 'hard') u.hp = u.maxHp = Math.round(u.maxHp * 1.25); // his few men stand looser now, and on Hard everybody goes for him
    put(g, 'amarsingh', 0, at.x + 3, at.y + 3); put(g, 'mewarhorse', 0, at.x + 1, at.y + 4, 7, 3); put(g, 'bhil', 0, at.x - 3, at.y + 3, 6, 3);
    SWEEP.forEach((n, k) => { const p = spot(...GLADES[n].at); for (const [type, m] of [...(k === 1 ? [['jagannath', 1]] : []), ...COLUMN]) for (const u of put(g, type, 1, p.x, p.y, type === 'jagannath' ? 1 : many(g, g.difficulty === 'hard' ? m * 0.88 : m), 3)) { u.col = k; g.task.cols[k].n++; } });
    HOLDS.forEach((h, k) => {
      const [x, y] = h.at.map(Math.round); raise(g, 'tower', 1, O + x - 3, O + y - 3); raise(g, 'house', 1, O + x + 1, O + y - 4); raise(g, 'storehouse', 1, O + x - 4, O + y + 1);
      for (const u of station([...put(g, 'swordsman', 1, O + x + 1, O + y + 1, many(g, 9), 3), ...put(g, 'matchlockman', 1, O + x - 1, O + y, many(g, 7), 3), ...put(g, 'mughalhorse', 1, O + x + 2, O + y + 3, many(g, 5), 3)])) { u.hold = k; g.task.posts[k].n++; }
    });
    mapped(g);
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pratap', 'Maharana Pratap'), foes = soldiers(g, 1), dt = g.time - (T.now ?? g.time), camp = g.byId.get(T.camp), folk = mine(g, 0, 'villager').filter((u) => u.family), at = spot(...GLADES[T.at].at); T.now = g.time;
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'Gather food. Choose the camp to train Bhil archers and riders. When the enemy sees its smoke, move away.'); }
    for (const u of folk) { // families: nobody harms them, and they know their work
      u.fled = true;
      if (camp && !u.order) { const n = g.findNode(at.x, at.y, 'food', 9, u); if (n) g.cmdGather([u], n); }
    }

    // on the way, and set up again
    if (T.move) {
      const carts = mine(g, 0, 'supplycart'), slow = g.time > T.move + 75; for (const c of [...carts, ...folk]) if (!c.order && far(c, at) > 4) g.cmdMove([c], at.x + (c.id % 3) - 1, at.y + (c.id % 2), false);
      if (slow || carts.every((c) => far(c, at) < 4.5)) { for (const c of carts) leave(g, c); T.move = 0; pitch(g); say(g, 'The tents stand again, and the hearth is lit.'); }
    } else if (camp) {
      const was = T.smoke; T.smoke = Math.min(1, T.smoke + dt / (SMOKE[g.difficulty] || 100)); camp.smokes = T.home ? 0.3 : 0.25 + T.smoke * 0.75;
      if (was < 0.6 && T.smoke >= 0.6 && !T.home) say(g, 'The smoke of the hearths rises above the trees. Think of moving on.', true);
    }

    // the three columns: they search one clearing after another; when they see smoke, the nearest goes there
    if (!T.home) {
      const live = T.cols.map((c, k) => ({ c, k, men: foes.filter((u) => u.col === k) }));
      if (T.smoke >= 1 && camp && g.time > (T.call || 0)) { // as long as it smokes, one after another comes
        T.call = g.time + 30; const c = live.filter((q) => q.men.length && !q.c.seek).sort((a, b) => far(a.men[0], at) - far(b.men[0], at))[0];
        if (c) { T.after = c.k + 1; c.c.to = T.at; c.c.wait = 0; c.c.seek = 1; say(g, 'They have seen the smoke! Soldiers are coming to the camp. Move, or they will never give up.', true); ping(g, c.men[0]); }
      }
      for (const { c, k, men } of live) {
        if (!men.length) {
          if (c.n) { c.n = 0; c.back = g.time + (g.difficulty === 'hard' ? 95 : 70); if (T.smoke < 1) T.patience -= 0.05; if (T.after === k + 1) T.after = 0; say(g, 'One of his columns is beaten. He will send a stronger one.'); }
          else if (g.time > c.back) { T.fresh = (T.fresh || 0) + 1; const more = 1 + 0.08 * T.fresh; for (const [type, m] of COLUMN) for (const u of put(g, type, 1, OUT.x - 3, OUT.y + 2, many(g, m * more), 4)) { u.col = k; c.n++; } c.wait = c.seek = 0; ping(g, OUT); say(g, 'A fresh column comes from the plain of Mewar.', true); }
          continue;
        }
        const to = spot(...GLADES[c.to].at), head = men.reduce((s, u) => s + (far(u, to) < 5.5 ? 1 : 0), 0) >= Math.max(1, men.length * 0.6);
        if (head) {
          c.wait += dt;
          if (c.seek && !(camp && c.to === T.at) && c.wait > 3) { c.seek = 0; T.after = 0; T.patience -= 0.13; T.cold = (T.cold || 0) + 1; say(g, ['Cold ashes. They have come too late.', 'Again an empty camp. His men begin to grumble.', 'Only ashes again. His guides look at one another.'][Math.min(2, T.cold - 1)]); }
          if (c.wait > (c.seek ? 30 : 16)) { c.wait = 0; c.seek = 0; const next = (c.to + (g.rnd() < 0.5 ? 1 : 5)) % 6, other = (next === (c.to + 1) % 6 ? c.to + 5 : c.to + 1) % 6; c.to = live.some((q) => q.k !== k && q.c.to === next) || (next === T.at && T.smoke < 0.3) ? other : next; if (c.to === T.at && camp) { say(g, 'A column turns towards the camp!', true); ping(g, men[0]); } }
        }
        for (const u of men) { if (u.order && u.order.t === 'attack') continue; if (far(u, to) > 5 && !u.order) g.cmdMove([u], to.x + (u.id % 5) - 2, to.y + (u.id % 4) - 1, true); }
        if (g.time > (c.ping || 0)) { c.ping = g.time + 14; ping(g, men[0]); } // the Bhils on the hilltops tell where they are
      }
      if (T.smoke < 1) T.patience -= dt / PATIENCE; // as long as they see the smoke, they have hope
      const J = mine(g, 1, 'jagannath')[0];
      if (J && J.fled && !T.beaten) { T.beaten = 1; T.patience -= 0.15; say(g, 'Jagannath Kachhwaha is wounded and is led off the field.'); }
      if (T.patience <= 0) {
        T.home = g.time; T.patience = 0; T.after = 0; for (const u of foes) if (u.col !== undefined) u.fled = true; else if (u.hold !== undefined && u.id % 2) { u.post = null; u.fled = true; u.col = 9; T.posts[u.hold].n--; u.hold = undefined; }
        const to = spot(...GLADES[T.at].at); put(g, 'bhamashah', 0, to.x + 2, to.y + 2); put(g, 'mewarhorse', 0, to.x + 3, to.y + 3, 6, 3); put(g, 'swordsman', 0, to.x, to.y + 4, 6, 3); cheer(g, 1);
        say(g, 'Jagannath Kachhwaha goes home! Bhamashah brings twelve men. Now take back Udaipur and Gogunda.'); HOLDS.forEach((h) => ping(g, spot(...h.at)));
      }
    }
    if (T.home) for (const u of mine(g, 1)) if (u.col !== undefined) { if (far(u, OUT) < 14 || g.time > T.home + 25) leave(g, u); else go(g, [u], OUT); }

    // the camp is lost when they stand in it and nobody drives them out
    if (camp) {
      const in_ = near(g, 1, camp, 4.5).length, own = near(g, 0, camp, 7).length; T.fire = in_ && in_ > own ? (T.fire || 0) + dt : Math.max(0, (T.fire || 0) - dt);
      if (T.fire > 6) {
        T.lost++; T.fire = 0; strike(g, camp); T.camp = 0; T.after = 0; T.smoke = 0; const p = g.players[0].res; p.food = Math.floor(p.food / 2); g.events.push({ type: 'collapse', x: camp.x, y: camp.y, owner: 0, size: 3 });
        T.at = GLADES.map((q, n) => n).sort((a, b) => safest(g, b) - safest(g, a))[0]; T.move = g.time; const to = spot(...GLADES[T.at].at);
        for (const c of put(g, 'supplycart', 0, camp.x, camp.y + 3, 2, 2)) { c.fled = true; } for (const u of [...folk, ...mine(g, 0, 'supplycart')]) g.cmdMove([u], to.x, to.y, false);
        say(g, `The camp is lost, and half the grain with it. The families escape to ${GLADES[T.at].name}.`, true); ping(g, to);
      }
    }

    // the two posts
    // when nobody comes to take the towns, their soldiers come out and look for the Maharana, first those of Gogunda: the battle does not stay open
    if (T.home && !T.free) { const k = [1, 0].find((n) => !T.posts[n].taken), q = T.posts[k], busy = foes.some((u) => u.hold !== undefined && u.lastHit && g.time - u.lastHit < 20); if (busy) T.still = g.time; else if (q && !q.out && g.time > Math.max(T.home, T.still || 0, ...T.posts.map((o) => o.taken || 0)) + WAITS) { q.out = g.time; for (const u of foes) if (u.hold === k) u.post = null; const h = spot(...HOLDS[k].at); ping(g, h); say(g, `Nobody has come to ${HOLDS[k].name}. Now its soldiers march out and look for the Maharana!`, true, h); } }
    T.posts.forEach((p, k) => {
      if (p.taken) return; const men = foes.filter((u) => u.hold === k), h = spot(...HOLDS[k].at); if (p.out) { const w = P || soldiers(g, 0)[0]; for (const u of men) if (!u.order && w) { if (far(u, w) > 12) g.cmdMove([u], w.x + (u.id % 5) - 2, w.y + (u.id % 3) - 1, true); else hunt(g, [u]); } } else guard(g, men, T.home ? 10 : 4.5);
      if (men.length > Math.max(1, p.n * 0.25)) return;
      p.taken = g.time; for (const u of men) { u.post = null; u.fled = true; u.away = g.time + 12; }
      for (const b of g.active) if (b.kind === 'building' && b.owner === 1 && !b.dead && b.def.atk && far(b, h) < 12) g.kill(b);
      if (!T.home) T.patience -= 0.1; cheer(g, 0.5); say(g, `${HOLDS[k].name} is free again.${men.length ? ' Its last soldiers put down their weapons and go home.' : ''}`);
    });
    for (const u of mine(g, 1)) if (u.away) { if (g.time > u.away) leave(g, u); else if (!u.order) g.cmdMove([u], O + MIDST[0], O + MIDST[1], false); }

    mend(g); wounded(g);
    if (!P) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.lost >= (g.difficulty === 'easy' ? 4 : 3)) { T.end = 'camp'; g.over = 'defeat'; } else if (T.home && T.posts.every((p) => p.taken)) this.rally(g);
  },
  rally(g) { // the last fight, before Udaipur
    const T = g.task, U = spot(...HOLDS[0].at), foes = soldiers(g, 1).filter((u) => u.rally), at = { x: U.x + 9, y: U.y - 11 }, own = soldiers(g, 0); if (!T.free) { T.free = g.time; T.rally = 0; const men = [...put(g, 'swordsman', 0, U.x, U.y + 3, 5, 3), ...put(g, 'bhil', 0, U.x - 2, U.y + 3, 4, 2)]; ping(g, U); say(g, `Both towns are free. ${men.length} men of Udaipur join you. Come to the town and rest, for riders have been seen on the plain.`, false, U); }
    const wait = Math.max(0, T.free + RESTS + 12 - g.time); if (!T.rally) { for (const u of own) if (u.hp < u.maxHp && g.time - (u.lastHit || -99) > 5) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.025); T.rallyIn = wait; if (wait) return; }
    const few = foes.length <= (T.rallied || 0) * 0.3;
    if (T.rally < RALLY.length && (!T.rally || few || g.time > T.rallyAt + 70)) { const [men, words] = RALLY[T.rally]; for (const [type, n] of Object.entries(men)) for (const u of put(g, type, 1, at.x, at.y, many(g, n * RALLIES[g.difficulty]), 5)) u.rally = 1; T.rally++; T.rallyAt = g.time; T.rallied = mine(g, 1).filter((u) => u.rally && !u.fled).length; ping(g, at); say(g, words, true, at); return; }
    for (const u of foes) if (!u.order) { const v = own.filter((q) => far(q, u) < 12).sort((a, b) => far(a, u) - far(b, u))[0] || (foes.length < 4 && own.sort((a, b) => far(a, u) - far(b, u))[0]); if (v) g.cmdAttack([u], v); else if (far(u, U) > 5) g.cmdMove([u], U.x + (u.id % 5) - 2, U.y + (u.id % 3) - 1, true); else { const w = own.sort((a, b) => far(a, u) - far(b, u))[0]; if (w) g.cmdMove([u], w.x, w.y, true); } } // nobody waits in the town for ever: they look for the Maharana
    if (T.rally >= RALLY.length && few && g.time > T.rallyAt + 5) { for (const u of foes) u.fled = true; g.over = 'victory'; }
  },
  rings: (g) => (g.task.move ? [{ ...spot(...GLADES[g.task.at].at), r: 6, name: 'The new camp' }] : g.task.free ? [{ ...spot(...HOLDS[0].at), r: 6 }] : g.task.home ? HOLDS.filter((h, k) => !g.task.posts[k].taken).map((h) => ({ ...spot(...h.at), r: 6, bad: true })) : []), // the posts that are still theirs
  acts(g) {
    const T = g.task; if (T.home || T.move || !g.byId.get(T.camp)) return [];
    return [5, 1].map((d) => (T.at + d) % 6).map((n) => ({ key: 'to' + n, label: `Move camp: ${GLADES[n].name}` }));
  },
  act(g, key) {
    const T = g.task, n = +key.slice(2), camp = g.byId.get(T.camp); if (!key.startsWith('to') || !camp || T.move || T.home || !GLADES[n]) return;
    strike(g, camp); T.camp = 0; T.at = n; T.move = g.time; T.smoke = 0; T.call = 0; T.moves++; T.fire = 0; const to = spot(...GLADES[n].at);
    for (const c of put(g, 'supplycart', 0, camp.x, camp.y + 1, 2, 2)) c.fled = true;
    for (const u of [...mine(g, 0, 'supplycart'), ...mine(g, 0, 'villager').filter((u) => u.family)]) g.cmdMove([u], to.x + (u.id % 3) - 1, to.y + (u.id % 2), false);
    say(g, `The tents are packed. The families go to ${GLADES[n].name}. Ride with them.`); ping(g, to);
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'pratap')[0], camp = g.byId.get(T.camp), foes = soldiers(g, 1).filter((u) => u.col !== undefined), here = spot(...GLADES[T.at].at), d = foes.reduce((m, u) => Math.min(m, far(u, here)), 99), out = [];
    if (T.free) { const n = soldiers(g, 1).filter((u) => u.rally).length; out.push(T.rally ? { text: `Hold Udaipur: ${n} still fight`, bar: 1 - n / Math.max(1, T.rallied) } : `Gather at Udaipur. They come in ${clock(T.rallyIn || 0)}`); }
    else if (T.home) out.push({ text: `Take back the posts: ${T.posts.map((p, k) => `${HOLDS[k].name} ${p.taken ? 'is free' : 'is still theirs'}`).join(', ')}`, bar: T.posts.filter((p) => p.taken).length / 2 });
    else {
      out.push(camp ? { text: T.after ? 'They have seen the smoke: move!' : `Smoke of the camp${d < 99 ? `. Nearest column: ${Math.round(d)} steps` : ''}`, bar: T.smoke, bad: true } : `On the way to ${GLADES[T.at].name}`);
      out.push({ text: 'Patience of Jagannath Kachhwaha', bar: T.patience, bad: true });
      if (T.posts.some((p) => p.taken)) out.push(`Posts taken: ${T.posts.filter((p) => p.taken).length} of 2`);
    }
    if (T.lost) out.push(`Camps lost: ${T.lost} of ${g.difficulty === 'easy' ? 4 : 3}`);
    out.push(`Keep Maharana Pratap safe${health(P)}`);
    return out;
  },

  truth: '<b>What happened from 1584 to 1586:</b> Padshah Akbar sent Jagannath Kachhwaha of Amber against Mewar; most books say in 1584, some in 1585. He did not catch Maharana Pratap. The Padshah’s chronicle has only a few lines on it: the army marched on the Maharana’s home, he came out by another valley, and there was no victory. Later writers of Mewar even speak of a victory of their own. From 1585 the Padshah lived in Lahore and looked to the north-west, and no other great army came in the Maharana’s lifetime. He took back Udaipur, Gogunda, Mohi, Mandal and many smaller posts; one count is thirty-six, another eighty-six. He ruled from Chavand in the southern hills, and painters worked there, one of them called Nasiruddin. Chittor and Mandalgarh he never regained. He died on 19 January 1597, as is reported after an injury while hunting. His son, Maharana Amar Singh, fought on until 1615 and then made peace, on terms that spared the Maharanas from standing at court. So in the end Mewar did yield, but not in the Maharana’s time.',
  ending(g) {
    if (g.over === 'victory') return ['The hunt is over', `He searched the whole forest and found ashes. ${g.task.moves ? `The Maharana moved his capital ${g.task.moves === 1 ? 'once' : `${g.task.moves} times`}. ` : ''}Now it could stay where it was.`];
    return g.task.end === 'camp' ? ['No fire is left', 'The families had lost too many camps and left the forest. Without them nobody could stay there.'] : ['Maharana Pratap is wounded and carried away', 'His men brought him away under the trees. The hunters had the valley.'];
  },
};
// the camp is set up in the clearing where the people are now
function pitch(g) { const [x, y] = GLADES[g.task.at].at.map(Math.round), b = raise(g, 'camp', 0, O + x - 1, O + y - 1); g.stepAside([b]); g.task.camp = b.id; g.task.smoke = 0; b.rally = null; g.players[0].popCap = 45; }
// the tents are taken down: no ruin stays, and what was being paid for is given back
function strike(g, b) { for (let n = b.queue.length - 1; n >= 0; n--) g.cmdCancel(b, n); g.stand(b, false); b.dead = true; }
const safest = (g, n) => soldiers(g, 1).reduce((m, u) => Math.min(m, far(u, spot(...GLADES[n].at))), 99);
