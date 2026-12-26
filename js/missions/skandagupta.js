// The campaign of Samrat Skandagupta. Stories: docs/writing/skandagupta.json (they are spoken: whoever changes one must have it recorded again). Facts and sources: docs/campaigns.md,
// "Skandagupta"; the ground: docs/places/bareearth.md and docs/places/granaries.md. Neither field is known: the pillar at Bhitari names no place.
import { UNITS } from '../data.js';
import plain from '../lands/bareearth.js';
import { O, put, raise, clear, mend, mine, say, soldiers, hero, guard, station, leave, hunt, alive, clock, over, health, fort } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, near, calm } from './pratap_land.js';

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
const HOST = { spearman: 20, swordsman: 22, archer: 18, horseman: 10 }, WATCH = 8, HOUSE = 10, STIR = { easy: 1.4, standard: 1, hard: 0.8 }; // HOUSE: the commander's own guard, who have not feasted. STIR: how slowly a man gets up once the camp is attacked
const SAY = {
  small: 'A small fire. Four men, two shields. Sit down with them.', dead: '“We thought that the prince was dead,” says one of them.', false: 'Careful, that fire is not ours!',
  tusk: 'The elephants are standing by the river. Their drivers are asleep.', eight: 'Eight fires. That is an army again, a tired one.', light: 'It is getting light. They have been feasting all night. Now!',
  gold: 'They are leaving their gold behind. Do not stop for it!',
  // ours, in docs/writing/skandagupta.json under messages too
  fires: 'Fires in the dark fields, far apart. Prince Skandagupta must go to each of them himself.', riders: 'Riders with torches. They are looking for the men who ran.', watch: 'The watch at that fire is shouting for the riders.',
  drivers: 'The drivers are awake. Three elephants follow the prince.', awake: 'The sun is high. They have slept, and now they stand in their ranks.', early: 'It is still dark, and they are still loud and wide awake. First light is the time.',
};
const resting = (type) => as(type, 'rest', (d) => ({ unarmed: true, los: 0, name: d.cls === 'elephant' ? 'Elephant without a Driver' : `Beaten ${d.name}`, desc: d.cls === 'elephant' ? 'It stands by the river and waits. Its driver sleeps under a tree. Bring the prince here.' : 'He ran today, and he is ashamed of it. He sits by a small fire and waits for the morning. Bring the prince to his fire.', brief: 'Bring the prince here, and he will follow.' }));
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
  hint: 'Go from fire to fire in the dark, gather your men, and attack at first light while the enemy still feasts.',
  goals: ['Gather your men from eight campfires', 'Beat the enemy camp at sunrise', 'Keep Prince Skandagupta alive'],

  setup(g) {
    begin(g, { fire: FIRES.map(() => 0), sit: FIRES.map(() => 0), got: 0, tusk: 0, said: {}, leg: [0, 0, 0], woke: 0, rout: 0, alarm: 0, first: 0 }); for (const p of g.players) { p.age = 2; p.popCap = 200; }
    clear(g, (e) => FIRES.some((f) => far(e, f.at) < 4) || far(e, CAMP) < 13 || far(e, PICKET) < 5 || far(e, START) < 5 || far(e, TUSKERS) < 5);
    const K = put(g, 'skandaprince', 0, START.x, START.y)[0]; K.dir = 1; put(g, 'guardsman', 0, START.x - 2, START.y + 2, 3, 3); put(g, 'archer', 0, START.x + 2, START.y + 2, 2, 2);
    FIRES.forEach((f, k) => { const all = Object.entries(f.men).flatMap(([type, n]) => Array(n).fill(type)); all.forEach((type, i) => { for (const u of put(g, type, 0, f.at.x + Math.cos((i / all.length) * 6.283 + k) * (type === 'horseman' ? 2.7 : 1.9), f.at.y + Math.sin((i / all.length) * 6.283 + k) * (type === 'horseman' ? 2.7 : 1.9))) { u.fire = k; u.fled = true; } }); });
    for (const u of [...put(g, 'elephant', 0, TUSKERS.x - 3, TUSKERS.y), ...put(g, 'elephant', 0, TUSKERS.x, TUSKERS.y + 2), ...put(g, 'elephant', 0, TUSKERS.x + 3, TUSKERS.y - 1)]) { u.fire = 8; u.fled = true; }
    // the camp of the winners: tents in a wide ring, three great fires, and the men round them
    for (const [x, y] of [[-11, -5], [-5, -11], [4, -11], [10, -5], [10, 4], [-3, 10], [-11, 4]]) calm(raise(g, 'camp', 1, Math.floor(CAMP.x) + x, Math.floor(CAMP.y) + y));
    const fires = FEAST.map(([x, y]) => spot(x, y)), camp = []; let n = 0;
    for (const [type, q] of Object.entries(HOST)) { let left = many(g, q); while (left > 0) { const k = Math.min(left, type === 'horseman' ? 4 : 5), f = fires[n % 3]; camp.push(...round(g, type, 1, f, k, 2.2 + 1.5 * (Math.floor(n / 3) % 3), n * 1.3)); left -= k; n++; } }
    for (const u of camp) u.feast = 1; const L = put(g, 'enemychief', 1, CAMP.x, CAMP.y)[0]; L.feast = 1; camp.push(L);
    camp.push(...round(g, 'guardsman', 1, CAMP, many(g, HOUSE), 2.6), ...put(g, 'guardsman', 1, CAMP.x - 9, CAMP.y + 9, many(g, WATCH), 4)); // his own guard round him; the watch, on the side from which anybody would come
    station(camp); for (const u of camp) u.camp = 1; g.task.first = camp.length;
    calm(raise(g, 'camp', 1, Math.floor(PICKET.x) + 2, Math.floor(PICKET.y) - 4));
    for (const u of station([...round(g, 'swordsman', 1, PICKET, many(g, 5), 2), ...round(g, 'archer', 1, PICKET, many(g, 4), 3.2, 0.6)])) u.picket = 1;
    ROUNDS.forEach((row, k) => { for (const u of put(g, 'horseman', 1, row[0].x, row[0].y, many(g, 4), 2)) { u.patrol = k; u.lamp = 1; } });
    know(g, plain.open); mapped(g); this.dress(g);
  },
  dress(g) { // who is still what he was at the fire, and who still feasts: also after a game is loaded
    for (const u of g.ents) if (u.kind === 'unit' && !u.dead) { if (u.fire !== undefined) { const d = resting(u.type); if (u.def !== d) u.def = d; } else if (u.feast) { const d = g.task.woke || (u.up && g.time > u.up) ? UNITS[u.type] : g.time > DAWN ? feasting(u.type) : loud(u.type); if (u.def !== d) u.def = d; } }
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, K = hero(g, 'skandaprince', 'Prince Skandagupta'), done = (end, over) => { T.end = end; g.over = over; }; mend(g); this.dress(g);
    const once = (key, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, SAY[key], bad); if (p) ping(g, p); return true; };
    if (!K) return done('prince', 'defeat');
    const us = soldiers(g, 0), foes = mine(g, 1), camp = foes.filter((u) => u.camp && !u.fled), rise = (k) => { let n = 0; for (const u of mine(g, 0)) if (u.fire === k) { delete u.fire; u.fled = false; u.def = UNITS[u.type]; n++; } return n; };
    const next = () => { const f = FIRES.filter((q, k) => !T.fire[k]).sort((a, b) => far(a.at, K) - far(b.at, K))[0]; if (f) ping(g, f.at); };

    if (T.rout) { for (const u of foes) { if (far(u, AWAY) < 6) leave(g, u); else if (!u.order) g.cmdMove([u], AWAY.x, AWAY.y, false); } if (g.time > T.rout + 7) return done('won', 'victory'); return; }
    if (g.time > 5 && once('fires')) next();

    // ---- the fires
    FIRES.forEach((f, k) => {
      if (T.fire[k]) return; const d = far(K, f.at); if (k === 0 && d < 11) once('small', f.at);
      T.sit[k] = d < 3.8 ? T.sit[k] + 1 : 0; if (T.sit[k] < SIT) return;
      T.fire[k] = 1; T.got++; const n = rise(k); for (const u of us) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.08); // a rest by the fire
      if (!once('dead')) { if (T.got === 8) once('eight', CAMP); else say(g, `${NUMBER[n] || n} men get up from the fire. ${NUMBER[8 - T.got]} ${T.got === 7 ? 'fire is' : 'fires are'} left.`); } next();
    });
    if (!T.tusk) { if (far(K, TUSKERS) < 20 || us.some((u) => far(u, TUSKERS) < 12)) once('tusk', TUSKERS); T.wake = far(K, TUSKERS) < 5.5 ? (T.wake || 0) + 1 : 0; if (T.wake >= SIT / 2) { T.tusk = 1; rise(8); say(g, SAY.drivers); } }

    // ---- the fire that is not ours, and the riders
    const picket = foes.filter((u) => u.picket && !u.fled), riders = foes.filter((u) => u.patrol !== undefined && !u.fled);
    if (picket.length && (far(K, PICKET) < 15 || us.some((u) => far(u, PICKET) < 12))) once('false', PICKET, true);
    if (!T.alarm && picket.some((u) => g.time - (u.lastHit || -99) < 3)) { T.alarm = g.time; if (riders.length) { say(g, SAY.watch, true); ping(g, PICKET); } }
    if (riders.some((u) => us.some((m) => far(m, u) < 10))) once('riders', null, true);
    if (!T.woke) {
      guard(g, picket, 10);
      ROUNDS.forEach((row_, k) => { const men = riders.filter((u) => u.patrol === k); if (!men.length) return; if (T.alarm && picket.length && g.time < T.alarm + 60) return walk(g, men.filter((u) => !u.order || u.order.t !== 'attack'), PICKET, true, 5);
        const row = ROUNDS[k]; if (far(mid(men), row[T.leg[k]]) < 5) T.leg[k] = (T.leg[k] + 1) % row.length; walk(g, men.filter((u) => !u.order), row[T.leg[k]], true, 4); });
    }

    // ---- the camp
    const chief = camp.find((u) => u.type === 'enemychief');
    const hit = camp.filter((u) => g.time - (u.lastHit || -99) < 3); if (g.time > DAWN) once('light', CAMP); else if (hit.length) once('early', CAMP, true);
    if (hit.length && !T.stir) { T.stir = g.time; for (const u of camp) if (u.feast) u.up = g.time + (22 + (u.id % 7) * 9) * STIR[lvl]; }
    for (const u of hit) if (!u.order) { const foe = us.filter((m) => far(m, u) < 10).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); } // whoever is struck from afar gets up and goes for the archer
    if (!T.woke && g.time > DAWN + WAKE[lvl]) { T.woke = g.time; say(g, SAY.awake, true); ping(g, CAMP); this.dress(g); for (const u of [...camp, ...picket, ...riders]) { u.post = null; u.order = null; } }
    if (T.woke) hunt(g, [...camp, ...picket, ...riders], K, 12); else guard(g, camp, 10);
    if (camp.length <= T.first * 0.3 || (!chief && camp.length <= T.first * 0.55)) { T.rout = g.time; once('gold', CAMP); for (const u of foes) { u.fled = true; u.order = null; u.post = null; g.cmdMove([u], AWAY.x, AWAY.y, false); } return; }
    if (T.woke && us.length < 4) return done('few', 'defeat');
  },

  night: (g) => over(g, -999, DAWN + 60, 80),
  lights: (g) => [...FIRES.map((f, k) => ({ x: f.at.x, y: f.at.y, r: g.task.fire[k] ? 4.4 : 2.7 })), { x: PICKET.x, y: PICKET.y, r: 3.4 }, ...(g.task.tusk ? [] : [{ x: TUSKERS.x, y: TUSKERS.y, r: 1.8 }]), ...FEAST.map(([x, y]) => ({ x: O + x, y: O + y, r: 5 })), ...mine(g, 1).filter((u) => u.lamp).map((u) => ({ x: u.x, y: u.y, r: 2.2 }))],
  rings(g) { const T = g.task, out = FIRES.flatMap((f, k) => (T.fire[k] ? [] : [{ x: f.at.x, y: f.at.y, r: 3.8 }])); if (!T.tusk && T.said.tusk) out.push({ x: TUSKERS.x, y: TUSKERS.y, r: 5.5 }); if (T.said.false && mine(g, 1).some((u) => u.picket)) out.push({ x: PICKET.x, y: PICKET.y, r: 7, bad: true }); if (g.time > DAWN && !T.rout) out.push({ x: CAMP.x, y: CAMP.y, r: 12, bad: true }); return out; },
  tasks(g) {
    const T = g.task, K = mine(g, 0, 'skandaprince')[0], left = DAWN + WAKE[g.difficulty] - g.time, n = mine(g, 1).filter((u) => u.camp && !u.fled).length;
    return [{ text: `Gather your men from eight campfires: ${T.got} of 8`, bar: T.got / 8 },
      T.rout ? { text: 'Beat the enemy camp at sunrise: they run' } : T.woke ? { text: `Beat the enemy camp: ${n} men, awake and in ranks`, bad: true } : g.time < DAWN ? { text: `Beat the enemy camp at sunrise: first light in ${clock(DAWN - g.time)}` } : { text: `Beat the enemy camp at sunrise: ${n} men, they wake in ${clock(left)}`, bad: left < 60 },
      { text: `Keep Prince Skandagupta alive${health(K)}`, bad: !!K && K.hp < K.maxHp * 0.4 }, ...(T.tusk || !T.said.tusk ? [] : [{ text: 'Three elephants wait by the river' }])];
  },
  risks: (g) => [alive('Prince Skandagupta', mine(g, 0, 'skandaprince')[0])],

  truth: '<b>What happened about 455:</b> a stone pillar at Bhitari tells it in Samrat Skandagupta’s own words. The fortune of his family had fallen. He spent a night on the bare earth, and then he beat enemies who had grown rich and strong. Afterwards he went to his mother, and she had tears of joy in her eyes. Who the enemies were nobody can say. Some read the name of a people, the Pushyamitras. Others read only a word for enemies, and think that he fought his own relatives for the throne. Later kings of his house left his name out of their family list.',
  ending(g) {
    if (g.over === 'victory') return ['Earth on his clothes', 'The sun was up, and Prince Skandagupta still had earth on his clothes. Somewhere his mother was waiting for news.'];
    return [g.task.end === 'prince' ? 'The prince has fallen' : 'Too few', 'The morning came, and the prince had too few men. Light more fires, and look for the ones who have none.'];
  },
};
