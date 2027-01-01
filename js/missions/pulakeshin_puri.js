// The campaign of Pulakeshin, chapter 2: Puri of the western sea, about 615. Facts and sources: docs/campaigns.md, "Pulakeshin II"; the ground: docs/places/rajapuri.md.
// Puri lies on a headland, and a tidal creek cuts it off. At low water three fords can be waded; at high water nobody crosses, and whoever stands in the creek is swept to the bank.
// His ships lie off the coast. They are not seen, but wherever he holds a quay they land men. So he who gets over with everybody, takes the quay in the west and lets the ships land there, has an army on the far side before the next ebb.
// The town knows the tide too: when the water has risen behind him, all of them come out.
import { UNITS } from '../data.js';
import { T_FORD } from '../map.js';
import coast from '../lands/rajapuri.js';
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, alive, until } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, calm, near } from './pratap_land.js';

const M = coast.marks, at = (n) => spot(...M[n]);
export const CAMP = at('Camp'), TOWN = at('Town'), FORDS = [at('FordWest'), at('FordMid'), at('FordSouth')];
export const QUAYS = [{ name: 'northern quay', at: at('NorthQuay') }, { name: 'western quay', at: at('WestQuay') }, { name: 'harbour', at: at('Harbour') }];
const FIRST = 42, LOW = 44, HIGH = 50, SAIL = 105, NEAR = 5.5, TAKE = 7, AGAIN = 42, WIND = { easy: 720, standard: 690, hard: 660 }; // the first ebb; how long low and high water last; how near one must stand to hold a quay, and how long; when the next ship comes; when the wind turns; SAIL: how long the wounded lord waits in the harbour for his boat
export const tide = (t) => { const k = t - FIRST; if (k < 0) return { low: false, left: -k }; const q = k % (LOW + HIGH); return q < LOW ? { low: true, left: LOW - q } : { low: false, left: LOW + HIGH - q }; };
const HARDER = 0.4; // Hard: the men of the town are stronger already
const RELIEF = [ // who comes to the lord of Puri after the harbour is lost; where, from the middle of the town
  { x: 0, y: -6, men: [['spearman', 7], ['archer', 4]], say: 'Men of the outer villages have come into the town. They stand before the house of their lord.' },
  { x: 4, y: -4, men: [['swordsman', 8], ['archer', 4]], say: 'More of them: the boatmen of the coast have left their boats and taken up swords.' },
  { x: -3, y: -3, men: [['guardsman', 6], ['swordsman', 6], ['spearman', 4]], say: 'The guard of the great house comes out. After them the lord of Puri has nobody left.' },
];
const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : 1.5) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat();
const tough = (us, k) => { for (const u of us) if (!u.def.hero) { u.maxHp = Math.round(u.maxHp * k); u.hp = u.maxHp; } return us; }, MINE = { easy: 1.9, standard: 2.6, hard: 2.65 };
const shut = new WeakMap(); // which land has its fords under deep water now; a loaded game begins with open ones
const water = (g, high) => { const m = g.map; if (!!shut.get(m) === high) return; shut.set(m, high); for (let k = 0; k < m.terrain.length; k++) if (m.terrain[k] === T_FORD) m.block[k] = high ? m.block[k] + 1 : Math.max(0, m.block[k] - 1); m.shifted(); };

export const puri = {
  names: ['Chalukyas', 'Mauryas of the Konkan'], flags: ['chalukya', 'konkan'], weather: 'fair', nobuild: true, notrain: true,
  village: { before: (g) => { water(g, false); }, /* the war after the battle: the fords stay open, or an army would be shut in for ever on one side of the creek */ hall: 'camp', guard: 0.6, hard: { guard: 0.8 }, most: 90, comes: 'The tide begins to turn', near: 'The fishermen look at the water. It will not be long.', here: 'The tide is turning.', raises: { camp: ['villager'], barracks: ['spearman', 'swordsman', 'guardsman'], range: ['archer'], stable: ['horseman'] } },
  land: coast.with({ starts: [M.Camp, M.Town], sights: [['well', M.Camp[0] - 4.5, M.Camp[1] - 5.5], ['well', M.Town[0] + 1.5, M.Town[1] - 5.5], ['cart', M.Camp[0] + 6.5, M.Camp[1] - 2.5], ['haystack', M.Camp[0] + 9.5, M.Camp[1] + 9.5], ['haystack', M.NorthQuay[0] + 5.5, M.NorthQuay[1] - 6.5]] }),
  story: '<b>Pulakeshin II</b> was king of the Chalukyas. While he and his uncle fought over the throne, the lords of the coast stopped sending tribute. They were the Mauryas of the Konkan, and they carried the name of a very old and very great house. Their town was Puri, and people called it the Fortune of the western sea. It lay on a headland. Behind it was the sea, and before it was a creek that filled and emptied twice a day. The king’s ships already waited off the coast. But a ship needs a landing place, and the landing places belonged to Puri.',
  hint: 'Gather, build and train soldiers first. Cross at low water, all together. Take the western quay, and the ships will land men there. Then win the harbour and the town.',

  setup(g) {
    begin(g, { held: [0, 0, 0], own: [1, 0, 0], ship: [16, 0, 0], said: 0, low: null }); for (const p of g.players) { p.popCap = 260; }
    know(g, coast.open); clear(g, (e) => far(e, CAMP) < 8 || QUAYS.some((q) => far(e, q.at) < 6) || FORDS.some((f) => far(e, f) < 5) || far(e, TOWN) < 9);
    for (const [x, y] of [[-6, -2], [-3, -6], [3, -6], [7, 1]]) calm(raise(g, 'camp', 0, Math.floor(CAMP.x) + x, Math.floor(CAMP.y) + y));
    for (const [k, x, y] of [['town', -6, -3], ['market', 5, -4], ['house', -3, 5], ['house', 1, 6], ['house', 6, 3], ['house', -7, 3], ['house', 0, -8], ['house', 8, -1], ['storehouse', 4, 7]]) calm(raise(g, k, 1, Math.floor(TOWN.x) + x, Math.floor(TOWN.y) + y));
    QUAYS.forEach((q, k) => { for (const [t, x, y] of [['storehouse', -3, 3], ['house', 3, 3]]) calm(raise(g, t, k ? 1 : 0, Math.floor(q.at.x) + x, Math.floor(q.at.y) + y)); }); mapped(g);
    const P = put(g, 'pulakeshin', 0, CAMP.x, CAMP.y)[0]; P.umbrella = true; if (g.difficulty === 'hard') P.hp = P.maxHp = Math.round(P.maxHp * 1.6); /* between the tide and the town he cannot step back far */
    tough([...ranks(g, 'guardsman', 0, CAMP.x, CAMP.y + 2, 6, 6), ...ranks(g, 'swordsman', 0, CAMP.x, CAMP.y + 4, 14, 7), ...ranks(g, 'spearman', 0, CAMP.x - 9, CAMP.y + 3, 8, 4), ...ranks(g, 'archer', 0, CAMP.x, CAMP.y + 7.5, 12, 6), ...ranks(g, 'horseman', 0, CAMP.x + 9, CAMP.y + 4, 6, 3)], MINE[g.difficulty]);
    const post = (us, k) => { for (const u of station(tough(us, { easy: 1.4, standard: 1.85, hard: 1.75 }[g.difficulty]))) u.post.k = k; };
    post([...ranks(g, 'spearman', 1, QUAYS[1].at.x, QUAYS[1].at.y - 2, many(g, 8), 4), ...ranks(g, 'archer', 1, QUAYS[1].at.x, QUAYS[1].at.y + 1, many(g, 7), 4)], 1);
    post([...ranks(g, 'spearman', 1, QUAYS[2].at.x, QUAYS[2].at.y - 3, many(g, 11), 4), ...ranks(g, 'archer', 1, QUAYS[2].at.x, QUAYS[2].at.y, many(g, 10), 4)], 2);
    post([...put(g, 'puriking', 1, TOWN.x, TOWN.y), ...ranks(g, 'guardsman', 1, TOWN.x, TOWN.y - 2, many(g, 8), 8), ...ranks(g, 'swordsman', 1, TOWN.x + 3, TOWN.y - 5, many(g, 18), 6), ...ranks(g, 'spearman', 1, TOWN.x - 3, TOWN.y + 2, many(g, 18), 6), ...ranks(g, 'archer', 1, TOWN.x + 2, TOWN.y - 7.5, many(g, g.difficulty === 'hard' ? 9 : 18), 7) /* on Hard they all shot at the king when the sea had closed the fords */], 0); const K = mine(g, 1, 'puriking')[0]; K.umbrella = true; K.hp = K.maxHp = Math.round(K.maxHp * { easy: 1, standard: 1.6, hard: 1.7 }[g.difficulty]);
  },

  land_men(g, k) { const Q = QUAYS[k].at, n = g.task.first?.[k] ? 7 : 13; (g.task.first ||= {})[k] = 1; tough([...ranks(g, 'swordsman', 0, Q.x, Q.y - 1, n >> 1, 4), ...ranks(g, 'archer', 0, Q.x, Q.y + 1.5, n - (n >> 1), 4)], MINE[g.difficulty]); ping(g, Q); return n; },

  judge(g) {
    const T = g.task, P = hero(g, 'pulakeshin', 'Pulakeshin II'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), K = mine(g, 1, 'puriking')[0], w = tide(g.time), done = (end, over) => { T.end = end; g.over = over; };
    if (T.won) { if (g.time > T.won + 9) done('won', 'victory'); return; }
    if (!P) return done('king', 'defeat');
    if (g.time > WIND[g.difficulty]) return done('wind', 'defeat');
    // the men of the town stand before him until half of them are beaten
    const garrison = foes.filter((u) => u !== K && u.post && u.post.k === 0).length; T.town = Math.max(T.town || 0, garrison);
    // when the harbour is ours the town is not yet taken: the men of the coast come to their lord in three bodies, one after another
    const R = RELIEF[T.relief || 0]; if (R && !T.lord && (T.own[2] || T.guarded) && g.time > (T.reliefAt ||= g.time + 20)) {
      T.relief = (T.relief || 0) + 1; T.reliefAt = g.time + 100; const at = { x: TOWN.x + R.x, y: TOWN.y + R.y };
      for (const [type, n] of R.men) for (const u of station(tough(ranks(g, type, 1, at.x, at.y, many(g, n * (g.difficulty === 'hard' ? HARDER : 1)), 6), 1.2))) u.post = { x: TOWN.x + (u.id % 7) - 3, y: TOWN.y - 3 + (u.id % 3), k: 3 };
      say(g, R.say, true); ping(g, at);
    }
    if (K && !T.lord && ((T.relief || 0) < RELIEF.length || garrison > T.town * 0.5) && (K.fled || K.hp < K.maxHp * 0.55)) { K.fled = false; K.hp = K.maxHp * 0.55; if (!T.guarded) { T.guarded = 1; say(g, 'The lord of Puri is hard pressed. Beat his men in the town too!'); } }
    if (K && K.fled && !T.lord) { T.lord = 1; if (!T.own[2]) say(g, 'The lord of Puri is wounded. His men carry him to a boat in the harbour. Take the harbour, or he is gone!'); }
    if (K && K.fled && !T.own[2]) { const h = QUAYS[2].at; if (!K.retired && far(K, h) > 3) { if (!K.order) g.cmdMove([K], h.x, h.y, false); } else if ((T.sail = (T.sail || 0) + dt) > SAIL) return done('sail', 'defeat'); } // retired: he was carried off long ago, before his men were beaten, and is in the boat already
    if (T.lord && T.own[2]) { T.won = g.time; for (const u of mine(g, 1)) { u.fled = true; u.order = null; } say(g, 'The lord of Puri walks down to the shore and lays his sword on the wet sand.'); return; }
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'The creek is full now. Look at the three fords, and wait for low water.'); ping(g, FORDS[0]); }
    if (WIND[g.difficulty] - g.time < 60 && !T.wind) { T.wind = 1; say(g, 'The captains send word: the wind is turning. They cannot stay much longer!', true); }

    // ---- the tide
    if (w.low !== T.low) {
      if (T.low !== null) say(g, w.low ? 'Low water! The fords are open.' : 'The sea comes back. The fords are closed!', !w.low); T.low = w.low; if (w.low) ping(g, FORDS[0]);
      if (!w.low) for (const u of [...own, ...foes]) { const m = g.map, k = m.idx(Math.floor(u.x), Math.floor(u.y)); if (m.terrain[k] === T_FORD) { let to = null, bd = 99; for (let j = -7; j <= 7; j++) for (let i = -7; i <= 7; i++) { const x = Math.floor(u.x) + i, y = Math.floor(u.y) + j, d = Math.hypot(i, j); if (d < bd && m.passable(x, y) && m.terrain[m.idx(x, y)] !== T_FORD) { bd = d; to = [x + 0.5, y + 0.5]; } } if (to) { [u.x, u.y] = to; u.path = null; u.order = null; if (!u.def.hero) u.hp = Math.max(1, u.hp * 0.55); T.swept = (T.swept || 0) + (u.owner ? 0 : 1); } } }
      if (!w.low && T.swept) { const men = T.swept === 1 ? 'one man' : T.swept + ' men'; say(g, `The water has swept ${men} off their feet. They crawl to the bank without strength.`, true); T.swept = 0; }
    }
    water(g, !w.low); if (w.low && w.left < 11 && !T.warn) { T.warn = 1; say(g, 'The water is rising. Get out of the creek!', true); } if (!w.low) T.warn = 0;

    // ---- the quays and the ships
    QUAYS.forEach((q, k) => {
      const us = near(g, 0, q.at, NEAR).length, they = near(g, 1, q.at, NEAR).length;
      if (!T.own[k]) { T.held[k] = us > 2 && !they ? T.held[k] + dt : 0; if (T.held[k] >= TAKE) { T.own[k] = 1; T.held[k] = 0; T.ship[k] = g.time + 3; say(g, k === 1 ? 'The western quay is ours! We wave a cloth from the wall, and the ships have seen it.' : `The ${q.name} is ours! The ships are coming in.`); } }
      else { T.held[k] = they > 2 && !us ? T.held[k] + dt : 0; if (T.held[k] >= TAKE) { T.own[k] = 0; T.held[k] = 0; say(g, `They have taken the ${q.name} back.`, true); return; }
        if (T.ship[k] && g.time > T.ship[k] && !they) { const n = this.land_men(g, k); T.ship[k] = k ? g.time + AGAIN : 0; say(g, k ? `A ship is at the ${q.name}. ${n} men climb over the wall.` : `The first ship is in at the northern quay, and ${n} men have wet feet.`); } }
    });

    // ---- Puri: while the harbour is open, boats from the villages of the coast bring men
    T.boat ||= 70; if (!T.own[2] && !T.lord && g.time > T.boat) { T.boat = g.time + 48; const h = QUAYS[2].at; for (const u of station(tough(ranks(g, g.rnd() < 0.5 ? 'archer' : 'spearman', 1, h.x, h.y, many(g, 7), 4), 1.6))) { u.post = { x: TOWN.x + g.rnd() * 6 - 3, y: TOWN.y - 4 + g.rnd() * 6, k: 0 }; } if (!T.told) { T.told = 1; say(g, 'Fishing boats bring men into the harbour of Puri. That will go on until the harbour is ours.', true); ping(g, h); } }
    const over = own.filter(side), town = foes.filter((u) => u.post && !u.post.k);
    if (!w.low && over.length > 2 && !T.sally) { T.sally = 1; say(g, 'Horns in Puri! They know that we cannot go back now, and they all come out.', true); ping(g, TOWN); }
    if (w.low && T.sally) T.sally = 0;
    for (const u of foes) {
      if (near(g, 0, u, u.def.hero ? 7 : 10).some(side)) { hunt(g, [u]); continue; }
      if (T.sally && !u.def.hero && !u.post?.k && u.id % 3 && over.length) { if (!u.order) { const f = over.reduce((a, b) => (far(a, u) < far(b, u) ? a : b)); g.cmdMove([u], f.x, f.y, true); } continue; }
      guard(g, [u], 9);
    }
    if (town.length < 9 && !T.few && !T.lord) { T.few = 1; say(g, 'Puri has hardly anybody left. Now for their lord!'); ping(g, K); }
  },

  tide(g) { if (g.task && g.task.village && g.task.village.free) return 0.2; const w = tide(g.time), h = w.low ? Math.max(0.45 - (LOW - w.left) / 10, 0.45 - w.left / 24) : Math.min(1, 0.45 + (HIGH - w.left) / 6, 0.45 + w.left / 14); return Math.max(0, h); }, // how high the water is seen over the fords (js/tide.js)

  rings(g) { const T = g.task, w = tide(g.time); return [...QUAYS.map((q, k) => ({ x: q.at.x, y: q.at.y, r: NEAR, name: q.name[0].toUpperCase() + q.name.slice(1), bad: !T.own[k] })), ...FORDS.map((f) => ({ x: f.x, y: f.y, r: 2.6, name: 'Ford', bad: !w.low }))]; },

  tasks(g) {
    const T = g.task, w = tide(g.time), left = WIND[g.difficulty] - g.time, out = [{ text: w.low ? `Low water, the fords close in ${clock(w.left)}` : `High water, the fords open in ${clock(w.left)}`, bad: w.low && w.left < 11 }];
    [1, 2].forEach((k) => out.push(T.own[k] ? `The ${QUAYS[k].name} is ours${T.ship[k] ? `, next ship in ${clock(Math.max(0, T.ship[k] - g.time))}` : ''}` : `Take the ${QUAYS[k].name}${T.held[k] ? ` (${Math.round((T.held[k] / TAKE) * 100)}%)` : ''}`));
    out.push(T.lord ? { text: `The lord of Puri sails away in ${clock(Math.max(0, SAIL - (T.sail || 0)))}`, bad: true } : `Beat the lord of Puri${health(mine(g, 1, 'puriking')[0])}`, { text: `The wind turns in ${clock(Math.max(0, left))}`, bad: left < 60 }, `Keep Pulakeshin II safe${health(mine(g, 0, 'pulakeshin')[0])}`); return out;
  },

  risks: (g) => { const T = g.task; return T.won ? [] : [alive('Pulakeshin II', mine(g, 0, 'pulakeshin')[0]), T.lord ? until('He sails', SAIL - (T.sail || 0)) : until('Wind turns', WIND[g.difficulty] - g.time)]; },

  truth: '<b>What happened about 615:</b> The poem at Aihole says that Pulakeshin II besieged Puri with hundreds of ships, and that the sea looked like the sky and the sky like the sea. It was written by his own poet. After that nobody hears of the Mauryas of the Konkan as kings again. The year is not known. Nor is the place: many think that Puri was the island of Elephanta near Mumbai, others look for it on Salsette or here, at Rajapuri. We chose Rajapuri because an army can get there on foot. Whether these Mauryas really came from the family of Samrat Ashoka nobody can prove. The creek and the hills are real. That the headland was cut off at high water, and the march over the fords, are ours. The ships have to be imagined.',
  ending(g) {
    if (g.over === 'victory') return ['The Fortune of the western sea', 'The tide came in and washed the footprints away. In the harbour they were already asking who would pay the customs now.'];
    if (g.task.end === 'sail') return ['A sail on the horizon', 'The lord of Puri was gone, and with him the treasure of the town. He would be back with other friends.'];
    return g.task.end === 'king' ? ['Pulakeshin II is wounded and carried away', 'He had won a throne, and at the edge of the sea it was lost again. The water does not wait for kings.'] : ['The wind has turned', 'One sail after another went north. Without ships Puri could wait longer than the king.'];
  },
};
// whether somebody stands on the headland: south and west of the creek
const BED = coast.rivers[0].line, side = (u) => { const x = u.x - O, y = u.y - O; let best = 1e9, s = 0; for (let k = 1; k < BED.length; k++) { const [a, b] = BED[k - 1], [c, d] = BED[k], t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2))), q = Math.hypot(x - a - (c - a) * t, y - b - (d - b) * t); if (q < best) { best = q; s = (c - a) * (y - b) - (d - b) * (x - a); } } return s > 0; };
export const across = side;
