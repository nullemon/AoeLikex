// Maharaja Marthanda Varma, Colachel: June to August 1741. Texts: docs/writing/marthanda.json (they are spoken: whoever changes one must have it recorded again).
// Facts and sources: docs/campaigns.md, "Marthanda Varma"; the ground: docs/places/colachel.md.
// A ring of three places: the two beaches, where boats bring rice and powder for the fort, and the trench before the land gate, where the Dutch try to break out towards Padmanabhapuram.
// Nobody storms the fort. When the fishermen have said which roof covers the powder, the guns in the batteries are aimed at it; until it is hit, the ring must hold.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, leave, alive, until } from './kit.js';
import { far, know, mapped, ping, calm } from './pratap_land.js';
import { begin, tiles, ramparts, quarter, tough } from './shivaji_land.js';
import bay from '../lands/colachel.js';

const M = bay.marks, [X0, Y0] = bay.plan.wall[0], [X1, Y1] = bay.plan.wall[2], FORT = { x0: O + X0, y0: O + Y0, x1: O + X1, y1: O + Y1 };
const EAST = tiles(M.EastBattery), SOUTH = tiles(M.SouthBattery), TRENCH = tiles([57.5, 45]), CAMP = tiles(M.Camp), RAJAH = tiles(M.Rajah), VILLAGE = tiles(M.Village), DUNES = tiles(M.Dunes), MOUTH = tiles([70.5, 81.5]);
const GATE = tiles([61, 53.6]), YARD = tiles([61, 57.6]), SEAGATE = tiles([68.7, 65]), MAG = tiles([64, 61]), CHURCH = tiles([56.5, 68.5]), HEART = tiles(M.Fort);
const EASTWAY = [M.Dunes, [74.6, 44.5], M.EastBattery, [70.6, 58], [68.7, 65]], WESTWAY = [[70.5, 81.5], M.SouthBattery, [69.2, 70.5], [68.7, 65]]; // from the boats along the beach to the sea gate
const ROAD = [[61, 53.6], [57.5, 45], [53.3, 39.5], [50.7, 35.5], M.Camp], GUNWAY = [[61, 53.6], [66, 51.5], M.EastBattery, [70.6, 60], M.SouthBattery]; // out of the land gate: up the road to Padmanabhapuram, or along the wall at the batteries
// How many come: the part of a man that rounding would lose is kept for the next body, so that a small change of FORCE is a small change of the day
const FORCE = { easy: 0.72, standard: 1.0, hard: 1.27 }, lot = (g, n) => { if (!n) return 0; const x = n * FORCE[g.difficulty] + (g.task.part || 0), k = Math.max(1, Math.floor(x)); g.task.part = Math.max(0, x - k); return k; };
const POSTS = { easy: 1, standard: 1, hard: 0 }, FIRST = { easy: 50, standard: 45, hard: 30 }, LIMIT = { easy: 3, standard: 3, hard: 2 }, OUT = { easy: 10, standard: 7, hard: 6 }, ROOF = { easy: 3400, standard: 4200, hard: 4400 }, SHIPS = 720, FISH = 245, BREAK = 0.35, RATE = 5.2, THIN = 14, LAST = 4, HELP = 3, WAIT = 6; // boats that may land; soldiers that may get through; how much the long roof stands; when the big ships are back; when the fisherman comes; at what part of its men a party gives up; what one gun does in a second
// Boats. t: second; side: e the dunes, w the mouth of the stream; m: soldiers who guard the sailors, b: grenadiers
const BOATS = [{ t: 95, side: 'e', m: 5 }, { t: 160, side: 'w', m: 6 }, { t: 225, side: 'e', m: 7 }, { t: 290, side: 'w', m: 7, b: 1 }, { t: 350, side: 'e', m: 8, b: 1 }, { t: 470, side: 'w', m: 8, b: 1 }, { t: 530, side: 'e', m: 8, b: 2 }, { t: 590, side: 'w', m: 9, b: 2 }, { t: 650, side: 'e', m: 10, b: 2 }];
const MAIL = 410; // the mail boat that the fishermen tip over
// Sorties from the land gate up the road. After the fishermen have spoken, the Dutch come out at the guns instead (AGAIN seconds apart)
const SORTIES = [{ t: 130, m: 7 }, { t: 260, m: 9, b: 2 }, { t: 385, m: 11, b: 3 }], AGAIN = 90, ATGUNS = { m: 8, b: 2 };
const within = (u, d = 0) => u.x > FORT.x0 + 1 - d && u.y > FORT.y0 + 1 - d && u.x < FORT.x1 + d && u.y < FORT.y1 + d;
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const along = (g, u, line, fight = true) => { // by the way, point by point; each man remembers in leg how far he has come
  u.leg ??= 1; while (u.leg < line.length - 1 && far(u, tiles(line[u.leg])) < 3.2) { u.leg++; if (u.order && (u.order.t === 'amove' || u.order.t === 'move')) u.order = null; }
  if (!u.order) { const p = tiles(line[u.leg]); g.cmdMove([u], p.x + ((u.id % 3) - 1) * 0.7, p.y + (u.id % 2) * 0.7, fight); }
};

export const colachel = {
  places: { FORT, EAST, SOUTH, TRENCH, CAMP, RAJAH, VILLAGE, MAG, SEAGATE, within }, // for the practice players
  names: ['Travancore', 'Dutch Company'], flags: ['travancore', 'dutch'], nobuild: true, notrain: true, weather: 'monsoon', most: 90,
  land: bay.with({
    starts: [M.Camp, M.Fort], sights: [['campbales', 70.5, 75.5], ['campbales', 73.5, 50.5], ['campspears', 55.5, 44.5], ['campbales', 78.5, 38.5], ['campbales', 71.5, 82.5], ['pots', 43.5, 85.5], ['haystack', 40.5, 81.5], ['well', 56.5, 59.5], ['campfire', 44.5, 23.5], ['cart', 45.5, 19.5], ['campfire', 38.5, 13.5],
      ['gabions', 70.5, 48.5], ['gabions', 70.5, 51.5], ['gabions', 68.5, 72.5], ['gabions', 70.5, 72.5], ['gabions', 56.5, 47.5], ['gabions', 58.5, 47.5], ['fishnets', 40.5, 85.5], ['fishnets', 45.5, 81.5], ['fishnets', 39.5, 80.5]], // baskets of earth before the two batteries and the trench, on the side of the fort; nets drying in the village of the fishermen
    keep: (x, y) => (x > X0 - 7 && x < X1 + 8 && y > Y0 - 12 && y < Y1 + 8) || [M.Camp, M.Rajah, M.Village, M.Dunes, M.Mouth, M.EastBattery, M.SouthBattery].some(([a, b]) => Math.hypot(x - a, y - b) < 8),
  }),
  story: 'At Colachel, where the fishing boats lay, stood a Dutch fort of earth, brick and palm trunks. It had been built in a hurry: two corners fell down under the weight of their own guns, and the gate had no lock. Commander Rijtel held it with three hundred men. The Dutch had asked the fishermen to help, and at first nobody came. Now the monsoon was on the sea, and the big ships had gone. Maharaja Marthanda Varma came with his army. He had to close the beach, and to ask the fishermen what they had seen. One good shot could be worth a hundred soldiers.',
  hint: 'Close the beach, ask the fishermen which roof covers the powder, and aim the guns there.',
  truth: '<b>What happened at Colachel:</b> a Dutch letter says that the siege cost Travancore thousands of men. Rijtel was wounded on 2 August and died soon afterwards. On the 9th a shot hit the gunpowder that the Dutch had stored in the church, and their food burnt. In this game the powder lies under a roof of its own, and the church is never a target. On the 12th the Dutch signed. India remembers the 10th. They were promised a free march, and made prisoners. Books and paintings show the captain De Lannoy surrendering here. A historian of his name read the Dutch papers: he had deserted at Kanyakumari on 2 August, and himself called on the fort to give up. He served Travancore until he died in 1777. The rice boats and the marches out of the gate in this battle are invented. The mail boat is not: it was wrecked on the beach, and the Dutch blamed the fishermen. In local tales the fishermen set up oars on the beach to look like an army.',

  setup(g) {
    begin(g, { boat: 0, came: [], got: [], inside: [], landed: 0, sortie: 0, went: [], out: 0, more: 0, known: 0, fish: 0, heard: 0, roof: ROOF[g.difficulty], aimed: 0, blast: 0, white: 0, told: {} }); know(g, bay.open);
    clear(g, (e) => (e.x > FORT.x0 - 5 && e.x < FORT.x1 + 7 && e.y > FORT.y0 - 13 && e.y < FORT.y1 + 6) || [CAMP, RAJAH, DUNES, MOUTH, EAST, SOUTH].some((p) => far(e, p) < 7) || far(e, VILLAGE) < 3);
    ramparts(g, bay, 1); for (const e of g.ents) if (e.kind === 'building' && e.owner === 1) { calm(e); if (/^(wall|gate)/.test(e.type)) e.style = 9; } // earth and palm trunks: nobody storms it
    // inside: the long roof with the powder, the rice beside it, sheds for the soldiers, the commander's hut, and the church of the fishermen, which is nobody's target
    const roof = raise(g, 'powderhouse', 1, O + 63, O + 60); if (roof) { calm(roof); roof.maxHp = roof.hp = g.task.roof + 500; g.task.roofId = roof.id; }
    const rice = calm(raise(g, 'storehouse', 1, O + 63, O + 63)); if (rice) g.task.riceId = rice.id;
    for (const [x, y, k] of [[55, 61, ''], [58, 61, 2], [55, 64, 2], [59, 58, '']]) { const b = calm(raise(g, 'keralahouse' + k, 1, O + x, O + y)); if (b) b.style = 2; }
    const church = raise(g, 'fisherchurch', 1, O + 56, O + 68); if (church) { calm(church); church.style = 2; }
    for (const [x, y] of [[-4, -3], [1, -5], [4, -1], [-5, 2]]) calm(raise(g, 'camp', 0, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y));
    calm(raise(g, 'camp', 0, Math.round(RAJAH.x) - 2, Math.round(RAJAH.y) - 3));
    quarter(g, [[38, 80, 2, 2], [44, 84, 2, 1], [39, 87, 1, 1]]); // the fishing village: nobody fights there
    for (const b of g.ents) if (b.kind === 'building') b.seen = true; mapped(g);
    // the Dutch: guns on the two landward bastions and beside the gate (the two bastions towards the sea have fallen in), and men in the yard who come out when their turn comes
    for (const [x, y, dir] of [[53.5, 56.6, 6], [58.4, 56.6, 6], [52.6, 63.5, 4]]) { const [u] = put(g, 'stockadegun', 1, O + x, O + y); if (u) { u.dir = dir; u.firm = 1; u.bastion = 1; u.fled = true; } } // fled: behind the wall nothing reaches them
    for (const u of put(g, 'dutchmusket', 1, YARD.x - 1, YARD.y + 4, 10, 5)) { u.fled = true; u.yard = 1; }
    // Travancore: the army in the camp on the road from Iranyal, the Maharaja at his tent
    put(g, 'marthanda', 0, RAJAH.x, RAJAH.y + 1); put(g, 'nair', 0, RAJAH.x - 1, RAJAH.y + 3, 4, 4);
    put(g, 'ramayyan', 0, CAMP.x, CAMP.y + 2); put(g, 'nair', 0, CAMP.x - 4, CAMP.y + 4, 28, 7); put(g, 'nairarcher', 0, CAMP.x - 3, CAMP.y + 9, 16, 8); put(g, 'maravar', 0, CAMP.x + 6, CAMP.y + 3, 8, 4); put(g, 'travgun', 0, CAMP.x + 2, CAMP.y + 12, 4, 4);
    for (const u of mine(g, 0)) if (u.def.hero) { u.maxHp = Math.round(u.maxHp * (g.difficulty === 'easy' ? 1.5 : 1.2)); u.hp = u.maxHp; }
    g.events.push({ type: 'tour', places: [EAST, SOUTH, HEART, CAMP], stay: true });
  },

  judge(g) {
    tough(g, 1.04); mend(g);
    const T = g.task, lvl = g.difficulty, dt = g.time - (T.at ?? g.time); T.at = g.time; const K = hero(g, 'marthanda', 'Maharaja Marthanda Varma'), us = soldiers(g, 0), guns = us.filter((u) => u.type === 'travgun'), foes = soldiers(g, 1);
    const once = (key, text, at, bad) => { if (T.told[key]) return false; T.told[key] = 1; say(g, text, bad); if (at) ping(g, at); return true; }, end = (why, over) => { T.end = why; g.over = over; }, late = (why) => { T.lost ??= { why, at: g.time + WAIT }; }; // a lost day ends some seconds after its last message, so that it can be read
    if (T.lost && g.time > T.lost.at) return end(T.lost.why, 'defeat');
    const roof = g.byId.get(T.roofId), home = (u, to) => { if (far(u, to) < 3.5 || g.time > u.home + 40) leave(g, u); else if (!u.order || u.order.t !== 'move') g.cmdMove([u], to.x, to.y, false); };
    // ---- the end: white cloth
    if (T.white) { for (const u of mine(g, 1)) { u.fled = true; still(u); } if (g.time > T.white + 6) end('', 'victory'); return; }
    if (T.blast) { for (const u of mine(g, 1)) { u.fled = true; if (u.party || u.sortie) { u.home ??= g.time; home(u, u.party ? (u.side === 'e' ? DUNES : MOUTH) : YARD); } else still(u); } if (g.time > T.blast + 8) { T.white = g.time; say(g, 'White cloth over the gate. The guns fall silent.'); ping(g, GATE); } return; }
    if (!K) return end('king', 'defeat');
    for (const u of mine(g, 0, 'ramayyan')) if (u.fled) { if (!u.gone) { u.gone = g.time + 4; say(g, 'Ramayyan Dalawa is wounded and is led away.', true); } else if (g.time > u.gone) leave(g, u); }
    for (const u of us) if (u.hp < u.maxHp && !u.def.hero && u.type !== 'travgun' && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.01); // rest heals
    if (POSTS[lvl]) for (const u of us) { // on Easy and Standard a man remembers where he was sent, and goes back there when his fight is over: nobody stays under the guns of the bastions, or far from the battery he guards, only because he ran after somebody
      if (u.def.hero || u.type === 'travgun') continue; const o = u.order;
      if (o && o.t === 'move' && !o.auto && o.x !== undefined) u.place = [o.x, o.y];
      else if (u.place && (!o || o.t === 'wait') && Math.hypot(u.x - u.place[0], u.y - u.place[1]) > 5 && !foes.some((v) => !v.fled && far(v, u) < 7)) { g.cmdMove([u], u.place[0], u.place[1], false); once('place', 'The men go back to their place when a fight is over.'); }
    }
    if (POSTS[lvl]) for (const u of guns) { // on Easy and Standard a gun that stands in a battery stays there: an order that would take it out, a click on the long roof among them, is not followed. It aims by itself
      const bat = [EAST, SOUTH].find((p) => far(u, p) < 4.2), o = u.order; if (bat && !o) u.bat = bat;
      if (!u.bat) continue; const far2 = (x, y) => ![EAST, SOUTH].some((p) => Math.hypot(p.x - x, p.y - y) < 4.2);
      if (o && (o.t === 'move' || o.t === 'amove') && o.x !== undefined && far2(o.x, o.y)) { u.order = null; u.path = null; once('stay', 'The guns stay in their batteries. From there they reach the fort, and they aim by themselves.', u.bat); }
      else if (o && o.t === 'attack' && far(u, u.bat) > 4.2) { u.order = null; u.path = null; g.cmdMove([u], u.bat.x, u.bat.y, false); once('stay', 'The guns stay in their batteries. From there they reach the fort, and they aim by themselves.', u.bat); }
      else if (o && (o.t === 'move' || o.t === 'amove') && o.x !== undefined && !far2(o.x, o.y)) u.bat = [EAST, SOUTH].find((p) => Math.hypot(p.x - o.x, p.y - o.y) < 4.2);
    }
    for (const u of mine(g, 1)) { if (u.yard) still(u); if (u.bastion) { const t = us.filter((v) => far(v, u) < 8).sort((p, q) => far(p, u) - far(q, u))[0]; if (!t) u.order = null; else if (!u.order || u.order.id !== t.id) g.cmdAttack([u], t); } }

    // ---- the first minute
    if (g.time > 2) once('m1', 'The Dutch ships have sailed. Close the ring.', HEART);
    if (g.time > 9) once('m2', 'Two guns with soldiers to each battery on the beach. The others hold the trench before the land gate.', EAST) && ping(g, SOUTH);
    if (g.time > 20) once('m3', 'Keep away from the walls: the guns of the fort reach as far as the ditch.', GATE);
    if (g.time > 60) once('m4', 'Boats will bring rice and powder to the beach, and the Dutch will try the road to Padmanabhapuram. Neither may pass.');

    // ---- the beaches: boats with sailors and their guard
    const b = BOATS[T.boat];
    if (b && g.time > b.t) {
      T.boat++; const from = b.side === 'e' ? DUNES : MOUTH, men = [...put(g, 'dutchmusket', 1, from.x, from.y, lot(g, b.m), 4), ...put(g, 'dutchgrenadier', 1, from.x + 1, from.y + 2, b.b ? lot(g, b.b) : 0, 3)];
      for (const u of men) { u.party = T.boat; u.side = b.side; } T.came.push(men.length); for (const u of put(g, 'dutchsailor', 1, from.x + 2, from.y + (b.side === 'e' ? -2 : 2), 3, 3)) { u.party = T.boat; u.side = b.side; u.fled = true; u.chest = 1; }
      say(g, b.side === 'e' ? 'A boat at the dunes! Sailors with chests, and soldiers to guard them.' : 'A boat at the mouth of the stream! They are making for the sea gate.', true); ping(g, from);
    }
    if (!T.mail && g.time > MAIL) { T.mail = 1; say(g, 'A mail boat! The fishermen have let it run onto the beach.'); ping(g, MOUTH); }
    for (let k = 1; k <= T.boat; k++) {
      const guard = soldiers(g, 1).filter((u) => u.party === k), chests = mine(g, 1, 'dutchsailor').filter((u) => u.party === k && !u.home), line = BOATS[k - 1].side === 'e' ? EASTWAY : WESTWAY, from = BOATS[k - 1].side === 'e' ? DUNES : MOUTH;
      if (guard.length && guard.length <= T.came[k - 1] * BREAK) { for (const u of guard) { u.fled = true; u.home = g.time; u.order = null; } guard.length = 0; if (!T.got[k]) { say(g, 'The guard of the boat is beaten. The sailors run back to the water.'); ping(g, from); } }
      for (const u of guard) { if (far(u, SEAGATE) < 2.6) { leave(g, u); T.more++; T.inside[k] = 1; } else along(g, u, line); }
      for (const u of chests) {
        if (!guard.length && !T.inside[k] && !T.got[k]) { u.home = g.time; u.order = null; continue; }
        if (far(u, SEAGATE) < 2.6) { leave(g, u); if (!T.got[k]) { T.got[k] = 1; T.landed++; say(g, T.landed >= LIMIT[lvl] ? 'Another boat has landed its chests. The fort has all that it needs.' : 'Chests from a boat have reached the sea gate. The fort can hold out longer.', true); ping(g, SEAGATE); } continue; }
        if (us.some((v) => v.type !== 'travgun' && far(v, u) < 6.5) && guard.length) still(u); else along(g, u, line, false); // they wait behind their guard
      }
    }
    for (const u of mine(g, 1)) if (u.home && u.party) home(u, u.side === 'e' ? DUNES : MOUTH);
    if (T.landed >= LIMIT[lvl]) late('sea');

    // ---- the land gate: up the road, or at the guns
    const s = SORTIES[T.sortie], atGuns = T.known && g.time > T.next;
    if ((s && g.time > s.t && !T.known) || atGuns) {
      const row = atGuns ? ATGUNS : s, extra = Math.min(HELP, T.more); T.more -= extra; T.sortie++; if (atGuns) T.next = g.time + AGAIN;
      const men = [...put(g, 'dutchmusket', 1, YARD.x, YARD.y, lot(g, row.m) + extra, 4), ...put(g, 'dutchgrenadier', 1, YARD.x, YARD.y + 3, row.b ? lot(g, row.b) : 0, 3)]; for (const u of men) { u.sortie = T.sortie; u.guns = atGuns ? 1 : 0; } T.went[T.sortie] = men.length;
      say(g, atGuns ? 'The Dutch are coming out at the batteries. Guard the guns!' : T.sortie === 1 ? 'The land gate opens. Dutch soldiers are on the road to Padmanabhapuram!' : 'They are trying the road again, more of them this time.', true); ping(g, atGuns ? EAST : TRENCH);
    }
    for (let k = 1; k <= T.sortie; k++) {
      const body = soldiers(g, 1).filter((u) => u.sortie === k); if (!body.length) continue;
      if (body.length <= T.went[k] * BREAK) { for (const u of body) { u.fled = true; u.home = g.time; u.order = null; } say(g, 'The Dutch fall back into the fort.'); ping(g, GATE); continue; }
      for (const u of body) {
        if (u.guns) { const t = guns.filter((v) => far(v, u) < 9).sort((p, q) => far(p, u) - far(q, u))[0]; if (t && !us.some((v) => v.type !== 'travgun' && far(v, u) < 5)) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } else along(g, u, GUNWAY); continue; }
        if (far(u, CAMP) < 4.5) { leave(g, u); T.out++; once('out', 'Dutch soldiers are through the ring and on the road.', CAMP, true); if (T.out >= OUT[lvl] - 3) once('nearly', 'If a few more get through, the road to Padmanabhapuram is open.', TRENCH, true); } else along(g, u, ROAD);
      }
    }
    for (const u of mine(g, 1)) if (u.home && u.sortie) home(u, far(u, GATE) < 4 || within(u) ? YARD : GATE);
    if (T.out >= OUT[lvl]) { once('road', 'Too many Dutch soldiers are through. The road to Padmanabhapuram is open.', CAMP, true); late('road'); }

    // ---- the fishermen
    if (!T.fish && g.time > FISH) { T.fish = g.time; for (const u of put(g, 'fisherman', 0, VILLAGE.x + 3, VILLAGE.y + 0.5)) { u.fled = true; T.fisher = u.id; } say(g, 'A fisherman wants to speak to the Maharaja.'); ping(g, VILLAGE); }
    const F = g.byId.get(T.fisher); if (F && !F.dead) still(F);
    if (T.fish && !T.known && far(K, VILLAGE) < 4.5) { T.heard += dt; if (T.heard >= 3) { T.known = g.time; T.next = g.time + FIRST[lvl]; say(g, 'The fisherman tells what he has seen: the powder lies under the long roof, beside the rice.'); ping(g, MAG); if (roof) roof.fled = false; } } else if (!T.known) T.heard = 0;
    if (T.known && g.time > T.known + 6) once('church', 'The church inside the fort belongs to the fishermen. No gun may point at it.', CHURCH);
    if (T.known && g.time > T.known + 20) once('toguns', 'The Dutch will come out at the guns now. The men of the trench are needed at the batteries.', EAST, true);
    if (T.known && g.time > T.known + 12) once('aim', 'The guns in the batteries are aiming at the long roof. Keep them firing.', MAG);

    // ---- the long roof: only the guns count, and each gun only for what one gun can do
    if (T.known) {
      const gone = !roof || roof.dead, aimed = gone ? [] : guns.filter((u) => u.order && u.order.t === 'attack' && u.order.id === roof.id && far(u, MAG) < 16.6); T.aimed = aimed.length; T.farGuns = guns.filter((u) => far(u, MAG) >= 16.6).length; T.pressed = guns.filter((u) => !aimed.includes(u) && far(u, MAG) < 16.6 && foes.some((v) => far(v, u) < 7)).length;
      if (!gone) for (const u of guns) if (!u.order && far(u, MAG) < 19 && !foes.some((v) => far(v, u) < 7)) g.cmdAttack([u], roof);
      T.allow = Math.min(240, (T.allow || 0) + aimed.length * RATE * dt); const hit = gone ? T.roof : Math.min(Math.max(0, T.roof + 500 - roof.hp), T.allow); T.allow -= hit; T.roof = Math.max(0, T.roof - hit); if (!gone) roof.hp = T.roof + 500; // the picture stands until the mission says it falls
      if (T.roof <= 0) {
        T.blast = g.time; say(g, 'A hit! The powder is burning, and the rice with it.'); ping(g, MAG); const rice = g.byId.get(T.riceId); if (rice && !rice.dead) g.kill(rice); if (!gone) g.kill(roof);
        for (const u of mine(g, 1)) if (!u.chest && !u.def.hero && far(u, MAG) < 4.5) { u.hp -= u.maxHp * 0.5; if (u.hp <= 0) g.kill(u); } // soldiers beside it are thrown down; the church stands far from it
        return;
      }
    }
    for (const u of guns) u.wasIn = [EAST, SOUTH].some((p) => far(u, p) < 5) ? 1 : 0; const inNow = guns.filter((u) => u.wasIn).length; if (guns.length < (T.hadGuns ?? guns.length) && inNow >= (T.hadIn ?? inNow)) T.strayed = (T.strayed || 0) + 1; T.hadIn = inNow; // a gun that is lost outside the batteries is counted
    if (!guns.length) late('guns');
    if (guns.length === 1 && guns.length < T.hadGuns) once('lastgun', 'Only one gun is left. Without guns nobody can hit the long roof.', guns[0], true); T.hadGuns = guns.length;
    if (us.length - guns.length < THIN) once('thin', 'The ring is thin. Draw the men together at the guns.', guns[0], true);
    if (us.length - guns.length < LAST) late('few');
    if (g.time > SHIPS - 90) once('ships', 'Sails far out. The big ships of the Company are coming back.', SEAGATE, true);
    if (g.time > SHIPS) return end('ships', 'defeat');
  },

  rings(g) {
    const T = g.task, out = [];
    if (T.white || T.blast) return out;
    if (g.time < 150 || T.farGuns) out.push({ ...EAST, r: 3.5 }, { ...SOUTH, r: 3.5 }); if (g.time < 150) out.push({ ...TRENCH, r: 4.5 });
    if (T.fish && !T.known) out.push({ ...VILLAGE, r: 4.5 });
    if (T.known) out.push({ ...MAG, r: 2.2 });
    return out;
  },
  tasks(g) {
    const T = g.task, lvl = g.difficulty, K = mine(g, 0, 'marthanda')[0], b = BOATS[T.boat], s = SORTIES[T.sortie], out = [];
    out.push(T.known ? { text: `Make the fort give up: ${T.aimed} guns are firing at the long roof${T.farGuns ? `, ${T.farGuns} too far away (bring them into a battery)` : ''}${T.pressed ? `, ${T.pressed} silent with enemies beside them` : ''}`, bar: 1 - T.roof / ROOF[lvl], bad: !T.aimed } : T.fish ? 'Make the fort give up: bring Maharaja Marthanda Varma to the fisherman in the village' : 'Make the fort give up: hold the ring until the fishermen speak');
    out.push({ text: `Let no supplies land from the sea: ${T.landed} of ${LIMIT[lvl]} boats have landed${b ? `. Next boat at the ${b.side === 'e' ? 'dunes' : 'stream'} in ${clock(Math.max(0, b.t - g.time))}` : ''}`, bad: T.landed >= LIMIT[lvl] - 1 && T.landed > 0 });
    out.push({ text: `Keep the Dutch from marching on Padmanabhapuram: ${T.out} of ${OUT[lvl]} are through${!T.known && s ? `. The gate opens in ${clock(Math.max(0, s.t - g.time))}` : ''}`, bad: T.out >= OUT[lvl] - 3 && T.out > 0 });
    out.push({ text: `Maharaja Marthanda Varma${health(K)}`, bar: K ? K.hp / K.maxHp : 0 });
    return out;
  },
  risks: (g) => [alive('Maharaja Marthanda Varma', mine(g, 0, 'marthanda')[0]), until('Ships', SHIPS - g.time)],

  ending(g) {
    if (g.over === 'victory') return ['The fort gives up', 'The fort had given up. The fishermen were putting their boats out again.'];
    const T = g.task, lost = { guns: T.strayed ? 'The guns left their batteries and were lost under the walls of the fort. Leave them in the batteries: from there they reach the long roof.' : 'The guns were taken in their batteries. Keep soldiers beside every gun, and bring the men of the trench there when the Dutch come out at them.', sea: 'Too many boats landed their chests. Keep soldiers at both batteries on the beach, and beat the guard of every boat.', road: 'Too many Dutch soldiers passed the trench. Keep men at the trench before the land gate until the fishermen have spoken.', ships: T.known ? 'The long roof stood too long. Keep every gun in its battery and firing.' : 'The fishermen were never heard. Bring the Maharaja to the fisherman in the village as soon as he asks.', few: 'Too many men fell. Keep away from the walls, and fight at the batteries and the trench.', king: 'The Maharaja stood too near the fighting. Keep him behind the men.' }[T.end] || 'The fort of Colachel still stood. Close the beach first, then look for the right roof.';
    return [{ king: 'Maharaja Marthanda Varma is wounded and carried away', sea: 'Help has reached the fort from the sea', road: 'The Dutch are on the road to Padmanabhapuram', guns: 'The guns are lost', ships: 'The big ships are back', few: 'Too few are left' }[T.end] || 'The fort still stands', lost];
  },
};
