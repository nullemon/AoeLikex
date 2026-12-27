// The campaign of Ashoka. Facts and sources: docs/eras.md and docs/campaigns.md.
import { O, put, raise, mend, mine, alive, hero, health, clock } from './kit.js';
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
const SALLY = 200; // seconds between the sallies of the garrison

// how strong the city is. A siege is hard enough by itself, so Hard adds less here, and its sallies are no bigger than on Standard
const SIEGE = { easy: 0.65, standard: 1, hard: 1.1 };

export const kalinga = {
  quiet: true, names: ['Maurya', 'Kalinga'], flags: ['maurya', 'kalinga'], weather: 'fair', land: LAND, // the season is not known; armies marched after the rains
  story: 'The empire of the Mauryas reached from the Hindu Kush to the Bay of Bengal, but the coast of <b>Kalinga</b> had kept its freedom. <b>Samrat Ashoka</b> had come to take it, in the eighth year of his reign. The army camped by the Daya river. Behind the wall on the far bank, a whole people was waiting for him. No writer of the time says where the battle was. This is the land around Dhauli, where the Samrat’s words were later cut into the rock, and the old city whose walls still stand near it.',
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
    const camp = g.ents.find((e) => !e.dead && e.owner === 0 && e.type === 'town'), hall = g.ents.find((e) => !e.dead && e.owner === 1 && e.type === 'town');
    const garrison = mine(g, 1).filter((u) => u.type !== 'villager' && !u.fled);
    if (!T.met && g.time > 4) { T.met = 1; say('Kalinga lies across the river, at the upper right. Every side has two gates, and those near the camp are guarded.'); }
    if (!T.wise && g.time > 25) { T.wise = 1; say('The city is stronger than this army. Let the villagers gather first, and train elephants for the gates.'); }
    if (!T.stay && g.time > T.sallyAt - 60) { T.stay = 1; say('Dust before the gates of the city. They will come against the camp too. Leave some soldiers there when the army marches.', true); }
    if (T.met === 1 && mine(g, 0).some((u) => into(u, 6))) { T.met = 2; say('The gates are shut and guarded. Break one where the guard is thin: elephants and swordsmen are best at it.'); }
    if (T.met === 2 && mine(g, 0).some((u) => into(u))) { T.met = 3; say('Your men are inside the walls. There are no rows of soldiers here, only streets and people.'); }

    // new men for the city, from each building that still stands
    if (g.time > T.raiseAt) {
      T.raiseAt = g.time + 30 / hard;
      if (garrison.length < 30 * hard) for (const b of g.ents.filter((e) => !e.dead && e.owner === 1 && MUSTER[e.type])) {
        const kinds = MUSTER[b.type];
        if (b.type !== 'barracks' && T.raised % 3 !== { range: 0, stable: 1, elephantpen: 2 }[b.type]) continue;
        const u = g.spawn(b, kinds[Math.floor(T.raised / (b.type === 'barracks' ? 1 : 3)) % kinds.length]);
        u.post = { x: X + 8 + g.rnd() * 14, y: Y + 17 + g.rnd() * 5 };
      }
      T.raised++;
    }
    // a sally against the camp
    if (g.time > T.sallyAt && camp) {
      T.sallyAt = g.time + SALLY; T.sallies++;
      const go = garrison.filter((u) => u.post && !u.def.hero && (!u.order || u.order.t === 'move')).sort((a, b) => b.id - a.id).slice(0, Math.round((5 + 2 * Math.min(3, T.sallies)) * Math.min(1, hard)));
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
    mend(g);
    const king = hero(g, 'ashoka', 'Samrat Ashoka');
    if (!king) { T.end = 'king'; g.over = 'defeat'; } else if (!camp) { T.end = 'camp'; g.over = 'defeat'; } else if (!hall) { T.fell = g.time; g.events.push({ type: 'tour', places: [{ x: X + HALL[0] + 2, y: Y + HALL[1] + 2 }], stay: true }); for (const e of g.ents) if (!e.dead && e.owner === 1) { e.fled = true; e.order = null; e.path = null; if (e.kind === 'building') e.cooldown = 1e9; } for (const u of mine(g, 0)) { u.order = null; u.path = null; } }
  },

  tasks(g) {
    if (g.task.fell) return [`The dead on both sides: ${g.stats[0].lost + g.stats[1].lost}`];
    const hall = g.ents.find((e) => !e.dead && e.owner === 1 && e.type === 'town'), king = mine(g, 0, 'ashoka')[0];
    return [
      `Bring down the Royal Hall of Kalinga${hall && hall.hp < hall.maxHp ? ` (${Math.ceil((hall.hp / hall.maxHp) * 100)}%)` : ''}`,
      `Keep Samrat Ashoka safe${health(king)}`,
      ...(g.time > 170 ? [`They come out against the camp in ${clock(Math.max(0, g.task.sallyAt - g.time))}`] : []),
      `The dead on both sides: ${g.stats[0].lost + g.stats[1].lost}`,
    ];
  },
  risks: (g) => { const C = g.ents.find((e) => !e.dead && e.owner === 0 && e.type === 'town'); return [alive('Samrat Ashoka', mine(g, 0, 'ashoka')[0]), alive('The Royal Hall', C)]; },

  truth: `<b>What happened about 261 BCE:</b> Samrat Ashoka conquered Kalinga. In his 13th rock edict he had the cost cut into stone: 150,000 people carried off, 100,000 killed, and many more who died afterwards. Such round figures are disputed. What followed is rarer in a king’s inscription: “Beloved-of-the-Gods”, as he calls himself, “feels deep remorse for having conquered the Kalingas.” After it the empire stopped growing by war, though he kept a large army. The battlefield is presumed, not proven, to lie by the Daya river near Dhauli. The walled city now called Sisupalgarh stood nearby, and people went on living in it after the war.`,
  ending(g) {
    if (g.over === 'victory') return ['Kalinga is taken', `The hall burned. ${g.stats[0].lost + g.stats[1].lost} men lay dead. Samrat Ashoka had his sorrow carved into rock, where it can still be read.`];
    return g.task.end === 'camp' ? ['The camp is lost', 'Kalinga’s soldiers stood among the tents, and the army of the Mauryas went home.'] : ['Samrat Ashoka is wounded and carried away', 'The men no longer saw the Samrat’s white umbrella, and they stopped fighting.'];
  },
};
