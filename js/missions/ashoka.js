// The campaign of Ashoka. Facts and sources: docs/eras.md and docs/campaigns.md.
import { O, put, raise, mend, mine, alive, hero, health, clock, say as tell } from './kit.js';
import { rich } from './riches.js';
import country from '../lands/kalinga.js';

// The real ground by Dhauli and Sisupalgarh, with north turned 35 degrees to the right, so that the walls, 10 degrees off north, lie along the grid. Known, disputed, guessed: docs/places/kalinga.md.
// The city: a square rampart with two gates in each side, and streets from gate to gate, as surveyed at Sisupalgarh. What stood in which block is our guess.
const CITY = { x0: 43, y0: 3, side: 30, gates: [7, 19] }, X = O + CITY.x0, Y = O + CITY.y0, END = CITY.side - 1; // X, Y: its north-western corner
// Every street is four tiles wide, and the ground south of the hall is an open square, 16 by 14, where 80 men can stand in rows.
const HALL = [13, 11], BLOCKS = [
  ['house', 1, 1], ['house', 4, 1], ['house', 4, 4], ['tower', 1, 5], ['market', 11, 1], ['house', 16, 1], ['house', 12, 5], ['house', 16, 5], ['stable', 23, 1], ['house', 27, 1], ['house', 25, 5], // the northern blocks, with the market
  ['barracks', 1, 12], ['storehouse', 1, 16], ['elephantpen', 25, 11], ['house', 26, 16], ['cistern', 18, 11], // west and east of the hall
  ['tower', 1, 23], ['tower', 5, 27], ['house', 4, 23], ['house', 1, 27], ['range', 23, 23], ['house', 27, 23], ['tower', 23, 27], ['house', 27, 27], // the southern blocks
  ['farm', 12, -5], ['farm', 15, -5], // the fields lie outside
];
const [CX, CY] = country.marks.Camp.map(Math.round), into = (u, by = 0) => u.x > X - by && u.y > Y - by && u.x < X + END + by && u.y < Y + END + by;
const LAND = rich(country, {
  spots: [['berry', CX + 2, CY - 9, 6], ['berry', CX - 8, CY + 7, 5], ['stone', CX + 11, CY - 2, 4], ['iron', CX + 2, CY + 12, 4], ['tree', CX + 13, CY + 5, 28], ['tree', CX - 5, CY + 14, 22],
    ['stone', 89, 86, 5], ['iron', 94, 71, 5], ['berry', 32, 86, 5], ['stone', 60, 117, 4], ['iron', 19, 47, 5], ['stone', 27, 29, 5], ['berry', 89, 27, 5], ['iron', 86, 14, 4]],
  bare: [[CX, CY, 9], [CX - 1, CY - 11, 6], ...[[8, 8], [22, 8], [8, 22], [22, 22], [15, 15]].map(([a, b]) => [CITY.x0 + a, CITY.y0 + b, 14]), ...['FordWest', 'FordMid', 'FordEast'].map((n) => [...country.marks[n], 5])],
  also: {
    trees: { slope: 0.05 }, // Dhauli is a bare rock and must be seen
    starts: [[CX, CY], [CITY.x0 + 15, CITY.y0 + 13]],
    roads: [...country.roads, ...CITY.gates.flatMap((q) => [[[CITY.x0 + q + 2, CITY.y0 - 3], [CITY.x0 + q + 2, CITY.y0 + END + 4]], [[CITY.x0 - 3, CITY.y0 + q + 2], [CITY.x0 + END + 4, CITY.y0 + q + 2]]])],
  },
});
const MUSTER = { barracks: ['spearman', 'swordsman', 'spearman', 'guardsman'], range: ['archer'], stable: ['horseman', 'chariot'], elephantpen: ['elephant', 'warelephant'] };
const SALLY = { easy: 260, standard: 200, hard: 200 }; // seconds between the sallies of the garrison

// how strong the city is. A siege is hard enough by itself, so Hard adds less here, and its sallies are no bigger than on Standard
const SIEGE = { easy: 0.65, standard: 1, hard: 1.1 };

// The people of the city stand three times on the way to the Royal Hall. That the city was fought for street by street is our guess: nobody has told how it fell.
// at: where they stand. men: those who stand there. more: those who come out of the side streets when six of ten are down. from: where these come from. As long as one of the three stands, nobody can strike the hall: whoever is sent against it goes for those before it (behind, js/game.js).
// The counts are for Medium. A lull (LULL, in seconds) lies before each stand but the first, and fresh men of the camp come for as many as are missing, FRESH at the most.
const STANDS = [
  { name: 'the streets by the wall', men: { spearman: 5, archer: 3, swordsman: 2 }, more: { spearman: 4, swordsman: 3, archer: 2 },
    say: 'The people of the wall do not run. They close the street behind the gate.', next: 'More of them come running along the wall!', won: 'The streets by the wall are quiet, and the towers are empty. Gather your men and let them bind their wounds: the market is next, north of the Royal Hall.' },
  { name: 'the market', at: [14, 7], from: [[5, 7], [23, 7]], men: { spearman: 5, archer: 3, swordsman: 1 }, more: { spearman: 4, horseman: 2, archer: 2 },
    say: 'Between the stalls of the market stand traders, potters and smiths, with spears in their hands.', next: 'From the streets on both sides come others to help them!', won: 'Nobody stands in the market any more. The last of them have gone to the Royal Hall. Gather your men.' },
  { name: 'the Royal Hall', at: [15, 20], from: [[5, 20], [25, 20]], men: { guardsman: 4, archer: 3, swordsman: 3 }, more: { spearman: 4, guardsman: 2, archer: 2 },
    say: 'Before the Royal Hall stand all who are left. There is nowhere left to go.', next: 'Even now more of them come out of the houses.', won: 'Nobody guards the Royal Hall any more. Bring it down, and the war is over.' },
], LULL = { easy: 70, standard: 70, hard: 60 }, FRESH = { easy: 16, standard: 14, hard: 9 };
const spotOf = (T, k) => { const at = STANDS[k].at || T.breach; return { x: X + at[0], y: Y + at[1] }; };

export const kalinga = {
  quiet: true, names: ['Maurya', 'Kalinga'], flags: ['maurya', 'kalinga'], weather: 'fair', land: LAND, // the season is not known; armies marched after the rains
  story: 'The empire of the Mauryas reached from the Hindu Kush to the Bay of Bengal, but the coast of <b>Kalinga</b> had kept its freedom. <b>Samrat Ashoka</b> had come to take it, in the eighth year of his reign. The army camped by the Daya river. Behind the wall on the far bank, a whole people was waiting for him. No writer of the time says where the battle was. This is the land around Dhauli, where the Samrat’s words were later cut into the rock, and the old city whose walls still stand near it.',
  village: { needs: { why: 'The city is stronger than this army.', easy: [45, 5], standard: [60, 8], hard: [65, 9] }, hall: 'own', folk: [], villagers: 0, guard: 0.6, most: 120, comes: 'The army marches', near: 'The elephants are fed and the army is drawn up. It will not be long.', here: 'The army of the Mauryas marches on Kalinga.', res: { food: 900, wood: 650, stone: 350, iron: 450 }, camp: { king: [] } },
  lastAge: 2, // 326 and 261 BCE: no granite forts, no Rajputs, no matchlocks
  hint: 'First gather, train soldiers and build elephants. Then cross the river, break a gate and bring down the Royal Hall. The north and east gates have fewer guards.',

  setup(g) {
    const s = g.map.starts[0], { gates } = CITY;
    g.task = { raised: 0, raiseAt: 45, sallyAt: 230, sallies: 0, met: 0 };
    g.players[0].age = g.players[1].age = 2;
    Object.assign(g.players[0].res, { food: 500, wood: 450, stone: 250, iron: 350 });
    // the city, with fields and people inside it
    for (let k = 0; k <= END; k++) for (const [x, y] of [[k, 0], [k, END], [0, k], [END, k]]) {
      if (gates.some((q) => k >= q && k < q + 4)) continue;
      if (g.canPlace(1, 'wall', X + x, Y + y, true)) g.addBuilding('wall', 1, X + x, Y + y, true);
    }
    for (const q of gates) for (const [type, x, y] of [['gate_x', q, 0], ['gate_x', q, END], ['gate_y', 0, q], ['gate_y', END, q]]) if (g.canPlace(1, type, X + x, Y + y, true)) { const b = g.addBuilding(type, 1, X + x, Y + y, true); b.hp = b.maxHp = 600; }
    const hall = g.addBuilding('town', 1, X + HALL[0], Y + HALL[1], true); hall.hp = hall.maxHp = 2400;
    for (const [type, x, y] of BLOCKS) raise(g, type, 1, X + x, Y + y); // the towers are guard houses behind the gates on the side of the river and the camp
    put(g, 'villager', 1, X + 9, Y + 5, 9);
    put(g, 'kalingaking', 1, X + 19, Y + 17);
    const n = (k) => Math.max(1, Math.round(k * (SIEGE[g.difficulty] || 1)));
    for (const [x, y, p, q] of [[2, gates[0] + 1, 3, 0], [2, gates[1] + 1, 3, 0], [gates[0] + 1, END - 2, 0, -3], [gates[1] + 1, END - 2, 0, -3]]) { put(g, 'spearman', 1, X + x, Y + y, n(4), 3); put(g, 'archer', 1, X + x + p, Y + y + q, n(2), 3); }
    put(g, 'swordsman', 1, X + 9, Y + 14, n(6), 3); put(g, 'guardsman', 1, X + 14, Y + 17, n(4)); put(g, 'elephant', 1, X + 22, Y + 15, n(3), 1); put(g, 'chariot', 1, X + 14, Y + 8, n(2), 2);
    for (const u of mine(g, 1)) if (u.type !== 'villager') u.post = { x: u.x, y: u.y };
    // the camp of the emperor
    g.addBuilding('town', 0, s.x - 2, s.y - 2, true);
    for (const [type, x, y] of [['house', 7, -3], ['house', 7, 0], ['house', 7, 3], ['house', -4, 7], ['house', -1, 7], ['house', 2, 7], ['house', 5, 7], ['house', 8, 6], ['house', 7, -6], ['house', 4, 8], ['barracks', -8, 1], ['range', 1, -8], ['stable', -8, 6], ['elephantpen', -7, -7], ['storehouse', 4, -5], ['farm', 3, 3]]) raise(g, type, 0, s.x + x, s.y + y);
    put(g, 'villager', 0, s.x + 3, s.y + 2, 9);
    const f = { x: s.x - 1, y: s.y - 11 }; // drawn up towards the river
    put(g, 'ashoka', 0, f.x, f.y);
    put(g, 'guardsman', 0, f.x - 2, f.y + 2, 6); put(g, 'spearman', 0, f.x + 3, f.y - 3, 6, 3); put(g, 'archer', 0, f.x + 3, f.y + 3, 6);
    put(g, 'horseman', 0, f.x + 1, f.y - 6, 4); put(g, 'warelephant', 0, f.x + 5, f.y - 1); put(g, 'elephant', 0, f.x - 1, f.y + 5);
  },

  judge(g) {
    if (g.task.fell) { if (g.time > g.task.fell + 8) g.over = 'victory'; return; } // the hall burns, and nobody says a word
    const T = g.task, hard = SIEGE[g.difficulty] || 1, say = (text, bad) => g.events.push({ type: 'say', text, bad });
    const camp = g.active.find((e) => !e.dead && e.owner === 0 && e.type === 'town'), hall = g.active.find((e) => !e.dead && e.owner === 1 && e.type === 'town' && !e.base);
    const garrison = mine(g, 1).filter((u) => u.type !== 'villager' && !u.fled);
    if (!T.met && g.time > 4) { T.met = 1; say('Kalinga lies across the river, at the upper right. Every side has two gates, and those near the camp are guarded.'); }
    if (!T.wise && g.time > 25) { T.wise = 1; say('The city is stronger than this army. Let the villagers gather first, and train elephants for the gates.'); }
    if (!T.stay && g.time > T.sallyAt - 60) { T.stay = 1; say('Dust before the gates of the city. They will come against the camp too. Leave some soldiers there when the army marches.', true); }
    if (T.met === 1 && mine(g, 0).some((u) => into(u, 6))) { T.met = 2; say('The gates are shut and guarded. Break one where the guard is thin: elephants and swordsmen are best at it.'); }
    if (T.met === 2 && mine(g, 0).some((u) => into(u))) { T.met = 3; say('Your men are inside the walls. There are no rows of soldiers here, only streets and people.'); }
    this.stands(g, T, hall, say);

    // new men for the city, from each building that still stands
    if (g.time > T.raiseAt && (T.stand === undefined || g.time > Math.max(T.fought || 0, T.standAt || 0) + 540)) { // once the streets are fought for, those who can still fight are in the three stands; but whoever does not come back for nine minutes finds new men on the way against his camp
      T.raiseAt = g.time + 30 / hard;
      if (garrison.length < 30 * hard + 6 * Math.max(0, T.sallies - 6)) for (const b of g.active.filter((e) => !e.dead && e.owner === 1 && MUSTER[e.type])) {
        const kinds = MUSTER[b.type];
        if (b.type !== 'barracks' && T.raised % 3 !== { range: 0, stable: 1, elephantpen: 2 }[b.type]) continue;
        const u = g.spawn(b, kinds[Math.floor(T.raised / (b.type === 'barracks' ? 1 : 3)) % kinds.length]);
        u.post = { x: X + 8 + g.rnd() * 14, y: Y + 17 + g.rnd() * 5 };
      }
      T.raised++;
    }
    // a sally against the camp
    if (g.active.some((u) => u.kind === 'unit' && !u.dead && u.type !== 'villager' && u.lastHit && g.time - u.lastHit < 3 && into(u))) T.fought = g.time; // when the streets were last fought in
    if (T.stand !== undefined && g.time < (T.fought || 0) + 120 && mine(g, 0).some((u) => u.type !== 'villager' && into(u))) T.sallyAt = Math.max(T.sallyAt, g.time + 60); // nobody leaves the city while there is fighting in its streets
    if (g.time > T.sallyAt && camp) {
      T.sallyAt = g.time + (SALLY[g.difficulty] || 200); T.sallies++;
      const go = garrison.filter((u) => u.post && u.stand === undefined && !u.def.hero && (!u.order || u.order.t === 'move')).sort((a, b) => b.id - a.id).slice(0, Math.round((5 + 2 * Math.min(3, T.sallies) + 5 * Math.max(0, T.sallies - 6)) * Math.min(1, hard)));
      if (go.length > 3) { for (const u of go) u.post = null; T.sent = go.map((u) => u.id); g.cmdMove(go, camp.x - 1, camp.y - 9, true); say('The men of Kalinga are coming out against the camp!', true); }
    }
    if (T.sent && T.met < 3 && T.sent.filter((id) => { const u = g.byId.get(id); return u && !u.dead; }).length <= T.sent.length * 0.25) { T.sent = null; say(T.sallies < 2 ? 'They are beaten off. The city now has fewer men behind its walls.' : 'They are beaten off again, but the city will train new men. March while it has few behind its walls.'); }
    for (const u of garrison) {
      if (u.order) { // do not let the garrison be drawn far from the walls
        if (u.post && u.order.t === 'attack' && !into(u, 9)) g.cmdMove([u], u.post.x, u.post.y, false);
      } else if (u.post) { if (Math.hypot(u.x - u.post.x, u.y - u.post.y) > 3) g.cmdMove([u], u.post.x, u.post.y, true); } else {
        let best = null, bd = 1e9;
        for (const e of g.ents) if (!e.dead && e.owner === 0 && e.type !== 'farm') { const d = Math.hypot(e.x - u.x, e.y - u.y) + (e.kind === 'unit' ? 0 : 6); if (d < bd) { bd = d; best = e; } }
        if (best) g.cmdMove([u], best.x, best.y, true);
      }
    }
    // the king is not killed here, because nobody recorded what became of him
    for (const k of mine(g, 1, 'kalingaking')) {
      if (!k.fled) continue;
      if (!k.told) { k.told = g.time; g.cmdMove([k], X + 21, Y - 4, false); say('The king of Kalinga is wounded, and his men lead his elephant away through the streets.'); }
      if (Math.hypot(k.x - X - 21, k.y - Y + 4) < 4 || g.time - k.told > 20) { k.dead = true; g.players[1].pop -= k.def.pop; }
    }
    // nobody shall wait for ever: when enough soldiers stand ready and none of them is on the way to the city, a word says so, and again every three minutes
    const ready = mine(g, 0).filter((u) => u.type !== 'villager' && !u.fled && !u.def.hero), away = ready.some((u) => into(u, 12)); if (away || ready.length < 28) T.idle = g.time; else if (g.time > (T.idle || 0) + 60 && g.time > (T.urged || 0) + 180) { T.urged = g.time; const at = T.stand !== undefined && T.stand < STANDS.length ? spotOf(T, T.stand) : { x: X + 15, y: Y + END }; tell(g, `${ready.length} soldiers stand ready, and that is enough. Leave ten beside Samrat Ashoka and march ${T.stand > 0 && T.stand < STANDS.length ? `to ${STANDS[T.stand].name}` : 'on the city'} with all the others.`, false, at); }
    mend(g);
    const king = hero(g, 'ashoka', 'Samrat Ashoka');
    if (!king) { T.end = 'king'; g.over = 'defeat'; } else if (!camp) { T.end = 'camp'; g.over = 'defeat'; } else if (!hall) { T.fell = g.time; g.events.push({ type: 'tour', places: [{ x: X + HALL[0] + 2, y: Y + HALL[1] + 2 }], stay: true }); for (const e of g.ents) if (!e.dead && e.owner === 1) { e.fled = true; e.order = null; e.path = null; if (e.kind === 'building') e.cooldown = 1e9; } for (const u of mine(g, 0)) { u.order = null; u.path = null; } }
  },

  // The three stands, one after the other. They stay at their place; whoever goes back to the camp finds them there again.
  stands(g, T, hall, say) {
    if (!hall || T.met < 3) return;
    const own = mine(g, 0).filter((u) => u.type !== 'villager' && !u.fled), force = SIEGE[g.difficulty] || 1;
    if (T.stand === undefined) {
      const first = own.filter((u) => into(u, -2)); if (first.length < 4) return; // a single rider in the gate does not wake the city
      const c = first.reduce((s, u) => [s[0] + u.x / first.length, s[1] + u.y / first.length], [0, 0]).map((v, k) => v - [X, Y][k]), mid = 14.5, in_ = Math.hypot(c[0] - mid, c[1] - mid) || 1; // six tiles from there towards the middle of the city
      T.breach = [Math.round(c[0] + ((mid - c[0]) / in_) * Math.max(0, Math.min(6, in_ - 5))), Math.round(c[1] + ((mid - c[1]) / in_) * Math.max(0, Math.min(6, in_ - 5)))]; T.stand = 0; T.standAt = g.time + 6;
    }
    const S = STANDS[T.stand]; hall.behind = !!S;
    for (const b of g.active) if (b.owner === 1 && !b.dead && (b === hall || (T.stand > 0 && b.type === 'tower'))) b.cooldown = 1e9; // their bowmen have come down into the streets: nobody is shot from a hall that he may not strike
    if (!S) return; const at = spotOf(T, T.stand);
    if (T.near !== T.stand && T.stand < 2 && !(g.time < T.standAt + 8) && own.some((u) => Math.hypot(u.x - hall.x, u.y - hall.y) < 6)) { T.near = T.stand; tell(g, `Nobody can take the Royal Hall while the people of the city still fight. First go to ${S.name}.`, false, at); }
    const come = (men, places, ring) => { let k = 0; for (const [type, n] of Object.entries(men)) for (let m = Math.max(1, Math.round(n * force)); m > 0; m--) { const q = places[k++ % places.length], [u] = put(g, type, 1, q.x, q.y); if (u) { u.stand = T.stand; u.post = { x: at.x + (k % 6) - 2.5, y: at.y + (Math.floor(k / 6) % 3) - 1 }; if (ring) g.cmdMove([u], u.post.x, u.post.y, true); } } };
    if (!T.up) {
      if (T.stand && g.difficulty !== 'hard') for (const u of own) if (!u.def.hero && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 5) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.02); // in the lull their wounds are bound
      if (g.time < T.standAt || (T.stand && !own.some((u) => into(u)))) return; // they wait until somebody is in the city
      T.up = 1; T.more = 0; const doors = (S.from || [[T.breach[0] - 5, T.breach[1]], [T.breach[0] + 5, T.breach[1]]]).map(([x, y]) => ({ x: X + Math.max(3, Math.min(END - 3, x)), y: Y + Math.max(3, Math.min(END - 3, y)) })); T.doors = doors;
      come(S.men, T.stand ? [at] : doors, !T.stand); if (T.stand === 0) for (const u of mine(g, 1)) if (u.post && !u.def.hero && u.stand === undefined && Math.hypot(u.x - at.x, u.y - at.y) < 8) { u.stand = 0; u.post = { x: at.x + (u.id % 5) - 2, y: at.y + (u.id % 3) - 1 }; } // the guard of this gate belongs to them
      T.whole = mine(g, 1).filter((u) => u.stand === T.stand && !u.fled).length; tell(g, S.say, true, at); return;
    }
    const last = mine(g, 1).filter((u) => u.stand === T.stand && !u.fled), left = last.length; T.left = left;
    if (g.time > Math.max(T.fought || 0, T.standAt || 0) + 80) { const near = own.filter((u) => into(u)); if (near.length) { if (T.goes !== T.stand) { T.goes = T.stand; tell(g, 'They have waited long enough. The people of the city come out against your army!', true, at); } for (const u of last) if (!(u.order && u.order.t === 'attack')) { const v = near.reduce((a, b) => (Math.hypot(a.x - u.x, a.y - u.y) < Math.hypot(b.x - u.x, b.y - u.y) ? a : b)); u.post = { x: v.x, y: v.y }; g.cmdMove([u], v.x, v.y, true); } } } // an army that only stands in the city is attacked: the battle does not stay open
    if (left <= 3) { const near = own.filter((u) => into(u)); for (const u of last) if (near.length && !(u.order && u.order.t === 'attack')) { const v = near.reduce((a, b) => (Math.hypot(a.x - u.x, a.y - u.y) < Math.hypot(b.x - u.x, b.y - u.y) ? a : b)); u.post = { x: v.x, y: v.y }; g.cmdMove([u], v.x, v.y, true); } } // the last ones do not hide: nobody has to look for them
    if (!T.more && left <= T.whole * 0.4) { T.more = 1; come(S.more, T.doors, true); T.left = mine(g, 1).filter((u) => u.stand === T.stand && !u.fled).length; T.whole = T.left; tell(g, S.next, true, at); return; }
    if (T.more && left === 0) {
      T.stand++; T.up = 0; T.standAt = g.time + (LULL[g.difficulty] || 40); tell(g, S.won, false, T.stand < STANDS.length ? spotOf(T, T.stand) : hall);
      const camp = g.active.find((e) => !e.dead && e.owner === 0 && e.type === 'town'), n = Math.min(FRESH[g.difficulty] || 0, Math.max(0, 34 - own.length)); // fresh men from the camp
      if (camp && n > 1 && T.stand < STANDS.length) { const from = { x: camp.x, y: camp.y - 8 }, men = [...put(g, 'spearman', 0, from.x, from.y, Math.ceil(n * 0.4)), ...put(g, 'swordsman', 0, from.x, from.y + 2, Math.round(n * 0.3)), ...put(g, 'archer', 0, from.x, from.y - 2, Math.floor(n * 0.3))]; const to = { x: X + T.breach[0], y: Y + T.breach[1] }; for (const u of men) { g.cmdMove([u], to.x, to.y, true); if (u.order) u.order.own = 1; } say(`${men.length} fresh men are on their way from the camp to the gate.`); }
    }
  },
  rings: (g) => { const T = g.task, H = g.active.find((e) => !e.dead && e.owner === 1 && e.type === 'town'); if (T.fell) return []; return T.stand === undefined || T.stand >= STANDS.length ? (H ? [{ x: H.x, y: H.y, r: 5, bad: true, name: 'Royal Hall' }] : []) : [{ ...spotOf(T, T.stand), r: 5, bad: !!T.up }]; },

  tasks(g) {
    if (g.task.fell) return [`The dead on both sides: ${g.stats[0].lost + g.stats[1].lost}`];
    const hall = g.active.find((e) => !e.dead && e.owner === 1 && e.type === 'town' && !e.base), king = mine(g, 0, 'ashoka')[0];
    return [
      ...STANDS.flatMap((S, k) => { const T = g.task; if (T.stand === undefined || k > T.stand) return []; const name = S.name.replace(/^the /, 'The ').replace(/^The R/, 'Before the R'); return [k < T.stand ? { text: `${name}: quiet`, done: true } : T.up ? { text: `${name}: ${T.left ?? T.whole} still stand`, bar: 1 - (T.left ?? T.whole) / Math.max(1, T.whole) } : `Gather your men, then go to ${S.name}`]; }),
      `Bring down the Royal Hall of Kalinga${hall && hall.hp < hall.maxHp ? ` (${Math.ceil((hall.hp / hall.maxHp) * 100)}%)` : ''}`,
      `Keep Samrat Ashoka safe${health(king)}`,
      ...(g.time > 170 && !(g.task.stand !== undefined && (mine(g, 0).some((u) => u.type !== 'villager' && into(u)) || mine(g, 1).filter((u) => u.post && u.stand === undefined && !u.def.hero).length < 4)) ? [`They come out against the camp in ${clock(Math.max(0, g.task.sallyAt - g.time))}`] : []),
      `The dead on both sides: ${g.stats[0].lost + g.stats[1].lost}`,
    ];
  },
  risks: (g) => { const C = g.active.find((e) => !e.dead && e.owner === 0 && e.type === 'town'); return [alive('Samrat Ashoka', mine(g, 0, 'ashoka')[0]), alive('The Royal Hall', C)]; },

  truth: `<b>What happened about 261 BCE:</b> Samrat Ashoka conquered Kalinga. In his 13th rock edict he had the cost cut into stone: 150,000 people carried off, 100,000 killed, and many more who died afterwards. Such round figures are disputed. What followed is rarer in a king’s inscription: “Beloved-of-the-Gods”, as he calls himself, “feels deep remorse for having conquered the Kalingas.” After it the empire stopped growing by war, though he kept a large army. The battlefield is presumed, not proven, to lie by the Daya river near Dhauli. The walled city now called Sisupalgarh stood nearby, and people went on living in it after the war.`,
  ending(g) {
    if (g.over === 'victory') return ['Kalinga is taken', `The hall burned. ${g.stats[0].lost + g.stats[1].lost} men lay dead. Samrat Ashoka had his sorrow carved into rock, where it can still be read.`];
    return g.task.end === 'camp' ? ['The camp is lost', 'Kalinga’s soldiers stood among the tents, and the army of the Mauryas went home.'] : ['Samrat Ashoka is wounded and carried away', 'The men no longer saw the Samrat’s white umbrella, and they stopped fighting.'];
  },
};
