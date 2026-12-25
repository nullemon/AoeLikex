// Shivaji, The Storm: Sinhagad, then called Kondhana, the night of 4 February 1670. Facts and sources: docs/campaigns.md, section 6; the ground: docs/places/sinhagad.md.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hunt, station } from './kit.js';
import { UNITS } from '../data.js';
import { many, far, know, mapped, ping, calm, near } from './pratap_land.js';
import { begin, tiles } from './shivaji_land.js';
import rock from '../lands/sinhagad.js';

const FOOT = tiles([44, 78]), TOP = tiles([47, 65]), GATE = tiles([69, 41.5]), INSIDE = tiles([69, 44.5]), HALL = tiles([57, 57]), WAIT = tiles(rock.marks.Suryaji);
const ROPE = 2.2, SNAP = 16, KNOT = 40, OPEN = 5, DAWN = 600; // seconds for one man on the rope; how many are up when it breaks; seconds until it is tied again; to open the gate; until morning
const WARY = { easy: 5, standard: 3.5, hard: 3 }; // seconds a watchman looks before he cries out
const ROUNDS = [[[50, 60], [62, 66], [66, 74], [62, 66]], [[72, 46], [58, 54], [66, 60], [74, 52]]]; // two pairs with a lamp, each on its round
const POSTS = [[69, 45, 5], [82, 45, 3], [67, 79, 3]]; // the watch at the gate, at the eastern end, above the southern gate
const HUTS = [[57, 50, { swordsman: 13, matchlockman: 5 }], [74, 50, { swordsman: 11, spearman: 6 }], [64, 69, { spearman: 8, swordsman: 7, matchlockman: 5 }]]; // where the garrison sleeps
const LAMPS = [[66, 44], [72, 44], [60, 60], [80, 47], [65, 76]];
const short = {}, dim = (type) => (short[type] ||= { ...UNITS[type], los: Math.min(UNITS[type].los, 4), atk: UNITS[type].atk * 0.95 }); // in the night nobody sees far, or strikes as well as by day
const still = (u) => { if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const lit = (g, u) => g.ents.some((e) => e.lit && !e.dead && far(u, e) < 3.4) || mine(g, 1).some((v) => v.lamp && far(u, v) < 2.6);

export const sinhagad = {
  places: { FOOT, TOP, INSIDE, HALL, GATE }, // for the practice players
  names: ['Marathas', 'Mughals'], flags: ['maratha', 'mughal'], nobuild: true, notrain: true, weather: 'fair',
  land: rock.with({ woods: 'hills', starts: [rock.marks.Ropes, rock.marks.Fort], soil: [1.06, 0.88, 0.76], keep: () => true }),
  story: 'You are <b>Tanaji Malusare</b>, a companion of the king since your young days. The treaty of 1665 cost him 23 forts. Now he wants them back, and Kondhana above Pune is one of the strongest. Bare rock stands around it like a second wall. Inside commands <b>Uday Bhan</b>, a Rajput, with many more men than you. You will go up by rope in the dark. Your brother <b>Suryaji</b> waits below the gate with the rest. Reach the gate and let him in.',
  hint: 'Bring your men to the ropes and climb in silence. Keep away from the lamps, then fight your way to the gate and open it for Suryaji.',
  truth: '<b>What happened that night:</b> about 300 men climbed in with Tanaji; some books say 1,000. He and Uday Bhan met in the fight, and both died. Tanaji’s brother Suryaji rallied the men, and the gate was opened. The oldest Maratha chronicle reports 1,200 dead in the garrison. In it Shivaji says: “One fort has been taken, but another fort is gone.” Later this became the famous saying about the fort and the lion. Much of what everybody knows about the night comes from a ballad that nobody can date with certainty, and the climbing lizard is legend. The name Sinhagad, the lion’s fort, is probably older than the battle. Where they climbed is disputed; we chose the western cliff. That Suryaji waited before the gate, the breaking rope and the lamps are ours. Most of the forts given up in 1665 were won back by 1671.',

  setup(g) {
    begin(g, { up: 0, rope: 0, snap: 0, seen: 0, loud: 0, open: 0, said: 0, n: 0, waver: 0 }); know(g, (x, y) => rock.open(x, y) / 2);
    clear(g, (e) => far(e, HALL) < 7 || far(e, GATE) < 6 || far(e, FOOT) < 8 || far(e, TOP) < 5 || far(e, WAIT) < 6 || HUTS.some(([x, y]) => far(e, tiles([x, y])) < 5));
    g.addBuilding('gate_x', 1, O + 67, O + 41, true); for (const x of [65, 66, 71, 72, 73]) if (g.canPlace(1, 'wall', O + x, O + 41, true)) g.addBuilding('wall', 1, O + x, O + 41, true);
    for (const e of g.ents) if (e.type === 'gate_x' || e.type === 'wall') { calm(e); e.door = e.type === 'gate_x' ? 1 : 0; }
    calm(raise(g, 'town', 1, Math.round(HALL.x) - 2, Math.round(HALL.y) - 2)).style = 2; calm(raise(g, 'storehouse', 1, O + 53, O + 62)).style = 2;
    HUTS.forEach(([x, y, men], k) => { for (const d of [-3, 1]) { const b = calm(raise(g, 'house', 1, O + x + d, O + y - 3)); if (b) b.style = 2; } for (const [type, n] of Object.entries(men)) for (const u of station(put(g, type, 1, O + x, O + y + (type === 'matchlockman' ? 3 : 1), many(g, n), 4))) u.hut = k + 1; });
    for (const [x, y] of LAMPS) { const b = calm(raise(g, 'beacon', 1, O + x, O + y)); if (b) b.lit = true; }
    for (const [x, y, n] of POSTS) for (const u of station(put(g, 'spearman', 1, O + x, O + y, many(g, n), 3))) u.watch = 1;
    ROUNDS.forEach((r, k) => put(g, 'spearman', 1, O + r[0][0], O + r[0][1], 2, 2).forEach((u, n) => { u.round = k; u.leg = 1; u.watch = 1; u.lamp = n ? 0 : 1; }));
    for (const u of station([...put(g, 'udaybhan', 1, HALL.x + 4, HALL.y + 3), ...put(g, 'guardsman', 1, HALL.x + 4, HALL.y + 4, many(g, 6), 4)])) u.hut = 4;
    put(g, 'tanaji', 0, FOOT.x, FOOT.y - 1); for (const u of put(g, 'mavala', 0, FOOT.x, FOOT.y + 1, 30, 6)) u.band = 1;
    put(g, 'suryaji', 0, WAIT.x, WAIT.y); for (const u of [...put(g, 'mavala', 0, WAIT.x, WAIT.y + 1, 30, 6), ...put(g, 'archer', 0, WAIT.x, WAIT.y - 2, 6, 6)]) u.band = 2;
    g.task.n = soldiers(g, 1).length; mapped(g);
  },
  night: () => 0.5,
  lights: (g) => [...g.ents.filter((e) => !e.dead && (e.lit || e.type === 'town')).map((e) => ({ x: e.x, y: e.y, r: e.type === 'beacon' ? 3.6 : 2.6 })), ...mine(g, 1).filter((u) => u.lamp).map((u) => ({ x: u.x, y: u.y, r: 2.4 }))],

  judge(g) {
    const T = g.task, A = mine(g, 0, 'tanaji')[0], B = mine(g, 0, 'suryaji')[0], us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 70; mend(g);
    const K = mine(g, 1, 'udaybhan')[0], over = (u) => u.up || u.band === 2 || u.type === 'suryaji', high = us.filter((u) => u.up || (over(u) && u.y > GATE.y + 0.8));
    for (const u of foes) if (u.def.los > 4) u.def = dim(u.type);
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'Softly. Two men are on the rock already, and they have let down a rope. Whoever stands at its foot goes up, one after the other.'); }

    // the rope: it carries one man at a time
    const foot = us.filter((u) => u.band !== 2 && u.type !== 'suryaji' && !u.up && far(u, FOOT) < 8).sort((a, b) => (b.type === 'tanaji') - (a.type === 'tanaji') || far(a, FOOT) - far(b, FOOT));
    if (T.snap && g.time > T.snap && T.snap > 0) { T.snap = -1; say(g, 'They have tied the rope again. Next man, up!'); ping(g, FOOT); }
    if (T.snap <= 0 && foot.length) {
      T.rope += dt; if (T.rope > ROPE) {
        T.rope = 0; const u = foot[0], p = g.map.nearestPassable(Math.floor(TOP.x + T.up % 4 - 1.5), Math.floor(TOP.y - Math.floor(T.up / 4) % 4)); if (p) { u.x = p[0] + 0.5; u.y = p[1] + 0.5; u.path = null; u.order = null; u.up = 1; T.up++; if (T.up === 1) { ping(g, TOP); say(g, 'The rope holds. Next man, up!'); } }
        if (T.up === SNAP && !T.snap) { T.snap = g.time + KNOT; ping(g, FOOT); say(g, 'The rope has broken! Those who are up must do without the others for a while.', true); }
      }
    }

    // does the watch see anybody?
    const watch = foes.filter((u) => u.watch);
    if (!T.loud) {
      let eye = null; for (const u of high) { const R = lit(g, u) ? 6 : 2.8, w = watch.find((v) => far(u, v) < R); if (w) { eye = w; break; } }
      T.seen = eye ? T.seen + dt : Math.max(0, T.seen - dt * 0.5);
      if (eye && !T.warned) { T.warned = 1; ping(g, eye); say(g, 'A sentry is looking this way. Out of the light!', true); }
      if (foes.some((u) => u.lastHit && g.time - u.lastHit < 2)) T.cry = (T.cry || 0) + dt; if (T.cry > 4) T.seen = 99; // steel is heard far in the night
      if (T.seen > WARY[g.difficulty]) { T.loud = g.time; ping(g, HALL); say(g, 'A sentry has cried out. Torches everywhere, and Uday Bhan is calling his men. Now there is no way back. To the gate!', true); }
      for (const u of watch) if (u.round !== undefined) { const r = ROUNDS[u.round], p = tiles(r[u.leg]); if (far(u, p) < 1.8) u.leg = (u.leg + 1) % r.length; if (!u.order || u.order.t !== 'move') { const q = tiles(r[u.leg]); g.cmdMove([u], q.x, q.y, false); } } else { if (far(u, u.post) > 2 && !u.order) g.cmdMove([u], u.post.x, u.post.y, false); still(u); }
      for (const u of foes) if (u.hut) still(u); for (const u of [...us, ...foes]) { u.scanT = 3; if (u.owner === 0) still(u); }
    } else {
      const t = g.time - T.loud; for (const u of foes) if (u.hut && t < 5 + ((u.id * 37) % 100) / 100 * 14) { u.scanT = 3; still(u); } // one after the other finds his weapon
      const ready = foes.filter((u) => !u.order || u.order.t !== 'wait'), guards = ready.filter((u) => u.watch && far(u.post || u, INSIDE) < 4 && !T.open); hunt(g, ready.filter((u) => u !== K && !guards.includes(u)), high[0] || null, 0);
      for (const u of guards) { const v = high.find((q) => far(q, u) < 7); if (v) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], v); } else if (u.post && far(u, u.post) > 2) g.cmdMove([u], u.post.x, u.post.y, false); }
      if (K && t > 14) { const aim = A && A.up ? A : B && high.includes(B) ? B : high[0]; if (aim && (!u_on(K, aim) || !K.order)) g.cmdAttack([K], aim); }
    }

    // the gate, from inside
    const door = g.ents.find((e) => e.door && !e.dead);
    if (!T.open && door) {
      const by = near(g, 0, INSIDE, 4).filter((u) => u.y > GATE.y).length, held = near(g, 1, INSIDE, 3).length; T.bar = by >= 3 && by > held ? (T.bar || 0) + dt : Math.max(0, (T.bar || 0) - dt * 0.5);
      if (T.bar > OPEN) { T.open = g.time; T.loud ||= g.time; for (const e of g.ents) if (!e.dead && (e.type === 'gate_x' || e.type === 'wall')) { g.stand(e, false); e.owner = 0; g.stand(e, true); } ping(g, GATE); say(g, 'The gate is open! Suryaji, bring them in!'); }
    }

    // the brothers
    if (!A && !T.fell) { T.fell = g.time; T.waver = 1; ping(g, B || HALL); say(g, B ? 'Tanaji is down. His men look back at the ropes. Suryaji, go to them, or they will run!' : 'Tanaji is down.', true); }
    if (T.waver) {
      const shaken = us.filter((u) => u.band === 1 && u.up); if (B && shaken.some((u) => far(u, B) < 9)) { T.waver = 0; for (const u of shaken) u.order = null; say(g, 'Suryaji stands among them. “The ropes are cut! Will you leave him lying here?” They turn round.'); }
      else for (const u of shaken) { u.scanT = 3; u.cooldown = Math.max(u.cooldown, 0.8); if (far(u, TOP) > 5 && (!u.order || u.order.t !== 'move')) g.cmdMove([u], TOP.x + u.id % 3, TOP.y - u.id % 3, false); }
    }
    if (!K && !T.duel) { T.duel = g.time; say(g, 'Uday Bhan has fallen, sword in hand. Those of his men who are still in the dark hear nobody command them any more.'); }

    if (!A && !B) { T.end = 'brothers'; g.over = 'defeat'; }
    else if (T.duel && T.open && foes.length <= T.n * 0.3) { if (!T.won) { T.won = g.time; for (const u of foes) { u.fled = true; u.order = null; } const hut = g.ents.find((e) => e.type === 'house' && !e.dead); if (hut) { hut.hp = hut.maxHp * 0.3; ping(g, hut); } say(g, 'The rest lay down their arms. On the hill a hut is burning, so that the king can see it.'); } else if (g.time > T.won + 7) { T.end = 'won'; g.over = 'victory'; } }
    else if (us.length < 6 || (!T.open && g.time > 60 && !us.some((u) => u.up || u.band === 1))) { T.end = 'spent'; g.over = 'defeat'; } else if (g.time > DAWN) { T.end = 'dawn'; g.over = 'defeat'; }
  },

  tasks(g) {
    const T = g.task, A = mine(g, 0, 'tanaji')[0], B = mine(g, 0, 'suryaji')[0], K = mine(g, 1, 'udaybhan')[0], out = [], foes = soldiers(g, 1).length;
    if (T.snap > 0) out.push({ text: `${T.up} men are up. The rope is broken: ${clock(Math.max(0, T.snap - g.time))}`, bar: 1 - Math.max(0, T.snap - g.time) / KNOT }); else if (T.up < 31) out.push(`${T.up} men are up on the rock`);
    out.push(T.open ? 'The gate is open' : { text: 'Open the gate from inside: three men, and more than the enemy has there', bar: (T.bar || 0) / OPEN });
    if (!T.loud) { if (T.seen > 0.4) out.push({ text: 'A sentry is looking this way', bar: Math.min(1, T.seen / WARY[g.difficulty]), bad: true }); } else out.push(K ? { text: `Defeat Uday Bhan${health(K)}`, bar: K.hp / K.maxHp, bad: true } : 'Uday Bhan has fallen', `The garrison: ${foes} men. At ${Math.floor(T.n * 0.3)} they give up`);
    if (T.waver) out.push({ text: 'Tanaji’s men waver: bring Suryaji to them', bar: 1, bad: true });
    out.push({ text: A ? `Tanaji${health(A)}` : 'Tanaji has fallen', bar: A ? A.hp / A.maxHp : 0 }, { text: B ? `Suryaji${health(B)}` : 'Suryaji has fallen', bar: B ? B.hp / B.maxHp : 0 }); return out;
  },
  ending(g) {
    const T = g.task;
    if (g.over === 'victory') return ['The fort is taken', T.fell ? 'The gate is yours, and a burning hut on the hill tells the king that the fort is taken. He does not know yet what it cost.' : 'The gate is yours, and a burning hut on the hill tells the king that the fort is taken. Tanaji sits down on the wall beside his brother. In truth he did not live to see it.'];
    return { brothers: ['Both brothers have fallen', 'The ropes hang empty in the dark. Kondhana stays with the emperor’s men.'], dawn: ['It grows light', 'Now they can count you. Those who still can climb down the way they came.'] }[T.end] || ['Too few', 'There are not enough of you left to hold a gate, let alone a fort.'];
  },
};
function u_on(u, aim) { return u.order && u.order.t === 'attack' && u.order.id === aim.id; }
