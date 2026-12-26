// Lachit Borphukan: Alaboi, about 5 August 1669. Stories: docs/writing/lachit.json (they are spoken: whoever changes one must have it recorded again). Facts and sources: docs/campaigns.md,
// "Lachit Borphukan"; the ground: docs/places/alaboi.md.
// The king has ordered a battle in the open, on ground made for horsemen. The best general is he who loses least. There is time to dig: men who stand in a marked ring dig a trench there,
// and a trench stops the horses that ride into it, a few of them, and then it is trodden flat. The first Mughal line can be beaten at the trenches. Then Raja Ram Singh lets all his
// Rajput horsemen go, and nobody on foot beats those on a plain: the men must be on the road back by then, with trenches behind them. Who reaches the gate in the bank is safe.
import plain from '../lands/alaboi.js';
import { UNITS } from '../data.js';
import { O, put, raise, clear, mend, mine, clock, say, soldiers, hero, leave, alive, health } from './kit.js';
import { far, spot, know, mapped, ping, calm, near } from './pratap_land.js';

const M = plain.marks, at = (s, d) => spot((s + d) / 2, (s - d) / 2); // s: down the screen, d: to the right
export const INSIDE = spot(128.5, 69.5); // home: behind the bank, through its gate
export const GATE = spot(123.5, 69.5), CAMP = spot(...M['Mughal camp']), LINES = spot(75.5, 61.5), HILL = spot(93, 73), WAY = spot(...M['The narrow way']), BACK = spot(108, 80.5);
// Where a trench can be dug: three pieces each, side by side across the way of the horses. row: a horse is caught once in the front row, once at the mouth of the narrow way, once in it.
export const SITES = [[125, -3, 1], [125, 9, 1], [125, 21, 1], [125, 33, 1], [172, 10, 2], [172, 22, 2], [185, 23, 4]].map(([s, d, row]) => ({ ...at(s, d), row, pieces: [-1, 0, 1].map((k) => at(s, d + 4 * k)) }));
export const DIG = { easy: 300, standard: 285, hard: 230 }, WORK = 690, PACE = { easy: 1.5, standard: 1.4, hard: 0.85 }; // PACE: how fast the men dig. A slow hand at the orders still gets its trenches on Easy and Standard // seconds until their first line rides
const HANDS = 16, RING = 4, DIGS = 5.6, CALM = 10; // DIGS: a man so near a ring digs there, also when the ranks reach a little over its edge (each man at the nearest ring only) // man-seconds for one piece; how many can dig at one trench; how near they stand; no digging with an enemy so near
const HOLDS = { easy: 7, standard: 6, hard: 4 }, STUCK = { easy: 16, standard: 14, hard: 10 }, HURT = 0.5, CATCH = 1.5; // horses one piece stops; seconds a horse is stuck; what the bamboo costs it; how near the middle of a piece
const BODIES = [{ lead: 'madanavati', mughalhorse: 10 }, { mughalhorse: 9, mughalbow: 3 }, { mughalhorse: 9, mughalbow: 3 }, { lead: 'mirnawab', mughalhorse: 10 }], GAP = 72, GALLOPS = { easy: 1.4, standard: 1.5, hard: 1.5 }, FORCE = { easy: 0.7, standard: 0.75, hard: 1.15 }; // their first line comes in three bodies, so many seconds apart
const HORSE = { easy: 48, standard: 56, hard: 70 }, LULL = { easy: 50, standard: 40, hard: 1 }, LATEST = { easy: 28, standard: 16, hard: 10 }; // ...and so long after the last body of the first line at the latest // Rajput horsemen; seconds between the breaking of the first line and the great charge; the charge comes so long after the first line at the latest
const SAFE = 7, HOME = 4.5, SHARE = { easy: 0.5, standard: 0.55, hard: 0.65 }, BROKEN = 0.12, DRIVEN = 0.35; // arrow-shot of the bank; how near the gate a man is through; who must come home; when the first line gives up; when the horsemen do
const WON = 'Lachit Borphukan had lost less than the king had risked. The army still stood, and so did the bank.', LOST = 'Too few came home from the plain. Dig early next time, beat the first attack behind the trenches, and go through the gate before the second attack arrives.';
const fast = {}, gallop = (type, lvl) => (fast[type + lvl] ||= { ...UNITS[type], atk: Math.round(UNITS[type].atk * GALLOPS[lvl]), desc: UNITS[type].desc + ' At full gallop he strikes much harder. A trench takes the gallop from him.' }); // a horseman whom no trench has stopped
const still = (u) => { u.scanT = 3; u.path = null; u.order = { t: 'wait', left: 1.6 }; };
const ranks = (g, type, o, p, n, wide, gap = 1.5) => Array.from({ length: n }, (_, k) => { const a = (k % wide) - (Math.min(n, wide) - 1) / 2, b = Math.floor(k / wide); return put(g, type, o, p.x + (a + b) * gap * 0.71, p.y + (b - a) * gap * 0.71); }).flat(); // rows that face the camp

export const alaboi = {
  places: { INSIDE, GATE, CAMP, LINES, HILL, WAY, BACK, SITES, RING }, // for the practice players
  names: ['Ahoms', 'Mughals'], flags: ['ahom', 'mughal'], nobuild: true, notrain: true, weather: 'monsoon', most: 90,
  land: plain.with({ starts: [[75.5, 61.5], M['Mughal camp']], keep: (x, y) => Math.hypot(x + O - CAMP.x, y + O - CAMP.y) < 12 || Math.hypot(x + O - GATE.x, y + O - GATE.y) < 12 || (x + y > 118 && x + y < 150 && x - y > -14 && x - y < 44) || SITES.some((s) => Math.hypot(x + O - s.x, y + O - s.y) < 8) }),
  story: 'The king was far away, and he had lost patience. He sent Lachit Borphukan women’s clothes and a handful of axes. “Fight in the open,” said his message, “or the clothes are for you, and so are the axes.” Lachit Borphukan knew what the horsemen of Amber could do on a plain. But he could not disobey the king. So that day his men had to fight at Alaboi, on ground that Raja Ram Singh would have chosen. A few hours were left to dig. Everything now hung on the trenches, and on the road back.',
  hint: 'Dig trenches, beat the first attack behind them, and then bring most of the men home through the gate in the bank. Or drive the horsemen from the plain.',
  truth: '<b>What happened at Alaboi:</b> the first lines of the Ahoms were broken. Then Lachit Borphukan ordered his men to dig trenches, and there they stopped the first Mughal force and captured its commander, Mir Nawab. Then Raja Ram Singh, angry because he had been deceived about their numbers, let loose his Rajput horsemen. Ten thousand Ahom soldiers are reported dead. Assamese chronicles tell of Madanavati, a woman in a man’s armour, who led the first charge and was shot. Persian writers do not mention her. Yet Guwahati did not fall. Raja Ram Singh offered three hundred thousand rupees for it. Months later most of the captains were ready to give it up. The minister Atan Burhagohain talked them out of it.',

  setup(g) {
    g.task = { sites: SITES.map(() => ({ work: 0, ids: [0, 0, 0], left: [0, 0, 0] })), home: 0, first: 0, n1: 0, horse: 0, said: {} }; const T = g.task, lvl = g.difficulty;
    for (const p of g.players) { p.age = 4; p.popCap = 200; for (const k in p.res) p.res[k] = 0; }
    clear(g, (e) => far(e, CAMP) < 11 || far(e, GATE) < 9 || far(e, LINES) < 12 || far(e, HILL) < 5 || SITES.some((s) => far(e, s) < 6));
    // the end of the Ahom line: a bank of earth from the foot of the ridge to the river, and its gate
    for (let x = 121; x <= 125; x++) if (g.canPlace(0, 'wall', O + x, O + 64, true)) g.addBuilding('wall', 0, O + x, O + 64, true);
    if (g.canPlace(0, 'gate_y', O + 125, O + 68, true)) g.addBuilding('gate_y', 0, O + 125, O + 68, true);
    for (let y = 65; y <= 75; y++) if ((y < 68 || y > 71) && g.canPlace(0, 'wall', O + 125, O + y, true)) g.addBuilding('wall', 0, O + 125, O + y, true);
    for (const [x, y] of [[128, 65], [128, 72]]) calm(raise(g, 'camp', 0, O + x, O + y)); calm(raise(g, 'ahomhall', 0, O + 130, O + 67));
    for (const [x, y] of [[-6, -5], [-1, -7], [4, -6], [7, -2], [6, 4], [-7, 1], [-4, 6], [1, 7]]) calm(raise(g, 'camp', 1, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y));
    for (const [x, y] of [[57, 71], [60, 70], [62, 73], [58, 75], [61, 76]]) { const b = calm(raise(g, 'house', 0, O + x, O + y)); if (b) b.style = 1; } // Dadara: the people have left
    for (const b of g.ents) if (b.kind === 'building') { calm(b); if (b.owner === 0) b.style = b.type === 'wall' ? 8 : 1; } know(g, () => 0); mapped(g); // the bank of the Ahoms: earth with a bamboo fence, and a bamboo gate
    // the four lines of the Ahoms, and Lachit Borphukan behind them
    { const p = at(148.5, 15); put(g, 'lachit', 0, p.x, p.y); } // behind his four lines, where the eye begins
    ranks(g, 'spearman', 0, at(134, 15), 28, 14); ranks(g, 'swordsman', 0, at(138.5, 15), 12, 12); ranks(g, 'archer', 0, at(141.5, 15), 14, 14); ranks(g, 'matchlockman', 0, at(144.5, 15), 8, 8);
    T.all = soldiers(g, 0).length; T.need = Math.ceil(T.all * SHARE[lvl]);
    // the camp near Alaboi hill: the first line in front, the Rajput horsemen of Amber behind it
    BODIES.forEach((b, k) => { const p = at(100 - k * 4, 20), n = (type) => Math.max(1, Math.round(b[type] * FORCE[lvl]));
      for (const u of [...(b.lead ? put(g, b.lead, 1, p.x - 1, p.y - 1) : []), ...ranks(g, 'mughalhorse', 1, p, n('mughalhorse'), 14, 1.9), ...(b.mughalbow ? ranks(g, 'mughalbow', 1, at(100 - k * 4, 40), n('mughalbow'), 6, 1.9) : [])]) { u.line = 1; u.body = k + 1; u.post = { x: u.x, y: u.y }; } });
    for (const u of [...put(g, 'ramsingh', 1, CAMP.x, CAMP.y), ...ranks(g, 'amberhorse', 1, at(84, 8), Math.ceil(HORSE[lvl] / 2), 8, 1.9), ...ranks(g, 'amberhorse', 1, at(84, 32), Math.floor(HORSE[lvl] / 2), 8, 1.9)]) { u.line = 2; u.post = { x: u.x, y: u.y }; }
    T.n1 = mine(g, 1).filter((u) => u.line === 1 && !u.def.hero).length; T.n2 = mine(g, 1, 'amberhorse').length;
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, dt = g.time - (T.at ?? g.time); T.at = g.time; mend(g);
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, done = (end, over) => { T.end = end; g.over = over; };
    const L = hero(g, 'lachit', 'Lachit Borphukan'), us = soldiers(g, 0), all = mine(g, 1), foes = all.filter((u) => !u.fled);
    for (const u of all) if (u.def.cls === 'cav' && !u.def.hero) { const d = u.rows ? UNITS[u.type] : gallop(u.type, lvl); if (u.def !== d) u.def = d; }
    if (!L && !T.in) return done('lachit', 'defeat');
    if (g.time > 3) once('order', 'The king’s order stands. The army fights today.');
    if (g.time > 8) once('plan', 'First the army must meet the first attack of the Mughals at the trenches. The gate in the bank stays shut until that attack is over. Then it opens, and the men go home through it.', GATE);
    if (g.time > 16) once('rings', 'Put your men in the marked rings, and they will dig. The more men stand in a ring, the faster they dig. Sixteen find room at one trench. When it is ready, they go on to the nearest ring that is not.', SITES[1]);
    if (g.time > 24) once('from', 'The riders will come from the camp of the Mughals, across the marked rings. Dig the rings nearest to the camp first.', CAMP);
    if (g.time > 33) once('back', 'The road back runs between the ridge and the river. A trench there will be worth much later.', SITES[6]);
    if (T.sites.some((t) => t.hands)) once('dig', 'The men begin to dig. A trench stops a horse, but only once.');
    // whoever of the army stands idle near a fight joins it: no rank looks on while the next one is cut down
    for (const u of us) if (!u.def.hero && (!u.order || u.order.t === 'wait')) { let t = null, d = 8.5; for (const v of foes) { const q = far(u, v); if (q < d && !v.def.hero) { d = q; t = v; } } if (t) g.cmdAttack([u], t); }

    // men who were sent to a ring in wide ranks close up into it: a rank that reaches far over the edge would stand and look on
    if (!T.first) for (const u of us) if (!u.def.hero && (!u.order || u.order.t === 'wait')) { let k = -1, d = 9; SITES.forEach((q, i) => { const f = far(u, q); if (f < d) { d = f; k = i; } }); if (k >= 0 && d > DIGS - 0.8 && T.sites[k].work < 3 * WORK && (T.sites[k].hands || 0) < HANDS) g.cmdMove([u], SITES[k].x + ((u.id * 7) % 5) - 2, SITES[k].y + ((u.id * 3) % 5) - 2, false); }
    // ---- digging: whoever stands in a ring digs, as long as no enemy is near
    SITES.forEach((s, k) => {
      const t = T.sites[k]; if (t.work >= 3 * WORK) return;
      const hands = us.filter((u) => !u.def.hero && far(u, s) < DIGS && !SITES.some((q) => q !== s && far(u, q) < far(u, s)) && g.time - (u.lastHit || -99) > 3).length; t.hands = 0; if (!hands || foes.some((u) => far(u, s) < CALM)) return;
      const was = Math.floor(t.work / WORK); t.hands = Math.min(hands, HANDS); t.work = Math.min(3 * WORK, t.work + t.hands * dt * PACE[lvl]);
      for (let n = was; n < Math.floor(t.work / WORK + 1e-6); n++) { const p = s.pieces[[1, 0, 2][n]], b = raise(g, n % 2 ? 'ditch_y' : 'ditch_x', 0, Math.floor(p.x) - 1, Math.floor(p.y) - 1); if (b) { calm(b); t.ids[n] = b.id; t.left[n] = HOLDS[lvl]; } if (n === 2) { t.work = 3 * WORK; const next = SITES.map((q, i) => [q, i]).filter(([q, i]) => T.sites[i].work < 3 * WORK && (T.sites[i].hands || 0) < HANDS).sort((x, y) => far(x[0], s) - far(y[0], s))[0]; // the trench is ready: its diggers go on to the nearest ring that is not, unless they have another order
        if (next && !T.first) for (const u of us) if (!u.def.hero && far(u, s) < DIGS && (!u.order || u.order.t === 'wait')) g.cmdMove([u], next[0].x + (u.id % 3) - 1, next[0].y + ((u.id >> 2) % 3) - 1, false);
        say(g, T.sites.filter((q) => q.work >= 3 * WORK).length === 1 ? 'The first trench is ready. Put the men a few steps behind it, on the side away from the camp. A rider who is stuck in it is hurt and stands still.' : 'Another trench is ready.'); ping(g, s); } }
    });
    // ---- a horse that rides into a trench is stuck there, and the trench is a little flatter
    T.sites.forEach((t, k) => t.ids.forEach((id, n) => {
      const b = id && g.byId.get(id); if (!b || b.dead) { t.ids[n] = 0; return; }
      for (const u of foes) if (u.def.cls === 'cav' && !u.def.hero && !((u.rows || 0) & SITES[k].row) && far(u, b) < CATCH && t.left[n] > 0) {
        u.rows = (u.rows || 0) | SITES[k].row; u.stuck = g.time + STUCK[lvl]; u.hp = Math.max(u.maxHp * 0.08, u.hp - u.maxHp * HURT); u.lastHit = g.time; t.left[n]--; T.caught = (T.caught || 0) + 1; g.events.push({ type: 'land', x: u.x, y: u.y }); // dust where a horse goes down
        once(u.line === 1 ? 'stuck' : 'stuck2', u.line === 1 ? 'Riders of the first attack are stuck at the trenches!' : 'The trenches hold the first of the Rajput horsemen, but not for long.', b);
      }
      if (t.left[n] <= 0) { b.dead = true; g.stand(b, false); t.ids[n] = 0; T.flat = (T.flat || 0) + 1; g.events.push({ type: 'land', x: b.x, y: b.y }); once('flat', 'A piece of trench is trodden flat. It will not stop another horse.', null, true); }
    }));
    if (T.flat) g.ents = g.ents.filter((e) => { if (e.dead && e.kind === 'building') g.byId.delete(e.id); return !(e.dead && e.kind === 'building'); });
    for (const u of foes) if (u.stuck) { if (g.time < u.stuck) { still(u); u.cooldown = Math.max(u.cooldown, 1.2); } else u.stuck = 0; }

    // ---- the first line
    const one = foes.filter((u) => u.line === 1), riders = one.filter((u) => !u.def.hero), prey = us.filter((u) => !T.open || far(u, GATE) > SAFE), close = us.some((u) => far(u, CAMP) < 17);
    if (!T.first && (g.time > DIG[lvl] || close)) { T.first = g.time; T.body = 1; once('first', 'The first attack begins. A rider in armour leads it. They call her Madanavati.', one[0] || CAMP, true); }
    if (T.first && T.body < BODIES.length && (g.time > T.first + GAP * T.body || close)) { T.body++; say(g, T.body === BODIES.length ? 'Mir Nawab himself rides with the last of the first attack.' : 'More riders of the first attack are riding out.', true); ping(g, CAMP); }
    for (const u of foes) if (!u.stuck && (u.line === 1 ? !(u.body <= T.body) : !T.charge)) { if (far(u, u.post) > 3) { if (!u.order) g.cmdMove([u], u.post.x, u.post.y, false); } else if (!near(g, 0, u, 9).length) still(u); } // who has not been let go waits at the camp
    if (T.first && !T.broke) {
      this.ride(g, one.filter((u) => u.body <= T.body), prey);
      const A = all.find((u) => u.type === 'madanavati'), N = all.find((u) => u.type === 'mirnawab');
      if (A && A.fled && !A.away) { A.away = g.time; once('lady', 'The rider in armour is hit. Riders of the first attack carry Madanavati from the field.', A); }
      if (T.body === BODIES.length && g.time > T.first + GAP * (BODIES.length - 1) + 10 && riders.length <= T.n1 * BROKEN) {
        T.broke = g.time; for (const u of all) if (u.line === 1) { u.fled = true; u.away ||= g.time; u.order = null; }
        if (N && near(g, 0, N, 14).length) { N.given = 1; say(g, 'The first attack is beaten. Mir Nawab gives up his sword and is led behind the lines.'); ping(g, N); } else say(g, 'The first attack is beaten, and those who are left ride back to their camp.');
      }
    }
    for (const u of all) if (u.away) { const to = u.given ? HILL : CAMP; if (far(u, to) < 6 || g.time > u.away + 40) leave(g, u); else if (!u.order || u.order.t !== 'move') g.cmdMove([u], to.x, to.y, false); }

    // ---- the gate in the bank: shut to them until the king's battle has been fought
    if (T.first && !T.broke && !T.late && g.time > T.first + GAP * (BODIES.length - 1) + LATEST[lvl]) T.late = g.time; // the first attack is not beaten, but Raja Ram Singh waits no longer: the gate opens, and the horsemen mount
    if (!T.open && (T.broke || T.late || T.charge)) { T.open = g.time; say(g, 'There is no shame in going home.'); ping(g, GATE); }
    if (T.open && g.time > T.open + 5) once('gate', 'The gate in the bank stands open. Send the men through it, and Lachit Borphukan with them.', GATE);
    for (const u of us) if (!u.dead && far(u, GATE) < 9 && (u.x > O + 125.9 || (!T.open && far(u, GATE) < HOME - 1.5))) { // home is behind the bank: through the gate, by the player's order
      if (!T.open) { once('shut', 'The gate stays shut until the first attack is over.', GATE, true); if (u.x > O + 125.9) { u.x = GATE.x - 1; u.y = GATE.y + ((u.id % 3) - 1); u.path = null; u.order = null; } continue; } if (u.def.hero) T.in = 1; else T.home++; leave(g, u); if (T.home === 1) once('in', 'The first men are through the gate.'); }
    if (T.open && us.some((u) => far(u, GATE) < 19)) once('sight', 'The bank is in sight. Keep together!', GATE);

    // ---- the great charge
    if (!T.charge && (((T.broke || T.late) && g.time > Math.min(T.broke || Infinity, T.late || Infinity) + LULL[lvl]) || us.some((u) => far(u, CAMP) < 11))) { T.charge = g.time; say(g, 'Dust on the plain. Raja Ram Singh has sent all his horsemen.', true); ping(g, CAMP); }
    if ((T.broke || T.late) && !T.charge) once('soon', 'Drums in their camp. The horsemen of Amber are mounting for the second attack. The gate in the bank is open. Send the men home through it now.', CAMP, true);
    const two = foes.filter((u) => u.line === 2), horse = two.filter((u) => u.type === 'amberhorse'); T.horse = horse.length;
    if (T.charge && !T.driven) {
      this.ride(g, horse.filter((u) => g.time > T.charge + (u.id % 3) * 2), prey); // Raja Ram Singh himself stays at his tent
      if (horse.length <= T.n2 * DRIVEN) { T.driven = g.time; for (const u of all) if (u.line === 2) { u.fled = true; u.away = g.time; u.order = null; } }
    }
    if (T.driven && g.time > T.driven + 3) return done('driven', 'victory');

    // ---- the count
    T.out = soldiers(g, 0).length; const men = T.home + (T.in ? 1 : 0);
    if (men >= T.need && T.in) { T.safe ??= g.time; if (!T.out || g.time > T.safe + 15) return done('home', 'victory'); } // those who are still out get a little time
    if (men + T.out < T.need) return done('few', 'defeat');
  },
  // Horsemen go for the nearest man who is not under the arrows of the bank; near the bank they turn round.
  ride(g, units, prey) {
    for (const u of units) {
      if (u.stuck || u.fled) continue; if (g.task.open && far(u, GATE) < SAFE - 1) { if (!u.order || u.order.t !== 'move') g.cmdMove([u], BACK.x, BACK.y, false); continue; }
      const o = u.order, now = o && o.t === 'attack' && g.byId.get(o.id); if (now && !now.dead && !now.fled && prey.includes(now) && far(now, u) < 7) continue;
      let t = null, d = 1e9; for (const v of prey) { const q = far(u, v) + (v.def.hero ? 4 : 0); if (q < d) { d = q; t = v; } }
      if (!t) { if (far(u, BACK) > 22 && far(u, GATE) < 30) { if (!o) g.cmdMove([u], BACK.x - 12, BACK.y, false); } else if (o && o.t === 'attack') u.order = null; continue; }
      if (d < 8) { if (!o || o.t !== 'attack' || o.id !== t.id) g.cmdAttack([u], t); } else if (!o || o.t === 'attack' || far(o, t) > 5) g.cmdMove([u], t.x, t.y, true);
    }
  },

  rings(g) {
    const T = g.task, out = [{ ...(T.open ? INSIDE : GATE), r: T.open ? 3 : 2.5, bad: !T.open }];
    SITES.forEach((s, k) => { if (T.sites[k].work < 3 * WORK) out.push({ x: s.x, y: s.y, r: RING }); }); return out;
  },
  tasks(g) {
    const T = g.task, L = mine(g, 0, 'lachit')[0], men = T.home + (T.in ? 1 : 0), pieces = T.sites.reduce((n, t) => n + Math.floor(t.work / WORK + 1e-6), 0), digs = T.sites.map((t, k) => [t, k]).filter(([t]) => t.hands && t.work < 3 * WORK);
    const dug = T.sites.filter((t) => t.work >= 3 * WORK).length, riders = mine(g, 1).filter((u) => u.line === 1 && !u.fled && !u.def.hero).length;
    const out = [{ text: `Bring most of the men home: ${men} of ${T.need} (the army has ${T.all})`, bar: men / T.need }, { text: `Still on the plain: ${T.out ?? T.all}`, bad: men + (T.out ?? T.all) < T.need * 1.15 }];
    out.push(T.charge ? { text: `Or drive the horsemen from the plain: ${T.horse} of ${T.n2}`, bad: true } : 'Or drive the horsemen from the plain');
    out.push(T.open ? { text: 'The gate in the bank is open', done: true } : { text: 'The gate in the bank is shut until the first attack is over', bad: true });
    if (!T.first) out.push({ text: `The first attack begins in ${clock(Math.max(0, DIG[g.difficulty] - g.time))}`, bar: g.time / DIG[g.difficulty] });
    else if (!T.broke && !T.charge) out.push({ text: `The first attack: ${riders} of ${T.n1} riders${T.body < BODIES.length ? `, more in ${clock(Math.max(0, T.first + GAP * T.body - g.time))}` : ''}`, bad: true });
    else if (!T.charge) out.push({ text: 'The horsemen of Amber are mounting for the second attack', bad: true });
    if (!T.charge || digs.length) out.push(digs.length ? { text: `Trenches: ${dug} of ${SITES.length} dug, three pieces each. Digging at ${digs.length}`, bar: digs.reduce((s, [t]) => s + t.work / (3 * WORK), 0) / digs.length } : `Trenches: ${dug} of ${SITES.length} dug, three pieces each`);
    out.push(T.in ? 'Lachit Borphukan is behind the bank' : { text: `Keep Lachit Borphukan alive${health(L)}`, bar: L ? L.hp / L.maxHp : 0 }); return out;
  },
  risks: (g) => { const L = mine(g, 0, 'lachit')[0]; return L ? [alive('Lachit Borphukan', L)] : []; },

  ending(g) {
    const T = g.task, men = T.home + (T.in ? 1 : 0);
    if (g.over === 'victory') return T.end === 'driven' ? ['The horsemen turn back', 'Raja Ram Singh called his horsemen back, and the plain was left to the Ahoms. On the real day it went the other way, as the next page tells.'] : ['Enough came home', WON];
    if (T.end === 'lachit') return ['Lachit Borphukan is wounded', 'Lachit Borphukan was wounded, and his men carried him behind the bank. The others lost heart. Keep him behind the lines, and send him through the gate in good time.'];
    return ['Too few came home', LOST];
  },
};
