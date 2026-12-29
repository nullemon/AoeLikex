// Shivaji Maharaj, The Far Roads: Vellore, May 1677 to summer 1678. A long siege: feed the camp, raise two small forts with guns on the hills, let no grain into the town. Facts and sources: docs/campaigns.md, section 16; the ground: docs/places/vellore.md.
// The only battle of this campaign with fields and building. What may be built: builds. The ditch cannot be crossed, and nobody shoots at a temple: the guns aim at walls and storehouses.
import { UNITS, BUILDINGS } from '../data.js';
import { O, put, raise, clear, mend, mine, clock, say, soldiers, hero, leave, alive, fort } from './kit.js';
import { far, know, ping, go, near, calm } from './pratap_land.js';
import { begin, tiles, tough, homes, march } from './shivaji_land.js';
import country from '../lands/vellore.js';

const M = country.marks, CAMP = tiles(M.Camp), SOUTH = tiles(M.South), NORTH = tiles(M.North), X0 = 15, X1 = 32, Y0 = 57, Y1 = 74, GATE = tiles([X1 + 5.5, 66]), YARD = tiles([24, 66]);
const HILLS = [{ name: 'Sajra', ...tiles(M.Sajra) }, { name: 'Gojra', ...tiles(M.Gojra) }], TOP = 7.5, TOWERS = 3, GUNS = 2; // how near the middle of a hill counts; towers that make a fort; guns that find room in it
const FORCE = { easy: 0.6, standard: 1, hard: 2.45 }, lot = (g, n) => Math.max(1, Math.round(n * FORCE[g.difficulty]));
const DAY = 70, NIGHT = 32, MONTH = 45, LAST = 20, EATS = { easy: 0.075, standard: 0.105, hard: 0.118 }; // seconds; after how many months the king calls his men away; food a second for each of your people
const WANT = 1 / 1700, SHOT = 1 / 1050, SMUGGLED = 0.035; // how fast the fort runs out of everything by itself, for each gun on the hills, and what one bearer brings
const CART = { food: 70, stone: 80, wood: 40 }, EVERY = 72, HUNGER = 70, FIELDS = [[-12, -3], [-8, -7], [-12, -7], [8, -6], [12, -4], [-8, -11]]; // tiles to the right and down, from the camp
const ROAD = country.road('jinji'), PATH = [...country.road('north').slice(0, -1), [X1 + 5.5, 66]];
const at = (d, s) => ({ x: CAMP.x + (s + d) / 2 * 1.4, y: CAMP.y + (s - d) / 2 * 1.4 }), dark = (t) => { const s = t % (DAY + NIGHT) - DAY; return s < 0 ? 0 : Math.min(1, s / 5, (NIGHT - s) / 5); };
const nearest = (u, list) => list.reduce((b, v) => (!b || far(u, v) < far(u, b) ? v : b), null), works = (g, h, built) => g.active.filter((e) => e.type === 'tower' && e.owner === 0 && !e.dead && !!e.built === built && far(e, h) < TOP);
const UNDER = { ...BUILDINGS.tower.cost };
const month = (g) => (g.difficulty === 'easy' ? 60 : g.difficulty === 'hard' ? 62 : MONTH); // on Easy the king waits longer: twenty longer months
const BALL = { ...UNITS.cannon, atk: 13, bonus: { building: 3 }, splash: 0.7 }, OURS = { ...UNITS.cannon, atk: 0, splash: 0 };

export const vellore = {
  places: { CAMP, HILLS, GATE, NORTH, SOUTH, TOP }, // for the practice players
  names: ['Marathas', 'Bijapur'], flags: ['maratha', 'bijapur'], notrain: true, builds: ['farm', 'storehouse', 'tower', 'house', 'barracks', 'range', 'market'], weather: 'fair',
  land: country.with({ starts: [M.Camp, M.Fort], keep: (x, y) => (Math.hypot(x - M.Camp[0], y - M.Camp[1]) > 12 && Math.hypot(x - 24, y - 66) > 19) || (x > X0 - 6 && x < X1 + 6 && y > Y0 - 6 && y < Y1 + 6) || (x >= X1 && x < X1 + 11 && y > 60 && y < 72) }), // wells, cattle and old trees only round the camp and outside the ditch, never in the fort or on the way to its gate
  story: "<b>Narahari Rudra</b> was an officer of Chhatrapati Shivaji Maharaj, and he was very far from home. The great fort of Jinji had opened its gates, and the Maharaj rode on. He left Narahari Rudra the hard one. Vellore stood behind a wide ditch full of deep water, with crocodiles in it, so people said. Abdullah Khan did not mean to give it up. But there were two hills beside it, and from there guns could reach the fort. Build there, and feed the camp. It would take more than a year.",
  hint: "Do not try the ditch; feed the camp and raise two gun forts on the hills.",
  truth: "<b>What happened at Vellore:</b> the siege lasted about fourteen months. Chhatrapati Shivaji Maharaj left after a few weeks, and about 7,000 men stayed. Guns stood on two hills, named Sajra and Gojra. Abdullah Khan, an officer of African descent, had some 2,300 men at first. Hunger and sickness left him 300, and the few men sent to help him were beaten on the road. He gave up in July or August 1678 for a promise of money and land. The English at Madras wrote that only half of the money was paid, and that he left. English merchants praised his courage, and wrote how the war stripped the country of its money. In 1689 the Maharaj’s son Rajaram Maharaj found refuge in Jinji, and the fort held out until 1698. The farms in our battle are invented.",

  village: { standard: { war: { men: 4, part: 0.11, more: 0.3, most: 18, camp: 0.17, tire: 1100 } }, guard: 0.6, keep: ['cannon', 'villager'], villagers: 6, folk: [], most: 90, comes: 'The siege begins', near: 'The army of Jinji is ready to go up to the fort. It will not be long.', here: 'The siege begins.', res: { food: 900, wood: 500, stone: 260, iron: 200 }, hard: { res: { food: 4000, wood: 600, stone: 300, iron: 200 } }, raises: { town: ['villager'], barracks: ['mavala', 'pattabaz'], range: ['archer'] } },

  setup(g) {
    begin(g, { left: 1, guns: [0, 0], load: 0, theirs: 0, night: 0, hunger: 0, cart: 12 }); know(g, (x, y) => country.open(x, y) / 2); Object.assign(g.players[0].res, { food: { easy: 700, standard: 600, hard: 380 }[g.difficulty], wood: 330, stone: 260 });
    clear(g, (e) => far(e, CAMP) < 7 || HILLS.some((h) => far(e, h) < TOP) || far(e, GATE) < 9 || FIELDS.some((f) => far(e, at(...f)) < 3.2));
    fort(g, { x0: O + X0, y0: O + Y0, x1: O + X1, y1: O + Y1, owner: 1, gates: [['e', 7]] }); for (const e of g.active) if (e.kind === 'building') { calm(e); e.seen = true; }
    homes(g, [['town', 18, 64], ['storehouse', 24, 59], ['storehouse', 27, 59], ['house', 17, 71], ['house', 21, 71], ['house', 24, 71], ['cistern', 19, 60]], 1);
    const store = raise(g, 'storehouse', 0, Math.round(CAMP.x) - 1, Math.round(CAMP.y) - 1); g.task.store = store.id; for (const [x, y] of [[-6, 1], [-3, 5], [3, 4], [5, -1], [1, -6]]) calm(raise(g, 'camp', 0, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y));
    const fields = FIELDS.map((f) => { const p = at(...f); return raise(g, 'farm', 0, Math.round(p.x) - 1, Math.round(p.y) - 1); }).filter(Boolean), rock = tiles(country.at(12.9112, 79.1412)); let n = 0; for (let r = 0; r < 9 && n < 9; r++) for (let j = -r; j <= r && n < 9; j++) for (let i = -r; i <= r && n < 9; i++) if (Math.max(Math.abs(i), Math.abs(j)) === r && g.map.areaFree(Math.floor(rock.x) + i, Math.floor(rock.y) + j, 1) && country.open(rock.x + i - O, rock.y + j - O) < 0) { g.addNode('stone', Math.floor(rock.x) + i, Math.floor(rock.y) + j); n++; }
    put(g, 'narahari', 0, CAMP.x + 2, CAMP.y + 1); put(g, 'mavala', 0, CAMP.x - 3, CAMP.y - 7, 22, 6); put(g, 'archer', 0, CAMP.x + 4, CAMP.y - 6, 10, 5); put(g, 'marathahorse', 0, CAMP.x - 8, CAMP.y - 3, 10, 5); put(g, 'cannon', 0, CAMP.x + 8, CAMP.y + 2, 4, 2);
    const folk = put(g, 'villager', 0, CAMP.x, CAMP.y + 2, 18, 6); fields.forEach((f, k) => g.cmdGather([folk[k]], f));
    put(g, 'abdullahkhan', 1, YARD.x, YARD.y); put(g, 'guardsman', 1, YARD.x + 3, YARD.y, 6, 2); put(g, 'matchlockman', 1, YARD.x + 5, YARD.y - 4, 6, 2); for (const u of mine(g, 1)) { u.fled = true; u.town = 1; }
  },
  night: (g) => dark(g.time) * 0.8,

  judge(g) {
    tough(g, 1.05); mend(g); const T = g.task, P = g.players[0], R = P.res, N = hero(g, 'narahari', 'Narahari Rudra'), us = soldiers(g, 0).filter((u) => !u.def.unarmed), folk = mine(g, 0, 'villager'), foes = soldiers(g, 1).filter((u) => !u.def.unarmed), dt = g.time - (T.at ?? g.time); T.at = g.time; P.popCap = 90;
    const once = (key, text, bad) => { if (!(T.told ??= {})[key]) { T.told[key] = 1; say(g, text, bad); } }, end = (why) => { T.end = why; g.over = 'defeat'; }, store = g.byId.get(T.store);
    if (!N) return end('hero'); if (!store || store.dead) return end('store'); if (g.time > 3) once('start', "Chhatrapati Shivaji Maharaj has gone south. The siege is Narahari Rudra’s now."); if (g.time > 9) { const rest = folk.filter((u) => !u.order).length; if (rest > 2) once('rest', `${rest} villagers stand idle beside the tents. First let them sow four more rice fields, then fetch stone and wood.`); else T.told.rest = 1; }
    if (g.time > 22) once('day', 'By day the fort sees every tower that is being built on the hills, and its cannon break it in a few seconds. Build by night! Everything can be made ready until then.', true);
    for (const u of mine(g, 1)) if (u.town) { u.scanT = 3; if (!T.won) u.order = { t: 'wait', left: 1.6 }; }
    if (T.won) { for (const u of mine(g, 1)) if (u.town) { if (far(u, GATE) < 40 && !u.outside) { const q = g.map.nearestPassable(Math.floor(GATE.x + u.id % 3), Math.floor(GATE.y + (u.id >> 2) % 3)); if (q) { u.x = q[0] + 0.5; u.y = q[1] + 0.5; } u.outside = 1; u.path = null; u.order = null; } go(g, [u], NORTH); } if (g.time > T.won + 9) g.over = 'victory'; return; }

    // ---- the camp eats
    R.food = Math.max(0, R.food - (us.length + folk.length) * EATS[g.difficulty] * dt); if (g.time > 30 && R.food < 80 && R.food > 0 && !(g.time < T.ten)) { T.ten = g.time + 120; say(g, 'Grain for ten days. Where are the carts?', true); }
    if (R.food < 1) { T.hunger += dt; once('hungry' + Math.floor(g.time / 60), 'There is nothing left to eat. Men are leaving!', true); T.go = (T.go || 0) + dt; if (T.go > 4) { T.go = 0; const u = us.filter((v) => v !== N && v.type !== 'cannon').pop(); if (u) leave(g, u); } } else T.hunger = Math.max(0, T.hunger - dt / 2);
    if (T.hunger > HUNGER || us.length < 5) return end('hunger'); if (g.time > LAST * month(g) && !T.asks) return end('long');

    // ---- the carts from Jinji
    if (g.time > T.cart) { T.cart += EVERY; put(g, 'jinjicart', 0, SOUTH.x, SOUTH.y); }
    for (const u of mine(g, 0, 'jinjicart')) {
      if (far(u, CAMP) < 6) { leave(g, u); for (const k in CART) R[k] += CART[k]; put(g, 'mavala', 0, u.x, u.y, 2, 2); if (!us.some((v) => v.type === 'cannon')) { put(g, 'cannon', 0, u.x, u.y); say(g, 'Jinji sends a gun in place of those we have lost.'); } once('cart', 'The first cart from Jinji: rice, stone and two more men.'); continue; }
      const bad = foes.some((v) => far(v, u) < 3), ours = us.some((v) => far(v, u) < 5); u.lost = bad && !ours ? (u.lost || 0) + dt : 0; if (u.lost > 4) { leave(g, u); ping(g, u); say(g, 'They have taken a cart!', true); continue; } if (bad) { g.cmdStop([u]); } else march(g, [u], ROAD, false);
    }

    // ---- the two forts on the hills, and the guns in them
    let guns = 0; HILLS.forEach((h, k) => {
      const n = works(g, h, true).length, C = us.filter((u) => u.type === 'cannon' && far(u, h) < TOP && (!u.order || u.order.t === 'wait')).length; if (n) once('tower' + k, k ? 'The first tower on Gojra stands. They have seen it too.' : 'The first tower on Sajra stands. They have seen it too.');
      if (C && n < TOWERS) once('bare' + k, 'The gun needs three towers around it before it can fire.'); const was = T.guns[k]; T.guns[k] = n >= TOWERS ? Math.min(GUNS, C) : 0; guns += T.guns[k]; if (!was && T.guns[k]) once('gun' + k, k ? 'Gojra has its first gun. Now we can see into the fort.' : 'Sajra has its first gun. It fires at their storehouses by itself: leave it on the hill.');
    });
    const day = !dark(g.time); for (const id in T.sites ||= {}) { const e = g.byId.get(+id); if (e && !e.dead) { if (e.built) delete T.sites[id]; continue; } delete T.sites[id]; if (day) { for (const k in UNDER) R[k] += UNDER[k]; if (!(g.time < T.broke + 25)) { T.broke = g.time; say(g, 'By day they shoot at whoever builds on the hills. Build by night! The wood and stone were saved.', true, HILLS[T.guns[0] ? 1 : 0]); } } } // what falls while it is being built costs only the time
    for (const h of HILLS) for (const e of works(g, h, false)) { T.sites[e.id] = 1; if (day) once('dawn', 'It is day: they can see the building place on the hill, and fire at it.', true); }
    if (!day) once('dark', 'It is dark, and their gunners see nothing. Now the towers on the hills!'); T.load -= dt; if (guns && T.load <= 0) { T.load = 6 / guns; const k = T.guns[0] && (!T.guns[1] || T.turn) ? 0 : 1; T.turn = !T.turn; const c = us.find((u) => u.type === 'cannon' && far(u, HILLS[k]) < TOP); if (c) g.shoot(c, { x: O + X0 + 3 + g.time * 7 % 13, y: O + Y0 + 2 + g.time * 3 % 5, id: -1 }, OURS); }
    T.left = Math.max(0, T.left - dt * (WANT + guns * SHOT)); if (T.left < 0.55) once('fever', 'A deserter says there is fever inside, and no word from Bijapur.');
    if (day) { T.theirs -= dt; const all = HILLS.flatMap((h) => [...works(g, h, false), ...works(g, h, true)]); if (all.length && T.theirs <= 0) { T.theirs = { easy: 12, standard: 9, hard: 6 }[g.difficulty] * (1 + guns * 0.6); const t = all[Math.floor(g.time) % all.length]; g.shoot({ x: O + X1 - 2, y: O + Y0 + 4, kind: 'building', owner: 1, id: -1 }, t, BALL); } }
    T.arrow = (T.arrow || 0) - dt; const bold = nearest(GATE, us.concat(folk).filter((u) => far(u, GATE) < 10)); if (bold && T.arrow <= 0) { T.arrow = 1.2; g.shoot({ x: GATE.x - 6, y: GATE.y, kind: 'building', owner: 1, id: -1 }, bold, UNITS.matchlockman); once('gate', 'Do not go near the gate! They shoot from the wall.', true); }

    // ---- the nights: men come out, and grain goes in
    const round = Math.floor(g.time / (DAY + NIGHT)), late = !day;
    if (late && round >= T.night && T.left > 0) {
      T.night = round + 1; const n = lot(g, Math.min(g.difficulty === 'hard' ? 20 : 13, 5 + round * 2) * (0.55 + 0.45 * T.left)), seen = HILLS.map((h) => works(g, h, true).length + works(g, h, false).length), aim = round % 3 === 1 && Math.max(...seen) ? (seen[1] > seen[0] ? 'gojra' : 'sajra') : round % 3 === 2 ? 'store' : 'fields';
      say(g, aim === 'fields' ? 'They are coming out by night! Guard the fields!' : aim === 'store' ? 'They are coming out by night! They want the storehouse!' : 'They are coming out by night! They want the towers on the hill!', true); ping(g, GATE);
      for (const [type, m] of [['swordsman', Math.ceil(n * 0.45)], ['spearman', Math.floor(n * 0.3)], ['archer', Math.max(0, n - Math.ceil(n * 0.45) - Math.floor(n * 0.3))]]) if (m) for (const u of put(g, type, 1, GATE.x + 1, GATE.y, m, 3)) u.aim = aim;
      if (round % 2 === 0 || g.difficulty === 'hard') { T.grain = g.time + 6; }
    }
    if (T.grain && g.time > T.grain) { T.grain = 0; ping(g, NORTH); say(g, 'Men with sacks on the north road. Catch them before the gate!', true); put(g, 'grainbearer', 1, NORTH.x, NORTH.y, 4, 2); for (const u of put(g, 'archer', 1, NORTH.x + 1, NORTH.y + 2, lot(g, 3), 3)) u.aim = 'north'; }
    for (const u of mine(g, 1, 'grainbearer')) {
      if (us.some((v) => far(v, u) < 2.2)) { leave(g, u); R.food += 30; ping(g, u); once('caught' + round, 'Caught! Their rice goes to the camp kitchen.'); continue; } if (far(u, GATE) < 3) { leave(g, u); T.left = Math.min(1, T.left + SMUGGLED); once('in' + round, 'Grain has come into Vellore.', true); continue; } march(g, [u], PATH, false);
    }
    const goal = { fields: at(-11, -7), store: CAMP, north: GATE, sajra: HILLS[0], gojra: HILLS[1] }, prey = { fields: 'farm', store: 'storehouse', sajra: 'tower', gojra: 'tower' };
    for (const u of foes) {
      if (!u.aim) continue; if (day && u.aim !== 'home' && u.aim !== 'north') u.aim = 'home'; const t = nearest(u, us.concat(folk).filter((v) => far(v, u) < (u.aim === 'home' ? 3 : 6))); if (t) { if (!u.order || u.order.t !== 'attack' || g.byId.get(u.order.id)?.kind === 'building') g.cmdAttack([u], t); continue; }
      if (u.aim === 'home') { if (far(u, GATE) < 3) leave(g, u); else { if (u.order && u.order.t !== 'move') u.order = null; go(g, [u], GATE); } continue; } if (u.aim === 'north') { if (far(u, GATE) < 4) leave(g, u); else march(g, [u], PATH, false); continue; }
      const p = goal[u.aim], b = nearest(u, g.active.filter((e) => e.kind === 'building' && e.owner === 0 && !e.dead && e.type === prey[u.aim] && far(e, u) < 14)); if (b) { if (!u.order || u.order.t !== 'attack' || g.byId.get(u.order.id)?.dead) g.cmdAttack([u], b); } else { if (u.order && u.order.t !== 'move') u.order = null; if (far(u, p) > 3) go(g, [u], p); else u.aim = 'home'; }
    }

    // ---- Abdullah Khan gives up
    if (T.left <= 0 && !T.asks) { T.asks = g.time; ping(g, GATE); say(g, 'Abdullah Khan asks for terms.'); for (const u of foes) if (u.aim) u.aim = 'home'; }
    if (T.asks && g.time > T.asks + 40) this.act(g, 'terms');
  },
  acts: (g) => (g.task.asks && !g.task.won ? [{ key: 'terms', label: 'Offer money and land' }] : []),
  act(g, key) { const T = g.task; if (key !== 'terms' || !T.asks || T.won) return; T.won = g.time; ping(g, GATE); for (const u of mine(g, 1)) if (!u.town) { u.fled = true; u.order = null; } },

  tasks(g) {
    const T = g.task, N = mine(g, 0, 'narahari')[0], food = g.players[0].res.food, out = [], round = g.time % (DAY + NIGHT); if (T.won) return ['Vellore is taken']; if (T.asks) return ['Abdullah Khan asks for terms', 'Press the button and answer him'];
    out.push(`Month ${Math.min(LAST, 1 + Math.floor(g.time / month(g)))} of the siege`, { text: food < 1 ? 'Nothing left to eat' : `Grain in the camp: ${Math.floor(food)}`, bar: Math.min(1, food / 300), bad: food < 80 });
    HILLS.forEach((h, k) => { const n = works(g, h, true).length; out.push(n < TOWERS ? `${h.name}: ${n} of ${TOWERS} towers` : `${h.name}: ${T.guns[k]} of ${GUNS} guns fire`); });
    out.push({ text: `Strength of Vellore: ${Math.ceil(100 * T.left)}%`, bar: T.left }, round < DAY ? `Night in ${clock(DAY - round)}. Towers are built by night` : { text: `Light in ${clock(DAY + NIGHT - round)}: build the towers now`, bad: true }, { text: 'Narahari Rudra', bar: N ? N.hp / N.maxHp : 0 }); return out;
  },
  risks: (g) => [alive('Narahari Rudra', mine(g, 0, 'narahari')[0]), g.players[0].res.food < 80 && { text: 'The grain is running out', bad: true }],
  rings: (g) => (g.task.won ? [] : HILLS.map((h, k) => ({ x: h.x, y: h.y, r: TOP, bad: !g.task.guns[k], name: k ? 'Gojra' : 'Sajra' }))),

  ending(g) {
    const T = g.task; if (g.over === 'victory') return ['Vellore gave up', "Abdullah Khan gave up the fort, and the gate over the deep water opened. Narahari Rudra had waited longer than the fort could hold out."];
    return { hero: ['Narahari Rudra is wounded and carried away', 'Nobody was left who could hold the camp together. Vellore still stood in its water.'], store: ['The storehouse burns', 'The rice for a whole army burned. Without it nobody could stay. Vellore still stood in its water.'], long: ['Too long', 'After twenty months Chhatrapati Shivaji Maharaj called his men home. Vellore still stood in its water.'] }[T.end] || ['The camp is empty', "The camp was empty, and the hills belonged to the birds again. Vellore still stood in its water."];
  },
};
