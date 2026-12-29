// Naiki Devi of Gujarat: Kasahrada (1178). Facts and sources: docs/campaigns.md, "Naiki Devi"; the ground: docs/places/kasahrada.md.
// What is new here: the enemy is thirsty. The thirst of his whole army grows, slowly while water can still be brought down the road from the north, fast once the narrow way is shut behind him.
// Whoever is thirsty rides slowly and strikes weakly; whoever of them reaches the river unhindered drinks, for all of them.
import { UNITS } from '../data.js';
import country from '../lands/kasahrada.js';
import { O, put, raise, mend, mine, clock, say, soldiers, lives, health, hero, hunt, station, alive, atLeast, until } from './kit.js';
import { many, far, begin, know, mapped, ping, near, go, spot, calm, groves } from './pratap_land.js';

const M = country.marks, at = (name, dx = 0, dy = 0) => spot(M[name][0] + dx, M[name][1] + dy);
const NARROW = at('Narrow'), REAR = at('Rear'), NORTH = at('North'), MIDDLE = at('Middle'), CAMP = at('Camp'), SEAT = at('Middle', -5, -6); // where Muhammad waits
export const WATER = country.river('West Banas').map(([x, y]) => spot(x, y)), HEAD = WATER[0]; // where the dry bed ends and the water begins
const DRINK = [HEAD, at('Village', 5, 0), at('Bend')]; // the three places they try
const CIRCLE = 11; // how far one can see that the king is there
const LORDS = [
  { type: 'kelhana', name: 'King Kelhana of Nadol', at: [56, 50], men: { rajput: 6 }, say: 'King Kelhana of Nadol sees the child on the elephant and lowers his lance. His riders are with the Rani.' },
  { type: 'kirtipala', name: 'Maharaja Kirtipala of Jalor', at: [31, 66], men: { rajput: 5, archer: 5 }, say: 'Maharaja Kirtipala of Jalor has seen his king. His men stand up and take their shields.' },
];
const HOST = [ // how the army of Ghor comes down the road
  { t: 45, men: { ghuridarcher: 8, ghuridlancer: 6 }, say: 'Dust in the narrow way. The first riders of Ghor are here, and they look for water.' },
  { t: 105, men: { muizz: 1, ghuridlancer: 20, ghuridarcher: 12 }, say: 'Sultan Muhammad of Ghor comes through the narrow way with the main body.' },
  { t: 165, men: { ghuridlancer: 14, ghuridarcher: 10 }, say: 'Their last column is in the narrow way.' },
];
const AFTER = [ // seconds after the last column
  { t: 130, men: { ghuridlancer: 14, ghuridarcher: 10 }, say: 'The reserve of Ghor comes down the road, fresh horsemen with full water-skins.' },
  { t: 270, men: { ghuridlancer: 16, ghuridarcher: 10 }, say: 'The guard of their camp has left the tents and comes to save the Sultan. It is the last of the army.' },
];
const IN = 195, PRESS = 262, BAND = 62, BANDS = 6; // when all are through; when they come on with everything; how often a band with full water-skins comes while the way is open, and how many
const LEFT = 9, NEED = { easy: 85, standard: 105, hard: 115 }, LATE = 230;

// How thirsty: 0 not much, 1 thirsty, 2 parched. Their numbers follow; after loading they are put right within a second.
const dry = {}, state = (d) => (d > 0.72 ? 2 : d > 0.45 ? 1 : 0);
const numbers = (type, n) => { if (!n) return UNITS[type]; const d = UNITS[type]; return (dry[type + n] ||= { ...d, name: d.hero ? d.name : `${d.name}, ${n > 1 ? 'parched' : 'thirsty'}`, speed: d.speed * [1, 0.85, 0.65][n], atk: d.atk * [1, 0.78, 0.55][n], cooldown: d.cooldown * [1, 1.12, 1.35][n] }); };
// Whoever has the child king before his eyes strikes harder.
const proud = {}, sees = (type) => (proud[type] ||= { ...UNITS[type], atk: UNITS[type].atk * 1.15, armor: (UNITS[type].armor || 0) + 1 });

export const kasahrada = {
  names: ['Chaulukyas', 'Ghurids'], flags: ['chaulukya', 'ghurid'], weather: 'haze', nobuild: true, notrain: true,
  village: { standard: { war: { tire: 1300 } }, guard: 0.6, most: 85, foe: 'The army of Ghor', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['horseman', 'rajput'], elephantpen: ['elephant'] } },
  land: country.with({
    wells: 0, woods: 'dry', starts: [M.Camp, M.Rear], soil: [1.05, 0.99, 0.9], grow: groves(country), trees: { edge: 0.1, hill: 0.16 },
    sights: [['well', 33.5, 62.5], ['cart', 53.5, 73.5], ['cow2', 55.1, 74.6], ['haystack', 28.5, 63.5], ['haystack', 30.5, 65.5], ['cow', 27.5, 66.5], ['cow3', 25.5, 63.5], ['peafan', 47.5, 78.5]],
  }),
  story: 'The king of Gujarat was dead, and the new king was his son <b>Mularaja</b>, a child. The child’s mother, <b>Rani Naiki Devi</b>, ruled Gujarat for him. From Ghazni came Muhammad of Ghor. He had crossed the desert and taken Nadol on his way. His men and horses were thirsty, and he believed that a child could not defend a kingdom. North of the Rani’s camp his road ran through a narrow way between Mount Abu and the hills. Behind the camp was the river, and there was no other water for so many. The lords of Nadol and Jalor waited with their riders. The lord of Abu lay hidden in the woods above the narrow way. Take the child up on the elephant, and let them see their king.',
  hint: 'Gather, build and train soldiers first. Show the child to both lords. Keep the enemy from the river, and close the narrow way when all are through.',

  setup(g) {
    begin(g, { came: 0, bands: 0, dry: 0.3, met: [0, 0], shut: 0, alone: 0, said: 0, next: 0 });
    for (const [k, x, y] of [['house', 28, 58], ['house', 32, 57], ['house', 27, 62], ['house', 30, 61], ['house', 24, 60], ['house', 25, 56], ['house', 24, 64], ['storehouse', 33, 64]]) calm(raise(g, k, 0, O + x, O + y)); // the village at the foot of the mountain
    for (const [x, y] of [[52, 72], [49, 75], [54, 69]]) calm(raise(g, 'camp', 0, O + x, O + y));
    const Q = put(g, 'naiki', 0, CAMP.x, CAMP.y)[0]; Q.umbrella = true; // the umbrella is the king's
    put(g, 'spearman', 0, CAMP.x - 5, CAMP.y - 6, 10, 5); put(g, 'swordsman', 0, CAMP.x - 1, CAMP.y - 6, 5, 3); put(g, 'archer', 0, CAMP.x - 3, CAMP.y - 3, 10, 5); put(g, 'elephant', 0, CAMP.x + 3, CAMP.y - 3, 2, 2); put(g, 'warelephant', 0, CAMP.x - 3, CAMP.y + 1, 1);
    LORDS.forEach((l, k) => { calm(raise(g, 'camp', 0, O + l.at[0] + 2, O + l.at[1] + 1)); const own = put(g, l.type, 0, O + l.at[0], O + l.at[1] - 1); for (const [type, n] of Object.entries(l.men)) own.push(...put(g, type, 0, O + l.at[0], O + l.at[1] + 1 + (type === 'archer' ? 2 : 0), n, 4)); for (const u of station(own)) u.lord = k; });
    know(g, country.open); mapped(g); for (const p of g.players) p.popCap = 90;
  },
  rings(g) { const Q = mine(g, 0, 'naiki').find(lives), T = g.task; return [...(Q ? [{ x: Q.x, y: Q.y, r: CIRCLE }] : []), ...LORDS.flatMap((l, k) => (T.met[k] ? [] : [{ x: O + l.at[0], y: O + l.at[1], r: 3, name: ['Lord of Nadol', 'Lord of Jalor'][k] }])), ...(T.came && !T.shut ? [{ x: NARROW.x, y: NARROW.y, r: 4, name: 'Narrow way' }] : [])]; },

  judge(g) {
    const T = g.task, Q = hero(g, 'naiki', 'Rani Naiki Devi'), G = mine(g, 1, 'muizz')[0], dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'The lords of Nadol and Jalor wait to see their king. Take the elephant to them before the dust comes nearer.'); }

    // the lords join when they have seen the child, or late, by themselves
    LORDS.forEach((l, k) => {
      if (T.met[k]) return; const own = soldiers(g, 0).filter((u) => u.lord === k), seen = Q && own.some((u) => far(u, Q) < CIRCLE);
      if (seen || g.time > LATE || own.some((u) => g.time - (u.lastHit || -99) < 2)) { T.met[k] = 1; say(g, seen ? l.say : `${l.name} never saw the king. The enemy is here, so he fights all the same.`, !seen); if (!seen) for (const u of own) if (!u.def.hero) u.hp = Math.round(u.hp * 0.75); return; }
      for (const u of own) if (u.order && far(u, u.post) > 1.5 && (u.order.t !== 'move' || far(u.order, u.post) > 2)) { g.cmdMove([u], u.post.x, u.post.y, false); if (!T.wait && g.time > 6) { T.wait = 1; say(g, `${l.name} does not move until he has seen the king with his own eyes.`, true); } }
    });

    // the army of Ghor on the road
    const h = HOST[T.came], from = T.shut ? REAR : NORTH;
    if (h && g.time > h.t) { for (const [type, n] of Object.entries(h.men)) for (const u of put(g, type, 1, from.x, from.y, type === 'muizz' ? 1 : many(g, T.shut ? n * 1.4 : T.came ? n * ({ standard: 0.8, hard: 0.76 }[g.difficulty] || 1) : n), 4)) { if (!T.came) u.van = 1; if (T.shut) { u.back = 1; g.cmdMove([u], NARROW.x, NARROW.y, true); } } T.came++; if (T.came === HOST.length) T.all = g.time; say(g, h.say, true); ping(g, REAR); }
    if (!T.shut && T.came === HOST.length && g.time > IN + BAND * (T.bands + 1) && T.bands < BANDS) { T.bands++; put(g, 'ghuridlancer', 1, NORTH.x, NORTH.y, many(g, 6), 4); put(g, 'ghuridarcher', 1, NORTH.x, NORTH.y, many(g, 4), 4); T.dry = Math.max(0.1, T.dry - 0.2); say(g, 'More riders with full water-skins come down the road from the north. The narrow way is still open!', true); ping(g, REAR); }
    if (T.said === 1 && g.time > IN) { T.said = 2; if (!T.shut) { say(g, 'Their whole army is through the narrow way. Now the lord of Abu can close it behind them!'); ping(g, NARROW); } }

    // behind the last column come the reserve and then the guard of their camp; nothing is over before they are on the field
    const M = AFTER[T.more || 0]; if (M && T.all && g.time > T.all + M.t) { T.more = (T.more || 0) + 1; for (const [type, n] of Object.entries(M.men)) for (const u of put(g, type, 1, from.x, from.y, many(g, n), 5)) if (T.shut) { u.back = 1; g.cmdMove([u], NARROW.x, NARROW.y, true); } say(g, M.say, true); ping(g, from); }
    const last = T.all && (T.more || 0) >= AFTER.length ? T.all + AFTER[AFTER.length - 1].t : 0;

    // thirst
    const foes = soldiers(g, 1), wet = foes.filter((u) => WATER.some((w) => far(w, u) < 3.4) && !near(g, 0, u, 4).length), lock = mine(g, 0).some((u) => u.lock && lives(u)), was = state(T.dry);
    if (T.came) T.dry = Math.max(0, Math.min(1, T.dry + dt * (T.full && lock ? 1 / NEED[g.difficulty] : 1 / 700) - dt * Math.min(12, wet.length) * 0.003));
    if (wet.length > 2 && g.time > T.next) { T.next = g.time + 20; say(g, 'They are drinking at the river! Drive them from the bank.', true); ping(g, wet[0]); }
    const n = state(T.dry); if (n > was) say(g, n > 1 ? 'They are so thirsty that some can hardly stay on their horses. Now, forward!' : 'Thirst makes them weak. Their horses hang their heads.');
    for (const u of foes) { const d = numbers(u.type, n); if (u.def !== d) u.def = d; }
    for (const u of soldiers(g, 0)) { const d = Q && u !== Q && far(u, Q) < CIRCLE ? sees(u.type) : UNITS[u.type]; if (u.def !== d) u.def = d; }
    if (T.shut && !lock && !T.broke) { T.broke = 1; say(g, 'The men of Abu are beaten, and the narrow way is open again.', true); }

    // what they do: the first riders feel their way to the river; when all are there everybody goes for the water; some turn back to break the bolt
    const press = T.press ||= T.came === HOST.length && (T.dry > 0.6 || g.time > PRESS) ? 1 : 0, weak = DRINK.map((w) => near(g, 0, w, 8).length), aim = DRINK[weak.indexOf(Math.min(...weak))];
    if (T.shut && lock) { const back = foes.filter((u) => u.back); if (g.time > T.shut + 30 && back.length < 3 && !T.sent) { T.sent = 1; for (const u of foes.filter((q) => q !== G).sort((a, b) => far(a, NARROW) - far(b, NARROW)).slice(0, many(g, 7))) { u.back = 1; g.cmdMove([u], NARROW.x, NARROW.y, true); } } }
    for (const u of foes) {
      if (u === G || u.back) continue;
      if (!u.order || (u.order.t === 'move' && press && !u.pressed)) { u.pressed = press; const to = press || u.van ? aim : SEAT; if (far(u, to) > (to === SEAT ? 6 : 3.5)) g.cmdMove([u], to.x + (u.id % 5) - 2, to.y + (u.id % 3) - 1, true); else if (press && T.dry < 0.12) hunt(g, [u]); }
    }
    hunt(g, foes.filter((u) => u.back && !u.order));
    if (G && !G.fled) { // he stays behind his men until he must; pressed, he goes back to them and is bound up. Once they are parched nobody has the strength to shield him any more
      if (n > 1) hunt(g, [G]); else if (G.hp < G.maxHp * 0.6 && !G.back) { G.back = 1; say(g, 'His guard leads Sultan Muhammad of Ghor out of the fight. Beat more of his men first.', true); }
      if (n > 1) G.back = 0; else if (G.back) { const to = far(G, SEAT) < 7 && near(g, 0, G, 6).length ? (T.shut ? at('Rear', 2, 12) : REAR) : SEAT; go(g, [G], to); if (!near(g, 0, G, 6).length) G.hp = Math.min(G.maxHp, G.hp + G.maxHp * 0.015 * dt); if (G.hp > G.maxHp * 0.9) G.back = 0; const by = near(g, 0, G, 7)[0]; if (by) for (const u of foes.filter((q) => q !== G && !q.back && far(q, G) < 14)) if (!u.order || u.order.t === 'move') g.cmdAttack([u], by); }
      else if (near(g, 0, G, 6).length) hunt(g, [G]); else if (far(G, SEAT) > 4 && !G.order) g.cmdMove([G], SEAT.x, SEAT.y, true);
    }

    // decided?
    const done = (end, over) => { T.end = end; g.over = over; };
    const own = soldiers(g, 0), all = own.filter((u) => u.lord === undefined || T.met[u.lord]);
    T.most = Math.max(T.most || 0, foes.length); T.fell = (T.fell || 0) + Math.max(0, (T.had || 0) - foes.length); T.had = foes.length;
    const river = DRINK.every((w) => !near(g, 0, w, 9).length) && wet.length > 4; T.alone = river ? T.alone + dt : 0;
    if (!Q) return done('queen', 'defeat');
    if (all.length < 5) return done('army', 'defeat');
    if (T.alone > 30) return done('water', 'defeat');
    // his men shield him until all of them have come and most are beaten; then he can be wounded, and it is over when his last men are beaten too
    const shield = G && !T.down && (!last || g.time < last + 60 || foes.length > (foes.length + T.fell) * 0.4);
    if (shield && (G.fled || G.hp < G.maxHp * 0.5)) { G.fled = false; G.hp = G.maxHp * 0.5; if (!T.saved) { T.saved = 1; say(g, T.all ? 'His guard closes around Sultan Muhammad of Ghor. Beat more of his men first.' : 'His guard closes around Sultan Muhammad of Ghor, and his last column is still coming!', true); ping(g, G); } }
    T.shield = shield; if (G) G.behind = shield && G.hp <= G.maxHp * 0.51;
    if (G && G.fled && !T.down) { T.down = g.time; say(g, 'Sultan Muhammad of Ghor is wounded and cannot fight any more. Now beat his last men!'); for (const u of foes) u.back = 0; hunt(g, foes.filter((u) => u !== G)); }
    if (T.down && G) go(g, [G], T.shut ? at('Rear', 2, 12) : REAR);
    if (last && g.time > last + 60 && foes.length <= (T.down ? LEFT : 5)) return done(T.down ? 'wounded' : 'broken', 'victory');
  },

  acts(g) { const T = g.task; return !T.shut && T.came ? [{ key: 'shut', label: 'Close the narrow way' }] : []; },
  act(g, key) {
    const T = g.task; if (key !== 'shut' || T.shut || !T.came) return;
    T.shut = g.time; T.full = T.came === HOST.length ? 1 : 0; const H = at('Hide', 2, -2);
    for (const [type, n] of [['dharavarsha', 1], ['bhil', 9], ['spearman', 9]]) for (const u of put(g, type, 0, NARROW.x - 1, NARROW.y - 1 + (type === 'bhil' ? 2 : 0), n, 5)) { u.lock = 1; u.firm = 1; }
    say(g, T.came === HOST.length ? 'A drum on the mountain! King Dharavarsha of Abu closes the narrow way. Now nobody can bring them water.' : 'King Dharavarsha closes the way too early. Some are still outside, and they will attack him from behind.', T.came < HOST.length); ping(g, NARROW); ping(g, H);
  },

  tasks(g) {
    const T = g.task, Q = mine(g, 0, 'naiki')[0], G = mine(g, 1, 'muizz')[0], out = [], lock = mine(g, 0).some((u) => u.lock && lives(u));
    LORDS.forEach((l, k) => { if (!T.met[k]) out.push(`Lead Rani Naiki Devi with the child king to ${l.name}`); });
    if (T.came) out.push({ text: 'Their thirst', bar: T.dry });
    if (!T.came) out.push(`They will be here in ${clock(Math.max(0, HOST[0].t - g.time))}`); else if (!T.shut) out.push(T.came < HOST.length || g.time < IN ? 'Let them all come through the narrow way' : { text: 'Close the narrow way behind them', bad: true }); else out.push(lock ? 'King Dharavarsha holds the narrow way' : { text: 'The narrow way is open again', bad: true });
    out.push('Keep them from the river', T.down ? { text: `Sultan Muhammad of Ghor is wounded. Beat his last men: ${soldiers(g, 1).length} left`, bad: soldiers(g, 1).length > LEFT } : G ? `Wound Sultan Muhammad of Ghor${health(G)}${!T.all ? '. His last column is still to come' : T.shield ? `. First beat more of his men: ${soldiers(g, 1).length} left` : ''}` : 'Beat the army of Ghor', `Keep Rani Naiki Devi and the child safe${health(Q)}`);
    return out;
  },
  risks: (g) => { const T = g.task, n = soldiers(g, 0).filter((u) => u.lord === undefined || T.met[u.lord]).length; return [T.alone > 0 && { text: `They drink: ${Math.ceil(Math.max(0, 30 - T.alone))} left`, bad: true, more: true }, alive('Rani Naiki Devi', mine(g, 0, 'naiki')[0]), atLeast(n, 5, true), !T.came && until('They come', HOST[0].t - g.time)]; },

  truth: '<b>What happened in 1178:</b> The army of Ghor was beaten so badly that Muhammad never again came by this road. That is sure: the writers of his own side say it. An inscription of the Chauhans praises Kirtipala for beating the Turks at Kasahrada, and one of the next king says that even a woman could defeat them. It is also sure that the king was a child. Whether his mother led the battle herself we do not know. The tale of the queen with her son in her lap was written down more than a century later. So was the tale that the lord of Abu let the enemy into a pass and closed it behind him. But she ruled for her son, and somebody had to decide. Some historians place the battle a little later, under his brother Bhima, because the writers of Ghor name him. Mularaja died soon afterwards, still young, and what became of her nobody has written down. Muhammad turned north instead, to the Punjab, and from there to Tarain. In 1197 his general Aybak won a battle near the same place and plundered the capital of Gujarat.',
  ending(g) {
    const e = g.task.end;
    if (g.over === 'victory') return e === 'wounded' ? ['He turns back', 'Sultan Muhammad of Ghor was wounded, and his men carried him north. “Is it over?” asked the child on the elephant.'] : ['The army of Ghor is broken', 'What was left of it rode north, back into the dry land it had come from.'];
    return e === 'water' ? ['They have the river', 'Their horses drank, and with the water their strength came back. The road to the capital was open.'] : e === 'army' ? ['The army is beaten', 'There was nobody left to stand between them and the river.'] : ['The elephant turns away', 'Rani Naiki Devi and the child were led out of the battle, and when the army no longer saw its king, it scattered.'];
  },
};
