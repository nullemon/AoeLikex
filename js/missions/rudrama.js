// The campaign of Rani Rudrama Devi of the Kakatiyas. Stories: docs/writing/rudrama.json (they are spoken: whoever changes one must have it recorded again). Facts and sources: docs/campaigns.md,
// "Rudrama Devi"; the ground: docs/places/<chapter>.md.
// 1. The Lords Who Would Not, about 1262. The gate of Warangal is shut and nobody can break it. Six lords sit in their halls and wait; each waits only so long, and each wants something else
// before he comes out: to look at her, a promise kept, help against the men at his own door, to see who else has come, to be asked before the other side asks, to receive a guest and not an army.
// With four of them behind the Rani somebody inside lifts the bar. Whoever stands before the wall first makes all of them wait less.
import { UNITS } from '../data.js';
import { stockOf, rulesOf } from '../levels.js';
import country from '../lands/orugallu.js';
import fortland from '../lands/warangal.js';
import plain from '../lands/chandupatla.js';
import { T_FORD } from '../map.js';
import { O, put, raise, clear, mend, mine, say, soldiers, hero, guard, keepPlaces, station, leave, alive, clock, hunt, until } from './kit.js';
import { far, begin, know, mapped, ping, spot, near, calm } from './pratap_land.js';
import { ramparts, homes } from './shivaji_land.js';

const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : 1.4) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const made = new Map(), called = (u, name, desc, more) => { const k = u.type + name + (more ? JSON.stringify(more) : ''); if (!made.has(k)) made.set(k, { ...UNITS[u.type], name, desc, brief: desc.split('. ')[0].replace(/\.?$/, '.'), ...more }); if (u.def !== made.get(k)) u.def = made.get(k); }; // the same figure under its own name
const walk = (g, u, p, slack = 2.5, fight = false) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'move' && u.order.t !== 'amove') || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3)) g.cmdMove([u], p.x, p.y, fight); };
const FORCE = { easy: 0.75, standard: 1.2, hard: 1.3 }, many = (g, n) => Math.max(1, Math.round(n * FORCE[g.difficulty]));
const mark = (n) => spot(...country.marks[n]), still = (u) => { u.order = null; u.path = null; };

// ================================================================ 1. The Lords Who Would Not
export const START = mark('Road'), GATE = mark('Gate'), MUSTER = mark('Muster'), VILLAGE = mark('Village'), CITY = spot(66, 51), INNER = spot(57, 51), BEFORE = spot(45, 51);
export const LORDS = [
  { unit: 'kannaranayaka', short: 'Kannara-nayaka', at: mark('Kannara'), ask: 'look', wish: 'wants to see the Rani', men: { spearman: 5, archer: 4 }, wait: { easy: 260, standard: 220, hard: 150 } },
  { unit: 'gundayanayaka', short: 'Gundaya-nayaka', at: mark('Gundaya'), ask: 'village', wish: 'save his village', men: { swordsman: 5, horseman: 4 }, wait: { easy: 400, standard: 380, hard: 250 } },
  { unit: 'prasaditya', short: 'Prasaditya', at: mark('Prasaditya'), ask: 'siege', wish: 'rebels at his door', men: { swordsman: 6, archer: 5, rajput: 4 }, wait: { easy: 560, standard: 550, hard: 370 } },
  { unit: 'jannigadeva', short: 'Janniga-deva', at: mark('Janniga'), ask: 'others', wish: 'comes after two others', men: { horseman: 7, archer: 3 }, wait: { easy: 660, standard: 650, hard: 440 } },
  { unit: 'mallikarjuna', short: 'Mallikarjuna-nayaka', at: mark('Mallikarjuna'), ask: 'envoy', wish: 'ask him before the rebels do', men: { spearman: 5, swordsman: 5 }, wait: { easy: 700, standard: 700, hard: 480 } },
  { unit: 'machayanayaka', short: 'Machaya-nayaka', at: mark('Machaya'), ask: 'guest', wish: 'the Rani and six men, no more', men: { spearman: 5, archer: 5 }, wait: { easy: 640, standard: 620, hard: 420 } },
];
export const NEED = 4, RING = 7, GUESTS = 6;
const LOOK = { look: 20, others: 9, envoy: 10, guest: 12 }, HOUSES = [[-5, -3], [-1, -5], [3, -4], [-5, 2], [4, 1], [0, 4]], SAVE = 3; // seconds the lord looks at her; the houses of the village, and how many must stand
const RAID = { easy: [6, 6, 6], standard: [8, 9, 10], hard: [9, 9, 11] }, BLOCK = { spearman: 9, swordsman: 8, archer: 8 }, RELIEF = 10, ENVOY = { easy: 330, standard: 250, hard: 215 }, HURRY = 2.5; // riders at the village, first and second body; before Prasaditya's door; when the envoy leaves; how much faster the lords tire of waiting while your men stand before the wall
const HUNT = [[75, 8], [140, 9], [205, 10], [270, 11], [335, 12], [400, 13], [465, 14], [530, 14]], WALL = { guardsman: 8, spearman: 10, swordsman: 9, archer: 10 }, FRESH = [[24, 10], [50, 11], [76, 12], [102, 12], [128, 13], [154, 13], [180, 14]]; // second, how many riders look for the Rani; the men at the gate; seconds after the bar is lifted, how many more come from the palace
const hall = (c) => ({ x: c.at.x - 2, y: c.at.y - 7 }), door = (c) => ({ x: c.at.x, y: c.at.y - 1.5 });

export const orugallu = {
  places: { START, GATE, MUSTER, VILLAGE, INNER, BEFORE, LORDS }, // for the practice players
  names: ['Kakatiyas', 'Lords in the city'], flags: ['kakatiya', 'kakatiya'], weather: 'fair', builds: ['farm', 'house'], folk: true, most: 90, // a loyal village on the road is her base: its people farm, and it trains men for her
  land: country.with({
    starts: [country.marks.Road, country.marks.Warangal], wells: 0, soil: [1.1, 0.94, 0.78],
    keep: (x, y) => Math.hypot(x + O - START.x, y + O - START.y) < 8 || LORDS.some((c) => Math.hypot(x + O - c.at.x, y + O - c.at.y) < 10) || Math.hypot(x + O - VILLAGE.x, y + O - VILLAGE.y) < 9 || Math.hypot(x + O - CITY.x, y + O - CITY.y) < 22 || Math.hypot(x + O - MUSTER.x, y + O - MUSTER.y) < 8,
    sights: [['well', 26, 78], ['haystack', 18, 73], ['cart', 50, 93], ['well', 36, 63], ['haystack', 100, 55], ['cart', 87, 93], ['well', 75, 19], ['haystack', 27, 20], ['pond', 62, 60], ['herostone', 45, 60]],
  }),
  story: '<b>Rani Rudrama Devi</b> was the daughter of King Ganapati. Her father had no son, so he taught her what a king must know, and he gave her a king’s name: Rudradeva Maharaja. Now he was old, and she ruled. Some of the great lords could not bear it. While she was on the road, they shut the gates of Warangal, her own city, behind her. Other lords had not decided yet. They sat in their halls and waited to see what she would do. So she rode to them, from hall to hall, and let them look at their Rani.',
  hint: 'Ride from hall to hall, help the lords who hesitate, and go to the city when enough of them are with the Rani.',
  truth: '<b>What happened about 1262:</b> there was a revolt when Rani Rudrama Devi came to rule, and she was stronger. Inscriptions point to it: several lords later called themselves pillars of the kingdom, or punishers of traitors. The rest is a tale. A book of the 17th century says that two half brothers took Warangal, and that she won it back and had them killed. No older source knows any such brothers. In her inscriptions she bears a man’s name and title. She also gave high posts to soldiers who came from no great family.',

  setup(g) {
    begin(g, { l: LORDS.map((c) => ({ s: 'waits', left: c.wait[g.difficulty], seen: 0 })), with: 0, against: 0, said: {}, hunt: 0, fresh: 0 }); for (const p of g.players) p.popCap = 400; const T0 = g.task;
    clear(g, (e) => far(e, CITY) < 20 || far(e, START) < 13 || LORDS.some((c) => far(e, c.at) < 9) || far(e, VILLAGE) < 8 || far(e, MUSTER) < 6);
    ramparts(g, country, 1); for (const e of g.ents) if (e.kind === 'building' && e.owner === 1) calm(e); // nobody breaks the walls of Warangal, and nobody the gate
    for (const [k, x, y] of [['tower', 53, 44], ['tower', 53, 57]]) calm(raise(g, k, 1, O + x, O + y)); // the watchmen on them have lifted the bar: they do not shoot
    homes(g, [['town', 74, 49], ['house', 63, 38], ['house', 67, 38], ['house', 71, 39], ['house', 75, 41], ['market', 76, 44], ['storehouse', 79, 50], ['barracks', 75, 56], ['house', 75, 61], ['house', 71, 62], ['house', 67, 63], ['house', 63, 63]], 1);
    calm(raise(g, 'town', 0, Math.floor(START.x) + 4, Math.floor(START.y) - 9)); // her own village first: the Home button goes to the first hall there is
    LORDS.forEach((c, k) => { const h = hall(c), X = Math.floor(h.x), Y = Math.floor(h.y); calm(raise(g, 'town', 0, X, Y)); for (const [x, y] of [[-6, 1], [6, 0], [-7, 6], [8, 5]]) calm(raise(g, 'house', 0, X + x, Y + y)); calm(raise(g, 'storehouse', 0, X + 6, Y - 4)); });
    g.task.houses = HOUSES.map(([x, y]) => { const b = raise(g, 'house', 0, Math.floor(VILLAGE.x) + x * 1.4, Math.floor(VILLAGE.y) + y * 1.4); b.fled = true; b.hp = b.maxHp = 520; return b.id; });
    for (const b of g.ents) if (b.kind === 'building') b.seen = true; know(g, country.open); mapped(g);
    { const X = Math.floor(START.x), Y = Math.floor(START.y); T0.base = 1 + [['barracks', -9, -6], ['stable', -9, 1], ['storehouse', 5, -3], ['house', -4, -10], ['house', 0, -11], ['farm', 4, 2], ['farm', 8, 2], ['farm', -5, 6], ['farm', -1, 6]].map(([k, x, y]) => raise(g, k, 0, X + x, Y + y)).filter(Boolean).length;
      Object.assign(g.players[0].res, stockOf(g, { food: 500, wood: 250, stone: 100, iron: 350 })); put(g, 'villager', 0, START.x + 3, START.y - 3, 6 + rulesOf(g).hands); }
    const R = put(g, 'rudrama', 0, START.x, START.y)[0]; R.umbrella = true; ranks(g, 'rajput', 0, START.x - 1, START.y - 4, 4, 4); ranks(g, 'horseman', 0, START.x - 1, START.y + 2, 9, 9);
    // the men before Prasaditya's door, and those inside the gate
    const P = LORDS[2]; let row = 0; for (const [type, n] of Object.entries(BLOCK)) { for (const u of station(ranks(g, type, 1, P.at.x, P.at.y + 3 + row, many(g, n), 8))) u.block = 1; row += 1.5; }
    row = 0; for (const [type, n] of Object.entries(WALL)) { for (const u of station(ranks(g, type, 1, INNER.x + 5 + row, INNER.y - 4, many(g, n), 2))) u.wall = 1; row += 3; }
    for (const y of [-3, 4]) { const [u] = put(g, 'rajput', 1, INNER.x + 9, INNER.y + y); u.wall = 1; u.lord = 1; station([u]); }
    g.task.first = mine(g, 1).filter((u) => u.wall).length; this.dress(g);
    g.events.push({ type: 'tour', places: [START, GATE, LORDS[0].at, START] });
  },
  dress(g) { // names; whoever has come out of his hall and not yet decided cannot be led
    const T = g.task;
    for (const u of mine(g, 1)) if (u.lord) called(u, 'Lord of the rebels', 'One of the great lords who shut the gate. He cannot bear that a woman rules him. Hurt badly enough, he rides away.', { hp: 460, atk: 15, armor: 3, flees: 0.35 }); else if (u.envoy) called(u, 'Envoy of the lords in the city', 'He carries gifts and promises to a lord who has not decided yet.', { hp: 260, speed: 1.9, flees: 0.5 });
    LORDS.forEach((c, k) => { for (const u of mine(g, 0, c.unit)) if (T.l[k].s === 'with') { if (u.def !== UNITS[c.unit]) u.def = UNITS[c.unit]; } else called(u, UNITS[c.unit].name, UNITS[c.unit].desc, { unarmed: true }); });
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, dt = g.time - (T.at ?? g.time); T.at = g.time; mend(g); this.dress(g);
    const R = hero(g, 'rudrama', 'Rani Rudrama Devi'), done = (end, over) => { T.end = end; g.over = over; }, us = soldiers(g, 0), foes = mine(g, 1).filter((u) => !u.fled);
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; };
    if (g.time > 16 && !T.said.base) { T.said.base = 1; say(g, 'This village on the road is loyal. Its people can work the fields, and its barracks and stable train men for the Rani while she rides to the lords.'); ping(g, START); }
    if (g.time > 34) once('along', 'Rani Rudrama Devi rides with the army. Before a fight, send her by herself to a safe place behind it.', R);
    if (!R) return done('rani', 'defeat'); if (us.length < 5) return done('spent', 'defeat');
    for (const u of foes) if (!u.def.hero && far(u, R) < 5 && !us.some((v) => v !== R && far(v, u) < far(R, u) - 0.5)) hunt(g, [u], R, 5); // whoever finds nobody between himself and the Rani goes for her
    { const f = foes.filter((u) => far(u, R) < 4.5).sort((x, y) => far(x, R) - far(y, R))[0], mates = us.filter((v) => v !== R && far(v, R) < 9); // left to herself she is drawn back by her guards; whoever sends her forward again has his will
      if (lvl !== 'hard' && f && !R.fled && mates.length >= 3 && (!R.order || (R.order.t !== 'move' && (lvl === 'easy' || R.hp < R.maxHp * 0.6)))) { const mx = mates.reduce((n, v) => n + v.x, 0) / mates.length, my = mates.reduce((n, v) => n + v.y, 0) / mates.length, q = Math.hypot(mx - f.x, my - f.y) || 1; g.cmdMove([R], mx + (mx - f.x) / q * 3, my + (my - f.y) / q * 3, false); if (!T.said.back) { T.said.back = 1; say(g, 'The Rani’s guards draw her back behind the soldiers. Leave her there while they fight.'); } } }
    wounded(g, R); if (!R.fled && foes.some((u) => far(u, R) < 1.6)) { // in the first row every blade is for her: first the warning, five seconds to read it, and nothing more as long as many of her men are near
      if (g.time - (T.row || -99) > 40) { T.row = g.time; T.rows = (T.rows || 0) + 1; say(g, 'Rani Rudrama Devi is in the first row, and every blade is for her. Take her behind her soldiers!', true); ping(g, R); }
      if (g.time - T.row > 5) hunt(g, foes.filter((u) => !u.def.hero && far(u, R) < 3.5), R, 5); // every blade that reaches her is for her, and everybody sees the blows
      if (g.time - T.row > 5 && us.filter((v) => v !== R && far(v, R) < 9).length <= 10) { R.hp -= (T.rows > 2 && lvl !== 'hard' ? 18 : 10) * dt; R.lastHit = g.time; if (R.hp < R.maxHp * LEDAWAY) { R.hp = R.maxHp * LEDAWAY; R.fled = true; still(R); } }
    }
    if (g.time > 4) once('shut', 'The gates of Warangal are shut. The guards will not say on whose order.', GATE); if (g.time > 16) once('halls', 'Six lords sit in their halls and wait. None of them will wait for ever.', LORDS[0].at);
    for (const u of us) if (u.hp < u.maxHp && !u.path && g.time - (u.lastHit || -99) > (lvl === 'hard' ? 8 : 5)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * (lvl === 'hard' ? 0.008 : 0.03)); // rest heals

    // ---- who has had enough goes home, or into the city
    for (const u of mine(g, 1)) { if (u.home) { walk(g, u, u.home, 3); if (far(u, u.home) < 4 || g.time > u.since + 40) leave(g, u); } else if (u.turned) { if (far(u, INNER) < 9 || T.open) { u.turned = 0; u.wall = 1; station([u]); T.first++; } else walk(g, u, INNER, 4); } }
    const homeward = (men, to) => { for (const u of men) { u.home = to; u.since = g.time; u.fled = true; u.order = null; u.block = u.raid = u.seeks = 0; } };

    // ---- the six halls
    const join = (k, text) => {
      const c = LORDS[k], S = T.l[k], d = door(c); S.s = 'with'; T.with++; let L = mine(g, 0, c.unit)[0] || put(g, c.unit, 0, d.x, d.y)[0]; L.fled = false; L.def = UNITS[c.unit]; L.hp = L.maxHp;
      let row = 0; for (const [type, n] of Object.entries(c.men)) { ranks(g, type, 0, c.at.x + 1, c.at.y + 2 + row, n, 7); row += UNITS[type].cls === 'cav' ? 2 : 1.5; } if (k === 3) put(g, 'ambadeva', 0, d.x + 2, d.y);
      say(g, text); ping(g, c.at); if (T.with === NEED) { say(g, 'Four lords ride with Rani Rudrama Devi. Now to Warangal!'); ping(g, GATE); }
    };
    const turn = (k, text, men = true) => {
      const c = LORDS[k], S = T.l[k]; S.s = 'against'; T.against++; for (const u of mine(g, 0, c.unit)) leave(g, u); say(g, text, true); ping(g, c.at);
      if (men && !T.open) for (const [type, n] of Object.entries(c.men)) for (const u of ranks(g, type === 'rajput' ? 'horseman' : type, 1, c.at.x + 1, c.at.y + 2, n, 7)) { u.turned = 1; u.fled = true; } // they march into the city and are seen again at the gate
    };
    const hurry = T.with < NEED && us.filter((u) => far(u, GATE) < 13).length > 3; if (hurry) once('wall', 'The lords hear that the Rani stands before a shut gate. They will not wait long now.', GATE, true); T.hurry = hurry;
    LORDS.forEach((c, k) => {
      const S = T.l[k], here = far(R, c.at) < RING, d = door(c), L = mine(g, 0, c.unit)[0]; if (S.s === 'with' || S.s === 'against') return;
      if (L) { still(L); L.fled = true; }
      const out = () => { if (S.s === 'waits') { S.s = 'out'; const u = put(g, c.unit, 0, d.x, d.y)[0]; u.fled = true; if (k !== 1) once('first', 'The first lord has come out of his hall. He looks at the Rani for a long time.', c.at); } };
      if (c.ask === 'siege') { // Prasaditya: his door must be freed, with or without the Rani
        const men = foes.filter((u) => u.block), n = men.length; S.first ??= n; guard(g, men, 11); for (const u of men) if (!u.order) { const foe = near(g, 0, u, 9)[0]; if (foe) g.cmdAttack([u], foe); }
        if (near(g, 0, c.at, 16).length > 3 && once('block', 'Rebels stand before Prasaditya’s door. He cannot come out.', c.at, true)) S.t = g.time;
        if (S.t && !S.relief && g.time > S.t + 26) { S.relief = 1; for (const u of ranks(g, 'horseman', 1, c.at.x + 16, c.at.y + 14, many(g, RELIEF), 5)) { u.block = 1; u.post = { x: c.at.x + (u.id % 5) - 2, y: c.at.y + 5 }; g.cmdMove([u], u.post.x, u.post.y, true); } S.first += many(g, RELIEF); say(g, 'Riders from the city are coming to help the men at Prasaditya’s door!', true); ping(g, { x: c.at.x + 16, y: c.at.y + 14 }); return; }
        if (n <= Math.max(2, S.first * 0.25) && (S.relief || n <= 2)) { homeward(men, CITY); out(); join(k, 'Prasaditya is with us, and he brings his whole family.'); return; }
      } else if (S.raid) { // Gundaya-nayaka: the village
        const men = foes.filter((u) => u.raid), houses = T.houses.map((id) => g.byId.get(id)).filter((b) => b && !b.dead); T.stand = houses.length;
        if (S.raid === 1 && g.time > S.t + 5) { S.raid = 2; S.more = g.time + 30; for (const b of houses) b.fled = false; for (const u of ranks(g, 'horseman', 1, VILLAGE.x - 9, VILLAGE.y + 2, RAID[lvl][0], 5)) u.raid = 1; say(g, 'Riders of the rebels are burning a loyal village. Help them first!', true); ping(g, VILLAGE); return; }
        if ((S.raid === 2 || S.raid === 3) && g.time > S.more) { const far_ = S.raid === 2; S.raid++; S.more = g.time + 30; for (const u of ranks(g, 'horseman', 1, VILLAGE.x + (far_ ? 1 : 10), VILLAGE.y + (far_ ? 10 : -3), RAID[lvl][S.raid - 2], 5)) u.raid = 1; say(g, far_ ? 'More riders, from the other side of the village!' : 'A third band of riders is at the village!', true); ping(g, VILLAGE); return; }
        for (const u of men) { const foe = near(g, 0, u, 5)[0], o = u.order && g.byId.get(u.order.id); if (foe && (!o || o.kind !== 'unit')) g.cmdAttack([u], foe); else if (!u.order) { const b = houses.sort((p, q) => far(p, u) - far(q, u))[0]; if (b) g.cmdAttack([u], b); } }
        if (houses.length < SAVE) { homeward(men, CITY); return turn(k, 'The village has burnt down. Gundaya-nayaka shuts his door.', false); }
        if (S.raid === 4 && men.length <= 2) { homeward(men, CITY); for (const b of houses) b.fled = true; return join(k, 'The village stands. Gundaya-nayaka has seen who came to help.'); }
        return; // he does not count the hours while she fights for him
      }
      if (here && S.s === 'waits' && c.ask !== 'siege') {
        if (c.ask === 'others' && T.with < 2) { if (!S.told || g.time > S.told + 30) { S.told = g.time; say(g, 'Janniga-deva will not come out yet. He wants to see who else rides with the Rani.'); } S.known = 1; }
        else if (c.ask === 'guest' && near(g, 0, c.at, 11).length - 1 > GUESTS) { if (!S.told || g.time > S.told + 30) { S.told = g.time; say(g, 'Machaya-nayaka will not open to an army. Let the Rani come with six men at most.', true); } S.known = 1; }
        else { out(); S.known = 1; if (c.ask === 'village') { S.raid = 1; S.t = g.time; say(g, '“Your father kept his word to us,” says Gundaya-nayaka. “Will you keep yours?”'); return; } }
      }
      if (S.s === 'out' && here && !(c.ask === 'guest' && near(g, 0, c.at, 11).length - 1 > GUESTS)) {
        if (g.time - (R.lastHit || -99) > 4) S.seen += dt; if (S.seen >= LOOK[c.ask]) return join(k, c.ask === 'look' ? 'Kannara-nayaka bows. His men come out behind him.' : c.ask === 'others' ? 'Janniga-deva counts the banners behind the Rani, and nods. His brother Amba-deva rides with him.' : c.ask === 'envoy' ? 'Mallikarjuna-nayaka had hoped that the Rani would come first. He is with us.' : 'Machaya-nayaka pours water for his guest. Then he calls his men.');
      } else if (T.with < NEED || S.left < 60) { // with four behind her the others wait and watch
        S.left -= dt * (hurry ? HURRY : 1); if (S.left < 45 && S.left > 0) once('late' + k, `${c.short} will not wait much longer.`, c.at, true);
        if (S.left <= 0) turn(k, c.ask === 'siege' ? 'Prasaditya has given up his hall to the rebels.' : `${c.short} has made up his mind against the Rani. His men march to Warangal.`, c.ask !== 'siege');
      }
    });
    if (LORDS.length - T.against < NEED) return done('lords', 'defeat');

    // ---- the envoy of the other side rides to Mallikarjuna-nayaka
    const E = mine(g, 1).find((u) => u.envoy), M = T.l[4];
    if (!T.envoy && !T.open && g.time > ENVOY[lvl] && M.s !== 'with' && M.s !== 'against') { T.envoy = 1; const [u] = put(g, 'horseman', 1, BEFORE.x, BEFORE.y); u.envoy = 1; u.hp = u.maxHp = 260; for (const v of ranks(g, 'horseman', 1, BEFORE.x, BEFORE.y + 2, many(g, 6), 3)) v.rides = 1; this.dress(g); say(g, 'A rider with gifts has left the city for the hall of Mallikarjuna-nayaka.', true); ping(g, LORDS[4].at); }
    if (E && !E.home) {
      const to = LORDS[4].at, with_ = mine(g, 1).filter((u) => u.rides && !u.fled);
      if (E.fled || M.s === 'with' || M.s === 'against') { E.fled = true; homeward([E, ...with_], CITY); if (M.s !== 'against') once('envoy', 'The envoy has turned back with his gifts.'); }
      else { walk(g, E, to, 2); for (const u of with_) { const foe = near(g, 0, u, 6)[0]; if (foe) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], foe); } else walk(g, u, E, 3); } if (far(E, to) < 5 && M.s === 'waits') { homeward([E, ...with_], CITY); turn(4, 'The envoy came first. Mallikarjuna-nayaka has taken the gifts of the other side.'); } }
    }

    // ---- riders who look for the Rani
    const h = HUNT[T.hunt]; if (h && !T.open && g.time > h[0]) { T.hunt++; for (const u of ranks(g, 'horseman', 1, BEFORE.x - 1, BEFORE.y, many(g, h[1]), 4)) u.seeks = 1; if (!once('seek', 'Riders are coming out of Warangal. They are looking for Rani Rudrama Devi.', BEFORE, true)) { say(g, 'More riders from the city!', true); ping(g, BEFORE); } }
    hunt(g, foes.filter((u) => u.seeks), R, 60);

    // ---- the gate
    const wall = foes.filter((u) => u.wall), gate = g.ents.find((e) => e.kind === 'building' && !e.dead && e.type.startsWith('gate_')); T.wallmen = wall.length;
    if (!T.open) { guard(g, wall, 6); if (T.with >= NEED && far(R, GATE) < 15 && near(g, 0, GATE, 15).length >= 12) { T.open = g.time; if (gate) { g.stand(gate, false); gate.owner = 0; g.stand(gate, true); } say(g, 'Somebody inside has opened the gate. To the gate!'); ping(g, GATE); } return; }
    const f = FRESH[T.fresh]; if (f && g.time > T.open + f[0]) { T.fresh++; const men = [...ranks(g, 'swordsman', 1, CITY.x + 1, CITY.y - 2, many(g, Math.ceil(f[1] / 2)), 5), ...ranks(g, 'spearman', 1, CITY.x + 1, CITY.y + 1, many(g, Math.floor(f[1] / 2)), 5)]; for (const u of men) { u.wall = 1; u.post = { x: INNER.x + 5 + (u.id % 4), y: INNER.y - 3 + (u.id % 7) }; g.cmdMove([u], u.post.x, u.post.y, true); } T.first += men.length; wall.push(...men); say(g, 'More men are running from the palace to the gate!', true); ping(g, CITY); }
    homeward(mine(g, 1).filter((u) => u.wall && u.fled && !u.home), spot(79, 47)); // a wounded lord of the rebels rides away and does not stand beside the fight
    guard(g, wall, 13); for (const u of wall) if (!u.order) { const foe = near(g, 0, u, 11).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); }
    if (T.fresh >= FRESH.length && wall.length <= Math.max(3, T.first * 0.2)) { homeward(wall, spot(79, 47)); if (near(g, 0, INNER, 9).length >= 5) return done('gate', 'victory'); }
  },

  rings(g) {
    const T = g.task, out = []; LORDS.forEach((c, k) => { const S = T.l[k]; if (S.s === 'waits' || S.s === 'out') out.push({ ...c.at, r: RING, bad: S.left < 60 }); if (S.raid) out.push({ ...VILLAGE, r: 8, bad: true }); });
    if (T.with >= NEED) out.push({ ...(T.open ? INNER : GATE), r: T.open ? 9 : 8, bad: !!T.open }); return out;
  },
  tasks(g) {
    const T = g.task, R = mine(g, 0, 'rudrama')[0], out = [{ text: `Win four lords to the Rani’s side: ${T.with} of ${NEED}`, bar: Math.min(1, T.with / NEED) }];
    if (T.with >= NEED) out.push(T.open ? { text: `Take back the gate of Warangal: ${T.wallmen} ${T.wallmen === 1 ? 'rebel' : 'rebels'}${T.fresh < FRESH.length ? `, ${FRESH.length - T.fresh} more ${FRESH.length - T.fresh === 1 ? 'group' : 'groups'} from the palace` : ''}`, bad: true } : 'Take back the gate of Warangal: bring Rani Rudrama Devi and her men before it');
    LORDS.forEach((c, k) => { const S = T.l[k]; if (S.s === 'with' || S.s === 'against') return; out.push({ text: `${c.short}: ${S.raid ? `houses standing ${T.stand ?? HOUSES.length} of ${HOUSES.length}, least ${SAVE}` : S.s === 'out' ? 'he is looking at the Rani' : c.ask === 'envoy' && T.envoy ? 'a rider with gifts is on his way to him' : T.with >= NEED && S.left >= 60 ? 'watches and waits' : `${S.known || c.ask === 'siege' ? c.wish + ', ' : ''}waits ${clock(Math.max(0, S.left))}`}`, bad: S.left < 60 || !!S.raid || (c.ask === 'envoy' && !!T.envoy), ...(S.s === 'out' && !S.raid ? { bar: S.seen / LOOK[c.ask] } : {}) }); });
    if (T.against) out.push({ text: `Lords against the Rani: ${T.against} (with three, all is lost)`, bad: true });
    out.push({ text: `Keep Rani Rudrama Devi safe${R ? ` (${Math.round((R.hp / R.maxHp) * 100)}%)` : ''}`, bar: R ? R.hp / R.maxHp : 0, bad: !!R && R.hp < R.maxHp * 0.4 }); return out;
  },
  risks: (g) => { const R = mine(g, 0, 'rudrama')[0]; return [R && alive('Rani Rudrama Devi', R), g.task.against > 0 && { text: `Lords against her ${g.task.against} of 3`, bad: true, more: true }]; },

  ending(g) {
    if (g.over === 'victory') return ['The gate is open', 'The gate was open, and the lords who had shut it were gone. From the next day Rani Rudrama Devi had to rule those who had only watched.'];
    if (g.task.end === 'rani') return ['Rani Rudrama Devi is led from the field', 'Rani Rudrama Devi was wounded, and her riders took her away from Warangal. Keep her behind the soldiers in every fight.'];
    if (g.task.end === 'spent') return ['Too few are left', 'The Rani had too few men left to ride before any hall. Let them rest between the fights, and do not fight under the wall.'];
    return ['The lords have decided', 'The gate stayed shut, and the lords who had waited made up their minds against the Rani. Let the lords see the Rani first, and go to the wall after that.'];
  },
};

const wounded = (g, R) => { // she is warned in time: the shared warning of hero() comes at 40 %, and at LEDAWAY her riders take her away
  const T = g.task, q = R.hp / R.maxHp; if (q < 0.6 && !T.hurt) { T.hurt = 1; say(g, 'Rani Rudrama Devi is wounded. Take her behind her soldiers, or her riders will lead her away!', true); ping(g, R); } else if (q > 0.8) T.hurt = 0;
};
const LEDAWAY = 0.15; // the same share stands in js/data.js (rudrama, flees)

// ================================================================ 2. Fifteen Days
// Two walls and a wet ditch. The enemy tries the ditch, throws stones at the earth, comes over the two causeways against the gates and at last fills the ditch in the south.
// Archers behind the wall are the answer to all of it; the horsemen are for the last day, when a hungry army goes home and can be made to hurry.
const C2 = spot(55, 55), P2 = (r, deg) => spot(55 + r * Math.cos(deg * Math.PI / 180), 55 + r * Math.sin(deg * Math.PI / 180));
const round = (R, cx = 55, cy = 55) => { // a round wall in whole tiles: flat where it faces the four winds, small steps in between
  const out = []; let px = null, py = null;
  for (let k = 0; k < 2880; k++) { const t = (k / 2880) * 2 * Math.PI, x = cx + Math.round(R * Math.cos(t)), y = cy + Math.round(R * Math.sin(t)); if (x === px && y === py) continue; if (px !== null && x !== px && y !== py) out.push(Math.abs(Math.hypot(x - cx, py - cy) - R) < Math.abs(Math.hypot(px - cx, y - cy) - R) ? [x, py] : [px, y]); out.push([x, y]); px = x; py = y; }
  return out;
};
const four = (R, c = 55) => ({ west: { at: [c - R, c - 2], side: 'w' }, east: { at: [c + R, c - 2], side: 'e' }, north: { at: [c - 2, c - R], side: 'n' }, south: { at: [c - 2, c + R], side: 's' } }); // the four gates of Warangal look to the four winds
const OUTER = { wall: round(22), gates: four(22) }, STONE = { wall: round(11), gates: four(11) };
export const SIEGE = { C: C2, WEST: P2(18, 180), EAST: P2(18, 0), SOUTH: P2(18.5, 65), FILL: spot(...fortland.marks.Fill), CAMPS: { W: P2(41, 180), E: P2(42, 0), S: P2(42, 65) }, EXIT: spot(17, 60), OUT: { W: P2(27, 180), E: P2(27, 0) }, WAIT: P2(31, 150) };
const DAY = 29, DAYS = 15, BETWEEN = 10, WAIT = { easy: 30, standard: 40, hard: 25 }, FILLWORK = { easy: 1400, standard: 1050, hard: 850 }, CATCH = { easy: 22, standard: 33, hard: 41 }, COLUMN = 52; // seconds to a day; so many of theirs between the walls for so long lose the city; seconds of work by one man to fill the ditch; how many of the army that goes home must be struck down or put to flight; how many go home
const F2 = { easy: 0.75, standard: 1.12, hard: 1.3 }, lot = (g, n) => Math.max(1, Math.round(n * F2[g.difficulty]));
const PLAN = [ // day, what, where, who
  [0.7, 'probe', 150, { spearman: 8, archer: 6 }], [2.4, 'stones', 150], [3.8, 'gate', 'W', { spearman: 7, swordsman: 7, archer: 6, elephant: 2 }], [5.6, 'probe', 300, { swordsman: 6, archer: 6 }],
  [6.4, 'gate', 'E', { spearman: 8, swordsman: 8, archer: 6, elephant: 2 }], [8.6, 'gate', 'W', { spearman: 8, swordsman: 9, archer: 8, elephant: 3 }], [10, 'fill', 45, { spearman: 12, archer: 8 }], [11.1, 'fill', 45, { spearman: 8 }],
  [12.1, 'fill', 45, { spearman: 8, archer: 4 }], [12.4, 'gate', 'E', { spearman: 8, swordsman: 10, archer: 6, elephant: 3 }], [13.3, 'storm', 45, { swordsman: 12, spearman: 8, elephant: 3 }],
];
const shut2 = new WeakMap(), ford = (g, closed) => { const m = g.map; if (!!shut2.get(m) === closed) return; shut2.set(m, closed); for (let k = 0; k < m.terrain.length; k++) if (m.terrain[k] === T_FORD) m.block[k] = closed ? m.block[k] + 1 : Math.max(0, m.block[k] - 1); }; // the ditch in the south, as long as it is not filled
const gateOf = (g, side) => g.ents.find((e) => e.kind === 'building' && !e.dead && e.outer && e.type === 'gate_y' && (side === 'W') === (e.tx < O + 55));

export const warangal = {
  places: SIEGE,
  names: ['Kakatiyas', 'Seunas of Devagiri'], flags: ['kakatiya', 'yadava'], weather: 'fair', builds: ['farm', 'house', 'tower'], folk: true, most: 110, // a city under siege: its people work the fields between the walls, and it trains its own soldiers
  land: fortland.with({ starts: [[55, 55], fortland.marks.Camp], wells: 0, soil: [1.1, 0.94, 0.78], keep: (x, y) => Math.hypot(x - 55, y - 55) < 31 || Object.values(SIEGE.CAMPS).some((c) => Math.hypot(x + O - c.x, y + O - c.y) < 9), sights: [['pond', 55, 62], ['well', 50, 49], ['herostone', 60, 61], ['cart', 39, 60], ['haystack', 68, 40]] }),
  story: 'King Mahadeva of Devagiri stood before Warangal with his horsemen and his elephants. He was used to winning. But Rani Rudrama Devi knew every stone here. Her father had begun the inner wall, and she had made it higher. Outside it she had thrown up a second wall of earth, with a wide ditch full of water. Nobody had tried them yet. King Mahadeva could not stay for ever, because his men had to eat. She meant to hold for fifteen days, and then to open the gates and see how fast he could ride.',
  hint: 'Hold both walls for fifteen days, keep the horsemen fresh for the last day, and ride out when the enemy has nothing left to eat. This siege is told only in a chronicle written three hundred years later.',
  truth: '<b>What happened at Warangal:</b> Rani Rudrama Devi beat King Mahadeva’s attack back. Inscriptions speak for it, one of them at Bidar, and it seems that she took some of his land as well. The fifteen days, a chase to Devagiri and ten million pieces of gold stand only in the book of the 17th century. It also counts four hundred thousand dead enemies, which cannot be true. King Mahadeva’s own writers tell that he won, and that he let her go because he did not like to kill a woman. Both sides wanted the last word. The two walls and the ditch can still be seen.',

  setup(g) {
    begin(g, { n: 0, parties: 0, fill: 0, in: 0, said: {}, caught: 0, away: 0 }); for (const p of g.players) p.popCap = 400;
    clear(g, (e) => far(e, C2) < 30 || Object.values(SIEGE.CAMPS).some((c) => far(e, c) < 8));
    ramparts(g, { plan: OUTER }, 0); for (const e of g.ents) if (e.kind === 'building') { e.outer = 1; e.style = 1; } // the wall of earth: until it has a picture of its own, the palisade of the first age
    ramparts(g, { plan: STONE }, 0);
    for (const e of g.ents) if (e.kind === 'building') { const gate = e.type.startsWith('gate_'); if (e.outer && e.type === 'gate_y') { e.hp = e.maxHp = 1500; } else if (e.outer && far(e, SIEGE.SOUTH) < 4.6) { e.weak = 1; e.hp = e.maxHp = 620; } else if (e.outer && far(e, P2(22, 215)) < 3.5) { e.butt = 1; e.hp = e.maxHp = 90000; } else calm(e); }
    for (const [k, x, y] of [['tower', 36, 50], ['tower', 36, 59], ['tower', 73, 50], ['tower', 73, 59]]) raise(g, k, 0, O + x, O + y);
    homes(g, [['town', 53, 49], ['house', 48, 50], ['house', 49, 58], ['house', 60, 48], ['storehouse', 59, 59], ['house', 55, 61], ['barracks', 40, 44], ['house', 46, 39], ['house', 52, 37], ['house', 60, 38], ['market', 66, 42], ['house', 70, 46], ['stable', 68, 64], ['house', 62, 70], ['house', 54, 72], ['house', 46, 70], ['house', 40, 64], ['range', 41, 68], ['house', 66, 68], ['house', 45, 66], ['house', 66, 38]], 0);
    for (const [name, c] of Object.entries(SIEGE.CAMPS)) for (const [x, y] of [[-4, -3], [1, -5], [4, 2], [-3, 4], [2, 6]]) calm(raise(g, 'camp', 1, Math.floor(c.x) + x, Math.floor(c.y) + y));
    for (const b of g.ents) if (b.kind === 'building') b.seen = true; know(g, fortland.open); mapped(g); ford(g, true);
    const R = put(g, 'rudrama', 0, C2.x + 1, C2.y + 2)[0]; R.umbrella = true;
    const [A, S, W, G, H, J] = { easy: [21, 11, 11, 5, 12, 5], standard: [20, 10, 10, 5, 12, 5], hard: [16, 8, 8, 4, 10, 4] }[g.difficulty]; // the garrison at the start: 65, 62, 50
    ranks(g, 'archer', 0, C2.x - 14, C2.y - 3, A, 4); ranks(g, 'spearman', 0, C2.x - 14, C2.y + 5, S, 4); ranks(g, 'swordsman', 0, C2.x + 13, C2.y - 5, W, 4); ranks(g, 'guardsman', 0, C2.x + 13, C2.y + 3, G, 3); ranks(g, 'horseman', 0, C2.x - 2, C2.y + 13, H, 6); ranks(g, 'rajput', 0, C2.x - 2, C2.y + 17, J, 5); this.dress(g);
    Object.assign(g.players[0].res, stockOf(g, { food: 900, wood: 400, stone: 200, iron: 500 })); // the stores of a city that knew he was coming
    for (const [x, y] of [[57, 52], [57, 56], [50, 54], [52, 58], [44, 53], [44, 57], [64, 53], [64, 57]]) raise(g, 'farm', 0, O + x, O + y);
    put(g, 'villager', 0, C2.x + 3, C2.y - 1, 8 + rulesOf(g).hands);
    for (const [name, c] of Object.entries(SIEGE.CAMPS)) for (const u of station([...ranks(g, 'spearman', 1, c.x, c.y - 1, lot(g, 6), 6), ...ranks(g, 'archer', 1, c.x, c.y + 1, lot(g, 5), 5)])) u.camp = name;
    const M = put(g, 'mahadeva', 1, SIEGE.CAMPS.S.x + 1, SIEGE.CAMPS.S.y + 3)[0]; M.umbrella = true; M.camp = 'S'; station([M]);
    g.events.push({ type: 'tour', places: [C2, SIEGE.OUT.W, SIEGE.FILL, C2] });
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, dt = g.time - (T.at ?? g.time); T.at = g.time; mend(g); this.dress(g);
    const R = hero(g, 'rudrama', 'Rani Rudrama Devi'), done = (end, over) => { T.end = end; g.over = over; }, us = soldiers(g, 0), foes = mine(g, 1).filter((u) => !u.fled), day = g.time / DAY; for (const b of g.ents) if (b.kind === 'building' && !b.dead && b.owner === 0 && b.type === 'farm' && b.amount < 80) b.amount = b.def.food; if (g.time > 44 && !T.said.gold) { T.said.gold = 1; say(g, 'There is no gold to mine at Warangal: the stores must last for the fifteen days. The fields between the walls are sown again by themselves.'); } if (g.time > 14 && !T.said.stores) { T.said.stores = 1; say(g, 'The stores of Warangal are full. Send the villagers to the fields, and train soldiers in the barracks, the range and the stable before the first attack. When there is no more room, new houses must be built.'); ping(g, C2); } T.day = Math.min(DAYS, Math.floor(day) + 1);
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; };
    if (!R) return done('rani', 'defeat'); wounded(g, R); ford(g, T.fill < 1);
    for (const u of us) if (u.hp < u.maxHp && !u.path && g.time - (u.lastHit || -99) > (lvl === 'hard' || u.def.cls === 'cav' ? 8 : 4) && far(u, C2) < 22) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * (lvl === 'hard' ? 0.01 : u.def.cls === 'cav' ? 0.004 : 0.03)); // a horse that was ridden out early is not fresh on the last day // behind the walls there is rest and food
    for (const u of mine(g, 1)) if (u.home) { walk(g, u, u.home, 3); if (far(u, u.home) < 5 || g.time > u.since + 60) leave(g, u); }
    const homeward = (men, to) => { for (const u of men) { u.home = to; u.since = g.time; u.fled = true; u.order = null; u.party = 0; } };

    if (!T.chase) {
      // ---- what the enemy tries, day by day
      const next = PLAN[T.n]; if (next && day >= next[0]) {
        T.n++; const [, what, where, who] = next, id = ++T.parties, from = where === 'W' ? SIEGE.CAMPS.W : where === 'E' ? SIEGE.CAMPS.E : where === 45 ? SIEGE.CAMPS.S : P2(40, where), men = [];
        if (what === 'stones') { for (const d of [211, 219]) for (const u of put(g, 'thrower', 1, P2(30.5, d).x, P2(30.5, d).y)) { u.party = id; u.what = 'stones'; u.until = g.time + 80; men.push(u); } for (const u of ranks(g, 'spearman', 1, P2(32, 215).x, P2(32, 215).y, lot(g, 6), 6)) { u.party = id; u.what = 'stones'; u.until = g.time + 80; station([u]); } say(g, 'They are bringing up stone throwers in the north-west.', true); ping(g, P2(30, 215)); }
        else if (what === 'fill' && T.fill >= 1) { /* nothing is left to fill */ } else if (what !== 'storm' || T.fill >= 1) {
          let row = 0; for (const [type, n] of Object.entries(who)) { for (const u of ranks(g, type, 1, from.x + (what === 'fill' ? -6 : 0), from.y + row - 3, type === 'elephant' ? n : lot(g, n), 6)) { u.party = id; u.what = what; u.to = where; u.until = g.time + (what === 'probe' ? 55 : what === 'fill' ? 999 : 80); men.push(u); } row += 2; }
          if (what === 'gate') { say(g, `They are coming over the ${where === 'W' ? 'western causeway, at the upper left,' : 'eastern causeway, at the lower right,'} with elephants!`, true); ping(g, SIEGE.OUT[where]); }
          if (what === 'fill') { if (!once('fill', 'They are filling the ditch in the south. Archers, there!', SIEGE.FILL, true)) { say(g, 'More men with baskets of earth in the south!', true); ping(g, SIEGE.FILL); } }
          if (what === 'storm') { say(g, 'The ditch in the south is full. They are coming over it to the wall of earth!', true); ping(g, SIEGE.FILL); }
        } else once('nostorm', 'The ditch in the south is still water. Their attack does not come.', SIEGE.FILL);
      }
      for (const [q, name] of [['W', 'western'], ['E', 'eastern']]) if (g.time > 5 && !gateOf(g, q)) once('open' + q, `The ${name} gate is broken and stays open. Keep men there until the last day.`, q === 'W' ? SIEGE.WEST : SIEGE.EAST, true);
      if (day >= 10) once('ten', 'Ten days. Their carts come back empty from the villages.');
      const work = []; for (const u of foes) if (u.party) {
        const near_ = us.filter((v) => far(u, v) < (u.def.range > 2 ? u.def.range + 0.5 : 2.2)).sort((a, b) => far(a, u) - far(b, u))[0], busy = u.order && u.order.t === 'attack';
        if (g.time > u.until) { homeward([u], u.what === 'stones' ? P2(42, 215) : typeof u.to === 'string' ? SIEGE.CAMPS[u.to] : u.to === 45 ? SIEGE.CAMPS.S : P2(42, u.to)); continue; }
        if (u.what === 'probe') { const at = P2(26.9, u.to + ((u.id % 9) - 4) * 2.2); if (far(u, at) > 1.5 && !busy) walk(g, u, at, 1.2); else { once('ditch', 'They are at the ditch. They did not think that it would be so wide.', at); if (near_ && !busy) g.cmdAttack([u], near_); } }
        else if (u.what === 'stones') { if (u.type === 'thrower') { const b = g.ents.filter((e) => e.butt && !e.dead)[u.id % 3]; if (b && !busy) g.cmdAttack([u], b); if (g.time > u.until - 50) once('swallow', 'The earth wall swallows their stones. Not one has come through.', P2(22, 215)); } else if (near_ && !busy) g.cmdAttack([u], near_); }
        else if (u.what === 'gate') { const gate = gateOf(g, u.to), inner = u.to === 'W' ? SIEGE.WEST : SIEGE.EAST; if (gate) { if (u.def.cls === 'elephant' || (u.def.range < 2 && !near_ && u.id % 2)) { if (!busy || u.order.id !== gate.id) g.cmdAttack([u], gate); } else if (near_) { if (!busy) g.cmdAttack([u], near_); } else walk(g, u, { x: SIEGE.OUT[u.to].x + ((u.id % 5) - 2) * 0.8, y: SIEGE.OUT[u.to].y + ((u.id % 7) - 3) * 0.8 }, 1.5); } else { u.until = Math.max(u.until, g.time + 40); if (!u.order) g.cmdMove([u], inner.x, inner.y, true); } }
        else if (u.what === 'fill') { const at = { x: SIEGE.FILL.x + 1.45 + ((u.id % 5) - 2) * 0.8, y: SIEGE.FILL.y + 1.45 - ((u.id % 5) - 2) * 0.8 + (u.id % 2) * 0.7 }; if (T.fill >= 1) { u.until = 0; continue; } if (u.def.range > 2) { if (near_) { if (!busy) g.cmdAttack([u], near_); } else walk(g, u, { x: at.x + 1.5, y: at.y + 1.5 }, 1.5); } else if (far(u, at) > 1.6) walk(g, u, at, 1.2); else { still(u); work.push(u); } }
        else if (u.what === 'storm') { const b = g.ents.filter((e) => e.weak && !e.dead).sort((p, q) => far(p, u) - far(q, u))[0]; if (b) { if (u.def.cls === 'elephant') { if (!busy || u.order.id !== b.id) g.cmdAttack([u], b); } else if (near_) { if (!busy) g.cmdAttack([u], near_); } else walk(g, u, { x: SIEGE.FILL.x - 2 + (u.id % 4), y: SIEGE.FILL.y - 2 + (u.id % 3) }, 1.5); } else { u.until = Math.max(u.until, g.time + 50); if (!u.order) g.cmdMove([u], SIEGE.SOUTH.x - 3, SIEGE.SOUTH.y - 3, true); } }
      }
      if (T.fill < 1 && work.length) { T.fill = Math.min(1, T.fill + work.length * dt / FILLWORK[lvl]); if (T.fill > 0.5) once('half', 'The ditch in the south is half full. Shoot the men with the baskets!', SIEGE.FILL, true); if (T.fill >= 1) { say(g, 'They have filled the ditch in the south!', true); ping(g, SIEGE.FILL); } }
      T.works = work.length;
      for (const u of foes) if (u.camp && !u.party) { guard(g, [u], 8); if (!u.order) { const foe = near(g, 0, u, 7)[0]; if (foe) g.cmdAttack([u], foe); } }
      // ---- between the two walls
      const inside = foes.filter((u) => far(u, C2) < 20.5).length; T.inside = inside; if (inside) once('in', 'They are between the two walls! Throw them out!', C2, true);
      T.in = inside >= BETWEEN ? T.in + dt : Math.max(0, T.in - dt * 0.5); if (T.in >= WAIT[g.difficulty || 'standard']) return done('between', 'defeat');
      if (day >= DAYS) { // ---- the fifteenth day
        T.chase = g.time; say(g, 'Fifteen days. They are taking down the first tents.'); ping(g, SIEGE.CAMPS.S); T.riders = us.filter((u) => u.def.cls === 'cav' && !u.def.hero).length;
        for (const u of foes) if (!u.def.hero && far(u, C2) > 21) { u.goes = 1; u.party = 0; u.camp = 0; u.order = null; u.from = u.x - u.y > 6 ? 'E' : u.x < C2.x - 20 ? 'W' : 'S'; }
        const have = foes.filter((u) => u.goes).length; for (const [name, n] of [['S', 0.5], ['E', 0.3], ['W', 0.2]]) { const c = SIEGE.CAMPS[name], k = Math.max(0, Math.round((COLUMN - have) * n)); for (const u of [...ranks(g, 'spearman', 1, c.x - 2, c.y - 2, Math.ceil(k * 0.4), 6), ...ranks(g, 'swordsman', 1, c.x - 2, c.y, Math.floor(k * 0.3), 6), ...ranks(g, 'horseman', 1, c.x - 2, c.y + 2, k - Math.ceil(k * 0.4) - Math.floor(k * 0.3), 6)]) { u.goes = 1; u.from = name; } }
        for (const u of mine(g, 1)) if (u.goes) { u.hp = Math.max(1, Math.round(u.hp * 0.55)); u.wait = g.time + (lvl === 'easy' ? 20 : 11) + (u.id % 5) * 3; } T.column = mine(g, 1).filter((u) => u.goes).length;
        if (T.riders < 8) say(g, 'Too few horsemen are left to follow King Mahadeva far.', true);
      }
      return;
    }
    // ---- he goes home: how fast?
    const t = g.time - T.chase, M = mine(g, 1, 'mahadeva')[0]; T.inside = 0; if (t > 12) { if (T.riders >= 8) once('open', 'Open the gates! All horsemen, after them!', SIEGE.OUT.W); else once('open', 'The walls have held. That is enough.', C2); } if (t > 55) once('road', 'The road to Devagiri is full of what they have thrown away.', SIEGE.EXIT);
    const road = (u) => (u.from === 'E' ? [P2(34, 45), P2(35, 90), P2(38, 135), SIEGE.EXIT] : u.from === 'W' ? [SIEGE.EXIT] : [P2(35, 90), P2(38, 135), SIEGE.EXIT]);
    let going = 0; for (const u of mine(g, 1)) if (u.goes) {
      if (u.fled) { u.goes = 0; homeward([u], SIEGE.EXIT); continue; } going++; if (g.time < u.wait) continue;
      const way = road(u); u.leg ??= 0; while (u.leg < way.length - 1 && far(u, way[u.leg]) < 4) u.leg++; if (far(u, SIEGE.EXIT) < 4) { T.away++; leave(g, u); continue; }
      const foe = us.filter((v) => far(u, v) < 1.8)[0]; if (foe && u.id % 3 === 0) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], foe); } else walk(g, u, way[u.leg], 2);
    }
    T.caught = Math.max(T.caught, T.column - going - T.away); T.going = going;
    if (M && !M.fled) { if (t > 30) walk(g, M, SIEGE.EXIT, 3); if (far(M, SIEGE.EXIT) < 5) leave(g, M); } else if (M) { once('king', 'King Mahadeva’s elephant has turned. He is riding for Devagiri as fast as it will carry him.', M); homeward([M], SIEGE.EXIT); }
    if (T.caught >= CATCH[lvl] || (M && M.fled && t > 20)) return done('chased', 'victory'); if (going + T.caught < CATCH[lvl]) return done('away', 'victory'); // the walls have held: that is the victory. The chase only decides how he goes home
  },
  dress(g) { for (const u of mine(g, 0)) if (u.def.cls === 'cav' && !UNITS[u.type].hero && g.difficulty !== 'easy') { if (!g.task.chase && far(u, C2) > 24 && !u.spent) { u.spent = 1; if (!g.task.said.spent) { g.task.said.spent = 1; say(g, 'The horsemen who leave the walls before the last day tire their horses. Keep the others inside.', true); ping(g, u); } } if (u.spent) called(u, UNITS[u.type].name, 'His horse was ridden out beyond the ditch before the last day, and it is tired now.', { speed: UNITS[u.type].speed * 0.5 }); }
    for (const u of mine(g, 0, 'archer')) called(u, 'Archer of Warangal', 'He has stood on this wall since it was built, and he knows how far it is to every stone beyond the ditch.', { range: 7 }); for (const u of mine(g, 1)) if (u.goes && !u.def.hero) called(u, UNITS[u.type].name, 'A hungry soldier of Devagiri on the way home. He would rather walk than fight.', { speed: u.def.cls === 'cav' ? (g.difficulty === 'hard' ? 3.3 : 3.0) : g.difficulty === 'hard' ? 2.75 : 2.45, flees: 0.5 }); },

  tide: (g) => 1 - Math.min(1, g.task.fill),
  rings(g) { const T = g.task, out = []; if (T.chase) return [{ ...SIEGE.EXIT, r: 5, bad: true }]; if (T.works || (T.fill > 0 && T.fill < 1)) out.push({ ...SIEGE.FILL, r: 4, bad: true }); return out; },
  tasks(g) {
    const T = g.task, R = mine(g, 0, 'rudrama')[0], riders = soldiers(g, 0).filter((u) => u.def.cls === 'cav' && !u.def.hero).length, lvl = g.difficulty, out = [];
    if (!T.chase) { out.push({ text: `Hold Warangal for fifteen days: day ${T.day || 1}`, bar: Math.min(1, g.time / (DAY * DAYS)) }); if (T.fill > 0) out.push({ text: T.fill >= 1 ? 'The ditch in the south is filled' : `The ditch in the south: ${Math.round(T.fill * 100)}% filled`, bar: T.fill, bad: true }); if (T.inside) out.push({ text: `Enemies between the walls: ${T.inside} (with ${BETWEEN}, the city falls in ${clock(Math.max(0, WAIT[g.difficulty || 'standard'] - T.in))})`, bad: true }); const tired = mine(g, 0).filter((u) => u.spent && !u.fled).length; out.push({ text: `Horsemen kept for the last day: ${riders - tired} fresh${tired ? `, ${tired} tired` : ''}`, bad: riders - tired < 10 }); }
    else out.push({ text: `Then drive King Mahadeva’s army away: ${T.caught} of ${CATCH[lvl]} struck down or put to flight`, bar: Math.min(1, T.caught / CATCH[lvl]) }, { text: `Still on the road: ${T.going ?? T.column}, away: ${T.away}`, bad: true });
    out.push({ text: `Keep Rani Rudrama Devi safe${R ? ` (${Math.round((R.hp / R.maxHp) * 100)}%)` : ''}`, bar: R ? R.hp / R.maxHp : 0, bad: !!R && R.hp < R.maxHp * 0.4 }); return out;
  },
  risks: (g) => { const R = mine(g, 0, 'rudrama')[0]; return [R && alive('Rani Rudrama Devi', R), g.task.inside > 0 && { text: `Between the walls ${g.task.inside} of ${BETWEEN}`, bad: true, more: true }]; },

  ending(g) {
    if (g.over === 'victory' && g.task.end === 'away') return ['The walls have held', 'The walls had held for fifteen days. King Mahadeva’s army marched home in good order, and it never came again. Fresh horsemen on the last day would have made him hurry.'];
    if (g.over === 'victory') return ['King Mahadeva rides home', 'King Mahadeva was riding home, and he was in a hurry. Nobody had tried the walls before. Now they had held.'];
    if (g.task.end === 'rani') return ['Rani Rudrama Devi is led from the wall', 'Rani Rudrama Devi was wounded and carried into the inner fort. Keep her away from the gates when the elephants come.'];
    if (mine(g, 0).filter((u) => u.def.cls === 'cav' && !u.def.hero).length >= 8) return ['Between the walls', 'The enemy stood between the two walls. Put the archers on the wall where the enemy comes, and the foot soldiers behind the gate that he attacks.'];
    return ['Between the walls', 'The enemy stood between the two walls, and the Rani’s horsemen were spent too early. Keep them for the last day.'];
  },
};

// ================================================================ 3. The Old Queen
// November 1289, in the camp near Chandupatla. The Rani is old and is carried in her chair; nobody strikes at her, and she strikes at nobody. But the soldiers who can see her stand: whoever
// fights further than NEAR tiles from her (or from her general Mallikarjuna, who holds them a little less far) loses heart and runs; if she comes to him before he is gone, he turns round.
// Amba-deva comes from three sides, and his riders shut the road to Warangal: the messenger to her grandson must get through, and the camp must stand until evening.
const pm = (n) => spot(...plain.marks[n]);
export const CAMP = { TENT: pm('Tent'), LEFT: spot(47, 64), RIGHT: spot(63, 48), FRONT: spot(63, 64), BLOCK: pm('Block'), ROAD: pm('Road'), VILLAGE: pm('Chandupatla'), FROM: { L: spot(31, 80), R: spot(80, 31), F: spot(82, 83) }, RIDERS: spot(74, 26), HUNTERS: spot(33, 38), AWAY: spot(40, 38) };
export const EVENING = 500, NEAR = 8.5, GENERAL = 6, LEAST = 10, READY = 150;
const HEART = { easy: 20, standard: 16, hard: 9.6 }, F3 = { easy: 0.55, standard: 0.71, hard: 0.75 }, lot3 = (g, n) => Math.max(1, Math.round(n * F3[g.difficulty])); // HEART: seconds a pressed man holds without her; the gentle knob
const WAITS = { x: CAMP.TENT.x - 5, y: CAMP.TENT.y - 5 }, SIDES = { L: 'left', R: 'right', F: 'front' }, POST = { L: CAMP.LEFT, R: CAMP.RIGHT, F: CAMP.FRONT };
const COMING = [ // second, side, who
  [70, 'F', { spearman: 8, swordsman: 6 }], [110, 'road', { horseman: 8 }], [150, 'L', { swordsman: 8, archer: 5 }], [210, 'R', { spearman: 8, horseman: 5 }], [270, 'F', { swordsman: 8, archer: 6 }], [272, 'L', { spearman: 6 }],
  [330, 'R', { swordsman: 8, archer: 5 }], [332, 'L', { horseman: 6, swordsman: 4 }], [390, 'F', { spearman: 8, swordsman: 4 }], [392, 'R', { swordsman: 7 }], [394, 'L', { spearman: 7 }], [440, 'F', { horseman: 8, swordsman: 8, ambadeva: 1 }],
];

const MSG = ['They are putting up the Rani’s tent on the rise, where everyone can see it.', 'General Mallikarjuna asks Rani Rudrama Devi once more to go. She asks him for his arm instead.', 'Dust in the south. That is Amba-deva.', 'The left side is giving way. Go there, and they will turn round.', 'The messenger needs an open road. Hold it for him!', 'General Mallikarjuna is wounded. The men are looking at the Rani.', 'The messenger is through. Warangal will know in time.'], GOALS = ['Hold the camp until evening', 'Bring the messenger to the road to Warangal', 'No soldier near the Rani runs away'];
export const chandupatla = {
  places: CAMP,
  names: ['Kakatiyas', 'Amba-deva’s men'], flags: ['kakatiya', 'kakatiya'], weather: 'fair', nobuild: true, notrain: true, folk: true, most: 90,
  land: plain.with({ starts: [plain.marks.Tent, plain.marks.South], wells: 0, soil: [1.08, 0.95, 0.8], sights: [['well', 51, 52], ['cart', 58, 52], ['haystack', 50, 58], ['herostone', 39, 37]] }),
  story: 'The lord Amba-deva had once called himself a pillar of the Rani’s kingdom. Now he ruled the south as if there were no queen, and every army that she sent came back smaller. Rani Rudrama Devi did not give up. She was old, and nobody would have blamed her for staying at home. Her general Mallikarjuna had asked her to. But the soldiers marched differently when they saw her. So she was here, in the camp near Chandupatla. Her grandson Prataparudra was safe in Warangal. Everything she did that day, she did for him.',
  hint: 'Keep the Rani close to the soldiers so that they stand, and hold until the messenger to her grandson is safely away.',
  truth: '<b>What happened at Chandupatla:</b> a stone in this village, dated 27 November 1289, says that Rani Rudrama Devi and her general Mallikarjuna had died. A soldier gave land in their memory. How they died it does not say. Historians think that Amba-deva’s men killed them. His own inscription boasts of beating Mallikarjuna and is silent about her. One historian believes that he kept silent because killing an old woman would have shamed him. She may have been about eighty and probably did not fight herself. Amba-deva had his reasons too: he had built a state of his own and did not mean to give it back. Prataparudra became king.',

  setup(g) {
    begin(g, { n: 0, said: {}, gone: 0, back: 0, block: 0, sent: 0, late: 0 }); for (const p of g.players) p.popCap = 400;
    clear(g, (e) => far(e, CAMP.TENT) < 15 || far(e, CAMP.BLOCK) < 6);
    for (const [x, y] of [[-3, -3], [2, -4], [-5, 1], [4, 2], [-1, 4]]) calm(raise(g, 'camp', 0, Math.floor(CAMP.TENT.x) + x, Math.floor(CAMP.TENT.y) + y));
    homes(g, [['house', 36, 33], ['house', 39, 32], ['house', 35, 37], ['storehouse', 40, 36]], 0); for (const b of g.ents) if (b.kind === 'building') { calm(b); b.seen = true; }
    know(g, plain.open); mapped(g);
    const R = put(g, 'oldrani', 0, CAMP.TENT.x, CAMP.TENT.y)[0]; R.umbrella = true; R.fled = true;
    put(g, 'mallikarjuna', 0, CAMP.TENT.x + 2, CAMP.TENT.y + 1); const Q = put(g, 'ranimessenger', 0, WAITS.x, WAITS.y)[0]; Q.fled = true;
    for (const [k, p] of Object.entries(POST)) { const big = k === 'F'; for (const u of [...ranks(g, 'spearman', 0, p.x, p.y, big ? 8 : 6, 8), ...ranks(g, 'swordsman', 0, p.x - 1, p.y - 1, big ? 6 : 4, 6), ...ranks(g, 'archer', 0, p.x - 2.2, p.y - 2.2, big ? 6 : 5, 6)]) u.heart = 1; }
    for (const u of [...ranks(g, 'guardsman', 0, CAMP.TENT.x - 3, CAMP.TENT.y + 2, 6, 3), ...ranks(g, 'horseman', 0, CAMP.TENT.x + 3, CAMP.TENT.y - 3, 8, 4)]) u.heart = 1;
    this.dress(g); g.events.push({ type: 'tour', places: [CAMP.TENT, CAMP.FRONT, CAMP.BLOCK, CAMP.TENT] });
  },
  dress(g) {
    for (const u of mine(g, 0, 'mallikarjuna')) called(u, 'Mallikarjuna-nayaka', 'The Rani’s general. He asked her to stay at home. Men who fight beside him do not run.', { flees: 0 });
    for (const u of mine(g, 1, 'ambadeva')) called(u, 'Amba-deva', UNITS.ambadeva.desc, { flees: 0.35 });
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, dt = g.time - (T.at ?? g.time); T.at = g.time; this.dress(g);
    const R = mine(g, 0, 'oldrani')[0], M = mine(g, 0, 'mallikarjuna')[0], Q = mine(g, 0, 'ranimessenger')[0], done = (end, over) => { T.end = end; g.over = over; };
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; };
    const foes = mine(g, 1).filter((u) => !u.fled), us = mine(g, 0).filter((u) => !u.def.hero && u.type !== 'ranimessenger' && u.type !== 'oldrani');
    if (R) { R.fled = true; if (R.order && R.order.t === 'attack') still(R); } // nobody strikes at her, and she strikes at nobody
    if (g.time > 12) once('tent', MSG[0], CAMP.TENT); if (g.time > 30) once('arm', MSG[1], CAMP.TENT); if (g.time > 50) once('dust', MSG[2], CAMP.FROM.F, true); if (g.time > 60) once('ringed', 'Nobody runs who stands in the ring round Rani Rudrama Devi, or in the smaller ring round General Mallikarjuna.', M || CAMP.TENT);
    keepPlaces(g, us.filter((u) => !u.ran), [...(R ? [{ x: R.x, y: R.y, r: NEAR }] : []), ...(M ? [{ x: M.x, y: M.y, r: GENERAL }] : [])], 5); // after a chase they go back into the ring
    // ---- Amba-deva comes
    const next = COMING[T.n]; if (next && g.time >= next[0]) {
      T.n++; const [, side, who] = next, road = side === 'road', from = road ? CAMP.RIDERS : CAMP.FROM[side]; let row = 0;
      for (const [type, n] of Object.entries(who)) { for (const u of ranks(g, type, 1, from.x, from.y + row, type === 'ambadeva' ? 1 : lot3(g, n), 6)) { u.side = side; if (type === 'ambadeva') u.umbrella = true; } row += 2; }
      if (road) { say(g, 'Amba-deva’s riders have gone round the camp and shut the road to Warangal. Bring the Rani a little nearer to it, and the soldiers there will stand.', true); ping(g, CAMP.BLOCK); }
      else if (who.ambadeva) { say(g, 'Amba-deva himself is coming, with all his horsemen.', true); ping(g, from); } else { if (side !== 'F' && g.time - (T.sides || -99) > 5) { T.sides = g.time; say(g, `Amba-deva’s men are coming from the ${SIDES[side]}.`, true); } ping(g, POST[side]); }
    }
    if (g.time > 200 && g.time - T.late > 75 && !T.sent && foes.some((u) => u.side === 'road')) { T.late = g.time; for (const u of ranks(g, 'horseman', 1, CAMP.RIDERS.x, CAMP.RIDERS.y, lot3(g, 3), 3)) u.side = 'road'; }
    for (const u of foes) {
      if (u.side === 'road' && !T.sent) { if (!u.at) { walk(g, u, CAMP.BLOCK, 3); if (far(u, CAMP.BLOCK) < 4) { u.at = 1; station([u]); u.post = { x: CAMP.BLOCK.x + ((u.id % 5) - 2), y: CAMP.BLOCK.y + ((u.id % 3) - 1) }; } } else if (Q && !Q.fled && far(u, Q) < 13) hunt(g, [u], Q, 13); else { guard(g, [u], 8); if (!u.order) { const v = near(g, 0, u, 7)[0]; if (v) g.cmdAttack([u], v); } } }
      else if (u.side === 'hunt' && Q && !Q.fled) hunt(g, [u], Q, 40);
      else hunt(g, [u]);
    }
    T.block = foes.filter((u) => u.side === 'road' && far(u, CAMP.BLOCK) < 12).length;
    // ---- the messenger
    if (Q) {
      const out = far(Q, CAMP.TENT) > 10 && far(Q, CAMP.ROAD) < far(CAMP.TENT, CAMP.ROAD) - 6; if (!T.sent) Q.fled = !out; // he has set out only when he rides north
      if (g.time <= READY) { called(Q, 'Messenger to Warangal', 'He waits by the Rani’s tent until her letter is written.', { unarmed: true }); if (far(Q, WAITS) > 1.5) walk(g, Q, WAITS, 1); } else if (Q.def !== UNITS.ranimessenger) Q.def = UNITS.ranimessenger;
      if (g.time > READY) if (once('letter', 'The letter to Prataparudra is written. The messenger waits for an open road.', CAMP.ROAD)) ping(g, Q);
      if (out && !T.rode) { T.rode = g.time; say(g, MSG[4]); ping(g, CAMP.ROAD); }
      if (T.rode && !T.trap && far(Q, CAMP.BLOCK) < 7) { T.trap = 1; say(g, 'Riders from behind the village! They want the messenger.', true); ping(g, CAMP.HUNTERS); for (const u of ranks(g, 'horseman', 1, CAMP.HUNTERS.x, CAMP.HUNTERS.y, lot3(g, 7), 4)) u.side = 'hunt'; }
      if (!T.sent && far(Q, CAMP.ROAD) < 4) { T.sent = g.time; say(g, MSG[6]); leave(g, Q); for (const u of foes) if (u.side === 'hunt' || u.side === 'road') u.side = 'L'; }
    } else if (!T.sent) return done('road', 'defeat');
    // ---- who stands, who runs
    if (M) T.general = 1; else if (T.general === 1) { T.general = 2; say(g, MSG[5], R, true); }
    let stand = 0; for (const u of us) {
      u.heart ??= 1; const byRani = R && far(u, R) < NEAR, held = byRani || (M && far(u, M) < GENERAL);
      if (u.ran) { u.fled = true; if (byRani && far(u, CAMP.AWAY) > 3) { u.ran = 0; u.fled = false; u.heart = 0.6; still(u); T.back++; T.gone--; once('turn', 'They have seen the Rani. They turn round and stand.', u); continue; } walk(g, u, CAMP.AWAY, 2); if (far(u, CAMP.AWAY) < 3) leave(g, u); continue; }
      stand++; const pressed = g.time - (u.lastHit || -99) < 4 || foes.some((v) => far(u, v) < 5);
      if (byRani && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 5) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.012 * dt); // under her eyes they bind their wounds and stand up again
      if (held) u.heart = Math.min(1, u.heart + dt / 6); else if (pressed) u.heart -= (dt / HEART[lvl]) * (u.hp < u.maxHp * 0.5 ? 2 : 1); else u.heart = Math.min(1, u.heart + dt / 25);
      if (u.heart <= 0) { u.ran = g.time; u.fled = true; still(u); T.gone++; const side = far(u, CAMP.BLOCK) < 14 || far(u, CAMP.VILLAGE) < 14 ? 'road' : Object.keys(POST).sort((a, b) => far(u, POST[a]) - far(u, POST[b]))[0];
        if (side === 'L') once('left', MSG[3], CAMP.LEFT, true); else if (g.time - (T.cry || -99) > 25) { T.cry = g.time; say(g, side === 'road' ? 'The men on the road are running. Nobody there can see the Rani.' : (side === 'F' ? 'The front is giving way.' : 'The right side is giving way.') + ' They cannot see the Rani from there.', true); ping(g, u); } }
    }
    T.stand = stand; T.waver = us.filter((u) => !u.ran && u.heart < 0.5).length;
    if (stand < LEAST) return done('camp', 'defeat');
    if (g.time >= EVENING) return T.sent ? done('evening', 'victory') : done('road', 'defeat');
  },

  night: (g) => Math.max(0, Math.min(0.6, ((g.time - EVENING * 0.7) / (EVENING * 0.3)) * 0.6)),
  rings(g) { const T = g.task, R = mine(g, 0, 'oldrani')[0], M = mine(g, 0, 'mallikarjuna')[0], out = []; if (R) out.push({ x: R.x, y: R.y, r: NEAR }); if (M) out.push({ x: M.x, y: M.y, r: GENERAL }); if (!T.sent && g.time > READY) out.push({ ...CAMP.ROAD, r: 4 }); if (!T.sent && T.block) out.push({ ...CAMP.BLOCK, r: 5, bad: true }); return out; },
  tasks(g) {
    const T = g.task, out = [{ text: `${GOALS[0]}: ${clock(Math.max(0, EVENING - g.time))}`, bar: Math.min(1, g.time / EVENING) }];
    out.push(T.sent ? `${GOALS[1]}: he is away` : { text: `${GOALS[1]}${g.time <= READY ? `: the letter is being written, ${clock(READY - g.time)}` : T.block ? `: ${T.block === 1 ? '1 rider holds' : `${T.block} riders hold`} it` : ': the road is open'}`, bad: T.block > 0 });
    out.push({ text: `Soldiers who stand: ${T.stand ?? 0} (at least ${LEAST})${T.gone ? `, ${T.gone} ${T.gone === 1 ? 'has' : 'have'} run` : ''}`, bad: (T.stand ?? 99) < LEAST * 2 });
    if (T.waver) out.push({ text: `Losing heart far from her: ${T.waver}`, bad: true }); return out;
  },
  risks: (g) => [g.task.waver > 0 && { text: `Losing heart ${g.task.waver}`, bad: true, more: true }, !g.task.sent && until('Evening', EVENING - g.time)],

  ending(g) {
    if (g.over === 'victory' && g.task.stand >= 20) return ['Evening', 'It was evening. The camp still stood, and the messenger was far away. The Rani’s grandson had the kingdom, and he had time.'];
    if (g.over === 'victory') return ['Evening', 'It was evening. Only a few soldiers still stood in the camp, but the Rani’s grandson had the kingdom, and he had time.'];
    if (g.task.end === 'camp') return ['The camp is empty', 'The soldiers ran before it was evening, and nobody stood around the Rani’s tent any more. Keep Rani Rudrama Devi close to the side that is giving way.'];
    return ['The road is shut', 'The messenger did not get through, and Warangal heard the news from Amba-deva. Clear the road first, then hold the camp.'];
  },
};
