// The campaign of Maharana Pratap of Mewar. Facts and sources: docs/campaigns.md, section 5.
// Made: chapters 2, 3, 4 and 6 of the plan. Chittor (1), Kumbhalgarh (5) and The Last Hunt (7) need siege guns and a hall that moves; they come in between later.
// In all of them Rajputs stand on both sides, unarmed drivers and their oxen run off unharmed, and the horse Chetak carries his master home.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave, fort, inside } from './kit.js';

const FORCE = { easy: 0.7, standard: 1, hard: 1.12 }, force = (g) => FORCE[g.difficulty] || 1;
const many = (g, n) => Math.max(1, Math.round(n * force(g)));
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), spot = (x, y) => ({ x: O + x, y: O + y });
const slant = (s, d) => [(s + d) / 2, (s - d) / 2]; // s: down the screen, d: to the right
const NAMES = ['Mewar', 'Mughals'], FLAGS = ['mewar', 'mughal'];

// ---------------------------------------------------------------- the land. Places are those of the 72-tile square, without O
const hash = (i, j) => { let h = Math.imul(i * 374761393 + j * 668265263, 1274126177); h ^= h >>> 15; return ((Math.imul(h, 1103515245) ^ (h >>> 13)) >>> 0) / 4294967296; };
const bump = (x, y, wide) => { // soft hills of chance, 0 to 1
  x /= wide; y /= wide; const i = Math.floor(x), j = Math.floor(y), u = (x - i) ** 2 * (3 - 2 * (x - i)), v = (y - j) ** 2 * (3 - 2 * (y - j));
  return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v;
};
const off = (x, y, row) => { // how far from a row of points joined by straight lines
  let best = 1e9;
  for (let k = 1; k < row.length; k++) { const [a, b] = row[k - 1], [c, d] = row[k], t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2))); best = Math.min(best, Math.hypot(x - a - (c - a) * t, y - b - (d - b) * t)); }
  return best;
};
// A hillside: out is how many tiles one is beyond the open ground. Its foot is a closed edge of trees and crags; higher up it is thinner, and nobody gets there.
const hillside = (out, rnd, crags = 0.12) => (out <= 0 ? null : out < 2.3 ? (rnd() < crags ? 'stone' : 'tree') : rnd() < (out < 7 ? 0.46 : 0.2) ? 'tree' : rnd() < 0.03 ? 'stone' : null);

const begin = (g, task) => {
  g.task = task;
  for (const p of g.players) { p.age = 3; p.popCap = 60; for (const k in p.res) p.res[k] = 0; }
};
// Land the men of Mewar have known since they were children: it is on the map from the start, though not who stands on it now.
const know = (g, open) => { const N = g.map.size, seen = g.players[0].explored; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (g.map.inside(i, j) && open(i + 0.5 - O, j + 0.5 - O) < 3.5) seen[j * N + i] = 1; };
const mapped = (g) => { for (const b of g.ents) if (b.kind === 'building') b.seen = true; }; // where their houses and walls are, any herdsman can tell
const cheer = (g, part) => { for (const u of soldiers(g, 0)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * part); }; // rest and food
const wounded = (g) => { // those who outlived the battle in truth do not die in it here: they are led away
  for (const u of mine(g, 0)) if (u.fled && u.def.hero && u.type !== 'pratap' && u.type !== 'amarsingh') { if (!u.gone) { u.gone = g.time + 4; say(g, `${u.def.name} is wounded and is led away.`); } else if (g.time > u.gone) leave(g, u); }
};
const ping = (g, at) => g.events.push({ type: 'land', x: at.x, y: at.y });
const near = (g, o, at, r) => soldiers(g, o).filter((u) => far(u, at) < r);
const beacon = (g, x, y) => { const b = raise(g, 'beacon', 1, Math.floor(O + x), Math.floor(O + y)); b.fled = true; return b; }; // fled: nobody can harm it
const go = (g, units, at) => { for (const u of units) if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - at.x, u.order.y - at.y) > 4) g.cmdMove([u], at.x, at.y, false); };

// ================================================================ Haldighati, 18 June 1576
const PASS = [slant(80, 0), slant(94, 5), slant(108, -4), slant(122, 5), slant(142, 0)], MOUTH = spot(...slant(86, 1)), HOME = spot(...slant(133, 2)), CAMP = spot(8, 8);
// The bodies on the plain, where they stand, and when they come if they are left alone. The centre waits for the drums.
const BODIES = [
  { name: 'their van', at: [27, 27], men: { rajput: 6, matchlockman: 4 }, t: 100 },
  { name: 'their left wing', at: [37, 13], men: { mughalhorse: 7, mughalbow: 3 }, t: 190 },
  { name: 'their right wing', at: [13, 37], men: { mughalhorse: 9, mughalbow: 2 }, t: 270 },
  { name: 'their centre', at: [16, 16], men: { mansingh: 1, elephant: 1, rajput: 6, matchlockman: 6 }, t: 1e9 },
];
// After the drums: seconds, men, words.
const FRESH = [
  { t: 0, men: { mughalhorse: 9, mughalbow: 4 }, say: 'Kettle-drums! “The emperor himself is coming!” It is not true, but the broken men turn round, and the rear guard rides up.' },
  { t: 110, men: { rajput: 9, mughalhorse: 5 }, say: 'Madho Singh brings up the reserve of Amber. Rajput rides against Rajput.' },
  { t: 230, men: { rajput: 7, mughalhorse: 4, mughalbow: 4, matchlockman: 4 }, say: 'Now Man Singh himself comes forward on his elephant, with the whole centre.' },
];
const plain = (x, y) => { const s = x + y, d = x - y; return (Math.hypot((s - 42) / 45, d / 50) - 1) * 28 + (bump(x, y, 7) - 0.5) * 7; }; // below 0: on the plain

export const haldighati = {
  names: NAMES, flags: FLAGS,
  land: {
    woods: 'hills', starts: [slant(128, 4), [9, 9]], soil: [1.12, 1.12, 0.52], // yellow as turmeric, haldi, from which the place has its name
    grow: (x, y, rnd) => hillside(Math.min(plain(x, y), off(x, y, PASS) - 3.4 - bump(x, y, 4)), rnd, 0.3) || (plain(x, y) < -5 && bump(x + 90, y, 5) > 0.83 && rnd() < 0.4 ? 'tree' : null),
    earth: (x, y) => off(x, y, PASS) < 6 || bump(x, y + 50, 6) > 0.46 || (x + y > 66 && bump(x, y, 3) > 0.35),
    keep: () => true, roads: [[slant(142, 0), slant(122, 5), slant(108, -4), slant(94, 5), slant(80, 0), [30, 32], [16, 16], [4, 6]]],
  },
  story: 'You are <b>Pratap</b>, Rana of Mewar. Four embassies have come from the emperor Akbar, and four times you have refused to stand before his throne. Now his general Man Singh of Amber waits beyond the pass of Haldighati. He is a Rajput like you. Your first line is led by Hakim Khan Sur, an Afghan who will not serve the Mughals. The Bhil archers wait among the rocks. Man Singh has more men. You have the first charge.',
  hint: 'Break their wings, then drive Man Singh from the field. Keep Pratap alive.',

  setup(g) {
    begin(g, { bodies: BODIES.map((b) => ({ n: 0, state: 0 })), drums: 0, fresh: 0, said: 0 });
    know(g, (x, y) => Math.min(plain(x, y), off(x, y, PASS) - 5));
    const P = put(g, 'pratap', 0, O + 42, O + 42)[0]; P.umbrella = true;
    put(g, 'rajput', 0, O + 42, O + 44, 5, 3);
    put(g, 'hakimkhan', 0, O + 38, O + 38); put(g, 'horseman', 0, O + 39, O + 39, 6, 3);
    put(g, 'ramshah', 0, O + 47, O + 35); put(g, 'rajput', 0, O + 48, O + 36, 5, 3);
    put(g, 'jhala', 0, O + 35, O + 47); put(g, 'rajput', 0, O + 36, O + 48, 5, 3);
    put(g, 'elephant', 0, O + 45, O + 40); put(g, 'elephant', 0, O + 40, O + 45);
    put(g, 'ranapunja', 0, O + 45, O + 45); put(g, 'bhil', 0, O + 46, O + 46, 10, 4);
    BODIES.forEach((b, k) => {
      for (const [type, n] of Object.entries(b.men)) for (const u of station(put(g, type, 1, O + b.at[0] - (type === 'matchlockman' ? -2 : 0), O + b.at[1] - (type === 'matchlockman' ? -2 : 0), type === 'mansingh' || type === 'elephant' ? 1 : many(g, n), 4))) { u.body = k; g.task.bodies[k].n++; }
    });
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pratap', 'Pratap'), J = mine(g, 0, 'jhala')[0], man = mine(g, 1, 'mansingh')[0], foes = soldiers(g, 1);
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'Man Singh’s army stands in several bodies on the plain. Strike one at a time. The wounded can rest in the pass behind you.'); }

    // who has been let loose, who has broken
    T.bodies.forEach((b, k) => {
      const men = foes.filter((u) => u.body === k), def = BODIES[k];
      if (b.state === 0 && (g.time > def.t || men.some((u) => u.lastHit || (u.order && u.order.t === 'attack')))) b.state = 1;
      if (b.state === 1 && !T.drums && k < 3 && men.length <= b.n * 0.4) {
        b.state = 2; const n = T.bodies.filter((q) => q.state === 2).length;
        say(g, `You have broken ${def.name}! ${men.length > 1 ? 'What is left of it runs.' : ''}`);
        for (const u of men) { u.rout = true; u.fled = true; } // nobody can catch them
        if (n === 3) { T.beat = g.time + 40; say(g, 'Their whole front is running! Gather your men while there is time.'); }
      }
    });
    if (!T.drums && (T.beat ? g.time > T.beat : g.time > 480)) { // the rear guard comes up with drums, and a rumour runs along the lines
      T.drums = g.time; T.bodies.forEach((b, k) => { if (k < 3) b.state = 1; }); for (const u of mine(g, 1)) if (u.rout) { u.rout = false; u.fled = false; u.hp = Math.max(u.hp, u.maxHp * 0.6); }
      put(g, 'bhil', 0, O + 44, O + 46, 6, 3); put(g, 'rajput', 0, O + 46, O + 44, 4, 2); say(g, 'Rana Punja’s last men come down from the rocks to stand with you.');
    }
    const fresh = T.drums && FRESH[T.fresh];
    if (fresh && g.time >= T.drums + fresh.t) {
      T.fresh++; let q = 0; for (const [type, n] of Object.entries(fresh.men)) for (const u of put(g, type, 1, CAMP.x + 5 * (q % 2), CAMP.y + 5 * (q++ >> 1) + 1, many(g, n), 5)) u.body = 4;
      if (T.fresh === FRESH.length) { T.bodies[3].state = 1; T.total = soldiers(g, 1).length; }
      ping(g, CAMP); say(g, fresh.say, true);
    }
    for (const u of soldiers(g, 0)) if (u.x + u.y - 2 * O > 82 && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 6) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.015); // rest and water in the pass

    // everybody would like to have the man under the umbrella
    const shade = mine(g, 0).find((u) => u.umbrella) || null;
    if (!T.won) for (const u of mine(g, 1)) if (u.rout && far(u, CAMP) > 5) go(g, [u], CAMP);
    const loose = foes.filter((u) => (T.bodies[u.body] ? T.bodies[u.body].state === 1 : true));
    if (!T.drums) for (const u of loose) if (u.x + u.y - 2 * O > 80) { const [x, y] = BODIES[u.body].at; g.cmdMove([u], O + x, O + y, false); } // before the drums nobody follows you into the pass
    if (!T.won) { const keen = loose.filter((u) => T.given || u.id % 3 === 0); hunt(g, keen, shade, T.given ? 30 : 9); hunt(g, loose.filter((u) => !keen.includes(u))); guard(g, foes.filter((u) => !loose.includes(u)), 12); }
    if (T.given && P) for (const u of loose) if (u.order && u.order.t === 'attack' && u.order.id === P.id && far(u, P) > 2.5) { u.order = null; u.path = null; } // nobody looks for him now

    // until the last act his guard brings Man Singh back when he is pressed; then it keeps the worst from him until his army is spent
    const guarded = !T.total || foes.length > Math.max(5, T.total * 0.42);
    if (man && !T.total && !man.fled && man.hp < man.maxHp * 0.6) { man.fled = true; man.away = true; say(g, 'His guard leads Man Singh’s elephant back. He will come again, with fresh men.'); }
    if (man && man.away) { if (T.total) { man.away = man.fled = false; man.hp = man.maxHp; } else if (far(man, CAMP) > 5) go(g, [man], CAMP); }
    if (man && T.total && !man.fled && guarded && man.hp < man.maxHp * 0.55) { man.hp = man.maxHp * 0.55; if (!T.shield) { T.shield = 1; say(g, 'His guard closes round Man Singh’s elephant. Thin out his army first.'); } }
    if (T.shield === 1 && !guarded) { T.shield = 2; say(g, 'His guard is spent. Now go for Man Singh’s elephant!'); }
    if (((man && man.fled && !man.away) || (T.total && foes.length < 4)) && !T.won) {
      T.won = g.time; say(g, 'Man Singh turns his elephant. His army is leaving the field!');
      for (const u of mine(g, 1)) g.cmdMove([u], CAMP.x + g.rnd() * 5, CAMP.y + g.rnd() * 5, false);
    }
    if (T.won) for (const u of mine(g, 1)) if (!u.order || far(u, CAMP) < 6) leave(g, u);

    if (T.drums && !T.given && P && J && P.hp < P.maxHp * 0.5 && !T.offer) { T.offer = 1; say(g, 'Everybody hunts the umbrella. The Jhala chief asks for it: give it to him, and they will follow him instead of you.', true); }
    if (T.given && !T.shown && !J) { T.shown = 1; say(g, 'The Jhala chief has fallen under the umbrella. Do not waste it: ride for the pass!', true); }
    if (T.fresh > 1 && !T.way && g.time > T.drums + 125) { T.way = 1; say(g, 'If the day is lost, Mewar still needs you. Bring Pratap back through the pass, behind you, and he lives to fight on.'); }
    mend(g); wounded(g);
    if (!P) { T.end = 'fallen'; g.over = 'defeat'; }
    else if (T.won && g.time > T.won + 8) { T.end = 'field'; g.over = 'victory'; }
    else if (T.way && !T.won && far(P, HOME) < 5) { T.end = 'pass'; g.over = 'victory'; }
  },
  acts(g) { // the button under the tasks
    const T = g.task, P = mine(g, 0, 'pratap')[0];
    return T.offer && !T.given && P && mine(g, 0, 'jhala')[0] ? [{ key: 'umbrella', label: 'Give the Jhala the umbrella' }] : [];
  },
  act(g, key) {
    const T = g.task, P = mine(g, 0, 'pratap')[0], J = mine(g, 0, 'jhala')[0];
    if (key !== 'umbrella' || T.given || !P || !J) return;
    T.given = g.time; P.umbrella = false; J.umbrella = true; J.hp = Math.min(J.maxHp, J.hp + J.maxHp * 0.4);
    say(g, 'The Jhala chief rides off under the umbrella, and the whole army follows him. Now take Pratap back through the pass.'); ping(g, HOME);
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'pratap')[0], man = mine(g, 1, 'mansingh')[0], left = man && T.total ? Math.max(0, (man.hp / man.maxHp - 0.25) / 0.75) : T.won ? 0 : 1;
    const out = [T.won ? 'Man Singh is leaving the field' : { text: T.drums ? 'Drive Man Singh from the field' : `Break their front: ${T.bodies.filter((b) => b.state === 2).length} of 3 bodies`, bar: T.drums ? left : undefined, bad: true }];
    if (T.way && !T.won) out.push(`Or bring Pratap home through the pass${P ? `: ${Math.round(Math.max(0, far(P, HOME) - 5))} steps` : ''}`);
    out.push({ text: `Keep Pratap alive${health(P)}`, bar: P ? P.hp / P.maxHp : 0 });
    if (T.given) { const J = mine(g, 0, 'jhala')[0]; out.push(J ? `The Jhala has the umbrella${health(J)}` : 'The Jhala has fallen'); }
    return out;
  },

  truth: '<b>What happened on 18 June 1576:</b> the first charge shook the Mughal army badly, but the field remained with Man Singh. When his rear guard came up with drums, the rumour ran that Akbar himself had arrived. Pratap was wounded, and got away because a Jhala chief took the royal emblems and drew the enemy upon himself. The Jhala, Hakim Khan Sur and Ramshah Tomar all died there. Badayuni, who fought on the Mughal side, counts about 500 dead; other numbers differ. The victory brought little: Man Singh did not pursue, Pratap was not caught, and Akbar kept Man Singh away from court for a time. No writer of the time names Pratap’s horse. That he was called Chetak and carried his wounded master to safety is told in later poems of Mewar. Some people today claim a victory for Pratap. Most historians do not accept it.',
  ending(g) {
    const { won, lost } = { won: g.stats[1].lost, lost: g.stats[0].lost };
    if (g.over !== 'victory') return ['Pratap is struck down', 'His horse carries him off the yellow earth, but he will not lead an army again.'];
    return g.task.end === 'pass' ? ['Pratap lives', `The field is Man Singh’s, but not the man he came for. ${lost} of yours stay behind. The hills close behind you.`] : ['The field is yours', `Man Singh’s army goes back the way it came. ${lost} of your men and ${won} of his lie on the plain of Khamnor.`];
  },
};

// ================================================================ Gogunda, summer 1576
const TOWN = { x0: 28, y0: 28, x1: 44, y1: 44 };
const ROADS = [ // each from the edge of the land to the gate, and on into the town
  { name: 'northern', row: [slant(18, -26), [8, 24], [15, 31], [21, 34], [27, 36.5], [34, 36]], gate: ['w', 7] },
  { name: 'eastern', row: [slant(62, 54), [52, 10], [44, 15], [38, 21], [36.5, 27], [36, 34]], gate: ['n', 7] },
  { name: 'southern', row: [slant(116, 24), [64, 46], [56, 44], [50, 38], [45, 36.5], [38, 36]], gate: ['e', 7] },
];
const GLADE = [48, 62], RING = [GLADE, [38, 60], [24, 56], [14, 46], [13, 30], [16, 18], [28, 10], [42, 14], [54, 13], [62, 26], [60, 42], [56, 54], GLADE];
const CLEAR = [[GLADE, 6.5], [[14, 31], 6.5], [[44, 14], 6.5], [[59, 45], 6.5], [[14, 47], 4], [[62, 28], 4], [[27, 10], 4]];
// below 0: open ground. In front of a path (down the screen) the trees stand further off, or their crowns would hide who walks on it.
const open3 = (x, y) => Math.min(...ROADS.map((r) => Math.min(off(x, y, r.row) - 3, off(x - 2.4, y - 2.4, r.row) - 2.2, off(x - 4, y - 4, r.row) - 1.6)), off(x, y, RING) - 2.6, off(x - 2, y - 2, RING) - 1.8, ...CLEAR.map(([[a, b], r]) => Math.hypot(x - a, y - b) - r - (bump(x, y, 3) - 0.5) * 2), Math.max(TOWN.x0 - 4 - x, x - TOWN.x1 - 5, TOWN.y0 - 4 - y, y - TOWN.y1 - 5));
const ORDER = [2, 0, 1, 2, 1, 0], GRAIN = { easy: 0.23, standard: 0.20, hard: 0.185 }, THROUGH = 8; // part of the store eaten in a second, in hundredths

export const gogunda = {
  names: NAMES, flags: FLAGS,
  land: {
    woods: 'hills', starts: [GLADE, [36, 36]],
    grow: (x, y, rnd) => hillside(open3(x, y), rnd, 0.06), earth: (x, y) => ROADS.some((r) => off(x, y, r.row) < 1.5) || (x > TOWN.x0 && x < TOWN.x1 && y > TOWN.y0 && y < TOWN.y1) || Math.hypot(x - 48, y - 62) < 3,
    keep: () => true, roads: ROADS.map((r) => r.row),
  },
  story: 'The field is lost, and strangers sit in your house at Gogunda. They have put barricades across the streets, for fear that you will come by night. Let them wait. There is little grain in the town, and every sack must come over the hills. You know each path, and the Bhils know each tree. Do not attack the town. Take the roads away from it, and the army will have to leave.',
  hint: 'Take the supply carts on the three roads. Do not go near the town.',

  setup(g) {
    begin(g, { grain: 100, n: 0, next: 28, through: 0, taken: 0, said: 0 });
    know(g, open3); const t = TOWN; fort(g, { x0: O + t.x0, y0: O + t.y0, x1: O + t.x1, y1: O + t.y1, gates: ROADS.map((r) => r.gate) });
    raise(g, 'town', 1, O + 37, O + 37); for (const [k, x, y] of [['house', 30, 30], ['house', 33, 30], ['house', 41, 30], ['house', 30, 41], ['house', 34, 41], ['storehouse', 30, 33], ['tower', 41, 41], ['tower', 41, 33], ['tower', 30, 38]]) raise(g, k, 1, O + x, O + y);
    const n = (k) => Math.round(k * Math.max(0.9, force(g)));
    station([...put(g, 'mughalhorse', 1, O + 34, O + 33, n(6), 3), ...put(g, 'matchlockman', 1, O + 34, O + 39, n(7), 4), ...put(g, 'swordsman', 1, O + 39, O + 35, n(6), 3), ...put(g, 'rajput', 1, O + 35, O + 36, n(5), 3)]);
    put(g, 'pratap', 0, O + 48, O + 60); put(g, 'ranapunja', 0, O + 50, O + 60);
    put(g, 'horseman', 0, O + 47, O + 62, 12, 4); put(g, 'bhil', 0, O + 51, O + 62, 8, 3); mapped(g);
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pratap', 'Pratap'), say_ = (t, bad) => say(g, t, bad), carts = mine(g, 1, 'supplycart'), foes = soldiers(g, 1);
    if (!T.said && g.time > 4) { T.said = 1; say_('Three roads lead to the town, and your hidden path runs across all three. Wait where they meet it, and take the carts there.'); }
    // a day passes in the town
    const dt = g.time - (T.at ?? g.time); T.at = g.time;
    if (!T.gone) T.grain = Math.max(0, T.grain - dt * (GRAIN[g.difficulty] || GRAIN.standard));
    if (T.said === 1 && T.grain < 50) { T.said = 2; say_('The men in the town are down to half their grain. Deserters say that nobody dares to go out for more.'); }

    // the next convoy: first the dust is seen, then it comes
    const road = ROADS[ORDER[T.n % ORDER.length]], from = spot(...road.row[0]);
    if (!T.gone && !T.warned && g.time > T.next - 18) { T.warned = 1; say_(`Dust over the hills: carts are coming on the ${road.name} road.`); ping(g, spot(...road.row[1])); }
    if (!T.gone && g.time > T.next) {
      const k = T.n++, pair = k > 3 && k % 2 ? 2 : 1, guards = Math.min(9, many(g, 2.6 + k * 0.45)); T.next = g.time + Math.max(37, 46 - k); T.warned = 0;
      for (let q = 0; q < pair; q++) {
        const [cart] = put(g, 'supplycart', 1, from.x, from.y + q * 2), [driver] = put(g, 'carter', 1, from.x + 1, from.y + q * 2 + 1);
        Object.assign(cart, { fled: true, road: ROADS.indexOf(road), leg: 1, driver: driver.id, dir: 1 }); driver.fled = true; driver.cart = cart.id;
        const kinds = k < 2 ? ['swordsman'] : k % 3 === 2 ? ['mughalhorse', 'mughalbow'] : ['swordsman', 'mughalhorse', k > 5 ? 'matchlockman' : 'swordsman'], own = q ? 1 : guards;
        for (let i = 0; i < own; i++) put(g, kinds[i % kinds.length], 1, from.x - 1 + (i % 3), from.y - 1 - Math.floor(i / 3)).forEach((u) => { u.cart = cart.id; });
      }
    }

    for (const c of carts) {
      if (c.left) { if (g.time > c.left) leave(g, c); continue; } // empty, by the side of the road
      const row = ROADS[c.road].row, aim = spot(...row[c.leg]), D = g.byId.get(c.driver), foe = near(g, 0, c, 4.5), own = foes.filter((u) => far(u, c) < 6.5);
      if (foe.length && !own.length && foe.some((u) => far(u, c) < 3)) { // yours: the driver runs, the oxen run off, and there is supper
        c.left = g.time + 45; g.cmdStop([c]); c.anim = 'idle'; T.taken++; g.events.push({ type: 'unhitch', x: c.x, y: c.y, dir: c.dir });
        if (D) { D.run = g.time + 9; g.cmdMove([D], c.x + (c.x - foe[0].x) * 3, c.y + (c.y - foe[0].y) * 3, false); }
        cheer(g, 0.3); const join = mine(g, 0, 'bhil').length < 14 ? put(g, 'bhil', 0, c.x + 2, c.y + 2, 2) : []; if (mine(g, 0, 'horseman').length < 12) put(g, 'horseman', 0, c.x - 2, c.y - 2, 1);
        say_(`The cart is yours. ${T.taken === 1 ? 'The driver runs, and nobody hurts the oxen. ' : ''}Your men eat well${join.length ? ', and new men join you' : ''}.`);
        continue;
      }
      if (far(c, aim) < 1.6 && ++c.leg >= row.length) {
        T.through++; T.grain = Math.min(100, T.grain + 9); leave(g, c); if (D) leave(g, D);
        say_(`A cart has reached the town: ${T.through} of ${THROUGH}. ${THROUGH - T.through <= 2 ? 'It must not happen again!' : ''}`, true); continue;
      }
      if (foe.length) { if (c.order) g.cmdStop([c]); } else if (!c.order) { const to = spot(...row[c.leg]); g.cmdMove([c], to.x, to.y, false); }
      if (D && !D.run && far(D, c) > 1.8) go(g, [D], c);
    }
    for (const d of mine(g, 1, 'carter')) if ((d.run && g.time > d.run) || (!d.run && !g.byId.get(d.cart))) leave(g, d);
    // the guards keep beside their cart; when it is gone they make for the town, or fight on
    for (const u of foes) if (u.cart) {
      const c = g.byId.get(u.cart);
      if (c && !c.dead && !c.left) { if ((!u.order || u.order.t === 'move') && far(u, c) > 3.2) { const to = spot(...ROADS[c.road].row[c.leg]), L = Math.max(1, far(c, to)); g.cmdMove([u], c.x + ((to.x - c.x) / L) * 1.8, c.y + ((to.y - c.y) / L) * 1.8, false); } } else if (!u.order) { if (far(u, spot(36, 36)) < 7) leave(g, u); else g.cmdMove([u], O + 36, O + 36, true); }
    }
    guard(g, foes, 13);
    if (!T.close && P && near(g, 0, spot(36, 36), 13).length) { T.close = 1; say_('Too close! The town is full of soldiers and has towers. Stay among the trees.', true); }

    if (!T.gone && T.grain <= 0) { T.gone = g.time; say_('Their store is empty. The gates open, and the army marches off along the northern road!'); for (const u of mine(g, 1)) { u.post = null; u.cart = 0; u.fled = true; } }
    if (T.gone) for (const u of mine(g, 1)) { const out = spot(...ROADS[0].row[1]); if (far(u, out) < 5) leave(g, u); else go(g, [u], out); }
    mend(g); wounded(g);
    if (!P) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.through >= THROUGH) { T.end = 'fed'; g.over = 'defeat'; } else if (T.gone && g.time > T.gone + 12) g.over = 'victory';
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'pratap')[0], road = ROADS[ORDER[T.n % ORDER.length]], on = [...new Set(mine(g, 1, 'supplycart').filter((c) => !c.left).map((c) => ROADS[c.road].name))];
    if (T.gone) return ['The army is leaving Gogunda'];
    return [
      { text: `Grain left in the town: ${Math.ceil(T.grain)}%`, bar: T.grain / 100, bad: true },
      on.length ? `Carts now on: ${on.join(', ')} road` : `Next cart: ${road.name} road, ${clock(Math.max(0, T.next - g.time))}`,
      `Got through: ${T.through} of ${THROUGH}. Taken: ${T.taken}`,
      `Keep Pratap alive${health(P)}`,
    ];
  },

  truth: '<b>What happened in the summer of 1576:</b> Man Singh took Gogunda within a week of the battle at Haldighati. His army was the winner, and yet it sat behind barricades and ran short of grain, because the roads were not safe. So we are told by later writers, who quote Badayuni, a man of that army. It soon left, and Pratap returned; the usual date is July 1576, but it is poorly recorded. In October Akbar set out for Mewar himself with a much larger army. Gogunda, Udaipur and Kumbhalgarh passed into Mughal hands for a time, and Pratap went deeper into the hills. From now on he avoided big battles.',
  ending(g) {
    if (g.over === 'victory') return ['Gogunda is yours again', `They held every street and had nothing to eat. You took ${g.task.taken} carts and never touched the wall.`];
    return g.task.end === 'fed' ? ['The town is fed', 'Eight carts have come through. With full stores the army can stay as long as it likes.'] : ['Pratap is struck down', 'His men carry him away through the trees. Without him, nobody holds the roads.'];
  },
};

// ================================================================ Mohi, 1577
const POST = { x0: 28, y0: 28, x1: 43, y1: 43 }, HEART = spot(36, 36), EXIT = [slant(58, 52), [50, 12], [46, 26], [42, 33]], AWAY = spot(...EXIT[0]);
const LAIR = [20, 60], COLUMNS = [[53, 24], [47, 19], [55, 36], [49, 47]], EVERY = 78, LATE = 420; // seconds between the columns
const RIDES = [[[24, 46], [36, 54], [50, 54], [36, 50]], [[18, 30], [26, 16], [20, 22], [14, 40]], [[58, 44], [60, 30], [52, 52], [54, 42]]]; // where the patrols go
const moor = (x, y) => { const s = x + y, d = x - y; return Math.min((Math.hypot((s - 70) / 58, d / 53) - 1) * 30 + (bump(x, y, 8) - 0.5) * 9, Math.hypot(x - LAIR[0], y - LAIR[1]) - 5, off(x, y, [LAIR, [28, 54]]) - 2.5, off(x, y, EXIT) - 3); };

export const mohi = {
  names: NAMES, flags: FLAGS,
  land: {
    woods: 'hills', starts: [[30, 24], [46, 50]],
    grow: (x, y, rnd) => { const m = moor(x, y); return hillside(m, rnd, 0.05) || (m < -2 && Math.hypot(x - 36, y - 36) > 15 && off(x, y, EXIT) > 4 && bump(x, y + 40, 4.5) > 0.76 && rnd() < 0.62 ? 'tree' : null); },
    earth: (x, y) => bump(x + 20, y, 7) > 0.58 || Math.hypot(x - 36, y - 36) < 9, soil: [1.02, 0.97, 0.9],
    keep: (x, y) => Math.hypot(x - 36, y - 36) < 15 || off(x, y, EXIT) < 5 || Math.hypot(x - LAIR[0], y - LAIR[1]) < 9, roads: [EXIT, [[36, 40], [36, 50], [30, 60], slant(118, -40)]],
  },
  story: 'The emperor himself came to look for you, and he did not find you. He has gone on, for his empire is large. Now the armies that he left in Mewar are called away too, one column after another. Three thousand horsemen stay behind at Mohi to guard the plain, under an officer named Mujahid Beg. If you strike while the columns are near, they will turn round. If you wait too long, Mohi will have walls. Choose your hour well.',
  hint: 'Stay hidden and count the columns. When the last one has gone, strike Mohi.',

  setup(g) {
    begin(g, { left: 0, next: EVERY, alarm: 0, burn: 0, said: 0, wall: [] });
    know(g, moor); const t = POST; clear(g, (e) => Math.hypot(e.x - HEART.x, e.y - HEART.y) < 14);
    // half the stockade stands; the rest is built while you wait. The gap in the middle of the south side stays for the gate
    const ring = [];
    for (let k = t.x0; k <= t.x1; k++) ring.push([k, t.y0]); for (let k = t.y0 + 1; k <= t.y1; k++) ring.push([t.x1, k]); for (let k = t.x1 - 1; k >= t.x0; k--) ring.push([k, t.y1]); for (let k = t.y1 - 1; k > t.y0; k--) ring.push([t.x0, k]);
    const gate = (x, y) => (x > 33 && x < 38 && (y === t.y1 || y === t.y0));
    ring.forEach(([x, y], k) => { if (gate(x, y)) return; if (k < 34) { if (g.canPlace(1, 'wall', O + x, O + y, true)) g.addBuilding('wall', 1, O + x, O + y, true); } else g.task.wall.push([O + x, O + y]); });
    g.addBuilding('gate_x', 1, O + 34, O + t.y0, true); g.task.todo = g.task.wall.length;
    raise(g, 'stable', 1, O + 30, O + 30); raise(g, 'barracks', 1, O + 38, O + 30); raise(g, 'house', 1, O + 40, O + 36); raise(g, 'house', 1, O + 40, O + 39); raise(g, 'storehouse', 1, O + 30, O + 39);
    g.task.fire = beacon(g, 36, 35).id;
    const all = (list) => list.flatMap(([type, x, y, n]) => put(g, type, 1, O + x, O + y, type === 'mujahidbeg' ? 1 : many(g, n), 3));
    for (const u of station(all([['mujahidbeg', 36, 38, 1], ['mughalhorse', 33, 36, 9], ['mughalbow', 38, 38, 5], ['swordsman', 35, 41, 7], ['matchlockman', 33, 33, 6]]))) u.at = 'post';
    COLUMNS.forEach(([x, y], k) => { for (const u of station(all([['elephant', x, y, 1], ['mughalhorse', x - 1, y + 2, 4], ['matchlockman', x + 2, y - 2, 3], ['rajput', x + 2, y + 2, 2]]))) u.column = k; });
    RIDES.forEach((r, k) => { for (const u of all([['mughalhorse', ...r[0], 2], ['mughalbow', r[0][0] + 1, r[0][1] + 1, 2]])) { u.ride = k; u.leg = 1; } });
    put(g, 'pratap', 0, O + LAIR[0], O + LAIR[1]); put(g, 'rajput', 0, O + LAIR[0] - 2, O + LAIR[1], 8, 3); put(g, 'horseman', 0, O + LAIR[0] + 2, O + LAIR[1] + 1, 7, 3);
    put(g, 'bhil', 0, O + LAIR[0], O + LAIR[1] + 3, 8, 4); put(g, 'swordsman', 0, O + LAIR[0] + 1, O + LAIR[1] - 3, 7, 3); mapped(g);
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pratap', 'Pratap'), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time;
    const cols = foes.filter((u) => u.column !== undefined), post = foes.filter((u) => u.at === 'post'), beg = mine(g, 1, 'mujahidbeg')[0], fire = g.byId.get(T.fire);
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'Four columns stand on the plain. Stay among the trees until they have gone. Small patrols you may catch, far from the others and quietly.'); }
    // the columns leave one after another
    if (T.left < 4 && g.time > T.next) { T.next = g.time + EVERY; T.left++; say(g, T.left < 4 ? `Column ${T.left} of 4 marches off to the east.` : 'The last column is leaving. Let it get out of hearing.'); }
    for (const u of cols) if (u.column < T.left && !fire.lit) { u.post = null; if (far(u, AWAY) < 5) leave(g, u); else if (!u.order || u.order.t === 'move') go(g, [u], AWAY); }
    if (T.left === 4 && !cols.length && !T.free) { T.free = g.time; say(g, 'They are gone. Nobody will hear Mohi now. Strike, before the stockade is closed and a new army comes!'); ping(g, HEART); }
    const come = fire.lit ? cols.filter((u) => far(u, HEART) < 24 && near(g, 0, u, 20).length) : []; hunt(g, come); guard(g, cols.filter((u) => !come.includes(u)), 11); // the columns that are still here come to help
    guard(g, post, 14);
    // the patrols ride their rounds
    for (const u of foes) if (u.ride !== undefined && !u.order) { const r = RIDES[u.ride], to = spot(...r[u.leg % r.length]); if (far(u, to) < 3) u.leg++; g.cmdMove([u], ...Object.values(spot(...r[u.leg % r.length])), true); }
    RIDES.forEach((r, k) => { // a patrol that is caught leaves its horses
      if ((T.caught ||= []).includes(k) || foes.some((u) => u.ride === k)) return; T.caught.push(k); cheer(g, 0.4);
      if (P) put(g, 'horseman', 0, P.x + 1, P.y + 1, 3); say(g, `A patrol is caught: ${T.caught.length} of ${RIDES.length}. Three of your men ride its horses now, and nobody at Mohi knows of it.`);
    });
    // the stockade grows
    if (T.wall.length && g.time > 150 + (T.todo - T.wall.length) * 13) {
      const [x, y] = T.wall.shift();
      if (g.canPlace(1, 'wall', x, y, true)) { let on = false; g.forUnitsNear(x + 0.5, y + 0.5, 1.2, (u) => { if (!u.dead && Math.floor(u.x) === x && Math.floor(u.y) === y) on = true; }); if (on && (T.skip = (T.skip || 0) + 1) < 40) T.wall.push([x, y]); else g.addBuilding('wall', 1, x, y, true); }
      if (!T.wall.length) { if (g.canPlace(1, 'gate_x', O + 34, O + POST.y1, true)) g.addBuilding('gate_x', 1, O + 34, O + POST.y1, true); raise(g, 'tower', 1, O + 31, O + 40); say(g, 'The stockade of Mohi is closed. You will have to break it now.', true); }
    }
    // the alarm fire: lit when the post is attacked, or men are killed where the others can hear it
    const heard = foes.some((u) => u.lastHit && g.time - u.lastHit < 2 && far(u, HEART) < 26 && (u.at === 'post' || u.column !== undefined || far(u, HEART) < 14 || cols.some((c) => far(c, u) < 13)));
    if (heard && !T.fled) T.stir = (T.stir || 0) + dt; else if (!heard) T.stir = 0;
    if (heard && !fire.lit && T.stir > 3 && post.length > 2) { fire.lit = true; say(g, cols.length ? 'The alarm fire of Mohi is burning, and a column is still near. Get away, before it turns round!' : 'The alarm fire is burning, but nobody is left to see it.', !!cols.length); ping(g, fire); }
    if (heard) T.loud = g.time;
    if (fire.lit && (g.time - (T.loud || 0) > 25 || !post.length)) fire.lit = false;
    if (fire.lit && cols.length) T.alarm = Math.min(1, T.alarm + dt / ({ easy: 75, hard: 45 }[g.difficulty] || 60));

    else if (T.alarm > 0) T.alarm = Math.max(0, T.alarm - dt / 200);
    if (!beg && !T.down) { T.down = 1; say(g, 'Mujahid Beg has fallen. Drive the last of them out of the stockade.'); }
    if (T.down && post.length && post.length <= 3) for (const u of post) { u.at = ''; u.post = null; u.fled = true; u.off = 1; } // they give it up
    for (const u of mine(g, 1)) if (u.off) { if (far(u, AWAY) < 5 || g.time - (T.offAt ||= g.time) > 14) leave(g, u); else go(g, [u], AWAY); }
    mend(g); wounded(g);
    if (!P) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.alarm >= 1) { T.end = 'back'; g.over = 'defeat'; } else if ((T.free && g.time > T.free + LATE) || soldiers(g, 0).length < 4) { T.end = 'late'; g.over = 'defeat'; } else if (T.down && !post.length) g.over = 'victory';
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'pratap')[0], beg = mine(g, 1, 'mujahidbeg')[0], near_ = soldiers(g, 1).some((u) => u.column !== undefined), done = 1 - T.wall.length / T.todo, men = soldiers(g, 1).filter((u) => u.at === 'post').length;
    const out = [T.free ? (beg ? `Defeat Mujahid Beg${health(beg)}` : `Clear the stockade: ${men} left`) : T.left < 4 ? `Wait. Columns gone: ${T.left} of 4. Next in ${clock(Math.max(0, T.next - g.time))}` : 'Wait until the last column is out of sight'];
    if (!T.free) out.push(`Catch patrols far from the others: ${(T.caught || []).length} of ${RIDES.length}`);
    if (T.alarm > 0 && near_) out.push({ text: 'The column hears the alarm', bar: T.alarm, bad: true });
    if (T.free) out.push({ text: `A new army is on the road: ${clock(Math.max(0, T.free + LATE - g.time))}`, bar: (g.time - T.free) / LATE, bad: true });
    out.push({ text: T.wall.length ? 'Their stockade' : 'Their stockade is closed', bar: 0.5 + done / 2, bad: true }, `Keep Pratap alive${health(P)}`);
    return out;
  },

  truth: '<b>What happened at Mohi:</b> in October 1576 Akbar came to Mewar himself, and on his way he left officers with 3,000 horsemen at Mohi. While other armies stood near, nothing happened. When Man Singh and his colleagues had been withdrawn, Pratap’s men attacked, and Mujahid Beg was killed. One history of Mewar says that the place was taken in September 1577. We found no second account, and nobody tells how many fell. It did not free Mewar: that same autumn Akbar sent Shahbaz Khan, one of his most stubborn generals. But the pattern was now clear to both sides. The emperor’s army could take any place in Mewar, and could not keep it once it left.',
  ending(g) {
    if (g.over === 'victory') return ['Mohi is empty', 'By the time the news reaches the road, you are back in the hills. The emperor holds only the ground his army stands on.'];
    if (g.task.end === 'late') return ['Mohi holds out', 'Too few of your men are left, or too much time has gone by. A new army is on the road, and you must go back to the hills.'];
    return g.task.end === 'back' ? ['The column has turned round', 'You struck too early. The plain is full of horsemen, and there is nowhere to hide on it.'] : ['Pratap is struck down', 'His horse brings him out of the fight, but the plain gives no cover, and the attack is over.'];
  },
};

// ================================================================ Dewair, autumn 1582
const VALLEY = [slant(108, -52), slant(112, -30), slant(117, 6), slant(114, 34), slant(100, 50), slant(82, 46), slant(73, 20), slant(74, -14), slant(66, -42), slant(48, -50), slant(34, -36), slant(30, -4), slant(33, 26), slant(28, 44)];
const POSTS = [slant(116, 14), slant(76, 32), slant(72, -28), slant(31, 14)], LINKS = [VALLEY.slice(3, 6), VALLEY.slice(6, 8), VALLEY.slice(8, 12)]; // the way from one to the next
const HOLD = [{ swordsman: 5, mughalbow: 3, mughalhorse: 3 }, { swordsman: 6, mughalhorse: 5, matchlockman: 4 }, { swordsman: 7, mughalhorse: 7, matchlockman: 3, mughalbow: 3 }, { swordsman: 8, mughalhorse: 9, matchlockman: 6, elephant: 2 }];
const gorge = (x, y) => Math.min(off(x, y, VALLEY) - 4.2 - bump(x, y, 6) * 2.2, ...POSTS.map(([a, b]) => Math.hypot(x - a, y - b) - 8.5));
const LIGHT = { easy: 13, standard: 10, hard: 8 }, DUSK = 360; // seconds to get a beacon to burn; seconds the last post must be held

export const dewair = {
  names: NAMES, flags: FLAGS,
  land: {
    woods: 'hills', starts: [VALLEY[0], VALLEY[13]], grow: (x, y, rnd) => hillside(gorge(x, y), rnd, 0.2), earth: (x, y) => off(x, y, VALLEY) < 1.6 || POSTS.some(([a, b]) => Math.hypot(x - a, y - b) < 5) || bump(x, y, 5) > 0.74,
    keep: () => true, roads: [VALLEY],
  },
  story: 'For four years you have been the hunted one. Now Akbar’s eyes are on Bengal and the Punjab, and his posts in Mewar are far from help. Bhamashah has opened his treasure, and there is an army again. At Dewair the road runs through a long valley, with post after post, and at each a beacon to call for aid. Your son Amar Singh rides beside you. Go quickly from one to the next. Let nobody light the fires.',
  hint: 'Take the four posts. Send riders to each beacon first, so that nobody can light it.',

  setup(g) {
    begin(g, { posts: POSTS.map(() => ({ n: 0, alert: 0, light: 0 })), at: 0, freed: 0, said: 0 });
    know(g, gorge);
    POSTS.forEach(([x, y], k) => {
      const b = beacon(g, x + (k === 1 ? 3 : k === 3 ? 2 : 4), y - (k === 1 ? -3 : 3)); b.beacon = k; g.task.posts[k].fire = b.id;
      raise(g, 'house', 1, O + Math.round(x) - 4, O + Math.round(y) - 4); if (k) raise(g, 'tower', 1, O + Math.round(x) - (k === 2 ? 0 : 3), O + Math.round(y) + 3); if (k === 3) { raise(g, 'barracks', 1, O + Math.round(x) + 3, O + Math.round(y) + 1); raise(g, 'stable', 1, O + Math.round(x) - 1, O + Math.round(y) - 7); }
      man(g, k, 1);
    });
    const [x, y] = VALLEY[0].map((v, n) => v + O + (n ? -1.5 : 1.5));
    put(g, 'pratap', 0, x + 2, y - 1); put(g, 'amarsingh', 0, x + 3, y + 1); put(g, 'rajput', 0, x, y - 1, 7, 3); put(g, 'horseman', 0, x + 1, y + 2, 6, 3); put(g, 'bhil', 0, x - 1, y, 8, 3); put(g, 'swordsman', 0, x + 4, y, 6, 3); mapped(g);
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pratap', 'Pratap'), A = hero(g, 'amarsingh', 'Amar Singh'), foes = soldiers(g, 1), dt = g.time - (T.now ?? g.time); T.now = g.time;
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'The first post is asleep. Its beacon stands beside it: put riders there, and nobody can light it.'); }
    T.posts.forEach((p, k) => {
      if (p.taken) return;
      const at = spot(...POSTS[k]), men = foes.filter((u) => u.at === k), fire = g.byId.get(p.fire);
      if (!p.alert && men.some((u) => u.lastHit || (u.order && u.order.t === 'attack'))) { p.alert = g.time; if (!fire.lit) say(g, `Post ${k + 1} is awake. A man runs to the beacon!`, true); }
      if (p.alert && !fire.lit) { // somebody runs to the fire, unless your men stand there
        const held = near(g, 0, fire, 3.4).length > 0, runner = men.filter((u) => !u.def.hero && u.def.cls !== 'elephant').sort((a, b) => far(a, fire) - far(b, fire))[0];
        if (held) p.light = Math.max(0, p.light - dt * 2);
        else if (runner) {
          if (far(runner, fire) < 2.2) { p.light += dt; g.cmdStop([runner]); runner.anim = 'idle'; } else go(g, [runner], { x: fire.x + 1, y: fire.y + 1 });
          if (p.light >= (LIGHT[g.difficulty] || 10)) { fire.lit = true; p.call = g.time + 6; ping(g, fire); say(g, k < 3 ? `The beacon of post ${k + 1} is burning! The next post will have twice the men.` : 'The last beacon is burning, and help is coming down the valley!', true); }
        }
        if (!p.rider && k < 3 && g.time > p.alert + 22 && men.length > 2) { // and later one rides to tell them
          const u = men.filter((q) => q.def.cls === 'cav').sort((a, b) => far(b, P || at) - far(a, P || at))[0];
          p.rider = 1; if (u) { u.at = -1; u.post = null; u.news = k + 1; u.leg = 0; g.cmdStop([u]); say(g, 'A rider breaks away to warn the next post. Catch him!', true); }
        }
      }
      if (p.call && g.time > p.call) { p.call = 0; warn(g, k + 1); }
      guard(g, men.filter((u) => !u.order || u.order.t !== 'move'), 15);
      // those who are left lay down their arms, the sooner the more have been let go before
      if (p.alert && men.length && men.length <= p.n * (0.3 + 0.08 * T.freed)) {
        T.freed++; for (const u of men) { u.fled = true; u.home = g.time + 10; g.cmdStop([u]); }
        say(g, T.freed === 1 ? 'They lay down their arms. Let them go home: the others will hear of it, and give up sooner.' : `${men.length === 1 ? 'One man lays' : `${men.length} men lay`} down their arms and may go home.`); men.length = 0;
      }
      if (p.alert && !men.length) {
        p.taken = g.time; T.at = T.posts.filter((q) => q.taken).length; cheer(g, 0.5); if (T.at < 4) put(g, 'rajput', 0, at.x, at.y, 3); // men of the valley p.call = 0; if (!fire.lit) T.quiet = (T.quiet || 0) + 1;
        for (const b of g.ents) if (b.kind === 'building' && b.owner === 1 && !b.dead && b.def.atk && far(b, at) < 12) g.kill(b); // they pull the tower down
        if (T.at < 4) say(g, `Post ${k + 1} is yours${fire.lit ? '' : ', and no fire was lit'}. Your men rest, and three riders of the valley join you. On to the next!`);
      }
    });
    for (const u of mine(g, 1)) {
      if (u.home) { if (g.time > u.home) leave(g, u); else if (!u.order) { const v = VALLEY[13]; g.cmdMove([u], O + v[0], O + v[1], false); } }
      if (u.news && !u.dead) { const way = [...LINKS[u.news - 1], POSTS[u.news]], to = spot(...way[u.leg]); if (far(u, to) < 5 && ++u.leg >= way.length) { u.at = u.news; station([u]); u.news = 0; warn(g, u.at); } else if (!u.order || u.order.t === 'attack') go(g, [u], spot(...way[Math.min(u.leg, way.length - 1)])); }
    }
    hunt(g, foes.filter((u) => u.at === 4));
    if (!T.friends && (T.at || g.time > 200)) { // the new army
      T.friends = 1; const [x, y] = VALLEY[0]; const came = [...put(g, 'bhamashah', 0, O + x + 2, O + y - 2), ...put(g, 'swordsman', 0, O + x + 2, O + y, 5, 3), ...put(g, 'horseman', 0, O + x + 1, O + y - 1, 4, 2)];
      const to = P || A; if (to) g.cmdMove(came, to.x, to.y, true); say(g, 'Bhamashah is here with the company that his treasure has raised.');
    }
    mend(g); wounded(g);
    // the last act: horsemen from the plain, the more of them the more fires they have seen
    if (T.at === 4 && !T.hold) { T.hold = g.time + DUSK; T.lit = T.posts.filter((p) => g.byId.get(p.fire).lit).length; T.wave = 0; say(g, T.lit ? `All four posts are yours. But ${T.lit === 1 ? 'one fire was' : `${T.lit} fires were`} seen on the plain, and horsemen are coming. Hold the last post until evening!` : 'All four posts are yours, and nobody has seen a fire. Only a small troop comes to look. Hold the last post until evening!'); }
    if (T.hold && T.wave < 4 && g.time > T.hold - DUSK + 25 + T.wave * 80) {
      const [x, y] = VALLEY[13], n = 4 + T.wave * 2 + T.lit * 2; T.wave++; ping(g, spot(x, y));
      for (const [type, share] of [['mughalhorse', 0.6], ['mughalbow', 0.4]]) for (const u of put(g, type, 1, O + x, O + y, many(g, n * share), 3)) u.at = 4;
    }
    if (!P || !A) { T.end = P ? 'prince' : 'fallen'; g.over = 'defeat'; } else if (T.hold && ((T.wave === 4 && !foes.some((u) => u.at === 4)) || (g.time > T.hold && near(g, 0, spot(...POSTS[3]), 14).length))) g.over = 'victory';
  },

  tasks(g) {
    const T = g.task, k = T.posts.findIndex((p) => !p.taken), p = T.posts[k], foes = soldiers(g, 1), rider = foes.some((u) => u.news), out = [{ text: `Posts taken: ${T.at} of 4`, bar: T.at / 4 }];
    if (T.hold) { out.length = 0; out.push({ text: `Hold the last post until evening: ${clock(Math.max(0, T.hold - g.time))}`, bar: 1 - (T.hold - g.time) / DUSK }, `Troops from the plain: ${T.wave} of 4 have come`); }
    if (rider) out.unshift('Catch the rider before he warns the next post');
    const lit = T.posts.findIndex((q, n) => !q.taken && q.light > 0 && !g.byId.get(q.fire).lit);
    if (lit >= 0) out.unshift({ text: `They are lighting the beacon of post ${lit + 1}`, bar: T.posts[lit].light / (LIGHT[g.difficulty] || 10), bad: true });
    else if (p) out.push(`Post ${k + 1}: ${g.byId.get(p.fire).lit ? 'the beacon burns' : p.warned ? 'warned, twice the men' : p.alert ? 'awake' : 'asleep'}`);
    out.push(`Keep Pratap${health(mine(g, 0, 'pratap')[0])} and Amar Singh${health(mine(g, 0, 'amarsingh')[0])} alive`);
    return out;
  },

  truth: '<b>What happened at Dewair:</b> we know little. By the accounts we have, all from Mewar’s side or later, Pratap’s men stormed the Mughal post at the pass of Dewair in the autumn of 1582, and many other posts were then given up. Some put it a year later. Tradition gives Prince Amar Singh the deed of the day, a spear thrust that went through the Mughal commander. But the same deed is told of a battle at the same place in 1606, and one of the two stories has probably borrowed from the other. Tradition also gives great numbers of dead and prisoners. They cannot be trusted. What is certain is the end: by the time he died in 1597, Pratap had most of Mewar back, but neither Chittor nor Mandalgarh.',
  ending(g) {
    if (g.over === 'victory') return ['The valley is yours', g.task.quiet >= 4 ? 'Four posts, and not one fire was lit. The garrisons further on hear of it, and pack.' : 'Four posts have fallen, one after another. The garrisons further on hear of it, and pack.'];
    return g.task.end === 'prince' ? ['Amar Singh is struck down', 'His father breaks off the attack to bring him home. The posts of Dewair remain.'] : ['Pratap is struck down', 'His son leads him out of the valley. The posts of Dewair remain.'];
  },
};
// The men of a post. times: how many of them, 1 for the usual watch
function man(g, k, times) {
  const at = spot(...POSTS[k]); let q = 0;
  for (const [type, n] of Object.entries(HOLD[k])) for (const u of station(put(g, type, 1, at.x + [-2, 2, 0, 3][q % 4], at.y + [1, -1, 3, 2][q++ % 4], type === 'elephant' ? 1 : many(g, n * times), 3))) { u.at = k; g.task.posts[k].n++; }
}
// News has reached a post: it wakes and calls in as many men again. Beyond the last one stands the relief from the plain.
function warn(g, k) {
  if (k === 4) { const [x, y] = VALLEY[13]; for (const [type, n] of [['mughalhorse', 6], ['mughalbow', 3]]) for (const u of put(g, type, 1, O + x, O + y, many(g, n), 3)) u.at = 4; ping(g, spot(x, y)); return; }
  const p = g.task.posts[k]; if (p.warned || p.taken) return;
  p.warned = 1; man(g, k, 1); say(g, `Post ${k + 1} has been warned and calls in more men.`, true);
}
