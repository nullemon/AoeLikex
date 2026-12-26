// Emperor Rajendra Chola, third battle: The War Gate, Palembang on Sumatra, 1025. Story: docs/writing/rajendra.json. Facts: docs/campaigns.md, "Rajendra Chola"; the ground: docs/places/palembang.md.
// No ship sails in this battle: the Chola ships lie with their bows on the river bank below the town, empty, and everything happens on land. It is night. The palace is at the other end of the town.
// Whoever goes along the bank wakes the harbour, and then the palace is armed before he arrives. Whoever goes round through the fields comes to a palace where half the guard is asleep.
// The king is taken (never killed), his war gate is taken down piece by piece and laid on rollers, and it moves to the ships only while soldiers walk beside it. From the first alarm the northern
// fleet is on its way, and the men of the town come with torches for the ships: so a guard stays on the bank. No soldier goes on the ground of the monasteries.
import land from '../lands/palembang.js';
import { put, raise, clear, mend, mine, say, soldiers, hero, hunt, station, guard, clock, over, alive } from './kit.js';
import { tough } from './shivaji_land.js';
import { many, far, begin, know, mapped, ping, spot, near, calm, go } from './pratap_land.js';
import { lead, glades } from './chola_lead.js';

const M = land.marks, P = (n) => spot(...M[n]);
export const LANDING = spot(93, 43), START = spot(93, 39), HARBOUR = P('Harbour'), PALACE = P('Palace'), GATE = spot(33, 85), HOLY = P('Seguntang'), QUAY = spot(68, 54), HOLYR = 6.5;
export const SHIPS = [[84, 45], [88, 44], [92, 44], [97, 44], [101, 43]].map(([x, y]) => spot(x, y)), POSTS = [spot(76, 50), spot(47, 47)], DARK = [spot(60, 24), spot(30, 36), spot(27, 68)], NEED = 3; // POSTS: watch fires on the bank road and on the way round
const HOUSES = [[-7, -4], [-3, -8], [3, -7], [7, -3], [-8, 2], [-5, 6], [5, -11], [-10, -8]], FAR = 7, WAKES = 10, ESCORT = 4;
const LIGHT = { easy: 7, standard: 5, hard: 4 }, NIGHT = { easy: 250, standard: 220, hard: 205 }, FLEET = { easy: 360, standard: 330, hard: 300 }, LEAVE = { easy: 125, standard: 105, hard: 105 }, TAKE = { easy: 125, standard: 140, hard: 140 }, EVERY = { easy: 85, standard: 72, hard: 60 }, ARMS = 14, WAKE = 30;
// FAR: how far the men at a watch fire see. WAKES: how near the harbour soldiers can pass before it wakes. LIGHT: how long a watch needs to light its fire. NIGHT: when the town gets up by itself. FLEET: from the first alarm until the sails are seen.
// LEAVE: from then until the river is closed. TAKE: seconds of ten men's work until the gate lies on its rollers. EVERY: seconds between the bands that come for the ships. ARMS: seconds the palace needs to arm. WAKE: until the sleepers are out
const GUARD = { guardsman: 12, srivijayasoldier: 10, archer: 8 }, SLEEPERS = { swordsman: 8, srivijayasoldier: 5, archer: 5 }, ARMED = { elephant: 3, guardsman: 9, archer: 8 }, MILITIA = { srivijayasoldier: 7, archer: 4 }, TORCHES = { srivijayasoldier: 5, swordsman: 3, archer: 3 }, BACKERS = { swordsman: 4, srivijayasoldier: 3, archer: 2 }, MARINES = { swordsman: 9, srivijayasoldier: 5, archer: 6 }, AMBUSH = { srivijayasoldier: 6, swordsman: 4, archer: 4 };
const LAMPS = 'Lamps are lit in the monastery: your men have been seen at its edge. The town is awake, and a boat is rowing north for the fleet!';
const SEEN = 3; // so many soldiers turned back at the edge of the monastery ground before the fight has begun warn the town, and the palace arms
const band = (g, men, at, mark, more = 0) => Object.entries(men).flatMap(([type, n], k) => put(g, type, 1, at.x + (k % 2 ? 2 : -2), at.y + k, many(g, (n + (type === 'elephant' ? 0 : more)) * (g.difficulty === 'hard' ? 0.905 : g.difficulty === 'standard' ? 0.85 : 1)), type === 'elephant' ? 2 : 5)).map((u) => Object.assign(u, mark));

export const srivijaya = {
  places: { LANDING, START, HARBOUR, PALACE, GATE, HOLY, HOLYR, SHIPS, POSTS, NEED, QUAY },
  names: ['Cholas', 'Srivijaya'], flags: ['chola', 'srivijaya'], weather: 'fair', nobuild: true, notrain: true, folk: true, most: 80,
  land: land.with({ starts: [[93, 39], M.Palace], wells: 0, keep: (x, y) => [LANDING, HARBOUR, PALACE, HOLY, ...POSTS].some((p) => Math.hypot(x - (p.x - spot(0, 0).x), y - (p.y - spot(0, 0).y)) < 11) }),
  story: 'For a long time the Cholas and the kings of Srivijaya had been friends. A king of Srivijaya had even paid for a monastery on the Chola coast. Now the ships of Emperor Rajendra Chola sailed against his heir, King Sangrama. As far as we know, nobody had attacked the Cholas. They were the ones who attacked. The king’s fleet guarded the strait in the north, where every ship from India came in. The Cholas did not come that way. They sailed down the far side of Sumatra with the wind, to be in his harbour before his ships heard of it.',
  hint: 'Leave twenty men at the ships. Go round through the dark fields, take the gate of the palace, and leave before the fleet returns.',
  truth: '<b>What happened in 1025:</b> an inscription in the great temple at Thanjavur names more than ten places overseas and says that King Sangrama was captured, and his jewelled war gate with him. It does not say in which city. Why Emperor Rajendra Chola did it nobody knows for certain. Trade with China may have been the reason, or pride. The cities were plundered. In the game nobody may touch the monasteries; whether they were harmed in the real war, no text of that time that we know tells us. The Cholas held nothing there for long. Srivijaya never became as strong again, and Tamil merchants went on trading in its harbours. No source that we know says that Emperor Rajendra Chola sailed with his ships.',

  setup(g) {
    begin(g, { alarm: 0, early: 0, why: '', post: POSTS.map(() => ({ seen: 0, lit: 0, id: 0 })), king: 'free', gate: 'stands', work: 0, raids: 0, holy: 0, said: {}, ships: SHIPS.length }); for (const p of g.players) p.popCap = 220;
    clear(g, (e) => SHIPS.some((q) => far(e, q) < 4) || far(e, START) < 9 || far(e, HARBOUR) < 13 || far(e, PALACE) < 13 || far(e, HOLY) < 9 || POSTS.some((q) => far(e, q) < 4));
    glades(g); // no closed spots in the woods: see chola_lead.js
    for (const q of SHIPS) { const b = raise(g, 'cholaship', 0, Math.floor(q.x), Math.floor(q.y)); if (b) b.ship = 1; }
    POSTS.forEach((q, k) => { const b = raise(g, 'beacon', 1, Math.floor(q.x), Math.floor(q.y)); if (b) { b.fled = true; g.task.post[k].id = b.id; } for (const u of station(put(g, 'srivijayasoldier', 1, q.x + 1.5, q.y + 1.5, 3, 3))) u.post_ = k; });
    { const c = { x: Math.floor(HARBOUR.x), y: Math.floor(HARBOUR.y) }; for (const [x, y] of HOUSES) { const b = raise(g, 'stilthouse', 1, c.x + x, c.y + y); if (b) Object.assign(calm(b), { style: 2 }); } calm(raise(g, 'market', 1, c.x - 1, c.y - 3)); calm(raise(g, 'storehouse', 1, c.x + 2, c.y - 13)); }
    { const c = { x: Math.floor(PALACE.x), y: Math.floor(PALACE.y) }; calm(raise(g, 'town', 1, c.x - 2, c.y)); for (const [x, y] of [[8, -2], [9, 4], [-3, 8], [4, 9], [10, -8]]) { const b = raise(g, 'stilthouse', 1, c.x + x, c.y + y); if (b) Object.assign(calm(b), { style: 3 }); }
      const t = raise(g, 'wargate', 1, Math.floor(GATE.x) - 2, Math.floor(GATE.y)); if (t) { t.fled = true; g.task.gateId = t.id; } }
    { const b = raise(g, 'vihara', 1, Math.floor(HOLY.x) - 3, Math.floor(HOLY.y) - 3); if (b) calm(b); }
    const K = put(g, 'sangrama', 1, GATE.x, GATE.y - 3)[0]; K.umbrella = true; K.maxHp = K.hp = 900; station([K]);
    station(band(g, GUARD, { x: GATE.x, y: GATE.y - 5 }, { pal: 1 }));
    know(g, land.open); mapped(g);
    put(g, 'cholaguard', 0, START.x - 5, START.y - 2, 22, 8); put(g, 'swordsman', 0, START.x + 4, START.y - 2, 14, 7); put(g, 'archer', 0, START.x, START.y + 1, 16, 8); put(g, 'spearman', 0, START.x - 1, START.y - 6, 8, 6); put(g, 'fleetcommander', 0, START.x, START.y + 3);
  },

  wake(g, why) { // the town knows that the Cholas are here: the fleet is sent for
    const T = g.task; if (T.alarm) return; T.alarm = g.time; T.why = why; T.early = why === 'palace' ? 0 : 1; for (const W of T.post) { const b = g.byId.get(W.id); if (b) b.lit = true; }
    if (why === 'post') say(g, 'A watch fire is burning. The town is awake, and a boat is rowing north for the fleet!', true); else if (why === 'harbour') say(g, 'The harbour has heard your men. The town is awake, and a boat is rowing north for the fleet!', true);
    else if (why === 'holy') say(g, LAMPS, true); else if (why === 'day') say(g, 'The sun is up, and the town has seen the strange ships. A boat is rowing north for the fleet!', true); else say(g, 'The palace guard is shouting. Now the town knows, and a boat is rowing north for the fleet.', true);
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, done = (end, how) => { T.end = end; g.over = how; }, dt = g.time - (T.at ?? g.time); T.at = g.time; mend(g);
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, us = soldiers(g, 0), foes = soldiers(g, 1), K = mine(g, 1, 'sangrama')[0];
    const C = hero(g, 'fleetcommander', 'The Commander of the Fleet'); if (!C) return done('chief', 'defeat'); if (us.length < 8) return done('few', 'defeat');
    lead(g, C); // he does not fight alone: see chola_lead.js
    if (g.time > 3) once('bank', 'The ships lie on the bank with nobody in them. Leave about twenty men here: without the ships nobody goes home.', LANDING); if (g.time > 8 && once('fires', 'Watch fires on the bank road, and the harbour beyond. The way round through the fields is dark.', POSTS[0])) ping(g, POSTS[1]); if (g.time > 14 && !T.alarm && once('dark', 'The dark way is marked with three rings: far to the north round both fires and the harbour, then down to the palace from behind.', DARK[0])) { ping(g, DARK[1]); ping(g, DARK[2]); }
    if (!T.alarm && us.some((u) => far(u, PALACE) < 34 || far(u, HARBOUR) < 22)) once('asleep', 'The harbour is asleep. To the palace, and leave the monasteries alone!', PALACE);

    // ---- the monasteries
    if (us.some((u) => far(u, HOLY) < HOLYR + 2.5)) once('nearholy', 'The red ring ahead is the ground of a monastery. Keep every soldier out of it.', HOLY, true);
    // No Chola soldier steps on the ground of the monastery: whoever comes to its edge, by order or in a fight, is turned back, and the player is told.
    for (const u of us) {
      const d = far(u, HOLY); if (d >= HOLYR || (u.stepout && g.time - u.stepout < 4)) continue;
      const k = (HOLYR + 2.5) / Math.max(0.5, d); g.cmdMove([u], HOLY.x + (u.x - HOLY.x) * k, HOLY.y + (u.y - HOLY.y) * k); u.stepout = g.time;
      if (!T.turned || g.time > T.turned + 25) { T.turned = g.time; say(g, 'That is the ground of a monastery. Chola soldiers do not set foot on it: they turn back at its edge. Send them round it.', true); ping(g, HOLY); }
      if (!T.edge && !T.armed && T.king === 'free' && g.time < (T.alarm || g.time) + 10 && us.filter((q) => q.stepout).length >= SEEN) { T.edge = g.time; if (T.alarm) say(g, LAMPS, true); this.wake(g, 'holy'); T.early = 1; T.there = 0; } // a few who stray there are only turned back; a whole troop sent there is seen from the monastery
    }

    // ---- who sees them
    T.post.forEach((W, k) => {
      const here = foes.filter((u) => u.post_ === k); if (W.lit || T.alarm || !here.length) return;
      if (!W.seen && (here.some((u) => near(g, 0, u, FAR).length) || here.some((u) => g.time - (u.lastHit || -99) < 2))) { W.seen = g.time; once('post', 'The men at a watch fire have seen your soldiers. Strike them down before it burns!', POSTS[k], true); }
      if (W.seen && g.time > W.seen + LIGHT[lvl]) { W.lit = g.time; this.wake(g, 'post'); }
    });
    hunt(g, foes.filter((u) => u.post_ !== undefined && T.post[u.post_].seen && near(g, 0, u, 12).length)); guard(g, foes.filter((u) => u.post_ !== undefined && !T.post[u.post_].seen), 3);
    if (!T.alarm && near(g, 0, HARBOUR, WAKES).length) this.wake(g, 'harbour'); if (!T.alarm && g.time > NIGHT[lvl]) this.wake(g, 'day');
    if (!T.alarm && foes.some((u) => (u.pal || u === K) && (near(g, 0, u, FAR).length || g.time - (u.lastHit || -99) < 2))) this.wake(g, 'palace');
    if (!T.there && (near(g, 0, GATE, 15).length || (T.why === 'palace'))) { // the first Cholas before the palace: was there time to arm?
      T.there = g.time; if (T.alarm && (g.time - T.alarm >= ARMS || T.edge)) { T.armed = 1; station(band(g, ARMED, { x: GATE.x + 1, y: GATE.y - 7 }, { pal: 1 })); station(band(g, SLEEPERS, { x: GATE.x - 4, y: GATE.y - 2 }, { pal: 1 })); T.out = 1; say(g, 'The palace has had time to arm: elephants, and every man of the guard. This will be a hard fight.', true); ping(g, GATE); }
    }
    if (T.alarm && !T.out && g.time > T.alarm + WAKE) { T.out = 1; band(g, SLEEPERS, { x: PALACE.x + 6, y: PALACE.y + 3 }, { pal: 1, comes: 1 }); if (T.king === 'free') say(g, 'The rest of the guard is awake and coming round the palace.', true); }
    if (T.alarm && !T.mil && g.time > T.alarm + 12) { T.mil = 1; band(g, MILITIA, { x: HARBOUR.x - 3, y: HARBOUR.y - 6 }, { comes: 1 }); }
    { const c = foes.filter((u) => u.comes); hunt(g, c.filter((u) => near(g, 0, u, 14).length)); go(g, c.filter((u) => !near(g, 0, u, 14).length && !u.order), mine(g, 0, 'wargateload')[0] || GATE); }
    guard(g, foes.filter((u) => u.pal && !u.comes), 11);

    // ---- the king and his gate
    if (T.king === 'free' && (!K || (T.there && foes.filter((u) => u.pal && far(u, GATE) < 16).length <= (K.hp < K.maxHp * 0.55 ? 8 : 3) && g.time > T.there + 8))) {
      T.king = 'taken'; if (K) { calm(K); K.order = null; K.hp = Math.max(K.hp, K.maxHp * 0.5); } say(g, 'King Sangrama is taken. The war gate is coming down.'); ping(g, GATE); T.taken = g.time;
    }
    if (K && T.king === 'taken') { K.order = null; K.path = null; } else if (K) K.hp = Math.max(K.hp, K.maxHp * 0.3); // his guard is round him: he is not struck down
    if (T.king === 'taken' && T.gate === 'stands') {
      const men = us.filter((u) => far(u, GATE) < 5 && g.time - (u.lastHit || -99) > 2.5).length; T.men = men; if (men >= ESCORT) T.work += Math.min(men, 10) / 10 * dt / TAKE[lvl]; else if (g.time > T.taken + 6) once('hands', 'The gate needs hands: bring at least four soldiers to it who are not fighting.', GATE, true);
      for (const [k, t] of [[1, 14], [2, 56], [3, 98]]) if (!T['back' + k] && g.time > T.taken + t) { T['back' + k] = 1; band(g, BACKERS, k % 2 ? spot(47, 80) : spot(24, 73), { comes: 1 }); once('backers', 'The men of the town are coming for their king. Keep them off the workers!', GATE, true); }
      if (T.work >= 1) { // it lies on its rollers
        T.gate = 'load'; const b = g.byId.get(T.gateId); if (b) { g.stand(b, false); b.dead = true; g.byId.delete(b.id); g.ents = g.ents.filter((e) => e !== b); } const [L] = put(g, 'wargateload', 0, GATE.x, GATE.y - 2); L.fled = true;
        say(g, 'The gate lies on its rollers. The way to the ships takes about three minutes. It moves only with soldiers beside it: men who stand at it go along with it.'); ping(g, LANDING);
      }
    }
    const L = mine(g, 0, 'wargateload')[0];
    if (T.gate === 'load' && L) {
      for (const u of us) { // men who stand at the gate go along with it, until they are sent somewhere else
        if (u.along && u.order && (u.order.t === 'move' || u.order.t === 'amove') && Math.hypot(u.order.x - u.along.x, u.order.y - u.along.y) > 2.5) u.along = null;
        if (u.order || u === C || u.firm) continue; const d = far(u, L); if (!u.along && d < 5.5) u.along = { x: u.x, y: u.y };
        if (u.along && d > 3.8 && !near(g, 1, u, 7).length) { const k = Math.max(0, d - 2.6) / d; u.along = { x: u.x + (L.x - u.x) * k, y: u.y + (L.y - u.y) * k }; g.cmdMove([u], u.along.x, u.along.y); }
      }
      const beside = us.filter((u) => far(u, L) < 5.5).length, close = foes.some((u) => far(u, L) < 3.5); T.beside = beside;
      if (beside >= ESCORT && !close) {
        go(g, [L], LANDING);
        if (!T.rub || far(L, T.rub) > 0.8) T.rub = { x: L.x, y: L.y, t: g.time }; // hemmed in by its own idle men, it cannot roll: those right beside it step back a little
        else if (g.time > T.rub.t + 3) { T.rub.t = g.time; for (const u of us) { const d = far(u, L); if (u !== L && !u.order && d < 3.6) { const k = 4.6 / Math.max(0.3, d); u.along = { x: L.x + (u.x - L.x) * k, y: L.y + (u.y - L.y) * k }; g.cmdMove([u], L.x + (u.x - L.x) * k, L.y + (u.y - L.y) * k); } } }
      } else if (L.order) { g.cmdStop([L]); if (beside < ESCORT) once('alone', 'The gate has stopped. It moves only while four soldiers walk beside it.', L, true); }
      if (!us.some((u) => far(u, L) < 7) && foes.some((u) => far(u, L) < 3.5)) { T.lone = (T.lone || 0) + dt; if (T.lone > 8) return done('gate', 'defeat'); } else T.lone = 0;
      if (far(L, LANDING) < 6) return done('home', 'victory');
      if (!T.ambush && far(L, HARBOUR) < 17) { T.ambush = 1; band(g, AMBUSH, { x: HARBOUR.x - 2, y: HARBOUR.y - 9 }, { comes: 1 }); say(g, 'Men of the harbour have blocked the road. They want their king’s gate back.', true); ping(g, HARBOUR); }
    }

    // ---- the ships, and those who come for them with torches
    const ships = g.ents.filter((b) => b.ship && !b.dead); if (ships.length < T.ships) { T.ships = ships.length; say(g, `A Chola ship has burnt down. ${ships.length} are left.`, true); } if (ships.length < NEED) return done('ships', 'defeat');
    for (const b of ships) if (b.hp < b.maxHp * 0.97) once('torch', 'They are at the ships with torches!', b, true);
    if (T.alarm && !T.sails && g.time > T.alarm + EVERY[lvl] * (T.raids + 1)) { T.raids++; band(g, TORCHES, { x: QUAY.x + 3, y: QUAY.y - 6 }, { torch: 1 }, Math.floor((T.raids - 1) / 2)); say(g, T.raids === 1 ? 'Men with torches are running along the bank towards the ships.' : 'More men with torches are running towards the ships!', true); ping(g, QUAY); }
    if (T.alarm && !T.sails && g.time > T.alarm + FLEET[lvl]) { T.sails = g.time; say(g, 'Sails in the north! Everybody back to the ships.', true); ping(g, LANDING); band(g, MARINES, { x: QUAY.x, y: QUAY.y - 3 }, { marine: 1 }); }
    { const r = foes.filter((u) => u.torch || (u.marine && !L)), busy = r.filter((u) => near(g, 0, u, 6).length); hunt(g, busy); for (const u of r) if (!busy.includes(u)) { const b = ships.slice().sort((a, c) => far(a, u) - far(c, u))[0]; if (b && (!u.order || u.order.t !== 'attack' || u.order.id !== b.id)) g.cmdAttack([u], b); } }
    { const at = foes.filter((u) => (u.torch || u.marine) && ships.some((b) => far(b, u) < 9)); if (at.length) for (const u of us) if (!u.order && !u.def.hero && far(u, LANDING) < 18) { const f = at.slice().sort((a, c) => far(a, u) - far(c, u))[0]; g.cmdAttack([u], f); } } // a guard left at the ships does its work by itself
    for (const u of us) { // the guard at the ships goes back to its place after a chase; an order of the player to march frees it
      if (u.bank && u.order && (u.order.t === 'move' || u.order.t === 'amove') && far(u.order, u.bank) > 2) u.bank = null;
      if (u.def.hero || u.firm) continue; const calm_ = !near(g, 1, u, 7).length;
      if (u.bank && far(u, u.bank) > 16 && u.order && u.order.t === 'attack' && u.order.auto) g.cmdMove([u], u.bank.x, u.bank.y);
      else if (!u.order && calm_) { if (!u.bank) { if (far(u, LANDING) < 16) u.bank = { x: u.x, y: u.y }; } else if (far(u, u.bank) > 3) g.cmdMove([u], u.bank.x, u.bank.y); }
    }
    T.guards = us.filter((u) => far(u, LANDING) < 18).length;
    if (L) { const m = foes.filter((u) => u.marine); hunt(g, m, L, 30); }
    if (T.sails && g.time > T.sails + LEAVE[lvl]) return done('fleet', 'defeat');
  },

  rings(g) { const T = g.task, out = [{ ...HOLY, r: HOLYR, bad: true }]; if (!T.alarm) { T.post.forEach((W, k) => { if (mine(g, 1).some((u) => u.post_ === k)) out.push({ ...POSTS[k], r: FAR, bad: !!W.seen }); }); out.push({ ...HARBOUR, r: WAKES }); for (const d of DARK) out.push({ ...d, r: 2.2 }); } if (T.gate === 'load') out.push({ ...LANDING, r: 6 }); else if (T.king === 'taken') out.push({ ...GATE, r: 5 }); return out; },
  tasks(g) {
    const T = g.task, lvl = g.difficulty, guards = soldiers(g, 1).filter((u) => u.pal).length;
    const out = [{ text: `Reach Palembang unseen${T.alarm ? (T.early ? ': the town was warned' : ': done') : ''}`, bad: !!T.early }];
    out.push(T.gate === 'load' ? { text: `Take the king’s jewelled war gate: to the ships, ${T.beside || 0} beside it`, bad: (T.beside || 0) < ESCORT } : T.king === 'taken' ? { text: `Take the king’s jewelled war gate: ${Math.round(T.work * 100)}%, ${Math.min(10, T.men || 0)} at work${(T.men || 0) > 10 ? `, that is enough: ${T.men - 10} are free to fight` : ''}`, bar: T.work, bad: (T.men || 0) < ESCORT } : { text: `Take the king’s jewelled war gate: his guard ${guards}` });
    out.push(T.alarm ? { text: `Leave before the northern fleet arrives: ${clock(Math.max(0, T.alarm + FLEET[lvl] + LEAVE[lvl] - g.time))}`, bad: !!T.sails } : `Leave before the northern fleet arrives`);
    out.push({ text: `Keep the ships: ${T.ships} of ${SHIPS.length}, at least ${NEED}; ${T.guards || 0} men on guard`, bar: T.ships / SHIPS.length, bad: T.ships <= NEED || (T.guards ?? 99) < 12 }, { text: 'Keep off the ground of the monasteries', bad: T.holy > 0 }); { const C = mine(g, 0, 'fleetcommander')[0]; out.push({ text: `Protect the Commander of the Fleet${C ? ` (${Math.round((C.hp / C.maxHp) * 100)}%)` : ''}`, bar: C ? C.hp / C.maxHp : 0 }); } return out;
  },
  risks: (g) => [...(mine(g, 0, 'fleetcommander')[0] ? [alive('Commander', mine(g, 0, 'fleetcommander')[0])] : []), { text: `Ships ${g.task.ships} of ${SHIPS.length}`, bad: g.task.ships <= NEED, more: true }],
  night: (g) => 0.12 + 0.5 * over(g, -99, NIGHT[g.difficulty] + 60, 150),

  ending(g) {
    if (g.over === 'victory') return ['The gate is in the ship', 'The war gate lay in a Chola ship. Behind it lay a city that had done the Cholas no harm, and it counted what it had lost.'];
    if (g.task.end === 'ships') return ['Too few ships are left', 'The men of Palembang had burnt too many of the Chola ships, and nobody could go home. Leave about twenty men on the bank before the others go to the palace.'];
    if (g.task.end === 'gate') return ['The gate is theirs again', 'The gate lay alone on the road, and the men of Palembang took it back. It moves only while soldiers walk beside it: do not leave it.'];
    if (g.task.end === 'holy') return ['Soldiers among the monks', 'Chola soldiers stood on the ground of a monastery, and that was not what they had come for. Go round it, however short the way across looks.'];
    if (g.task.end === 'chief') return ['The Commander of the Fleet is wounded', 'The Commander of the Fleet was wounded, and his men carried him to the ships. Nobody else could lead the landing to its end. Keep him behind the spears.'];
    if (g.task.end === 'few') return ['Too few are left', 'Too few of the Cholas were left to move the gate. Come unseen: a palace that sleeps has only half its guard.'];
    return ['The river is closed', 'The northern fleet had closed the river, and the Chola ships lay inside. Come unseen, and do not stay.'];
  },
};
