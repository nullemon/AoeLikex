// Emperor Rajaraja Chola, second battle: The Guest Who Was a King, Vengi, about 1000. Story: docs/writing/rajaraja.json. Facts: docs/campaigns.md, "Rajaraja Chola"; the ground: docs/places/vengi.md.
// Four villages lie between the river Krishna and the hall of Vengi. A village where Saktivarman has stood among the people is his: its men join you. A village that has not seen him sends its men to
// Jata Choda Bhima. So the way to the hall leads through the villages, not past them. Whoever takes a village's grain feeds his soldiers and loses the village. And when Bhima comes, the guest wants to fight.
import land from '../lands/vengi.js';
import { O, put, raise, clear, mend, mine, say, soldiers, hero, hunt, leave, station, guard, clock, lives } from './kit.js';
import { tough } from './shivaji_land.js';
import { many, far, begin, know, mapped, ping, spot, near, calm, cheer } from './pratap_land.js';
import { lead, glades } from './chola_lead.js';

const M = land.marks, P = (n) => spot(...M[n]);
export const VILLAGES = [{ name: 'Gannavaram', men: 0 }, { name: 'Agiripalli', men: 8 }, { name: 'Gudivada', men: 0 }, { name: 'Helapuri', men: 13 }].map((v) => ({ ...v, at: P(v.name) }));
export const START = P('Bezawada'), HALL = P('Vengi'), CAMP = P('Bhima'), WANT = 3;
const HOUSES = [[-6, -3], [-3, -7], [3, -6], [6, -1], [-7, 3], [4, 5], [-2, 6]], STORE = [0, -4], RING = 8.5, SEEN = { easy: 24, standard: 30, hard: 32 }, RIDERS = 7, GAP = 32, JOIN = { spearman: 5, archer: 2 }, LEVY = { spearman: 5, archer: 3 };
const MARCH = { easy: 300, standard: 270, hard: 250 }, LATE = { easy: 450, standard: 400, hard: 370 }, RASH = { easy: 5, standard: 7, hard: 8 }, CALM = 22, NEAR = 9.5, FOOD = 0.3; // SEEN: how long he must stand among the people. RIDERS: horsemen Bhima sends to catch him there. GAP: seconds between the three bodies of his army. MARCH: when Bhima marches by himself. LATE: when the villages that have not seen the guest stop waiting for him; how long the guest rides at the enemy, and how long he then listens; how near an enemy must be for that; what a village's grain gives back
const RETURN = [{ bhima: 1, swordsman: 8, spearman: 6, archer: 4 }, { horseman: 7, archer: 4 }, { swordsman: 7, spearman: 5, archer: 5 }], AGAIN = 30, FROM = [[-19, 6], [15, 15], [-12, 20]]; // those with whom he comes back when the guest sits in the hall: three bodies from three sides, AGAIN seconds apart
const COVER = 6; // so many soldiers within a few steps shield the guest
const ARMY = { elephant: 5, swordsman: 20, spearman: 16, archer: 14, horseman: 10 }, HOUSEHOLD = { guardsman: 9, archer: 5 }; // HOUSEHOLD: those who stay in the hall whatever happens to Bhima
const walk = (g, us, p, fight = true) => { const w = us.filter((u) => !u.order || (u.order.t !== 'attack' && Math.hypot((u.order.x ?? 1e9) - p.x, (u.order.y ?? 1e9) - p.y) > 4)); if (w.length) g.cmdMove(w, p.x, p.y, fight); };
const band = (g, men, at, owner = 1) => Object.entries(men).flatMap(([type, n], k) => put(g, type, owner, at.x + (k % 2 ? 2.5 : -2.5), at.y + 1 + k, owner ? many(g, n) : n, type === 'elephant' ? 2 : 5));

export const saktivarman = {
  places: { VILLAGES, START, HALL, CAMP, WANT },
  names: ['Cholas', 'Jata Choda Bhima'], flags: ['chola', 'chalukya'], weather: 'fair', nobuild: true, notrain: true, folk: true, most: 80,
  land: land.with({ starts: [M.Bezawada, M.Vengi], wells: 0, keep: (x, y) => [...VILLAGES.map((v) => v.at), HALL, CAMP, START].some((p) => Math.hypot(x + O - p.x, y + O - p.y) < 10), sights: VILLAGES.flatMap((v) => [['well', v.at.x - O + 2, v.at.y - O + 2], ['haystack', v.at.x - O - 8, v.at.y - O - 1], ['cart', v.at.x - O + 7, v.at.y - O + 3]]) }),
  story: 'For years a guest had been living at the Chola court. He was Prince Saktivarman, and he should have been king of Vengi. Jata Choda Bhima killed his father, says the family, and took the land. Emperor Rajaraja Chola liked his guest. He liked the thought of a friend on the rich rivers of the north even better. Bhima was a hard fighter, and the people there had got used to him. Now Prince Saktivarman was to go home. He had to arrive safely, and the people had to see a king, not a man whom an army had brought along.',
  hint: 'Let Saktivarman be seen in every village, but keep him behind your soldiers when Bhima attacks.',
  truth: '<b>What happened in Vengi:</b> Emperor Rajaraja Chola beat Jata Choda Bhima and made Prince Saktivarman king. It did not last long. In 1001 Bhima came back and even took Kanchi, a great Chola city. Then he was beaten again and, as Chola plates say, killed. Vengi now had its own king once more, but he looked to the Cholas. Emperor Rajaraja Chola gave his daughter Kundavai to the new king’s younger brother. A grandson of that marriage later sat on the Chola throne itself. The emperor had been kind to a guest, and that helped his house for a hundred years and more.',

  setup(g) {
    begin(g, { v: VILLAGES.map((v) => ({ state: v.men ? 'held' : 'open', t: 0 })), won: 0, angry: 0, bhima: 'camp', said: {}, rash: 0, calm: 0, first: 0 }); for (const p of g.players) p.popCap = 200;
    clear(g, (e) => VILLAGES.some((v) => far(e, v.at) < 9) || far(e, HALL) < 11 || far(e, CAMP) < 10 || far(e, START) < 9);
    glades(g); // no closed spots in the woods: see chola_lead.js
    VILLAGES.forEach((v, k) => { const c = { x: Math.floor(v.at.x), y: Math.floor(v.at.y) }; for (const [x, y] of HOUSES) { const b = raise(g, 'house', 1, c.x + x, c.y + y); if (b) { calm(b); b.village = k; } } const s = raise(g, 'storehouse', 1, c.x + STORE[0] - 1, c.y + STORE[1] - 5); if (s) { calm(s); s.village = k; }
      if (v.men) for (const u of station([...put(g, 'swordsman', 1, v.at.x, v.at.y - 1, many(g, Math.ceil(v.men * 0.6)), 4), ...put(g, 'archer', 1, v.at.x, v.at.y + 2, many(g, Math.floor(v.men * 0.4)), 4)])) u.holds = k; });
    { const c = { x: Math.floor(HALL.x), y: Math.floor(HALL.y) }; calm(raise(g, 'vengihall', 1, c.x - 2, c.y - 6)); for (const [x, y] of [[-8, -2], [-7, 3], [6, -3], [7, 2], [-3, 6], [3, 7]]) { const b = raise(g, 'house', 1, c.x + x, c.y + y); if (b) Object.assign(calm(b), { style: 2 }); } }
    for (const [x, y] of [[-6, -4], [-2, -7], [4, -6], [7, -1], [-7, 2]]) calm(raise(g, 'camp', 1, Math.floor(CAMP.x) + x, Math.floor(CAMP.y) + y));
    for (const u of station([...put(g, 'bhima', 1, CAMP.x, CAMP.y - 2), ...band(g, ARMY, CAMP)])) { u.host = 1; u.body = u.type === 'horseman' ? 1 : u.type === 'swordsman' || u.type === 'archer' ? 2 : 3; } mine(g, 1, 'elephant').slice(0, 2).forEach((u) => { u.body = 1; }); g.task.first = mine(g, 1).filter((u) => u.host).length;
    for (const u of station(band(g, HOUSEHOLD, { x: HALL.x, y: HALL.y }))) u.hall = 1;
    know(g, land.open); mapped(g);
    const S = put(g, 'saktivarman', 0, START.x, START.y - 3)[0]; S.umbrella = true;
    put(g, 'cholaguard', 0, START.x - 4, START.y - 9, 22, 8); put(g, 'swordsman', 0, START.x + 5, START.y - 9, 14, 7); put(g, 'archer', 0, START.x, START.y - 5, 14, 7); put(g, 'elephant', 0, START.x + 6, START.y - 3, 3, 3);
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, S = hero(g, 'saktivarman', 'Prince Saktivarman'), done = (end, how) => { T.end = end; g.over = how; }, dt = g.time - (T.at ?? g.time); T.at = g.time; mend(g); tough(g, 1.35);
    lead(g, S); // he does not fight alone: see chola_lead.js
    if (S) { const by = soldiers(g, 0).filter((u) => u !== S && far(u, S) < 3.5).length; T.cover = by >= COVER; if (T.cover && T.shp !== undefined && S.hp < T.shp) S.hp += (T.shp - S.hp) * 0.5; T.shp = S.hp; } // with enough of his men close round him, half of what is aimed at him is caught by their shields
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, us = soldiers(g, 0), foes = soldiers(g, 1), host = foes.filter((u) => u.host);
    if (!S) return done('guest', 'defeat'); if (us.length < 7) return done('few', 'defeat'); if (T.angry >= VILLAGES.length - WANT + 1) return done('grain', 'defeat');
    if (g.time > 3) once('river', 'The river Krishna. Prince Saktivarman has not seen it for many years.', START); if (g.time > 8 && once('way', 'Four villages lie on the way to the hall. Show Saktivarman to the people before Bhima calls their men.', VILLAGES[0].at)) for (const v of VILLAGES) ping(g, v.at);
    if (T.bhima === 'camp' && near(g, 0, CAMP, 27).length) once('camp', 'Ahead lies the camp of Jata Choda Bhima with his whole army. Turn back: win the villages first.', CAMP, true);
    for (const u of us) if (u.hp < u.maxHp && !u.path && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.004); // rest heals a little

    // ---- the villages
    VILLAGES.forEach((v, k) => {
      const V = T.v[k], guards = foes.filter((u) => u.holds === k);
      if (V.state === 'held') { guard(g, guards, 10); if (guards.length <= 2) { for (const u of guards) leave(g, u); V.state = 'open'; say(g, `Bhima’s men have left ${v.name}.`); ping(g, v.at); } else if (near(g, 0, v.at, 12).length) once('held' + k, `Bhima’s men hold ${v.name}. Drive them out before Saktivarman rides in.`, v.at, true); }
      if (V.state === 'won' || V.state === 'angry' || V.state === 'shut') return;
      if (near(g, 0, v.at, 9).length && !T.said.grain) { T.said.grain = 1; T.told = g.time + 9; } if (T.told && g.time > T.told) { T.told = 0; say(g, 'Do not take the grain of the village. Saktivarman wants to rule here tomorrow.'); }
      const quiet = V.state === 'open' && !foes.some((u) => far(u, v.at) < 7); V.t = quiet && far(S, v.at) < RING ? V.t + dt : Math.max(0, V.t - dt);
      if (V.t > 3 && !V.raid && T.bhima !== 'beaten') { V.raid = 1; for (const u of put(g, 'horseman', 1, CAMP.x - 6, CAMP.y + 8, many(g, RIDERS), 4)) u.raid = k; say(g, 'Bhima has heard where Saktivarman is. Riders are coming for him: spears in front!', true); ping(g, CAMP); }
      if (V.t >= SEEN[lvl]) {
        V.state = 'won'; T.won++; for (const b of g.ents) if (b.kind === 'building' && b.village === k) { b.owner = 0; b.seen = true; } band(g, JOIN, { x: v.at.x + 2, y: v.at.y + 3 }, 0); cheer(g, 0.08); ping(g, v.at);
        say(g, T.won === 1 ? 'The first village. An old woman says that she knew his father.' : `${v.name} has seen its king. Its men march with you.`);
      }
    });

    { const riders = foes.filter((u) => u.raid !== undefined); hunt(g, riders, S, 99); walk(g, riders.filter((u) => !u.order), S); }

    if (g.time > LATE[lvl] && !T.late) { // those who have waited long enough make their peace with Bhima
      T.late = 1; let n = 0; T.v.forEach((V, k) => { if ((V.state === 'open' || V.state === 'held') && V.t < 1) { V.state = 'shut'; n++; } }); if (n) { say(g, n === 1 ? 'One village has waited long enough. It will keep the lord it has.' : `${n} villages have waited long enough. They will keep the lord they have.`, true); }
    }
    if (T.late && T.won + T.v.filter((V) => V.state === 'open' || V.state === 'held').length < WANT) return done('late', 'defeat');
    if (g.time > LATE[lvl] - 90 && T.won < WANT) once('soon', 'The villages will not wait for ever. Let them see him soon!', null, true);

    // ---- Jata Choda Bhima
    if (T.bhima === 'camp') {
      guard(g, host, 11); const B = host.find((u) => u.type === 'bhima');
      if (T.won >= 2 || g.time > MARCH[lvl] || near(g, 0, CAMP, 15).length > 3 || host.some((u) => g.time - (u.lastHit || -99) < 2)) {
        T.bhima = 'march'; let n = 0; VILLAGES.forEach((v, k) => { if (T.v[k].state === 'open' || T.v[k].state === 'held') { n++; for (const u of band(g, LEVY, { x: CAMP.x + (k - 1.5) * 4, y: CAMP.y + 7 })) { u.host = 1; u.body = 1; } } }); T.marched = g.time; station(soldiers(g, 1).filter((u) => u.host));
        T.first = soldiers(g, 1).filter((u) => u.host).length; say(g, 'The elephants of Jata Choda Bhima! Bring Saktivarman behind your soldiers.', true); ping(g, B || CAMP); if (n) say(g, n === 1 ? 'One village never saw Saktivarman. Its men march with Bhima.' : `${n} villages never saw Saktivarman. Their men march with Bhima.`, true);
      }
    }
    if (T.bhima === 'march') {
      const all = soldiers(g, 1).filter((u) => u.host), out = 1 + Math.floor((g.time - T.marched) / GAP) + (all.some((u) => g.time - (u.lastHit || -99) < 2 && u.body > 1 + Math.floor((g.time - T.marched) / GAP)) ? 9 : 0), army = all.filter((u) => (u.body || 1) <= Math.max(out, T.out || 0)); T.out = Math.max(out, T.out || 0);
      if (T.out >= 2) once('body2', 'Bhima’s swordsmen and archers are coming behind the riders.', CAMP, true); if (T.out >= 3) once('body3', 'Bhima himself is coming, on his elephant.', CAMP, true);
      hunt(g, army, S, 15); walk(g, army.filter((u) => !u.order && far(u, S) > 14), S); guard(g, all.filter((u) => (u.body || 1) > T.out), 8);
      const B = mine(g, 1, 'bhima')[0];
      if (T.out >= 3 && (((!B || B.fled) && all.length <= T.first * 0.5) || all.length <= T.first * 0.22)) { // he gives up the field
        T.bhima = 'beaten'; for (const u of mine(g, 1)) if (u.host || u.raid !== undefined) { u.fled = true; u.home = g.time; u.order = null; }
        say(g, 'Bhima’s line is open. The road to the hall is free.'); ping(g, HALL); cheer(g, 0.1);
      } else if (!T.rash && !T.hall && g.time > T.calm && foes.some((u) => far(u, S) < NEAR)) { T.rash = g.time + RASH[lvl]; once('rash', 'Saktivarman will not stay behind. Keep your soldiers close to him!', S, true); }
    }
    if (T.rash && !T.hall) { // he rides at them, whatever he is told
      const foe = foes.filter((u) => far(u, S) < 14).sort((a, b) => far(a, S) - far(b, S))[0];
      if (g.time > T.rash || !foe) { T.rash = 0; T.calm = g.time + CALM; S.order = null; } else if (!S.order || S.order.t !== 'attack') g.cmdAttack([S], foe);
    }
    for (const u of mine(g, 1)) if (u.home) { const out = spot(M.Vengi[0] - 14, M.Vengi[1] - 14); if (!u.order) g.cmdMove([u], out.x, out.y, false); if (far(u, out) < 5 || g.time > u.home + 40) leave(g, u); }

    // ---- the hall
    { const house = foes.filter((u) => u.hall); guard(g, house, 9); if (house.length && house.length <= 3) { for (const u of house) leave(g, u); say(g, 'The last of the household have laid down their spears. The hall is empty.'); ping(g, HALL); } else if (house.length && near(g, 0, HALL, 26).length) once('house', 'Bhima’s household still holds the hall. Clear it before the guest goes in.', HALL, true); }
    if (T.bhima === 'beaten' && far(S, HALL) < 6 && !foes.some((u) => far(u, HALL) < 9)) {
      if (T.won >= WANT && !T.hall) { // he sits in the hall, and Bhima comes once more with all he can still gather
        T.hall = g.time; T.rash = 0; const all = T.won >= VILLAGES.length; say(g, 'Prince Saktivarman sits in his father’s hall. But Bhima has gathered his men once more, and they are coming for the hall!', true);
        if (all) say(g, 'All four villages stand by their king. Fewer men follow Bhima now.'); const k = all ? 0.7 : 1;
        for (const [n, p] of FROM.map(([x, y], n) => [n, { x: HALL.x + x, y: HALL.y + y }])) for (const [type, m] of Object.entries(RETURN[n])) for (const u of put(g, type, 1, p.x, p.y, type === 'bhima' ? 1 : many(g, m * k * (g.difficulty === 'hard' ? 1.3 : 1)), 5)) { u.again = n + 1; } ping(g, { x: HALL.x - 19, y: HALL.y + 6 });
        T.again = soldiers(g, 1).filter((u) => u.again).length;
      }
      if (T.won < WANT) once('few', `The hall stands open, but three villages must know Saktivarman first. So far: ${T.won}.`, HALL, true);
    }
    if (T.hall) {
      const back = foes.filter((u) => u.again), out = back.filter((u) => g.time > T.hall + AGAIN * (u.again - 1) || g.time - (u.lastHit || -99) < 2); if (g.time > T.hall + AGAIN) once('second', 'Bhima’s riders are coming up the southern road.', { x: HALL.x + 15, y: HALL.y + 15 }, true); if (g.time > T.hall + 2 * AGAIN) once('third', 'The last of Bhima’s men are coming through the fields in the west.', { x: HALL.x - 12, y: HALL.y + 20 }, true);
      hunt(g, out, S, 60); guard(g, back.filter((u) => !out.includes(u)), 5); if (far(S, HALL) > 5 && (!S.order || S.order.t !== 'move')) g.cmdMove([S], HALL.x, HALL.y, false);
      if (g.time > T.hall + 2 * AGAIN + 2 && back.length <= T.again * 0.2) { for (const u of back) { u.fled = true; u.home = g.time; u.order = null; } return done('hall', 'victory'); }
    }
  },

  acts(g) { const T = g.task, k = VILLAGES.findIndex((v, n) => T.v[n].state !== 'angry' && T.v[n].state !== 'shut' && near(g, 0, v.at, 8).length >= 6 && !soldiers(g, 1).some((u) => far(u, v.at) < 10)); return k >= 0 ? [{ key: 'grain' + k, label: `Take the grain of ${VILLAGES[k].name} (the village will turn from him)` }] : []; },
  act(g, key) {
    const T = g.task, k = +key.slice(5), v = VILLAGES[k], V = T.v[k]; if (!key.startsWith('grain') || !v || V.state === 'angry') return;
    if (V.state === 'won') { T.won--; for (const b of g.ents) if (b.kind === 'building' && b.village === k) b.owner = 1; } V.state = 'angry'; T.angry++; cheer(g, FOOD);
    say(g, `Your soldiers have eaten. ${v.name} shuts its doors, and its men go to Bhima.`, true); ping(g, v.at);
    if (T.bhima !== 'beaten') for (const u of band(g, LEVY, { x: v.at.x, y: v.at.y - 9 })) { u.host = 1; if (T.bhima === 'camp') { u.post = { x: CAMP.x + (u.id % 5) - 2, y: CAMP.y + 6 + (u.id % 3) }; g.cmdMove([u], u.post.x, u.post.y, false); } }
  },
  rings(g) { const T = g.task, out = []; VILLAGES.forEach((v, k) => { const V = T.v[k]; if (V.state === 'open' || V.state === 'held') out.push({ ...v.at, r: RING, bad: V.state === 'held' }); }); if (T.bhima === 'beaten') out.push({ ...HALL, r: 6 }); return out; },
  tasks(g) {
    const T = g.task, S = mine(g, 0, 'saktivarman')[0], lvl = g.difficulty, host = soldiers(g, 1).filter((u) => u.host).length;
    const out = [{ text: `Bring Prince Saktivarman safely to the hall of Vengi${S ? ` (${Math.round((S.hp / S.maxHp) * 100)}%)` : ''}`, bar: S ? S.hp / S.maxHp : 0, bad: !!T.rash }, { text: `Win three villages for him: ${T.won}`, bar: Math.min(1, T.won / WANT), bad: T.angry > 0 }];
    VILLAGES.forEach((v, k) => { const V = T.v[k]; if ((V.state === 'open' || V.state === 'held') && S && far(S, v.at) < 12) out.push(V.state === 'held' ? { text: `${v.name}: Bhima’s men still hold it`, bad: true } : far(S, v.at) < RING ? { text: `${v.name} is coming out to see him`, bar: Math.min(1, V.t / SEEN[g.difficulty] ) } : { text: `${v.name}: bring him in among the houses`, bad: true }); });
    if (T.hall) out.push({ text: `Hold the hall against Bhima: ${soldiers(g, 1).filter((u) => u.again).length} men`, bad: true });
    out.push(T.bhima === 'beaten' ? 'Beat the army of Jata Choda Bhima: done' : { text: `Beat the army of Jata Choda Bhima: ${host} men`, bad: T.bhima === 'march' });
    if (!T.late && T.won < WANT) out.push({ text: `The villages wait for him: ${clock(Math.max(0, LATE[lvl] - g.time))}`, bad: LATE[lvl] - g.time < 90 }); if (T.rash) out.push({ text: 'Saktivarman rides at the enemy!', bad: true }); return out;
  },
  risks: (g) => { const S = mine(g, 0, 'saktivarman')[0]; return S ? [{ text: `Saktivarman ${Math.round((S.hp / S.maxHp) * 100)}%${g.task.cover ? ', shielded by his men' : ', few men near him'}`, bad: S.hp < S.maxHp * 0.4 || !g.task.cover }] : []; },

  ending(g) {
    if (g.over === 'victory') return ['A king in his father’s hall', 'Saktivarman sat in his father’s hall. He thanked Emperor Rajaraja Chola, and both of them knew what the thanks would cost.'];
    if (g.task.end === 'grain') return ['The villages shut their doors', 'Too many villages had lost their grain to the Cholas. Nobody there will call the guest a king now. A hungry army is better than a hated one.'];
    if (g.task.end === 'late') return ['The villages have chosen', 'The villages waited, and nobody came whom they could call a king. Now they keep the lord they have. Show Saktivarman to the people first, and fight afterwards.'];
    if (g.task.end === 'few') return ['Too few are left', 'Too few of the Cholas were left to bring anybody home. Win the villages first: every one of them takes men from Bhima and gives them to you.'];
    return ['Prince Saktivarman is lost', 'Without Saktivarman the Cholas were only an enemy army in Vengi. Protect him first.'];
  },
};
