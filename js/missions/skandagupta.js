// The campaign of Samrat Skandagupta. Stories: docs/writing/skandagupta.json (they are spoken: whoever changes one must have it recorded again). Facts and sources: docs/campaigns.md,
// "Skandagupta"; the ground: docs/places/bareearth.md and docs/places/granaries.md. Neither field is known: the pillar at Bhitari names no place.
import { UNITS } from '../data.js';
import plain from '../lands/bareearth.js';
import doab from '../lands/granaries.js';
import { O, put, raise, clear, mend, mine, say, soldiers, hero, guard, keepPlaces, station, leave, hunt, alive, clock, over, health, fort } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, near, calm } from './pratap_land.js';
import { stockOf, rulesOf } from '../levels.js';

const tile = (s, d) => [55 + (s + d) / 2, 55 + (s - d) / 2], at = (s, d) => spot(...tile(s, d)); // s: down the screen, d: to the right; the land reaches from -90 to 90 and from -78 to 78
const made = new Map(), as = (type, key, more) => { const k = type + '|' + key; if (!made.has(k)) made.set(k, { ...UNITS[type], ...more(UNITS[type]) }); return made.get(k); }; // the same figure in another state
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
const round = (g, type, o, p, n, r, turn = 0) => Array.from({ length: n }, (_, k) => put(g, type, o, p.x + Math.cos((k / n) * 6.283 + turn) * r, p.y + Math.sin((k / n) * 6.283 + turn) * r)).flat(); // in a ring, as men sit round a fire
const walk = (g, us, p, fight = false, slack = 2.5) => { const w = us.filter((u) => far(u, p) > slack && (!u.order || u.order.t !== (fight ? 'amove' : 'move') || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3)); if (w.length) g.cmdMove(w, p.x, p.y, fight); };
const NUMBER = ['No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve'];

// ================================================================ 1. A Night on the Bare Earth, about 455
// A beaten army at night. The prince rides from fire to fire and sits down with whoever is there: then they are soldiers again. One fire is the enemy's watch. By the river stand three elephants
// whose drivers sleep. The winners feast in their camp until the sun is up; whoever comes at first light finds them slow and scattered, whoever comes later finds them in their ranks.
export const FIRES = [ // where the fires burn, and who sits there
  { p: tile(-2, -45), men: { spearman: 4 } },
  { p: tile(-38, -30), men: { archer: 6 } },
  { p: tile(-70, 0), men: { swordsman: 7 } },
  { p: tile(-52, 48), men: { archer: 6 } },
  { p: tile(-12, 62), men: { horseman: 6 } },
  { p: tile(12, 8), men: { guardsman: 6 } },
  { p: tile(42, -58), men: { swordsman: 7 } },
  { p: tile(70, -2), men: { spearman: 4, archer: 4 } },
].map((f) => ({ ...f, at: spot(...f.p) }));
const M = plain.marks;
export const START = spot(...M.Start), CAMP = spot(...M.Camp), PICKET = spot(...M.Picket), TUSKERS = spot(...M.Elephants), WESTFORD = at(-20, -27), EASTFORD = at(1, 33), AWAY = at(74, 70);
const FEAST = [[-5, 1], [3, -4], [4, 5]].map(([x, y]) => [M.Camp[0] + x, M.Camp[1] + y]); // the three great fires of the camp
const ROUNDS = [[at(26, -38), at(10, -14), at(34, -12), at(50, -28)], [at(-50, -12), at(-62, 26), at(-34, 56), at(-28, 20)], [at(60, 6), at(30, 26), at(8, 30), at(26, 4)]]; // where their riders look for the scattered men
export const DAWN = 390, SIT = 12;
export const WAKE = { easy: 240, standard: 165, hard: 140 }; // seconds after first light until the camp has slept it off
const HOST = { spearman: 20, swordsman: 22, archer: 18, horseman: 10 }, WATCH = 8, HOUSE = 10, STIR = { easy: 1.6, standard: 1.5, hard: 0.8 }, SWELL = { easy: 1, standard: 1.06, hard: 1 }; // HOUSE: the commander's own guard, who have not feasted. STIR: how slowly a man gets up once the camp is attacked; this is the gentle knob of the battle (Standard, good plan, of six: 1.0 two, 1.1 three, 1.25 three or four, 1.5 five). SWELL: how much larger the camp is; one man more or less can turn it, so leave it alone
const SAY = {
  small: 'A small fire. Four men, two shields. Prince Skandagupta sits down with them.', dead: '“We thought that the prince was dead,” says one of them.', false: 'Careful, that fire is not ours!',
  tusk: 'The elephants are standing by the river. Their drivers are asleep.', eight: 'Eight fires. That is an army again, a tired one.', light: 'It is getting light. They have been feasting all night. Now!',
  gold: 'They are leaving their gold behind. Do not stop for it!',
  // ours, in docs/writing/skandagupta.json under messages too
  fires: 'Fires in the dark fields, far apart. Prince Skandagupta must go to each of them himself.', riders: 'Riders with torches. They are looking for the men who ran.', watch: 'The watch at that fire is shouting for the riders.',
  drivers: 'The drivers are awake. Three elephants follow the prince.', awake: 'The sun is high. They have slept, and now they stand in their ranks.', early: 'It is still dark, and they are still loud and wide awake. First light is the time.',
  leader: 'Their leader sits by the middle fire. Without him they will run.', shields: 'Keep Prince Skandagupta behind the shields when they attack.',
  rested: 'Everybody has come. The men sleep for an hour in the dark, and first light is near.',
  rest: 'First light is still far off. Let the men rest in the dark, well away from the camp and its watch.', hurt: 'Prince Skandagupta is wounded. Take him out of the fight!',
};
const dawn = (g) => g.task.dawn ?? DAWN; // first light comes sooner when all the men are gathered and nothing is left to do in the dark
const reach = (g) => Math.min(8.5, 3.8 + soldiers(g, 0).length * 0.075); // how near the prince must come to a fire: a whole army sent to one spot spreads out round it, and he stands wherever his place in it is
const resting = (type) => as(type, 'rest', (d) => ({ unarmed: true, los: 0, name: d.cls === 'elephant' ? 'Elephant without a Driver' : `Beaten ${d.name}`, desc: d.cls === 'elephant' ? 'It stands by the river and waits. Its driver sleeps under a tree. Bring Prince Skandagupta here.' : 'This soldier ran today and is ashamed of it. Now he sits by a small fire and waits for the morning. Bring Prince Skandagupta to the fire.', brief: 'Bring Prince Skandagupta here.' }));
const feasting = (type) => as(type, 'feast', (d) => ({ atk: d.atk * 0.67, cooldown: d.cooldown * 1.25, speed: d.speed * 0.85, los: 3, desc: 'He won yesterday and has feasted all night. His shield lies somewhere behind him.', brief: 'He has feasted all night. He is slow.' }));
const loud = (type) => as(type, 'loud', (d) => ({ atk: d.atk * 0.92, los: 5, desc: 'He won yesterday. He eats, drinks and sings, and he is still wide awake.', brief: 'He is feasting, and still wide awake.' }));

export const bareearth = {
  names: ['Guptas', 'The enemies'], flags: ['gupta', null], weather: 'fair', nobuild: true, notrain: true, most: 200,
  land: plain.with({
    starts: [M.Start, M.Camp], wells: 0, soil: [1.04, 0.98, 0.86],
    keep: (x, y) => FIRES.some((f) => Math.hypot(x - f.p[0], y - f.p[1]) < 5) || Math.hypot(x - M.Camp[0], y - M.Camp[1]) < 14 || Math.hypot(x - M.Picket[0], y - M.Picket[1]) < 6 || Math.hypot(x - M.Start[0], y - M.Start[1]) < 5,
    sights: [...FIRES.map((f) => ['campfire', f.p[0], f.p[1]]), ['campfire', M.Picket[0], M.Picket[1]], ...FEAST.map(([x, y]) => ['campfire', x, y]), ['haystack', M.Start[0] - 3, M.Start[1] + 2], ['cart', M.Camp[0] + 9, M.Camp[1] + 9], ['cart', M.Camp[0] + 11, M.Camp[1] + 6], ['pots', M.Camp[0] - 1, M.Camp[1] + 8]],
  }),
  story: '<b>Prince Skandagupta</b> of the Guptas had lost a battle. His father the emperor was dead or dying, and that day his army had been beaten. The enemy had gold, many soldiers and good reason to be cheerful. The prince’s men were scattered over the dark fields. Some sat by small fires, some had thrown their shields away, and nobody knew who was still alive. The prince’s tent was lost. A servant looked for a bed for him. The prince told him to stop looking. That night he slept on the ground, like everyone else.',
  hint: 'Go from fire to fire in the dark, gather the men, and attack at first light while the enemy still feasts.',
  goals: ['Gather the men from eight campfires', 'Beat the enemy camp at sunrise', 'Keep Prince Skandagupta safe'],

  setup(g) {
    begin(g, { fire: FIRES.map(() => 0), sit: FIRES.map(() => 0), got: 0, tusk: 0, said: {}, leg: [0, 0, 0], woke: 0, rout: 0, alarm: 0, first: 0 }); for (const p of g.players) { p.age = 2; p.popCap = 200; }
    clear(g, (e) => FIRES.some((f) => far(e, f.at) < 4) || far(e, CAMP) < 13 || far(e, PICKET) < 5 || far(e, START) < 5 || far(e, TUSKERS) < 5);
    const K = put(g, 'skandaprince', 0, START.x, START.y)[0]; K.dir = 1; put(g, 'guardsman', 0, START.x - 2, START.y + 2, 3, 3); put(g, 'archer', 0, START.x + 2, START.y + 2, 2, 2);
    FIRES.forEach((f, k) => { const all = Object.entries(f.men).flatMap(([type, n]) => Array(n).fill(type)); all.forEach((type, i) => { for (const u of put(g, type, 0, f.at.x + Math.cos((i / all.length) * 6.283 + k) * (type === 'horseman' ? 2.7 : 1.9), f.at.y + Math.sin((i / all.length) * 6.283 + k) * (type === 'horseman' ? 2.7 : 1.9))) { u.fire = k; u.fled = true; } }); });
    for (const u of [...put(g, 'elephant', 0, TUSKERS.x - 3, TUSKERS.y), ...put(g, 'elephant', 0, TUSKERS.x, TUSKERS.y + 2), ...put(g, 'elephant', 0, TUSKERS.x + 3, TUSKERS.y - 1)]) { u.fire = 8; u.fled = true; }
    // the camp of the winners: tents in a wide ring, three great fires, and the men round them
    for (const [x, y] of [[-11, -5], [-5, -11], [4, -11], [10, -5], [10, 4], [-3, 10], [-11, 4]]) calm(raise(g, 'camp', 1, Math.floor(CAMP.x) + x, Math.floor(CAMP.y) + y));
    const fires = FEAST.map(([x, y]) => spot(x, y)), camp = []; let n = 0;
    for (const [type, q] of Object.entries(HOST)) { let left = many(g, Math.round(q * SWELL[g.difficulty])); while (left > 0) { const k = Math.min(left, type === 'horseman' ? 4 : 5), f = fires[n % 3]; camp.push(...round(g, type, 1, f, k, 2.2 + 1.5 * (Math.floor(n / 3) % 3), n * 1.3)); left -= k; n++; } }
    for (const u of camp) u.feast = 1; const L = put(g, 'enemychief', 1, CAMP.x, CAMP.y)[0]; L.feast = 1; camp.push(L);
    camp.push(...round(g, 'guardsman', 1, CAMP, many(g, HOUSE), 2.6), ...put(g, 'guardsman', 1, CAMP.x - 9, CAMP.y + 9, many(g, WATCH), 4)); // his own guard round him; the watch, on the side from which anybody would come
    station(camp); for (const u of camp) u.camp = 1; g.task.first = camp.length;
    calm(raise(g, 'camp', 1, Math.floor(PICKET.x) + 2, Math.floor(PICKET.y) - 4));
    for (const u of station([...round(g, 'swordsman', 1, PICKET, many(g, 5), 2), ...round(g, 'archer', 1, PICKET, many(g, 4), 3.2, 0.6)])) u.picket = 1;
    ROUNDS.forEach((row, k) => { for (const u of put(g, 'horseman', 1, row[0].x, row[0].y, many(g, 4), 2)) { u.patrol = k; u.lamp = 1; } });
    know(g, plain.open); mapped(g); this.dress(g);
  },
  dress(g) { // who is still what he was at the fire, and who still feasts: also after a game is loaded
    for (const u of g.ents) if (u.kind === 'unit' && !u.dead) { if (u.fire !== undefined) { const d = resting(u.type); if (u.def !== d) u.def = d; } else if (u.feast) { const d = g.task.woke || (u.up && g.time > u.up) ? UNITS[u.type] : g.time > dawn(g) ? feasting(u.type) : loud(u.type); if (u.def !== d) u.def = d; } }
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, K = hero(g, 'skandaprince', 'Prince Skandagupta'), done = (end, over) => { T.end = end; g.over = over; }; mend(g); this.dress(g);
    const once = (key, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, SAY[key], bad); if (p) ping(g, p); return true; };
    if (!K) return done('prince', 'defeat');
    const us = soldiers(g, 0), foes = mine(g, 1), camp = foes.filter((u) => u.camp && !u.fled), rise = (k) => { let n = 0; for (const u of mine(g, 0)) if (u.fire === k) { delete u.fire; u.fled = false; u.def = UNITS[u.type]; n++; } return n; };
    const next = () => { const f = FIRES.filter((q, k) => !T.fire[k]).sort((a, b) => far(a.at, K) - far(b.at, K))[0]; if (f) ping(g, f.at); };

    if (T.rout) { for (const u of foes) { if (far(u, AWAY) < 6) leave(g, u); else if (!u.order) g.cmdMove([u], AWAY.x, AWAY.y, false); } if (g.time > T.rout + 7) return done('won', 'victory'); return; }
    if (g.time > 5 && once('fires')) next(); if (K.hp < K.maxHp * 0.5) once('hurt', K, true);
    if (T.got === 8 && !T.rout && g.time < dawn(g) - 45 && g.time > (T.all ||= g.time) + 10) { if (!T.tusk) once('rest'); else if (T.dawn === undefined && g.time < DAWN - 80) { T.dawn = g.time + 75; say(g, SAY.rested); } }
    if (g.time > dawn(g) - 22) once('shields'); if (g.time > dawn(g) + 7 && camp.some((u) => u.type === 'enemychief')) once('leader', CAMP);

    // ---- the fires
    const near_ = reach(g);
    FIRES.forEach((f, k) => {
      if (T.fire[k]) return; const d = far(K, f.at); if (k === 0 && d < 11) once('small', f.at);
      T.sit[k] = d < near_ ? T.sit[k] + 1 : 0; if (T.sit[k] < SIT) return;
      T.fire[k] = 1; T.got++; const n = rise(k); for (const u of us) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.08); // a rest by the fire
      if (!once('dead')) { if (T.got === 8) once('eight', CAMP); else say(g, `${NUMBER[n] || n} men get up from the fire. ${NUMBER[8 - T.got]} ${T.got === 7 ? 'fire is' : 'fires are'} left.`); } next();
    });
    if (!T.tusk) { if (g.time > 40 || far(K, TUSKERS) < 20 || us.some((u) => far(u, TUSKERS) < 12)) once('tusk', TUSKERS); T.wake = far(K, TUSKERS) < Math.max(5.5, near_) ? (T.wake || 0) + 1 : 0; if (T.wake >= SIT / 2) { T.tusk = 1; rise(8); say(g, SAY.drivers); } }

    // ---- the fire that is not ours, and the riders
    const picket = foes.filter((u) => u.picket && !u.fled), riders = foes.filter((u) => u.patrol !== undefined && !u.fled);
    if (picket.length && (far(K, PICKET) < 20 || us.some((u) => far(u, PICKET) < 17))) once('false', PICKET, true);
    if (!T.alarm && picket.some((u) => g.time - (u.lastHit || -99) < 3)) { T.alarm = g.time; if (riders.length) { say(g, SAY.watch, true); ping(g, PICKET); } }
    if (riders.some((u) => us.some((m) => far(m, u) < 10))) once('riders', null, true);
    if (!T.woke) {
      guard(g, picket, 10);
      ROUNDS.forEach((row_, k) => { const men = riders.filter((u) => u.patrol === k); if (!men.length) return; if (T.alarm && picket.length && g.time < T.alarm + 60) return walk(g, men.filter((u) => !u.order || u.order.t !== 'attack'), PICKET, true, 5);
        const row = ROUNDS[k]; if (far(mid(men), row[T.leg[k]]) < 5) T.leg[k] = (T.leg[k] + 1) % row.length; walk(g, men.filter((u) => !u.order), row[T.leg[k]], true, 4); });
    }

    // ---- the camp
    const chief = camp.find((u) => u.type === 'enemychief');
    const hit = camp.filter((u) => g.time - (u.lastHit || -99) < 3); if (g.time > dawn(g)) once('light', CAMP); else if (hit.length) once('early', CAMP, true);
    if (hit.length && !T.stir) { T.stir = g.time; for (const u of camp) if (u.feast) u.up = g.time + (22 + (u.id % 7) * 9) * STIR[lvl]; }
    for (const u of hit) if (!u.order) { const foe = us.filter((m) => far(m, u) < 10).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); } // whoever is struck from afar gets up and goes for the archer
    if (!T.woke && g.time > dawn(g) + WAKE[lvl]) { T.woke = g.time; say(g, SAY.awake, true); ping(g, CAMP); this.dress(g); for (const u of [...camp, ...picket, ...riders]) { u.post = null; u.order = null; } }
    if (T.woke) hunt(g, [...camp, ...picket, ...riders], K, 12); else guard(g, camp, 10);
    if (camp.length <= T.first * 0.3 || (!chief && camp.length <= T.first * 0.55)) { T.rout = g.time; once('gold', CAMP); for (const u of foes) { u.fled = true; u.order = null; u.post = null; g.cmdMove([u], AWAY.x, AWAY.y, false); } return; }
    if (T.woke && us.length < 4) return done('few', 'defeat');
  },

  night: (g) => over(g, -999, dawn(g) + 60, 80),
  lights: (g) => [...FIRES.map((f, k) => ({ x: f.at.x, y: f.at.y, r: g.task.fire[k] ? 4.4 : 2.7 })), { x: PICKET.x, y: PICKET.y, r: 3.4 }, ...(g.task.tusk ? [] : [{ x: TUSKERS.x, y: TUSKERS.y, r: 1.8 }]), ...FEAST.map(([x, y]) => ({ x: O + x, y: O + y, r: 5 })), ...mine(g, 1).filter((u) => u.lamp).map((u) => ({ x: u.x, y: u.y, r: 2.2 }))],
  rings(g) { const T = g.task, R = reach(g), out = FIRES.flatMap((f, k) => (T.fire[k] ? [] : [{ x: f.at.x, y: f.at.y, r: R }])); if (!T.tusk && T.said.tusk) out.push({ x: TUSKERS.x, y: TUSKERS.y, r: Math.max(5.5, R) }); if (T.said.false && mine(g, 1).some((u) => u.picket)) out.push({ x: PICKET.x, y: PICKET.y, r: 7, bad: true }); if (g.time > DAWN && !T.rout) out.push({ x: CAMP.x, y: CAMP.y, r: 12, bad: true }); return out; },
  tasks(g) {
    const T = g.task, K = mine(g, 0, 'skandaprince')[0], left = dawn(g) + WAKE[g.difficulty] - g.time, n = mine(g, 1).filter((u) => u.camp && !u.fled).length;
    return [{ text: `Gather the men from eight campfires: ${T.got} of 8`, bar: T.got / 8 },
      T.rout ? { text: 'Beat the enemy camp at sunrise: they run' } : T.woke ? { text: `Beat the enemy camp: ${n} men, awake and in ranks`, bad: true } : g.time < dawn(g) ? { text: `Beat the enemy camp at sunrise: first light in ${clock(dawn(g) - g.time)}` } : { text: `Beat the enemy camp at sunrise: ${n} men, they wake in ${clock(left)}`, bad: left < 60 },
      { text: `Keep Prince Skandagupta safe${health(K)}`, bad: !!K && K.hp < K.maxHp * 0.4 }, ...(T.tusk || !T.said.tusk ? [] : [{ text: 'Three elephants wait by the river: bring Prince Skandagupta to them' }])];
  },
  risks: (g) => [alive('Prince Skandagupta', mine(g, 0, 'skandaprince')[0])],

  truth: '<b>What happened about 455:</b> a stone pillar at Bhitari tells it. Samrat Skandagupta had it set up himself. The fortune of his family had fallen. He spent a night on the bare earth, and then he beat enemies who had grown rich and strong. Afterwards he went to his mother, and she had tears of joy in her eyes. Who the enemies were nobody can say. Some read the name of a people, the Pushyamitras. Others read only a word for enemies, and think that he fought his own relatives for the throne. Later kings of his house left his name out of their family list.',
  ending(g) {
    if (g.over === 'victory') return ['Earth on the prince’s clothes', 'The sun was up, and Prince Skandagupta still had earth on his clothes. Somewhere his mother was waiting for news.'];
    if (g.task.end === 'prince') return ['Prince Skandagupta is wounded', 'Prince Skandagupta was wounded, and his men carried him into the dark fields. Keep him behind the soldiers.'];
    return ['Too few men', 'The morning came, and Prince Skandagupta had too few men. Go to more fires, and look for the ones who have none.'];
  },
};

// ================================================================ 2. The Grain of the Empire, about 455 to 457
// Riders who shoot from the saddle come over the Ganga and burn what they cannot carry. Nobody on foot catches them. But their horses must eat: six storehouses hold the grain of the country.
// Men who stand at a storehouse load its carts, and the carts roll to the walled store as long as soldiers go with them. A storehouse that burns full feeds the riders; an empty one sends half
// of them home. When nothing is left outside, all of them come to the walls, and there they have to fight at arm's length.
const V = doab.marks, VILL = [['Northwest', 'north-western', 'North-west'], ['North', 'northern', 'North'], ['West', 'western', 'West'], ['Northeast', 'north-eastern', 'North-east'], ['East', 'eastern', 'East']];
export const VILLAGES = VILL.map(([k, name, short]) => ({ p: V[k], at: spot(Math.floor(V[k][0]) + 1, Math.floor(V[k][1]) + 1), name, short }));
export const FORT = spot(...V.Fort), CROSS = [[27.6106, 79.2382], [27.5854, 79.3395], [27.5504, 79.4509]].map(([a, b]) => spot(...doab.at(a, b))), BEYOND = CROSS.map((c) => ({ x: c.x - 4, y: c.y - 4 }));
const F = { x0: Math.floor(V.Fort[0]) - 15, y0: Math.floor(V.Fort[1]) - 13, x1: Math.floor(V.Fort[0]) + 15, y1: Math.floor(V.Fort[1]) + 13 }; // the walled store, in tiles of the land
export const YARD = spot(F.x0 + 6, F.y1 - 6), GREAT = spot(F.x1 - 6, F.y1 - 6), GAPS = [spot(F.x0 - 3, F.y0 + 13), spot(F.x0 + 15, F.y0 - 3), spot(F.x0 + 15, F.y1 + 3)]; // where the carts stand; the great storehouse; before the three openings
const FARMS = [[-7, -6], [5, -7], [-7, 4]], HOMES = [[5, 4], [9, 1], [3, 8], [9, 7], [-3, 9]];
// when a band crosses, by which ford, for which village
const RAIDS = { easy: [[0, 0, 0], [105, 1, 1], [210, 0, 2], [315, 2, 3], [420, 2, 4]], standard: [[0, 0, 0], [90, 1, 1], [180, 0, 2], [270, 2, 3], [360, 2, 4]], hard: [[0, 0, 0], [80, 1, 1], [160, 0, 2], [240, 2, 3], [320, 2, 4]] };
const BAND = [6, 6, 7, 9, 9], LAST = { easy: 520, standard: 480, hard: 450 }, MORE = { easy: 7, standard: 11, hard: 9 }, LOAD = 60, FULL = 8, ESCORT = 8, BASE = { hunaarcher: 10, hunalancer: 8 }, FED = 3, TIRED = 210;
// LOAD: seconds that FULL men need to load the carts of one storehouse; fewer men are slower. ESCORT: how near soldiers must be for a cart to roll. MORE: lancers who ride with the last host; the gentle knob of this battle (measured before the town trained its own men: Standard, good plan, of six: 11 five or six, 12 four, 14 one; Hard: 7 six, 9 four, 11 two. With the village opening: Easy 7, so that the guard alone, untrained, loses there too). FED: lancers who come for every storehouse that burnt full. TIRED: how long the last fight can go on before hunger sends them home
const STRONG = { easy: 4200, standard: 3600, hard: 1500 }, STORE = { easy: 1.5, standard: 1.4, hard: 1 }, TARRY = 70; // how much fire the great storehouse bears: with 900 it was gone ten seconds after the warning; how much more than usual the storehouses of the villages bear; how long the last host waits when carts are still on the road
const WORDS = {
  smoke: 'Smoke in the north-west. The first farm is burning, and the riders are there already. Save the other storehouses first.', load: 'Load the carts! The people come first, then the grain.', lure: 'They are riding away. No, they want us to follow. Stay!', empty: 'The land here is empty now. Their horses find nothing.',
  all: 'They are coming to the great storehouse, all of them at once.', wall: 'Archers into the towers! Spearmen into the opening!', back: 'They are turning back towards the river.',
  // ours, in docs/writing/skandagupta.json under messages too
  stand: 'Soldiers who stand by a full storehouse load its carts. Eight men are quickest. A cart rolls only as long as soldiers go with it.', stopped: 'A cart has stopped. No driver goes on alone.', taken: 'The Hunas have taken the grain from a cart that stood alone. The oxen are unharmed.', lancers: 'Lancers! They were waiting for whoever followed.',
  stores: 'The stores of the town are full. Send the villagers to the rice fields, and train soldiers in the barracks, the archery yard and the stable before the riders come to the walls.', great: 'The great storehouse has burnt!', guard: 'The grain is behind the walls. But the great storehouse in the town can still burn. Put spearmen before it!', fire: 'They are setting fire to the great storehouse. Spearmen, there!',
  still: 'The great storehouse has burnt. Beat the Hunas in the town, or they ride home with the rest of the grain!', out: 'Samrat Skandagupta has left the walls. Out there the riders will look for him.', hurt: 'Samrat Skandagupta is wounded. Take him back behind the walls!',
};
const STOCK = { food: 400, wood: 900, iron: 400 }, HANDS = 6, GUARD = { archer: 8, spearman: 8, guardsman: 4, horseman: 8 }, FIELDS = [[17, 11], [20, 11], [23, 11], [17, 14], [20, 14], [17, 17], [20, 17], [26, 11]];
// STOCK: what lies in the stores of the town at the start (Medium; iron is shown as Gold). HANDS: its villagers. GUARD: the soldiers who stand there at the start; the rest is trained. FIELDS: a rice field for each villager, inside the walls
const cartOf = () => as('supplycart', 'grain', (d) => ({ name: 'Grain Cart', speed: 0.45, desc: 'Grain of the empire on its way behind the walls. It rolls only as long as soldiers go with it.', brief: 'Keep soldiers beside it, or it stops.' }));
const bareCart = () => as('supplycart', 'bare', (d) => ({ name: 'Empty Cart', speed: 0.45, desc: 'The Hunas took the sacks and left the cart and the oxen where they stood.', brief: 'Its grain is gone. The oxen are unharmed.' }));
// THE OXEN: a cart is never struck, shot or killed. It is untouchable from the moment it stands there (fled), and all that riders can do to a cart without soldiers is to stop it and take the sacks.
const rob = (g, T, c) => { for (const u of mine(g, 0)) if (u.cart === c.id) delete u.cart; T.s[c.grain] = 4; T.ate++; c.parked = 2; c.order = null; c.path = null; say(g, WORDS.taken, true); ping(g, c); };

export const granaries = {
  names: ['Guptas', 'Hunas'], flags: ['gupta', 'huna'], weather: 'fair', builds: ['farm'], folk: true, most: 200, // a walled town that works: its villagers farm between the walls, and it trains its own soldiers
  land: doab.with({
    starts: [V.Fort, V.HunaCamp], wells: 0, soil: [1.06, 0.99, 0.84],
    keep: (x, y) => Math.hypot(x - V.Fort[0], y - V.Fort[1]) < 24 || VILLAGES.some((v) => Math.hypot(x - v.p[0], y - v.p[1]) < 12),
    sights: [...VILLAGES.flatMap((v, k) => [['well', v.p[0] - 2, v.p[1] + 7], ['haystack', v.p[0] + 6, v.p[1] - 2], [k % 2 ? 'cow2' : 'buffalo', v.p[0] - 5, v.p[1] + 9]]), ['well', V.Fort[0] + 3, V.Fort[1] + 7], ['haystack', V.Fort[0] - 11, V.Fort[1] - 9], ['cart', V.Fort[0] - 12, V.Fort[1] + 9]],
  }),
  story: 'Out of the north-west came the Hunas. They fought on horseback, they shot while they rode, and they were gone before the foot soldiers of the Guptas had turned round. They did not want the fields. They needed the grain in the storehouses, and what they could not carry they burnt, so that nobody else could use it. Prince Skandagupta was Samrat Skandagupta now, the emperor. If his men chased the Hunas, the Hunas would simply ride away. But riders with thousands of horses need fodder every single day. So he guarded the grain, gave up the open land, and waited for them where they had to come.',
  hint: 'Do not chase the riders, but bring the grain behind walls and wait for them there, with spearmen in the openings and archers behind them.',
  goals: ['Save four of six storehouses', 'Beat the Hunas when they come for the grain', 'Keep Samrat Skandagupta safe'],

  setup(g) {
    begin(g, { s: VILLAGES.map(() => 0), load: VILLAGES.map(() => 0), store: [], cart: VILLAGES.map(() => 0), band: [], n: 0, said: {}, ate: 0, hungry: 0, last: 0, host: 0, rout: 0, great: 0, down: 0, storm: 0 }); for (const p of g.players) { p.age = 2; p.popCap = 200; }
    const T = g.task; clear(g, (e) => far(e, FORT) < 23 || VILLAGES.some((v) => far(e, v.at) < 12));
    fort(g, { x0: O + F.x0, y0: O + F.y0, x1: O + F.x1, y1: O + F.y1, owner: 0, open: true, towers: true, gates: [['w', 11], ['n', 13], ['s', 13]] });
    for (const b of g.ents) if (b.kind === 'building' && b.type === 'wall') b.fled = true; // riders do not break walls: they must come through the openings
    const great = raise(g, 'storehouse', 0, O + F.x1 - 7, O + F.y1 - 7); great.hp = great.maxHp = STRONG[g.difficulty]; T.great = great.id; // far from every opening: whoever wants it must come in
    for (const [type, x, y] of [['storehouse', F.x1 - 11, F.y1 - 5], ['storehouse', F.x1 - 5, F.y1 - 11], ['house', F.x1 - 4, F.y0 + 4], ['house', F.x1 - 4, F.y0 + 9], ['house', F.x1 - 9, F.y0 + 3], ['barracks', F.x0 + 3, F.y0 + 3], ['range', F.x0 + 7, F.y0 + 3], ['stable', F.x0 + 22, F.y0 + 6]]) calm(raise(g, type, 0, O + x, O + y));
    // the village opening: stores, villagers, a field for each of them inside the walls, and only a small guard. The army is trained while the carts are on the road.
    Object.assign(g.players[0].res, stockOf(g, STOCK)); const hands = HANDS + rulesOf(g).hands;
    FIELDS.slice(0, hands).forEach(([x, y]) => calm(raise(g, 'farm', 0, O + F.x0 + x, O + F.y0 + y))); put(g, 'villager', 0, O + F.x0 + 21, O + F.y0 + 21, hands, 4);
    VILLAGES.forEach((v, k) => {
      const x = Math.floor(v.p[0]), y = Math.floor(v.p[1]), b = g.addBuilding('storehouse', 0, O + x, O + y, true); T.store[k] = b.id; b.village = k; b.hp = b.maxHp = Math.round(b.maxHp * STORE[g.difficulty]);
      for (const [a, c] of FARMS) { const f = raise(g, 'farm', 0, O + x + a, O + y + c); if (f) { f.village = k; f.hp = f.maxHp = 400; } } for (const [a, c] of HOMES) calm(raise(g, 'house', 0, O + x + a, O + y + c));
    });
    const K = put(g, 'skandagupta', 0, FORT.x - 3, FORT.y + 5)[0]; K.umbrella = true;
    const rows = (type, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' ? 2.8 : 1.4) => Array.from({ length: n }, (_, i) => put(g, type, 0, x + ((i % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(i / wide) * gap)).flat();
    rows('archer', FORT.x - 5, FORT.y - 5, GUARD.archer, 8); rows('spearman', FORT.x - 5, FORT.y, GUARD.spearman, 8); rows('guardsman', FORT.x - 9, FORT.y + 5, GUARD.guardsman, 2); rows('horseman', GAPS[0].x - 5, GAPS[0].y - 1, GUARD.horseman / 2, 4); rows('horseman', GAPS[1].x - 1, GAPS[1].y - 6, GUARD.horseman / 2, 4);
    // the first band is over the river already, and its first field burns
    const first = g.ents.find((e) => e.type === 'farm' && e.village === 0); if (first) first.hp = first.maxHp * 0.45;
    this.cross(g, VILLAGES[0].at.x - 9, VILLAGES[0].at.y - 8, 0, 'raid');
    know(g, doab.open); mapped(g); this.dress(g);
  },
  dress(g) { for (const u of g.ents) if (u.kind === 'unit' && u.owner === 0 && u.type === 'villager') u.fled = true; else if (u.kind === 'unit' && u.grain !== undefined) { const c = u.parked === 2 ? bareCart() : cartOf(); if (u.def !== c) u.def = c; u.fled = true; } },
  cross(g, x, y, k, st = 'go') { // a band for the village that is k-th on their list
    const T = g.task, [, ford, v] = RAIDS[g.difficulty][k], n = T.band.length, men = put(g, 'hunaarcher', 1, x, y, many(g, BAND[k]), 4); for (const u of men) u.band = n;
    T.band.push({ v, ford, st, n0: men.length, t: g.time, back: 0 }); T.n = k + 1; return men;
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, K = hero(g, 'skandagupta', 'Samrat Skandagupta'), done = (end, over) => { T.end = end; g.over = over; g.stats[0].razed = T.s.filter((q, k) => q === 4 && !g.byId.get(T.store[k])?.hp).length + (T.down ? 1 : 0); }; // the end panel counts the storehouses that burnt
    mend(g); this.dress(g);
    const once = (key, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, WORDS[key], bad); if (p) ping(g, p); return true; };
    if (!K) return done('samrat', 'defeat');
    const us = soldiers(g, 0), foes = mine(g, 1).filter((u) => !u.fled), store = (k) => { const b = g.byId.get(T.store[k]); return b && !b.dead ? b : null; }, carts = mine(g, 0, 'supplycart'), cart = (k) => carts.find((c) => c.grain === k && !c.parked);
    const lost = () => T.s.filter((s) => s === 4).length + (T.down ? 1 : 0), open = (k) => T.s[k] < 2 && !!store(k); // open: still full, and standing
    const kite = (men) => { for (const u of men) { if (u.type !== 'hunaarcher' || (u.away && g.time < u.away) || (u.rest && g.time < u.rest)) continue; let foe = null, fd = 3; for (const m of us) if (m.def.range < 2) { const d = far(m, u); if (d < fd) { fd = d; foe = m; } } if (foe) { const L = Math.max(0.1, fd); g.cmdMove([u], u.x + ((u.x - foe.x) / L) * 6, u.y + ((u.y - foe.y) / L) * 6, false); u.away = g.time + 2; u.rest = g.time + 6; } } };
    const strike = (men, b) => { for (const u of men) if (!(u.away && g.time < u.away) && (!u.order || u.order.t !== 'attack' || (u.order.id !== b.id && (u.id + Math.floor(g.time / 6)) % 2 === 0 && g.byId.get(u.order.id)?.kind === 'building'))) g.cmdAttack([u], b); };
    const home = (u) => { u.fled = true; u.gone = 1; u.order = null; };

    if (g.time > 4) once('smoke', VILLAGES[0].at, true); if (g.time > 14) once('stand', VILLAGES[1].at); if (g.time > 26) once('stores', FORT);
    if (far(K, FORT) > 24) once('out', K, true); if (K.hp < K.maxHp * 0.5) once('hurt', K, true);
    for (const u of mine(g, 1)) if (u.gone) { const p = BEYOND[u.ford ?? 1]; if (far(u, p) < 6) leave(g, u); else if (!u.order) g.cmdMove([u], p.x, p.y, false); }
    if (T.rout) { if (g.time > T.rout + 7) return done('won', 'victory'); return; }

    // ---- the storehouses: burnt full, or loaded by whoever stands beside them
    VILLAGES.forEach((v, k) => {
      if (T.s[k] < 2 && !store(k)) { T.s[k] = 4; T.ate++; say(g, `The ${v.name} storehouse has burnt with all its grain. ${NUMBER[lost()]} of six ${lost() === 1 ? 'is' : 'are'} lost.`, true); ping(g, v.at); return; }
      if (T.s[k] >= 2) return; const by = us.filter((u) => far(u, v.at) < 5.5).length; if (by < 2) return;
      if (!T.s[k]) { T.s[k] = 1; once('load', v.at); } T.load[k] += Math.min(1, by / FULL) / LOAD;
      if (T.load[k] >= 1) { T.s[k] = 2; const [c] = put(g, 'supplycart', 0, v.at.x + 2.5, v.at.y + 2.5); c.grain = k; c.fled = true; c.def = cartOf(); for (const u of us) if (far(u, v.at) < 5.5 && u !== K) u.cart = c.id; say(g, `The carts of the ${v.name} storehouse are loaded. The men who loaded them go with them to the walls.`); ping(g, v.at); }
    });
    for (const c of carts) {
      if (c.parked) continue; const k = c.grain, with_ = us.filter((u) => far(u, c) < ESCORT).length;
      // the men who loaded a cart walk behind it by themselves, until they are sent somewhere else
      const back = Math.max(1, far(c, YARD)), tail = { x: c.x - ((YARD.x - c.x) / back) * 2.6, y: c.y - ((YARD.y - c.y) / back) * 2.6 };
      for (const u of us) if (u.cart === c.id) {
        const o = u.order; if (o && (o.t === 'move' || o.t === 'amove') && (o.x !== u.cx || o.y !== u.cy)) { delete u.cart; continue; } // another order: they leave the cart
        if ((!o || o.t === 'move') && far(u, tail) > 3) { const i = u.id % 7; g.cmdMove([u], tail.x + (i % 3) - 1, tail.y + Math.floor(i / 3) - 1, false); if (u.order) { u.cx = u.order.x; u.cy = u.order.y; } }
      }
      if (far(c, YARD) < 6) { for (const u of us) if (u.cart === c.id) delete u.cart; c.parked = 1; c.order = null; c.path = null; T.s[k] = 3; say(g, `The grain of the ${VILLAGES[k].name} storehouse is behind the walls.`); ping(g, YARD); continue; }
      if (with_ >= 2) { if (!c.order) g.cmdMove([c], YARD.x + (k % 3) * 1.6 - 1.6, YARD.y + Math.floor(k / 3) * 1.8, false); c.alone = 0; } else { if (c.order) { c.order = null; c.path = null; } c.alone = (c.alone || 0) + 1; if (c.alone === 6) { say(g, WORDS.stopped, true); ping(g, c); } }
    }
    const great = g.byId.get(T.great); if (!T.down && (!great || great.dead)) { T.down = 1; say(g, T.saved && lost() >= 3 ? WORDS.still : WORDS.great, true); ping(g, GREAT); }
    if (!T.saved && !T.down && T.s.filter((q) => q === 3).length >= 3) { T.saved = g.time; once('guard', GREAT); } // four are safe: whoever has reached that is not beaten by one fire at the end, but has to win the fight in the town
    if (great && !great.dead && great.hp < great.maxHp * 0.92) once('fire', GREAT, true);
    if (lost() >= 3 && !T.saved) return done(T.down ? 'great' : 'burnt', 'defeat'); if (T.saved && T.down && lost() >= 3 && us.length < 6) return done('great', 'defeat');

    // ---- the bands
    const list = RAIDS[lvl]; if (!T.last && T.n < list.length && g.time >= list[T.n][0]) { const [, ford, v] = list[T.n], p = BEYOND[ford]; this.cross(g, p.x, p.y, T.n); if (open(v)) { say(g, `Riders at the ${['western', 'middle', 'eastern'][ford]} ford. They want the ${VILLAGES[v].name} storehouse.`, true); ping(g, VILLAGES[v].at); } }
    const taken = new Set(T.band.filter((B) => B.st === 'go' || B.st === 'raid' || B.st === 'lure').map((B) => B.v));
    if (!T.last) T.band.forEach((B, n) => {
      if (B.st === 'done') return; const men = foes.filter((u) => u.band === n); if (!men.length) { B.st = 'done'; return; }
      const c = mid(men), v = VILLAGES[B.v], b = store(B.v), free = men.filter((u) => !(u.away && g.time < u.away)); kite(men);
      const on = (to) => { const k = VILLAGES.map((q, i) => i).filter((i) => open(i) && !taken.has(i)).sort((p, q) => far(VILLAGES[p].at, c) - far(VILLAGES[q].at, c))[0]; if (k === undefined) { B.st = to; return; } B.v = k; B.st = 'go'; B.back = 0; taken.add(k); };
      if (B.st === 'go') { walk(g, free, v.at, false, 6); if (far(c, v.at) < 10) { B.st = 'raid'; B.t = g.time; } return; }
      if (B.st === 'raid') {
        const guards = us.filter((u) => far(u, v.at) < 9).length, farm = g.ents.filter((e) => e.type === 'farm' && e.village === B.v && !e.dead).sort((p, q) => far(p, c) - far(q, c))[0];
        if (open(B.v) && guards >= men.length) { B.st = 'lure'; B.t = g.time; const f = CROSS[B.ford], L = Math.max(1, far(f, v.at)); B.to = { x: v.at.x + ((f.x - v.at.x) / L) * 15, y: v.at.y + ((f.y - v.at.y) / L) * 15 }; once('lure', c); return; }
        if (farm) return strike(free, farm); if (open(B.v)) return strike(free, b);
        if (T.s[B.v] === 2 || T.s[B.v] === 3) { if (!B.found) { B.found = 1; T.hungry++; once('empty', v.at); men.forEach((u, i) => { if (i % 3) { u.ford = B.ford; home(u); } }); } const ct = cart(B.v); if (ct && far(ct, c) < 24 && far(ct, FORT) > 16) { B.st = 'cart'; return; } }
        return on('home');
      }
      if (B.st === 'lure') {
        walk(g, free, B.to, false, 3); const after = us.filter((u) => far(u, c) < 8 && far(u, v.at) > 15); // men who stand by the storehouse and are shot at run a few steps after the riders by themselves: that is not yet following
        /* the first band only shows the trick; behind the later ones the lancers really wait */ if (after.length >= 2 && !B.sprung && n > 0) { B.sprung = 1; const f = CROSS[B.ford], L = Math.max(1, far(f, c)); for (const u of put(g, 'hunalancer', 1, c.x + ((f.x - c.x) / L) * 7, c.y + ((f.y - c.y) / L) * 7, many(g, 5), 3)) u.band = n; once('lancers', c, true); B.st = 'turn'; B.t = g.time; return; }
        if (g.time > B.t + 14) { if (open(B.v) && ++B.back > 2) on('home'); else B.st = 'go'; } return; // gone while they waited: they ride in and look
      }
      if (B.st === 'turn') { hunt(g, men.filter((u) => u.type === 'hunalancer' || !(u.away && g.time < u.away))); if (g.time > B.t + 22) { for (const u of men) u.order = null; B.st = open(B.v) ? 'go' : 'home'; } return; }
      if (B.st === 'cart') {
        const ct = cart(B.v); if (!ct || far(ct, FORT) < 16) return on('home'); const with_ = us.filter((u) => far(u, ct) < ESCORT);
        if (with_.length >= men.length) return on('home'); // a strong escort: they leave it
        if (!us.some((u) => far(u, ct) < 5) && men.filter((u) => far(u, ct) < 3.5).length >= 2) { rob(g, T, ct); return on('home'); }
        walk(g, free.filter((u) => !u.order || u.order.t !== 'attack'), ct, with_.length > 0, 2); return;
      }
      if (B.st === 'home') { walk(g, free, BEYOND[B.ford], false, 5); if (far(c, BEYOND[B.ford]) < 7) B.st = 'wait'; }
    });

    // ---- all of them at once
    const idle = T.n >= list.length && T.band.every((B) => B.st === 'wait' || B.st === 'done' || B.st === 'home'), none = VILLAGES.every((v, k) => !open(k)) && !carts.some((c) => !c.parked); T.due = LAST[lvl] - (T.n >= list.length && none && idle ? 70 : 0) + (lvl !== 'hard' && carts.some((c) => !c.parked) ? TARRY : 0);
    keepPlaces(g, us.filter((u) => u.cart === undefined), VILLAGES.map((v) => ({ ...v.at, r: 5.5 })), 6);
    if (!T.last && (g.time > Math.max(LAST[lvl], T.due) || (T.n >= list.length && none && idle && g.time > LAST[lvl] - 70))) {
      T.last = g.time; const p = BEYOND[1], men = [...put(g, 'hunachief', 1, p.x, p.y), ...Object.entries(BASE).flatMap(([type, n]) => put(g, type, 1, p.x, p.y + 2, many(g, n), 6)), ...put(g, 'hunalancer', 1, p.x + 3, p.y - 2, MORE[lvl], 3), ...(T.ate ? put(g, 'hunalancer', 1, p.x - 4, p.y, many(g, FED * T.ate), 4) : [])];
      for (const u of men) u.host = 1; for (const u of foes) { u.host = 1; u.order = null; } T.host = foes.length + men.length; once('all', CROSS[1], true); return;
    }
    if (T.last) {
      const host = foes.filter((u) => u.host), chief = host.find((u) => u.type === 'hunachief'); if (!host.length) { T.rout = g.time; once('back', CROSS[1]); return; }
      T.gap = GAPS.map((q, i) => i).sort((p, q) => far(GAPS[p], mid(host)) - far(GAPS[q], mid(host)))[0]; const c = mid(host), k = VILLAGES.map((q, i) => i).filter(open).sort((p, q) => far(VILLAGES[p].at, c) - far(VILLAGES[q].at, c))[0], ct = carts.filter((q) => !q.parked && far(q, FORT) > 14).sort((p, q) => far(p, c) - far(q, c))[0];
      if (host.length <= T.host * 0.35 || (!chief && host.length <= T.host * 0.6) || g.time > T.last + TIRED) { if (T.down && lost() >= 3 && host.length > T.host * 0.35 && chief) return done('great', 'defeat'); T.rout = g.time; once('back', CROSS[1]); for (const u of mine(g, 1)) { u.ford = 1; home(u); } return; }
      if (!T.storm) kite(host); const free = host.filter((u) => !(u.away && g.time < u.away));
      if (k !== undefined) { const v = VILLAGES[k]; if (far(c, v.at) > 10) walk(g, free, v.at, false, 6); else strike(free, store(k)); return; }
      if (ct) { if (!us.some((u) => far(u, ct) < 5) && host.filter((u) => far(u, ct) < 3.5).length >= 2) rob(g, T, ct); else walk(g, free.filter((u) => !u.order || u.order.t !== 'attack'), ct, true, 2); return; }
      if (far(c, FORT) < 34) once('wall', GAPS[T.gap]); const gap = GAPS.slice().sort((p, q) => far(p, c) - far(q, c))[0]; if (!T.storm && far(c, gap) < 9) T.storm = g.time;
      if (!T.storm) return walk(g, free, gap, false, 6);
      // through the openings, at arm's length: the archers want the great storehouse, the lancers whoever stands before it
      const bows = host.filter((u) => u.type === 'hunaarcher'); if (great && !great.dead) { strike(bows.filter((u) => !us.some((m) => far(m, u) < 2.2)), great); hunt(g, host.filter((u) => u.type !== 'hunaarcher')); } else hunt(g, host);
    }
  },

  dust: (g) => (g.task.rout ? [] : [...g.task.band.map((B, n) => ({ B, men: mine(g, 1).filter((u) => u.band === n && !u.fled && !u.host) })).filter((q) => q.men.length && q.B.st !== 'wait').map((q) => ({ ...mid(q.men), big: false })), ...(g.task.last ? [mine(g, 1).filter((u) => u.host && !u.fled)].filter((h) => h.length).map((h) => ({ ...mid(h), big: true })) : [])]),
  rings(g) { const T = g.task, out = []; VILLAGES.forEach((v, k) => { if (T.s[k] < 2 && g.byId.get(T.store[k]) && !g.byId.get(T.store[k]).dead) out.push({ x: v.at.x, y: v.at.y, r: 5.5, bad: mine(g, 1).some((u) => !u.fled && far(u, v.at) < 10) }); }); for (const c of mine(g, 0, 'supplycart')) if (!c.parked) out.push({ x: c.x, y: c.y, r: ESCORT, bad: (c.alone || 0) > 2 }); if ((T.saved || T.last) && !T.down && !T.rout) { out.push({ ...GREAT, r: 5, bad: true }); if (T.last && T.gap !== undefined) out.push({ ...GAPS[T.gap], r: 3, bad: true }); } return out; },
  tasks(g) {
    const T = g.task, K = mine(g, 0, 'skandagupta')[0], safe = T.s.filter((s) => s === 3).length + (T.down ? 0 : 1), gone = T.s.filter((s) => s === 4).length + (T.down ? 1 : 0), host = mine(g, 1).filter((u) => u.host && !u.fled).length;
    const out = [{ text: `Save four of six storehouses: ${safe} behind walls, ${gone} lost`, bar: Math.min(1, safe / 4), bad: gone >= 2 && safe < 4 },
      { text: T.rout ? 'The Hunas are riding home' : T.last ? `Beat the Hunas when they come for the grain: ${host} riders` : `Beat the Hunas when they come for the grain${T.due ? `: in ${clock(Math.max(0, T.due - g.time))}` : ''}`, bad: !!T.last && !T.rout }, ...((T.saved || T.last) && !T.down && !T.rout ? [{ text: 'The great storehouse in the town', bar: (g.byId.get(T.great)?.hp || 0) / STRONG[g.difficulty], bad: (g.byId.get(T.great)?.hp || 0) < STRONG[g.difficulty] * 0.9 }] : []),
      { text: `Keep Samrat Skandagupta safe${health(K)}`, bad: !!K && K.hp < K.maxHp * 0.4 }];
    const aim = new Set(T.last ? [] : T.band.filter((B, n) => ['go', 'raid', 'lure', 'turn'].includes(B.st) && mine(g, 1).some((u) => u.band === n && !u.fled)).map((B) => B.v)); // where a band rides or burns just now
    VILLAGES.forEach((v, k) => { const s = T.s[k]; if (s === 3) return; const hot = s < 2 && aim.has(k); out.push({ text: `${v.short}: ${s === 4 ? 'lost' : s === 2 ? 'carts on the road' : s === 1 ? `loading, ${Math.round(T.load[k] * 100)}%` : 'full'}${hot ? ', the riders want it' : ''}`, bad: s === 4 || hot, ...(s === 1 ? { bar: T.load[k] } : {}) }); });
    return out;
  },
  risks: (g) => [alive('Samrat Skandagupta', mine(g, 0, 'skandagupta')[0]), { text: `Storehouses lost: ${g.task.s.filter((s) => s === 4).length + (g.task.down ? 1 : 0)} of 2`, bad: g.task.s.filter((s) => s === 4).length + (g.task.down ? 1 : 0) >= 2 }],

  truth: '<b>What happened in the north-west:</b> Samrat Skandagupta’s pillar says that he met the Hunas in close battle and that the earth shook. Another stone says that even foreign enemies admitted his victory. They were probably the Hunas. Where it was, and in which year, we do not know. The Hunas left no word about it. They came back some fifty years later, and then the empire was too weak. His gold coins held less gold for a time; perhaps the wars had cost too much. About 456 a great dam in Gujarat broke. His governor’s son had it built up again. That is written on the same rock as the victory.',
  ending(g) {
    if (g.over === 'victory') return ['The riders go home hungry', 'The Hunas rode home hungry. The farmers came back, and they looked for their doors.'];
    if (g.task.end === 'samrat') return ['Samrat Skandagupta is wounded', 'Samrat Skandagupta was wounded, and his guards carried him behind the walls. Keep him behind the spearmen when the riders come.'];
    if (g.task.end === 'great') return ['The great storehouse has burnt', 'The great storehouse had burnt behind its own walls, and in winter the empire would be hungry. Put spearmen before it, and train more of them.'];
    return ['The grain is burning', 'The storehouses were burning, and in winter the empire would be hungry. Leave the riders alone and guard the grain.'];
  },
};
