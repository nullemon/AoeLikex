// Shivaji, The Storm: Sinhagad, then called Kondhana, the night of 4 February 1670. Facts and sources: docs/campaigns.md, section 6; the ground: docs/places/sinhagad.md.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hunt, station, alive, atLeast, until, signs } from './kit.js';
import { UNITS, TILE_W, TILE_H } from '../data.js';
import { many, far, know, mapped, ping, calm, near } from './pratap_land.js';
import { begin, tiles, hillstone, homes } from './shivaji_land.js';
import rock from '../lands/sinhagad.js';

const FOOT = tiles([44, 78]), TOP = tiles([47, 65]), GATE = tiles([69, 41.5]), INSIDE = tiles([69, 44.5]), HALL = tiles([57, 57]), WAIT = tiles(rock.marks.Suryaji);
const CLIMB = 5, ROPE = 2.2, SNAP = 16, KNOT = 40, OPEN = 4, DAWN = 1200; // seconds for one man on the rope; how many are up when it breaks; seconds until it is tied again; to open the gate; until morning
// The bends of the rope from the coil at the foot up to the stake, as they are drawn (assets/sprites/climbrope.png), map pixels from the stake: right, down
const STAKE = tiles([44.1, 67.9]), BENDS = [[-217, 155], [-206, 132], [-195, 113], [-181, 95], [-160, 75], [-134, 56], [-115, 20], [-98, 14], [-58, 9], [0, 0]].map(([a, b]) => ({ x: STAKE.x + a / TILE_W + b / TILE_H, y: STAKE.y + b / TILE_H - a / TILE_W }));
const hang = {}, climbing = (type) => (hang[type] ||= { ...UNITS[type], face: 'ropeclimber' });
// The men of the fort who sleep far from the gate, in the order in which they come when it is open: where from, who, words. Between two of them there is a rest.
const FAR = [[[80, 47], { spearman: 7, swordsman: 5 }, 'The men of the eastern bastion are running to the gate. Hold it!'], [[67, 77], { swordsman: 8, spearman: 4, matchlockman: 4 }, 'Now the watch of the southern gate comes over the hill, with matchlocks.'], [[60, 72], { spearman: 9, swordsman: 6 }, 'The last who slept in the far huts have found their weapons. They come together this time.']], REST = 44;
// Two places where men still fight when Uday Bhan is beaten. That nearly the whole garrison fell is told, and so are the burning huts of the horse lines; the two places and their order are ours.
const LAST = [{ at: [64, 70], name: 'the horse lines', men: { swordsman: 8, spearman: 6, matchlockman: 2 }, more: { swordsman: 8, spearman: 6 }, from: [58, 72], next: 'More of them come out of the last huts, half dressed, with the first weapon they found.', words: 'Far down the hill nobody knows that Uday Bhan is beaten. At the horse lines they stand together with swords and matchlocks. Draw breath, then go there.' }, { at: [67, 78], name: 'the southern gate', men: { guardsman: 4, swordsman: 6, spearman: 5, matchlockman: 2 }, more: { guardsman: 4, swordsman: 7 }, from: [69, 70], next: 'Some had hidden behind the water tank. Now they come back to their comrades at the gate.', words: 'The horse lines are yours. The watch above the southern gate does not give up. Draw breath, then go there together.' }, { at: [78, 49], name: 'the eastern bastion', men: { swordsman: 8, spearman: 6, matchlockman: 3 }, more: { swordsman: 7, spearman: 5 }, from: [82, 46], next: 'The men of the far wall have woken late. Here they come along the rampart.', words: 'The gate is safe, but on the eastern bastion a Mughal flag still stands. Its men have lit their matches. Draw breath, then go there.' }, { at: [58, 52], name: 'the western barracks', men: { guardsman: 6, swordsman: 7, spearman: 4 }, more: { guardsman: 4, swordsman: 6 }, from: [53, 49], next: 'The last of the garrison come out of the western huts.', words: 'One place is left: the barracks on the west side, where the oldest soldiers of the fort have shut their ranks. Take it, and Kondhana is yours before morning.' }], LASTS = { easy: 0.75, standard: 0.75, hard: 0.9 }, LULL = { easy: 34, standard: 30, hard: 24 };
const WARY = { easy: 7, standard: 5, hard: 3 }; // seconds a watchman looks before he cries out
const ROUNDS = [[[50, 60], [62, 66], [66, 74], [62, 66]], [[72, 46], [58, 54], [66, 60], [74, 52]]]; // two pairs with a lamp, each on its round
const POSTS = [[69, 45, 5], [82, 45, 3], [67, 79, 3]]; // the watch at the gate, at the eastern end, above the southern gate
const HUTS = [[57, 50, { swordsman: 12, matchlockman: 4 }], [74, 50, { swordsman: 10, spearman: 5 }], [64, 69, { spearman: 7, swordsman: 6, matchlockman: 4 }]]; // where the garrison sleeps
const LAMPS = [[66, 44], [75, 43], [60, 60], [80, 47], [65, 76]];
const short = {}, dim = (type) => (short[type] ||= { ...UNITS[type], los: Math.min(UNITS[type].los, 4), atk: UNITS[type].atk * 0.95 }); // in the night nobody sees far, or strikes as well as by day
const still = (u) => { if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const lit = (g, u) => g.ents.some((e) => e.lit && !e.dead && far(u, e) < 3.4) || mine(g, 1).some((v) => v.lamp && far(u, v) < 2.6);

export const sinhagad = {
  places: { FOOT, TOP, INSIDE, HALL, GATE }, // for the practice players
  names: ['Marathas', 'Mughals'], flags: ['maratha', 'mughal'], weather: 'fair',
  village: { at: [2, 136], /* the level valley south-west of the cliff, left to chance the hall stood inside the fort */ yards: [['house', 6, -4], ['house', 6, -1], ['house', 6, 3], ['house', -4, 7], ['house', -1, 7], ['storehouse', -8, 0]], guard: 1, gift: 1, hard: { foes: 1 }, most: 95, dusk: 0.3, camp: { king: [] }, final: ['brothers'], comes: 'The night of the climb', near: 'The ropes are ready. One minute more.', here: 'It is dark. The first rope hangs from the cliff.', raises: { town: ['villager'], barracks: ['mavala', 'pattabaz'], range: ['archer'] } },
  land: rock.with({ sights: [['climbrope', 44.1, 67.9], ['well', 63.5, 57.5], ['haystack', 51.5, 63.5], ['haystack', 61.4, 71.5], ['neem_1', 62.5, 62.4], ['mango_2', 75.5, 53.6], ['peepal_2', 58.5, 64.5], ['tuft1', 65.4, 55.5], ['tuft2', 70.5, 60.5], ['shrub', 54.5, 53.5]], woods: 'hills', starts: [rock.marks.Ropes, rock.marks.Fort], soil: [1.06, 0.88, 0.76], keep: () => true }),
  story: '<b>Tanaji Malusare</b> had been a companion of Shivaji Maharaj since their young days. The treaty of 1665 had cost the Maharaj 23 forts. Now he wanted them back, and Kondhana above Pune was one of the strongest. Bare rock stood around it like a second wall. Inside commanded <b>Uday Bhan</b>, a Rajput, with many more men. Tanaji Malusare would go up by rope in the dark. His brother <b>Suryaji</b> waited below the gate with the rest. Reach the gate and let him in.',
  hint: 'Climb the ropes quietly and keep away from the lamps. Then open the gate from inside for Suryaji Malusare.',
  truth: '<b>What happened that night:</b> about 300 men climbed in with Tanaji Malusare; some books say 1,000. He and Uday Bhan met in the fight, and both died. Tanaji Malusare’s brother Suryaji gathered the men again, and the gate was opened. The oldest Maratha chronicle says that 1,200 men of the fort died. In it Shivaji Maharaj says: “One fort has been taken, but another fort is gone.” Later this became the famous saying about the fort and the lion. Much of what everybody knows about the night comes from a ballad that nobody can date with certainty, and the climbing lizard is legend. The name Sinhagad, the lion’s fort, is often said to honour him, but it is probably older than the battle. Where they climbed is disputed; we chose the western cliff. That Suryaji waited before the gate, the breaking rope and the lamps are ours. Most of the forts given up in 1665 were won back by 1671.',

  setup(g) {
    begin(g, { up: 0, rope: 0, snap: 0, seen: 0, loud: 0, open: 0, said: 0, n: 0, waver: 0 }); know(g, (x, y) => rock.open(x, y) / 2);
    clear(g, (e) => far(e, HALL) < 7 || far(e, GATE) < 6 || far(e, FOOT) < 8 || far(e, TOP) < 5 || far(e, WAIT) < 6 || HUTS.some(([x, y]) => far(e, tiles([x, y])) < 5));
    g.addBuilding('gate_x', 1, O + 67, O + 41, true); for (const x of [65, 66, 71, 72, 73]) if (g.canPlace(1, 'wall', O + x, O + 41, true)) g.addBuilding('wall', 1, O + x, O + 41, true);
    clear(g, (e) => Math.abs(e.y - O - 41.5) < 1.6 && e.x > O + 57 && e.x < O + 82); for (let x = 58; x < 80; x++) if (g.map.block[g.map.idx(O + x, O + 41)] && !g.map.occ[g.map.idx(O + x, O + 41)]) g.addBuilding('wall', 1, O + x, O + 41, true); // on over the bare rock, where nobody can walk anyway
    for (const e of g.ents) if (e.type === 'gate_x' || e.type === 'wall') { calm(e); e.door = e.type === 'gate_x' ? 1 : 0; }
    calm(raise(g, 'town', 1, Math.round(HALL.x) - 2, Math.round(HALL.y) - 2)).style = 2; calm(raise(g, 'storehouse', 1, O + 53, O + 62)).style = 2;
    HUTS.forEach(([x, y, men], k) => { for (const d of [-3, 1]) { const b = calm(raise(g, 'house', 1, O + x + d, O + y - 3)); if (b) b.style = 2; } for (const [type, n] of Object.entries(men)) for (const u of station(put(g, type, 1, O + x, O + y + (type === 'matchlockman' ? 3 : 1), many(g, n), 4))) u.hut = k + 1; });
    for (const [x, y] of LAMPS) { const b = calm(raise(g, 'beacon', 1, O + x, O + y)); if (b) b.lit = true; }
    for (const [x, y, n] of POSTS) for (const u of station(put(g, 'spearman', 1, O + x, O + y, many(g, n), 3))) u.watch = 1;
    ROUNDS.forEach((r, k) => put(g, 'spearman', 1, O + r[0][0], O + r[0][1], 2, 2).forEach((u, n) => { u.round = k; u.leg = 1; u.watch = 1; u.lamp = n ? 0 : 1; }));
    for (const u of station([...put(g, 'udaybhan', 1, HALL.x + 4, HALL.y + 3), ...put(g, 'guardsman', 1, HALL.x + 4, HALL.y + 4, many(g, 6), 4), ...put(g, 'spearman', 1, HALL.x + 4, HALL.y + 6, many(g, 3), 5)])) { u.hut = 4; u.hold = 1; }
    put(g, 'tanaji', 0, FOOT.x, FOOT.y - 1); for (const u of put(g, 'mavala', 0, FOOT.x, FOOT.y + 1, 30, 6)) u.band = 1;
    put(g, 'suryaji', 0, WAIT.x, WAIT.y); for (const u of [...put(g, 'pattabaz', 0, WAIT.x, WAIT.y + 1, 6, 6), ...put(g, 'mavala', 0, WAIT.x, WAIT.y + 2, 24, 6), ...put(g, 'archer', 0, WAIT.x, WAIT.y - 2, 6, 6)]) u.band = 2;
    g.task.n = soldiers(g, 1).length; mapped(g);
    hillstone(g); homes(g, [['cistern', 74, 60]], 1);
  },
  night: () => 0.5,
  lights: (g) => [...g.ents.filter((e) => !e.dead && (e.lit || e.type === 'town')).map((e) => ({ x: e.x, y: e.y, r: e.type === 'beacon' ? 3.6 : 2.6 })), ...mine(g, 1).filter((u) => u.lamp).map((u) => ({ x: u.x, y: u.y, r: 2.4 }))],

  judge(g) {
    const T = g.task, A = mine(g, 0, 'tanaji')[0], B = mine(g, 0, 'suryaji')[0], us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 70; mend(g);
    const K = mine(g, 1, 'udaybhan')[0], over = (u) => u.up || u.band === 2 || u.type === 'suryaji', high = us.filter((u) => u.up || (over(u) && u.y > GATE.y + 0.8));
    for (const u of foes) if (u.def.los > 4) u.def = dim(u.type);
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'Quietly. Two men are up already and have let down a rope. It hangs at the ring. Whoever stands in the ring climbs up, one man after the other. Keep away from every guard, not only from the lamps.', false, FOOT); }

    // the rope: it carries one man at a time
    const foot = us.filter((u) => u.band !== 2 && u.type !== 'suryaji' && !u.up && far(u, FOOT) < 8).sort((a, b) => (b.type === 'tanaji') - (a.type === 'tanaji') || far(a, FOOT) - far(b, FOOT));
    if (T.snap && g.time > T.snap && T.snap > 0) { T.snap = -1; say(g, 'They have tied the rope again. Next man, up!'); ping(g, FOOT); }
    for (const u of mine(g, 0)) if (u.climb ? u.def.face !== 'ropeclimber' : u.def.face === 'ropeclimber') u.def = u.climb ? climbing(u.type) : UNITS[u.type]; // up: he stands on the plateau like the others (js/game.js, climb)
    if (T.up >= SNAP && !T.snap && !mine(g, 0).some((u) => u.climb)) { T.snap = g.time + KNOT; ping(g, FOOT); say(g, 'The rope has broken! Nobody was on it. Those who are up must do without the others for a while.', true); }
    if (T.snap <= 0 && foot.length && !(T.up >= SNAP && !T.snap)) {
      T.rope += dt; if (T.rope > ROPE) {
        T.rope = 0; const u = foot[0], p = g.map.nearestPassable(Math.floor(TOP.x + T.up % 4 - 1.5), Math.floor(TOP.y - Math.floor(T.up / 4) % 4)); if (p) { u.climb = { way: [{ x: u.x, y: u.y }, ...BENDS, { x: p[0] + 0.5, y: p[1] + 0.5 }], secs: CLIMB, f: 0 }; u.path = null; u.order = null; u.def = climbing(u.type); u.up = 1; T.up++; if (T.up === 1) { ping(g, TOP); say(g, 'The rope holds. Next man, up!'); } }
      }
    }

    // does the watch see anybody?
    const watch = foes.filter((u) => u.watch && !u.line);
    if (!T.loud) {
      let eye = null, who = null; for (const u of high) { const R = lit(g, u) ? 6 : 2.8, w = watch.find((v) => far(u, v) < R); if (w) { eye = w; who = u; break; } }
      T.seen = eye ? T.seen + dt : Math.max(0, T.seen - dt * 0.5);
      if (eye && g.time > (T.warned || 0)) { T.warned = g.time + 14; ping(g, eye); say(g, 'A guard is looking at these men. Away from him, and out of the light!', true, who); }
      if (foes.some((u) => u.lastHit && g.time - u.lastHit < 2)) T.cry = (T.cry || 0) + dt; if (T.cry > 4) T.seen = 99; // steel is heard far in the night
      if (T.seen > WARY[g.difficulty]) { T.loud = g.time; ping(g, HALL); say(g, 'A guard has seen the climbers! Uday Bhan is calling his men. There is no way back now. To the gate!', true); }
      for (const u of watch) if (u.round !== undefined) { const r = ROUNDS[u.round], p = tiles(r[u.leg]); if (far(u, p) < 1.8) u.leg = (u.leg + 1) % r.length; if (!u.order || u.order.t !== 'move') { const q = tiles(r[u.leg]); g.cmdMove([u], q.x, q.y, false); } } else { if (far(u, u.post) > 2 && !u.order) g.cmdMove([u], u.post.x, u.post.y, false); still(u); }
      for (const u of foes) if (u.hut) still(u); for (const u of [...us, ...foes]) { u.scanT = 3; if (u.owner === 0) still(u); }
    } else {
      const t = g.time - T.loud; for (const u of foes) if (u.hut && t < 8 + ((u.id * 37) % 100) / 100 * ({ easy: 62, standard: 60 }[g.difficulty] || 52)) { u.scanT = 3; still(u); } // one after the other finds his weapon
      const ready = foes.filter((u) => !u.line && (!u.order || u.order.t !== 'wait')), guards = ready.filter((u) => u.watch && !u.hold && far(u.post || u, INSIDE) < 4 && !T.open); hunt(g, ready.filter((u) => !u.hold && !guards.includes(u)), high[0] || null, 0);
      for (const u of guards) { const v = high.find((q) => far(q, u) < 7); if (v) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], v); } else if (u.post && far(u, u.post) > 2) g.cmdMove([u], u.post.x, u.post.y, false); }
      const HOLD = { x: HALL.x + 4, y: HALL.y + 4 };
      const late = foes.filter((u) => u.far), rest = foes.filter((u) => !u.hold && !u.far).length;
      if (T.open && !T.stand && (T.far || 0) < FAR.length && (T.far ? late.length <= 3 && (T.quiet ||= g.time) + REST < g.time || g.time > T.farAt + 110 : g.time > T.open + 16 && (rest <= 8 || g.time > T.open + 60))) {
        const [at, men, words] = FAR[T.far || 0], p = tiles(at); T.far = (T.far || 0) + 1; T.farAt = g.time; T.quiet = 0; for (const [type, n] of Object.entries(men)) for (const u of put(g, type, 1, p.x, p.y, many(g, n), 4)) u.far = 1; ping(g, p); say(g, words, true);
      }
      if (K && !T.stand) { if (K.hp <= K.maxHp * 0.7 && !T.door) { T.door = 1; K.fled = true; g.cmdMove([K], HALL.x + 4, HALL.y + 2, false); say(g, 'His guards stand close round Uday Bhan and lead him to the hall. Nobody can strike him now. First beat the men who come from the rest of the fort.'); } K.hp = Math.max(K.hp, K.maxHp * 0.7); if (T.door) { K.scanT = 3; K.cooldown = Math.max(K.cooldown, 1.5); if (!K.order || K.order.t !== 'move') { K.path = null; K.order = { t: 'wait', left: 1.6 }; } } } // inside the door nobody can strike him, and he strikes nobody; he is not beaten before the last stand
      if (T.open && !T.stand && K && T.far >= FAR.length && ((late.length <= 3 && g.time > T.farAt + 20) || g.time > T.farAt + 110)) { // whoever is left goes back to the hall
        T.stand = g.time; K.fled = false; if (T.door) K.order = null; T.wall = K.hp; foes.forEach((u, i) => { if (!u.hold) { u.hold = 1; u.back = g.time + 12; u.post = { x: HOLD.x - 3 + i % 7, y: HOLD.y + 3 + Math.floor(i / 7) % 3 }; g.cmdMove([u], u.post.x, u.post.y, false); } });
        for (const u of station([...put(g, 'guardsman', 1, HOLD.x, HOLD.y, many(g, 5), 5), ...put(g, 'swordsman', 1, HOLD.x, HOLD.y + 2, many(g, 7), 7)])) u.hold = 1; // the men of his house
        ping(g, HALL); say(g, near(g, 0, HALL, 9).length > 5 ? 'Uday Bhan stands before the hall with his last men, and now he can be struck. All together!' : 'They fall back to the hall. Uday Bhan stands there with his last men, and now he can be struck. Draw breath first, away from the hall, and then go together.');
      }
      for (const u of ready) if (u.hold) {
        if (u.back > g.time && far(u, u.post) > 2) continue; const v = high.filter((q) => far(q, u) < 6 && far(q, HOLD) < 10).sort((a, b) => far(a, u) - far(b, u))[0];
        if (v) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], v); } else if (far(u, u.post || HOLD) > 2 && (!u.order || u.order.t !== 'move')) g.cmdMove([u], (u.post || HOLD).x, (u.post || HOLD).y, false);
      }
      if (K) { const by = near(g, 1, K, 6).length - 1; T.shield = by >= 5; if (T.shield && K.hp < T.wall) K.hp = Math.min(T.wall, K.hp + (T.wall - K.hp) * 0.5); T.wall = K.hp; } // while his men stand before him few blows reach him
      if (T.stand) for (const u of us) if (over(u) && u.hp < u.maxHp && !foes.some((v) => far(u, v) < 9)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.035 * dt); // they draw breath
      else for (const u of us) if (over(u) && u.hp < u.maxHp && !foes.some((v) => far(u, v) < 9)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.02 * dt); // and a little between two attacks
    }

    // the gate, from inside
    const door = g.ents.find((e) => e.door && !e.dead);
    if (!T.open && door) {
      const by = near(g, 0, INSIDE, 4).filter((u) => u.y > GATE.y).length, held = near(g, 1, INSIDE, 3).length; T.bar = by >= 3 && by > held ? (T.bar || 0) + dt : Math.max(0, (T.bar || 0) - dt * 0.5);
      if (T.bar > OPEN) { T.open = g.time; T.loud ||= g.time; for (const e of g.ents) if (!e.dead && (e.type === 'gate_x' || e.type === 'wall')) { g.stand(e, false); e.owner = 0; g.stand(e, true); } ping(g, GATE); say(g, 'The gate is open! Bring Suryaji Malusare and his men in!'); }
    }

    // the brothers: the fort is lost when both are wounded
    signs(g, 'tanaji', 'Tanaji Malusare', A || null, !!B); signs(g, 'suryaji', 'Suryaji Malusare', B || null, !!A);
    if (!A && !T.fell) { T.fell = g.time; T.waver = 1; ping(g, B || HALL); say(g, !B ? 'Tanaji Malusare is wounded and carried back.' : T.open ? 'Tanaji Malusare is wounded and carried back. His men look at the ropes. Bring Suryaji Malusare to them, or they will run!' : 'Tanaji Malusare is wounded and carried back. His men look at the ropes, and the gate is still shut.', true); }
    if (T.waver) {
      const shaken = us.filter((u) => u.band === 1 && u.up);
      if (B && !T.open && g.time > T.fell + 15) { T.waver = 0; for (const u of shaken) u.order = null; say(g, 'From below the gate they hear Suryaji Malusare call: “We are here! Open to us!” They turn round.'); } // he cannot come to them while it is shut
      else if (B && shaken.some((u) => far(u, B) < 9)) { T.waver = 0; for (const u of shaken) u.order = null; say(g, 'Suryaji Malusare stands among them. “The ropes are cut! Will you run while he lies wounded?” They turn round.'); }
      else for (const u of shaken) { u.scanT = 3; u.cooldown = Math.max(u.cooldown, 0.8); if (far(u, TOP) > 5 && (!u.order || u.order.t !== 'move')) g.cmdMove([u], TOP.x + u.id % 3, TOP.y - u.id % 3, false); }
    }
    if (K && T.stand && !T.last && K.hp < K.maxHp * 0.55) K.hp = Math.max(K.hp, K.maxHp * 0.45);
    if (K && T.stand && !T.last && !T.shield && K.hp < K.maxHp * 0.55) { // once he steps back to the door, and the men of the hall come out to him
      T.last = g.time; for (const u of station(put(g, 'guardsman', 1, HALL.x + 4, HALL.y + 1, many(g, 5), 5))) u.hold = 1; g.cmdMove([K], HALL.x + 4, HALL.y + 2, false); K.back = g.time + 6; K.post = { x: HALL.x + 4, y: HALL.y + 2 };
      ping(g, K); say(g, 'Uday Bhan is wounded and steps back to the door. The last men of his house come out and stand before him.');
    }
    if (!K && !T.duel) { T.duel = g.time; say(g, 'Uday Bhan is beaten, sword in hand. His men have nobody to lead them now.'); }

    // ---- the last two places
    if (T.duel && T.open && (T.line || 0) <= LAST.length && g.time > T.duel + 12) {
      const old = T.line ? LAST[T.line - 1] : null, size = (n) => Math.round(n * LASTS[g.difficulty]), left = foes.filter((u) => u.line).length; T.left = left;
      if (old && !T.more && left <= T.lines * 0.45) { // help from the side
        T.more = 1; const f = tiles(old.from), p = tiles(old.at); for (const [type, n] of Object.entries(old.more)) put(g, type, 1, f.x, f.y, size(n), 4).forEach((u, k) => { u.line = T.line; u.hold = 1; u.post = { x: p.x - 2 + k % 5, y: p.y + k % 3 }; }); T.lines = mine(g, 1).filter((u) => u.line && !u.fled).length; T.left = T.lines; ping(g, f); say(g, old.next, true, f);
      } else if (old && left <= T.lines * 0.2 && !T.calm) T.calm = g.time;
      else if (!old || (T.calm && (T.line >= LAST.length || g.time > T.calm + LULL[g.difficulty]))) {
        T.calm = 0; T.more = 0;
        T.line = (T.line || 0) + 1; const L = LAST[T.line - 1];
        if (L) { const p = tiles(L.at); let k = 0; const come = (u) => { u.line = T.line; u.hold = 1; u.far = 0; u.order = null; u.post = { x: p.x - 2.5 + k % 6, y: p.y - 1 + Math.floor(k / 6) % 3 }; k++; g.cmdMove([u], u.post.x, u.post.y, false); u.back = g.time + 25; };
          foes.forEach(come); for (const [type, n] of Object.entries(L.men)) for (const u of put(g, type, 1, p.x, p.y, Math.max(0, size(n) - Math.floor((foes.length * n) / 20)), 5)) come(u); // whoever got away from the hall runs there
          T.lines = k; T.left = k; ping(g, p); say(g, L.words, true, p); }
      }
    }
    for (const u of foes) if (u.line) { if (u.back > g.time && far(u, u.post) > 2) continue; const v = high.filter((q) => far(q, u) < 8 && far(q, u.post) < 11).sort((a, b) => far(a, u) - far(b, u))[0]; if (v || (T.left <= 3 && high.length)) { const w = v || high.sort((a, b) => far(a, u) - far(b, u))[0]; if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], w); } else if (far(u, u.post) > 2 && (!u.order || u.order.t !== 'move')) g.cmdMove([u], u.post.x, u.post.y, false); } // the last three do not hide

    if (!T.none && !T.open && g.time > 60 && !us.some((u) => u.up || u.band === 1)) { T.none = g.time; T.waver = 0; ping(g, INSIDE); say(g, 'Nobody is left on the rock to open the gate. Suryaji Malusare leads his men back down the path.', true); }
    if (!A && !B) { T.end = 'brothers'; g.over = 'defeat'; }
    else if (T.duel && T.open && T.line > LAST.length) { if (!T.won) { T.won = g.time; for (const u of foes) { u.fled = true; u.order = null; } const hut = g.active.filter((e) => e.type === 'house' && !e.dead).sort((a, b) => far(a, tiles(LAST[0].at)) - far(b, tiles(LAST[0].at)))[0]; if (hut) { hut.hp = hut.maxHp * 0.3; ping(g, hut); } say(g, 'The rest lay down their arms. On the hill a hut is burning, so that the Maharaj can see it.'); } else if (g.time > T.won + 7) { T.end = 'won'; g.over = 'victory'; } }
    else if (us.length < 6 || (T.none && g.time > T.none + 7)) { T.end = 'spent'; g.over = 'defeat'; } else if (g.time > DAWN) { T.end = 'dawn'; g.over = 'defeat'; }
  },

  sight: (g, name) => (name === 'climbrope' && g.task.snap > 0 ? 'climbrope_broken' : name), // js/render.js, sights
  rings: (g) => { const T = g.task; return [...(T.up < 31 && !(T.snap > 0) ? [{ x: FOOT.x, y: FOOT.y, r: 8, name: 'The rope' }] : []), ...(T.open ? [] : [{ x: INSIDE.x, y: INSIDE.y, r: 4, name: 'The gate' }]), ...(T.line && T.line <= LAST.length ? [{ ...tiles(LAST[T.line - 1].at), r: 5, name: LAST[T.line - 1].name.replace(/^the ./, (s) => s[4].toUpperCase()), bad: !T.calm }] : [])]; }, // the foot of the rope, and the gate from inside

  tasks(g) {
    const T = g.task, A = mine(g, 0, 'tanaji')[0], B = mine(g, 0, 'suryaji')[0], K = mine(g, 1, 'udaybhan')[0], out = [], late = T.open ? ['The gate is open'] : [], foes = soldiers(g, 1).length;
    if (T.snap > 0) out.push({ text: `${T.up} men are up. The rope is broken: ${clock(Math.max(0, T.snap - g.time))}`, bar: 1 - Math.max(0, T.snap - g.time) / KNOT }); 
    if (!T.open) out.push({ text: 'Bring at least three men to the gate, and more than the enemy has there', bar: (T.bar || 0) / OPEN });
    if (!(T.snap > 0) && T.up < 31) (T.open ? late : out).push(`${T.up} ${T.up === 1 ? 'man is' : 'men are'} up. The rope hangs at the ring`); // the phone shows the first line only: an order, not a number
    if (!T.loud) { if (T.seen > 0.4) out.push({ text: 'A guard is looking this way', bar: Math.min(1, T.seen / WARY[g.difficulty]), bad: true }); } else out.push(K && T.door && !T.stand ? { text: `Uday Bhan is guarded at the hall. First beat the others: ${foes} enemies`, bar: K.hp / K.maxHp, bad: true } : K ? { text: `Defeat Uday Bhan${health(K)}${T.shield && T.stand ? '. His men stand before him' : ''}`, bar: K.hp / K.maxHp, bad: true } : T.calm ? 'It is quiet for a moment. Gather your men' : T.line && T.line <= LAST.length ? { text: `Take ${LAST[T.line - 1].name}: ${T.left} still fight`, bar: 1 - T.left / Math.max(1, T.lines) } : 'Uday Bhan is beaten', `Enemies in the fort: ${foes}`);
    out.push(...late);
    if (T.waver) out.push({ text: T.open ? 'Tanaji Malusare’s men want to run: bring Suryaji Malusare to them' : 'Tanaji Malusare’s men are losing courage', bar: 1, bad: true });
    out.push({ text: A ? `Tanaji Malusare${health(A)}` : 'Tanaji Malusare is wounded', bar: A ? A.hp / A.maxHp : 0 }, { text: B ? `Suryaji Malusare${health(B)}` : 'Suryaji Malusare is wounded', bar: B ? B.hp / B.maxHp : 0 }); return out;
  },
  risks: (g) => [alive('Tanaji Malusare', mine(g, 0, 'tanaji')[0]), alive('Suryaji Malusare', mine(g, 0, 'suryaji')[0]), atLeast(soldiers(g, 0).length, 6, true), until('Morning', DAWN - g.time, true)], // one of the brothers must live
  ending(g) {
    const T = g.task;
    if (g.over === 'victory') return ['The fort is taken', T.fell ? 'The gate was taken, and Kondhana belonged to Shivaji Maharaj again. Tanaji Malusare had been carried wounded out of the fight.' : 'The gate was taken, and Kondhana belonged to Shivaji Maharaj again. Both brothers stood at the open gate.'];
    return { brothers: ['Both brothers are wounded and carried away', 'Both brothers were wounded, and the ropes hung empty in the dark. Kondhana stayed with the emperor’s men.'], dawn: ['It grows light', 'Now they could count the climbers. Those who still could climbed down the way they had come.'] }[T.end] || ['Too few', 'There were not enough men left to hold a gate, let alone a fort.'];
  },
};
