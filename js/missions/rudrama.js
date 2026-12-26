// The campaign of Rani Rudrama Devi of the Kakatiyas. Stories: docs/writing/rudrama.json (they are spoken: whoever changes one must have it recorded again). Facts and sources: docs/campaigns.md,
// "Rudrama Devi"; the ground: docs/places/<chapter>.md.
// 1. The Lords Who Would Not, about 1262. The gate of Warangal is shut and nobody can break it. Six lords sit in their halls and wait; each waits only so long, and each wants something else
// before he comes out: to look at her, a promise kept, help against the men at his own door, to see who else has come, to be asked before the other side asks, to receive a guest and not an army.
// With four of them behind the Rani somebody inside lifts the bar. Whoever stands before the wall first makes all of them wait less.
import { UNITS } from '../data.js';
import country from '../lands/orugallu.js';
import { O, put, raise, clear, mend, mine, say, soldiers, hero, guard, station, leave, alive, clock, hunt } from './kit.js';
import { far, begin, know, mapped, ping, spot, near, calm } from './pratap_land.js';
import { ramparts, homes } from './shivaji_land.js';

const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : 1.4) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const made = new Map(), called = (u, name, desc, more) => { const k = u.type + name + (more ? JSON.stringify(more) : ''); if (!made.has(k)) made.set(k, { ...UNITS[u.type], name, desc, brief: desc.split('. ')[0].replace(/\.?$/, '.'), ...more }); if (u.def !== made.get(k)) u.def = made.get(k); }; // the same figure under its own name
const walk = (g, u, p, slack = 2.5, fight = false) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'move' && u.order.t !== 'amove') || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3)) g.cmdMove([u], p.x, p.y, fight); };
const FORCE = { easy: 0.7, standard: 1.15, hard: 1.16 }, many = (g, n) => Math.max(1, Math.round(n * FORCE[g.difficulty]));
const mark = (n) => spot(...country.marks[n]), still = (u) => { u.order = null; u.path = null; };

// ================================================================ 1. The Lords Who Would Not
export const START = mark('Road'), GATE = mark('Gate'), MUSTER = mark('Muster'), VILLAGE = mark('Village'), CITY = spot(66, 51), INNER = spot(57, 51), BEFORE = spot(45, 51);
export const LORDS = [
  { unit: 'kannaranayaka', short: 'Kannara-nayaka', at: mark('Kannara'), ask: 'look', wish: 'wants to see the Rani', men: { spearman: 5, archer: 4 }, wait: { easy: 260, standard: 170, hard: 150 } },
  { unit: 'gundayanayaka', short: 'Gundaya-nayaka', at: mark('Gundaya'), ask: 'village', wish: 'save his village', men: { swordsman: 5, horseman: 4 }, wait: { easy: 400, standard: 290, hard: 250 } },
  { unit: 'prasaditya', short: 'Prasaditya', at: mark('Prasaditya'), ask: 'siege', wish: 'rebels at his door', men: { swordsman: 6, archer: 5, rajput: 4 }, wait: { easy: 560, standard: 420, hard: 370 } },
  { unit: 'jannigadeva', short: 'Janniga-deva', at: mark('Janniga'), ask: 'others', wish: 'comes after two others', men: { horseman: 7, archer: 3 }, wait: { easy: 660, standard: 500, hard: 440 } },
  { unit: 'mallikarjuna', short: 'Mallikarjuna-nayaka', at: mark('Mallikarjuna'), ask: 'envoy', wish: 'ask him before the rebels do', men: { spearman: 5, swordsman: 5 }, wait: { easy: 700, standard: 540, hard: 480 } },
  { unit: 'machayanayaka', short: 'Machaya-nayaka', at: mark('Machaya'), ask: 'guest', wish: 'the Rani and six men, no more', men: { spearman: 5, archer: 5 }, wait: { easy: 640, standard: 480, hard: 420 } },
];
export const NEED = 4, RING = 7, GUESTS = 6;
const LOOK = { look: 20, others: 9, envoy: 10, guest: 12 }, HOUSES = [[-5, -3], [-1, -5], [3, -4], [-5, 2], [4, 1], [0, 4]], SAVE = 3; // seconds the lord looks at her; the houses of the village, and how many must stand
const RAID = { easy: [6, 6, 6], standard: [8, 9, 10], hard: [9, 9, 11] }, BLOCK = { spearman: 9, swordsman: 8, archer: 8 }, RELIEF = 10, ENVOY = { easy: 330, standard: 250, hard: 215 }, HURRY = 2.5; // riders at the village, first and second body; before Prasaditya's door; when the envoy leaves; how much faster the lords tire of waiting while your men stand before the wall
const HUNT = [[75, 8], [140, 9], [205, 10], [270, 11], [335, 12], [400, 13], [465, 14], [530, 14]], WALL = { guardsman: 8, spearman: 10, swordsman: 9, archer: 10 }, FRESH = [[24, 10], [50, 11], [76, 12], [102, 12], [128, 13], [154, 13], [180, 14]]; // second, how many riders look for the Rani; the men at the gate; seconds after the bar is lifted, how many more come from the palace
const hall = (c) => ({ x: c.at.x - 2, y: c.at.y - 7 }), door = (c) => ({ x: c.at.x, y: c.at.y - 1.5 });

export const orugallu = {
  places: { START, GATE, MUSTER, VILLAGE, INNER, BEFORE, LORDS }, // for the practice players
  names: ['Kakatiyas', 'Lords in the city'], flags: ['kakatiya', 'kakatiya'], weather: 'fair', nobuild: true, notrain: true, folk: true, most: 90,
  land: country.with({
    starts: [country.marks.Road, country.marks.Warangal], wells: 0, soil: [1.1, 0.94, 0.78],
    keep: (x, y) => Math.hypot(x + O - START.x, y + O - START.y) < 8 || LORDS.some((c) => Math.hypot(x + O - c.at.x, y + O - c.at.y) < 10) || Math.hypot(x + O - VILLAGE.x, y + O - VILLAGE.y) < 9 || Math.hypot(x + O - CITY.x, y + O - CITY.y) < 22 || Math.hypot(x + O - MUSTER.x, y + O - MUSTER.y) < 8,
    sights: [['well', 26, 78], ['haystack', 18, 73], ['cart', 50, 93], ['well', 36, 63], ['haystack', 100, 55], ['cart', 87, 93], ['well', 75, 19], ['haystack', 27, 20], ['pond', 62, 60], ['herostone', 45, 60]],
  }),
  story: '<b>Rani Rudrama Devi</b> was the daughter of King Ganapati. Her father had no son, so he taught her what a king must know, and he gave her a king’s name: Rudradeva Maharaja. Now he was old, and she ruled. Some of the great lords could not bear it. While she was on the road, they shut the gates of Warangal, her own city, behind her. Other lords had not decided yet. They sat in their halls and waited to see what she would do. Ride to them. Let them look at the Rani.',
  hint: 'Ride from hall to hall, help the lords who hesitate, and go to the city when enough of them are with the Rani.',
  truth: '<b>What happened about 1262:</b> there was a revolt when Rani Rudrama Devi came to rule, and she was stronger. Inscriptions show it: several lords later called themselves pillars of the kingdom, or punishers of traitors. The rest is a tale. A book of the 17th century says that two half brothers took Warangal, and that she won it back and had them killed. No older source knows any such brothers. In her inscriptions she bears a man’s name and title. She also gave high posts to soldiers who came from no great family.',

  setup(g) {
    begin(g, { l: LORDS.map((c) => ({ s: 'waits', left: c.wait[g.difficulty], seen: 0 })), with: 0, against: 0, said: {}, hunt: 0, fresh: 0 }); for (const p of g.players) p.popCap = 400;
    clear(g, (e) => far(e, CITY) < 20 || far(e, START) < 7 || LORDS.some((c) => far(e, c.at) < 9) || far(e, VILLAGE) < 8 || far(e, MUSTER) < 6);
    ramparts(g, country, 1); for (const e of g.ents) if (e.kind === 'building' && e.owner === 1) calm(e); // nobody breaks the walls of Warangal, and nobody the gate
    for (const [k, x, y] of [['tower', 53, 44], ['tower', 53, 57]]) calm(raise(g, k, 1, O + x, O + y)); // the watchmen on them have lifted the bar: they do not shoot
    homes(g, [['town', 74, 49], ['house', 63, 38], ['house', 67, 38], ['house', 71, 39], ['house', 75, 41], ['market', 76, 44], ['storehouse', 79, 50], ['barracks', 75, 56], ['house', 75, 61], ['house', 71, 62], ['house', 67, 63], ['house', 63, 63]], 1);
    LORDS.forEach((c, k) => { const h = hall(c), X = Math.floor(h.x), Y = Math.floor(h.y); calm(raise(g, 'town', 0, X, Y)); for (const [x, y] of [[-6, 1], [6, 0], [-7, 6], [8, 5]]) calm(raise(g, 'house', 0, X + x, Y + y)); calm(raise(g, 'storehouse', 0, X + 6, Y - 4)); });
    g.task.houses = HOUSES.map(([x, y]) => { const b = raise(g, 'house', 0, Math.floor(VILLAGE.x) + x * 1.4, Math.floor(VILLAGE.y) + y * 1.4); b.fled = true; b.hp = b.maxHp = 520; return b.id; });
    for (const b of g.ents) if (b.kind === 'building') b.seen = true; know(g, country.open); mapped(g);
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
    if (!R) return done('rani', 'defeat'); if (us.length < 5) return done('spent', 'defeat');
    if (g.time > 4) once('shut', 'The gates of Warangal are shut. The guards will not say on whose order.', GATE); if (g.time > 16) once('halls', 'Six lords sit in their halls and wait. Each of them waits only so long.', LORDS[0].at);
    for (const u of us) if (u.hp < u.maxHp && !u.path && g.time - (u.lastHit || -99) > 8) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.008); // rest heals

    // ---- who has had enough goes home, or into the city
    for (const u of mine(g, 1)) { if (u.home) { walk(g, u, u.home, 3); if (far(u, u.home) < 4 || g.time > u.since + 40) leave(g, u); } else if (u.turned) { if (far(u, INNER) < 9 || T.open) { u.turned = 0; u.wall = 1; station([u]); T.first++; } else walk(g, u, INNER, 4); } }
    const homeward = (men, to) => { for (const u of men) { u.home = to; u.since = g.time; u.fled = true; u.order = null; u.block = u.raid = u.seeks = 0; } };

    // ---- the six halls
    const join = (k, text) => {
      const c = LORDS[k], S = T.l[k], d = door(c); S.s = 'with'; T.with++; let L = mine(g, 0, c.unit)[0] || put(g, c.unit, 0, d.x, d.y)[0]; L.fled = false; L.def = UNITS[c.unit]; L.hp = L.maxHp;
      let row = 0; for (const [type, n] of Object.entries(c.men)) { ranks(g, type, 0, c.at.x + 1, c.at.y + 2 + row, n, 7); row += UNITS[type].cls === 'cav' ? 2 : 1.5; } if (k === 3) put(g, 'ambadeva', 0, d.x + 2, d.y);
      say(g, text); ping(g, c.at); if (T.with === NEED) { say(g, 'Four lords ride with the Rani. Now to Warangal!'); ping(g, GATE); }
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
        if ((S.raid === 2 || S.raid === 3) && g.time > S.more) { const far_ = S.raid === 2; S.raid++; S.more = g.time + 30; for (const u of ranks(g, 'horseman', 1, VILLAGE.x + (far_ ? 1 : 10), VILLAGE.y + (far_ ? 10 : -3), RAID[lvl][S.raid - 2], 5)) u.raid = 1; say(g, far_ ? 'More riders, from the other side of the village!' : 'A third body of riders is at the village!', true); ping(g, VILLAGE); return; }
        for (const u of men) { const foe = near(g, 0, u, 5)[0], o = u.order && g.byId.get(u.order.id); if (foe && (!o || o.kind !== 'unit')) g.cmdAttack([u], foe); else if (!u.order) { const b = houses.sort((p, q) => far(p, u) - far(q, u))[0]; if (b) g.cmdAttack([u], b); } }
        if (houses.length < SAVE) { homeward(men, CITY); return turn(k, 'The village is ash. Gundaya-nayaka shuts his door.', false); }
        if (S.raid === 4 && men.length <= 2) { homeward(men, CITY); for (const b of houses) b.fled = true; return join(k, 'The village stands. Gundaya-nayaka has seen who came to help.'); }
        return; // he does not count the hours while she fights for him
      }
      if (here && S.s === 'waits' && c.ask !== 'siege') {
        if (c.ask === 'others' && T.with < 2) { if (!S.told || g.time > S.told + 30) { S.told = g.time; say(g, 'Janniga-deva will not come out yet. He wants to see who else rides with the Rani.'); } S.known = 1; }
        else if (c.ask === 'guest' && near(g, 0, c.at, 11).length - 1 > GUESTS) { if (!S.told || g.time > S.told + 30) { S.told = g.time; say(g, 'Machaya-nayaka will not open to an army. Let the Rani come with six men at most.', true); } S.known = 1; }
        else { out(); S.known = 1; if (c.ask === 'village') { S.raid = 1; S.t = g.time; say(g, '“Your father kept his word to us,” he tells the Rani. “Do you keep yours?”'); return; } }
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
    const h = HUNT[T.hunt]; if (h && !T.open && g.time > h[0]) { T.hunt++; for (const u of ranks(g, 'horseman', 1, BEFORE.x - 1, BEFORE.y, many(g, h[1]), 4)) u.seeks = 1; if (!once('seek', 'Riders are coming out of Warangal. They are looking for the Rani.', BEFORE, true)) { say(g, 'More riders from the city!', true); ping(g, BEFORE); } }
    hunt(g, foes.filter((u) => u.seeks), R, 60);

    // ---- the gate
    const wall = foes.filter((u) => u.wall), gate = g.ents.find((e) => e.kind === 'building' && !e.dead && e.type.startsWith('gate_')); T.wallmen = wall.length;
    if (!T.open) { guard(g, wall, 6); if (T.with >= NEED && far(R, GATE) < 15 && near(g, 0, GATE, 15).length >= 12) { T.open = g.time; if (gate) { g.stand(gate, false); gate.owner = 0; g.stand(gate, true); } say(g, 'Somebody inside has lifted the bar. To the gate!'); ping(g, GATE); } return; }
    const f = FRESH[T.fresh]; if (f && g.time > T.open + f[0]) { T.fresh++; const men = [...ranks(g, 'swordsman', 1, CITY.x + 1, CITY.y - 2, many(g, Math.ceil(f[1] / 2)), 5), ...ranks(g, 'spearman', 1, CITY.x + 1, CITY.y + 1, many(g, Math.floor(f[1] / 2)), 5)]; for (const u of men) { u.wall = 1; u.post = { x: INNER.x + 5 + (u.id % 4), y: INNER.y - 3 + (u.id % 7) }; g.cmdMove([u], u.post.x, u.post.y, true); } T.first += men.length; wall.push(...men); say(g, 'More men are running from the palace to the gate!', true); ping(g, CITY); }
    guard(g, wall, 11); for (const u of wall) if (!u.order) { const foe = near(g, 0, u, 8).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); }
    if (T.fresh >= FRESH.length && wall.length <= Math.max(3, T.first * 0.2)) { homeward(wall, spot(79, 47)); if (near(g, 0, INNER, 9).length >= 5) return done('gate', 'victory'); }
  },

  rings(g) {
    const T = g.task, out = []; LORDS.forEach((c, k) => { const S = T.l[k]; if (S.s === 'waits' || S.s === 'out') out.push({ ...c.at, r: RING, bad: S.left < 60 }); if (S.raid) out.push({ ...VILLAGE, r: 8, bad: true }); });
    if (T.with >= NEED) out.push({ ...(T.open ? INNER : GATE), r: T.open ? 9 : 8, bad: !!T.open }); return out;
  },
  tasks(g) {
    const T = g.task, R = mine(g, 0, 'rudrama')[0], out = [{ text: `Win four lords to the Rani’s side: ${T.with} of ${NEED}`, bar: Math.min(1, T.with / NEED) }];
    if (T.with >= NEED) out.push(T.open ? { text: `Take back the gate of Warangal: ${T.wallmen} rebels`, bad: true } : 'Take back the gate of Warangal: bring the Rani and her men before it');
    LORDS.forEach((c, k) => { const S = T.l[k]; if (S.s === 'with' || S.s === 'against') return; out.push({ text: `${c.short}: ${S.raid ? `houses standing ${T.stand ?? HOUSES.length} of ${HOUSES.length}, least ${SAVE}` : S.s === 'out' ? 'he is looking at the Rani' : `${S.known || c.ask === 'siege' ? c.wish + ', ' : ''}waits ${clock(Math.max(0, S.left))}`}`, bad: S.left < 60 || !!S.raid, ...(S.s === 'out' && !S.raid ? { bar: S.seen / LOOK[c.ask] } : {}) }); });
    if (T.against) out.push({ text: `Lords against the Rani: ${T.against} (with three, all is lost)`, bad: true });
    out.push({ text: `Keep Rani Rudrama Devi alive${R ? ` (${Math.round((R.hp / R.maxHp) * 100)}%)` : ''}`, bar: R ? R.hp / R.maxHp : 0, bad: !!R && R.hp < R.maxHp * 0.4 }); return out;
  },
  risks: (g) => { const R = mine(g, 0, 'rudrama')[0]; return [R && alive('Rani Rudrama Devi', R), g.task.against > 0 && { text: `Lords against her ${g.task.against} of 3`, bad: true, more: true }]; },

  ending(g) {
    if (g.over === 'victory') return ['The gate is open', 'The gate was open, and the lords who had shut it were gone. From the next day Rani Rudrama Devi had to rule those who had only watched.'];
    if (g.task.end === 'rani') return ['The Rani is led from the field', 'Rani Rudrama Devi was wounded, and her riders took her away from Warangal. Keep her behind the soldiers when the riders from the city come.'];
    if (g.task.end === 'spent') return ['Too few are left', 'The Rani had too few men left to ride before any hall. Let them rest between the fights, and do not fight under the wall.'];
    return ['The lords have decided', 'The gate stayed shut, and the lords who had waited made up their minds against the Rani. Show her to them before you show her to the wall.'];
  },
};
