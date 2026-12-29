// Shivaji, The Storm: the night in Pune, 5 April 1663. Facts and sources: docs/campaigns.md, section 6; the ground and the town: docs/places/pune.md.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, station, leave, alive, atLeast, until, among } from './kit.js';
import { UNITS } from '../data.js';
import { many, far, know, mapped, ping, calm, go } from './pratap_land.js';
import { begin, tiles } from './shivaji_land.js';
import town from '../lands/pune.js';

const P = O + 19, at = (x, y) => ({ x: P + x, y: P + y }); // the land is larger than the usual field: the town keeps its own count of tiles, 19 further in
// The house and its court, square to the compass. North is y smaller.
const COURT = { x0: 24, y0: 29, x1: 40, y1: 44 }, DOOR = 30, KITCHEN = at(30.5, 28), HOLE = [30, 29], WINDOW = [[40, 36], [40, 37]], ROOMS = at(30.5, 31.5), YARD = at(30, 41), BED = at(38, 37), EXIT = at(-8, 64), AWAIT = at(30.5, 22), CAMP = tiles(town.marks.Camp), SQUARE = at(51.5, 26);
const LANES = [[30.5, 27], [21.5, 25.5], [10, 34], [1, 46], [-8, 64]]; // the way home by the small lanes along the river
const nextLane = (u) => { let k = LANES.length - 1; while (k > 0 && !(u.y > at(...LANES[k - 1]).y - 1 && u.x < at(...LANES[k - 1]).x + 2.5)) k--; return k; }; // the first corner that still lies ahead
const inCourt = (u) => u.x > P + COURT.x0 + 1 && u.x < P + COURT.x1 && u.y > P + COURT.y0 + 1 && u.y < P + COURT.y1;
// The houses, street by street: [x, y] of the first one, how many across and down; two tiles each. The main street is six tiles wide, the lanes three or more, the square ten by ten.
const HOUSES = [[14, 30, 2, 1], [16, 35, 1, 2], [13, 36, 1, 1], [14, 42, 2, 1], [17, 20, 2, 1], [24, 19, 1, 2], [20, 15, 2, 1], [25, 13, 1, 1], [33, 20, 2, 1], [34, 13, 1, 2], [39, 20, 1, 1], [39, 13, 1, 1],
  [47, 14, 2, 1], [54, 13, 1, 2], [47, 18, 1, 1], [47, 35, 2, 1], [54, 35, 2, 1], [47, 40, 1, 2], [52, 41, 2, 1], [22, 55, 2, 1], [28, 56, 1, 2], [33, 55, 2, 1], [39, 56, 1, 1], [20, 60, 1, 1], [48, 55, 2, 1], [55, 55, 1, 2], [49, 60, 1, 1]];
const LAMPS = [[35, 46], [47, 46], [11, 46], [47, 58], [47, 30], [42, 27], [57, 45]]; // seven street lamps; whoever stands beside one can put it out
const POSTS = [[32, 47, 3], [44.5, 47.5, 2], [11, 50, 2], [44, 58, 2], [56, 32.5, 2]]; // the watch: before the gate, at the crossing, at the west end, at the south end, behind the square
const ROUNDS = [[[22, 27], [22, 48], [41.7, 48], [41.7, 27]], [[45, 33], [45, 45.5], [58.5, 45.5], [58.5, 33]]]; // two pairs with a lamp, each on its round
const WEDDING = [[8, 49], [22, 49.5], [43, 49.5], [44, 40], [44, 27.5], [51.5, 26]];
const MIDNIGHT = 105, BREAK = 15, LEAST = { easy: 8, standard: 9, hard: 14 }, UP = { easy: 40, standard: 36, hard: 22 }, NEAR = 6; // seconds until midnight; to break the old window open; men who must come home; seconds until the Khan is up; how close to the wedding nobody asks
// The rooms of the house are ours, too; that they fought from room to room is told.
const DOORS = [[27.5, 33], [37.5, 32], [27.5, 41]], SEARCH = 13, BEHIND = { swordsman: 3, spearman: 2 }, SON = { swordsman: 5, guardsman: 2 }, LANE = { swordsman: 5, spearman: 4 }, MORNING = 600; // three doors of the house; seconds three men need to search behind one; who sleeps behind two of them; those who come with the son of the Khan; the last watch across the lane; until it is day
const WARY = { easy: 6, standard: 4.5, hard: 3.5 }; // seconds a watchman looks before he cries out
const short = {}, dim = (type) => (short[type] ||= { ...UNITS[type], los: Math.min(UNITS[type].los, 4), atk: UNITS[type].atk * 0.75 }); // in the night nobody sees far, or strikes as well as by day
const still = (u) => { if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const lampsOf = (g) => g.active.filter((e) => e.type === 'beacon' && e.lit);
const folk = (g, role) => mine(g, 1, 'villager').filter((u) => u.role === role);
const clearView = (g, a, b) => { const n = Math.ceil(far(a, b) * 2); for (let k = 1; k < n; k++) { const x = a.x + (b.x - a.x) * k / n, y = a.y + (b.y - a.y) * k / n; if (g.map.occ[g.map.idx(Math.floor(x), Math.floor(y))]) return false; } return true; }; // houses and walls stand in the way
const lit = (g, u) => lampsOf(g).some((l) => far(u, l) < 3.4) || mine(g, 1).some((v) => v.lamp && far(u, v) < 2.6);

// until the alarm: how far every watchman near our men sees (one ring for two who walk together)
const watchers = (g) => { const T = g.task, us = soldiers(g, 0); if (T.loud || T.woke) return []; return mine(g, 1).filter((u) => u.watch && !u.fled && us.some((v) => far(u, v) < 15)).sort((a, b) => (b.lamp || 0) - (a.lamp || 0)).filter((u, k, l) => l.findIndex((v) => far(u, v) < 3) === k).map((u) => ({ x: u.x, y: u.y, r: u.lamp ? 4 : 2.8, bad: true, name: 'The watch' })); };
const foesAhead = (g) => { const S = mine(g, 0, 'shivaji')[0]; return S && mine(g, 1).some((u) => u.shut && !u.fled && far(u, S) < 22); };

export const pune = {
  doors: (g) => DOORS.map(([x, y], k) => ({ ...at(x, y), done: ((g.task.doors || [])[k] || 0) >= SEARCH })), // for the practice players
  names: ['Marathas', 'Mughals'], flags: ['maratha', 'mughal'], weather: 'fair',
  village: { standard: { war: { tire: 700 } }, guard: 1, gift: 1, hard: { foes: 1, war: { rest: 420, gap: 240, men: 5, part: 0.14, more: 0.35, most: 22, camp: 0.2, least: 7, gift: 2.4 } }, most: 90, dusk: 0.3, camp: { king: [] }, comes: 'The night of the wedding', near: 'The wedding guests light their lamps. One minute more.', here: 'The wedding sets out through the town, and the Maharaj walks among the guests.', raises: { town: ['villager'], barracks: ['mavala', 'pattabaz'], range: ['archer'] } },
  land: town.with({ woods: 'plains', starts: [[28, 67], town.marks.Camp], soil: [1.04, 0.9, 0.78], keep: () => true, sights: [['well', 74.5, 44.5], ['cart', 66.5, 41.5], ['cart', 33.5, 41.5], ['haystack', 31.5, 53.5], ['haystack', 66.5, 79.5]] }),
  story: '<b>Shivaji Maharaj</b> knew every lane of Pune. An army had once torn the town down to the ground, and he was a boy when it was built up again, and with it the red house where he lived with his mother, Rajmata Jijabai. Now <b>Shaista Khan</b>, uncle of the emperor Aurangzeb, slept in that house, and his army was camped outside the town. Nobody could beat that army in the field. But that night there was a wedding, and the guests had leave to go through the streets with lamps and drums. Shivaji Maharaj walked among them. Two more bands had come in, some as labourers, some in the dress of the Khan’s own soldiers. They had come for the Khan, not for his household.',
  hint: 'Stay with the wedding until midnight. Then open the old kitchen window. Let the servants out before you fight.',
  truth: '<b>What happened in Pune in 1663:</b> Shaista Khan had taken the town in 1660 and lived in the house of Shivaji Maharaj’s childhood. In the night of 5 April 1663 the Maharaj went in with about 400 men; some books give other numbers. It is told that a wedding party had leave to pass, and that part of his men came in with it. Others were dressed as labourers, or as soldiers of the Maratha lords who served in the Khan’s own army. After midnight they broke into the house. Shaista Khan escaped, most books say through a window, and lost three or four fingers; others say only one. It was no clean night: his son was killed, and so were several of his wives, servants and soldiers. In the dark of those rooms people died who carried no weapon. In this game that would be a defeat; in truth it happened. The emperor was angry and sent his uncle away to Bengal, which he governed, with a break, until 1688. The house is gone, and nobody knows exactly where it stood. That the way in led through the kitchen wall is often told; the lamps, the watchmen and their rounds are ours.',

  setup(g) {
    begin(g, { seen: 0, brick: 0, hurt: 0, said: 0, home: 0, leg: 0, dark: 0 }); g.players[0].age = 2; // plain houses: it was a small country town
    know(g, (x, y) => town.open(x, y) / 3);
    const built = HOUSES.flatMap(([x, y, a, b]) => Array.from({ length: a * b }, (_, k) => [x + (k % a) * 2, y + Math.floor(k / a) * 2]));
    clear(g, (e) => built.some(([x, y]) => Math.abs(e.x - P - x - 1) < 1.9 && Math.abs(e.y - P - y - 1) < 1.9) || (e.x > P + 20 && e.x < P + 44 && e.y > P + 25 && e.y < P + 52) || far(e, SQUARE) < 7 || far(e, CAMP) < 8 || far(e, EXIT) < 3);
    for (let x = COURT.x0; x <= COURT.x1; x++) for (let y = COURT.y0; y <= COURT.y1; y++) if (x === COURT.x0 || x === COURT.x1 || y === COURT.y0 || (y === COURT.y1 && (x < DOOR || x > DOOR + 3))) { const w = g.canPlace(1, 'wall', P + x, P + y, true) && calm(g.addBuilding('wall', 1, P + x, P + y, true)); if (w && x === HOLE[0] && y === HOLE[1]) w.old = 1; }
    calm(g.addBuilding('gate_x', 1, P + DOOR, P + COURT.y1, true)); calm(raise(g, 'town', 1, P + 31, P + 35)).style = 2; // the hall itself, two storeys under red tiles, whatever age its owner lives in
    for (const [x, y] of built) if (g.canPlace(0, 'house', P + x, P + y, true)) calm(g.addBuilding('house', 0, P + x, P + y, true));
    calm(raise(g, 'market', 0, P + 50, P + 17)); calm(raise(g, 'storehouse', 0, P + 56, P + 20));
    for (const [x, y, x1, y1] of [[18, 17, 21, 17], [16, 18, 16, 20], [27, 9, 31, 9], [48, 10, 52, 10]]) for (let j = y; j <= y1; j++) for (let i = x; i <= x1; i++) if (g.canPlace(0, 'wall', P + i, P + j, true)) { const w = calm(g.addBuilding('wall', 0, P + i, P + j, true)); w.hp = w.maxHp * 0.3; } // what is left of the old town wall
    for (const [x, y] of LAMPS) { const b = calm(raise(g, 'beacon', 1, P + Math.floor(x), P + Math.floor(y))); if (b) b.lit = true; }
    for (const [x, y] of [[-3, -2], [2, -4], [1, 1], [-5, 2], [6, -1]]) calm(raise(g, 'camp', 1, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y));
    POSTS.forEach(([x, y, n]) => { for (const u of station(put(g, 'spearman', 1, P + x, P + y, many(g, n), 3))) u.watch = 1; });
    ROUNDS.forEach((r, k) => put(g, 'spearman', 1, P + r[0][0], P + r[0][1], 2, 2).forEach((u, n) => { u.round = k; u.leg = 1; u.watch = 1; u.lamp = n ? 0 : 1; }));
    for (const u of station([...put(g, 'swordsman', 1, P + 30, P + 41, many(g, 10), 4), ...put(g, 'guardsman', 1, P + 36, P + 41, many(g, 4), 3)])) u.house = 1;
    const quiet = (us, role) => { for (const u of us) { u.fled = true; u.role = role; } return us; };
    quiet(put(g, 'villager', 1, ROOMS.x, ROOMS.y, 7, 4), 'house'); quiet(put(g, 'villager', 1, P + 7, P + 49, 9, 3), 'wedding').forEach((u, n) => { u.lamp = n % 4 ? 0 : 1; });
    put(g, 'shivaji', 0, P + 7, P + 48); for (const [x, y, n, k] of [[6, 48, 6, 1], [36, 72, 12, 2], [6, 26, 12, 3]]) for (const u of put(g, 'mavala', 0, P + x, P + y, n, 3)) u.band = k;
    mapped(g);
  },
  night: (g) => 0.38 + 0.18 * Math.min(1, g.time / MIDNIGHT),
  lights: (g) => [...g.ents.filter((e) => !e.dead && (e.lit || e.type === 'camp' || e.type === 'market')).map((e) => ({ x: e.x, y: e.y, r: e.type === 'beacon' ? 3.6 : 2.6 })), ...mine(g, 1).filter((u) => u.lamp).map((u) => ({ x: u.x, y: u.y, r: 2.4 }))],

  judge(g) {
    const T = g.task, S = hero(g, 'shivaji', 'Shivaji Maharaj'), us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 60; mend(g);
    const watch = mine(g, 1).filter((u) => u.watch && (!u.fled || u.far)), guests = folk(g, 'wedding'), rooms = folk(g, 'house'), K = mine(g, 1, 'shaistakhan')[0];
    for (const u of foes) if (u.def.los > 4) u.def = dim(u.type);
    if (T.woke && !T.struck) among(g, S, 'Shivaji Maharaj');
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'Your first men walk with the wedding by themselves. Lead the two other bands to the back of the house: they wait at the ring until midnight. Keep out of the red rings: so far the watch can see.', false, us.find((u) => u.band === 3)); for (const k of [2, 3]) { const u = us.find((q) => q.band === k); if (u) ping(g, u); } }

    // the wedding goes to the square, and at midnight everybody goes home
    if (guests.length) {
      const p = at(...WEDDING[Math.min(T.leg, WEDDING.length - 1)]), head = guests[0]; if (far(head, p) < 2.2) { T.rest = (T.rest || 0) + dt; if (T.rest > 8 && T.leg < WEDDING.length - 1) { T.leg++; T.rest = 0; } } // at every corner they stop and dance
      const q = at(...WEDDING[T.leg]); guests.forEach((u, k) => { const x = q.x + (k % 3) - 1, y = q.y + Math.floor(k / 3) - 1; if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - x, u.order.y - y) > 1) g.cmdMove([u], x, y, false); });
      us.forEach((u, k) => { // your men walk along of their own accord, until you send them elsewhere
        if (far(u, head) > 8 || !(!u.order || u.order.t === 'wait' || u.order.auto || u.order.along)) return; const x = q.x + (k % 4) - 1.5, y = q.y + (Math.floor(k / 4) % 4) - 1.5; if (!u.order?.along || Math.hypot(u.order.x - x, u.order.y - y) > 1) { g.cmdMove([u], x, y, false); if (u.order) u.order.along = 1; }
      });
      if (g.time > MIDNIGHT) { for (const u of guests) leave(g, u); T.dark = 1; if (!T.loud) say(g, 'Midnight. The wedding is over, and the Maharaj’s own band waits for your word. Bring it behind the house too, out of the light. Then go to the old window with all three.', false, KITCHEN); }
    }

    // the lamps of the streets
    for (const l of lampsOf(g)) { l.pinch = !T.loud && T.dark && us.some((u) => far(u, l) < 1.9) ? (l.pinch || 0) + dt : 0; if (l.pinch > 2) { l.lit = false; if (!T.out) { T.out = 1; say(g, 'The lamp is out. In the dark they see only a few steps.'); } } }

    // does the watch see anybody?
    if (!T.loud) {
      let eye = null, who = null; if (!(T.hush && T.woke)) for (const u of us) { if ((T.dark && g.time < MIDNIGHT + 14 && far(u, SQUARE) < 12) || guests.some((v) => far(u, v) < NEAR)) continue; const R = lit(g, u) ? 6 : 2.6; const w = watch.find((v) => far(u, v) < R && clearView(g, v, u)); if (w) { eye = w; who = u; break; } }
      T.seen = eye ? T.seen + dt : Math.max(0, T.seen - dt * 0.5);
      if (eye && g.time > (T.warned || 0)) { T.warned = g.time + 14; ping(g, eye); say(g, 'A watchman is looking at these men. Out of his light, quickly!', true, who); }
      for (const w of watch) { if (w.hp < w.maxHp) w.cry = (w.cry || 0) + dt; if (w.cry > 3.5) T.seen = 9; }
      if (T.seen > WARY[g.difficulty]) { T.loud = g.time; ping(g, eye || S || SQUARE); say(g, T.woke ? 'The watch has heard it. Now the drums call the camp!' : 'The watch cries out! Drums in the camp. Now it is a race for the house.', true); }
      for (const u of watch) if (u.round !== undefined) { const r = ROUNDS[u.round], p = at(...r[u.leg]); if (far(u, p) < 1.6) u.leg = (u.leg + 1) % r.length; if (!u.order || u.order.t !== 'move') { const q = at(...r[u.leg]); g.cmdMove([u], q.x, q.y, false); } } else { if (far(u, u.post) > 2 && !u.order) g.cmdMove([u], u.post.x, u.post.y, false); still(u); }
    }
    if (!T.loud && !T.woke) for (const u of [...us, ...foes]) { u.scanT = 3; if (u.owner === 0) still(u); } // before that nobody strikes without your word

    // the bricked-up window
    const old = g.ents.find((e) => e.old && !e.dead);
    if (old) {
      const n = T.dark ? us.filter((u) => far(u, KITCHEN) < 2.6).length : 0; if (n >= 3) { if (!T.brick && !T.loud) say(g, 'Brick by brick, and no noise. The watch comes past here again and again. When it comes, step back north, away from the wall, and go on when it has gone by.'); T.brick += dt; }
      if (T.brick > BREAK) { g.kill(old); T.opened = g.time; ping(g, KITCHEN); say(g, T.seen > 0 ? 'The old window is open, and it stays open. But the watch is here: step back first, and go in when it has gone by.' : 'The old window is open. Behind it is the kitchen, and people are asleep there. Wait for all three bands, also the Maharaj’s own. Inside, press “Let them go” first.'); }
    }
    if (!T.woke && (us.some(inCourt) || T.loud)) {
      T.woke = g.time; T.hush = T.loud ? 0 : 1; ping(g, ROOMS); // hush: nobody outside has heard anything yet. Then they fight from room to room: the guards, those who come with the son of the Khan, and then the Khan
      say(g, us.some(inCourt) ? 'Women and servants start up from their sleep. Nobody here has a weapon. Press “Let them go” before the guards come!' : 'The house is awake. The guards run to their weapons.', true);
    }
    const hush = T.hush && T.woke && !T.loud; for (const u of mine(g, 1)) if (u.watch && !!u.far !== !!hush && (hush ? !u.fled : true)) { u.fled = !!hush; u.far = hush ? 1 : 0; if (!hush) u.order = null; } // as long as the watch outside has heard nothing, none of our men goes for it by himself
    if (T.woke) {
      const t = g.time - T.woke, guards = foes.filter((u) => u.house);
      if (t < 8) for (const u of guards) { u.order = null; u.cooldown = Math.max(u.cooldown, 1); u.path = null; still(u); } else hunt(g, guards.filter((u) => !u.fled), us.find(inCourt) || null, 12);
      const up = guards.filter((u) => !u.fled).length; T.guards ??= up;
      if (T.hush && !T.half && t > 9 && t < 20) { T.half = 1; say(g, 'The walls are thick, and outside nobody has heard anything yet. Beat the guards, then search the rooms: three men at each marked door.'); }
      if (T.hush && !T.son) {
        T.doors ??= [0, 0, 0]; if (g.difficulty !== 'hard') for (const u of us) if (!u.def.hero && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 4) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.02 * dt);
        DOORS.forEach(([x, y], k) => { const p = at(x, y); if (T.doors[k] >= SEARCH || us.filter((u) => far(u, p) < 2.7).length < 3 || foes.some((u) => far(u, p) < 4)) return; T.doors[k] += dt; if (T.doors[k] < SEARCH) return;
          const n = T.doors.filter((d) => d >= SEARCH).length; if (n < 3) { for (const [type, m] of Object.entries(BEHIND)) for (const u of put(g, type, 1, p.x, p.y, many(g, m), 3)) u.house = 1; ping(g, p); say(g, n === 1 ? 'He is not here. But his guards are, and they have their swords in their hands!' : 'An empty bed, still warm. And more guards behind the curtain!', true); } else { ping(g, p); say(g, 'Only frightened people, and nobody touches them. Then he must be in the room by the east wall.'); }
        });
      }
      if (T.hush && !T.son && (T.doors.every((d) => d >= SEARCH) || t > 170)) { T.son = g.time; for (const [type, n] of Object.entries(SON)) for (const u of put(g, type, 1, YARD.x, YARD.y + 1, many(g, n), 4)) u.house = 1; T.guards = soldiers(g, 1).filter((u) => u.house).length; ping(g, YARD); say(g, 'The son of the Khan is the first who comes to help his father. He runs across the court with all the men he could wake!', true); }
      if (!T.loud && (T.hush ? T.khan || t > 290 : t > 24)) T.seen = 9;
    } else for (const u of foes) if (u.house) still(u);

    // the people of the house: they go when they are told, and nobody may come to harm among them
    for (const u of rooms) {
      if (T.free) { if (old) continue; const away = at(29.5, 17), p = u.y > P + COURT.y0 + 0.2 ? at(30.5, 27.5) : away; if (far(u, away) < 3) leave(g, u); else go(g, [u], p); if (far(u, p) < 1.6 && u.y < P + COURT.y0) go(g, [u], away); } else if (T.woke && !old && g.time > Math.max(T.woke, T.opened || 0) + (g.difficulty === 'hard' ? 9 : 24)) go(g, [u], YARD); // nobody told them anything: they run into the court, among the blades
      else still(u);
    }
    if (T.woke && !T.free && !old && rooms.length) for (const u of us) if (far(u, KITCHEN) < 7 && !foes.some((v) => far(u, v) < 2.5)) { u.scanT = 1; if (u.order && u.order.auto) { u.order = null; u.path = null; } } // nobody goes in among the sleepers of his own accord
    const danger = !old && rooms.length && [...us, ...foes].some((u) => u.anim === 'attack' && ((!T.free && inCourt(u)) || rooms.some((r) => far(u, r) < (T.free ? 2 : 7)))); if (danger) { T.hurt += dt; if (!T.cry) { T.cry = 1; ping(g, rooms[0]); say(g, 'Blades in the dark, and unarmed people between them! Press “Let them go”!', true); } } // nobody has let them go: then every fight in the house is a fight among them
    T.near = !!danger;
    if (T.hurt > ({ easy: 18, standard: 14 }[g.difficulty] || 4)) { T.end = 'unarmed'; g.over = 'defeat'; return; }

    // Shaista Khan
    if (T.woke && !T.khan && (T.hush ? T.son && ((g.time > T.son + 12 && soldiers(g, 1).filter((u) => u.house).length <= T.guards * 0.4) || g.time > T.son + 80) : g.time > T.woke + UP[g.difficulty] - 6)) {
      T.khan = g.time; T.full = us.filter((u) => far(u, BED) < 18).length >= 12; const [k] = put(g, 'shaistakhan', 1, BED.x, BED.y); for (const u of put(g, 'guardsman', 1, BED.x, BED.y + 1, many(g, 4), 2)) u.house = 1; ping(g, k); say(g, 'There he is! They have woken Shaista Khan. He is making for the window in the east wall.', true); if (!T.full) say(g, 'Too few of our men are at the house. He can get away!', true);
    }
    if (K && T.khan) {
      T.full ||= us.filter((u) => far(u, BED) < 18).length >= 12; // those who come late count too
      const t = g.time - T.khan; if (t > (({ easy: 18, standard: 14 }[g.difficulty] || 7) + (T.hush ? { easy: 14, standard: 12 }[g.difficulty] || 3 : 0)) * (T.full ? 1 : 0.7) && !T.window) { T.window = 1; for (const e of g.ents) if (e.type === 'wall' && !e.dead && WINDOW.some(([x, y]) => Math.floor(e.x) === P + x && Math.floor(e.y) === P + y)) g.kill(e); }
      if (T.window && !K.fled && T.full && K.hp < K.maxHp * 0.4) K.fled = true; // with all three bands at the house he has had enough sooner; only two or three men can reach him at his window
      if (K.fled && !T.struck) { T.struck = g.time; T.loud ||= g.time; ping(g, K); say(g, 'He has jumped out of the window, and he has lost three fingers. Now home, by the road to the south-west!'); }
      if (T.window) { const p = at(61, 47); if (!K.order || K.order.t !== 'move') g.cmdMove([K], p.x, p.y, false); if (K.x > P + 58) { leave(g, K); T.gone = 1; } }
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
        T.cut = 1; const p = at(12, 68); for (const u of put(g, 'mughalhorse', 1, p.x, p.y, many(g, 9), 4)) u.bar = 1; ping(g, p); say(g, 'Horsemen are closing the main street in the west. Use the small lanes by the river!', true);
      }
      if (T.struck && !T.lane && S && nextLane(S) >= 3) { T.lane = 1; const p = at(0, 53); for (const [type, n] of Object.entries(LANE)) for (const u of put(g, type, 1, p.x, p.y, many(g, n), 3)) u.shut = 1; ping(g, p); say(g, 'The watch of the last houses stands across the lane. Strike them down, all together, and then go on!', true); }
      hunt(g, foes.filter((u) => u.shut), null);
      for (const u of foes) if (u.bar) { const t = us.find((v) => far(u, v) < (lit(g, v) ? 8 : 5)), p = at(12 + u.id % 4, 50 + u.id % 3); if (t) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } else if (far(u, p) > 2.5) go(g, [u], p); }
      const seekers = foes.filter((u) => u.camp || u.watch || (u.house && T.struck)), known = us.find((u) => seekers.some((v) => far(u, v) < (lit(g, u) ? 8 : 5) && clearView(g, v, u))); if (known) T.last = { x: known.x, y: known.y, t: g.time };
      const aim = T.last && g.time - T.last.t < 20 ? T.last : at(36, 48);
      for (const u of seekers) { if (u.type === 'shaistakhan' || (u.order && u.order.t === 'attack')) continue; const t = us.find((v) => far(u, v) < 4); if (t) g.cmdAttack([u], t); else if (!u.order || Math.hypot((u.order.x ?? 0) - aim.x, (u.order.y ?? 0) - aim.y) > 5) g.cmdMove([u], aim.x + u.id % 5 - 2, aim.y + u.id % 3 - 1, true); }
    }

    // the way home: whoever is near the Maharaj and has no order goes where he goes; when he is out, the others follow by the small lanes
    if (T.struck && g.time > (T.tail || 0)) {
      T.tail = g.time + 0.7; if (!T.told && g.time > T.struck + 3) { T.told = 1; say(g, 'Everybody near the Maharaj goes with him now. Lead him home by the marked lanes.'); }
      const free = us.filter((u) => u !== S && (!u.order || u.order.auto || u.order.tail || u.order.t === 'wait')), walks = S && S.order && S.order.t === 'move';
      if (S) { for (const u of free) { if (foes.some((v) => far(u, v) < 3.5)) continue; const d = far(u, S); if (d < 22 && (d > 6 || (walks && d > 1.8))) { g.cmdMove([u], S.x + (u.id % 3 - 1) * 0.8, S.y + (u.id % 2 ? 0.8 : -0.4), false); if (u.order) u.order.tail = 1; } } }
      else if (T.king) for (const u of free) if (!u.order || !u.path) { const p = at(...LANES[nextLane(u)]); g.cmdMove([u], p.x, p.y, false); if (u.order) u.order.tail = 1; }
    }
    if (T.struck) for (const u of us) if (far(u, EXIT) < 4) { leave(g, u); T.home++; T.last2 = g.time; if (u.type === 'shivaji') { T.king = 1; say(g, 'The Maharaj is out of the town. Horses are waiting in the dark.'); } }
    const left = soldiers(g, 0).length, need = LEAST[g.difficulty];
    if (!S && !T.king) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.king && T.home >= need + 1 && (!left || g.time > T.last2 + 14)) { T.end = 'home'; g.over = 'victory'; } else if (left + T.home < need + 1) { T.end = 'few'; g.over = 'defeat'; } else if (g.time > MORNING) { T.end = 'morning'; g.over = 'defeat'; }
  },

  rings(g) { return [...pune.goals(g), ...watchers(g)]; },
  goals(g) { const T = g.task, S = mine(g, 0, 'shivaji')[0]; if (T.hush && !T.son && T.doors && g.time > T.woke + 9) return DOORS.flatMap(([x, y], k) => (T.doors[k] >= SEARCH ? [] : [{ ...at(x, y), r: 2.7, name: 'Search here' }])); if (!T.struck) return T.khan ? [{ x: BED.x, y: BED.y, r: 2.4, name: 'Shaista Khan’s room' }] : T.woke ? [] : T.dark ? [{ x: KITCHEN.x, y: KITCHEN.y - 1.6, r: 2, name: 'The old window' }] : [{ x: AWAIT.x, y: AWAIT.y, r: 2.4, name: 'Wait here' }]; const k = S ? nextLane(S) : LANES.length - 1, p = at(...LANES[k]); return [{ x: p.x, y: p.y, r: k === LANES.length - 1 ? 4 : 2.4, name: k === LANES.length - 1 ? 'Out of the town' : 'By this lane' }]; },
  acts(g) { const T = g.task, old = g.ents.some((e) => e.old && !e.dead), r = folk(g, 'house'); return T.woke && !T.free && !old && r.length && mine(g, 0).some((u) => inCourt(u) || r.some((v) => far(u, v) < 6)) ? [{ key: 'free', label: 'Let them go' }] : []; },
  act(g, key) { if (key !== 'free' || !pune.acts(g).length) return; g.task.free = g.time; say(g, '“Out with you, through the kitchen, and nobody will touch you.” They run.'); },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'shivaji')[0], need = LEAST[g.difficulty], out = [], rooms = folk(g, 'house').length;
    if (T.woke && rooms && !T.free && !T.struck && !g.ents.some((e) => e.old && !e.dead)) out.push({ text: pune.acts(g).length ? 'First the unarmed people: press “Let them go”, the button below' : 'First the unarmed people: go in to them through the old window, then press “Let them go”', bad: true });
    if (T.struck && foesAhead(g)) out.push('The watch stands across the lane: strike them down, all together, then go on');
    if (T.struck) out.push(`Out of the town by the marked lanes to the south-west: ${T.home} are out, you need the Maharaj and ${need} men`);
    else if (T.khan) out.push('Reach Shaista Khan in his room, before he is out of the town');
    else if (T.woke) { const n = soldiers(g, 1).filter((u) => u.house).length; out.push(T.hush ? (T.son ? { text: `The son of the Khan and his men: ${n} still fight`, bar: Math.max(0, 1 - n / Math.max(1, T.guards || n)) } : { text: `Search the rooms: ${(T.doors || []).filter((d) => d >= SEARCH).length} of 3 doors, three men at each${n ? `. ${n} ${n > 1 ? 'guards still fight' : 'guard still fights'}` : ''}`, bar: (T.doors || [0]).reduce((s, d) => s + Math.min(d, SEARCH), 0) / SEARCH / 3 }) : 'The guards are up. Find Shaista Khan in the east of the house'); }
    else if (T.dark && !g.ents.some((e) => e.old && !e.dead)) out.push('The old window is open. Bring all three bands to it, also the Maharaj’s, then go in');
    else if (T.dark) out.push({ text: T.brick ? 'Open the old window in the kitchen wall' : 'Bring all three bands to the old window, north of the house', bar: Math.min(1, T.brick / BREAK) });
    else out.push(`Bring the two other bands to the ring north of the house: ${soldiers(g, 0).filter((u) => u.band > 1 && far(u, AWAIT) < 5).length} of ${soldiers(g, 0).filter((u) => u.band > 1).length} are there`, { text: `Stay with the wedding until midnight: ${clock(Math.max(0, MIDNIGHT - g.time))}`, bar: Math.min(1, g.time / MIDNIGHT) });
    if (!T.loud && T.seen > 0) out.push({ text: 'A watchman is looking at our men', bar: Math.min(1, T.seen / WARY[g.difficulty]), bad: true });
    if (rooms && T.woke) out.push(T.free ? `${rooms} unarmed people are still running out` : `${rooms} unarmed people are in the house. No harm may come to them`);
    if (T.loud && !T.struck) out.push('The camp is awake'); out.push(`Your men: ${soldiers(g, 0).length + T.home}. You need at least ${need + 1}`, { text: `Shivaji Maharaj${health(S)}`, bar: S ? S.hp / S.maxHp : T.king ? 1 : 0 }); return out;
  },
  risks(g) {
    const T = g.task, K = mine(g, 1, 'shaistakhan')[0], n = soldiers(g, 0).length + T.home;
    return [T.king ? { text: 'The Maharaj is out' } : alive('Shivaji Maharaj', mine(g, 0, 'shivaji')[0]), atLeast(n, LEAST[g.difficulty] + 1), T.window && !T.struck && K && { text: 'He is at the window!', bad: true, more: true }, T.near && { text: 'Blades among the unarmed people!', bad: true, more: true }, T.dark && until('Morning', MORNING - g.time, true)];
  },

  ending(g) {
    const T = g.task;
    if (g.over === 'victory') return ['Before the sun is up', `Shivaji Maharaj and ${T.home - 1} of his men were on the road into the hills. The camp was looking for them somewhere else.`];
    return { unarmed: ['The wrong people', 'Somebody without a weapon was killed. The Maharaj came for the Khan, and not for the people who work for him.'], whole: ['He is among his men', 'Shaista Khan had reached the camp unhurt. From then on four times as many guards would watch him.'], morning: ['Daylight', 'The sun was up, and everybody could see who did not belong there.'], few: ['Too few', 'The lanes were full of torches, and hardly anybody found the way out.'] }[T.end] || ['Shivaji Maharaj is wounded and carried away', 'His men carried him out through the lanes of his childhood. The Khan was still in Pune.'];
  },
};
