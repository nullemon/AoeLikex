// Shivaji, The Storm: Umberkhind, early 1661. A long column in a waterless gorge. Facts and sources: docs/campaigns.md, section 6; the ground: docs/places/umberkhind.md.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, leave, alive, atLeast, until } from './kit.js';
import { many, far, know, ping, go, near, calm } from './pratap_land.js';
import { begin, tiles, tough } from './shivaji_land.js';
import gorge from '../lands/umberkhind.js';

// The way of the column, measured from its beginning at the edge of the plateau: along(s) is the place after s tiles, d tiles to the left of it.
const WAY = gorge.road('column'), LEN = [0]; for (let k = 1; k < WAY.length; k++) LEN.push(LEN[k - 1] + Math.hypot(WAY[k][0] - WAY[k - 1][0], WAY[k][1] - WAY[k - 1][1]));
const along = (s, d = 0) => { let k = 1; while (k < WAY.length - 1 && LEN[k] < s) k++; const [a, b] = WAY[k - 1], [x, y] = WAY[k], l = LEN[k] - LEN[k - 1] || 1, t = (s - LEN[k - 1]) / l, ux = (x - a) / l, uy = (y - b) / l; return { x: O + a + (x - a) * t + uy * d, y: O + b + (y - b) * t - ux * d }; };
const reach = (mark) => { let best = 0, bd = 1e9; for (let s = 0; s < LEN[LEN.length - 1]; s++) { const p = along(s), d = Math.hypot(p.x - O - mark[0], p.y - O - mark[1]); if (d < bd) { bd = d; best = s; } } return best; };
const M = gorge.marks, FOOT = reach(M.Foot), MOUTH = reach(M.Mouth), BAR = MOUTH - 7, TAIL = along(FOOT + 2), BLOCK = along(BAR), SPRING = tiles(M.Spring), OUT = along(MOUTH + 14);
const WAITS = 90; // seconds that Rai Bagan waits for an answer
const GAP = 8, PACE = 0.72, HELD = 5, PUSHES = 8, EVENING = 780; // tiles between the parts of the column; how fast its head walks; so many men hold a place; so many times they try to break out before they ask for peace; seconds until evening
// The parts of the column, from its head. Kartalab Khan and Rai Bagan ride with the last.
const PARTS = [{ mughalhorse: 7, swordsman: 6 }, { spearman: 9, matchlockman: 5 }, { spearman: 8 }, { swordsman: 9, matchlockman: 5 }, { guardsman: 6, mughalhorse: 6 }];
const WEARY = 0.6; // a day’s march down through the forest without water
const HARD = { easy: 1.2, standard: 1, hard: 0.72 }, THROUGH = 10; // how quickly they lose heart; so many out of the gorge, and the road to the coast is open
const barrier = () => { const seen = new Set(); for (let d = -13; d <= 13; d += 0.2) { const p = along(BAR, d); seen.add(`${Math.floor(p.x)},${Math.floor(p.y)}`); } return [...seen].map((k) => k.split(',').map(Number)); };
const inside = (T) => PARTS.filter((_, k) => T.s - k * GAP > FOOT + 1).length;
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };

// The peace holds: whoever came down the gorge with Kartalab Khan walks home, up the way he came, and fights in no camp afterwards. Out of sight he is gone (rout in goon.js).
function homeward(g) {
  if (g.task.end !== 'terms') return; const up = along(1);
  for (const u of g.active) if (u.kind === 'unit' && u.owner === 1 && u.part !== undefined && !u.dead) { u.fled = true; u.order = null; u.path = null; delete u.post; g.cmdMove([u], up.x, up.y, false); }
}

export const umberkhind = {
  places: { BLOCK, SPRING, TAIL, inside, stand: (k) => [along(BAR + 2), SPRING, TAIL, along(BAR + 9)][k] }, // for the practice players
  names: ['Marathas', 'Mughals'], flags: ['maratha', 'mughal'], nobuild: true, notrain: true, weather: 'fair',
  village: {
    before: homeward, words: { terms: 'Peace is made, and Kartalab Khan’s army walks home. But other troops of the emperor hold camps in this country, and they know of no peace.' },
    guard: 0.6, most: 90, foe: 'Kartalab Khan', raises: { town: ['villager'], barracks: ['mavala', 'pattabaz'], range: ['archer'] },
  },
  land: gorge.with({ woods: 'hills', starts: [M.Mouth, M.Foot], soil: [1.05, 0.9, 0.78], keep: () => true }),
  story: 'Shaista Khan had sent an army down to the coast, and it took the small path through the forest so that nobody should see it. But it had been seen. <b>Kartalab Khan</b> led it. With him rode <b>Rai Bagan</b>, the Royal Tigress, a widow who commanded her family’s troops and who had warned him about these woods. They were many times more than the Marathas. But the gorge was a narrow valley between steep walls, the stream was dry, and there was only one pool. <b>Shivaji Maharaj</b> was waiting for them. He did not need to kill this army. He only had to make it understand where it was.',
  hint: 'Gather, build and train soldiers first. Wait until the whole army is in the gorge. Then hold three places: the barrier, the pool and the way back.',
  truth: '<b>What happened at Umberkhind:</b> Kartalab Khan was caught on the forest path between the hills and the coast. On the advice of Rai Bagan, it is told, he asked for peace, and Shivaji Maharaj let the army go and kept its goods. Most accounts name the 2nd or the 3rd of February 1661, some the middle of January, and one old chronicle sets a fight with Rai Bagan here ten years later. The story rests above all on a poem written at Shivaji Maharaj’s own court. The numbers differ widely: about 20,000 against a thousand or fewer is what the winning side and later writers say. The first edition of Jadunath Sarkar’s great book does not mention the battle; a later one does. How many died, nobody knows. Rai Bagan was Savitribai of Mahur, and her title means royal tigress; the emperor is said to have given it to her. That she and Kartalab Khan spoke of a lion’s forest is in the poem. The barrier, the one pool and the drums are ours.',

  setup(g) {
    begin(g, { s: FOOT + 1, sign: 0, heart: 100, held: [0, 0, 0], out: 0, said: 0, truce: 0, n: 0, dead: 0, carts: 0, push: 0, thirst: 0 }); g.players[0].age = 3; know(g, (x, y) => gorge.open(x, y) / 2);
    clear(g, (e) => { for (let s = 0; s < BAR + 4; s += 1.5) if (far(e, along(s)) < 2.6) return true; return far(e, SPRING) < 3 || far(e, BLOCK) < 6 || far(e, tiles([66, 39.5])) < 3.6; }); // the last: a fourth party stands there, and between chance trees it was sometimes shut in, a step from the enemy
    for (const [x, y] of barrier()) if (g.canPlace(0, 'wall', x, y, true)) { const w = g.addBuilding('wall', 0, x, y, true); w.style = 7; w.maxHp = w.hp = 260; w.log = 1; }
    PARTS.forEach((men, k) => {
      const at = along(Math.max(1, g.task.s - k * GAP)); for (const [type, n] of Object.entries(men)) for (const u of put(g, type, 1, at.x, at.y, many(g, n), 3)) { u.part = k; u.hp = Math.round(u.maxHp * WEARY); }
      if (k === 2) for (let q = 0; q < 4; q++) { const p = along(g.task.s - k * GAP - 3 + q * 2, q % 2 ? 1 : -1); for (const type of ['supplycart', 'carter']) for (const u of put(g, type, 1, p.x, p.y)) { u.fled = true; u.part = k; u.lag = 3 - q * 2; } }
      if (k === 4) { put(g, 'kartalabkhan', 1, at.x, at.y)[0].part = k; const [r] = put(g, 'raibagan', 1, at.x + 1, at.y); r.part = k; r.fled = true; }
    });
    const band = (k, p, type, n) => { for (const u of put(g, type, 0, p.x, p.y, n, 4)) u.band = k; };
    put(g, 'shivaji', 0, along(BAR + 3).x, along(BAR + 3).y); { const p = along(BAR + 4, 2); band(1, p, 'pattabaz', 4); band(1, { x: p.x, y: p.y + 1 }, 'mavala', 8); } band(1, along(BAR + 5, -3), 'archer', 7);
    band(2, along(BAR - 13, 9), 'mavala', 10); band(3, along(BAR - 16, -9), 'mavala', 10); band(4, tiles([66, 38]), 'mavala', 12); band(4, tiles([66, 41]), 'archer', 5); band(3, along(BAR - 11, -9), 'archer', 7);
    g.task.n = soldiers(g, 0).length; g.task.m = soldiers(g, 1).length;
  },

  judge(g) {
    tough(g, 1.15);
    const T = g.task, S = hero(g, 'shivaji', 'Shivaji Maharaj'), us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 70; mend(g);
    const lady = mine(g, 1, 'raibagan')[0], train = mine(g, 1).filter((u) => u.type === 'supplycart' || u.type === 'carter');
    if (us.some((u) => u.order && u.order.t !== 'wait' && u.order.t !== 'enter' && !u.order.auto && !u.order.own)) T.told = 1; // the player has given an order (waiting in ambush is none)
    if (!S) { T.end = 'fallen'; g.over = 'defeat'; return; }
    if (T.said < 1 && g.time > 3) { T.said = 1; say(g, 'There they come. Hide at the edge of the forest and let them pass. When all are in the gorge, beat the drums.'); }

    if (!T.sign) {
      T.s += PACE * dt; for (const u of us) still(u);
      for (const u of [...foes, ...train, ...(lady ? [lady] : [])]) { const p = along(Math.max(1, T.s - u.part * GAP - (u.lag || 0)), (u.id % 3) - 1); u.scanT = 3; if (far(u, p) > 1.8 && (!u.order || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 1.5)) g.cmdMove([u], p.x, p.y, false); }
      const close = us.filter((u) => foes.some((v) => far(u, v) < 2.3)).length; if (close > 1) T.near = (T.near || 0) + dt; // they are almost standing on you
      if (T.near > 2 || T.s > BAR - 4 || us.some((u) => u.lastHit) || foes.some((u) => u.lastHit)) umberkhind.start(g, T.s > BAR - 4 ? 'The head of their army stands before the barrier. Now they know. Drums!' : 'They have seen your men between the trees. Drums, now!');
      return;
    }

    if (T.truce) { // everybody waits for one word
      for (const u of [...us, ...foes]) { u.scanT = 3; u.cooldown = Math.max(u.cooldown, 1); still(u); if (u.order.t === 'attack') u.order = null; }
      if (lady && far(lady, S) > 3) go(g, [lady], S);
      const S0 = mine(g, 0, 'shivaji')[0]; for (const [k, at] of [[1, 30], [2, 65]]) if (g.time > T.truce + at && (T.asked || 0) < k) { T.asked = k; say(g, k > 1 ? 'Rai Bagan turns her horse. A word now, or there is no peace! Press “Let them go home”.' : 'Rai Bagan still waits for an answer. Press “Let them go home”, and the battle is won.', true, lady || S0); }
      if (g.time > T.truce + WAITS) { T.truce = 0; T.asked = 0; T.heart = 35; T.refused = (T.refused || 0) + 1; say(g, 'There was no answer. Rai Bagan rides back. Now they have no hope left, and they will fight harder.', true); if (g.time > EVENING) { T.end = 'evening'; g.over = 'defeat'; } }
      return;
    }

    // the three places: whoever has them holds the gorge
    const mines = [BLOCK, SPRING, TAIL].map((p, k) => { const own = near(g, 0, p, k ? 6 : 8).length, other = near(g, 1, p, k ? 4 : 0.1).length; return own >= HELD && own > other ? 1 : 0; });
    mines.forEach((v, k) => { if (v !== T.held[k]) { T.held[k] = v; ping(g, [BLOCK, SPRING, TAIL][k]); say(g, v ? ['The barrier is held.', 'The pool is ours. They will have to fight for every sip.', 'The way back is shut. Now they are in the trap.'][k] : ['Too few men at the barrier!', 'They are at the pool, and drinking!', 'The way back is open again!'][k], !v); } });
    const parts = [0, 1, 2, 3, 4].filter((k) => foes.some((u) => u.part === k && g.time - (u.lastHit || -99) < 5)).length, sum = mines[0] + mines[1] + mines[2];
    T.thirst = mines[1] ? Math.min(60, T.thirst + dt) : Math.max(0, T.thirst - dt * 2);
    let drain = [0, 0.16, 0.42, 0.72][sum] + (parts > 2 ? 0.14 : 0) + (T.thirst > 40 ? 0.2 : 0); drain *= Math.max(0.08, (T.inn - 1) * 0.25); if (!sum) drain = -0.35; // whoever is still up on the path knows that help is near
    const fallen = T.m - T.out - foes.length; drain = drain * dt + Math.max(0, fallen - T.dead) * 0.3; T.dead = Math.max(T.dead, fallen);
    for (const c of train) if (c.type === 'supplycart' && !c.taken && us.some((u) => far(u, c) < 2.2) && !foes.some((u) => far(u, c) < 4)) { c.taken = 1; T.carts++; drain += 3; ping(g, c); if (T.carts < 2) say(g, 'A cart is ours. The drivers run into the forest, and nobody runs after them.'); for (const d of train) if (d.type === 'carter' && far(d, c) < 5 && !d.off) { d.off = 1; break; } }
    for (const d of train) { if (d.off) { const p = along(FOOT - 6); if (far(d, p) < 3) leave(g, d); else go(g, [d], p); } else still(d); }
    T.heart = Math.max(0, Math.min(100, T.heart - drain * (drain > 0 ? HARD[g.difficulty] || 1 : 1)));
    const fresh = foes.filter((u) => !u.lastHit).length; if (((T.turn || 0) < PUSHES || (fresh > Math.max(3, foes.length * 0.15) && T.turn < PUSHES + 4)) && !T.refused || !T.told) T.heart = Math.max(T.heart, 8); // they do not ask for peace before the whole army has tried to break out, and never somebody who has given no order
    for (const u of us) if (u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.012 * dt); // whoever is left alone for a while gets his breath back
    if (T.told && !foes.some((u) => u !== lady && u.type !== 'raibagan')) { T.turn = Math.max(T.turn || 0, PUSHES); T.heart = 0; } // nobody of them is left in the gorge
    if (T.heart < 50 && !T.word) { T.word = 1; if (lady) ping(g, lady); say(g, 'Rai Bagan says to Kartalab Khan: “You have led us into a lion’s forest. I told you so.”'); }
    if (T.heart <= 0) { T.truce = g.time; for (const u of [...us, ...foes]) { u.order = null; u.path = null; } if (lady) ping(g, lady); say(g, 'The drums over there fall silent. Rai Bagan comes riding alone, with a white cloth. She asks for peace. Press “Let them go home”, and the battle is won.', true, lady); return; }

    // what they do: the head breaks forward, parties go for the pool, the rear turns back
    if (g.time > T.push) {
      T.push = g.time + 42; T.turn = (T.turn || 0) + 1; const all = T.turn >= PUSHES, free = foes.filter((u) => u.part === 1 || u.part === 3 || (T.turn > 2 && u.part === 2)).sort((a, b) => (a.lastHit ? 1 : 0) - (b.lastHit ? 1 : 0)), n = Math.round((6 + T.turn * 1.2) * (0.35 + T.heart / 150));
      for (const u of foes) if (u.aim !== 0) u.aim = undefined; free.slice(0, n).forEach((u) => { u.aim = mines[1] || T.turn % 2 ? 1 : 0; }); if (T.turn % 2 === 0) for (const u of foes) if (u.part === 4 && u.type !== 'kartalabkhan') u.aim = 2;
      if (all) for (const u of foes) if (!u.lastHit && u.type !== 'kartalabkhan') u.aim = u.part === 4 ? 2 : 1 + u.id % 2; // whoever has not fought yet
      if (T.turn === 3 || T.turn === 5 || T.turn === 7) { const p = along(BAR + 6); for (const u of put(g, 'mavala', 0, p.x, p.y, 9, 4)) u.band = T.turn === 3 ? 1 : 4; say(g, 'More men of these hills have heard the drums and come to help.'); }
      if (T.turn === PUSHES) say(g, 'Kartalab Khan gathers everybody he has left. They come at the pool and at the way back together!', true); else if (T.turn > 1) say(g, T.turn % 2 ? 'They gather for the pool.' : 'The rear guard turns round. They want to go back up!', true);
    }
    const last = T.turn >= PUSHES - 1;
    for (const u of foes) {
      if (last && !u.lastHit && (T.turn >= PUSHES || u.id % 2)) { // Kartalab Khan and his guard too: nobody goes home who has not fought
        if (!u.from || Math.hypot(u.x - u.from.x, u.y - u.from.y) > 0.6) u.from = { x: u.x, y: u.y, t: g.time };
        const stuck = g.time - u.from.t > 7; if (stuck) { if (u.order && u.order.t === 'attack') (u.shun ||= []).push(u.order.id); u.from.t = g.time; u.order = null; } // he stands before somebody whom he cannot reach: he goes for another
        if (u.order && u.order.t === 'attack') continue;
        const free = us.filter((v) => !v.housed && !(u.shun || []).includes(v.id)), prey = free.filter((v) => far(u, v) < (stuck ? 30 : 6) && (stuck || g.map.lineClear(u.x, u.y, v.x, v.y))).sort((a, b) => far(u, a) - far(u, b))[0], place = [TAIL, SPRING, BLOCK].filter((p) => near(g, 0, p, 9).length).sort((p, q) => far(u, p) - far(u, q))[0] || BLOCK;
        if (prey) g.cmdAttack([u], prey); else if (!u.order || Math.hypot((u.order.x ?? 0) - place.x, (u.order.y ?? 0) - place.y) > 4) g.cmdMove([u], place.x + (u.id % 3) - 1, place.y + (u.id % 2), true);
        continue;
      }
      if (u.order && u.order.t === 'attack') continue; const aim = u.part === 0 || u.aim === 0 ? along(BAR - 1.5, (u.id % 7) - 3) : u.aim === 1 ? SPRING : u.aim === 2 ? TAIL : null;
      if (!aim) { if (u.order && u.order.t === 'move') continue; const foe = us.find((v) => far(u, v) < 6); if (foe) g.cmdAttack([u], foe); else if (!u.order) still(u); continue; }
      const foe = us.find((v) => far(u, v) < 5); if (foe && !(u.part === 0 && foe.y === undefined)) g.cmdAttack([u], foe); else if (far(u, aim) > 2.5) { if (!u.order || Math.hypot((u.order.x ?? 0) - aim.x, (u.order.y ?? 0) - aim.y) > 3) g.cmdMove([u], aim.x, aim.y, true); }
      else if (u.part === 0 || u.aim === 0) { const log = g.ents.filter((e) => e.log && !e.dead).sort((a, b) => far(u, a) - far(u, b))[0], hole = !log || g.ents.filter((e) => e.log && !e.dead).length < T.logs - 2; if (hole) g.cmdMove([u], OUT.x, OUT.y, true); else g.cmdAttack([u], log); }
    }
    for (const u of foes) if (far(u, OUT) < 5) { leave(g, u); T.out++; if (!T.leak) { T.leak = 1; say(g, 'Some are through the barrier and on the road to the coast. Close the gap!', true); } }
    for (const u of us) if (u.order?.auto && u.post === undefined && far(u, [BLOCK, SPRING, TAIL].sort((a, b) => far(u, a) - far(u, b))[0]) > 11) g.cmdStop([u]);
    if (T.out >= THROUGH) { T.end = 'through'; g.over = 'defeat'; } else if (us.length < T.n / 4) { T.end = 'spent'; g.over = 'defeat'; } else if (g.time > EVENING) { T.end = 'evening'; g.over = 'defeat'; }
  },

  start(g, words) {
    const T = g.task; if (T.sign) return; T.sign = g.time; T.logs = g.ents.filter((e) => e.log && !e.dead).length; T.push = g.time + 8;
    const inn = inside(T); T.inn = inn; T.heart = 100 - (inn - 1) * 6;
    for (const u of mine(g, 1)) { u.order = null; u.path = null; } g.events.push({ type: 'collapse', x: BLOCK.x, y: BLOCK.y, owner: 0, size: 1 }); say(g, `${words} ${inn > 4 ? 'Their whole army is in the gorge.' : 'But part of their army is still up on the path.'}`);
  },
  rings(g) { const T = g.task; return [BLOCK, SPRING, TAIL].map((p, k) => ({ x: p.x, y: p.y, r: 4, name: ['Barrier', 'Pool', 'Way back'][k], bad: !!T.sign && !T.held[k] })); },
  acts(g) { const T = g.task; return !T.sign && g.time > 2 ? [{ key: 'sign', label: 'Beat the drums' }] : T.truce ? [{ key: 'terms', label: 'Let them go home' }] : []; },
  act(g, key) {
    const T = g.task; if (key === 'sign' && !T.sign) umberkhind.start(g, 'Drums and horns from every side, and nobody down there can tell how many men are up here.');
    if (key === 'terms' && T.truce) { T.end = 'terms'; g.over = 'victory'; }
  },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'shivaji')[0], out = [];
    if (!T.sign) { const inn = inside(T); out.push({ text: `Let their army walk into the gorge: ${inn} of 5 parts are in`, bar: inn / 5 }, 'Place your bands at the edge of the forest, near the pool and near the way back'); }
    else if (T.truce) out.push(`Rai Bagan asks for peace. She waits ${clock(Math.max(0, T.truce + WAITS - g.time))}`);
    else { out.push({ text: 'Their courage', bar: T.heart / 100 }, `${HELD} men hold a place, 15 or more where they attack: barrier ${T.held[0] ? 'held' : 'open'}, pool ${T.held[1] ? 'held' : 'open'}, way back ${T.held[2] ? 'shut' : 'open'}`); if (T.out) out.push(`Out of the gorge: ${T.out} of ${THROUGH}`); }
    out.push(`Your men: ${soldiers(g, 0).length}. You need at least ${Math.ceil(T.n / 4)}`, { text: `Shivaji Maharaj${health(S)}`, bar: S ? S.hp / S.maxHp : 0 }); return out;
  },
  risks: (g) => { const T = g.task; return [T.out > 0 && { text: `Out of the gorge ${T.out} of ${THROUGH}`, bad: T.out > THROUGH * 0.5 }, alive('Shivaji Maharaj', mine(g, 0, 'shivaji')[0]), atLeast(soldiers(g, 0).length, Math.ceil(T.n / 4)), until('Evening', EVENING - g.time, true)]; },

  ending(g) {
    const T = g.task, n = soldiers(g, 1).length;
    if (g.over === 'victory') return ['Peace with the Royal Tigress', `They left their carts and their money. ${n} of the emperor’s soldiers were given water, and then walked home alive.`];
    return { through: ['On the road to the coast', 'The barrier was broken, and they reached the open land. There they were a great army again.'], spent: ['Too few drums', 'They had noticed how few men were up there.'], evening: ['Evening', 'In the dark they carried their wounded round the barrier, one after another. By morning they were out.'] }[T.end] || ['Shivaji Maharaj is wounded and carried away', 'His men carried him up into the forest. The drums fell silent, one after another.'];
  },
};
