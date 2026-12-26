// The campaign of Emperor Rajendra Chola: A Jar of Water, the march to the Ganges, about 1022. Story: docs/writing/rajendra.json (it is spoken: whoever changes it must have it recorded again).
// Facts and sources: docs/campaigns.md, "Rajendra Chola"; the ground: docs/places/ganges.md. The land is a map of eastern India: one tile is about eight kilometres.
// A column with three carts, one of them with the jar, goes from the Godavari to the Ganges and back. The carts follow the general by themselves and are slow; whoever finds one alone takes it.
// The men eat: grain is bought in villages (or taken, and then every village ahead is empty). Two roads: on the short one a king waits with his elephants at the ford, the long one through the hills is empty.
// When the jar is full everybody knows: riders follow from Bengal, and the king with the elephants goes over to the road by which you came. So: out by the long road, home by the short one.
import country from '../lands/ganges.js';
import { put, raise, clear, mend, mine, say, soldiers, hero, hunt, leave, alive, station, guard, health } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, near, calm, cheer } from './pratap_land.js';
import { lead, glades } from './chola_lead.js';

const M = country.marks, P = (n, dx = 0, dy = 0) => spot(M[n][0] + dx, M[n][1] + dy), way = (name) => country.road(name).map(([x, y]) => spot(x, y));
export const CAMP = P('Camp'), FORK = P('Fork'), FORDS = { coast: P('CoastFord'), forest: P('ForestFord') }, BANKS = [P('Bank', 0, 1.5), P('WestBank', 0, 1.5)], MAHIPALA = P('Mahipala'), HOME = P('Camp', 1, -6);
export const ROADS = { coast: way('coast'), forest: way('forest') };
export const VILLAGES = [['the village at the fork', 'Fork', 4, 2], ['a village of Kosala', 'Kosala', -4, 0], ['a village in the hills', 'Hills', -4, 1], ['a village of Dandabhukti', 'Dandabhukti', 4, 1], ['a village of Ladam', 'Ladam', 4, -1]].map(([name, mark, dx, dy]) => ({ name, at: P(mark, dx, dy) }));
export const WOODS = [spot(68, 98), spot(71, 84)]; // where the road runs under the trees
const POSTS = { coast: P('CoastFord', -1, -5), forest: P('ForestFord', -3, -4), guard: P('CoastFord', -1, -5), pala: P('Mahipala', 3, -4) };
const GRAIN = { easy: 320, standard: 225, hard: 200 }, COINS = { easy: 5, standard: 4, hard: 4 }, SACK = 70, FULL = 100, NEAR = 12, FILL = 9, ALONE = 5, HUNGER = { easy: 0.005, standard: 0.009, hard: 0.011 }, THRIFT = { easy: 0.08, standard: 0.09, hard: 0 }; // THRIFT: so much slower the grain goes for each village that was paid: its people show the men what grows beside the road
// GRAIN: seconds a full load lasts. SACK: what a village gives. FILL: seconds at the bank. ALONE: seconds a cart may stand among enemies with nobody beside it
const HOST = { indraratha: { elephant: 5, spearman: 16, archer: 11, horseman: 6 }, mahipala: { horseman: 11, swordsman: 13, archer: 10 } }, WAVES = 4, MORE = { easy: 0, standard: 4, hard: 5 };
const ranks = (g, type, o, at, n, wide = 6) => put(g, type, o, at.x, at.y, n, wide), after = (g, units, c) => { const out = units.filter((u) => far(u, c) > 5 && (!u.order || u.order.t !== 'attack')); if (out.length) g.cmdMove(out, c.x, c.y, true); hunt(g, units.filter((u) => far(u, c) <= 5)); }, go = (g, u, p, slack = 2.5) => { if (far(u, p) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 2)) g.cmdMove([u], p.x, p.y, false); };

export const ganges = {
  places: { CAMP, HOME, FORK, FORDS, BANKS, MAHIPALA, ROADS, VILLAGES, WOODS, NEAR }, // for the practice players
  names: ['Cholas', 'Kings of the road'], flags: ['chola', 'pala'], weather: 'fair', nobuild: true, notrain: true, most: 80,
  land: country.with({ starts: [M.Camp, M.Mahipala], wells: 0, carts: 0, keep: (x, y) => [M.Camp, M.Fork, M.CoastFord, M.ForestFord, M.Mahipala, M.Bank, M.WestBank, M.Kosala, M.Hills, M.Dandabhukti, M.Ladam].some(([a, b]) => Math.hypot(x - a, y - b) < 8) }),
  story: 'Emperor Rajendra Chola wanted water from the Ganges for his new city. That was the order, and it sounded small. But the river lay more than a thousand kilometres to the north, and between the Cholas and the Ganges lay forests, rivers and the lands of many kings. One of the emperor’s generals led the way. The emperor waited by the Godavari. Nobody could conquer everything on the way, and nobody needed to. The column had to stay together, find food without emptying the villages, and bring one jar home.',
  hint: 'March in short legs beside the slow carts, guard the jar, and go round every army that need not be fought.',
  truth: '<b>What happened on the way to the Ganges:</b> the army marched through Odisha and Bengal, and Emperor Rajendra Chola’s inscription names one beaten king after another, among them King Mahipala of Bengal. The copper plates of Thiruvalangadu say that the kings he had beaten carried the jars of river water, but that is a poem of praise, and it may not have been so. In Bengal it was a raid: the Cholas did not stay. For the villages on the road it was a bad year either way. Emperor Rajendra Chola himself went as far as the Godavari and met his general there. He called himself the Chola who took the Ganges, and built a new capital with that name, Gangaikonda Cholapuram. Its great temple still stands.',

  setup(g) {
    begin(g, { grain: 100, coins: COINS[g.difficulty], v: VILLAGES.map(() => 0), full: 0, fill: 0, bought: 0, taken: 0, said: {}, woods: [0, 0, 0], chase: 0, lost: 0, first: 0, men: null, cost: {} }); for (const p of g.players) p.popCap = 300;
    clear(g, (e) => far(e, CAMP) < 9 || far(e, HOME) < 8 || VILLAGES.some((v) => far(e, v.at) < 5) || far(e, MAHIPALA) < 8 || far(e, POSTS.coast) < 7 || far(e, POSTS.forest) < 6 || BANKS.some((b) => far(e, b) < 5));
    glades(g); // no closed spots in the woods: see chola_lead.js
    for (const [x, y] of [[-5, 1], [-2, 4], [3, 3], [5, -1]]) calm(raise(g, 'camp', 0, Math.floor(CAMP.x) + x, Math.floor(CAMP.y) + y));
    for (const [x, y] of [[-4, -4], [1, -6], [5, -3]]) calm(raise(g, 'camp', 1, Math.floor(MAHIPALA.x) + x, Math.floor(MAHIPALA.y) + y));
    for (const v of VILLAGES) for (const [x, y] of [[-2, -3], [2, -2], [-3, 2], [2, 3]]) { const h = raise(g, 'house', 0, Math.floor(v.at.x) + x, Math.floor(v.at.y) + y); if (h) Object.assign(calm(h), { style: 2, seen: true }); }
    know(g, country.open); mapped(g);
    const R = put(g, 'rajendra', 0, CAMP.x, CAMP.y)[0]; if (R) { R.fled = true; R.umbrella = true; }
    put(g, 'araiyan', 0, HOME.x, HOME.y - 3); ranks(g, 'cholaguard', 0, { x: HOME.x - 4, y: HOME.y - 1 }, 22, 8); ranks(g, 'swordsman', 0, { x: HOME.x + 4, y: HOME.y - 1 }, 14, 5); ranks(g, 'archer', 0, { x: HOME.x - 3, y: HOME.y + 3 }, 16, 8); ranks(g, 'horseman', 0, { x: HOME.x + 5, y: HOME.y + 3 }, 8, 4);
    g.task.first = soldiers(g, 0).length;
    ['jarcart', 'graincart', 'graincart'].forEach((type, k) => { const [c] = put(g, type, 0, HOME.x, HOME.y + 1 + k * 1.6); if (c) { c.fled = true; c.cart = k; c.alone = 0; } });
    const host = (who, at, more) => { const all = [...put(g, who, 1, at.x, at.y + 2), ...Object.entries(HOST[who]).flatMap(([type, n], k) => ranks(g, type, 1, { x: at.x, y: at.y - k * 2.2 }, many(g, n), type === 'elephant' ? 4 : 7))]; for (const u of station(all)) u.host = who; return all; };
    host('indraratha', POSTS.coast); host('mahipala', POSTS.pala);
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, A = hero(g, 'araiyan', 'General Araiyan Rajarajan'), done = (end, how) => { T.end = end; g.over = how; }, dt = g.time - (T.at ?? g.time); T.at = g.time; mend(g);
    lead(g, A); // he does not fight alone: see chola_lead.js
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, us = soldiers(g, 0), foes = mine(g, 1), carts = mine(g, 0).filter((u) => u.cart !== undefined).sort((a, b) => a.cart - b.cart), jar = carts.find((c) => c.cart === 0), least = Math.ceil(T.first / 2);
    if (!A) return done('general', 'defeat'); if (!jar) return done('jar', 'defeat'); if (us.length < least) return done('half', 'defeat');
    if (g.time > 4) once('post', 'The last Chola post is behind us. From here nobody knows us.', HOME);
    if (g.time > 30 && !T.full && once('banks', 'The Ganges is the great river in the far north. The jar can be filled at two places on its bank; both are marked on the map.')) for (const b of BANKS) ping(g, b);
    if (g.time > 1) once('carts', 'The carts follow the general by themselves. Do not march faster than they roll.', jar);

    for (const u of us) { // who hurt whom: the defeat sheet names what cost most men
      if (T.grain <= 0) u.by = 'hunger'; else if (g.time - (u.lastHit ?? -99) < 0.5) { const f = near(g, 1, u, 10).sort((a, b) => far(a, u) - far(b, u))[0]; if (f) u.by = f.rider ? 'rider' : f.band ? 'forest' : f.host || 'guard'; }
    }
    { const now = {}; for (const u of us) now[u.id] = u.by || ''; for (const id in T.men || {}) if (!(id in now) && T.men[id]) T.cost[T.men[id]] = (T.cost[T.men[id]] || 0) + 1; T.men = now; }

    for (const R of mine(g, 0, 'rajendra')) go(g, R, CAMP, 2); // the emperor waits in his camp
    // ---- the carts roll behind the general, one behind the other
    carts.forEach((c, k) => { const lead = k ? carts[k - 1] : A; go(g, c, lead, k ? 2.2 : 3); });
    for (const c of carts) {
      const thieves = foes.filter((u) => !u.fled && far(u, c) < 2.6).length, own = near(g, 0, c, 5).length; c.alone = thieves && !own ? c.alone + dt : Math.max(0, c.alone - dt);
      if (c.alone > 0.5 && c === jar && (!T.cried || g.time > T.cried + 20)) { T.cried = g.time; say(g, `${foes.some((u) => u.rider && far(u, c) < 4) ? 'Riders from Bengal' : foes.some((u) => u.band && far(u, c) < 4) ? 'Men of the forest' : 'Enemies'} are at the jar, and nobody guards it. Send soldiers back to it at once!`, true); ping(g, c); }
      if (c.alone >= (c === jar ? ALONE * 3.2 : ALONE)) { if (c === jar) return done('jar', 'defeat'); leave(g, c); T.lost++; T.grain = Math.max(0, T.grain - 35); say(g, 'A grain cart is gone. The men will be hungry sooner.', true); ping(g, c); }
    }

    // ---- bread
    T.grain = Math.max(0, T.grain - (100 / GRAIN[lvl]) * (1 - THRIFT[lvl] * T.bought) * dt); if (T.grain < 45 && once('low', 'Less than half of the grain is left. The nearest village that still has grain is marked on the map.', null, true)) { const v = VILLAGES.filter((w, k) => !T.v[k]).sort((a, b) => far(A, a.at) - far(A, b.at))[0]; if (v) ping(g, v.at); }
    if (T.grain <= 0) { once('hunger', 'There is nothing left to eat. The men are falling out of the column!', A, true); for (const u of us) if (!u.def.hero) { u.hp -= u.maxHp * HUNGER[lvl] * (0.55 + (u.id % 7) * 0.15) * dt; if (u.hp <= 0) g.kill(u); } }
    const v = this.village(g, A); if (v >= 0) once('grain', 'This village has grain. Buy it, and the people will tell you the way.', VILLAGES[v].at);

    // ---- the forest
    WOODS.forEach((w, k) => { const n = T.full ? 2 : k; if ((T.full && k === 0) || T.woods[n] || far(jar, w) > 7) return; T.woods[n] = g.time;
      if (!T.full && k === 0) say(g, 'Thick forest ahead. Keep the carts in the middle.', true); else say(g, 'Arrows from the trees! They want the carts.', true); ping(g, w);
      for (const side of [-1, 1]) for (const u of put(g, 'forestbowman', 1, w.x + side * 7, w.y - 2 + side, many(g, (T.full ? 7 : 6) + MORE[lvl] / 2 + (T.taken ? 3 : 0)), 4)) u.band = n + 1; });
    for (let n = 1; n <= 3; n++) { const band = foes.filter((u) => u.band === n && !u.fled); if (!band.length) continue; if (band.length < 4 || g.time > T.woods[n - 1] + 60) { for (const u of band) leave(g, u); if (T.woods[n - 1] > 0) say(g, 'The bowmen are gone among the trees.'); T.woods[n - 1] = -1; } else after(g, band, jar); }

    // ---- the kings
    if (far(jar, FORK) < 13 || far(A, FORK) < 13) once('fork', 'King Indraratha is waiting with his elephants at the ford on the short road, in the red ring. There is another road, longer and empty.', FORDS.coast, true);
    for (const who of ['indraratha', 'mahipala']) {
      const men = foes.filter((u) => u.host === who && !u.home), K = mine(g, 1, who)[0], key = who + 'off';
      if (K && K.fled && !T.said[key]) { once(key, who === 'indraratha' ? 'King Indraratha is wounded. His elephant carries him from the field, and half of his men go with him.' : 'King Mahipala is wounded and rides away, and half of his men go with him.', K); K.home = g.time; for (const u of men) if (u !== K && u.id % 2) { u.home = g.time; u.fled = true; u.order = null; } }
      guard(g, men.filter((u) => !u.fled), who === 'mahipala' ? 7 : 10);
    }
    for (const u of foes) if (u.home) { const p = u.host === 'indraratha' ? P('Adinagar') : P('Rajmahal', 0, 6); go(g, u, p, 3); if (far(u, p) < 4 || g.time > u.home + 40) leave(g, u); }
    for (const u of foes) if (u.fled && !u.home && !u.def.hero && u.host) { u.home = g.time; } // a wounded man goes home too

    // ---- the river
    T.behind = near(g, 0, jar, 9).filter((u) => u.cart === undefined).length < 4; if (T.behind && g.time > 8 && (!T.halt || g.time > T.halt + 30)) { T.halt = g.time; say(g, 'The carts roll much slower than the men march, and the jar is falling behind. Halt and wait for it!', true); ping(g, jar); }
    const bank = BANKS.find((b) => far(jar, b) < 13); if (bank && !T.full) once('river', 'There is the river! It is wider than anyone had said.', bank);
    if (!T.full) {
      const at = BANKS.find((b) => far(jar, b) < 4.5); T.fill = at ? T.fill + dt : 0;
      if (T.fill >= FILL) {
        T.full = g.time; T.next = g.time + 12; say(g, 'The jar is full. Now the whole road again, and they know that we are coming.'); ping(g, jar); cheer(g, 0.1);
        const moved = foes.filter((u) => u.host === 'indraratha' && !u.home && !u.fled); // the king with the elephants goes over to the road by which nobody came
        if (moved.length > 5) { T.moved = 1; moved.forEach((u, k) => { u.post = { x: POSTS.forest.x + (k % 6) * 1.5 - 4, y: POSTS.forest.y + Math.floor(k / 6) * 1.6 }; g.cmdMove([u], u.post.x, u.post.y, false); }); for (const u of station([...ranks(g, 'spearman', 1, POSTS.guard, many(g, 6)), ...ranks(g, 'archer', 1, { x: POSTS.guard.x, y: POSTS.guard.y - 2 }, many(g, 4))])) u.ford = 1; }
      }
    } else {
      if (T.moved && T.bought && g.time > T.full + 3) once('boy', 'A boy from a village has run after the column: King Indraratha has gone over to the forest road with his elephants. Only a small guard is left at the ford on the short road.', FORDS.forest);
      if (T.chase < WAVES && g.time > T.next) { // riders from Bengal come down the road behind the carts, once there is a road behind them
        const behind = [...ROADS.coast, ...ROADS.forest].filter((p) => far(p, jar) > 13 && far(p, jar) < 30 && p.y < jar.y - 6 && far(p, MAHIPALA) > 9).sort((a, b) => far(a, jar) - far(b, jar))[0];
        if (behind) { T.chase++; T.next = g.time + 50; for (const u of ranks(g, 'horseman', 1, behind, many(g, (T.chase > 2 ? 8 : 6) + MORE[lvl] + (T.taken ? 3 : 0)), 4)) u.rider = 1; say(g, T.chase === 1 ? 'Riders from Bengal are behind the column! Keep the men close to the jar and turn round to meet them.' : T.chase < WAVES ? 'More riders from Bengal are coming from the north!' : 'The last riders from Bengal are coming from the north!', true); ping(g, behind); }
      }
      after(g, foes.filter((u) => u.rider && !u.fled), jar); guard(g, foes.filter((u) => u.ford && !u.fled), 9);
      if (far(jar, CAMP) < 24) once('smoke', 'Smoke from the camp of Emperor Rajendra Chola by the Godavari!', CAMP);
      if (far(jar, CAMP) < 6.5) return done('home', 'victory');
    }
  },

  village(g, A) { const T = g.task; return A ? VILLAGES.findIndex((v, k) => !T.v[k] && far(A, v.at) < NEAR) : -1; },
  acts(g) { const T = g.task, k = this.village(g, mine(g, 0, 'araiyan')[0]); if (k < 0) return []; return [...(T.coins > 0 ? [{ key: 'buy', label: T.grain > 100 - SACK * 0.8 ? `Buy grain (coins for ${T.coins}; only ${100 - T.grain < SACK * 0.2 ? 'a little' : 100 - T.grain < SACK * 0.42 ? 'a third' : 100 - T.grain < SACK * 0.6 ? 'half' : 'two thirds'} of it fits on the carts now)` : `Buy grain (coins for ${T.coins})` }] : []), { key: 'take', label: 'Take their grain (villages ahead will hide theirs)' }]; },
  act(g, key) {
    const T = g.task, k = this.village(g, mine(g, 0, 'araiyan')[0]); if (k < 0) return; const v = VILLAGES[k];
    if (key === 'buy' && T.coins > 0) {
      T.coins--; T.v[k] = 1; T.bought++; T.grain = Math.min(FULL, T.grain + SACK); cheer(g, 0.08); ping(g, v.at);
      const K = mine(g, 1).filter((u) => u.def.hero && !u.fled && u.host && far(u, v.at) < 45).sort((a, b) => far(a, v.at) - far(b, v.at))[0]; // they tell the way: where the nearest king stands
      say(g, `Grain from ${v.name}, paid for.${THRIFT[g.difficulty] ? ' The people show the men what grows beside the road, and the grain will last longer.' : ''}${K ? ` They say where ${K.def.name} stands.` : ''}`); if (K) ping(g, K);
    } else if (key === 'take') {
      T.v[k] = 2; T.taken++; T.grain = Math.min(FULL, T.grain + SACK); VILLAGES.map((w, n) => ({ n, d: far(w.at, v.at) })).filter((w) => !T.v[w.n]).sort((a, b) => a.d - b.d).slice(0, 2).forEach((w) => { T.v[w.n] = 3; }); ping(g, v.at); // the two nearest villages hear of it and hide what they have
      say(g, 'The grain is taken, not bought. The news runs faster than the carts: the two nearest villages have hidden theirs.', true);
    }
  },

  rings(g) {
    const T = g.task, out = []; VILLAGES.forEach((v, k) => { if (!T.v[k]) out.push({ ...v.at, r: NEAR }); });
    if (!T.full) for (const b of BANKS) out.push({ ...b, r: 4.5 }); else out.push({ ...CAMP, r: 6.5 }); if (T.said.fork) for (const K of mine(g, 1)) if (K.type === 'indraratha' && !K.fled && (!T.full || T.said.boy)) out.push({ x: K.x, y: K.y, r: 10, bad: true }); // where the king with the elephants stands, once the player has heard of him
    for (const c of mine(g, 0)) if (c.cart !== undefined && c.alone > 0) out.push({ x: c.x, y: c.y, r: 2.6, bad: true }); else if (c.cart === 0) out.push({ x: c.x, y: c.y, r: 1.3 }); return out; // the ring shows which cart carries the jar
  },
  tasks(g) {
    const T = g.task, n = soldiers(g, 0).length, least = Math.ceil(T.first / 2), A = mine(g, 0, 'araiyan')[0];
    return [T.full ? { text: 'Reach the Ganges and fill the jar: done', bar: 1 } : { text: `Reach the Ganges and fill the jar${T.fill ? `: ${Math.ceil(FILL - T.fill)}` : ''}`, bar: T.fill / FILL },
      ...(T.full ? ['Bring the jar back to the Godavari'] : []),
      { text: `Keep half of the men alive: ${n} now, at least ${least} needed`, bar: n / T.first, bad: n < least * 1.25 },
      { text: `Grain${T.grain <= 0 ? ': none' : ''}, coins for ${T.coins} ${T.coins === 1 ? "village" : "villages"}`, bar: T.grain / 100, bad: T.grain < 30 },
      ...(T.lost ? [{ text: `Grain carts lost: ${T.lost}`, bad: true }] : []), `General Araiyan Rajarajan${health(A)}`];
  },
  risks: (g) => { const A = mine(g, 0, 'araiyan')[0], T = g.task; return [...(A ? [alive('General Araiyan Rajarajan', A)] : []), { text: T.behind ? 'The jar is far behind the column: wait for it' : 'The jar must never stand alone', bad: T.behind || mine(g, 0).some((c) => c.cart === 0 && c.alone > 0), more: true }]; },

  ending(g) {
    if (g.over === 'victory') return ['One jar of water', 'One jar of water stood before the emperor. He asked about the river, and then he asked how many men had come back.'];
    if (g.task.end === 'half') {
      const cost = g.task.cost || {}, most = Object.keys(cost).sort((a, b) => cost[b] - cost[a])[0], lost = g.task.lost > 1 ? ' Both grain carts were lost as well: the army marched too fast for its carts.' : '';
      if (most === 'hunger') return ['Too few came back', 'Hunger broke the column before any king did. Buy grain in the villages while there are coins, and do not take it.'];
      if (most === 'forest') return ['Too few came back', `Most of the men were lost to the bowmen in the forest. March in short legs there, with soldiers on both sides of the carts.${lost}`];
      if (most === 'rider') return ['Too few came back', `Most of the men were lost to the riders from Bengal. They come in four groups when the jar is full: keep all men close to the jar, and turn to meet each group together.${lost}`];
      return ['Too few came back', `Most of the men were lost against ${most === 'mahipala' ? 'King Mahipala' : most === 'indraratha' ? 'King Indraratha' : 'the guards at the fords'}. No king on the way had to be beaten: go round them.${lost}`];
    }
    if (g.task.end === 'general') return ['General Araiyan Rajarajan is wounded', 'General Araiyan Rajarajan was wounded far from home, and his men carried him back the way they had come. Nobody was left to lead the column. Keep him behind the spears.'];
    return ['The jar is lost', 'The column was broken, and the jar lay somewhere on the road. Next time fight less and walk more.'];
  },
};
