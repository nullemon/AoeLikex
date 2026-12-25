// Shivaji, The Storm: the night in Pune, 5 April 1663. Facts and sources: docs/campaigns.md, section 6; the ground and the town: docs/places/pune.md.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, station, leave } from './kit.js';
import { UNITS } from '../data.js';
import { many, far, know, mapped, ping, calm, go } from './pratap_land.js';
import { begin, tiles } from './shivaji_land.js';
import town from '../lands/pune.js';

const at = (x, y) => tiles([x, y]);
// The house and its court, square to the compass. North is y smaller.
const COURT = { x0: 25, y0: 33, x1: 37, y1: 43 }, KITCHEN = at(29.5, 32), HOLE = [29, 33], WINDOW = [[37, 38], [37, 39]], ROOMS = at(29.5, 35), BED = at(35.4, 38.5), EXIT = at(4, 56.5), CAMP = tiles(town.marks.Camp), SQUARE = at(46.5, 25);
const inCourt = (u) => u.x > O + COURT.x0 + 1 && u.x < O + COURT.x1 && u.y > O + COURT.y0 + 1 && u.y < O + COURT.y1;
// The houses, street by street: [x, y] of the first one, how many across and down; two tiles each. Yards and lanes lie between them.
const HOUSES = [[15, 34, 1, 3], [18, 33, 2, 1], [19, 37, 1, 3], [15, 41, 1, 1], [16, 26, 3, 1], [17, 21, 2, 2], [23, 26, 2, 1], [23, 21, 2, 1], [30, 26, 2, 1], [35, 25, 2, 2], [30, 21, 1, 2], [34, 20, 3, 1],
  [31, 13, 2, 1], [36, 12, 1, 3], [22, 14, 2, 2], [43, 13, 2, 2], [49, 12, 1, 2], [43, 19, 2, 1], [49, 18, 2, 1], [51, 23, 1, 3], [43, 31, 2, 2], [43, 37, 1, 3], [47, 37, 2, 1], [47, 41, 2, 1], [49, 31, 2, 2], [54, 29, 1, 3], [54, 38, 1, 2],
  [23, 49, 2, 2], [30, 49, 3, 1], [31, 53, 2, 1], [37, 50, 1, 2], [43, 49, 2, 2], [49, 49, 2, 1], [50, 53, 1, 1]];
const LAMPS = [[33, 45], [43.5, 44], [11, 45], [43, 57], [45, 28], [38, 29], [52, 44]]; // seven street lamps; whoever stands beside one can put it out
const POSTS = [[31, 45.5, 3], [42, 45, 2], [11, 48.5, 2], [41, 57, 2], [51, 28.5, 2]]; // the watch: before the gate, at the crossing, at the west end, at the south end, behind the square
const ROUNDS = [[[23, 31], [23, 45.5], [39.5, 45.5], [39.5, 31]], [[41, 15], [41, 29.5], [52.5, 29.5], [52.5, 17]]]; // two pairs with a lamp, each on its round
const WEDDING = [[8, 48], [22, 46.5], [40, 46.5], [41, 40], [41, 27], [46.5, 25]];
const MIDNIGHT = 105, BREAK = 15, LEAST = { easy: 10, standard: 12, hard: 14 }, UP = { easy: 26, standard: 22, hard: 20 }, NEAR = 6; // seconds until midnight; to break the old window open; men who must come home; seconds until the Khan is up; how close to the wedding nobody asks
const WARY = { easy: 6, standard: 4.5, hard: 4 }; // seconds a watchman looks before he cries out
const short = {}, dim = (type) => (short[type] ||= { ...UNITS[type], los: Math.min(UNITS[type].los, 4), atk: UNITS[type].atk * 0.75 }); // in the night nobody sees far, or strikes as well as by day
const still = (u) => { if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const lampsOf = (g) => g.ents.filter((e) => e.type === 'beacon' && e.lit);
const folk = (g, role) => mine(g, 1, 'villager').filter((u) => u.role === role);
const clearView = (g, a, b) => { const n = Math.ceil(far(a, b) * 2); for (let k = 1; k < n; k++) { const x = a.x + (b.x - a.x) * k / n, y = a.y + (b.y - a.y) * k / n; if (g.map.occ[g.map.idx(Math.floor(x), Math.floor(y))]) return false; } return true; }; // houses and walls stand in the way
const lit = (g, u) => lampsOf(g).some((l) => far(u, l) < 3.4) || mine(g, 1).some((v) => v.lamp && far(u, v) < 2.6);

export const pune = {
  names: ['Marathas', 'Mughals'], flags: ['maratha', 'mughal'], nobuild: true, notrain: true, weather: 'fair',
  land: town.with({ woods: 'plains', starts: [[9, 47], town.marks.Camp], soil: [1.04, 0.9, 0.78], keep: () => true, sights: [['well', 47.5, 22.5], ['cart', 44.5, 23.5], ['cart', 21.5, 24.5], ['haystack', 14.5, 31.5], ['well', 27.5, 47.6], ['haystack', 47.5, 53.5]] }),
  story: 'You know every lane of this town. An army once razed it to the ground, and you were a boy when it was built up again, and with it the red house where you lived with your mother. Now <b>Shaista Khan</b>, uncle of the emperor Aurangzeb, sleeps in that house, and his army is camped outside the town. Nobody can beat that army in the field. But tonight there is a wedding, and the guests have leave to go through the streets with lamps and drums. You are <b>Shivaji</b>, and you walk among them. Two more bands have come in, some as labourers, some in the dress of the Khan’s own soldiers. You want the Khan, not his household.',
  hint: 'Stay close to the wedding until midnight. Behind the house, in the kitchen wall, is an old bricked-up window. Let the servants out before any blow is struck.',
  truth: '<b>What happened in Pune in 1663:</b> Shaista Khan had taken the town in 1660 and lived in the house of Shivaji’s childhood. In the night of 5 April 1663 Shivaji went in with about 400 men; some books give other numbers. A wedding party had leave to pass, and part of his men came in with it. Others were dressed as labourers, or as soldiers of the Maratha lords who served in the Khan’s own army. After midnight they broke into the house. Shaista Khan escaped through a window and lost three fingers; some say four. It was no clean night: his son was killed, and so were several of his wives, servants and soldiers. In the dark of those rooms people died who carried no weapon. In this game that would be a defeat; in truth it happened. The emperor was angry and sent his uncle away to Bengal, which he governed, with a break, until 1688. The house is gone, and nobody knows exactly where it stood. That the way in led through the kitchen wall is often told; the lamps, the watchmen and their rounds are ours.',

  setup(g) {
    begin(g, { seen: 0, brick: 0, hurt: 0, said: 0, home: 0, leg: 0, dark: 0 }); g.players[0].age = 2; // plain houses: it was a small country town
    know(g, (x, y) => town.open(x, y) / 3);
    const built = HOUSES.flatMap(([x, y, a, b]) => Array.from({ length: a * b }, (_, k) => [x + (k % a) * 2, y + Math.floor(k / a) * 2]));
    clear(g, (e) => built.some(([x, y]) => Math.abs(e.x - O - x - 1) < 1.9 && Math.abs(e.y - O - y - 1) < 1.9) || (e.x > O + 22 && e.x < O + 41 && e.y > O + 29 && e.y < O + 47) || far(e, SQUARE) < 5 || far(e, CAMP) < 8 || far(e, EXIT) < 3);
    for (let x = COURT.x0; x <= COURT.x1; x++) for (let y = COURT.y0; y <= COURT.y1; y++) if (x === COURT.x0 || x === COURT.x1 || y === COURT.y0 || (y === COURT.y1 && (x < 29 || x > 32))) { const w = g.canPlace(1, 'wall', O + x, O + y, true) && calm(g.addBuilding('wall', 1, O + x, O + y, true)); if (w && x === HOLE[0] && y === HOLE[1]) w.old = 1; }
    calm(g.addBuilding('gate_x', 1, O + 29, O + 43, true)); calm(raise(g, 'town', 1, O + 31, O + 37)); // the hall itself
    for (const [x, y] of built) if (g.canPlace(0, 'house', O + x, O + y, true)) calm(g.addBuilding('house', 0, O + x, O + y, true));
    calm(raise(g, 'market', 0, O + 47, O + 27)); calm(raise(g, 'storehouse', 0, O + 44, O + 21));
    for (const [x, y, x1, y1] of [[17, 17, 20, 17], [16, 18, 16, 19], [26, 9, 30, 9], [45, 10, 49, 10]]) for (let j = y; j <= y1; j++) for (let i = x; i <= x1; i++) if (g.canPlace(0, 'wall', O + i, O + j, true)) { const w = calm(g.addBuilding('wall', 0, O + i, O + j, true)); w.hp = w.maxHp * 0.3; } // what is left of the old town wall
    for (const [x, y] of LAMPS) { const b = calm(raise(g, 'beacon', 1, O + Math.floor(x), O + Math.floor(y))); if (b) b.lit = true; }
    for (const [x, y] of [[-3, -2], [2, -4], [1, 1], [-5, 2], [6, -1]]) calm(raise(g, 'camp', 1, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y));
    POSTS.forEach(([x, y, n]) => { for (const u of station(put(g, 'spearman', 1, O + x, O + y, many(g, n), 3))) u.watch = 1; });
    ROUNDS.forEach((r, k) => put(g, 'spearman', 1, O + r[0][0], O + r[0][1], 2, 2).forEach((u, n) => { u.round = k; u.leg = 1; u.watch = 1; u.lamp = n ? 0 : 1; }));
    for (const u of station([...put(g, 'swordsman', 1, O + 29, O + 40.5, many(g, 10), 4), ...put(g, 'guardsman', 1, O + 34, O + 41, many(g, 4), 3)])) u.house = 1;
    const quiet = (us, role) => { for (const u of us) { u.fled = true; u.role = role; } return us; };
    quiet(put(g, 'villager', 1, ROOMS.x, ROOMS.y, 7, 4), 'house'); quiet(put(g, 'villager', 1, O + 7, O + 48, 9, 3), 'wedding').forEach((u, n) => { u.lamp = n % 4 ? 0 : 1; });
    put(g, 'shivaji', 0, O + 7, O + 47); for (const [x, y, n, k] of [[6, 47, 6, 1], [36, 68, 12, 2], [8, 28, 12, 3]]) for (const u of put(g, 'mavala', 0, O + x, O + y, n, 3)) u.band = k;
    mapped(g);
  },
  night: (g) => 0.38 + 0.18 * Math.min(1, g.time / MIDNIGHT),
  lights: (g) => [...g.ents.filter((e) => !e.dead && (e.lit || e.type === 'camp' || e.type === 'market')).map((e) => ({ x: e.x, y: e.y, r: e.type === 'beacon' ? 3.6 : 2.6 })), ...mine(g, 1).filter((u) => u.lamp).map((u) => ({ x: u.x, y: u.y, r: 2.4 }))],

  judge(g) {
    const T = g.task, S = hero(g, 'shivaji', 'Shivaji'), us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 60; mend(g);
    const watch = foes.filter((u) => u.watch), guests = folk(g, 'wedding'), rooms = folk(g, 'house'), K = mine(g, 1, 'shaistakhan')[0];
    for (const u of foes) if (u.def.los > 4) u.def = dim(u.type);
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'Your first men walk along with the wedding by themselves, and there nobody asks who they are. Meanwhile bring the two other bands through dark lanes to the back of the house.'); }

    // the wedding goes to the square, and at midnight everybody goes home
    if (guests.length) {
      const p = at(...WEDDING[Math.min(T.leg, WEDDING.length - 1)]), head = guests[0]; if (far(head, p) < 2.2) { T.rest = (T.rest || 0) + dt; if (T.rest > 8 && T.leg < WEDDING.length - 1) { T.leg++; T.rest = 0; } } // at every corner they stop and dance
      const q = at(...WEDDING[T.leg]); guests.forEach((u, k) => { const x = q.x + (k % 3) - 1, y = q.y + Math.floor(k / 3) - 1; if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - x, u.order.y - y) > 1) g.cmdMove([u], x, y, false); });
      us.forEach((u, k) => { // your men walk along of their own accord, until you send them elsewhere
        if (far(u, head) > 8 || !(!u.order || u.order.t === 'wait' || u.order.auto || u.order.along)) return; const x = q.x + (k % 4) - 1.5, y = q.y + (Math.floor(k / 4) % 4) - 1.5; if (!u.order?.along || Math.hypot(u.order.x - x, u.order.y - y) > 1) { g.cmdMove([u], x, y, false); if (u.order) u.order.along = 1; }
      });
      if (g.time > MIDNIGHT) { for (const u of guests) leave(g, u); T.dark = 1; ping(g, S || SQUARE); say(g, 'Midnight. The drums are silent, and for a moment the lanes are full of people going home. Then keep out of the light, and go to the kitchen wall behind the house.'); }
    }

    // the lamps of the streets
    for (const l of lampsOf(g)) { l.pinch = !T.loud && T.dark && us.some((u) => far(u, l) < 1.9) ? (l.pinch || 0) + dt : 0; if (l.pinch > 2) { l.lit = false; if (!T.out) { T.out = 1; say(g, 'The lamp is out. In the dark they see only a few steps.'); } } }

    // does the watch see anybody?
    if (!T.loud) {
      let eye = null; for (const u of us) { if ((T.dark && g.time < MIDNIGHT + 14 && far(u, SQUARE) < 12) || guests.some((v) => far(u, v) < NEAR)) continue; const R = lit(g, u) ? 6 : 2.6; const w = watch.find((v) => far(u, v) < R && clearView(g, v, u)); if (w) { eye = w; break; } }
      T.seen = eye ? T.seen + dt : Math.max(0, T.seen - dt * 0.5);
      if (eye && !T.warned) { T.warned = 1; ping(g, eye); say(g, 'A watchman is looking this way. Out of his light, quickly!', true); }
      for (const w of watch) { if (w.hp < w.maxHp) w.cry = (w.cry || 0) + dt; if (w.cry > 3.5) T.seen = 9; }
      if (T.seen > WARY[g.difficulty]) { T.loud = g.time; ping(g, eye || S || SQUARE); say(g, T.woke ? 'The watch has heard it. Now the drums call the camp!' : 'The watch cries out! Drums in the camp. Now it is a race for the house.', true); }
      for (const u of watch) if (u.round !== undefined) { const r = ROUNDS[u.round], p = at(...r[u.leg]); if (far(u, p) < 1.6) u.leg = (u.leg + 1) % r.length; if (!u.order || u.order.t !== 'move') { const q = at(...r[u.leg]); g.cmdMove([u], q.x, q.y, false); } } else { if (far(u, u.post) > 2 && !u.order) g.cmdMove([u], u.post.x, u.post.y, false); still(u); }
    }
    if (!T.loud && !T.woke) for (const u of [...us, ...foes]) { u.scanT = 3; if (u.owner === 0) still(u); } // before that nobody strikes without your word

    // the bricked-up window
    const old = g.ents.find((e) => e.old && !e.dead);
    if (old) {
      const n = T.dark ? us.filter((u) => far(u, KITCHEN) < 2.6).length : 0; if (n >= 3) { if (!T.brick) say(g, 'Brick by brick, and no noise. If the round comes by, step back into the lane.'); T.brick += dt; }
      if (T.brick > BREAK) { g.kill(old); ping(g, KITCHEN); say(g, 'The old window is open. Behind it is the kitchen, and people are asleep there.'); }
    }
    if (!T.woke && (us.some(inCourt) || T.loud)) {
      T.woke = g.time; ping(g, ROOMS); say(g, us.some(inCourt) ? 'Women and servants start up from their sleep. Nobody here has a weapon. Let them out before the guards come!' : 'The house is awake. The guards run to their weapons.', true);
    }
    if (T.woke) {
      const t = g.time - T.woke, guards = foes.filter((u) => u.house);
      if (t < 8) for (const u of guards) { u.order = null; u.cooldown = Math.max(u.cooldown, 1); u.path = null; still(u); } else hunt(g, guards.filter((u) => !u.fled), us.find(inCourt) || null, 12);
      if (!T.loud && t > 24) T.seen = 9;
    } else for (const u of foes) if (u.house) still(u);

    // the people of the house: they go when they are told, and nobody may come to harm among them
    for (const u of rooms) {
      if (T.free) { if (old) continue; const p = u.y > O + 33.2 ? { x: O + 29.5, y: O + 31.5 } : at(28.5, 19); if (far(u, at(28.5, 19)) < 3) leave(g, u); else go(g, [u], p); if (far(u, p) < 1.6 && u.y < O + 33) go(g, [u], at(28.5, 19)); } else if (T.woke && !old && g.time > T.woke + 9) go(g, [u], { x: O + 30, y: O + 40.5 }); // nobody told them anything: they run into the court, among the blades
      else still(u);
    }
    const danger = !old && rooms.some((r) => [...us, ...foes].some((u) => u.anim === 'attack' && far(u, r) < (T.free ? 2 : 7))); if (danger) { T.hurt += dt; if (!T.cry) { T.cry = 1; ping(g, rooms[0]); say(g, 'Blades in the dark, and unarmed people between them! Let them out!', true); } }
    if (T.hurt > 4) { T.end = 'unarmed'; g.over = 'defeat'; return; }

    // Shaista Khan
    if (T.woke && !T.khan && g.time > T.woke + UP[g.difficulty] - 6) {
      T.khan = g.time; const [k] = put(g, 'shaistakhan', 1, BED.x, BED.y); for (const u of put(g, 'guardsman', 1, BED.x, BED.y + 1, many(g, 4), 2)) u.house = 1; ping(g, k); say(g, 'There he is! They have woken Shaista Khan. He is making for the window in the east wall.', true);
    }
    if (K && T.khan) {
      const t = g.time - T.khan; if (t > 7 && !T.window) { T.window = 1; for (const e of g.ents) if (e.type === 'wall' && !e.dead && WINDOW.some(([x, y]) => Math.floor(e.x) === O + x && Math.floor(e.y) === O + y)) g.kill(e); }
      if (K.fled && !T.struck) { T.struck = g.time; T.loud ||= g.time; ping(g, K); say(g, 'A blow at the window, and he is out. Three of his fingers are left behind. He will not sleep well in this town again. Now home, by the road to the south-west!'); }
      if (T.window) { const p = at(58, 43); if (!K.order || K.order.t !== 'move') g.cmdMove([K], p.x, p.y, false); if (K.x > O + 55) { leave(g, K); T.gone = 1; } }
      else still(K);
      if (T.gone && !T.struck) { T.end = 'whole'; g.over = 'defeat'; return; }
    }

    // the camp wakes
    if (T.loud) {
      T.wave ??= 0; if (g.time > T.loud + 12 + T.wave * 22 && T.wave < 9) {
        T.wave++; const type = T.wave % 2 ? { swordsman: 4 + T.wave, matchlockman: 2 } : { mughalhorse: 4 + T.wave }; ping(g, CAMP);
        for (const [k, n] of Object.entries(type)) for (const u of put(g, k, 1, CAMP.x - 6, CAMP.y - 4, many(g, n), 4)) u.camp = 1;
        if (T.wave === 1) say(g, 'Torches in the camp. They are coming over the stream.', true);
      }
      if (T.struck && !T.cut && g.time > T.loud + 9) { // riders go round the town to shut the road
        T.cut = 1; const p = at(18, 58); for (const u of put(g, 'mughalhorse', 1, p.x, p.y, many(g, 9), 4)) u.bar = 1; ping(g, p); say(g, 'Horsemen have ridden round the town. They are shutting the main street in the west. Keep to the lanes by the river!', true);
      }
      for (const u of foes) if (u.bar) { const t = us.find((v) => far(u, v) < (lit(g, v) ? 8 : 5)), p = at(14 + u.id % 4, 47 + u.id % 3); if (t) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } else if (far(u, p) > 2.5) go(g, [u], p); }
      const seekers = foes.filter((u) => u.camp || u.watch || (u.house && T.struck)), known = us.find((u) => seekers.some((v) => far(u, v) < (lit(g, u) ? 8 : 5) && clearView(g, v, u))); if (known) T.last = { x: known.x, y: known.y, t: g.time };
      const aim = T.last && g.time - T.last.t < 20 ? T.last : { x: BED.x, y: BED.y + 8 };
      for (const u of seekers) { if (u.type === 'shaistakhan' || (u.order && u.order.t === 'attack')) continue; const t = us.find((v) => far(u, v) < 4); if (t) g.cmdAttack([u], t); else if (!u.order || Math.hypot((u.order.x ?? 0) - aim.x, (u.order.y ?? 0) - aim.y) > 5) g.cmdMove([u], aim.x + u.id % 5 - 2, aim.y + u.id % 3 - 1, true); }
    }

    // the way home
    if (T.struck) for (const u of us) if (far(u, EXIT) < 4) { leave(g, u); T.home++; T.last2 = g.time; if (u.type === 'shivaji') { T.king = 1; say(g, 'Shivaji is out of the town. Horses are waiting in the dark.'); } }
    const left = soldiers(g, 0).length, need = LEAST[g.difficulty];
    if (!S && !T.king) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.king && T.home >= need + 1 && (!left || g.time > T.last2 + 14)) { T.end = 'home'; g.over = 'victory'; } else if (left + T.home < need + 1) { T.end = 'few'; g.over = 'defeat'; } else if (g.time > 420) { T.end = 'morning'; g.over = 'defeat'; }
  },

  acts(g) { const T = g.task, old = g.ents.some((e) => e.old && !e.dead), r = folk(g, 'house'); return T.woke && !T.free && !old && r.length && mine(g, 0).some((u) => r.some((v) => far(u, v) < 6)) ? [{ key: 'free', label: 'Let them go' }] : []; },
  act(g, key) { if (key !== 'free' || !pune.acts(g).length) return; g.task.free = g.time; say(g, '“Out with you, through the kitchen, and nobody will touch you.” They run.'); },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'shivaji')[0], need = LEAST[g.difficulty], out = [], rooms = folk(g, 'house').length;
    if (T.struck) out.push(`Out of the town by the road to the south-west: ${T.home} are out, you need Shivaji and ${need} men`);
    else if (T.khan) out.push('Reach Shaista Khan before he is out of the town');
    else if (T.woke) out.push('The guards are up. Find Shaista Khan');
    else if (T.dark) out.push({ text: T.brick ? 'Open the old window in the kitchen wall' : 'Bring at least three men to the kitchen wall, north of the house', bar: Math.min(1, T.brick / BREAK) });
    else out.push('Bring the two other bands to the lane north of the house, out of the light', { text: `Stay with the wedding until midnight: ${clock(Math.max(0, MIDNIGHT - g.time))}`, bar: Math.min(1, g.time / MIDNIGHT) });
    if (!T.loud && T.seen > 0) out.push({ text: 'A watchman is looking at you', bar: Math.min(1, T.seen / WARY[g.difficulty]), bad: true });
    if (rooms && T.woke) out.push(`${rooms} unarmed people are in the house. No harm may come to them`);
    if (T.loud && !T.struck) out.push('The camp is awake'); out.push(`Your men: ${soldiers(g, 0).length}`, { text: `Shivaji${health(S)}`, bar: S ? S.hp / S.maxHp : T.king ? 1 : 0 }); return out;
  },

  ending(g) {
    const T = g.task;
    if (g.over === 'victory') return ['Before the sun is up', `Shivaji and ${T.home - 1} of his men are on the road into the hills. Behind them the drums are still beating, and everybody in the camp is looking for them somewhere else.`];
    return { unarmed: ['The wrong blood', 'Somebody who had no weapon lies on the kitchen floor. You came for the Khan and not for his household. This is not the night you wanted.'], whole: ['He is among his men', 'Shaista Khan reaches the camp unhurt. By morning there are four times as many guards, and no wedding will ever pass that house again.'], morning: ['Daylight', 'The sun is up, and everybody can see who does not belong here.'], few: ['Too few', 'The lanes are full of torches, and hardly anybody finds the way out.'] }[T.end] || ['In the lanes of his childhood', 'Shivaji is hit, and the men who carry him do not get past the last lamp.'];
  },
};
