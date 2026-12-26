// Lachit Borphukan: The Wall of Earth, spring 1669. Stories: docs/writing/lachit.json (they are spoken: whoever changes one must have it recorded again). Facts and sources: docs/campaigns.md,
// "Lachit Borphukan"; the ground: docs/places/earthwall.md.
// A line of earth banks runs from the ridge to the river, and three pieces of it are still open. People with baskets close them: the more hands at a gap, the sooner, but only so many find room.
// Raja Ram Singh is on his way. Three letters can be written to him; each holds him for a while, and each for a shorter while. Then he comes twice against the bank. Nobody strikes at the basket carriers.
import land from '../lands/earthwall.js';
import { UNITS } from '../data.js';
import { O, put, raise, clear, mend, mine, clock, say, soldiers, hero, leave, alive } from './kit.js';
import { far, spot, know, mapped, ping, calm, go } from './pratap_land.js';

const line4 = ([a, b], [c, d]) => { // from tile to tile, each step along one side of the map only, so that nobody slips through between two pieces
  const out = [[a, b]], dx = Math.abs(c - a), dy = Math.abs(d - b); let x = a, y = b, i = 0, j = 0;
  while (i < dx || j < dy) { if ((i + 0.5) / dx < (j + 0.5) / dy) { x += Math.sign(c - a); i++; } else { y += Math.sign(d - b); j++; } out.push([x, y]); }
  return out;
};
const section = (name, tiles, at, wide, front, behind, stage) => { // gap: which pieces are open at the beginning, from both ends to the middle, so that the opening grows narrower
  const mid = tiles.reduce((b, t, k) => (Math.hypot(t[0] - at[0], t[1] - at[1]) < Math.hypot(tiles[b][0] - at[0], tiles[b][1] - at[1]) ? k : b), 0), from = Math.max(0, Math.min(tiles.length - wide, mid - Math.floor(wide / 2))), gap = [];
  for (let a = from, b = from + wide - 1; a <= b; a++, b--) { gap.push(a); if (b !== a) gap.push(b); }
  const c = tiles[from + Math.floor(wide / 2)];
  return { name, tiles, gap, mid: from + Math.floor(wide / 2), at: spot(c[0] + 0.5, c[1] + 0.5), front: spot(...front), behind: spot(...behind), stage: spot(...stage) };
};
export const BANK = [
  section('the north gap', line4([75, 31], [98, 41]), [87, 36], 7, [85, 42], [92, 29], [83, 48]),
  section('the middle gap', [[103, 48], [103, 49], [103, 50]], [103, 49], 3, [97, 49], [108, 48], [91, 50]),
  section('the river gap', line4([104, 58], [117, 68]), [110, 63], 10, [106, 69], [116, 57], [101, 74]),
];
export const POST = spot(112, 55), KEKURI = spot(100.5, 34), JURIA = spot(122, 50), SARAI = spot(80, 88), WEST = spot(66, 97), CAMP = spot(...land.marks['Agyathuri camp']);
export const HANDS = 12, REACH = 5.5; // so many find room at one gap; so near its ring they must stand
const HOMES = [KEKURI, JURIA], HOUSES = [[97, 30], [101, 29], [104, 32], [98, 34], [102, 35], [105, 36], [119, 46], [123, 45], [126, 48], [120, 50], [124, 51], [127, 52], [121, 54], [125, 55]];
const ARRIVES = { easy: 220, standard: 195, hard: 175 }, GAIN = { easy: [90, 70, 50], standard: [80, 60, 40], hard: [75, 55, 35] }, READS = 26, ROAD = 60, SIGHT = 25; // seconds until Ram Singh arrives; what each letter wins; how long he reads and answers; ROAD: so near, he is on the march and stops for no letter; SIGHT: the drums are heard
const WORK = { easy: 300, standard: 320, hard: 384 }, FIRM = 900, FRESHER = { easy: 1, standard: 1, hard: 0.7 }, SECOND = { easy: 0.8, standard: 0.8, hard: 1 }, COVER = 4, NEAR = 4.5; // seconds of one carrier for one piece of bank; how much a piece stands; a piece closed today is soft; behind a standing piece arrows hardly hurt (COVER: so much armour, NEAR: so close)
const FORCE = { easy: 0.72, standard: 0.84, hard: 1.14 }, lot = (g, n) => Math.max(1, Math.round(n * FORCE[g.difficulty]));
const PAUSE = 62, LASTS = 150, GIVES = 0.42, DEEP = { easy: 20, standard: 18, hard: 7 }, OPEN = { easy: 1.6, standard: 2, hard: 2.2 }; // seconds between the attacks; how long one lasts at most; at this share of its men it goes back; so many behind the bank lose the day; OPEN: so many times the horsemen, when he finds a gap open and sends everybody at once
const ATTACK = [{ break: 12, shoot: 6, ride: 14 }, { break: 20, shoot: 8, ride: 18, side: 5, raja: 1 }];
const LATE = ['At this pace the north gap will not be closed in time. It needs more carriers.', 'At this pace the middle gap will not be closed in time. It needs more carriers.', 'At this pace the river gap will not be closed in time. It needs more carriers.']; // said once for each gap, when its hands are too few for the time that is left
const CLOSED = [ // every line that can be shown stands written out here and in docs/writing/lachit.json
  ['The north gap is closed. One is still open.', 'The north gap is closed. Two are still open.'],
  ['The middle gap is closed. One is still open.', 'The middle gap is closed. Two are still open.'],
  ['The river gap is closed. One is still open.', 'The river gap is closed. Two are still open.'],
];
const ARRIVED = ['Raja Ram Singh has arrived, and the north gap is still open. His horsemen ride for it!', 'Raja Ram Singh has arrived, and the middle gap is still open. His horsemen ride for it!', 'Raja Ram Singh has arrived, and the river gap is still open. His horsemen ride for it!'];
const MAKING = ['They are making for the north gap.', 'They are making for the middle gap.', 'They are making for the river gap.'];
const AGAIN = ['Now they come at the north gap, and some at the middle gap.', 'Now they come at the middle gap.', 'Now they come at the river gap, and some at the middle gap.'];
const safe = {}, covered = (type) => (safe[type] ||= { ...UNITS[type], armor: (UNITS[type].armor || 0) + COVER, brief: undefined });
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const piece = (g, k, i) => { const [x, y] = BANK[k].tiles[i]; return g.wallAt(O + x, O + y, 0, true); };
const stands = (g, k, i) => { const [x, y] = BANK[k].tiles[i]; return !g.map.passable(O + x, O + y); }; // a piece of bank, or a rock that does as well
const carriers = (g) => mine(g, 0).filter((u) => u.basket); // they are villagers to the game, so that nobody counts them among the soldiers; their name and pace are those of the basket carrier

export const earthwall = {
  places: { BANK, POST, KEKURI, JURIA, SARAI, HANDS, REACH }, // for the practice players
  names: ['Ahoms', 'Mughals'], flags: ['ahom', 'mughal'], nobuild: true, notrain: true, weather: 'fair', most: 110,
  land: land.with({
    starts: [land.marks.Juria, land.marks['Agyathuri camp']],
    keep: (x, y) => BANK.some((s) => s.tiles.some(([a, b]) => Math.hypot(x - a, y - b) < 4)) || [POST, KEKURI, JURIA, SARAI, CAMP].some((p) => Math.hypot(x + O - p.x, y + O - p.y) < 9),
    sights: [['well', 103.5, 31.5], ['haystack', 95.5, 31.5], ['cart', 107.5, 34.5], ['well', 122.5, 48.5], ['haystack', 128.5, 50.5], ['cart', 118.5, 52.5], ['woodpile', 113.5, 58.5], ['pots', 110.5, 53.5], ['mound', 113.5, 47.5], ['mound', 91.5, 30.5], ['cart', 89.5, 31.5]],
  }),
  story: 'Raja Ram Singh of Amber was coming up the river with horsemen, guns and twenty-one Rajput chiefs. Lachit Borphukan knew what such riders do on open ground. So he wanted to leave no open ground. Between the hills and the Brahmaputra the people of Assam were raising banks of earth, and the work was not finished. Lachit Borphukan needed more days than he had. So he wrote to Raja Ram Singh. He asked him politely why he had come. While Raja Ram Singh answered, the people carried baskets.',
  hint: 'Close the line of earth banks between the hills and the river, and send letters to win time.',
  truth: '<b>What happened in 1669:</b> the trick worked. While Raja Ram Singh talked, the Ahoms finished their defences. Then Lachit Borphukan answered that he would rather fight than give up land. For two years Guwahati stayed closed to Raja Ram Singh. The Ahoms came out at night and vanished again, and he complained of “thieves’ affairs”. According to tradition the Borphukan put his own uncle to death, because a bank was not ready, and said: “My uncle is not greater than my country.” One historian says that the chronicles do not have the story. One of them does report the Borphukan’s order that whoever neglected his duty would pay with his life.',

  setup(g) {
    g.task = { part: 1, left: ARRIVES[g.difficulty], letters: 0, read: 0, gap: BANK.map(() => ({ n: 0, w: 0 })), holes: [], through: 0, said: {}, n: 0 };
    for (const p of g.players) { p.age = 4; p.popCap = 110; for (const k in p.res) p.res[k] = 0; }
    clear(g, (e) => BANK.some((s) => far(e, s.at) < 7 || far(e, s.front) < 5 || far(e, s.behind) < 5) || far(e, POST) < 8 || far(e, SARAI) < 7 || far(e, CAMP) < 9 || HOMES.some((h) => far(e, h) < 7));
    BANK.forEach((s) => s.tiles.forEach(([x, y], i) => { if (!s.gap.includes(i)) this.raise(g, x, y, FIRM); }));
    for (const [x, y] of HOUSES) { const b = calm(raise(g, 'house', 0, O + x, O + y)); if (b) b.style = 1; }
    for (const [x, y] of [[-5, -3], [1, -6], [5, -1], [-2, 4], [4, 5]]) calm(raise(g, 'camp', 1, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y));
    for (const [x, y] of [[4, -4], [5, 2]]) calm(raise(g, 'camp', 0, Math.round(POST.x) + x, Math.round(POST.y) + y)); calm(raise(g, 'ahomhall', 0, Math.round(POST.x) + 7, Math.round(POST.y) - 2)); // the hall of the commander, behind the line: nobody's target
    know(g, land.open); mapped(g);
    put(g, 'lachit', 0, POST.x, POST.y); put(g, 'archer', 0, POST.x - 4, POST.y + 2, 22, 11); put(g, 'matchlockman', 0, POST.x - 4, POST.y + 6, 10, 10); put(g, 'spearman', 0, POST.x - 3, POST.y - 5, 22, 11);
    for (const u of put(g, 'villager', 0, KEKURI.x - 4, KEKURI.y + 4, 14, 7)) { u.fled = true; u.home = 0; u.basket = 1; u.def = UNITS.basketman; }
    for (const u of put(g, 'villager', 0, JURIA.x - 6, JURIA.y + 1, 16, 4)) { u.fled = true; u.home = 1; u.basket = 1; u.def = UNITS.basketman; }
    const R = put(g, 'ramsingh', 1, CAMP.x, CAMP.y)[0]; R.fled = true; R.umbrella = true; for (const u of [...put(g, 'rajput', 1, CAMP.x - 3, CAMP.y + 3, 8, 4), ...put(g, 'mughalhorse', 1, CAMP.x + 3, CAMP.y + 3, 8, 4), ...put(g, 'matchlockman', 1, CAMP.x, CAMP.y - 4, 6, 6)]) { u.fled = true; u.camp = 1; }
  },
  raise(g, x, y, hp) { // one piece of bank: earth with a bamboo fence on it (wall style 8)
    if (!g.canPlace(0, 'wall', O + x, O + y, true)) return null;
    for (const u of g.ents) if (u.kind === 'unit' && !u.dead && Math.floor(u.x) === O + x && Math.floor(u.y) === O + y) { const s = BANK.reduce((b, q) => (far(u, q.at) < far(u, b.at) ? q : b)), side = u.owner ? s.front : s.behind, d = far(u, side) || 1, p = g.map.nearestPassable(Math.floor(u.x + (side.x - u.x) / d * 2), Math.floor(u.y + (side.y - u.y) / d * 2)); if (p) { u.x = p[0] + 0.5; u.y = p[1] + 0.5; u.path = null; u.order = null; } }
    const b = g.addBuilding('wall', 0, O + x, O + y, true); b.style = 8; b.maxHp = b.hp = hp; b.seen = true; b.look = 0; return b; // look: the painter sets it when he first draws the piece; until then a plain one, for whoever asks how tall it is
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, dt = g.time - (T.at ?? g.time); T.at = g.time; mend(g);
    const L = hero(g, 'lachit', 'Lachit Borphukan'), once = (key, text, p, bad) => { if (T.said[key]) return; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); };
    if (!L) { T.end = 'lachit'; g.over = 'defeat'; return; }
    for (const u of soldiers(g, 0)) if (!u.def.hero) { const k = BANK.findIndex((s) => far(u, s.at) < 16), in_ = k >= 0 && BANK[k].tiles.some(([x, y], i) => Math.hypot(u.x - O - x - 0.5, u.y - O - y - 0.5) < NEAR && stands(g, k, i)), d = in_ ? covered(u.type) : UNITS[u.type]; if (u.def !== d) u.def = d; }
    this.over(g); for (const u of g.ents) if (u.basket && u.def !== UNITS.basketman) u.def = UNITS.basketman;
    const men = carriers(g), open = BANK.map((s, k) => s.gap.length - T.gap[k].n);
    if (T.part === 1) {
      if (g.time > 3) once('m1', 'Every hand that can carry a basket is on the bank.'); if (g.time > 11) once('m2', 'Three gaps are still open. The widest is by the river, and it needs the most time.', BANK[2].at); if (g.time > 21) once('m3', 'Send basket carriers into the rings. While Raja Ram Singh reads a letter, he does not march.');
      this.dig(g, T, dt, men, once);
      if (g.time > 45) BANK.forEach((q, k) => { const G = T.gap[k]; if (open[k] > 0 && (open[k] * WORK[lvl] - G.w) / Math.max(G.hands || 0, 0.5) > T.left + (3 - T.letters) * 40) { G.late = (G.late || 0) + dt; if (G.late > 8) once('late' + k, LATE[k], q.at, true); } else G.late = 0; });
      if (T.read && g.time > T.read) { T.read = 0; say(g, ['An answer has come, polite and firm. Keep digging.', 'He believes our letters less each time.', 'His last answer is short. He will come and look at the bank himself.'][T.letters - 1], T.letters > 1); }
      for (const u of mine(g, 0, 'horseman')) if (u.letter) { if (far(u, WEST) < 4 || g.time > u.letter + 40) leave(g, u); else go(g, [u], WEST); }
      T.left = Math.max(0, T.left - dt); if (T.letters < 3 && T.left < ROAD + 25) once('near', 'His vanguard is near. Soon no letter will stop him.', null, true); if (T.left < ROAD && T.letters < 3) once('road', 'Raja Ram Singh is on the march. He stops for no letter any more.', null, true); if (T.left < SIGHT) once('drums', 'Drums in the west. The first horsemen are in sight.', SARAI, true);
      if (T.left <= 0) { T.open = open.reduce((a, b) => a + b, 0); this.attack(g, T, 0); }
      return;
    }
    const foes = soldiers(g, 1).filter((u) => u.att), A = T.att;
    if (T.part === 2 || T.part === 4) {
      for (const u of men) { const h = HOMES[u.home]; if (far(u, h) > 6) go(g, [u], h); }
      this.press(g, T, foes);
      if (T.through >= DEEP[lvl]) { T.end = 'through'; g.over = 'defeat'; return; }
      if (soldiers(g, 0).length < 8) { T.end = 'few'; g.over = 'defeat'; return; }
      const left = foes.filter((u) => !u.def.hero).length;
      const diggers = foes.filter((u) => u.role === 'b').length, shut = BANK.every((q, k) => q.tiles.every((t, i) => stands(g, k, i)));
      if (left <= A.first * GIVES || g.time > A.t0 + LASTS || (shut && diggers <= 1 && g.time > A.t0 + 20)) { // without their beldars the riders have nowhere to ride
        for (const u of mine(g, 1)) if (u.att) { u.att = 0; u.back = g.time; u.fled = true; u.order = null; }
        if (T.part === 4) { g.over = 'victory'; return; }
        T.part = 3; T.since = g.time; say(g, 'They are going back. Mend the bank before they return.'); for (const u of men) u.order = null;
      }
    } else if (T.part === 3) {
      { // between the attacks the carriers know their work: whoever has no order goes to the nearest hole, or to the nearest piece that is worn
        const spots = [...T.holes.map(([k, i]) => BANK[k].tiles[i]), ...BANK.flatMap((q, k) => q.tiles.filter((t, i) => { const b = piece(g, k, i); return b && b.hp < b.maxHp * 0.98; }))].map(([x, y]) => spot(x + 0.5, y + 0.5));
        if (spots.length) { once('self', 'The carriers go to the broken pieces by themselves.'); for (const u of men) if (!u.order || u.order.t === 'wait') { const to = spots.reduce((b, q) => (far(u, q) < far(u, b) ? q : b)); if (far(u, to) > REACH - 1.5) g.cmdMove([u], to.x + (u.id % 3) - 1, to.y + ((u.id >> 2) % 3) - 1, false); } }
      }
      this.dig(g, T, dt, men, once); this.heal(g, T, dt, men); for (const u of soldiers(g, 0)) if (!u.def.hero && u.hp < u.maxHp) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.006 * dt);
      if (g.time > T.since + PAUSE) this.attack(g, T, 1);
    }
    for (const u of mine(g, 1)) if (u.back) { if (far(u, SARAI) < 6 || g.time > u.back + 45) leave(g, u); else go(g, [u], SARAI); }
  },

  over(g) { // whoever of yours is left outside a closed piece is helped over the bank
    BANK.forEach((s, k) => {
      if (!s.tiles.every((t, i) => stands(g, k, i))) return; const l = far(s.at, s.behind), nx = (s.behind.x - s.at.x) / l, ny = (s.behind.y - s.at.y) / l;
      for (const u of g.ents) if (u.kind === 'unit' && u.owner === 0 && !u.dead && !u.letter && far(u, s.at) < 16) {
        const c = s.tiles.reduce((b, t) => (Math.hypot(u.x - O - t[0] - 0.5, u.y - O - t[1] - 0.5) < Math.hypot(u.x - O - b[0] - 0.5, u.y - O - b[1] - 0.5) ? t : b)), dx = u.x - O - c[0] - 0.5, dy = u.y - O - c[1] - 0.5; if (Math.hypot(dx, dy) > 4 || dx * nx + dy * ny > 0) continue;
        const p = g.map.nearestPassable(Math.round(O + c[0] + nx * 2.2), Math.round(O + c[1] + ny * 2.2)); if (p && (p[0] - O - c[0]) * nx + (p[1] - O - c[1]) * ny > 0) { u.x = p[0] + 0.5; u.y = p[1] + 0.5; u.path = null; u.order = null; }
      }
    });
  },
  // ---- baskets: closing the gaps, and mending what was broken
  dig(g, T, dt, men, once) {
    BANK.forEach((s, k) => {
      const G = T.gap[k]; if (G.n >= s.gap.length) return; G.hands = Math.min(HANDS, men.filter((u) => far(u, s.at) < REACH).length); G.w += G.hands * dt;
      while (G.w >= WORK[g.difficulty] && G.n < s.gap.length) { const i = s.gap[G.n], [x, y] = s.tiles[i]; if (!stands(g, k, i) && !this.raise(g, x, y, FIRM * FRESHER[g.difficulty])) break; G.w -= WORK[g.difficulty]; G.n++; }
      if (G.n >= s.gap.length) { G.w = 0; G.hands = 0; const rest = BANK.filter((q, n) => T.gap[n].n < q.gap.length); ping(g, s.at); say(g, rest.length ? CLOSED[k][rest.length - 1] : 'The last gap is closed!'); }
    });
  },
  heal(g, T, dt, men) { // pieces that were broken through are raised again, damaged ones made good
    T.holes = T.holes.filter((h) => { const [k, i] = h, [x, y] = BANK[k].tiles[i], at = spot(x + 0.5, y + 0.5); h[2] += Math.min(HANDS, men.filter((u) => far(u, at) < REACH).length) * dt; return !(h[2] >= WORK[g.difficulty] * 0.35 && this.raise(g, x, y, FIRM * FRESHER[g.difficulty])); });
    T.worn = 0; BANK.forEach((s, k) => s.tiles.forEach((t, i) => { const b = piece(g, k, i); if (!b || b.hp >= b.maxHp * 0.98) return; T.worn++; const n = Math.min(6, men.filter((u) => far(u, b) < REACH).length); b.hp = Math.min(b.maxHp, b.hp + n * 3.2 * dt); }));
  },

  // ---- Ram Singh's two attacks
  attack(g, T, n) {
    const open = BANK.map((s, k) => s.gap.length - T.gap[k].n), w = ATTACK[n]; let k = T.att && T.att.k !== 1 ? 2 - T.att.k : g.rnd() < 0.5 ? 0 : 2; if (!n && Math.max(...open) > 0) k = open.indexOf(Math.max(...open)); // through the widest opening, if there is one
    const s = BANK[k], at = SARAI, all = [], tag = (us, role, to = k) => { for (const u of us) { u.att = n + 1; u.role = role; u.to = to; all.push(u); } };
    tag(put(g, 'beldar', 1, at.x - 3, at.y, lot(g, w.break * (n ? SECOND[g.difficulty] : 1)), 5), 'b'); tag(put(g, 'archer', 1, at.x + 4, at.y + 1, lot(g, w.shoot), 4), 's'); const riders = lot(g, w.ride / 2 * (!n && T.open ? OPEN[g.difficulty] : 1)); tag(put(g, 'rajput', 1, at.x, at.y + 5, riders, 6), 'r'); tag(put(g, 'mughalhorse', 1, at.x + 1, at.y + 9, riders, 6), 'r');
    if (w.side) tag(put(g, 'beldar', 1, at.x + 8, at.y - 2, lot(g, w.side), 3), 'b', 1);
    T.att = { k, t0: g.time, first: all.length }; T.part = n ? 4 : 2; g.events.push({ type: 'land', x: at.x, y: at.y });
    if (w.raja) { const R = mine(g, 1, 'ramsingh')[0]; if (R) { R.x = at.x - 6; R.y = at.y + 6; R.path = null; R.order = null; } }
    if (!n) { for (const u of mine(g, 0, 'horseman')) if (u.letter) leave(g, u); if (T.open) say(g, ARRIVED[k], true); else say(g, 'Raja Ram Singh has arrived. The bank is closed from the hills to the river.'); }
    say(g, 'They are coming to the bank. Bring the archers forward.', true); ping(g, s.at); say(g, n && w.side ? AGAIN[k] : MAKING[k], true);
    say(g, 'The people with the baskets go home until it is over.');
  },
  press(g, T, foes) {
    const way = BANK.map((s, k) => s.tiles.findIndex((t, i) => !stands(g, k, i))); // where a section is open or broken through
    for (const [k, i] of BANK.flatMap((s, k) => s.tiles.map((t, i) => [k, i]))) if (!stands(g, k, i) && T.gap[k].n >= BANK[k].gap.length && !T.holes.some((h) => h[0] === k && h[1] === i)) { T.holes.push([k, i, 0]); const [x, y] = BANK[k].tiles[i]; ping(g, spot(x, y)); if (T.holeSaid !== T.part) { T.holeSaid = T.part; say(g, 'They have broken through the bank! Only spears can hold the hole now.', true); } } // said once in an attack, however many pieces fall
    for (const u of foes) {
      const s = BANK[u.to]; if (u.def.hero) continue;
      if (far(u, s.behind) < 4.5) { leave(g, u); T.through++; if (T.through === 1) { ping(g, s.behind); say(g, 'Horsemen are behind the bank!', true); } continue; }
      if (way[u.to] >= 0) { if (!u.order || u.order.t === 'wait' || (u.order.t === 'attack' && g.byId.get(u.order.id)?.kind === 'building')) g.cmdMove([u], s.behind.x, s.behind.y, true); continue; }
      if (u.role === 'b') { const span = Math.min(4, Math.floor(s.tiles.length / 2)), i = Math.max(0, Math.min(s.tiles.length - 1, s.mid + ((u.id % 5) - 2) * Math.max(1, Math.round(span / 2)))), b = piece(g, u.to, i) || piece(g, u.to, s.mid) || s.tiles.map((t, j) => piece(g, u.to, j)).find(Boolean); if (b && (!u.order || u.order.t !== 'attack' || u.order.id !== b.id)) g.cmdAttack([u], b); }
      else if (u.role === 's') { if (!u.order && far(u, s.front) > 3) g.cmdMove([u], s.front.x + (u.id % 5) - 2, s.front.y + (u.id % 3) - 1, false); }
      else if (far(u, s.stage) > 5) go(g, [u], s.stage); else still(u);
    }
  },

  acts(g) { const T = g.task; return T.part === 1 && T.letters < 3 && !T.read && T.left > ROAD ? [{ key: 'letter', label: `Send a letter to Raja Ram Singh (${3 - T.letters} left)` }] : []; },
  act(g, key) {
    const T = g.task; if (key !== 'letter' || T.part !== 1 || T.letters >= 3 || T.read || T.left <= ROAD) return;
    T.left += GAIN[g.difficulty][T.letters]; T.letters++; T.read = g.time + READS; say(g, 'A rider has taken the letter to Raja Ram Singh.');
    const out = BANK[2].front, [r] = put(g, 'horseman', 0, out.x - 2, out.y + 2); if (r) { r.fled = true; r.letter = g.time; }
  },

  rings(g) {
    const T = g.task, out = [];
    if (T.part === 1 || T.part === 3) BANK.forEach((s, k) => { if (T.gap[k].n < s.gap.length) out.push({ x: s.at.x, y: s.at.y, r: REACH - 0.5, bad: !T.gap[k].hands }); });
    if (T.part === 3) { for (const [k, i] of T.holes) { const [x, y] = BANK[k].tiles[i]; out.push({ x: O + x + 0.5, y: O + y + 0.5, r: REACH - 0.5, bad: true }); } }
    if (T.part === 2 || T.part === 4) { out.push({ x: BANK[T.att.k].at.x, y: BANK[T.att.k].at.y, r: 6, bad: true }); if (ATTACK[T.part / 2 - 1].side) out.push({ x: BANK[1].at.x, y: BANK[1].at.y, r: 3, bad: true }); }
    return out;
  },
  tasks(g) {
    const T = g.task, name = (s) => s.name[4].toUpperCase() + s.name.slice(5), foes = soldiers(g, 1).filter((u) => u.att).length;
    if (T.part === 1) {
      const out = [{ text: 'Close every gap in the bank before Raja Ram Singh arrives', bar: T.gap.reduce((a, G) => a + G.n, 0) / BANK.reduce((a, s) => a + s.gap.length, 0) }, { text: `Raja Ram Singh arrives in ${clock(T.left)}`, bad: T.left < 60 }];
      BANK.forEach((s, k) => { const G = T.gap[k], n = s.gap.length - G.n; if (n) out.push({ text: `${name(s)}: ${n} open, ${G.hands || 0} of ${HANDS} hands`, bad: !G.hands, bar: (G.n + G.w / WORK[g.difficulty]) / s.gap.length }); });
      out.push(T.read ? { text: 'He is reading the letter', bar: 1 - (T.read - g.time) / READS } : T.left <= ROAD && T.letters < 3 ? { text: 'He is on the march: too late for letters', bad: true } : `Letters left: ${3 - T.letters}`); out.push('Then hold the bank against two attacks'); return out;
    }
    const out = [{ text: 'Then hold the bank against two attacks', bar: (T.part - 2) / 4 + (T.part === 3 ? 0.25 : 0) }];
    if (T.part === 3) { out.push(`They return in ${clock(Math.max(0, T.since + PAUSE - g.time))}`); const n = T.holes.length + BANK.reduce((a, s, k) => a + s.gap.length - T.gap[k].n, 0); if (n) out.push({ text: `Holes in the bank: ${n}`, bad: true }); if (T.worn) out.push(`Pieces to mend: ${T.worn}`); }
    else { out.push({ text: `${T.part === 2 ? 'First' : 'Second'} attack: ${foes} men at ${BANK[T.att.k].name}`, bad: true }); const s = BANK[T.att.k], hp = s.tiles.map((t, i) => piece(g, T.att.k, i)).filter(Boolean), low = hp.length ? Math.min(...hp.map((b) => b.hp / b.maxHp)) : 0; out.push({ text: 'Weakest piece of the bank', bar: low, bad: low < 0.4 }); }
    if (T.through) out.push({ text: `Enemies behind the bank: ${Math.min(T.through, DEEP[g.difficulty])} of ${DEEP[g.difficulty]}`, bad: true });
    return out;
  },
  risks: (g) => [alive('Lachit Borphukan', mine(g, 0, 'lachit')[0])],

  ending(g) {
    const T = g.task; if (g.over === 'victory') return ['The bank holds', 'The line was closed and it had held. Raja Ram Singh had a great army and nowhere to ride.'];
    if (T.end === 'lachit') return ['Lachit Borphukan is wounded', 'Lachit Borphukan was wounded, and his guards carried him across the river. Without him the line did not hold. Keep him behind the bank, among the archers.'];
    if (T.end === 'few') return ['Too few are left', 'There were too few men left to stand on the bank. Keep them behind it, and let the arrows do the work.'];
    return T.open ? ['The horsemen are through', 'The horsemen came through before the bank was closed. Write sooner, and dig at the widest gap first.'] : ['The bank is broken', 'The horsemen came through a hole in the bank. Put the archers where they attack, and the spears behind the weakest piece.'];
  },
};
