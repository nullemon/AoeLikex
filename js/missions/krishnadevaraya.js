// The campaign of Emperor Krishnadevaraya. Stories: docs/writing/krishnadevaraya.json (they are spoken: whoever changes one must have it recorded again). Facts and sources: docs/campaigns.md,
// "Krishnadevaraya"; the ground: docs/places/<chapter>.md.
// The First Year, 1509. Five lords, five camps, and all together are far too many. But they do not trust each other. Whoever is attacked sends riders to his neighbours; a neighbour who hears of it thinks
// for a while and then sends half of his men. So: horsemen on the roads first, then all the others against one camp. In the middle lies the Sultan, who has no power and must not be killed.
import { UNITS } from '../data.js';
export { udayagiri } from './krishnadevaraya_sieges.js';
export { kondavidu } from './krishnadevaraya_sieges.js';
export { raichur } from './krishnadevaraya_sieges.js';
import plain from '../lands/diwani.js';
import { O, put, raise, clear, mend, mine, say, soldiers, hero, guard, station, leave, fort, alive, clock } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, near, calm, cheer } from './pratap_land.js';

const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' ? 2.8 : 1.4) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const made = new Map(), called = (u, name, desc, more) => { const k = u.type + name + (more ? JSON.stringify(more) : ''); if (!made.has(k)) made.set(k, { ...UNITS[u.type], name, desc, brief: desc.split('. ')[0].replace(/\.?$/, '.'), ...more }); if (u.def !== made.get(k)) u.def = made.get(k); }; // the same figure under its own name
const walk = (g, u, p, slack = 2.5) => { if (far(u, p) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3)) g.cmdMove([u], p.x, p.y, false); };
const at = (s, d) => spot(55 + (s + d) / 2, 55 + (s - d) / 2), mark = (n) => spot(...plain.marks[n]), mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length }); // s: down the screen, d: to the right

// ================================================================ 1. The First Year
export const CAMPS = [
  { of: 'Golconda', lord: 'Qutb-ul-Mulk of Golconda', short: 'Qutb-ul-Mulk', words: 'A lord of the Sultan. He came from far away as a young man and has not forgotten who took him in.', at: mark('Golconda'), home: at(20, 74), men: { spearman: 8, swordsman: 8, archer: 7, savar: 3 } },
  { of: 'Ahmadnagar', lord: 'Malik Ahmad of Ahmadnagar', short: 'Malik Ahmad', words: 'A lord of the Sultan. He has built himself a city with gardens and would rather be there.', at: mark('Ahmadnagar'), home: at(20, -74), men: { spearman: 7, swordsman: 7, archer: 7, savar: 5 } },
  { of: 'Bidar', lord: 'Amir Barid of Bidar', short: 'Amir Barid', words: 'The Sultan’s minister. He rules for the Sultan, and he watches him too.', at: mark('Bidar'), home: at(-60, -20), men: { guardsman: 5, swordsman: 8, archer: 7, savar: 4 } },
  { of: 'Parenda', lord: 'Khwaja-i-Jahan of Parenda', short: 'Khwaja-i-Jahan', words: 'A lord of the Sultan. He counts his men every evening and does not like the number.', at: mark('Parenda'), home: at(-40, -74), men: { spearman: 8, swordsman: 7, archer: 7, savar: 4 } },
  { of: 'Bijapur', lord: 'Yusuf Adil Khan of Bijapur', short: 'Yusuf Adil Khan', words: 'The strongest of the lords. He loves music and good books, and he does not run.', at: mark('Bijapur'), home: at(-50, 74), men: { swordsman: 10, archer: 9, bijapurhorse: 9 } },
];
export const ROADS = [[0, 2, at(16, 24)], [0, 4, at(6, 60)], [1, 2, at(17, -34)], [1, 3, at(6, -62)], [2, 3, at(-10, -34)], [2, 4, at(-13, 16)]].map(([a, b, post]) => ({ a, b, post })); // between two camps, and where one can wait for a rider
export const HOME = mark('Home'), FOOT = mark('Foot'), QUIET = 60;
const FORT = { x0: 24, y0: 0, x1: 39, y1: 11 }, GATE = spot(30, 13.5);
const ARGUE = { easy: 185, standard: 170, hard: 165 }, WATCH = { easy: 60, standard: 80, hard: 80 }, HEARD = { easy: 15, standard: 22, hard: 24 }, THINKS = { easy: 26, standard: 16, hard: 10 }, FAST = { easy: 2.5, standard: 2.8, hard: 3.1 }, CARE = { easy: 5, standard: 50, hard: 12 }, BEARS = { easy: 30, standard: 42, hard: 0 }, HELP = { easy: 0.35, standard: 0.45, hard: 0.5 }, WALL = { easy: 3, standard: 4, hard: 5 }, CALLS = { easy: 3, standard: 4, hard: 6 };
// WALL: swordsmen and archers who wait below the fort. WATCH: how long all of them are on their guard after a camp has fallen. ARGUE: seconds after that until the lords agree. HEARD: what a rider who comes through takes away. THINKS: how long a lord thinks about it. CALLS: how many men a lord calls in when he has read a letter. CARE: how long the wounded Sultan lies among the swords. BEARS: so many seconds at least he can bear it, time to take the men back from him
const open = (c) => c.state === 'camp' || c.state === 'fight';

export const diwani = {
  names: ['Vijayanagara', 'Lords of the Sultan'], flags: ['vijayanagara', 'bahmani'], weather: 'fair', nobuild: true, notrain: true, folk: true,
  village: { standard: { war: { tire: 700 } }, hall: 'camp', guard: 0.65, most: 100, comes: 'The army is ready', near: 'The scouts have seen all five camps. One minute more.', here: 'The army is ready. Wait until the lords quarrel, and then go to them, one after the other.', raises: { camp: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['horseman'], elephantpen: ['elephant'] } },
  land: plain.with({
    starts: [plain.marks.Home, plain.marks.Bidar], wells: 0, soil: [1.12, 0.98, 0.8],
    keep: (x, y) => Math.hypot(x + O - HOME.x, y + O - HOME.y) < 11 || CAMPS.some((c) => Math.hypot(x + O - c.at.x, y + O - c.at.y) < 11) || ROADS.some((r) => Math.hypot(x + O - r.post.x, y + O - r.post.y) < 5) || Math.hypot(x + O - FOOT.x, y + O - FOOT.y) < 9,
    sights: [['well', 73, 101], ['haystack', 76, 104], ['cart', 96.5, 72.5], ['well', 101, 70]],
  }),
  story: '<b>Emperor Krishnadevaraya</b> had ruled for only a few months. The Sultan of Bidar had called his lords together, and they were riding south as they did almost every year. But it was no longer one army. The Sultan ruled in name, and each lord had his own land, his own camp and his own plans. The emperor’s old minister Timmarasu had looked at their tents. “Do not fight five men,” he said. “Fight one man, five times.”',
  hint: 'Gather, build and train soldiers first. Beat the lords one after another while they still wait for each other, and keep the Sultan safe.',

  setup(g) {
    begin(g, { c: CAMPS.map(() => ({ state: 'camp', first: 0, hear: 0, t: 0 })), left: ARGUE[g.difficulty] + (g.difficulty === 'standard' ? 60 : 0), watch: 60, beaten: 0, riders: 0, said: {}, sultan: 0, back: 0, came: 0 }); for (const p of g.players) { p.age = 4; p.popCap = 400; }
    for (const [x, y] of [[5, -8], [9, -4], [9, 3], [4, 8], [-3, 10]]) calm(raise(g, 'camp', 0, Math.floor(HOME.x) + x, Math.floor(HOME.y) + y));
    CAMPS.forEach((c, k) => { for (const [x, y] of [[-9, -6], [-5, -10], [2, -10], [-10, 1], [-7, 7], [8, -6]]) calm(raise(g, 'camp', 1, Math.floor(c.at.x) + x, Math.floor(c.at.y) + y)); });
    for (const [x, y] of [[70, 98], [74, 96], [78, 100], [72, 105], [96, 74], [101, 73], [98, 78], [104, 76]]) calm(raise(g, 'house', 0, O + x, O + y));
    fort(g, { x0: O + FORT.x0, y0: O + FORT.y0, x1: O + FORT.x1, y1: O + FORT.y1, gates: [['s', 4]] }); for (const [k, x, y] of [['tower', 26, 9], ['tower', 34, 9], ['house', 26, 2], ['storehouse', 35, 2], ['barracks', 35, 6]]) raise(g, k, 1, O + x, O + y);
    for (const b of g.active) if (b.kind === 'building') calm(b); know(g, plain.open); mapped(g); clear(g, (e) => far(e, HOME) < 9 || CAMPS.some((c) => far(e, c.at) < 8) || far(e, FOOT) < 8);
    const K = put(g, 'krishnadevaraya', 0, HOME.x, HOME.y - 2)[0]; K.umbrella = true; const M = put(g, 'timmarasu', 0, HOME.x + 5, HOME.y - 3)[0]; M.fled = true;
    ranks(g, 'spearman', 0, HOME.x - 7, HOME.y - 5, 16, 8); ranks(g, 'swordsman', 0, HOME.x + 2, HOME.y - 8, 16, 8); ranks(g, 'archer', 0, HOME.x - 7, HOME.y, 16, 8); ranks(g, 'horseman', 0, HOME.x + 1, HOME.y + 2, 18, 9); ranks(g, 'elephant', 0, HOME.x - 7, HOME.y + 5, 3, 3);
    CAMPS.forEach((c, k) => {
      let row = 0; const men = Object.entries(c.men).flatMap(([type, n]) => { const us = ranks(g, type, 1, c.at.x, c.at.y - 4 + row, many(g, n), UNITS[type].cls === 'cav' ? 4 : 7); row += UNITS[type].cls === 'cav' ? 4 : 2; return us; });
      const L = put(g, k === 4 ? 'yusufadil' : 'savar', 1, c.at.x + 1, c.at.y - 6)[0]; L.lord = 1; men.push(L); if (k === 2) { const S = put(g, 'mahmudbahmani', 1, c.at.x - 1, c.at.y - 6)[0]; S.sultan = 1; S.umbrella = true; S.fled = true; S.camp = 2; station([S]); }
      station(men); for (const u of men) u.camp = k; g.task.c[k].first = men.length;
    }); this.dress(g); for (const u of g.ents) if (u.lord && u.type === 'savar') u.hp = u.maxHp = u.def.hp;
  },
  dress(g) { // names; a lord does not die here, he goes home
    for (const u of mine(g, 1)) if (u.rider) called(u, 'Rider with a letter', 'He carries a call for help to another lord. Stop him on the road.', { speed: FAST[g.difficulty] }); else if (u.camp !== undefined) {
      const c = CAMPS[u.camp]; if (u.lord && u.type === 'savar') called(u, c.lord, c.words, { hp: 420, atk: 15, armor: 4, flees: 0.35 });
      else if (u.type === 'savar') called(u, `Horseman of ${c.of}`, `He rides for the lord of ${c.of} and for nobody else.`, { hp: 125, atk: 12 });
    }
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, K = hero(g, 'krishnadevaraya', 'Emperor Krishnadevaraya'), S = mine(g, 1).find((u) => u.sultan), done = (end, over) => { T.end = end; g.over = over; }; mend(g); this.dress(g);
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, us = soldiers(g, 0), all = mine(g, 1), of = (k) => all.filter((u) => u.camp === k && !u.fled && !u.rider), live = () => T.c.map((c, k) => k).filter((k) => open(T.c[k]));
    if (!K) return done('king', 'defeat'); if (T.dead) return done('sultan', 'defeat'); if (us.length < 7) return done('spent', 'defeat');
    if (g.time > 8) once('five', 'Five camps, and a wide gap between each of them. They are still on their guard. Wait until they quarrel, and then strike one camp with everybody.', CAMPS[2].at); if (g.time > (lvl === 'standard' ? 16 : 26)) once('roads', 'Their letters go by the roads. Put a few horsemen into each golden ring before the army strikes: three of them stop a rider.', ROADS[0].post);
    for (const u of us) if (u.hp < u.maxHp && !u.path && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.005); // rest heals

    // ---- those who go home
    for (const u of all) if (u.home) { const p = CAMPS[u.camp].home; walk(g, u, p, 3); if (far(u, p) < 5 || g.time > u.home + 45) leave(g, u); }
    const homeward = (k, men) => { for (const u of men) { u.home = g.time; u.fled = true; u.order = null; } }, over = (k, text) => { const c = T.c[k]; c.state = 'gone'; T.beaten++; for (const u of all) if (u.camp === k && u.aid && !u.fled && u.from !== k && open(T.c[u.from]) && far(u, CAMPS[k].at) > 13) { u.camp = u.from; u.aid = 0; u.post = u.own; T.c[u.from].first++; g.cmdMove([u], u.post.x, u.post.y, false); } homeward(k, all.filter((u) => u.camp === k && !u.sultan && !u.rider)); /* his riders ride on: they do not know it yet */ say(g, text); ping(g, CAMPS[k].at); };

    // ---- riders with letters
    for (const u of all) if (u.rider && !u.fled) {
      const q = u.rider, to = CAMPS[q.to].at; if (!open(T.c[q.to])) { u.rider = null; u.home = g.time; u.fled = true; continue; }
      if (near(g, 0, u, 6.5).length > 2) { u.rider = null; u.home = g.time; u.fled = true; T.stopped = (T.stopped || 0) + 1; continue; } // three of your men beside him, and he gives up his letter
      if (!q.past && far(u, q.via) < 3) q.past = 1; const p = q.past ? to : q.via; if (!u.path || !u.order || u.order.t !== 'move') g.cmdMove([u], p.x, p.y, false);
      if (far(u, to) < 8) { const c = T.c[q.to]; u.rider = null; u.camp = q.to; station([u]); if (!c.hear) { c.hear = g.time + THINKS[lvl]; c.help = q.from; const men = ranks(g, 'spearman', 1, to.x, to.y - 8, CALLS[lvl], 7); station(men); for (const v of men) v.camp = q.to; c.first += men.length; T.left = Math.max(12, T.left - (lvl === 'standard' && !T.beaten ? 12 : HEARD[lvl])); say(g, once('think', 'The first lord asks the others for help. They answer that they will think about it.', to, true) ? `${CAMPS[q.to].short} is calling in more men, and the lords will agree sooner.` : `A letter has reached ${CAMPS[q.to].short}. He is calling in more men, and the lords will agree sooner.`, true); ping(g, to); } }
    }
    T.riders = all.filter((u) => u.rider && !u.fled).length; if (T.rode > T.riders && T.caught !== undefined) { const lost = T.rode - T.riders - T.came; if (lost > 0) { T.caught += lost; if (T.caught) once('caught', 'A rider is stopped. His lord will wait for an answer.'); } } T.came = 0; T.rode = T.riders; T.caught ??= 0;

    // ---- the camps
    if (!T.back) T.c.forEach((c, k) => {
      if (!open(c)) return; const C = CAMPS[k], men = of(k), here = men.filter((u) => far(u, C.at) < 16), hit = near(g, 0, C.at, 15).length > 9, lord = men.find((u) => u.lord);
      if (c.state === 'camp' && hit) {
        c.state = 'fight'; c.t = g.time; c.sent = 0; if (g.time < T.watch) { c.sent = 1; const others = live().filter((n) => n !== k && !T.c[n].hear); for (const n of others) { T.c[n].hear = g.time + 1; T.c[n].help = k; T.c[n].whole = 1; } if (others.length) say(g, 'They were all on their guard. Every camp is sending help!', true); } if (c.pack) { T.left = Math.max(12, T.left - 50); say(g, 'They wanted to go home, and nobody let them. The other lords hear of it.', true); c.pack = 0; }
      }
      if (c.state === 'fight') {
        if (!c.sent && g.time > c.t + 5 && !c.hear) { // to every neighbour who is still there
          c.sent = 1; const to = ROADS.filter((r) => r.a === k || r.b === k).map((r) => ({ to: r.a === k ? r.b : r.a, via: r.post })).filter((r) => open(T.c[r.to]) && T.c[r.to].state === 'camp'); for (const r of to) { const [u] = put(g, 'savar', 1, C.at.x + (r.via.x - C.at.x) * 0.55, C.at.y + (r.via.y - C.at.y) * 0.55); if (!u) continue; u.camp = k; u.rider = { ...r, from: k }; u.hp = u.maxHp = lvl === 'easy' ? 50 : 75; ping(g, r.via); }
          if (to.length) say(g, `${C.short} is sending ${to.length === 1 ? 'a rider' : 'riders'} for help: to ${to.map((r) => CAMPS[r.to].short).join(' and ')}.`, true); T.rode += to.length;
        }
        for (const u of here) if (!u.order) { const foe = near(g, 0, C.at, 17).filter((o) => far(o, u) < 16).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); } if (!hit && g.time > c.t + 20 && !near(g, 0, C.at, 18).length) c.state = 'camp';
      }
      guard(g, men, c.state === 'fight' ? 15 : 9);
      if (c.hear && g.time > c.hear) { // half of his men go to the one who called
        const to = c.help; c.hear = 0; if (open(T.c[to]) && T.c[to].state === 'fight' && c.state === 'camp') { const go = men.filter((u) => !u.lord).sort((a, b) => a.id - b.id).filter((u, n, l) => n < l.length * (c.whole ? 0.9 : HELP[lvl])); c.whole = 0; for (const u of go) { u.from = u.aid ? u.from : k; u.own = u.aid ? u.own : u.post; u.camp = to; u.aid = 1; u.post = { x: CAMPS[to].at.x + (u.id % 5) - 2, y: CAMPS[to].at.y + (u.id % 3) }; g.cmdMove([u], u.post.x, u.post.y, true); } c.first -= go.length; T.c[to].first += go.length; say(g, `${C.short} is sending ${go.length} men to help. Be quick!`, true); ping(g, C.at); }
        else if (c.state === 'camp') say(g, `${C.short} has thought about it. It is too late, and he stays.`);
      }
      const out = soldiers(g, 1).filter((u) => u.aid && u.from === k && u.camp !== k).length; // those who are helping a neighbour have not gone home
      if (k !== 2 && !out && (men.length <= Math.max(3, c.first * 0.3) || (!lord && men.length < c.first * 0.55))) {
        over(k, `${C.short} is going home with those who are left.`); T.watch = g.time + WATCH[lvl]; T.left = ARGUE[lvl]; cheer(g, 0.1); const n = { easy: 13, standard: 14, hard: 16 }[lvl] + (T.stopped || 0) * 2; if (T.stopped) say(g, `The villages have heard that no answer came. ${T.stopped > 1 ? T.stopped + ' letters were' : 'One letter was'} stopped, and more men come.`); T.stopped = 0; ranks(g, 'spearman', 0, HOME.x - 3, HOME.y - 3, n, 6); ranks(g, 'archer', 0, HOME.x - 3, HOME.y - 1, n - 2, 6); say(g, 'Men from the villages have come to the camp. They want to join us.'); if (live().length > 1) say(g, 'The other lords are on their guard now. Rest, until they quarrel again.');
      }
    });
    // ---- one lord has had enough: the farthest from the fighting, once two are beaten
    if (!T.back && T.beaten >= 2 && !T.packed) { const k = [3, 1, 0].find((q) => T.c[q].state === 'camp'); if (k !== undefined) { T.packed = 1; T.c[k].pack = g.time + 45; once('pack', 'One camp is packing already. Let it go.', CAMPS[k].at); } }
    T.c.forEach((c, k) => { if (c.pack && c.state === 'camp' && g.time > c.pack) { c.pack = 0; over(k, `${CAMPS[k].short} has gone home without a word.`); } });

    // ---- the Sultan rides out to meet you
    const main = us.length ? mid(us) : K;
    if (S && !T.sultan && open(T.c[2]) && T.c[2].state === 'fight') { T.sultan = 1; S.fled = false; S.post = null; once('rides', 'The Sultan himself is riding out. He must not be hurt badly: when he is down, take the men back at once.', S, true); }
    if (S && T.sultan === 1) {
      if (!S.order) { const foe = near(g, 0, S, 26).sort((a, b) => far(a, S) - far(b, S))[0]; if (foe && T.c[2].state === 'fight') g.cmdAttack([S], foe); else walk(g, S, CAMPS[2].at, 5); }
      if (S.hp < S.maxHp * 0.5 || S.fled) { T.sultan = 2; T.hurt = g.time; if (BEARS[lvl]) S.hp = Math.max(S.hp, S.maxHp * 0.45); say(g, 'The Sultan is down! Take the men back from him, a bowshot away, or he is lost!', true); ping(g, S); }
    }
    if (T.sultan === 2) { if (!S || S.dead || S.fled) { T.dead = 1; return; } S.order = null; S.path = null; if (BEARS[lvl] && g.time < T.hurt + BEARS[lvl]) S.hp = Math.max(S.hp, S.maxHp * (0.45 - 0.08 * (g.time - T.hurt) / BEARS[lvl])); if (BEARS[lvl]) for (const u of us) if (u.order && u.order.auto && u.order.id === S.id) { u.scanT = 3; u.path = null; u.order = { t: 'wait', left: 1.6 }; } /* nobody goes for him by himself */ if (g.time > T.hurt + CARE[lvl] || near(g, 0, S, 4).length < (BEARS[lvl] ? 4 : 1)) { T.sultan = 3; S.fled = true; S.home = g.time; once('carried', 'The Sultan is wounded. His men are carrying him away.', S); for (const u of of(2)) if (!u.lord && u.id % 2) { u.home = g.time; u.fled = true; } } }
    if (T.sultan === 1 && !S) { T.dead = 1; return; }

    // ---- the rest fall back to Kovilkonda and stand there
    if (T.sultan === 3 && !T.back) { T.back = g.time; T.beaten = Math.min(4, T.beaten + 1); T.c[2].state = 'gone'; for (const u of all) if (!u.fled && !u.sultan) { u.rider = null; u.last = 1; u.post = { x: FOOT.x - 3 + (u.id % 7), y: FOOT.y - 3 + (u.id % 5) }; g.cmdMove([u], u.post.x, u.post.y, false); } T.c.forEach((c) => { if (open(c)) c.state = 'back'; }); { const men = [...ranks(g, 'guardsman', 1, FOOT.x, FOOT.y - 2, WALL[lvl], 5), ...ranks(g, 'archer', 1, FOOT.x, FOOT.y - 5, WALL[lvl], 8)]; station(men); for (const u of men) { u.last = 1; u.camp = 4; } all.push(...men); } T.first = all.filter((u) => u.last).length; once('back', 'The rest are falling back towards Kovilkonda. After them!', FOOT); T.aid = g.time + 90; cheer(g, 0.15); }
    if (T.back) {
      const rest = all.filter((u) => u.last && !u.fled); for (const u of rest) if (g.time - (u.lastHit || -99) < 3) u.last = 2; guard(g, rest.filter((u) => u.last === 2 || far(u, u.post) < 4), 12); for (const u of rest) if (u.last === 1 && far(u, u.post) > 5) walk(g, u, u.post, 4);
      if (g.time > T.aid && T.fresh !== 2 && rest.length) { T.fresh = (T.fresh || 0) + 1; T.aid = g.time + 60; const men = ranks(g, T.fresh % 2 ? 'spearman' : 'archer', 1, GATE.x, GATE.y, many(g, 6), 6); for (const u of men) { u.last = 1; u.camp = 4; u.post = { x: FOOT.x - 3 + (u.id % 7), y: FOOT.y - 3 + (u.id % 5) }; } T.first += men.length; say(g, 'The gate of Kovilkonda opens, and fresh men come out to them.', true); ping(g, GATE); }
      if (rest.length <= Math.max(3, T.first * 0.25)) { T.beaten = 5; for (const u of rest) { u.fled = true; walk(g, u, GATE, 2); } return done('home', 'victory'); }
      return;
    }

    // ---- they argue, and one day they agree
    if (live().length < 2) T.left = Math.max(T.left, 60); if (g.time < T.watch) return; if (g.time < T.watch + 2 && !T.said['quarrel' + T.beaten]) { T.said['quarrel' + T.beaten] = 1; say(g, T.beaten ? 'They quarrel again. Now!' : 'The lords are quarrelling. Nobody looks at the others now.'); } T.left = Math.max(0, T.left - 1); if (T.left < 45) once('soon', 'They are talking again. Soon the five armies will be one!', CAMPS[2].at, true);
    if (T.left <= 0) {
      if (!T.joined) { T.joined = g.time; say(g, 'The lords agree! They are riding to one place.', true); ping(g, CAMPS[2].at); }
      for (const u of all) if (!u.fled && !u.rider && u.camp !== 2) walk(g, u, CAMPS[2].at, 7); if (g.time > T.joined + 24) return done('joined', 'defeat');
    }
  },

  rings(g) {
    const T = g.task, out = []; if (T.back) return [{ ...FOOT, r: 7, name: 'Their last stand', bad: true }]; const us = soldiers(g, 0), m = us.length ? mid(us) : HOME, k = T.c.map((c, n) => n).filter((n) => open(T.c[n])).sort((a, b) => far(CAMPS[a].at, m) - far(CAMPS[b].at, m))[0];
    T.c.forEach((c, n) => { if (open(c)) out.push({ ...CAMPS[n].at, r: 9, name: 'Camp of ' + CAMPS[n].of, bad: c.state === 'fight' }); }); if (k !== undefined) for (const r of ROADS) if ((r.a === k || r.b === k) && open(T.c[r.a]) && open(T.c[r.b])) out.push({ ...r.post, r: 3, name: 'Riders pass here' }); return out;
  },
  tasks(g) {
    const T = g.task, S = mine(g, 1).find((u) => u.sultan), out = [{ text: `Lords beaten: ${T.beaten} of 5`, bar: T.beaten / 5 }];
    if (T.back) { const n = mine(g, 1).filter((u) => u.last && !u.fled).length; out.push({ text: `At Kovilkonda: ${n} men`, bad: true }); return out; }
    if (T.sultan === 2) return [{ text: 'Take the men back from him!', bad: true }, { text: `Sultan Mahmud: ${Math.round((S?.hp || 0) / (S?.maxHp || 1) * 100)}%`, bad: true }];
    out.push(T.joined ? { text: 'The lords are joining', bad: true } : g.time < T.watch ? { text: `On their guard, wait ${clock(T.watch - g.time)}`, bad: true } : { text: `The lords agree in ${clock(T.left)}`, bad: T.left < 60 }); if (T.riders) out.push({ text: `Riders with letters: ${T.riders}`, bad: true });
    T.c.forEach((c, k) => { if (!open(c)) return; const n = mine(g, 1).filter((u) => u.camp === k && !u.fled && !u.rider).length; out.push({ text: `${CAMPS[k].of}: ${n} men${c.pack ? ', packing' : c.hear ? ', thinking' : c.state === 'fight' ? ', fighting' : ''}`, bad: !!c.hear }); });
    if (T.sultan === 1 && S) out.push({ text: `Sultan Mahmud: ${Math.round((S.hp / S.maxHp) * 100)}%`, bad: S.hp < S.maxHp * 0.7 }); return out;
  },
  risks: (g) => { const K = mine(g, 0, 'krishnadevaraya')[0]; return [...(K ? [alive('Emperor Krishnadevaraya', K)] : []), { text: 'Keep Sultan Mahmud safe', bad: g.task.sultan === 1 || g.task.sultan === 2 }]; },

  truth: '<b>What happened in 1509:</b> the armies met at a place called Diwani. Nobody knows today where it was. The lords fought side by side that day, as one army; the five separate camps are ours. Sultan Mahmud was wounded, and his lords took him back. The new emperor followed them and won again near Kovilkonda. Some books say that Yusuf Adil Khan of Bijapur died there; others let him die in his bed a little later. Mahmud was a ruler without power, held by his own ministers. Emperor Krishnadevaraya later helped him back to his throne and took a title from it. It was a kindness, and it was clever too: a weak Sultan kept the strong lords busy.',
  ending(g) {
    if (g.over === 'victory') return ['The lords go home', 'The lords went home, each by his own road. The Sultan was alive, and he would need a friend.'];
    if (g.task.end === 'joined') return ['Five have become one', 'The five armies had found each other, and the border villages were open to them. Next time: strike sooner, while they still argue.'];
    if (g.task.end === 'sultan') return ['The Sultan is wounded', 'Now all his lords had the same reason to fight. Next time: when he falls from his horse, take the men back at once.'];
    if (g.task.end === 'spent') return ['Too few are left', 'Five times one man is still five men. Next time: let the soldiers rest between the camps, and keep the letters off the roads.'];
    return ['Emperor Krishnadevaraya is wounded and carried away', 'The emperor had ruled for only a few months. Next time: keep him behind the spearmen, and let the horsemen ride ahead.'];
  },
};
