// The campaign of Emperor Rajendra Chola. Stories: docs/writing/rajendra.json (they are spoken: whoever changes one must have it recorded again). Facts and sources: docs/campaigns.md,
// "Rajendra Chola"; the ground: docs/places/<chapter>.md.
// Two Roads, Vengi and Maski, about 1021. Two fields on one land with a closed strip between them: below the river at Maski, above the town of Vengi, 480 km away. On each stands a small Chola army that
// is too weak alone. Between them is one body of spare troops, which takes a good minute from one field to the other. The half brother in Vengi comes out when he has waited long enough, and King Jayasimha only
// tests the fords at first and then crosses with everybody. So: the spare troops go east at once, put the nephew on the throne, and are back at the river before the great crossing.
import land from '../lands/maski.js';
import { put, raise, clear, mend, mine, say, soldiers, hero, leave, alive, station, guard, fort, clock } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, near, calm } from './pratap_land.js';
import { lead, glades } from './chola_lead.js';

const M = land.marks, at = (name, dx = 0, dy = 0) => spot(M[name][0] + dx, M[name][1] + dy);
export const CAMP = at('Camp'), SPARE = at('Spare'), WESTROAD = at('WestRoad'), HOME = at('Home'), FORDS = [at('FordW'), at('FordE')], NORTH = [at('JayW'), at('JayE')], POSTS = [at('FordW', 4, 3), at('FordE', 1, 5)]; // POSTS: where a few men stand behind each ford
export const ARAIYAN = at('Araiyan'), EASTROAD = at('EastRoad'), VENGI = at('Vengi'), AWAY = at('Away'), GATE = at('Vengi', 0, 9), HALL = at('Vengi', 0, -3);
const WALL = { x0: 14, y0: 14, x1: 30, y1: 28 }, ROADS = { west: WESTROAD, east: EASTROAD };
const TRAVEL = { easy: 45, standard: 52, hard: 55 }, SORTIE = { easy: 330, standard: 290, hard: 275 }, MAIN = { easy: 400, standard: 380, hard: 370 }, AGAIN = 80, LATER = { easy: 58, standard: 52, hard: 25 }, MORE = { easy: 0.85, standard: 1, hard: 1.18 }, PASTS = { easy: 16, standard: 14, hard: 10 };
// TRAVEL: seconds on the road between the two fields. SORTIE: when the half brother comes out of Vengi with all his men. MAIN: when King Jayasimha crosses with his whole army, and LATER seconds after the western ford the eastern one, AGAIN seconds later his second body. PAST: so many of his men on the road south lose the day
const PROBES = [{ t: 75, k: 1, n: 8 }, { t: 150, k: 0, n: 10 }, { t: 225, k: 1, n: 8 }, { t: 228, k: 0, n: 8 }], HOST = [[18, 16, 3], [13, 11, 0]]; // HOST: the whole army and its second body: men at the western ford, at the eastern, horsemen with each // which ford, how many
const body = (g, p, n, wide = 5, best = 0) => { const a = Math.round(n * best), b = Math.ceil((n - a) * 0.4), c = Math.floor((n - a) * 0.35); return [...put(g, 'guardsman', 1, p.x + 2, p.y + 1, a, wide), ...put(g, 'spearman', 1, p.x, p.y, b, wide), ...put(g, 'swordsman', 1, p.x + 1, p.y - 2, c, wide), ...put(g, 'archer', 1, p.x - 1, p.y - 4, n - a - b - c, wide)]; }; // best: the share of picked guards
const walk = (g, u, p, slack = 2.5, fight = false) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'move' && u.order.t !== 'amove') || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3)) g.cmdMove([u], p.x, p.y, fight); };
const west = (u) => u.x + u.y > CAMP.x + CAMP.y - 44; // on the field of Maski (the closed strip lies well above the river)

export const maski = {
  places: { CAMP, SPARE, WESTROAD, HOME, FORDS, POSTS, ARAIYAN, EASTROAD, VENGI, GATE, HALL, west }, // for the practice players
  names: ['Cholas', 'Chalukyas'], flags: ['chola', 'chalukya'], weather: 'fair', nobuild: true, notrain: true, most: 80,
  land: land.with({ starts: [M.Camp, M.Jayasimha], wells: 0, keep: (x, y) => [M.Camp, M.Spare, M.WestRoad, M.Araiyan, M.EastRoad, M.FordW, M.FordE].some((p) => Math.hypot(x - p[0], y - p[1]) < 8) || Math.hypot(x - M.Vengi[0], y - M.Vengi[1]) < 17 }),
  story: '<b>Emperor Rajendra Chola</b> was king of the Cholas, and he had his father’s empire to keep. In Vengi, on the eastern coast, his sister’s son should have been king, but the young man’s half brother, Prince Vijayaditya, had taken the land. Behind the half brother stood King Jayasimha of the Western Chalukyas, who had also crossed the river in the west. So there were two enemies and two roads. The general Araiyan Rajarajan took one of them. The emperor took the other. Between them waited one reserve, and it could only go one way at a time. In truth the two wars were months and hundreds of kilometres apart; the game puts them on one day.',
  hint: 'Hold the river with few men, send the spare troops to Vengi first, and bring them back in time.',
  truth: '<b>What happened at Maski:</b> Emperor Rajendra Chola’s inscriptions say that King Jayasimha turned his back and fled. King Jayasimha’s side tells it differently. Historians think that the Cholas were proud with their words: their army went no farther, and the river Tungabhadra was still the border. In Vengi it went better for them. The nephew, Prince Rajaraja Narendra, was made king with their help. He had to fight for that throne again later. Numbers of soldiers as high as nine hundred thousand stand in some books. Nobody could have fed so many. The river in the game is the little Maski; the border was the Tungabhadra, farther south.',

  setup(g) {
    begin(g, { where: 'west', going: '', road: [], said: {}, wave: 0, sent: 0, past: 0, first: 0, left: 0, throne: 0, turned: 0, w: [] }); for (const p of g.players) p.popCap = 300;
    clear(g, (e) => [CAMP, SPARE, WESTROAD, ARAIYAN, EASTROAD, ...FORDS, ...NORTH].some((p) => far(e, p) < 7) || far(e, VENGI) < 16);
    glades(g); // no closed spots in the woods: see chola_lead.js
    // ---- Vengi: the walled hall of the kings, an open square before its gate, the houses of the town outside the wall
    fort(g, { x0: spot(WALL.x0, 0).x, y0: spot(0, WALL.y0).y, x1: spot(WALL.x1, 0).x, y1: spot(0, WALL.y1).y, gates: [['s', 6]], open: true }); for (const b of g.ents) if (b.kind === 'building' && (b.type === 'wall' || b.type.startsWith('gate_'))) { b.fled = true; b.style = 10; } // a rampart of rammed earth; // nobody breaks the wall of Vengi
    for (const q of [WESTROAD, EASTROAD]) calm(raise(g, 'roadend', 0, Math.floor(q.x) + 3, Math.floor(q.y) - 3));
    const hall = raise(g, 'vengihall', 1, Math.floor(VENGI.x) - 2, Math.floor(VENGI.y) - 6); calm(hall); g.task.hall = hall ? hall.id : 0;
    for (const [type, x, y] of [['house', 16, 16], ['house', 27, 16], ['storehouse', 16, 24], ['house', 27, 24], ['house', 8, 30], ['house', 11, 33], ['house', 7, 35], ['market', 31, 32], ['house', 35, 30], ['house', 36, 34], ['house', 33, 9], ['house', 36, 12], ['house', 9, 10]]) { const b = raise(g, type, 1, spot(x, 0).x, spot(0, y).y); calm(b); }
    for (const [x, y] of [[5, 1], [-5, 4], [2, 7]]) { calm(raise(g, 'cholacamp', 0, Math.floor(CAMP.x) + x, Math.floor(CAMP.y) + y)); calm(raise(g, 'cholacamp', 0, Math.floor(ARAIYAN.x) + x, Math.floor(ARAIYAN.y) + y + 2)); }
    know(g, land.open); mapped(g);
    const men = station([...put(g, 'spearman', 1, GATE.x, GATE.y + 3, many(g, 12), 6), ...put(g, 'guardsman', 1, GATE.x, GATE.y + 1, many(g, 14), 7), ...put(g, 'archer', 1, GATE.x, GATE.y - 5, many(g, 12), 6), ...put(g, 'guardsman', 1, VENGI.x, VENGI.y + 2, many(g, 10), 5), ...put(g, 'vijayaditya', 1, VENGI.x, VENGI.y)]);
    for (const u of men) u.town = 1; g.task.first = men.length; mine(g, 1, 'vijayaditya')[0].umbrella = true;
    // ---- the Cholas: the emperor at the river, the spare troops on the road behind him, the general before Vengi
    const K = put(g, 'rajendra', 0, CAMP.x, CAMP.y)[0]; K.umbrella = true; put(g, 'cholaguard', 0, CAMP.x - 3, CAMP.y - 3, 12, 6); put(g, 'archer', 0, CAMP.x - 3, CAMP.y - 6, 8, 8);
    for (const u of [...put(g, 'cholaguard', 0, SPARE.x - 2, SPARE.y, 10, 5), ...put(g, 'swordsman', 0, SPARE.x - 2, SPARE.y + 3, 8, 4), ...put(g, 'archer', 0, SPARE.x + 3, SPARE.y + 3, 6, 3)]) u.spare = 1;
    put(g, 'araiyan', 0, ARAIYAN.x, ARAIYAN.y - 1); put(g, 'rajarajanarendra', 0, ARAIYAN.x + 2, ARAIYAN.y + 1); put(g, 'cholaguard', 0, ARAIYAN.x - 3, ARAIYAN.y - 4, 10, 5); put(g, 'swordsman', 0, ARAIYAN.x + 3, ARAIYAN.y - 4, 8, 4); put(g, 'archer', 0, ARAIYAN.x - 2, ARAIYAN.y + 3, 6, 6);
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, K = hero(g, 'rajendra', 'Emperor Rajendra Chola'), done = (end, how) => { T.end = end; g.over = how; }, t = g.time; mend(g);
    lead(g, K); lead(g, mine(g, 0, 'rajarajanarendra')[0]); // he does not fight alone: see chola_lead.js
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, us = soldiers(g, 0), foes = mine(g, 1), N = mine(g, 0, 'rajarajanarendra')[0];
    if (!K) return done('king', 'defeat'); if (!T.throne && (!N || N.fled)) return done('nephew', 'defeat');
    if (N && !T.throne && N.hp < N.maxHp * 0.65) once('prince', 'Prince Rajaraja Narendra is in danger. Without him Vengi has no king: bring him behind the men!', N, true);
    for (const u of us) if (u.hp < u.maxHp && !u.def.hero && t - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.006); // rest heals
    if (t > 3) once('two', 'Two messengers at once, one from the east and one from the west.', CAMP); if (t > 11) once('asks', 'Araiyan Rajarajan has reached Vengi. He asks for the spare troops.', ARAIYAN); if (t > 24 && !T.going && T.where === 'west' && !T.sent) once('button', 'The spare troops wait on the road behind the emperor. One order sends them east.', SPARE);

    // ---- the spare troops on the road between the two fields
    const spare = mine(g, 0).filter((u) => u.spare);
    if (T.going) {
      const from = ROADS[T.going === 'east' ? 'west' : 'east'], to = ROADS[T.going], here = spare.filter((u) => west(u) === (T.going === 'east'));
      for (const u of here) { if (far(u, from) < 4.5) { T.road.push({ t: t + TRAVEL[lvl], type: u.type, hp: u.hp }); leave(g, u); } else walk(g, u, from, 2); }
      T.road = T.road.filter((r) => { if (t < r.t) return true; const [u] = put(g, r.type, 0, to.x + (T.going === 'east' ? 3 : -3) + (T.sent % 3) - 1, to.y + (T.going === 'east' ? -3 : 1) + (T.sent++ % 4) - 1); if (u) { u.spare = 1; u.hp = Math.min(u.maxHp, r.hp); const rally = T.going === 'east' ? ARAIYAN : SPARE; g.cmdMove([u], rally.x + (T.sent % 5) - 2, rally.y + (T.sent % 3) + 2, false); } return false; });
      if (!here.length && !T.road.length) { T.where = T.going; T.going = ''; say(g, T.where === 'east' ? 'The spare troops have reached Vengi.' : 'The spare troops are back at the river.'); ping(g, T.where === 'east' ? ARAIYAN : SPARE); if (T.where === 'east' && !T.throne) say(g, 'Lead them and Araiyan Rajarajan’s men against the defenders of Vengi yourself, before the half brother comes out.', true); }
    }
    T.spare = spare.length + T.road.length;

    // ---- Vengi
    const town = foes.filter((u) => u.town && !u.fled && u.type !== 'vijayaditya'), V = mine(g, 1, 'vijayaditya')[0];
    if (!T.left) {
      if (t > SORTIE[lvl] - 60) once('gathers', 'The half brother, Prince Vijayaditya, is gathering his men at the gate of Vengi. Soon he will come out.', GATE, true);
      if (t > SORTIE[lvl]) { if (once('sortie', 'The half brother comes out of Vengi with everybody he has!', GATE, true)) for (const u of town) u.post = null; const east = mine(g, 0).filter((u) => !west(u) && !u.fled); for (const u of town) if (!u.order || u.order.t !== 'attack') { const foe = east.filter((e) => e !== N || east.length < 3).sort((a, b) => far(a, u) - far(b, u))[0] || N; if (foe) g.cmdAttack([u], foe); } }
      else { for (const u of town) if (!u.order) { const foe = near(g, 0, u, 9).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe && far(foe, u.post) < 14) g.cmdAttack([u], foe); } guard(g, town, 13); }
      if (town.length <= Math.max(3, T.first * (!V || V.fled ? 0.5 : 0.3))) { // he gives up the town
        T.left = t; say(g, 'The half brother is leaving Vengi. The emperor’s nephew is at the gate!'); ping(g, GATE);
        for (const u of foes) if (u.town) { u.fled = true; u.goes = 1; u.order = null; }
      }
    }
    for (const u of foes) if (u.goes) { if (far(u, AWAY) < 6 || t > T.left + 50) leave(g, u); else walk(g, u, AWAY, 3); }
    if (T.left && !T.throne && N && far(N, HALL) < 4.5) {
      T.throne = t; N.fled = true; N.order = null; N.path = null; ping(g, HALL);
      if (T.where === 'east' || T.going === 'east') say(g, 'Now bring the spare troops back, and quickly!', true); else say(g, 'Prince Rajaraja Narendra sits in his father’s hall.');
    }

    // ---- Maski: King Jayasimha tests the fords, and then he comes
    const p = PROBES[T.wave]; if (p && t > p.t) { T.wave++; const men = body(g, NORTH[p.k], many(g, p.n)); for (const u of men) { u.way = p.k; u.probe = T.wave; } T.w[T.wave] = men.length; if (!once('dust', 'Dust beyond the river. King Jayasimha is testing the fords.', FORDS[p.k], true)) { say(g, `They are testing the ${p.k ? 'eastern' : 'western'} ford again.`, true); ping(g, FORDS[p.k]); } }
    if (t > MAIN[lvl] - 45) once('soon', 'All the dust is coming together beyond the river. King Jayasimha is bringing his whole army.', NORTH[1], true);
    const cross = (k, row) => { ping(g, FORDS[k]); for (const u of [...body(g, NORTH[k], many(g, HOST[row][k] * MORE[g.difficulty]), 5, 0.2), ...put(g, 'horseman', 1, NORTH[k].x, NORTH[k].y - 5, row ? 0 : many(g, HOST[0][2]), 3)]) { u.way = k; u.host = 1; T.host++; } };
    if (!T.main && t > MAIN[lvl]) { T.main = t; T.host = 0; say(g, 'King Jayasimha is crossing with everybody he has, at the western ford first! The eastern ford comes next.', true); cross(0, 0); }
    if (T.main && !T.east && t > T.main + LATER[lvl]) { T.east = t; say(g, 'And now at the eastern ford. King Jayasimha himself rides there.', true); cross(1, 0); for (const u of put(g, 'jayasimha', 1, NORTH[1].x, NORTH[1].y - 3)) { u.way = 1; u.host = 1; u.umbrella = true; T.host++; } }
    if (T.main && !T.second && t > T.main + AGAIN) { T.second = t; say(g, 'A second band is coming down to the fords.', true); cross(0, 1); cross(1, 1); }
    const river = mine(g, 1).filter((u) => u.way !== undefined);
    for (const u of river) {
      if (u.back) { if (far(u, NORTH[u.way]) < 5 || t > u.back + 40) leave(g, u); else walk(g, u, NORTH[u.way], 3); continue; }
      if (u.fled) { u.back = t; continue; }
      if (far(u, HOME) < 5) { leave(g, u); T.past++; if (once('past', 'Some of King Jayasimha’s men are past the emperor, on the road south!', HOME, true)) continue; continue; }
      const line = [NORTH[u.way], FORDS[u.way], u.way ? SPARE : CAMP, CAMP, HOME]; u.leg ??= 1; while (u.leg < line.length - 1 && far(u, line[u.leg]) < 4) { u.leg++; if (u.order && u.order.t !== 'attack') u.order = null; }
      if (!u.order) { const foe = near(g, 0, u, u.def.range + 5).sort((a, b) => far(a, u) - far(b, u))[0]; if (foe) g.cmdAttack([u], foe); else g.cmdMove([u], line[u.leg].x, line[u.leg].y, true); }
    }
    for (let n = 1; n <= T.wave; n++) { const men = river.filter((u) => u.probe === n && !u.back); if (men.length && men.length <= T.w[n] * 0.45) { for (const u of men) { u.back = t; u.fled = true; u.order = null; } say(g, 'They have seen enough and go back over the ford.'); } }
    if (T.second && t > T.second + 25 && !T.turned) {
      const host = river.filter((u) => u.host && !u.back), J = host.find((u) => u.type === 'jayasimha');
      if (host.length <= Math.max(4, T.host * (J ? 0.15 : 0.27))) { T.turned = t; say(g, 'King Jayasimha is turning round. The river is far enough.'); ping(g, FORDS[1]); for (const u of river) if (!u.back) { u.back = t; u.fled = true; u.order = null; } }
    }
    T.south = river.filter((u) => !u.back).length;

    if (T.past >= PASTS[lvl]) return done('river', 'defeat');
    if (T.turned && T.throne) return done('both', 'victory');
  },

  acts(g) { const T = g.task; if (T.going || (T.throne && T.where === 'west')) return []; const n = mine(g, 0).filter((u) => u.spare).length; if (!n) return []; return [T.where === 'west' ? { key: 'east', label: `Send the spare troops to Vengi (${n})` } : { key: 'west', label: `Call the spare troops back to the river (${n})` }]; },
  act(g, key) { const T = g.task; if (T.going || (key !== 'east' && key !== 'west') || key === T.where) return; T.going = key; say(g, key === 'east' ? 'The spare troops are marching to the eastern road.' : 'The spare troops are marching back to the western road.'); ping(g, ROADS[key === 'east' ? 'west' : 'east']); },

  rings(g) { const T = g.task, out = []; if (T.going) out.push({ ...ROADS[T.going === 'east' ? 'west' : 'east'], r: 4.5 }); if (T.left && !T.throne) out.push({ ...HALL, r: 4.5 }); for (const k of [0, 1]) if (mine(g, 1).some((u) => u.way === k && !u.back)) out.push({ ...FORDS[k], r: 4, bad: true }); return out; },
  tasks(g) {
    const T = g.task, lvl = g.difficulty, K = mine(g, 0, 'rajendra')[0], t = g.time, town = mine(g, 1).filter((u) => u.town && !u.fled).length;
    const out = [T.throne ? { text: 'Put Emperor Rajendra Chola’s nephew on the throne of Vengi: done', bar: 1 } : T.left ? { text: 'Put Emperor Rajendra Chola’s nephew on the throne of Vengi: bring him to the hall' } : { text: `Put Emperor Rajendra Chola’s nephew on the throne of Vengi: ${town} defenders${t < SORTIE[lvl] ? `, they come out in ${clock(SORTIE[lvl] - t)}` : ''}`, bad: t > SORTIE[lvl] - 60 }];
    out.push(T.turned ? { text: 'Drive King Jayasimha back over the river: done', bar: 1 } : T.main ? { text: `Drive King Jayasimha back over the river: ${T.south} of his men`, bad: true } : { text: `Drive King Jayasimha back over the river: he crosses in ${clock(Math.max(0, MAIN[lvl] - t))}`, bad: MAIN[lvl] - t < 60 });
    out.push({ text: T.going ? `Spare troops: on the way ${T.going}${T.road.length ? `, ${T.road.length} on the road` : ''}` : `Spare troops: ${T.spare || 0}, ${T.where === 'west' ? 'at the river' : 'at Vengi'}` });
    if (T.past) out.push({ text: `Enemies on the road south: ${T.past} of ${PASTS[g.difficulty]}`, bad: true, bar: T.past / PASTS[g.difficulty] });
    out.push({ text: `Protect Emperor Rajendra Chola${K ? ` (${Math.round((K.hp / K.maxHp) * 100)}%)` : ''}`, bar: K ? K.hp / K.maxHp : 0 }); return out;
  },
  risks: (g) => { const K = mine(g, 0, 'rajendra')[0], N = mine(g, 0, 'rajarajanarendra')[0]; return [...(K ? [alive('Emperor Rajendra Chola', K)] : []), ...(N && !g.task.throne ? [alive('Prince Rajaraja Narendra', N)] : [])]; },

  ending(g) {
    if (g.over === 'victory') return ['Both roads are held', 'The emperor’s nephew was king in Vengi, and King Jayasimha was back beyond the river. Now both roads were quiet.'];
    if (g.task.end === 'king') return ['Emperor Rajendra Chola is wounded', 'Emperor Rajendra Chola was wounded at the ford, and his guards carried him from the field. Now both roads were open to his enemies. Keep him behind your spearmen when King Jayasimha’s whole army crosses.'];
    if (g.task.end === 'nephew') return ['Prince Rajaraja Narendra is wounded', 'Prince Rajaraja Narendra was wounded before Vengi and carried away, and there was nobody left to put on its throne. Keep him behind the men until the half brother has left the town.'];
    return ['The river is lost', 'King Jayasimha’s men were on the road south, and nobody stood behind the emperor. The spare troops must be back before the whole army crosses.'];
  },
};
export { ganges } from './rajendra_ganges.js';
export { srivijaya } from './rajendra_sea.js';
