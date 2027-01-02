// Shivaji, chapters 4 to 6: Out of Panhala, The Pass and Chakan, all in the rains of 1660. Facts and sources: docs/campaigns.md, section 6.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave, alive, atLeast, until, manned, unmanned } from './kit.js';
import { many, far, know, mapped, ping, calm, go, near } from './pratap_land.js';
import { NAMES, FLAGS, begin, tiles, ramparts, hillstone, homes, march, quarter, tough } from './shivaji_land.js';
import { UNITS } from '../data.js';
import table from '../lands/panhala.js';
import gorge from '../lands/pavankhind.js';
import plain from '../lands/chakan.js';

// ================================================================ Out of Panhala, summer 1660
// The real table mountain and the ridge to the west: docs/places/panhala.md. The posts of the ring are guessed.
const A = table.marks, EXIT = tiles(A.Exit), RIDERS = tiles(A.Ring3), POSTS = ['Ring1', 'Ring2', 'Ring4', 'Ring5', 'Ring6'].map((k) => tiles(A[k]));
const LONG = 28, SHORT = 14, DAWN = 540, LOOK = 75, GRIP = { easy: 12, standard: 8, hard: 4 }; // seconds of heavy rain and of the lull after it; until morning; how long the riders keep to the litter they have found; how long they must stand round a litter that nobody guards
const FOOLED = { easy: 155, standard: 200, hard: 140 }; // seconds until they see that they have caught the wrong man
const pour = (g) => { if (g.time < 6) return 1; const t = g.time % (LONG + SHORT), k = Math.min(1, t / 4, Math.max(0, (LONG + 3 - t) / 4)); return 0.45 + 0.55 * k; }; // how hard it rains
const sees = (g) => (pour(g) > 0.85 ? 3 : 5.5); // how far a sentry sees a litter
const CARRY = ['Shiva Kashid', 'The Maharaj'], CHAIR = ['kashidlitter', 'maharajlitter']; // in this order: the wrong one, the right one
const JAUHAR = tiles(A.Ring6), TRAIL = tiles([44.6, 62.8]), DOORS = ['western', 'northern']; // the tent of Siddi Jauhar, to which they bring their prisoner, is away from both ways out (guessed); from where the pursuers come
// Siddi Masud's pursuit, which by most accounts was led by him and Fazl Khan: seconds after the lie is found out and the Maharaj is on the road. Foot soldiers and riders in turn: more of them at a time would make it harder, not longer
const MORE = { easy: 20, standard: 18, hard: 17 }; // the men who wait there with the fresh bearers
const HUNT = [
  { t: 55, men: { bijapurhorse: 7 }, say: 'Siddi Masud’s riders come up the road. Keep them away from the palanquin!' },
  { t: 130, men: { swordsman: 8, spearman: 4 }, say: 'Now his foot soldiers come running up the road.' },
  { t: 210, men: { bijapurhorse: 8 }, say: 'More riders on the road!' },
  { t: 290, men: { swordsman: 8, bijapurhorse: 6 }, say: 'Siddi Masud sends the last men he has here. Stand once more!' },
];
const ways = new WeakMap(), wayTo = (g, at) => { // how far it is on foot from here to the road, in tiles; worked out once for each battle
  const N = g.map.size; let D = ways.get(g);
  if (!D) {
    ways.set(g, D = new Float32Array(N * N).fill(1e9)); const q = [Math.floor(EXIT.y) * N + Math.floor(EXIT.x)]; D[q[0]] = 0;
    for (let h = 0; h < q.length; h++) { const c = q[h], x = c % N, y = (c - x) / N; for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) { const i = x + a, j = y + b, n = j * N + i, d = D[c] + (a && b ? 1.414 : 1); if (i < 0 || j < 0 || i >= N || j >= N || d >= D[n] - 0.01 || !g.map.passable(i, j, 0)) continue; D[n] = d; q.push(n); } }
  }
  let best = 1e9; for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) best = Math.min(best, D[(Math.floor(at.y) + b) * N + Math.floor(at.x) + a] ?? 1e9);
  return best < 1e8 ? best : far(at, EXIT);
};

export const panhala = {
  names: NAMES, flags: FLAGS,
  // The town on the rock, inside the ring: there Shivaji Maharaj was shut in for months.
  village: { hall: 'own', folk: [], guard: 1, gift: 1, hard: { foes: 1 }, most: 85, dusk: 0.3, camp: { king: [] }, final: ['caught'], comes: 'The night of the escape', near: 'Dark clouds over the hills. It will not be long.', here: 'It is night, and it pours. The palanquins stand ready at the gates.', after: (g) => { for (const u of g.active) if (u.litter !== undefined && !u.dead) leave(g, u); }, raises: { town: ['villager'], barracks: ['mavala', 'pattabaz'], range: ['archer'] } },
  land: table.with({ sights: [['well', 73.5, 31.5], ['haystack', 80.5, 43.4], ['haystack', 79.4, 31.5], ['neem_1', 88.5, 43.4], ['mango_2', 73.4, 26.5], ['peepal_2', 88.4, 36.4], ['tuft1', 84.5, 43.4], ['tuft2', 76.5, 34.4], ['flowerA', 82.5, 34.6], ['shrub', 67.5, 46.5], ['tuft1', 72.5, 46.5]], woods: 'hills', starts: [A.Gate, A.Ring3], soil: [1.02, 0.88, 0.76], keep: (x, y) => table.open(x, y) <= 0 }),
  story: 'For months the army of Bijapur had lain around Panhala, and <b>Siddi Jauhar</b>, who led it, was not a man who slept. Netaji Palkar had struck at the ring night after night and could not break it. That night it rained so hard that a guard could hardly see his own spear. Two palanquins, closed chairs that men carry, stood ready at two gates. One was to carry <b>Shivaji Maharaj</b>. In the other, so tradition tells, sat Shiva Kashid, a barber who looked like him and who had asked to go. Whichever palanquin the enemy found first, they would take for the Maharaj’s own. Bajiprabhu Deshpande walked beside the Maharaj. Reach the road to Vishalgad before morning.',
  hint: 'Let the enemy find the first palanquin. When their riders follow it, bring the Maharaj out by the other way.',

  setup(g) {
    begin(g, { king: 1, litters: [], found: -1, until: 0, taken: 0, grip: [0, 0], alarm: null, said: 0, posts: POSTS.map(() => ({ t: 0 })) }); know(g, (x, y) => table.open(x, y) / 2);
    clear(g, (e) => POSTS.some((p) => far(e, p) < 4) || far(e, RIDERS) < 4 || far(e, tiles(A.Fort)) < 7 || far(e, tiles(A.Gate)) < 3 || far(e, tiles(A.Rajdindi)) < 3 || table.plan.wall.some(([x, y]) => Math.hypot(e.x - O - x, e.y - O - y) < 2)); ramparts(g, table);
    calm(raise(g, 'town', 0, Math.round(O + A.Fort[0]), Math.round(O + A.Fort[1]) - 2)).style = 2;
    POSTS.forEach((p, k) => { const b = calm(raise(g, k ? 'camp' : 'beacon', 1, Math.round(p.x) + (k === 1 ? -5 : k ? 1 : 3), Math.round(p.y) - (k === 1 ? 4 : k ? 3 : 0))); if (b && !k) b.lit = true; // the ridge is too narrow for a tent
      for (const u of station([...put(g, 'spearman', 1, p.x, p.y, many(g, k ? 4 : 8), 3), ...put(g, 'swordsman', 1, p.x, p.y + 1, many(g, 2), 2)])) u.ring = k; });
    calm(raise(g, 'camp', 1, Math.round(RIDERS.x) + 2, Math.round(RIDERS.y) - 3)); for (const u of station(put(g, 'bijapurhorse', 1, RIDERS.x, RIDERS.y, many(g, 20), 5))) u.rider = 1;
    const west = { x: O + 69, y: O + 42 }, north = { x: O + 69, y: O + 36 };
    for (const [n, at] of [west, north].entries()) { const [u] = put(g, CHAIR[n], 0, at.x, at.y); u.litter = n; u.fled = true; u.keeps = 1; /* the Army button leaves it where it is */ g.task.litters[n] = u.id; }
    g.cmdGuard(put(g, 'mavala', 0, west.x + 2, west.y + 1, 5, 3), g.byId.get(g.task.litters[0])); g.cmdGuard([...put(g, 'bajiprabhu', 0, north.x + 1, north.y + 1), ...put(g, 'mavala', 0, north.x + 2, north.y + 1, 20, 5)], g.byId.get(g.task.litters[1])); mapped(g); // the escort walks round its palanquin from the beginning
    hillstone(g); homes(g, [['storehouse', 74, 27], ['storehouse', 77, 27], ['storehouse', 77, 30], ['cistern', 82, 31], ['house', 84, 36], ['house', 87, 39], ['house', 84, 41]]); // the three granaries of Panhala are still there
  },
  night: (g) => 0.42 * Math.min(1, Math.max(0.1, (DAWN + 10 - g.time) / 50)), storm: pour,
  lights: (g) => g.ents.filter((e) => !e.dead && (e.type === 'camp' || e.lit || e.type === 'town' || e.litter !== undefined)).map((e) => ({ x: e.x, y: e.y, r: e.litter !== undefined ? 1.7 : 3.4 })),

  judge(g) {
    const T = g.task, us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 60; hero(g, 'bajiprabhu', 'Bajiprabhu Deshpande', true);
    const box = T.litters.map((id) => { const u = g.byId.get(id); return u && !u.dead ? u : null; }), king = box[T.king], R = sees(g), riders = foes.filter((u) => u.rider);
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'Heavy rain hides your men. In light rain they see farther. Send Shiva Kashid’s palanquin out by the western gate first: the riders follow whoever they find.'); }
    if (!T.lull && pour(g) < 0.6) { T.lull = 1; say(g, 'The rain slackens for a moment. Keep away from their lamps until it pours again.'); }
    if (!T.left && box.some((u) => u && !T.taken && Math.min(far(u, tiles(A.Fort)), 99) > 19)) T.left = 1; // now nobody can change places any more

    // whom do they see?
    box.forEach((u, n) => {
      if (!u) return; const by = foes.find((v) => far(u, v) < R); if (!by) return;
      if (!T.road && g.time > T.until && !(T.found >= 0 && T.found !== n && !T.taken)) {
        T.found = n; T.until = g.time + LOOK; T.alarm = null; ping(g, u);
        say(g, n === T.king ? 'They have found the palanquin of the Maharaj! The riders are coming. Fight your way through!' : 'They have found the palanquin of Shiva Kashid. All their riders go after it!', n === T.king);
      }
    });
    if (T.found >= 0 && g.time > T.until) { if (T.taken && !T.known) { T.known = 1; T.wrong = g.time; say(g, 'They have seen that it is the wrong man. Now the riders are looking for the Maharaj!', true); } T.found = -1; }

    // a post that cries for help long enough gets it
    T.posts.forEach((p, k) => { const men = foes.filter((u) => u.ring === k); p.t = men.some((u) => g.time - (u.lastHit || -99) < 3) ? p.t + dt : 0; if (p.t > 9 && men.length > 1 && T.found < 0 && !T.road) { T.alarm = { x: POSTS[k].x, y: POSTS[k].y, t: g.time + 25 }; p.t = -40; ping(g, POSTS[k]); say(g, 'A horn at the post! The riders have heard it.', true); } });
    if (T.alarm && g.time > T.alarm.t) T.alarm = null;
    const fooled = T.taken && !T.known, camp = fooled ? JAUHAR : RIDERS, prey = T.found >= 0 && box[T.found] ? box[T.found] : (T.known || T.road) && king && !fooled ? king : fooled ? null : T.alarm;
    for (const u of riders) {
      if (prey) { u.post = null; if (far(u, prey) > 2.2) { if (!u.order || (u.order.t === 'move' && Math.hypot(u.order.x - prey.x, u.order.y - prey.y) > 3.5)) g.cmdMove([u], prey.x, prey.y, false); } else if (u.order && u.order.t === 'move') u.order = null; } else if (!u.post || far(u.post, camp) > 5) { u.post = { x: camp.x + u.id % 4 - 2, y: camp.y + u.id % 3 - 1 }; u.order = null; }
    }
    guard(g, riders, 9); guard(g, foes.filter((u) => u.ring !== undefined), 7);
    for (const u of foes) if (u.ring !== undefined && !u.order) { const b = box.find((v) => v && far(u, v) < R && far(u, v) > 1.3); if (b) g.cmdMove([u], b.x, b.y, false); }

    // a litter is caught when they stand round it and none of yours does
    box.forEach((u, n) => {
      if (!u) return; const held = near(g, 1, u, 2.4).length > 1 && !us.some((v) => far(v, u) < 2.4); T.grip[n] = held ? T.grip[n] + dt : Math.max(0, T.grip[n] - dt);
      // the bearers cannot walk through them; when they are gone, and somebody is there to go with them, they walk on
      if (near(g, 1, u, 2.4).length > 1) { if (u.order) { if (u.order.t === 'move') u.to = { x: u.order.x, y: u.order.y }; u.order = null; u.path = null; if (n === T.king && !T.halt) { T.halt = 1; say(g, 'The bearers have stopped: enemies stand in their way. When these are beaten, they walk on by themselves.', true); } } }
      else if (u.order) u.to = null; else if (u.to && !near(g, 1, u, 6).length && us.some((v) => far(v, u) < 9)) { g.cmdMove([u], u.to.x, u.to.y, false); u.to = null; }
      if (T.grip[n] < (GRIP[g.difficulty] || 8)) return;
      if (n === T.king) { T.end = 'caught'; g.over = 'defeat'; return; }
      leave(g, u); T.litters[n] = 0; T.taken = g.time; T.until = Math.max(T.until, g.time + (FOOLED[g.difficulty] || 78)); T.found = n;
      T.fool = T.until; say(g, 'They have opened the palanquin. “We have him!” they shout. The man inside does not say no. They bring him to Siddi Jauhar: now the way is free.');
    });
    mend(g);
    if (g.over) return;
    if (!king) { T.end = 'caught'; g.over = 'defeat'; return; }
    // the men of the escort who have nothing to do go back to their palanquin
    if (king) { const idle = us.filter((u) => !u.order && far(u, king) < 14 && g.time - (u.lastHit || -99) > 3); if (idle.length) { g.cmdGuard(idle, king); for (const u of idle) if (u.order) u.order.own = 1; } }

    // ---- the second part: at the road the bearers change, and the pursuers catch up. The Maharaj goes on when they are beaten
    if (king && !T.road && far(king, EXIT) < 5) {
      T.road = g.time; T.wave = 0; if (T.taken && !T.known) T.until = Math.min(T.until, g.time + 12); ping(g, EXIT);
      say(g, 'The road to Vishalgad! Fresh bearers and more of the Maharaj’s men have come through the valley to this place. But hooves can be heard behind.');
      const more = put(g, 'mavala', 0, EXIT.x + 2, EXIT.y + 1, MORE[g.difficulty] || 16, 4); g.cmdGuard(more, king); for (const u of more) if (u.order) u.order.own = 1;
    }
    if (T.road && !T.after && (T.known || !T.taken || T.until < g.time)) { T.after = g.time; T.known = 1; say(g, 'On the open road the riders would catch the Maharaj. Beat them back here, before he goes on!', true); }
    if (T.road && king) for (const u of us) if (u.hp < u.maxHp && far(u, king) < 9 && g.time - (u.lastHit || -99) > 5) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.04 * dt); // between two troops they bind their wounds
    if (T.after) {
      const w = HUNT[T.wave];
      if (w && g.time > T.after + w.t) { T.wave++; ping(g, TRAIL); say(g, w.say, true); for (const [type, n] of Object.entries(w.men)) for (const u of put(g, type, 1, TRAIL.x, TRAIL.y, many(g, n), 5)) u.rider = 1; }
      if (T.wave === HUNT.length && !w && g.time > T.after + HUNT[HUNT.length - 1].t + 5 && riders.length < 3) { T.end = 'out'; g.over = 'victory'; return; }
    }
    if (!T.road && g.time > DAWN) { T.end = 'dawn'; g.over = 'defeat'; }
  },
  acts(g) { return g.task.left ? [] : [{ key: 'swap', label: 'The Maharaj takes the other palanquin' }]; },
  act(g, key) { const T = g.task; if (key !== 'swap' || T.left) return; T.king = 1 - T.king; T.litters.forEach((id, n) => { const u = g.byId.get(id); if (u) { u.type = CHAIR[n === T.king ? 1 : 0]; u.def = UNITS[u.type]; } }); say(g, `The Maharaj sits in the palanquin at the ${T.king ? 'northern' : 'western'} gate now.`); },

  rings(g) { const T = g.task, out = [{ x: EXIT.x, y: EXIT.y, r: 5, name: 'Road to Vishalgad' }]; if (!T.left) T.litters.forEach((id, n) => { const u = g.byId.get(id); if (u && !u.dead) out.push({ x: u.x, y: u.y, r: 1.3, name: n === T.king ? 'Shivaji Maharaj' : 'Shiva Kashid', small: true }); }); return out; },
  tasks(g) {
    const T = g.task, box = T.litters.map((id) => g.byId.get(id)), king = box[T.king], out = [];
    if (T.road) {
      const left = soldiers(g, 1).filter((u) => u.rider).length;
      out.push(T.after ? { text: `Beat back the pursuers: ${T.wave} of ${HUNT.length} troops have come`, bar: T.wave / HUNT.length } : 'The bearers change. Make ready: riders will come from the east');
      if (T.after) out.push(`Pursuers here: ${left}`); if (T.after && T.wave < HUNT.length) out.push(`The next troop in ${clock(Math.max(0, T.after + HUNT[T.wave].t - g.time))}`);
      if (T.grip[T.king] > 0.5) out.push({ text: 'The Maharaj is surrounded!', bar: T.grip[T.king] / (GRIP[g.difficulty] || 8), bad: true }); out.push('Keep men beside Shivaji Maharaj’s palanquin'); return out;
    }
    out.push(`Bring Shivaji Maharaj to the road in the west. He ${(T.out ||= king && far(king, T.sat ||= { x: king.x, y: king.y }) > 6) ? 'is on his way' : `sits in the palanquin at the ${DOORS[T.king]} gate`}`);
    if (king) { const d = wayTo(g, king); T.whole ||= d; out.push({ text: `Still to go: ${(Math.max(0, d - 5) * 0.045).toFixed(1)} km by the shortest way`, bar: 1 - Math.min(1, d / T.whole) }); }
    if (king && king.to && !king.order) out.push({ text: 'The bearers have stopped: enemies stand in their way', bar: 1, bad: true });
    out.push(pour(g) > 0.85 ? 'It pours: the guards see only three steps' : { text: 'The rain slackens: they see farther', bar: 1, bad: true });
    out.push(T.taken && !T.known ? { text: 'They believe that they have caught the Maharaj. The riders are away', bar: Math.max(0, (T.until - g.time) / (FOOLED[g.difficulty] || 145)) } : T.found >= 0 ? { text: `The riders follow ${T.found === T.king ? 'the Maharaj' : 'Shiva Kashid'}`, bar: Math.max(0, (T.until - g.time) / LOOK), bad: T.found === T.king } : T.known ? 'The riders search for the Maharaj' : 'The riders wait on the ridge');
    T.grip.forEach((q, n) => { if (q > 0.5 && box[n]) out.push({ text: `${CARRY[n === T.king ? 1 : 0]} is surrounded!`, bar: q / (GRIP[g.difficulty] || 8), bad: true }); });
    out.push(`Morning in ${clock(Math.max(0, DAWN - g.time))}`); return out;
  },
  risks: (g) => { const T = g.task, q = T.grip[T.king]; return [q > 0.5 && { text: 'The Maharaj is surrounded!', bad: true }, T.found === T.king && T.found >= 0 && { text: 'They follow the Maharaj', bad: true }, !T.road && until('Morning', DAWN - g.time)]; },

  truth: '<b>What happened in the summer of 1660:</b> Siddi Jauhar, lord of Kurnool, had shut Shivaji Maharaj in at Panhala since March, or, as others say, since May. The Maharaj got out by night and reached Vishalgad. On what night is disputed: tradition says the thirteenth of July, some modern books late August or September. Soon afterwards, in August or September, Panhala was handed over to Bijapur. How many went with him is disputed too: six hundred by the usual account, several thousand by others. That Shiva Kashid let himself be caught in the Maharaj’s place, and was killed when they saw their mistake, is tradition. We found no paper of the time that names him. One modern account tells it quite differently: the Maharaj and Siddi Jauhar had secretly made an agreement, and the siege was partly for show. The two gates, the posts and the two roads of our battle are guessed. Men of the Siddis, whose forefathers had come from Africa, stood on both sides: Siddi Jauhar outside the walls, and Siddi Hilal, by most accounts, with the Maharaj.',
  ending(g) {
    if (g.over === 'victory') return ['The road to Vishalgad', `The Maharaj was out. ${g.task.taken ? 'Shiva Kashid did not come back.' : 'The other palanquin was still out in the rain.'} Riders were already behind him.`];
    return g.task.end === 'dawn' ? ['Morning', 'The rain had stopped, and everybody could see everybody. The Maharaj was still inside the ring.'] : ['They have caught Shivaji Maharaj', 'This time it was the right man. Siddi Jauhar had him brought in, and treated him politely.'];
  },
};

// ================================================================ The Pass, the next morning
// Bajiprabhu Deshpande holds the pass. The rock walls are real, the exact spot of the fight is not known: docs/places/pavankhind.md.
const Q = gorge.marks, PASS = tiles(Q.Pass), REST = tiles(Q.Rest), LAIR = tiles(Q.East), ROAD = gorge.road('vishalgad'), BEYOND = tiles(Q.West);
const along = (line, x) => { const k = line.findIndex((p, n) => n && (p[0] - x) * (line[n - 1][0] - x) <= 0), [a, b] = [line[k - 1], line[k]], t = (x - a[0]) / (b[0] - a[0] || 1); return [x, a[1] + (b[1] - a[1]) * t]; }; // where a road crosses this x
const BARE = { easy: 130, standard: 115, hard: 80 }, BED = 8; // seconds, all told, that the pass may stand open: then the riders of Bijapur are through it; how far round the resting place men recover
const RIDE = 660, GAP = 17, SLIP = { easy: 18, standard: 15, hard: 10 }, AFAR = Q.East[0] + 32, FAR = tiles(along(ROAD, AFAR)); // seconds until Shivaji is safe; seconds between two ranks; how many may get past; where the pursuers appear
const LATE = { easy: 0.5, standard: 0.4, hard: 0.85 }; // how strong the two last attacks are
const ROCKS = [[3, 19, 38], [6, 17, 39], [5, 18, 31], [7, 16, 30]]; // rows of rock along both sides of the pass, on ground where nobody can walk anyway: from x to x, at y
const STORMS = [ // the three assaults: when they begin, and their ranks, one after another
  { t: 18, ranks: [{ swordsman: 9 }, { swordsman: 8, spearman: 4 }, { swordsman: 5 }], say: 'Drums in the valley. Siddi Masud’s first men come up the road on foot: no horse can charge in here.' },
  { t: 150, ranks: [{ spearman: 7, swordsman: 6 }, { swordsman: 10 }, { swordsman: 5, archer: 5 }, { swordsman: 5 }], say: 'They come again, spears in front.' },
  { t: 300, ranks: [{ swordsman: 10 }, { swordsman: 8, matchlockman: 6 }, { swordsman: 7 }, { swordsman: 7, spearman: 3 }], say: 'The third attack. Now they send the best they have.' },
  { t: 450, late: 1, ranks: [{ matchlockman: 6, spearman: 5 }, { swordsman: 9 }, { matchlockman: 4, swordsman: 6 }], say: 'Siddi Masud has brought up his matchlocks. Do not stand and be shot at: send the archers forward, and rush those who come near.' },
  { t: 590, late: 1, ranks: [{ swordsman: 10 }, { spearman: 8, swordsman: 5 }, { swordsman: 9 }], say: 'No guns yet from Vishalgad, and Siddi Masud throws in everybody he has left.' },
];

export const pavankhind = {
  names: NAMES, flags: FLAGS, weather: 'monsoon',
  village: { guard: 0.75, hard: { foes: 1, guard: 0.9 }, most: 90, camp: { king: [] }, foe: 'Siddi Masud', raises: { town: ['villager'], barracks: ['mavala', 'pattabaz'], range: ['archer'] } },
  land: gorge.with({ woods: 'hills', starts: [Q.Pass, Q.East], soil: [1.0, 0.86, 0.74], keep: () => true }),
  story: '<b>Bajiprabhu Deshpande</b> had left Panhala with Shivaji Maharaj. The Maharaj had been on the road all night, and the men of Bijapur were close behind. Here the way to Vishalgad ran between two walls of rock, so narrow that a few men could close it. The Maharaj did not want to leave him there. Bajiprabhu Deshpande told him to go. When the Maharaj was safe in the fort, its guns would fire. Until then nobody passes. There will be more of them than anyone can count. Do not count them.',
  hint: 'Stand in the pass, not in front of it. Send tired men back to rest, and bring rested men forward.',

  setup(g) {
    begin(g, { ride: 0, wave: 0, rank: 0, next: 0, past: 0, said: 0, open: 0 }); know(g, (x, y) => gorge.open(x, y) / 1.5); clear(g, (e) => gorge.open(e.x - O, e.y - O) <= 0 && far(e, PASS) < 26);
    for (const [x0, x1, y] of ROCKS) for (let x = x0; x <= x1; x++) if (gorge.open(x, y) > 0 && !g.ents.some((e) => e.kind === 'node' && e.tx === x + O && e.ty === y + O)) g.addNode('stone', x + O, y + O); // the two walls of the pass, so that it is seen how narrow it is
    // So that not one order is no plan, the men have halted behind the pass, where the Maharaj left them: they must be led back between the rocks.
    put(g, 'bajiprabhu', 0, REST.x + 2, REST.y); put(g, 'mavala', 0, REST.x - 1, REST.y - 1, 24, 6); put(g, 'pattabaz', 0, REST.x - 5, REST.y, 4, 2); put(g, 'mavala', 0, REST.x - 4, REST.y + 2, 8, 4); put(g, 'archer', 0, REST.x - 7, REST.y, 7, 2);
    for (const u of soldiers(g, 0)) u.firm = 1; // they hold their ground where they stand and run after nobody: the stance of a rearguard (the button shows it)
  },
  storm: (g) => 0.35 + 0.25 * Math.sin(g.time / 37),
  rings: (g) => [{ x: PASS.x, y: PASS.y, r: 5, name: 'The pass', bad: g.task.open > 0 }, { x: REST.x, y: REST.y, r: BED, name: 'Rest here' }],

  judge(g) {
    tough(g, 1.15);
    const T = g.task, B = hero(g, 'bajiprabhu', 'Bajiprabhu Deshpande'), us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 60;
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'Shivaji Maharaj rides on with the others. Lead the men back into the pass, and listen for the guns of Vishalgad.'); ping(g, PASS); }
    // the way of Shivaji: it only counts while the pass is yours
    const held = us.some((u) => Math.abs(u.x - PASS.x) < 9 && Math.abs(u.y - PASS.y) < 5); if (held) { T.ride += dt; T.open = 0; } else { T.open += dt; T.bare = (T.bare || 0) + dt; if (T.open > (T.ride ? 4 : 14) && !T.warned) { T.warned = 1; say(g, 'The pass stands open! Back between the rocks!', true); ping(g, PASS); } }
    if (held) T.warned = 0;

    const S = STORMS[T.wave];
    if (S && g.time > S.t && (T.rank || foes.length < 6 || g.time > S.t + 30)) { // the third attack comes before the guns, however slowly the second is beaten
      if (!T.rank) { say(g, S.say, true); ping(g, FAR); T.next = g.time; }
      if (g.time >= T.next) { for (const [type, n] of Object.entries(S.ranks[T.rank])) put(g, type, 1, FAR.x, FAR.y, many(g, n * (g.difficulty === 'hard' ? 1 : g.difficulty === 'easy' ? 0.8 : 0.72) * (S.late ? LATE[g.difficulty] : 1)), 5); T.rank++; T.next = g.time + GAP; if (T.rank === S.ranks.length) { T.wave++; T.rank = 0; } }
    }
    if (T.wave > 0 && !T.rank && !foes.length && T.calm !== T.wave) { T.calm = T.wave; if (T.wave < STORMS.length) say(g, T.wave === 1 ? 'They fall back. Send the wounded back to drink and rest, and bring rested men forward. If the men behind did not strike, press “Hold” again.' : 'They fall back. Drink, bind your wounds, and change places.'); }
    if (!STORMS[T.wave] && g.time > T.next + 40) { T.next = g.time; for (const u of put(g, 'swordsman', 1, FAR.x, FAR.y, many(g, g.difficulty === 'hard' ? 9 : 6), 5)) u.more = 1; } // there is always another rank

    const west = ROAD.filter(([x]) => x < AFAR); march(g, foes, west);
    for (const u of foes) if (far(u, BEYOND) < 4 || u.x < O + Q.Shelf[0] - 3) { leave(g, u); T.past++; ping(g, u); if (T.past < SLIP[g.difficulty]) say(g, `Somebody is through! ${SLIP[g.difficulty] - T.past} more, and they are enough to catch the Maharaj.`, true); }
    for (const u of us) if (far(u, REST) < BED && g.time - (u.lastHit || -99) > 4) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * (g.difficulty === 'hard' ? 0.04 : 0.06) * dt); // water and a moment’s breath
    if (B && g.time - (B.lastHit || -99) > 8) mend(g);

    if (T.ride >= RIDE && !T.guns) { T.guns = g.time; say(g, 'There! One gun, a second, a third. The Maharaj is in Vishalgad!'); }
    if (T.guns) { if (g.time > T.guns + 6) { T.end = 'guns'; g.over = 'victory'; } }
    else if (!B) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.past >= SLIP[g.difficulty] || T.bare > BARE[g.difficulty]) { T.end = 'past'; g.over = 'defeat'; } else if (us.length < 3) { T.end = 'spent'; g.over = 'defeat'; }
  },

  tasks(g) {
    const T = g.task, B = mine(g, 0, 'bajiprabhu')[0], us = soldiers(g, 0).length;
    return [{ text: T.guns ? 'The Maharaj is safe' : `Hold the pass. The Maharaj still needs ${clock(Math.max(0, RIDE - T.ride))}`, bar: Math.min(1, T.ride / RIDE) }, ...(T.open > 0 && !T.guns ? [{ text: `The pass stands open: ${clock(Math.max(0, BARE[g.difficulty] - (T.bare || 0)))} left`, bad: true }] : []), `Slipped past: ${T.past} of ${SLIP[g.difficulty]}`, `Your men: ${us}. Rest them behind the pass`, { text: `Bajiprabhu Deshpande stands${health(B)}`, bar: B ? B.hp / B.maxHp : 0 }];
  },
  risks: (g) => { const T = g.task; return T.guns ? [] : [{ text: `Slipped past ${T.past} of ${SLIP[g.difficulty]}`, bad: T.past >= SLIP[g.difficulty] * 0.6 }, alive('Bajiprabhu Deshpande', mine(g, 0, 'bajiprabhu')[0]), atLeast(soldiers(g, 0).length, 3, true)]; },

  truth: '<b>What happened in the pass:</b> Bajiprabhu Deshpande held it and was killed, and Shivaji Maharaj reached Vishalgad. That much is on record. The rest is part record, part song. That the Maharaj did not want to leave him, that three hundred men stood in the pass, that he fell only when he had heard the guns, and that the day was the thirteenth of July 1660, is tradition. Modern books put it as late as September, and speak of about seven hundred dead on the Maharaj’s side. The battle is told as three attacks; Fazl Khan led the pursuers and, by one account, Siddi Masud with him. The army of Bijapur won the fight, and gained the road and, soon afterwards, Panhala. What it had wanted was the Maharaj, and he was gone. Bajiprabhu Deshpande was about forty-five. He had once served another lord of these valleys, and came to the Maharaj when the Maharaj took that lord’s fort. Tradition says that he gave the pass its new name, Pavan Khind, which means the holy pass.',
  ending(g) {
    const n = soldiers(g, 0).length;
    if (g.over === 'victory') return ['The guns of Vishalgad', `Both sides stopped and listened to the guns. Shivaji Maharaj was safe. ${n} men could still stand.`];
    return { past: ['They are through', 'Too many had slipped past. Before Vishalgad the riders caught up with the Maharaj.'], spent: ['Nobody is left', 'The pass was silent. The guns had not fired yet.'] }[g.task.end] || ['Bajiprabhu Deshpande is wounded and carried away', 'His men carried him behind the rocks. The guns had not fired yet, and the pass was open.'];
  },
};

// ================================================================ Chakan, 23 June to 14 August 1660
// The small fort on the plain, its true size: docs/places/chakan.md. That the mine lay under the north-eastern tower is from memory; the ground there is filled in for the storm.
const C = O + 19, cell = ([x, y]) => ({ x: C + x, y: C + y }); // the land is larger than the usual field: the places are counted from its old corner, 19 tiles further in
const K = plain.marks, HEART = tiles(K.Fort), TOWER = tiles(K.Tower), DOOR = cell([45, 24]), SHAFT = cell([53, 6]), LAGER = tiles(K.Camp);
const END = 480, DRY = 58, WET = 40, DIG = { easy: 150, standard: 125, hard: 110 }; // seconds to hold out; of dry weather and of rain; for one gallery
const GUNS = [[50, 8], [55, 19], [55, 29]], NEAR = [[44, 15], [44, 24]]; // where the guns stand, and the pieces of wall they aim at
// A small market town beside the fort, on the side where nobody storms. That there was one is guessed: docs/places/chakan.md
const BAZAR = [[8, 13, 2, 1], [17, 13, 2, 1], [13, 9, 1, 1], [4, 17, 1, 2], [4, 25, 1, 1], [20, 19, 1, 1], [20, 26, 1, 1], [4, 31, 1, 1], [8, 32, 2, 1], [16, 32, 2, 1], [12, 36, 2, 1]];
const INNER = [[39, 16], [39, 17], [39, 18], [39, 19], [39, 20], [40, 20], [41, 20], [42, 20], [43, 20]]; // the second wall behind the tower
const wet = (g) => { const t = (g.time + 20) % (DRY + WET) - DRY; return Math.max(0, Math.min(1, t / 5, (WET - t) / 5)); };

export const chakan = {
  names: ['Marathas', 'Mughals'], flags: ['maratha', 'mughal'], nobuild: true, notrain: true,
  village: { standard: { war: { tire: 700 } }, hall: 'own', folk: [], guard: 0.6, most: 85, foe: 'Shaista Khan', raises: { town: ['villager'], barracks: ['mavala', 'matchlockman'], range: ['archer'] } },
  land: plain.with({ starts: [K.Fort, K.Camp], soil: [0.98, 0.9, 0.82], keep: (x, y) => Math.hypot(x - K.Fort[0], y - K.Fort[1]) < 26 }),
  story: 'While Shivaji Maharaj was shut in at Panhala, a second enemy came from the north. <b>Shaista Khan</b>, the uncle of the emperor Aurangzeb and an experienced governor, held Pune with a great army. On his road lay Chakan: a small fort on flat ground, with a ditch, a wall and a brave captain. His name was <b>Firangoji Narsala</b>. He had a few hundred men. But it was the rainy season, and wet powder does not burn. Nobody expected him to win. He had to hold out for as many days as he could.',
  hint: 'Gather, build and train soldiers first. Dust means that they are digging. Put men at the north-east tower to dig too, or build a second wall.',

  setup(g) {
    begin(g, { dig: 0, foiled: 0, meet: 0, inner: 0, blown: 0, wave: 0, next: 50, said: 0, lost: 0, n: 0, wet: -1 }); know(g, () => 0); mapped(g);
    clear(g, (e) => far(e, HEART) < 15 || GUNS.some(([x, y]) => far(e, cell([x, y])) < 3) || far(e, LAGER) < 5 || far(e, SHAFT) < 4); ramparts(g, plain); quarter(g, BAZAR, [[12, 17]], 19);
    calm(raise(g, 'town', 0, Math.round(HEART.x) - 6, Math.round(HEART.y) - 1)); calm(raise(g, 'storehouse', 0, Math.round(HEART.x) - 8, Math.round(HEART.y) + 5)); calm(raise(g, 'house', 0, Math.round(HEART.x) - 6, Math.round(HEART.y) - 6));
    GUNS.forEach(([x, y], k) => { const all = [...put(g, 'siegegun', 1, C + x, C + y), ...put(g, 'swordsman', 1, C + x + 2, C + y + 1, many(g, 3), 2), ...put(g, 'matchlockman', 1, C + x + 2, C + y - 1, many(g, 2), 2)]; station(all); all[0].dir = 4; });
    for (const [x, y] of [[-3, -2], [2, -3], [4, 2], [-5, 3]]) calm(raise(g, 'camp', 1, Math.round(LAGER.x) + x, Math.round(LAGER.y) + y));
    put(g, 'firangoji', 0, HEART.x + 3, HEART.y); put(g, 'mavala', 0, DOOR.x - 4, DOOR.y - 1, 14, 3); put(g, 'mavala', 0, TOWER.x - 5, TOWER.y + 6, 10, 3); put(g, 'matchlockman', 0, DOOR.x - 3, DOOR.y - 5, 10, 2); put(g, 'archer', 0, DOOR.x - 3, DOOR.y + 4, 8, 2);
    g.task.n = soldiers(g, 0).length; for (const b of g.active) if (b.kind === 'building') b.seen = true;
  },
  storm: wet,

  judge(g) {
    const T = g.task, F = hero(g, 'firangoji', 'Firangoji Narsala'), us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time), rain = wet(g) > 0.5; T.at = g.time; g.players[0].popCap = 60;
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'They have three heavy guns. When it rains, no gun can fire, neither theirs nor yours. Use that time.'); }
    if (T.wet !== rain) { const first = T.wet === -1; T.wet = rain; if (!first) say(g, rain ? 'Rain! Their powder is wet, and so is yours. The guns are silent.' : 'The rain stops. They are drying their powder.', !rain); }
    if (rain) { for (const u of [...us, ...foes]) if (['matchlockman', 'siegegun'].includes(u.type)) u.cooldown = Math.max(u.cooldown, 1.6); for (const u of us) if (g.time - (u.lastHit || -99) > 5) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.02 * dt); }

    for (const u of foes) if (u.type === 'siegegun') { // each works at one piece of wall until it falls
      if (rain) { u.order = null; continue; } const t = u.order && u.order.t === 'attack' && g.byId.get(u.order.id); if (t && !t.dead && t.kind === 'building') continue;
      let best = null, bd = u.def.range; for (const w of g.active) if (w.owner === 0 && !w.dead && w.kind === 'building' && (w.type === 'wall' || w.def.door) && NEAR.some((p) => far(w, cell(p)) < 5)) { const d = g.dist(u, w); if (d < bd) { bd = d; best = w; } }
      if (best) g.cmdAttack([u], best); else g.cmdStop([u]);
    }

    // the gallery under the tower
    const span = DIG[g.difficulty] || 125, by = near(g, 0, TOWER, 4.5).filter((u) => u.x < TOWER.x + 1.5 && !u.housed).length;
    if (!T.blown && g.time > 70) {
      if (!T.dig) { T.told = 0; T.dig = 0.01; } T.dig += dt / span; const at = { x: SHAFT.x + (TOWER.x - SHAFT.x) * Math.min(1, T.dig), y: SHAFT.y + (TOWER.y - SHAFT.y) * Math.min(1, T.dig) };
      if (g.time > (T.puff || 0)) { T.puff = g.time + 7; g.events.push({ type: 'collapse', x: at.x, y: at.y, owner: 1, size: 1 }); }
      if (T.dig > 0.3 && !T.told) { T.told = 1; ping(g, at); say(g, T.foiled ? 'Dust again, a little farther to the side. They have begun a new tunnel.' : 'Dust rises in the north-east, but nobody walks there. They are digging a tunnel towards the tower!', true); }
      if (T.dig > 0.3 && T.foiled < 2 && by >= 4) { T.meet += dt; if (T.meet > 1 && !T.dug) { T.dug = 1; say(g, 'Your men put their ears to the ground, and dig.'); } if (T.meet > 20) { T.foiled++; T.dig = -0.25; T.meet = 0; T.dug = 0; ping(g, TOWER); say(g, 'You have broken into their tunnel and let water in. They must begin again.'); } } else T.meet = Math.max(0, T.meet - dt / 2);
      if (T.dig > 0.86 && !T.fuse) { T.fuse = 1; say(g, 'It is quiet under the ground. They have stopped digging. Away from the tower!', true); ping(g, TOWER); }
      if (T.dig < 0.5) T.fuse = 0;
      if (T.dig >= 1) {
        T.blown = g.time; for (const w of g.active) if (w.owner === 0 && !w.dead && w.type === 'wall' && far(w, TOWER) < 3.6 && !INNER.some(([x, y]) => Math.floor(w.x) === C + x && Math.floor(w.y) === C + y)) g.kill(w);
        for (const u of us) if (far(u, TOWER) < 4) g.damage({ atk: 85, cls: 'gun' }, 1, null, u); g.events.push({ type: 'collapse', x: TOWER.x, y: TOWER.y, owner: 0, size: 4 }); ping(g, TOWER); say(g, 'The earth rises, and the tower with it! The corner of the fort lies open. Into the gap!', true); T.next = g.time + 4;
      }
    }
    // the second wall
    if (T.inner && T.inner !== 'up') { if (by + near(g, 0, cell([40, 21]), 4.5).length < 4) { T.inner = 0; say(g, 'Nobody is working at the second wall any more.', true); } else if ((T.work = (T.work || 0) + dt) > 16) { T.inner = 'up'; for (const [x, y] of INNER) if (g.canPlace(0, 'wall', C + x, C + y, true)) g.addBuilding('wall', 0, C + x, C + y, true); say(g, 'The second wall is finished. If the tower falls, they will run into a trap.'); } }

    for (const u of us) if (u.order?.auto && !u.def.projectile && (u.x > C + 48 || u.y < C + 12)) g.cmdMove([u], DOOR.x - 3 - u.id % 3, DOOR.y - 2 + u.id % 5, false); // nobody runs after them of his own accord
    // whoever goes out meets the horsemen of the great camp
    const bold = us.filter((u) => u.x > C + 53 || u.y < C + 8 || u.y > C + 36 || u.x < C + 24);
    for (const u of bold) if (!u.order) g.cmdMove([u], DOOR.x - 4 - u.id % 4, DOOR.y - 3 + u.id % 7, false); // whoever stands idle before the wall comes in by himself
    const east = g.time < 90 && bold.filter((u) => u.x > C + 53).length > 5; /* while the guns are brought up, riders cover them */ T.bold = bold.length > 5 && (g.time > 60 || east) ? (T.bold || 0) + dt : 0; const calm_ = (T.rode || 0) > 1 || east ? 4 : g.difficulty === 'hard' ? 10 : 16; /* the first two times there is time to turn back, but not for those who run at the guns */ if (calm_ > 4 && T.bold > 2 && g.time > (T.ride || 0) && !(g.time < T.saw + 30)) { T.saw = g.time; say(g, 'In the great camp they are saddling their horses. Back behind the wall, before they come!', true); }
    if (T.bold > calm_ && g.time > (T.ride || 0)) { T.ride = g.time + 35; if (east) T.ran = 1; /* they have seen how few stay on the wall, and storm it with more men */ T.rode = (T.rode || 0) + 1; for (const u of put(g, 'mughalhorse', 1, C + 60, C + 8, many(g, (east || g.difficulty === 'hard' ? 14 : 8) + 10 * Math.max(0, T.rode - 2)), 5)) u.storm = 1; ping(g, { x: C + 60, y: C + 8 }); say(g, 'Horsemen ride out of the camp! The open ground is theirs. Back behind the wall!', true); }

    // the storming parties
    if (g.time > T.next && g.time < END - 25) {
      const gap = T.blown || g.active.filter((e) => e.type === 'wall' && e.owner === 0 && !e.dead).length < 60, n = (6 + T.wave * 0.6) * (g.difficulty !== 'standard' ? 1 : T.ran ? 1.6 : 0.85) + (T.blown ? (g.difficulty === 'easy' ? 9 : 4) : 0), at = cell(T.blown || T.wave % 2 ? [54, 4] : [59, 24]); T.wave++; T.next = g.time + (T.blown ? 48 : 62);
      for (const [type, share] of [['swordsman', 0.62], ['spearman', 0.2], ['matchlockman', 0.18]]) for (const u of put(g, type, 1, at.x, at.y, many(g, n * share), 4)) u.storm = 1;
      ping(g, at); say(g, T.blown ? 'They come into the gap!' : gap ? 'Their soldiers run for the broken wall.' : 'Their soldiers come for the gate, with axes and beams.', true);
    }
    hunt(g, foes.filter((u) => u.storm)); guard(g, foes.filter((u) => u.post && u.type !== 'siegegun'), 8);

    const alone = near(g, 1, HEART, 6).length > 2 && !near(g, 0, HEART, 8).length; T.lost = alone ? T.lost + dt : 0; mend(g);
    if (!F) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.lost > 15) { T.end = 'heart'; g.over = 'defeat'; } else if (us.length < T.n / 4) { T.end = 'spent'; g.over = 'defeat'; } else if (manned(g, foes.filter((u) => u.storm)) && g.time > END) { T.end = 'held'; g.over = 'victory'; } else if (g.time > END) unmanned(g, 'the fort');
  },
  acts(g) { const T = g.task; return !T.inner && !T.blown && T.told && near(g, 0, TOWER, 6).length >= 4 ? [{ key: 'inner', label: 'Build a second wall' }] : []; },
  act(g, key) { const T = g.task; if (key !== 'inner' || T.inner || T.blown || near(g, 0, TOWER, 6).length < 4) return; T.inner = 'work'; say(g, 'Your men tear down two houses and drag the beams behind the tower. Leave them there until it is done.'); },

  tasks(g) {
    const T = g.task, F = mine(g, 0, 'firangoji')[0], us = soldiers(g, 0).length, least = Math.ceil(T.n / 4), out = [{ text: `Hold Chakan: day ${Math.min(53, 1 + Math.floor(g.time / END * 53))} of 53`, bar: Math.min(1, g.time / END) }];
    if (T.blown) out.push('The tower is gone: hold the gap'); else if (T.told && T.dig > 0) out.push({ text: T.meet > 1 ? 'Your men are digging against them' : 'They are digging towards the north-eastern tower', bar: T.meet > 1 ? T.meet / 20 : T.dig, bad: T.meet <= 1 });
    if (T.inner) out.push(T.inner === 'up' ? 'The second wall stands' : { text: 'Building the second wall', bar: (T.work || 0) / 16 });
    out.push(wet(g) > 0.5 ? 'Rain: no gun fires' : 'Dry weather: the guns fire', `Your men: ${us}. With fewer than ${least} the fort is given up`, { text: `Keep Firangoji Narsala safe${health(F)}`, bar: F ? F.hp / F.maxHp : 0 }); return out;
  },
  risks: (g) => { const T = g.task; return [T.lost > 0 && { text: `They hold the fort ${Math.floor(T.lost)} of 15`, bad: true, more: true }, alive('Firangoji Narsala', mine(g, 0, 'firangoji')[0]), atLeast(soldiers(g, 0).length, Math.ceil(T.n / 4))]; },

  truth: '<b>What happened at Chakan in 1660:</b> the small fort held out against the Mughal army for more than seven weeks, from late June to the middle of August. Then a mine tore a gap in the wall. The fight in the gap lasted two days, and Firangoji Narsala gave up the fort. Shaista Khan had lost 268 men killed and 600 wounded there; another count says 286. What happened to the soldiers in the fort is told in different ways: most of them, it is said, were killed in the attack. Later accounts tell that the Khan honoured Firangoji Narsala for his courage, offered him a post, and let him go when he said no. Digging against the mine is ours, taken from other sieges of that time; the second wall is recorded. Rajput princes such as Bhao Singh Hada fought on the Mughal side. Shaista Khan settled in Pune after that, in the house where Shivaji Maharaj had grown up.',
  ending(g) {
    if (g.over === 'victory') return ['Fifty-three days', `${soldiers(g, 0).length} men marched out with their flag. The small fort had cost the Khan ${g.stats[1].lost} soldiers, and his officers shook their heads.`];
    return { heart: ['Chakan is lost', 'They stood in the middle of the fort, and nobody was left to drive them out.'], spent: ['The wall is empty', 'There was more wall than men. Firangoji Narsala sent a messenger to say that he gave up the fort.'] }[g.task.end] || ['Firangoji Narsala is wounded and carried away', 'His men laid down their arms beside him.'];
  },
};
