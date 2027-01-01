// The campaign of Samudragupta. Facts and sources: docs/campaigns.md, "Samudragupta"; the ground: docs/places/kaushambi.md.
// Three Kings, about 340. The poem on the pillar names no field; that they fought at Kaushambi is one historian's guess, and the game says so. Three armies come by three roads and want to
// join on a field before the city. Alone each is weaker than you, together they are too strong. While you are out, their riders try the gates. Inside the walls your men recover.
import { UNITS } from '../data.js';
import plain from '../lands/kaushambi.js';
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, leave } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, calm } from './pratap_land.js';

export { forestkings, kanchi, KINGS as FOREST, KHOH, LORDS, FIELD as OPEN, CAMP as SOUTHCAMP, GATE as KANCHIGATE } from './samudragupta_far.js'; // chapters 2 and 3
const K = plain.marks, place = (name, dx = 0, dy = 0) => spot(K[name][0] + dx, K[name][1] + dy);
export const CITY = place('City'), FIELD = spot(30, 60), CAMP = spot(48, 66); // the middle of the city; where the three want to meet; where your army stands at first
const W = { n: 59, e: 32, w: 60, s: 79 }; // the wall: the northern side is x = n, the eastern y = e, the western y = w; the southern follows the high bank of the Yamuna
export const GATES = [spot(59.5, 45), spot(70, 60.5), spot(75, 32.5)]; // north, west, east
const inside = (u) => u.x > O + W.n && u.y > O + W.e && u.y < O + W.w && (u.x - O - W.s) / 12 < (W.w - (u.y - O)) / 28;
// The three. t: when they are seen; gate: where their riders go
export const KINGS = [
  { type: 'achyuta', name: 'King Achyuta', road: 'the northern road', from: spot(4, 50), t: 16, gate: 0, men: { swordsman: 8, spearman: 9, archer: 7, chariot: 2 } },
  { type: 'nagasena', name: 'King Nagasena', road: 'the road along the river', from: spot(63, 94), t: 110, gate: 1, men: { swordsman: 8, spearman: 7, archer: 9, horseman: 4 } },
  { type: 'ganapati', name: 'King Ganapati', road: 'the western road', from: spot(27, 89), t: 208, gate: 1, men: { swordsman: 9, spearman: 9, archer: 8, elephant: 2 } },
];
const PACE = 1.15, SEIZED = { easy: 30, standard: 30, hard: 38 }, WAIT = 46, MEET = 8, NEWS = { easy: 8, standard: 5, hard: 4 }; // how fast an army marches (its king a little slower, so that he comes behind his men); how long the city can be in their hands; how long the last waits at the field; how wide the field is; how many new spearmen a victory brings, and half as many archers
// men in rows with room between them, so that each can be seen
const ranks = (g, type, o, x, y, n, wide, gap = type === 'elephant' ? 2.6 : type === 'horseman' ? 1.9 : 1.5) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat();
const BITE = { easy: 1.45, standard: 1, hard: 1 }, angry = {}, fierce = (g, type) => (BITE[g.difficulty] === 1 ? UNITS[type] : (angry[type] ||= { ...UNITS[type], atk: UNITS[type].atk * BITE.easy })); // on Easy the armies are small, and an army that only stood in its camp beat them: so they strike harder there
const slow = {}, marching = (type) => (slow[type] ||= { ...UNITS[type], speed: UNITS[type].hero ? PACE * 0.86 : PACE });
// The city: streets from the three gates to the open place with the pillar; the palace in the corner by the river, as it was dug up; where the houses stood is our guess
const HOUSES = [
  ['town', 73, 53], ['market', 69, 36], ['storehouse', 79, 51], ['storehouse', 79, 55], ['barracks', 86, 34], ['stable', 85, 42], ['cistern', 80, 43], // the drill ground lies before the barracks
  ['house', 61, 34], ['house', 65, 34], ['house', 69, 33], ['house', 61, 38], ['house', 65, 38], ['house', 61, 48], ['house', 65, 49], ['house', 61, 52], ['house', 65, 53], ['house', 61, 56], ['house', 65, 57],
  ['market', 79, 46], ['house', 83, 47], ['house', 83, 51], ['house', 87, 38],
];

export const threekings = {
  names: ['Guptas', 'Three kings'], flags: ['gupta', 'naga'], weather: 'fair', nobuild: true, notrain: true,
  village: { guard: 0.6, hard: { guard: 0.8 }, most: 95, foe: 'The army of the three kings', raises: { town: ['villager'], barracks: ['spearman', 'swordsman', 'guardsman'], range: ['archer', 'longbowman'], stable: ['horseman'], elephantpen: ['elephant'] } },
  land: plain.with({ woods: 'plains', wells: 0, starts: [K.City, [30, 60]], soil: [1.02, 0.96, 0.88], paved: [[66.6, 39.6, 77.4, 50.4]], sights: [['pillar', 72.5, 41.5], ['well', 67.4, 40.7], ['cart', 67.6, 49.6], ['haystack', 66.4, 51.4], ['cart', 76.6, 40.6], ['banana', 78.4, 50.6], ['cart', 63.5, 72.5], ['cow2', 64.2, 73.8], ['haystack', 52.5, 50.5], ['haystack', 51.5, 37.5]] }),
  story: '<b>Samrat Samudragupta</b> was the new ruler of the Guptas. His father had chosen him before all others, and not everyone was glad. Now his father was dead, and three kings of the plain thought that he was weak: Achyuta, Nagasena and Ganapati. Each had an army about half as large as his, or larger. Together they were too many. They came to Kaushambi by three roads, and not on the same day. Meet the first before the second is there.',
  hint: 'Gather, build and train soldiers first. Beat each king on his road before they join. Leave some men in the city, for riders will attack the gates.',

  setup(g) {
    begin(g, { king: KINGS.map(() => 0), ride: KINGS.map(() => 0), said: 0, lost: 0, storm: 0 });
    for (const p of g.players) p.age = 2;
    clear(g, (e) => inside(e) || far(e, CAMP) < 8 || far(e, FIELD) < 6);
    const wall = (x, y) => { if (g.canPlace(0, 'wall', O + x, O + y, true)) calm(g.addBuilding('wall', 0, O + x, O + y, true)); };
    for (const [type, x, y] of [['gate_y', W.n, 43], ['gate_x', 68, W.w], ['gate_x', 73, W.e]]) if (g.canPlace(0, type, O + x, O + y, true)) { const b = g.addBuilding(type, 0, O + x, O + y, true); b.hp = b.maxHp = 300; b.gate = 1; }
    for (let y = W.e; y <= W.w; y++) if (y < 43 || y > 46) wall(W.n, y);
    for (let x = W.n + 1; x <= W.s; x++) if (x < 68 || x > 71) wall(x, W.w);
    for (let x = W.n + 1; x <= W.s + 12; x++) if (x < 73 || x > 76) wall(x, W.e);
    for (let y = W.w - 1, last = W.s; y > W.e; y--) { // in steps along the edge of the high bank
      let x = W.s + 13; while (x > 70 && !g.canPlace(0, 'wall', O + x, O + y, true)) x--;
      for (let i = last ? Math.min(last, x) : x; i <= Math.max(last, x); i++) wall(i, y); last = x;
    }
    for (const [type, x, y] of HOUSES) calm(raise(g, type, 0, O + x, O + y));
    const P = put(g, 'samudragupta', 0, CAMP.x, CAMP.y - 3)[0]; P.umbrella = true; // the army in open rows
    ranks(g, 'guardsman', 0, CAMP.x, CAMP.y - 1, 6, 6); ranks(g, 'swordsman', 0, CAMP.x, CAMP.y + 1, 14, 7); ranks(g, 'spearman', 0, CAMP.x - 9, CAMP.y - 1, 12, 4); ranks(g, 'archer', 0, CAMP.x, CAMP.y + 4.5, 12, 6); ranks(g, 'horseman', 0, CAMP.x + 9, CAMP.y - 1, 6, 3); ranks(g, 'elephant', 0, CAMP.x + 9, CAMP.y + 4, 2, 2);
    for (const u of [...ranks(g, 'spearman', 0, O + 69, O + 46, 8, 4), ...ranks(g, 'archer', 0, O + 73, O + 46, 4, 2)]) u.keeps = 1; // the watch of the city: the button Army leaves it where it is
    know(g, plain.open); mapped(g); for (const p of g.players) p.popCap = 120;
  },

  judge(g) {
    const T = g.task, P = hero(g, 'samudragupta', 'Samrat Samudragupta'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1);
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'They want to meet on the field in the west. Go out and stop the first one. The guards stay in the city.'); ping(g, FIELD); }

    // they come: 0 not yet, 1 on the road, 2 on the field, 3 beaten
    KINGS.forEach((q, k) => {
      if (!T.king[k] && g.time > q.t) {
        T.king[k] = 1; say(g, `${q.name} comes by ${q.road}.`, true); ping(g, q.from);
        const men = put(g, q.type, 1, q.from.x, q.from.y); for (const [type, n] of Object.entries(q.men)) men.push(...put(g, type, 1, q.from.x, q.from.y + 1.5, many(g, n), 6)); for (const u of men) u.king = k; (T.many ||= {})[k] = men.length - 1;
        T.ride[k] = g.time + 9;
      }
      let lord = mine(g, 1, q.type)[0]; const kept = T.king[k] < 3 && lord && foes.filter((u) => u.king === k && u !== lord).length > T.many[k] * (g.difficulty === 'hard' ? 0.8 : 0.5); if (lord && lord.fled && !kept) lord = undefined;
      if (kept && (lord.fled || lord.hp < lord.maxHp * 0.55)) { lord.fled = false; lord.hp = lord.maxHp * 0.55; if (!(T.shield ||= {})[k]) { T.shield[k] = 1; say(g, `${q.name} is hard pressed, but his army still stands. Beat it too.`); } } // no king is beaten before his army has fought
      if (T.king[k] && T.king[k] < 3 && !lord) { T.king[k] = 3; const last = T.king.every((s) => s === 3); say(g, `${q.name} is beaten, and his army goes home.${last ? '' : ' The news brings new men to our gate.'}`); if (!last) { put(g, 'spearman', 0, GATES[1].x, GATES[1].y + 5, NEWS[g.difficulty], 6); put(g, 'archer', 0, GATES[1].x, GATES[1].y + 7, NEWS[g.difficulty] >> 1, 4); } for (const u of mine(g, 1)) if (u.king === k) { u.fled = true; u.def = UNITS[u.type]; u.order = null; g.cmdMove([u], q.from.x, q.from.y, false); } }
      if (T.king[k] === 1 && lord.retired && g.time > T.ride[k] && foes.some((u) => u.king === k && u.band === undefined && far(u, FIELD) < MEET)) T.king[k] = 2; // he was carried off on the road: his men wait there without him, and the storm does not wait for him for ever
      if (T.king[k] === 1 && far(lord, FIELD) < MEET) { T.king[k] = 2; const n = T.king.filter((s) => s === 2).length; say(g, n > 1 ? `${q.name} has reached the field. Now ${n === 2 ? 'two' : 'all three'} are together!` : `${q.name} waits on the field for the others.`, n > 1); ping(g, FIELD); }
      if (T.ride[k] && g.time > T.ride[k]) { // a band of riders for the gate, while you are busy
        T.ride[k] = 0; const at = GATES[q.gate], from = q.gate ? spot(52, 84) : spot(34, 32);
        for (const u of put(g, 'horseman', 1, from.x, from.y, many(g, g.difficulty === 'hard' ? 3 + 1.5 * k : 6 + k), 4)) u.band = k;
        say(g, `Riders make for the ${q.gate ? 'western' : 'northern'} gate of the city! The watch cannot hold them long. Send some men back.`, true); ping(g, at);
      }
    });
    for (const u of mine(g, 1)) if (u.fled && u.king !== undefined) { if (far(u, KINGS[u.king].from) < 7) leave(g, u); else if (!u.order) g.cmdMove([u], KINGS[u.king].from.x, KINGS[u.king].from.y, false); }

    // all who still can are on the field, and have waited long enough: they storm the city
    const left = KINGS.map((q, k) => k).filter((k) => T.king[k] < 3);
    if (!T.storm && left.length && left.every((k) => T.king[k] === 2)) { T.full ||= g.time; if (g.time > T.full + WAIT) { T.storm = 1; say(g, 'They leave the field and march on the city!', true); ping(g, FIELD); } } else if (!T.storm) T.full = 0;
    let ways = 9; // so many look for their way in one second, or a hundred men at a gate make the game stutter
    const gate = (at) => g.ents.find((b) => b.gate && !b.dead && far(b, at) < 4), into = (u, at) => { if (u.order && u.order.t === 'attack') return; if (!u.order && --ways < 0) return; const b = !inside(u) && gate(at); if (b) { if (!u.order || (u.order.t !== 'attack' && far(u, b) < 6)) { if (far(u, b) < 9) g.cmdAttack([u], b); else g.cmdMove([u], at.x + (b.type === 'gate_y' ? -3 : 0), at.y + (b.type === 'gate_x' ? 3 : 0), true); } } else if (!u.order) { if (far(u, CITY) > 4) g.cmdMove([u], CITY.x, CITY.y, true); else hunt(g, [u]); } };
    for (const u of foes) {
      const close = own.some((o) => far(o, u) < (T.king[u.king] === 2 ? 13 : 10)), def = close || T.storm || u.band !== undefined ? fierce(g, u.type) : marching(u.type); if (u.def !== def) u.def = def;
      if (u.band !== undefined) { if (own.some((o) => far(o, u) < 5)) hunt(g, [u]); else into(u, GATES[KINGS[u.band].gate]); continue; }
      if (close) { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; }
      if (T.storm) { into(u, GATES[1]); continue; }
      const help = T.king[u.king] === 2 && foes.find((o) => o.king !== u.king && o.band === undefined && far(o, FIELD) < 24 && own.some((q) => far(q, o) < 6)); // one on the field hurries to the other
      if (help) { if (!u.order) { u.def = UNITS[u.type]; g.cmdMove([u], help.x, help.y, true); } } else if (!u.order && far(u, FIELD) > 5) g.cmdMove([u], FIELD.x, FIELD.y, true);
    }

    // inside the walls, away from the fight, the wounded recover
    for (const u of own) if (inside(u) && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 6 && !foes.some((o) => far(o, u) < 9)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.03 * dt);
    const inn = foes.filter(inside).length, us = own.filter(inside).length;
    T.lost = inn && !us ? T.lost + dt : us > inn || !inn ? 0 : T.lost; if (inn && !T.in) say(g, 'They are inside the city!', true); T.in = inn;

    const done = (end, over) => { T.end = end; g.over = over; };
    if (!P) return done('king', 'defeat');
    if (T.lost >= SEIZED[g.difficulty]) return done('city', 'defeat');
    if (T.king.every((s) => s === 3)) { if (!foes.some((u) => u.band !== undefined) && !T.ride.some((t) => t)) return done('won', 'victory'); if (!T.rest && foes.some((o) => o.band !== undefined)) { T.rest = 1; const u = foes.find((o) => o.band !== undefined); say(g, 'The three kings are beaten, but their riders are still at our gate. Drive them away!', true); ping(g, u); } }
  },

  rings: (g) => (g.task.storm ? [] : [{ x: FIELD.x, y: FIELD.y, r: MEET, name: 'Meeting place', bad: true }]),

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'samudragupta')[0], out = [];
    if (T.lost > 0) out.push({ text: `The city is lost in ${clock(SEIZED[g.difficulty] - T.lost)}. Drive them out!`, bad: true });
    if (T.full && !T.storm) out.push({ text: `They march on the city in ${clock(Math.max(0, T.full + WAIT - g.time))}`, bad: true });
    KINGS.map((q, k) => [q, k]).sort((a, b) => (T.king[a[1]] === 3) - (T.king[b[1]] === 3)).forEach(([q, k]) => { const s = T.king[k], u = s && s < 3 ? mine(g, 1, q.type)[0] : null; out.push(s === 3 ? `${q.name} is beaten` : s ? { text: `${q.name} ${T.storm ? 'storms the city' : s === 2 ? 'is on the field' : 'is on his way'}${health(u)}`, bad: s === 2 } : `${q.name} comes in ${clock(q.t - g.time)}`); });
    if (T.rest) out.push({ text: 'Drive the last riders from the gate', bad: true });
    out.push(`Keep Samrat Samudragupta safe${health(P)}`); return out;
  },

  truth: '<b>What happened in the first years of his reign, perhaps about 340:</b> A poem cut into a stone pillar says that he uprooted these kings alone, and in a moment. It was written by Harishena, a man of his own court, so it praises him. It does not say where they fought, and of the third name only the end can still be read. That it was Kaushambi, and that they came by three roads, is a guess. The size of the armies is ours too. The same poem says that his body was covered with the scars of a hundred wounds, and calls him a poet and a musician. The pillar is Samrat Ashoka’s, six centuries older than the poem. Most think that it first stood in Kaushambi. Today it stands at Prayagraj.',
  ending(g) {
    if (g.over === 'victory') return ['Three roads, three victories', 'Each came alone, and each went home alone. The plain knew now whom his father had chosen.'];
    return g.task.end === 'king' ? ['Samrat Samudragupta is wounded and carried away', 'His father had chosen him, and nobody after him. The three kings divided the plain.'] : ['Kaushambi is taken', 'The Samrat was outside, and the gate was open. Now he stood before his own walls.'];
  },
};
