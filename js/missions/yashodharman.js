// The campaign of King Yashodharman, Aulikara of Dashapura (Mandsaur). Stories: docs/writing/yashodharman.json (they are spoken: whoever changes one must have it recorded again).
// Facts and sources: docs/campaigns.md, "Yashodharman"; the ground: docs/places/risthal.md and docs/places/sondani.md.
// 1. The Elephants of Toramana, about 515. The king of the Hunas marches down the road with his war elephants. Nobody harms an elephant here: its guards are driven off, it is surrounded,
//    and then it walks home with the men who took it. The horse archers cannot be caught in the open; among the trees they cannot turn. The column comes in two parts, three elephants in each; Toramana himself rides behind the second. A taken elephant walks only while three men walk beside it.
// 2. Three Friends and One Enemy, about 528. Three allied kings stand in the line, and each has a wish: his villages guarded, the place on the right, home before the rain.
//    Whoever is forgotten goes home, and the battle is lost with him. When all three are ready they attack together.
import { UNITS } from '../data.js';
import plain from '../lands/risthal.js';
import field from '../lands/sondani.js';
import { O, put, raise, clear, mend, mine, say, soldiers, hero, hunt, guard, keepPlaces, station, leave, alive, clock, over } from './kit.js';
import { far, know, mapped, ping, spot, near, calm } from './pratap_land.js';

const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' ? 2.8 : 1.4) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const made = new Map(), called = (u, name, desc, more) => { const k = u.type + name + (more ? JSON.stringify(more) : ''); if (!made.has(k)) made.set(k, { ...UNITS[u.type], name, desc, brief: desc.split('. ')[0].replace(/\.?$/, '.'), ...more }); if (u.def !== made.get(k)) u.def = made.get(k); }; // the same figure under its own name
const walk = (g, u, p, slack = 2.5, fight = false) => { if (far(u, p) > slack && (!u.order || u.order.t === 'attack' || Math.hypot((u.order.x ?? 1e9) - p.x, (u.order.y ?? 1e9) - p.y) > 3)) g.cmdMove([u], p.x, p.y, fight); };
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
const start = (g, task) => { g.task = task; for (const p of g.players) { p.age = 2; p.popCap = 400; for (const k in p.res) p.res[k] = 0; } };
const rest = (g) => { for (const u of soldiers(g, 0)) if (u.hp < u.maxHp && !u.path && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.01); }; // rest heals
const foes = (g) => mine(g, 1).filter((u) => !u.fled && u.type !== 'hunaelephant');
const FORCE = { easy: 0.72, standard: 0.98, hard: 1 }, lot = (g, n) => Math.max(1, Math.round(n * FORCE[g.difficulty]));

// ================================================================ 1. The Elephants of Toramana
const R = (n) => spot(...plain.marks[n]);
export const ROAD = ['North', 'Halt1', 'Halt2', 'Halt3', 'Halt4', 'Ford'].map(R), GROVES = ['WestGrove', 'EastGrove', 'NorthGrove', 'SouthGrove'].map(R), HOME = R('Home'), CANE = R('Cane'), NEED = 4;
const WOOD = 10.5, TENTS = 13, SEE = 16, NEAR = 10, CLOSE = 6, AWAY = 20, FRIGHT = 8, RING = 3.8, PACE = 0.72, LED = 0.55, WITH = 3; // how far a grove reaches; how far the king's camp reaches (the riders do not ride into it); how far the riders see in the open, and among the trees; how near one must stand to an elephant; how fast it walks in the column, and with your men; how many of them must walk beside it
const HERD = { easy: 6, standard: 6, hard: 6 }, TROOP = { easy: 7, standard: 9, hard: 11 }, LANCES = { easy: 5, standard: 6, hard: 8 }, HALT = { easy: 115, standard: 95, hard: 85 }, TAKE = { easy: 16, standard: 20, hard: 22 }, MORE = { easy: 3, standard: 5, hard: 8 }, SCARE = { easy: 0.9, standard: 1.6, hard: 1.9 };
// MORE: lancers of the rear guard who ride up when the first elephant is taken. HERD: his elephants, half in each of the two parts of the column. TROOP: riders in each of the four troops, two with each part: one rides ahead and sees far, one stays beside the elephants. LANCES: the lancers round Toramana. HALT: seconds of rest at each halt. TAKE: seconds a ring must stand round an elephant. SCARE: what one archer's arrows do to an elephant in a second
const inWood = (u) => GROVES.some((c) => far(u, c) < WOOD), unit = (a, b) => { const d = far(a, b) || 1; return { x: (b.x - a.x) / d, y: (b.y - a.y) / d }; };
const herd = (g) => g.ents.filter((e) => e.type === 'hunaelephant' && !e.dead), theirs = (g) => herd(g).filter((e) => e.owner === 1 && !e.bolt), taken = (g) => herd(g).filter((e) => e.owner === 0);
const TRAMPLE = { atk: 15, bonus: {} };

export const risthal = {
  names: ['Malwa', 'Hunas'], flags: ['malava', 'huna'], weather: 'fair', nobuild: true, notrain: true, folk: true,
  land: plain.with({
    starts: [plain.marks.Home, plain.marks.North], wells: 0,
    keep: (x, y) => ROAD.some((p) => Math.hypot(x + O - p.x, y + O - p.y) < 7) || Math.hypot(x + O - HOME.x, y + O - HOME.y) < 10 || Math.hypot(x + O - CANE.x, y + O - CANE.y) < 7,
    sights: [['well', plain.marks.Risthal[0] - 3, plain.marks.Risthal[1] + 3], ['haystack', plain.marks.Risthal[0] + 4, plain.marks.Risthal[1] - 2], ['cart', plain.marks.Home[0] + 5, plain.marks.Home[1] + 6], ['well', plain.marks.Cane[0] + 5, plain.marks.Cane[1] - 6]],
  }),
  story: '<b>King Prakashadharma</b> was the ruler of a small land around Dashapura in Malwa. Nobody expected much from him. King Toramana of the Hunas had beaten far greater rulers, and half of the north obeyed him. Now he was coming to Dashapura. He had learnt to love what Indian kings love: at the head of his army walked war elephants, with gold on their foreheads. King Prakashadharma had looked at them for a long time. An elephant does not ask who its king is. It listens to the man on its neck.',
  hint: 'Hide the army among the trees and lure the riders there with a few horsemen. Then surround the elephants, and let three men walk home with each of them.',
  goals: ['Capture four of King Toramana’s elephants alive', 'Drive King Toramana from the battlefield', 'Keep King Prakashadharma safe'],

  setup(g) {
    const lvl = g.difficulty, V = R('Risthal'), d = unit(ROAD[0], ROAD[1]);
    start(g, { cols: [0, 1].map(() => ({ on: 0, leg: 1, wait: 26, moving: 0 })), r: [0, 1, 2, 3].map(() => ({ s: 'screen', t: 0, x: 0, y: 0, n: 0, id: 0, first: TROOP[lvl] })), home: 0, gone: 0, said: {}, tor: 'rear', won: 0, end: '' });
    for (const [x, y] of [[-4, -3], [0, -5], [4, -2], [5, 3], [-2, 4], [-6, 1], [1, 1]]) calm(raise(g, 'house', 0, Math.floor(V.x) + x, Math.floor(V.y) + y));
    for (const [x, y] of [[-11, -3], [-10, 4], [9, -9]]) calm(raise(g, 'camp', 0, Math.floor(HOME.x) + x, Math.floor(HOME.y) + y));
    for (const b of g.ents) if (b.kind === 'building') calm(b); know(g, plain.open); mapped(g); clear(g, (e) => far(e, HOME) < 6 || far(e, CANE) < 4 || ROAD.some((p) => far(e, p) < 5));
    const K = put(g, 'prakashadharma', 0, HOME.x - 4, HOME.y + 4)[0]; K.umbrella = true;
    ranks(g, 'spearman', 0, HOME.x - 5, HOME.y - 6, 20, 10); ranks(g, 'swordsman', 0, HOME.x - 5, HOME.y - 1, 14, 7); ranks(g, 'archer', 0, HOME.x + 5, HOME.y - 2, 14, 7); ranks(g, 'horseman', 0, HOME.x + 4, HOME.y + 4, 8, 4);
    this.enter(g, 0); // the first part of the column: three elephants and two troops of riders. The second part, with Toramana behind it, comes when the first has reached its second halt
  },
  enter(g, c) { // a part of the column comes on to the land at the north end of the road
    const lvl = g.difficulty, T = g.task, d = unit(ROAD[0], ROAD[1]), C = T.cols[c], half = HERD[lvl] / 2; C.on = 1; C.leg = 1; C.wait = g.time + 26; C.moving = 0;
    for (let k = 0; k < half; k++) { const p = this.slot(ROAD[0], d, k), E = put(g, 'hunaelephant', 1, p.x, p.y)[0]; E.fled = true; E.el = k; E.col = c; E.take = 0; E.fright = 0; E.lone = 0; for (const s of [-1, 1]) { const m = put(g, 'swordsman', 1, p.x + d.y * s * 1.6, p.y - d.x * s * 1.6)[0]; m.keeper = E.id; } }
    for (const k of [2 * c, 2 * c + 1]) { const p = this.post(g, k, ROAD[0], d); for (const u of ranks(g, 'hunarider', 1, p.x, p.y, TROOP[lvl], 4)) u.troop = k; T.r[k] = { s: 'screen', t: 0, x: 0, y: 0, n: 0, id: 0, first: TROOP[lvl] }; }
    if (c === 1) {
      const back = { x: ROAD[0].x - d.x * 12, y: ROAD[0].y - d.y * 12 }, K = put(g, 'toramana', 1, back.x, back.y)[0]; K.umbrella = true; for (const u of ranks(g, 'hunaroyal', 1, back.x, back.y + 2, LANCES[lvl], 5)) u.lance = 1;
      station(mine(g, 1).filter((u) => u.lance || u.type === 'toramana'));
    }
    this.dress(g);
  },
  slot: (h, d, k) => ({ x: h.x - d.x * 3.6 * Math.floor(k / 2) + d.y * (k % 2 ? 1.9 : -1.9), y: h.y - d.y * 3.6 * Math.floor(k / 2) - d.x * (k % 2 ? 1.9 : -1.9) }), // two abreast behind the head of the column
  post: (g, k0, h, d, k = k0 % 2 === 0 ? 0 : k0 === 1 ? 2 : 3) => (k === 0 ? { x: h.x + d.x * 15, y: h.y + d.y * 15 } : k === 1 ? { x: h.x + d.x * 8 + d.y * 9, y: h.y + d.y * 8 - d.x * 9 } : k === 2 ? { x: h.x - d.x * 4 - d.y * 10, y: h.y - d.y * 4 + d.x * 10 } : { x: h.x - d.x * 4 + d.y * 10, y: h.y - d.y * 4 - d.x * 10 }), // where each troop of riders screens the column
  dress(g) {
    for (const u of g.ents) if (!u.dead && u.kind === 'unit') {
      if (u.type === 'hunaelephant') { if (u.bolt) called(u, 'Frightened Elephant', 'The arrows have frightened it. It runs back up the road, and nobody stops it.', { speed: 2.9 }); else if (u.owner === 0) called(u, 'Elephant of Malwa', 'Its driver has climbed down. It walks home as long as three soldiers walk beside it. Men who stand near it with nothing to do go with it.', { speed: LED }); else called(u, 'Elephant of King Toramana', UNITS.hunaelephant.desc, { speed: PACE }); }
      else if (u.keeper) called(u, 'Elephant Guard', 'He walks beside his elephant and does not leave it.', { hp: 62 });
    }
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, K = hero(g, 'prakashadharma', 'King Prakashadharma'), done = (end, over) => { T.end = end; g.over = over; }; mend(g); rest(g); this.dress(g);
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, us = soldiers(g, 0), all = foes(g), tor = mine(g, 1, 'toramana')[0], mineE = taken(g);
    if (T.won) { for (const u of mine(g, 1)) { u.fled = true; walk(g, u, ROAD[0], 4); } for (const E of mineE) if (!E.home) walk(g, E, CANE, 4); if (g.time > T.won + 5) done('won', 'victory'); return; }
    if (T.lost) { if (g.time > T.lost + 4) done(T.why, 'defeat'); return; }
    if (!K) return done('king', 'defeat'); if (us.length < 6) return done('spent', 'defeat');
    let E0 = theirs(g); const cols = T.cols, hemmed = (E) => near(g, 0, E, RING).length >= 4;
    if (g.time > 5) once('there', 'There they are. Count the elephants, not the riders.', ROAD[0]);
    if (g.time > 13) once('trees', 'The riders cannot be caught in the open. Hide the army in a grove, a pale ring on the small map, and lure them in with a few horsemen.', GROVES.slice().sort((a, b) => far(a, HOME) - far(b, HOME))[0]);
    if (T.walks && g.time > T.walks) { T.walks = 0; say(g, 'The elephant walks home by itself as long as three men stay beside it. Leave them where they are.'); }
    keepPlaces(g, us, [...GROVES.map((c) => ({ ...c, r: WOOD })), ...herd(g).filter((E) => !E.home && !E.bolt).map((E) => ({ x: E.x, y: E.y, r: 6 }))], 7); // men who wait among the trees or beside an elephant do not run after the riders

    // ---- the column, in two parts: each from halt to halt, and over the ford
    if (!cols[1].on && T.tor === 'rear' && (cols[0].leg >= 4 || (g.time > 200 && !E0.length)) && g.time > (T.second ||= g.time + 30)) { this.enter(g, 1); say(g, 'The second part of the column is coming down the road. King Toramana rides behind it.', true); ping(g, ROAD[0]); return; } // far behind the first: it comes when the first part has reached its third halt, or sooner when none of the first three elephants is left with their drivers
    const part = cols.map((C, c) => { const d = unit(ROAD[C.leg - 1], ROAD[C.leg]), E = E0.filter((e) => e.col === c), along = (e) => e.x * d.x + e.y * d.y; return { d, head: ROAD[C.leg], E, lead: E.length ? E.reduce((a, b) => (along(b) > along(a) ? b : a)) : null, tail: E.length ? E.reduce((a, b) => (along(b) < along(a) ? b : a)) : null }; });
    if (T.tor === 'rear') cols.forEach((C, c) => {
      if (!C.on) return; const { d, head } = part[c], free = part[c].E.filter((E) => !hemmed(E));
      if (!C.moving && g.time > C.wait) { C.moving = g.time; if (C.leg === ROAD.length - 1 && free.length) once('ford' + c, 'The column is walking to the ford. Beyond the stream nobody will catch it.', ROAD[C.leg], true); }
      if (C.moving) {
        free.forEach((E) => walk(g, E, this.slot(head, d, E.el), 1.5));
        if ((free.length && free.every((E) => far(E, this.slot(head, d, E.el)) < 3)) || g.time > C.moving + far(ROAD[C.leg - 1], head) / PACE + 30) {
          if (C.leg === ROAD.length - 1) { for (const E of free) { leave(g, E); T.gone++; } if (free.length) say(g, `${free.length === 1 ? 'An elephant has' : `${free.length} elephants have`} crossed the stream. They are on the road to Dashapura.`, true); C.moving = g.time; }
          else { C.moving = 0; C.wait = g.time + HALT[lvl]; C.leg++; once('halt', 'The column has stopped. The drivers are letting the elephants rest.', head); }
        }
      } else for (const E of free) if (E.order && far(E, this.slot(ROAD[C.leg - 1], unit(ROAD[Math.max(0, C.leg - 2)], ROAD[C.leg - 1]), E.el)) < 2) E.order = null;
    });
    const tor0 = mine(g, 1, 'toramana')[0], live = (c) => (part[c].E.length ? c : part[1 - c].E.length ? 1 - c : c), ends = (c0) => { const c = live(c0), P = part[c]; return { d: P.d, lead: P.lead || tor0 || P.head, tail: P.tail || tor0 || P.head }; }; // riders whose elephants are gone ride with the other part
    const { lead } = ends(0), { tail, d } = ends(1), head = part[live(1)].head;

    // ---- the elephants: frightened by arrows, taken by a ring of men, led home, taken back
    const bows = us.filter((u) => u.def.projectile && u.order && u.order.t === 'attack'), marks = bows.map((u) => g.byId.get(u.order.id)).filter((t, k) => t && !t.dead && far(bows[k], t) < 8.5);
    for (const E of herd(g)) {
      if (E.bolt) { walk(g, E, ROAD[0], 4); for (const u of near(g, 0, E, 1.7)) g.damage(TRAMPLE, 1, E, u); if (far(E, ROAD[0]) < 6 || g.time > E.bolt + 60) { leave(g, E); T.gone++; } continue; }
      if (E.owner === 1) {
        const n = Math.min(8, marks.filter((t) => far(t, E) < FRIGHT).length); // more than eight bows frighten it no faster: there must be time to call the archers back
        E.fright = Math.max(0, Math.min(100, E.fright + (n ? n * SCARE[lvl] : -2.5)));
        if (E.fright > 12) once('arrows', 'No arrows at the elephants! Surround them.', E, true);
        if (E.fright >= 100) { E.bolt = g.time; E.take = 0; E.order = null; say(g, 'An elephant has taken fright. It runs back up the road. Out of its way!', true); ping(g, E); continue; }
        const ring = near(g, 0, E, RING).length, guards = all.filter((u) => far(u, E) < (u.troop !== undefined && !u.away ? AWAY : CLOSE)).length; // as long as the driver sees riders he stays where he is
        E.take = Math.max(0, Math.min(1, E.take + (ring >= 5 && !guards ? 1 / TAKE[lvl] : -0.4 / TAKE[lvl]))); if (ring >= 4) { E.order = null; E.path = null; }
        if (E.take >= 1) { E.owner = 0; E.take = 0; E.lone = 0; E.fright = 0; E.order = null; T.caught = (T.caught || 0) + 1; ping(g, E); if (E.col === 1 && !T.sent) { T.sent = 1; T.more = g.time + 15; } if (!once('first', 'The first driver climbs down. He is shaking. Give him water.', E)) say(g, 'Another driver climbs down. The elephant is taken.'); else T.walks = g.time + 5; }
      } else if (!E.home) {
        const led = near(g, 0, E, 5).length >= WITH, theirsNear = all.filter((u) => far(u, E) < 3.2).length;
        if (far(E, CANE) < 5.5) { E.home = 1; E.order = null; T.home++; if (T.home === NEED) once('four', 'Four elephants. They are eating our sugar cane.', CANE); else if (T.home < NEED) say(g, `${['One elephant', 'Two elephants', 'Three elephants'][T.home - 1]} in the cane field.`); continue; }
        for (const u of near(g, 0, E, 7)) if (!u.order && u.type !== 'prakashadharma' && far(u, E) > 2.8) g.cmdMove([u], E.x + ((u.id % 5) - 2) * 0.8, E.y + ((u.id % 3) - 1) * 1.1, false); // men who stand idle beside a taken elephant walk with it
        if (led) { E.lone = 0; E.still = 0; walk(g, E, { x: CANE.x + ((E.el % 3) - 1) * 2.6, y: CANE.y + (E.col || E.el > 2 ? 2.4 : -0.6) }, 2); } else { E.order = null; E.path = null; E.lone = theirsNear ? E.lone + 1 : 0; E.still = (E.still || 0) + 1; if (E.still === 5 && g.time - (T.halted || -99) > 20) { T.halted = g.time; say(g, 'An elephant has stopped. Send three men to it.', true); ping(g, E); } }
        if (E.lone >= 8 && T.tor === 'rear') { E.owner = 1; E.lone = 0; E.take = 0; E.col = live(E.col); E.el = 3 + (T.back = (T.back || 0) + 1); say(g, 'The riders have taken an elephant back. Do not leave one alone on the road.', true); ping(g, E); }
      }
    }
    E0 = theirs(g); const ours = taken(g).length, can = E0.length + ours + (cols[1].on ? 0 : HERD[lvl] / 2);
    if (can < NEED) { T.lost = g.time; T.why = 'kept'; say(g, 'There are too few elephants left to save. King Toramana keeps his pride.', true); return; }

    if (g.time > 50 && T.tor === 'rear' && T.r.every((S) => S.s !== 'chase' && S.s !== 'shy') && all.filter((u) => u.troop !== undefined && !u.away).length > 3) { const G = GROVES.find((c) => near(g, 0, c, WOOD).length >= 10 && E0.some((E) => far(E, c) < 34)); if (G) once('lure', 'The riders will not come among the trees by themselves. Show them a few horsemen, and ride back.', G); }
    // ---- the guards of the elephants stay beside them; without an elephant they run to their king
    for (const u of all) if (u.keeper) { const E = g.byId.get(u.keeper); if (!E || E.dead || E.owner !== 1 || E.bolt) { u.keeper = 0; u.lance = 1; continue; } const far0 = far(u, E); if (far0 > 9 || (far0 > 3 && (!u.order || u.order.t !== 'attack'))) walk(g, u, { x: E.x + 1.2, y: E.y + 0.8 }, 1.5); }

    // ---- the riders: they hunt whatever they see, they cannot be caught in the open, and among the trees they cannot turn
    const threat = us.filter((u) => far(u, HOME) >= TENTS && E0.some((E) => far(u, E) < 8)), charge = T.tor === 'charge';
    for (let k = 0; k < T.r.length; k++) {
      const S = T.r[k], men = all.filter((u) => u.troop === k); if (!men.length) { S.s = 'gone'; continue; }
      const last_ = lvl !== 'hard' && T.r[k ^ 1].s === 'gone'; // the last troop beside its elephants gives up sooner: a handful of riders nobody can catch must not stop the drivers for ever
      if (!charge && men.length <= S.first * (lvl === 'hard' ? 0.4 : last_ ? 0.7 : 0.5)) { for (const u of men) { u.fled = true; u.away = g.time; u.order = null; } S.s = 'gone'; say(g, 'A troop of riders has had enough. It rides away to the north.'); continue; }
      if (charge) continue; const c = mid(men), seen = us.filter((u) => (inWood(u) ? men.some((m) => far(m, u) < CLOSE) : far(u, HOME) < TENTS ? false : far(u, c) < (k % 2 === 0 ? SEE : NEAR))), last = S.s === 'chase' && g.time < S.t + 8 && g.byId.get(S.id), prey = (seen.length ? seen : threat).sort((a, b) => far(a, c) - far(b, c))[0] || (last && !last.dead && last); // whom they have seen ride in among the trees they follow a little longer
      if (S.s === 'chase' && inWood(c) && men.length <= S.n - Math.max(2, Math.ceil(S.n / 3))) { S.s = 'shy'; S.t = g.time + 16; for (const u of men) u.order = null; } // they have run into spears: back to the column, and then again
      if (S.s === 'shy') { if (g.time > S.t) S.s = 'screen'; } else if (prey) { if (S.s !== 'chase') S.n = men.length; if (S.s !== 'chase' && !inWood(prey)) once('fast', 'Their riders are fast. Stay among the trees!', GROVES.slice().sort((a, b) => far(a, prey) - far(b, prey))[0], true); S.s = 'chase'; if (prey !== last || seen.length) { S.t = g.time; S.id = prey.id; } S.x = prey.x; S.y = prey.y; }
      else if (S.s === 'chase' && g.time > S.t + 9) S.s = 'screen';
      const mine2 = ends(k >> 1), wide = (p) => { const f = far(p, HOME); return f < TENTS + 5 ? { x: HOME.x + ((p.x - HOME.x) / (f || 1)) * (TENTS + 5), y: HOME.y + ((p.y - HOME.y) / (f || 1)) * (TENTS + 5) } : p; }, to = S.s === 'chase' ? S : wide(this.post(g, k, mine2.lead, mine2.d)); // their post is never inside the king's camp
      for (const u of men) {
        if (u.dodge > g.time) continue; const close = !inWood(u) && us.find((v) => v.def.range < 2 && far(v, u) < 2.9);
        if (close) { const a = unit(close, u); u.dodge = g.time + 1.1; g.cmdMove([u], u.x + a.x * 6, u.y + a.y * 6, false); continue; } // in the open he rides off, turns and shoots again
        if (S.s === 'chase') {
          const t = u.order && u.order.t === 'attack' && g.byId.get(u.order.id), pick = seen.filter((v) => far(v, u) < 7).sort((p, q) => far(p, u) - far(q, u))[0];
          if (pick) { if (!t || t.dead) g.cmdAttack([u], pick); }
          else if ((!u.order || u.order.t === 'move') && far(u, S) > 5.5) { const a = unit(S, u); g.cmdMove([u], S.x + a.x * 4 + (u.id % 3) - 1, S.y + a.y * 4 + (u.id % 2), false); }
        } else if (!u.order || u.order.t === 'move' || (S.s === 'shy' && far(u, to) > 6)) { if (far(u, to) > 4) g.cmdMove([u], to.x + (u.id % 5) - 2, to.y + (u.id % 3) - 1, false); else if (u.order) u.order = null; }
        else if (u.order.t === 'attack' && far(u, to) > (S.s === 'shy' ? 5 : 14)) g.cmdMove([u], to.x, to.y, false);
      }
    }
    if (T.more && g.time > T.more) { T.more = 0; for (const u of ranks(g, 'hunaroyal', 1, ROAD[0].x, ROAD[0].y - 2, MORE[lvl], 5)) u.rear = 1; say(g, 'King Toramana is sending the riders of his rear guard down the road.', true); ping(g, ROAD[0]); }
    for (const u of mine(g, 1)) if (u.away) { walk(g, u, ROAD[0], 4); if (far(u, ROAD[0]) < 6 || g.time > u.away + 40) leave(g, u); }
    if (T.tor === 'rear') hunt(g, all.filter((u) => u.rear)); // they ride at whoever is nearest: mostly the men who walk beside the elephants
    const riders = all.filter((u) => u.troop !== undefined && !u.away);
    if (g.time > 40 && E0.length && (!riders.length || riders.every((u) => E0.every((E) => far(u, E) > AWAY)))) once('alone', 'The riders have gone too far ahead. The elephants are alone.', lead);

    // ---- Toramana: behind his column, until four of his elephants stand in the cane
    const lances = all.filter((u) => u.lance && !u.rear);
    if (!cols[1].on) return; // he has not come yet
    if (!tor || tor.fled) {
      if (ours >= NEED) { T.won = g.time; once('leaving', 'King Toramana is leaving. He looks back once.', tor || head); for (const E of taken(g)) E.safe = 1; if (T.home < NEED) say(g, 'The road is free. The last elephants will follow by themselves.'); }
      else { T.lost = g.time; T.why = 'kept'; say(g, 'King Toramana rides away, and the elephants that are left go with him.', true); }
      return;
    }
    if (T.tor === 'rear') {
      const at = { x: tail.x - d.x * 19, y: tail.y - d.y * 19 }; [tor, ...lances].forEach((u, n) => { u.post = { x: at.x + (n % 4) * 1.9 - 3, y: at.y + Math.floor(n / 4) * 1.9 }; }); guard(g, [tor, ...lances], 6);
      if (near(g, 0, tor, 12).length) once('later', 'Leave King Toramana for now. If he rides away, his elephants go with him.', tor, true);
      if (T.home >= NEED) { T.tor = 'charge'; T.first = all.length; say(g, 'King Toramana has seen his elephants in the sugar cane. He is coming himself.', true); ping(g, tor); for (const u of all) { u.post = null; u.order = null; } }
    } else {
      hunt(g, all.filter((u) => u !== tor), null); if (!tor.order) { const foe = near(g, 0, tor, 40).sort((a, b) => far(a, tor) - far(b, tor))[0]; if (foe) g.cmdMove([tor], foe.x, foe.y, true); }
      if (all.length - 1 <= Math.max(2, T.first * 0.22)) { tor.fled = true; tor.order = null; }
    }
  },

  rings(g) {
    const T = g.task, out = [{ ...CANE, r: 5.5 }]; if (T.tor === 'rear') for (const c of GROVES) out.push({ ...c, r: 6 });
    for (const E of theirs(g)) out.push({ x: E.x, y: E.y, r: RING, bad: foes(g).some((u) => far(u, E) < (u.troop !== undefined ? AWAY : CLOSE)) }); return out;
  },
  dust(g) { const T = g.task, E = theirs(g); return T.won ? [] : T.cols.map((C, c) => ({ C, E: E.filter((e) => e.col === c) })).filter((x) => x.C.moving && x.E.some((e) => e.path)).map((x) => ({ ...mid(x.E), big: true })); },
  tasks(g) {
    const T = g.task, E = theirs(g), ours = taken(g).length, tor = mine(g, 1, 'toramana')[0], out = [{ text: `Elephants home: ${T.home} of ${NEED}`, bar: Math.min(1, T.home / NEED) }];
    if (ours > T.home) out.push({ text: `Led by the king’s men: ${ours - T.home}` });
    if (T.tor === 'charge') { out.push({ text: `Drive King Toramana away${tor ? ` (${Math.round((tor.hp / tor.maxHp) * 100)}%)` : ''}`, bad: true }); return out; }
    out.push({ text: `Still with King Toramana: ${E.length}`, bad: E.length > 0 && E.length + ours < NEED + 1 });
    const take = Math.max(0, ...E.map((e) => e.take)), fear = Math.max(0, ...E.map((e) => e.fright)), riders = foes(g).filter((u) => u.troop !== undefined && !u.away).length;
    if (take > 0) out.push({ text: 'The ring is closing', bar: take }); if (fear > 20) out.push({ text: `Frightened by arrows: ${Math.round(fear)}%`, bad: true, bar: fear / 100 });
    out.push({ text: `Huna riders: ${riders}`, bad: riders > 6 });
    const c = T.cols.findIndex((C, k) => C.on && E.some((e) => e.col === k)); if (!T.cols[1].on) out.push({ text: 'More elephants will come' });
    if (c < 0) return out; const C = T.cols[c], left = ROAD.slice(C.leg).reduce((s, p, k) => s + far(ROAD[C.leg + k - 1], p) / PACE, 0) + (ROAD.length - 1 - C.leg) * HALT[g.difficulty] + (C.moving ? -(g.time - C.moving) : Math.max(0, C.wait - g.time));
    out.push(C.moving && C.leg === ROAD.length - 1 ? { text: 'They are walking to the ford', bad: true } : { text: `${c ? 'Second' : 'First'} part at the ford in ${clock(Math.max(0, left))}`, bad: left < 90 }); return out;
  },
  risks: (g) => { const K = mine(g, 0, 'prakashadharma')[0]; return K ? [alive('King Prakashadharma', K)] : []; },

  truth: '<b>What happened about 515:</b> for a long time nobody knew. In 1983 a stone was found at Risthal, near Mandsaur. It says that King Prakashadharma beat Toramana and made his title of a great king an empty word. It also says that he shot down Toramana’s elephants with arrows, and had seats made from their tusks for holy men. In the game nobody harms them. Toramana was no mere robber: coins and other stones show him as a king with governors and scribes. Until that stone was found, hardly anybody knew the king who had beaten him.',
  ending(g) {
    if (g.over === 'victory') return ['The elephants of Malwa', 'King Toramana was gone, and his elephants were standing in the river of Malwa and splashing. Now everybody knew where Malwa was.'];
    if (g.task.end === 'king') return ['King Prakashadharma is wounded', 'King Prakashadharma was wounded, and his men carried him home to Dashapura. Keep him behind the spearmen, and away from the riders.'];
    if (g.task.end === 'spent') return ['Too few are left', 'King Prakashadharma had too few men left. The riders cannot be caught in the open. Fight them among the trees, and call the men back when they run after them.'];
    if (g.task.home) return ['King Toramana keeps his elephants', 'Some of the elephants stood in the sugar cane, but King Toramana had kept the others. Lure his riders among the trees, and leave three men with every elephant that is taken.'];
    return ['King Toramana keeps his elephants', 'King Toramana had kept his elephants. The riders cannot be caught in the open. Lure them among the trees, and surround the elephants when they stand alone.'];
  },
};

// ================================================================ 2. Three Friends and One Enemy
const F = (n) => spot(...field.marks[n]);
export const KING = F('King'), LEFT = F('Left'), CENTRE = F('Centre'), RIGHT = F('Right'), VILLAGES = F('Villages'), CAMP = F('Camp'), FIELD = F('Field'), SOUTH = F('South'), WEST = F('West');
export const WATCH = 4, HONOUR = 8, HAMLET = 9.5; // men the first ally wants at his villages; how wide the place of honour is, and the ring round the villages
const between = (a, b, t) => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
const ALLIES = [
  { name: 'The First Ally', of: 'the first ally', words: 'A neighbour of Malwa. His villages lie behind the line, and he thinks of them all day.', at: between(CENTRE, RIGHT, 0.5), men: { spearman: 8, archer: 6 } },
  { name: 'The Second Ally', of: 'the second ally', words: 'A neighbour of Malwa. His fathers always stood on the right of the line, and he will stand nowhere else.', at: LEFT, men: { horseman: 10 } },
  { name: 'The Third Ally', of: 'the third ally', words: 'A neighbour of Malwa. His fields at home must be sown when the first rain falls.', at: between(LEFT, CENTRE, 0.5), men: { swordsman: 8, elephant: 2 } },
];
const RAIN = { easy: 820, standard: 760, hard: 610 }, CALM = { easy: 60, standard: 45, hard: 22 }, TIRE = { easy: 0.6, standard: 0.85, hard: 1.7 }, READY = [0.6, 0.75, 0.26], EVERY = { easy: 125, standard: 112, hard: 84 }, RAIDS = { easy: 210, standard: 190, hard: 140 };
const FIRST = { easy: 95, standard: 85, hard: 62 }, GRACE = { easy: 30, standard: 20, hard: 9 }, SLOW = { easy: 0.7, standard: 0.6, hard: 0.4 }; // FIRST: when the first riders come at the line. GRACE: seconds the villages may stand unguarded while riders are in them. SLOW: how much of his speed an ally keeps in making ready while he is fighting
// RAIN: when the rain comes and the third ally goes home, whatever the others are doing. CALM: seconds before anybody loses patience. TIRE: patience lost in a second (of 100). READY: how fast each ally makes ready while his wish is kept. EVERY: seconds between the attacks on the line. RAIDS: between the rides at the villages
const own = (g) => soldiers(g, 0).filter((u) => u.ally === undefined), ofAlly = (g, k) => mine(g, 0).filter((u) => u.ally === k && !u.fled);

export const sondani = {
  names: ['Malwa and three allies', 'Hunas'], flags: ['malava', 'huna'], weather: 'fair', nobuild: true, notrain: true, folk: true,
  storm: (g) => over(g, RAIN[g.difficulty] - 200, 1e6, 180) * 0.8,
  land: field.with({
    starts: [field.marks.King, field.marks.Camp], wells: 0,
    keep: (x, y) => [KING, LEFT, CENTRE, RIGHT, CAMP, FIELD].some((p) => Math.hypot(x + O - p.x, y + O - p.y) < 10) || Math.hypot(x + O - VILLAGES.x, y + O - VILLAGES.y) < 11,
    sights: [['well', field.marks.Villages[0] + 1, field.marks.Villages[1] - 1], ['haystack', field.marks.Villages[0] - 5, field.marks.Villages[1] + 5], ['cart', field.marks.Villages[0] + 6, field.marks.Villages[1] + 2], ['well', field.marks.Sondani[0] + 3, field.marks.Sondani[1] + 3], ['cart', field.marks.King[0] - 6, field.marks.King[1] + 3]],
  }),
  story: 'King Mihirakula of the Hunas, Toramana’s son, had come with more riders than his father ever had. Malwa alone could not stop him. <b>King Yashodharman</b> of Malwa had written to three neighbours. All three had come, and each of them wanted something. One wanted his villages guarded. One wanted the place of honour on the right. The third wanted to go home before the rains. If one of them was forgotten, he would leave in the middle of the battle. King Yashodharman had to remember all three, and only then look to the enemy.',
  hint: 'Give each ally what he asked for before the battle, and keep King Mihirakula busy until all three attack together.',
  goals: ['Keep three allies on King Yashodharman’s side', 'Drive King Mihirakula from Malwa', 'Keep King Yashodharman safe'],

  setup(g) {
    const D = F('Dashapura'), S = F('Sondani');
    start(g, { a: ALLIES.map((A, k) => ({ p: 100, r: 0, gone: 0, moved: 0 })), wave: 0, next: FIRST[g.difficulty], raid: 0, raidAt: RAIDS[g.difficulty] + 14, go: 0, gap: 0, alone: 0, said: {}, won: 0, end: '', empty: 0 });
    for (const [x, y] of [[-5, -5], [-1, -6], [3, -4], [-6, 0], [5, 0], [-4, 4], [0, 5], [4, 4], [-8, 5], [7, -6]]) calm(raise(g, 'house', 0, Math.floor(VILLAGES.x) + x, Math.floor(VILLAGES.y) + y));
    for (const [x, y] of [[-4, -4], [0, -6], [4, -3], [-6, 0], [-2, 3], [3, 3], [-5, 6], [1, -2]]) calm(raise(g, 'house', 0, Math.floor(D.x) + x, Math.floor(D.y) + y)); for (const [x, y] of [[4, 4], [7, 1]]) calm(raise(g, 'house', 0, Math.floor(S.x) + x, Math.floor(S.y) + y));
    for (const [x, y] of [[-5, -3], [-6, 3], [-2, 6]]) calm(raise(g, 'camp', 0, Math.floor(KING.x) + x, Math.floor(KING.y) + y));
    ALLIES.forEach((A, k) => { const p = between(A.at, KING, 0.42); calm(raise(g, 'camp', 0, Math.floor(p.x), Math.floor(p.y))); });
    for (const [x, y] of [[4, -6], [7, -2], [7, 4], [2, 7], [-3, 7], [0, -8]]) calm(raise(g, 'camp', 1, Math.floor(CAMP.x) + x, Math.floor(CAMP.y) + y));
    for (const b of g.ents) if (b.kind === 'building') calm(b); know(g, field.open); mapped(g); clear(g, (e) => [KING, LEFT, CENTRE, RIGHT, CAMP].some((p) => far(e, p) < 8));
    const K = put(g, 'yashodharman', 0, KING.x + 3, KING.y - 3)[0]; K.umbrella = true;
    ranks(g, 'spearman', 0, CENTRE.x - 3, CENTRE.y - 2, 8, 8); ranks(g, 'archer', 0, CENTRE.x - 4.5, CENTRE.y - 0.5, 12, 6); ranks(g, 'horseman', 0, KING.x + 6, KING.y, 6, 3);
    ranks(g, 'spearman', 0, RIGHT.x - 2, RIGHT.y - 2, 6, 6); ranks(g, 'swordsman', 0, RIGHT.x - 3.5, RIGHT.y - 0.5, 10, 5);
    ALLIES.forEach((A, k) => {
      let row = 0; const L = put(g, 'alliedking', 0, A.at.x - 3, A.at.y + 1)[0]; L.ally = k; L.lord = 1;
      for (const [type, n] of Object.entries(A.men)) { for (const u of ranks(g, type, 0, A.at.x + row * 0.9, A.at.y - 2 + row * 1.6, n, UNITS[type].cls === 'inf' || UNITS[type].cls === 'archer' ? 8 : 5)) u.ally = k; row++; }
      for (const u of ofAlly(g, k)) u.post = { x: u.x, y: u.y, dx: u.x - A.at.x, dy: u.y - A.at.y };
    });
    // the camp of Mihirakula
    const M = put(g, 'mihirakula', 1, CAMP.x + 2, CAMP.y - 1)[0]; M.umbrella = true;
    station([M, ...ranks(g, 'hunaroyal', 1, CAMP.x - 2, CAMP.y - 4, lot(g, 14), 7), ...ranks(g, 'hunarider', 1, CAMP.x - 5, CAMP.y + 2, lot(g, 12), 6), ...ranks(g, 'spearman', 1, CAMP.x - 6, CAMP.y - 2, lot(g, 14), 7)]); for (const u of mine(g, 1)) u.camp = 1;
    this.dress(g);
  },
  dress(g) {
    for (const u of g.ents) if (!u.dead && u.kind === 'unit') {
      if (u.ally !== undefined) { const A = ALLIES[u.ally]; if (u.lord) called(u, A.name, A.words); else called(u, `${UNITS[u.type].name} of ${A.of}`, `He follows ${A.of}, and goes where his own lord sends him.`); }
      else if (u.owner === 1 && u.type === 'spearman') called(u, 'Huna Foot Soldier', 'He guards the tents of his king.');
    }
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, K = hero(g, 'yashodharman', 'King Yashodharman'), done = (end, over) => { T.end = end; g.over = over; }; mend(g); rest(g); this.dress(g);
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, mineOwn = own(g), all = foes(g), M = mine(g, 1, 'mihirakula')[0];
    if (T.won) { for (const u of mine(g, 1)) { u.fled = true; u.order = null; } if (g.time > T.won + 5) done('won', 'victory'); return; }
    if (!K) return done(T.gap ? 'ally' : 'king', 'defeat'); if (soldiers(g, 0).length < 8) return done(T.gap ? 'ally' : 'spent', 'defeat');
    if (T.gap) { hunt(g, all, K, 30); if (g.time > T.gap + 30) done('ally', 'defeat'); for (const u of mine(g, 0)) if (u.home) { walk(g, u, WEST, 4); if (far(u, WEST) < 6 || g.time > u.home + 50) leave(g, u); } return; }
    if (g.time > 4) once('camps', 'Three camps beside ours, with three different flags.', KING); if (g.time > 11) once('first', 'The first ally asks: who is guarding my villages?', VILLAGES); if (g.time > 19) once('second', 'The second is standing on the left. He looks angrily at King Yashodharman.', LEFT, true);
    if (g.time > 27 && !T.a[1].moved && own(g).filter((u) => far(u, RIGHT) < HONOUR).length >= 3) once('right', 'The place of honour is on the right, the lower ring, and King Yashodharman’s own men stand there. Let them change places with the second ally: he to the right, the king’s own men to the left.', RIGHT); if (g.time > 36) once('third', 'The third ally is still arming his elephants. He keeps looking at the sky.', ALLIES[2].at);

    // ---- the three wishes
    const A = T.a, watch = mineOwn.filter((u) => far(u, VILLAGES) < HAMLET).length, onRight = mineOwn.filter((u) => far(u, RIGHT) < HONOUR).length, onLeft = mineOwn.filter((u) => far(u, LEFT) < 9).length, raiders = all.filter((u) => u.raid && far(u, VILLAGES) < HAMLET + 2).length, rain = RAIN[lvl];
    if (!A[1].moved && onRight < 3 && onLeft >= 4 && g.time > 22) { A[1].moved = g.time; say(g, 'The right is free. The second ally rides to it with his head high.'); ping(g, RIGHT); for (const u of ofAlly(g, 1)) u.post = { x: RIGHT.x + u.post.dx, y: RIGHT.y + u.post.dy, dx: u.post.dx, dy: u.post.dy }; } // the king changes places with him: his own men leave the right and stand on the left
    if (!A[1].moved && onRight < 3 && onLeft < 4 && g.time > 30) once('swap', 'The second ally will not leave the left open. Send some of the king’s own men there, and he will ride to the right.', LEFT, true);
    if (!T.go) keepPlaces(g, mineOwn, [{ ...VILLAGES, r: HAMLET }, ...[LEFT, CENTRE, RIGHT].map((p) => ({ ...p, r: HONOUR }))], 6); // the guard goes back to the villages after a chase, and the line back to its place
    const kept = [watch >= WATCH, !!A[1].moved, true]; T.watch = watch; T.empty = raiders && !watch ? T.empty + 1 : 0;
    const place = (k) => (k === 1 && A[1].moved ? RIGHT : ALLIES[k].at), busy = A.map((a, k) => all.some((u) => far(u, place(k)) < 11)); T.busy = busy.indexOf(true); // an ally who is fighting makes ready slowly
    if (g.time > 70 && T.busy >= 0 && !T.go) once('busy', 'An ally who is fighting is slow to make ready. Help him to drive the riders off.', place(T.busy));
    A.forEach((a, k) => { if (kept[k]) { a.p = Math.min(100, a.p + 0.8); a.r = Math.min(100, a.r + READY[k] * (busy[k] ? SLOW[lvl] : 1)); } else if (g.time > CALM[lvl] && !T.go && !(k === 1 && onRight < 3)) a.p = Math.max(0, a.p - TIRE[lvl]); }); T.free = !A[1].moved && onRight < 3 ? 1 : 0; // while the right stands empty the second ally waits, and is not angry
    if (T.empty >= GRACE[lvl] && !T.go) A[0].p = 0; // once all three attack together nobody goes home over his wish any more: only the rain can still take the third
    if (A[0].p < 45) once('low0', 'The first ally is calling his men together. Too few are guarding his villages.', VILLAGES, true); if (A[1].p < 45) once('low1', 'The second ally has turned his horse round. He wants the right.', LEFT, true);
    if (rain - g.time < 120) once('clouds', 'Clouds in the west. The third ally is packing already. Hurry!', ALLIES[2].at, true); if (g.time > rain) A[2].p = 0;
    const out = A.findIndex((a) => a.p <= 0);
    if (out >= 0) { // he goes home, and the riders come through the gap
      T.gap = g.time; T.out = out; A[out].gone = 1; for (const u of ofAlly(g, out)) { u.fled = true; u.home = g.time; u.order = null; }
      say(g, [`The first ally is riding home to his villages.`, 'The second ally is riding home. Nobody gave him the right.', 'The rain has come, and the third ally is going home.'][out], true); const at = between(FIELD, CAMP, 0.4);
      for (const u of [...ranks(g, 'hunarider', 1, at.x, at.y, lot(g, 16), 6), ...ranks(g, 'hunaroyal', 1, at.x + 3, at.y + 4, lot(g, 10), 5)]) u.wave = 9; say(g, 'There is a gap in the line, and the riders have seen it.', true); ping(g, ALLIES[out].at); return;
    }
    // the men of the allies keep their places; in the attack they go with the others
    for (let k = 0; k < 3; k++) for (const u of ofAlly(g, k)) { if (T.go) { if (!u.order) { const foe = all.sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdMove([u], foe.x, foe.y, true); } } else if (far(u, u.post) > (u.order && u.order.t === 'attack' ? 16 : 2.5) || (u.order && u.order.t === 'move' && Math.hypot(u.order.x - u.post.x, u.order.y - u.post.y) > 3)) g.cmdMove([u], u.post.x, u.post.y, false); }

    // ---- Mihirakula: his riders try the line, and ride at the villages
    const camp = all.filter((u) => u.camp);
    if (!T.go) {
      if (g.time > T.next) {
        const n = T.wave++, to = [LEFT, ALLIES[2].at, CENTRE, ALLIES[0].at, LEFT, RIGHT][n % 6], at = between(CAMP, FIELD, 0.55); T.next = g.time + EVERY[lvl];
        for (const u of [...ranks(g, 'hunarider', 1, at.x, at.y, lot(g, 6 + Math.min(2, n)), 5), ...ranks(g, 'hunaroyal', 1, at.x + 2, at.y + 4, lot(g, 3 + Math.min(1, n)), 5)]) { u.wave = n + 1; g.cmdMove([u], to.x, to.y, true); }
        if (!once('riders', 'King Mihirakula’s riders are coming. Hold the line!', to, true)) { say(g, 'More riders are coming at the line.', true); ping(g, to); }
      }
      if (!T.alone && mineOwn.filter((u) => far(u, CAMP) < 15).length >= 8) { T.alone = g.time; say(g, 'King Mihirakula sees that King Yashodharman has come without his friends. All his riders turn round.', true); ping(g, CAMP); const at = { x: CAMP.x + 6, y: CAMP.y - 8 }; for (const u of [...ranks(g, 'hunarider', 1, at.x, at.y, lot(g, 16), 6), ...ranks(g, 'hunaroyal', 1, at.x + 4, at.y + 4, lot(g, 12), 6)]) u.wave = 8; for (const u of camp) u.post = null; }
      if (A.every((a) => a.r >= 100)) { T.go = g.time; say(g, 'All three are ready. Now, together!'); ping(g, CAMP); for (const u of mine(g, 0)) if (u.ally !== undefined) u.order = null; }
    }
    if (g.time > T.raidAt) { const n = T.raid++, at = { x: SOUTH.x - 4, y: SOUTH.y - 6 }; T.raidAt = g.time + RAIDS[lvl]; for (const u of ranks(g, 'hunarider', 1, at.x, at.y, Math.round([3, 3, 4, 4][Math.min(3, n)] * Math.min(1, FORCE[lvl])), 4)) { u.raid = g.time; g.cmdMove([u], VILLAGES.x, VILLAGES.y, true); } say(g, 'Riders are going round the south, towards the villages of the first ally.', true); ping(g, VILLAGES); }
    for (const u of all) if (u.raid) { if (g.time > u.raid + 60 && !near(g, 0, u, 7).length) { u.fled = true; u.away = g.time; } else if (!u.order) { const foe = near(g, 0, VILLAGES, HAMLET + 3).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); else walk(g, u, VILLAGES, 4, true); } }
    for (const u of mine(g, 1)) if (u.away) { walk(g, u, SOUTH, 4); if (far(u, SOUTH) < 7 || g.time > u.away + 40) leave(g, u); }
    hunt(g, all.filter((u) => u.wave || (u.camp && !u.post))); guard(g, camp, 13);

    // ---- beaten, he bows his head
    T.guards = camp.filter((u) => u !== M).length;
    if (!M || M.fled) { T.won = g.time; say(g, 'King Mihirakula is bowing his head. Let him go.'); ping(g, M || CAMP); return; }
    if (T.go && g.time - T.go > 100 && !T.stalled && near(g, 0, CAMP, 14).length < 5) { T.stalled = 1; say(g, 'The attack has stalled. Send every man who can still fight at the camp before the rain comes.', true); ping(g, CAMP); }
    if (T.go && camp.length - 1 <= 3 && near(g, 0, M, 12).length > 5) { M.fled = true; M.order = null; }
  },

  rings(g) {
    const T = g.task, out = []; if (T.gap || T.won) return out; out.push({ ...VILLAGES, r: HAMLET, bad: T.watch < WATCH });
    if (!T.a[1].moved) out.push({ ...RIGHT, r: HONOUR, bad: !T.free }, { ...LEFT, r: 7, bad: !!T.free }); else if (!T.go && own(g).filter((u) => far(u, LEFT) < 9).length < 4) out.push({ ...LEFT, r: 7, bad: true });
    if (T.go) out.push({ ...CAMP, r: 9, bad: true }); return out;
  },
  dust(g) { const w = foes(g).filter((u) => (u.wave || u.raid) && !near(g, 0, u, 12).length); return w.length > 3 ? [{ ...mid(w), big: w.length > 9 }] : []; },
  tasks(g) {
    const T = g.task, lvl = g.difficulty, A = T.a, M = mine(g, 1, 'mihirakula')[0], rain = RAIN[lvl] - g.time, out = [], leaves = (a) => clock(Math.min(a.p / TIRE[lvl], a === A[0] && T.empty ? GRACE[lvl] - T.empty : 1e9));
    if (T.gap) return [{ text: `${ALLIES[T.out].name} has gone home`, bad: true }, { text: 'The riders are through the gap', bad: true }];
    if (T.go) out.push({ text: 'First and second ally: they are attacking' }); else {
    out.push(T.watch >= WATCH ? { text: `First ally: ${T.watch} at his villages`, bar: A[0].r / 100 } : { text: A[0].p < 100 ? `Villages: ${T.watch} of ${WATCH} men, ${leaves(A[0])} left` : `First ally: villages need ${WATCH} men`, bad: true, bar: A[0].p / 100 });
    out.push(A[1].moved ? { text: 'Second ally: on the right', bar: A[1].r / 100 } : { text: T.free ? 'Second ally: 4 men to the left' : A[1].p < 100 ? `Second ally leaves in ${leaves(A[1])}` : 'Second ally: wants the right', bad: true, bar: A[1].p / 100 }); }
    out.push({ text: T.go ? `Third ally: rain in ${clock(Math.max(0, rain))}` : `Third ally: ${Math.round(A[2].r)}% ready, rain in ${clock(Math.max(0, rain))}`, bad: rain < 120, bar: T.go ? undefined : A[2].r / 100 });
    out.push(T.go ? { text: `Drive King Mihirakula away: ${T.guards ?? 0} ${T.guards === 1 ? 'guard' : 'guards'} still with him`, bad: true } : { text: A.every((a, k) => k === 2 || a.r > 0) ? 'Hold the line until all are ready' : 'Give each ally his wish' }); return out;
  },
  risks: (g) => { const K = mine(g, 0, 'yashodharman')[0]; return K ? [alive('King Yashodharman', K)] : []; },

  truth: '<b>What happened about 528:</b> two tall stone pillars at Sondani, near Mandsaur, say that Mihirakula had to bow his head before King Yashodharman. They say much more: that he ruled from the Himalaya to the sea. That is surely too much. After some ten years nothing more is heard of his empire. The Chinese traveller Xuanzang, a hundred years later, gives the victory to another king, Baladitya, whose mother asked him to spare the prisoner. It is told that Mihirakula went to Kashmir and ruled there. Books call him cruel. Most were written long after his time. But a Chinese monk who had met him also wrote that his people were unhappy.',
  ending(g) {
    if (g.over === 'victory') return ['King Mihirakula bows', 'King Mihirakula had bowed before King Yashodharman. By evening the king’s three friends were already arguing about who had done the most.'];
    if (g.task.end === 'king') return ['King Yashodharman is wounded', 'King Yashodharman was wounded, and his guards carried him to Dashapura. Keep him behind the line.'];
    if (g.task.end === 'spent') return ['Too few are left', 'King Yashodharman had too few men left. Let them rest between the waves, let the allies carry their share, and attack only when all three are ready.'];
    if (g.task.out === 2) return ['The rain has come', 'The rain came before King Mihirakula was beaten, and the third ally went home to sow his fields. When all three are ready, attack at once and with every man.'];
    return ['A friend has gone home', 'An ally had gone home, and through the gap came the riders. Ask each of them what he wants, and do not forget it.'];
  },
};
