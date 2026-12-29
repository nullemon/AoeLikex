// The campaign of Shivaji, the first part: The Hills, 1648 to 1660. Facts and sources: docs/campaigns.md, section 6; the ground: docs/places/.
// Marathas and Muslims stand on both sides. Shivaji is never seen dying: if he falls he is carried off, and the battle is lost.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave, alive, atLeast, among } from './kit.js';
import { force, many, far, know, mapped, wounded, ping, calm, go, spot } from './pratap_land.js';
import { NAMES, FLAGS, begin, tiles, ramparts, hillstone, homes, tough } from './shivaji_land.js';
import javli from '../lands/pratapgad.js';

export { purandar, kolhapur } from './shivaji_hills.js';
export { purandar1665 } from './shivaji_storm.js';
export { pune } from './shivaji_pune.js';
export { umberkhind } from './shivaji_umber.js';
export { sinhagad } from './shivaji_sinha.js';
export { panhala1673 } from './shivaji_sixty.js';
export { lastride } from './shivaji_last.js';
export { vellore } from './shivaji_vellore.js';
export { ponda } from './shivaji_ponda.js';
export { umrani } from './shivaji_umrani.js';
export { salher } from './shivaji_salher.js';
export { dindori } from './shivaji_road.js';
export { panhala, pavankhind, chakan } from './shivaji_rain.js';

// ================================================================ Pratapgad, 10 November 1659
// The forest valley below the fort: docs/places/pratapgad.md. The battle begins after the meeting. The army of Bijapur rests by Par and knows nothing.
const P = javli.marks, CAMP = tiles(P.Camp), HALF = tiles(P.Halfway || P.Meeting), OUT = javli.road('radtondi'), WOODS = ['Wood1', 'Wood7', 'Wood3', 'Wood4', 'Wood5', 'Wood6', 'Wood2', 'Wood8'].filter((k) => P[k]).map((k) => tiles(P[k]));
const edge = [OUT[0], OUT[OUT.length - 1]].sort((a, b) => Math.hypot(b[0] - P.Camp[0], b[1] - P.Camp[1]) - Math.hypot(a[0] - P.Camp[0], a[1] - P.Camp[1]))[0], AWAY = tiles(edge); // the road back to Wai
// The four quarters of the camp, counted from its middle. need: a quarter gives up when no more than this part of it is left.
const QUARTERS = [
  { name: 'the horse lines', x: -5.5, y: 3, men: { bijapurhorse: 18 } },
  { name: 'the foot soldiers', x: 5.5, y: 4, men: { swordsman: 12, spearman: 9 } },
  { name: 'the guns', x: 4.5, y: -5.5, men: { matchlockman: 13, cannon: 2 } },
  { name: 'the elephants', x: -3.5, y: -5.5, men: { elephant: 4, spearman: 8 } },
  { name: 'Afzal Khan’s escort', men: { matchlockman: 5, swordsman: 7 } }, // it waited below the meeting place, awake
  { name: 'the reserve from Wai', men: { bijapurhorse: 14, matchlockman: 5 } }, // known to have lain at Wai; that it came up is free (docs/places/pratapgad.md)
  { name: 'the foot soldiers of the reserve', men: { swordsman: 10, spearman: 5, matchlockman: 5 }, say: 'The foot soldiers of the reserve come down the same road. Stand together!' },
  { name: 'the last of them', men: { bijapurhorse: 8, swordsman: 9 }, say: 'Men who ran from the camp have found weapons on the road, and they turn back once more. These are the last.' }, // ours, like the reserve
];
const ESCORT = tiles([64, 65.4]), RESERVE = 210, REST = 46, LATER = 130; // where the escort waits; seconds after the gun until the reserve is in the valley; the rest after a beaten part of it; the next comes after so many at the latest
const GATE = tiles(P.Gate); // where the Maharaj is safest when the reserve comes
const WATCH = [[-8, 1], [10, 0], [2, -9], [-1, 8]]; // pairs of sentries round the camp: awake
const COMING = { easy: 0.9, standard: 1, hard: 1.2 }; // how strong the reserve is
const SLEEP = { easy: 100, standard: 80, hard: 48 }, SECRET = 240; // seconds until they have formed up after the gun; seconds until the news comes down without it
const sides = (at, men) => { // are they pressed from two sides? the widest gap between the directions their enemies come from is then less than 220 degrees
  const a = men.map((u) => Math.atan2(u.y - at.y, u.x - at.x)).sort((p, q) => p - q); if (a.length < 4) return false;
  return Math.max(...a.map((v, k) => (k + 1 < a.length ? a[k + 1] - v : a[0] + Math.PI * 2 - v))) < 3.85;
};

export const pratapgad = {
  names: NAMES, flags: FLAGS, nobuild: true, notrain: true, weather: 'fair',
  village: { standard: { war: { tire: 700 } }, hall: 'own', hush: true, nodes: [['iron', 13, 51, 4], ['berry', 2, 60, 8], ['berry', 20, 62, 8], ['stone', 19, 59, 4]], /* in the corners and beside the gate: they lay in the middle of the yards */ tip: 'The yards on both sides of the hall are free to build on, and so is the open ground before the gate.', folk: [], guard: 0.75, most: 90, comes: 'The meeting', near: 'The tent is ready below the fort. One minute more.', here: 'The hour of the meeting has come.', raises: { town: ['villager'], barracks: ['mavala', 'pattabaz'], range: ['archer'] } },
  land: javli.with({ sights: [['well', 16.5, 59.4], ['haystack', 1.5, 51.5], ['haystack', 29.5, 53.5], ['cart', 29.4, 56.4], ['neem_1', 29.4, 55.4], ['mango_2', 1.5, 56.4], ['peepal_2', 15.5, 51.6], ['tuft1', 24.5, 57.5], ['tuft2', 7.5, 60.5], ['flowerA', 26.4, 57.4], ['tuft1', 17.4, 53.4], ['shrub', 29.2, 52.3], ['tuft2', 2.4, 56.4]], woods: 'hills', starts: [P.Halfway || P.Meeting, P.Camp], soil: [1.06, 0.9, 0.78], keep: () => true }), // the red earth of the western hills
  story: 'Afzal Khan, one of the best generals of Bijapur, had come into these hills to end the small kingdom of <b>Shivaji Maharaj</b>. The Maharaj asked for a meeting under the fort of Pratapgad. Now Afzal Khan was dead, and Shivaji Maharaj was alive. Who struck first will be argued about for centuries. Down in the valley the army of Bijapur was resting. It had heard nothing yet. The Maharaj’s men lay hidden in the forest, and among them was Kanhoji Jedhe, whom Bijapur had called to its own side. They were waiting for the signal gun of the fort. Place them well, then give the sign.',
  hint: 'Gather, build and train soldiers first. Move the hidden bands to the forest edge on different sides of the camp. Then fire the signal gun.',

  setup(g) {
    begin(g, { gun: 0, woke: 0, quarters: QUARTERS.map(() => ({ n: 0, broken: 0 })), seen: 0, spared: 0, said: 0 });
    know(g, javli.open); clear(g, (e) => far(e, CAMP) < 11 || far(e, HALF) < 3 || WOODS.some((w) => far(e, w) < 2.2));
    for (const [x, y] of [[-1, -1], [-10, -2], [8, -1], [-2, 7], [0, -10]]) calm(raise(g, 'camp', 1, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y));
    clear(g, (e) => javli.plan.wall.some(([x, y]) => Math.hypot(e.x - O - x, e.y - O - y) < 2) || far(e, tiles(P.Fort)) < 4); ramparts(g, javli);
    calm(raise(g, 'town', 0, O + Math.round(P.Fort[0]) - 2, O + Math.round(P.Fort[1]) - 2)).style = 2; mapped(g);
    QUARTERS.slice(0, 5).forEach((q, k) => { const at = k < 4 ? { x: CAMP.x + q.x, y: CAMP.y + q.y } : ESCORT; for (const [type, n] of Object.entries(q.men)) for (const u of station(put(g, type, 1, at.x, at.y + (type === 'spearman' ? 2 : 0), type === 'elephant' || type === 'cannon' ? n : many(g, n), 6))) { u.quarter = k; g.task.quarters[k].n++; } });
    const f = put(g, 'fazlkhan', 1, CAMP.x - 2, CAMP.y + 1)[0]; f.quarter = 0; station([f]);
    for (const [x, y] of WATCH) for (const u of station(put(g, 'spearman', 1, CAMP.x + x, CAMP.y + y, 2, 2))) u.watch = 1;
    put(g, 'shivaji', 0, HALF.x, HALF.y); put(g, 'pattabaz', 0, HALF.x, HALF.y + 1, 4, 4); put(g, 'mavala', 0, HALF.x, HALF.y + 2, 6, 4); // the ten men of his guard: Jiva Mahala, one of them, is said to have fought with the gauntlet sword that day
    for (let k = 0; k < 5; k++) { const w = WOODS[k % WOODS.length]; for (const u of put(g, 'mavala', 0, w.x, w.y, 9, 5)) u.band = k; }
    put(g, 'kanhoji', 0, WOODS[0].x, WOODS[0].y); put(g, 'moropant', 0, WOODS[1 % WOODS.length].x, WOODS[1 % WOODS.length].y);
    hillstone(g); homes(g, [['cistern', 27, 57], ['storehouse', 7, 51], ['house', 9, 51], ['house', 11, 51], ['house', 29, 61]]); // on the strip behind the hall, in the corner by the wall and one before the gate, so that the yards on both sides of the hall are free to build on
  },

  judge(g) {
    tough(g, 1.1);
    const T = g.task, S = hero(g, 'shivaji', 'Shivaji Maharaj'), foes = soldiers(g, 1), us = soldiers(g, 0), dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 60;
    among(g, S, 'Shivaji Maharaj');
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'They are cooking. Place your bands round them, but do not let the guards see you. Then fire the gun.'); }
    if (!T.shown && !T.gun && g.time > 6) { T.shown = g.time; g.events.push({ type: 'tour', places: [0, 4, 3, 1, 2].map((k) => { const b = us.filter((u) => u.band === k); return { x: b.reduce((a, u) => a + u.x, 0) / b.length, y: b.reduce((a, u) => a + u.y, 0) / b.length }; }).filter((q) => q.x > 0) }); } // the trees hide the five bands: the view goes to each of them once

    // before the sign: they rest, your men lie still
    if (!T.gun) {
      for (const u of us) if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; }
      for (const u of foes) if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; }
      const near = us.filter((u) => foes.some((v) => far(u, v) < (v.watch ? 4 : 3.2)));
      T.seen = Math.max(0, T.seen + (near.length ? dt : -dt)); if (near.length && !T.warned) { T.warned = 1; say(g, 'Too close! A guard is looking this way. Back into the trees!', true); ping(g, near[0]); }
      const hurt = g.active.some((u) => u.kind === 'unit' && u.lastHit);
      if (T.seen > 4 || hurt || g.time > SECRET) {
        T.gun = g.time; T.woke = g.time + (hurt || T.seen > 4 ? 6 : 1); T.plain = 1;
        say(g, g.time > SECRET && !hurt ? 'A man has run down with the news: the meeting is over, and the Maharaj is safe! The camp is taking up arms.' : 'They have seen our men! Drums beat in the camp. There will be no surprise now.', true);
      }
    }

    // the surprise
    const asleep = T.gun && g.time < T.woke;
    if (asleep) for (const u of foes) if (u.quarter < 4 && (u.type === 'elephant' || g.time < T.gun + 5 + ((u.id * 37) % 100) / 100 * (T.woke - T.gun - 5))) { u.path = null; u.order = { t: 'wait', left: 1.6 }; } // one after the other finds his weapon; the elephants stand chained until the end, for one blow of theirs hits everybody close by
    if (T.run) { T.run = 0; for (let k = 0; k < 5; k++) { const men = soldiers(g, 0).filter((u) => u.band === k); if (!men.length) continue; const m = { x: men.reduce((a, u) => a + u.x, 0) / men.length, y: men.reduce((a, u) => a + u.y, 0) / men.length }, q = QUARTERS.slice(0, 4).map((d) => ({ x: CAMP.x + d.x, y: CAMP.y + d.y })).sort((a, b) => far(a, m) - far(b, m))[0]; if (far(q, m) < 30) for (const u of men) if (!u.order) g.cmdMove([u], q.x, q.y, true); } }
    if (T.gun && !T.reserve && g.time > T.gun + RESERVE) {
      T.reserve = g.time; for (const [type, n] of Object.entries(QUARTERS[5].men)) for (const u of put(g, type, 1, AWAY.x, AWAY.y, Math.round(n * COMING[g.difficulty]), 4)) { u.quarter = 5; T.quarters[5].n++; } ping(g, AWAY); say(g, 'More enemies come down the road from Wai! They want the Maharaj. Take him back to the fort and protect him.', true);
      put(g, 'mavala', 0, GATE.x, GATE.y, 6, 3); put(g, 'archer', 0, GATE.x - 2, GATE.y - 1, 4, 3); // some of the garrison comes out to the gate: ours, like the reserve
    }
    if (T.reserve) { // the reserve comes in three parts, with a rest between them
      const k = 5 + (T.part || 0), q = T.quarters[k]; if (k + 1 < QUARTERS.length && (q.broken ? g.time > q.broken + REST : g.time > T.reserve + LATER)) {
        T.part = (T.part || 0) + 1; T.reserve = g.time; for (const [type, n] of Object.entries(QUARTERS[k + 1].men)) for (const u of put(g, type, 1, AWAY.x, AWAY.y, Math.round(n * COMING[g.difficulty]), 4)) { u.quarter = k + 1; T.quarters[k + 1].n++; } ping(g, AWAY); say(g, QUARTERS[k + 1].say, true);
      }
    }
    if (T.gun) for (const u of us) if (u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.01 * dt); // whoever is left alone for a while gets his breath back
    if (T.gun && !asleep && !T.up) { T.up = 1; if (T.quarters.some((q) => !q.broken)) say(g, 'The surprise is over. The rest of them stand ready under Fazl Khan.', true); }
    T.quarters.forEach((q, k) => {
      if (q.broken || !T.gun || !q.n || (k >= 5 && g.time < T.reserve + 3)) return;
      const men = foes.filter((u) => u.quarter === k && u.type !== 'fazlkhan'), def = QUARTERS[k], at = k < 4 ? { x: CAMP.x + def.x, y: CAMP.y + def.y } : men[0] || CAMP, ring = us.filter((u) => far(u, at) < 7.5);
      if (sides(at, ring)) q.ring = g.time;
      const need = k > 3 ? (q.ring && g.time - q.ring < 12 ? 0.4 : 0.25) : asleep ? (q.ring && g.time - q.ring < 12 ? 0.55 : 0.4) : (q.ring && g.time - q.ring < 12 ? 0.28 : 0.18);
      if (men.length > q.n * need) return;
      q.broken = g.time; T.spared += men.length; for (const u of men) { u.fled = true; u.off = 1; u.order = null; }
      say(g, k === 3 ? 'The drivers make their elephants kneel. They belong to the Maharaj now, and rest until the battle is over.' : `${def.name[0].toUpperCase()}${def.name.slice(1)} ${/soldiers|lines|guns|them$/.test(def.name) ? 'are' : 'is'} beaten${q.ring ? ' from two sides' : ''}. ${men.length > 1 ? 'They throw down their weapons. Let them go.' : ''}`);
      ping(g, at);
    });
    if (T.gun && g.time > T.gun + RESERVE - 13 && !T.rode) { // the horse was told to wait for the outcome of the meeting, and came late
      T.rode = 1; const [x, y] = [tiles(P.Ambenali).x, tiles(P.Ambenali).y]; put(g, 'netaji', 0, x, y); put(g, 'marathahorse', 0, x, y + 1, 9, 3); ping(g, { x, y });
      say(g, 'Netaji Palkar’s riders have come up the western pass. They are here to help you.');
    }
    if (S && T.reserve && !T.won && (!S.order || S.order.auto) && far(S, GATE) > 6 && foes.some((u) => u.quarter > 4 && !u.off) && us.filter((u) => u !== S && far(u, S) < 10).length < 6) { // hardly anybody is with him: he does not wait for the enemy there
      g.cmdMove([S], GATE.x, GATE.y, false); if (!T.gate) { T.gate = 1; say(g, 'Too few men are with the Maharaj. He goes back to the gate of the fort, where some of the garrison are waiting.'); }
    }
    if (T.gun) { const loose = foes.filter((u) => !u.off && (T.up || u.quarter > 3)); hunt(g, loose, S, 10); }
    for (const u of mine(g, 1)) if (u.off || (u.type === 'fazlkhan' && u.fled)) { if (u.type === 'elephant') { u.order = { t: 'wait', left: 2 }; continue; } if (far(u, AWAY) < 5) leave(g, u); else go(g, [u], AWAY); }
    mend(g); if (S) wounded(g);

    if (!S) { T.end = 'fallen'; g.over = 'defeat'; }
    else if (us.length < 5) { T.end = 'spent'; g.over = 'defeat'; }
    else if (T.quarters.every((q) => q.broken)) {
      if (!T.won) { T.won = g.time; for (const u of foes) if (!u.off) { u.fled = true; u.off = 1; T.spared++; } say(g, 'The army of Bijapur is no more. The road to Wai is full of men without weapons. Nobody is to touch them.'); }
      else if (g.time > T.won + 7) { T.end = 'broken'; g.over = 'victory'; }
    }
  },
  acts(g) { return g.task.gun ? [] : [{ key: 'gun', label: 'Fire the signal gun' }]; },
  act(g, key) {
    const T = g.task; if (key !== 'gun' || T.gun) return;
    T.gun = g.time; T.woke = g.time + (SLEEP[g.difficulty] || 60); ping(g, tiles(P.Fort));
    for (const u of soldiers(g, 0)) if (u.order && u.order.t === 'wait') u.order = null;
    // the gun was the sign for all: every band that lies in the forest runs to the part of the camp nearest to it, all at once
    T.run = 1;
    say(g, `The gun! The bands run down to the camp, where nobody finds his weapon. You have ${T.woke - g.time | 0} seconds before they are ready.`);
  },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'shivaji')[0], out = [];
    if (!T.gun) { out.push('Place your five bands round the camp, then fire the gun', { text: `The news will come down by itself in ${clock(SECRET - g.time)}`, bar: g.time / SECRET, bad: true }); if (T.seen > 0.5) out.push({ text: 'A guard is looking this way', bar: Math.min(1, T.seen / 4), bad: true }); }
    else {
      out.push(`Beat the four parts of the camp: ${T.quarters.slice(0, 4).filter((q) => q.broken).length} of 4`);
      if (!T.quarters[4].broken) out.push('Afzal Khan’s escort climbs towards the Maharaj'); if (T.reserve ? !T.quarters[7].broken : true) out.push(T.reserve ? `Drive off the reserve from Wai: ${T.quarters.slice(5).filter((q) => q.broken).length} of 3 parts` : { text: `The reserve from Wai is on the road: ${clock(T.gun + RESERVE - g.time)}`, bar: (g.time - T.gun) / RESERVE, bad: true });
      if (g.time < T.woke) out.push({ text: `Surprise: ${clock(T.woke - g.time)}`, bar: (T.woke - g.time) / (SLEEP[g.difficulty] || 60) }); else if (T.quarters.slice(0, 4).some((q) => !q.broken)) out.push('Attack each part of the camp from two sides: it gives up sooner');
      if (T.spared) out.push(`Gave up and were let go: ${T.spared}`);
    }
    out.push({ text: `Keep Shivaji Maharaj safe${health(S)}`, bar: S ? S.hp / S.maxHp : 0 });
    return out;
  },
  rings: (g) => (g.task.reserve && !g.task.won ? [{ x: GATE.x, y: GATE.y, r: 5, name: 'The gate of the fort' }] : g.task.gun ? [] : [{ x: CAMP.x, y: CAMP.y, r: 13, bad: true, name: 'Camp of Afzal Khan' }, ...(g.task.shown && g.time < g.task.shown + 13 ? [0, 1, 2, 3, 4].flatMap((k) => { const b = soldiers(g, 0).filter((u) => u.band === k); return b.length ? [{ x: b.reduce((q, u) => q + u.x, 0) / b.length, y: b.reduce((q, u) => q + u.y, 0) / b.length, r: 3.2, name: 'Our men' }] : []; }) : [])]),
  risks: (g) => [alive('Shivaji Maharaj', mine(g, 0, 'shivaji')[0]), atLeast(soldiers(g, 0).length, 5, true)],

  truth: '<b>What happened on 10 November 1659:</b> Shivaji Maharaj and Afzal Khan met below Pratapgad, and Afzal Khan was killed. There are two versions of how. The Maratha accounts say that he embraced Shivaji Maharaj and stabbed him, and that the Maharaj, who wore mail under his coat, struck back. The Mughal historian Khafi Khan says that the Maharaj came with false humility and struck first. Neither account is neutral. Then came the signal, and men hidden in the forest fell upon the army of Bijapur near the village of Par. An English letter of the time speaks of about 3,000 dead. Later books give higher numbers for both sides. Elephants, horses, guns and treasure were taken. Fazl Khan, the son of Afzal Khan, escaped. Those who gave up are reported to have been fed, given money and sent home. Marathas fought on both sides that day. Afzal Khan is buried near the fort, and his tomb still stands there. The ground itself had been won in a darker way: Shivaji Maharaj had taken this valley, Javli, in 1656 from its lord Chandrarao More, who was killed. The historian Jadunath Sarkar writes that it was done by treachery.',
  ending(g) {
    const T = g.task, { won, lost } = { won: g.stats[1].lost, lost: g.stats[0].lost };
    if (g.over === 'victory') return ['The valley is won', `${T.spared} men were let go. ${won} of theirs and ${lost} of the Maharaj’s men were dead. The elephants walked up to the fort.`];
    return T.end === 'spent' ? ['The forest is empty', 'Too few men were left. The Maharaj climbed back to the fort, and Bijapur kept the valley.'] : ['Shivaji Maharaj is wounded and carried away', 'His men carried him up to the fort. Without him the bands melted away into the hills.'];
  },
};
