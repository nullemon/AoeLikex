// Maharaja Marthanda Varma, The Lost Winter: Kollam and Varkala, November 1739 to February 1740. Texts: docs/writing/marthanda.json (they are spoken: whoever changes one must have it recorded again).
// Facts and sources: docs/campaigns.md, "Marthanda Varma"; the ground: docs/places/varkala.md.
// One army, two borders. The Dutch Company with Kollam and Kayamkulam comes at the wooden fort from the north and by the inland road; the horsemen of Chanda Sahib come over the southern border in three bodies.
// Half the men must go south, beat each body at the border post and be back before the great attack. The powder of the fort is a load that can be led about: grenades must not fall near it.
// When it blows up the guns are silent, the fence beside it is gone, Kollam's men stay, and the Company sends the soldiers it had kept back (RESERVE): a careless player loses about every second game.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, leave, alive, until } from './kit.js';
import { far, know, mapped, ping, calm, near } from './pratap_land.js';
import { begin, tiles, ramparts, quarter, tough } from './shivaji_land.js';
import coast from '../lands/varkala.js';

const M = coast.marks, [X0, Y0] = coast.plan.wall[0], [X1, Y1] = coast.plan.wall[2], FORT = { x0: O + X0, y0: O + Y0, x1: O + X1, y1: O + Y1 };
const HEART = tiles([67.5, 54.5]), NGATE = tiles([68.5, 61]), SGATE = tiles([69.5, 47]), FORWARD = tiles(M.Forward), DUTCH = tiles(M.DutchCamp), KOLLAM = tiles(M.KollamCamp), POST = tiles([81, 13]), RIDERS = tiles(M.Riders), POWDER = tiles([71.5, 51.5]), HOUSE = tiles([64, 51]);
const NORTH = [M.DutchCamp, M.Edava, [60, 71.8], [66.6, 66.6], [68.5, 63.5], [67.5, 54.5]], INLAND = [M.KollamCamp, [27.4, 46.4], M.Ferry, [54.5, 39.9], [66, 43], [69.5, 45], [67.5, 54.5]]; // the upper road to the north gate; the inland road to the south gate
const FORCE = { easy: 0.7, standard: 0.9, hard: 1.08 }, lot = (g, n) => (n ? Math.max(1, Math.round(n * FORCE[g.difficulty])) : 0);
const STAND = { easy: 1, standard: 1, hard: 0 }, WAVER = 0.45, THROW = 6.5, FUSE = 4, ALONE = { easy: 55, standard: 40, hard: 32 }, GONE = 25, RESERVE = { n: 14, after: 20 }; // how far a grenade flies, and how long they need near the powder; seconds the riders may have the border post to themselves; seconds the fort may be without a defender
// What comes at the fort. t: second; n: by the upper road, s: by the inland road. k: Nairs of Kollam and Kayamkulam, m: soldiers of the Company, b: grenadiers, a: archers, gun, hackert
const ATTACKS = [
  { t: 46, n: { k: 10 }, say: 'Kollam’s men are on the upper road. They are coming for the north gate.' },
  { t: 135, n: { m: 5, k: 7 }, say: 'Soldiers of the Company with muskets, on the upper road!' },
  { t: 225, n: { m: 6, k: 5 }, s: { k: 7, b: 2 }, say: 'Men of Kayamkulam on the inland road. They want the south gate.' },
  { t: 320, n: { m: 8, k: 6 }, s: { k: 8, b: 3 }, say: 'They are coming again, from both sides.' },
  { t: 460, n: { hackert: 1, m: 15, k: 8, gun: 2 }, s: { k: 14, a: 6, b: 3 }, say: 'Captain Hackert is bringing everybody he has, and guns with them!' },
];
const BODIES = [{ t: 95, n: 8 }, { t: 205, n: 10 }, { t: 315, n: 12 }]; // the horsemen of Chanda Sahib
const KIND = { k: 'kollamnair', m: 'dutchmusket', b: 'dutchgrenadier', a: 'archer', gun: 'dutchgun', hackert: 'hackert' };
const within = (u, d = 0) => u.x > FORT.x0 + 1 - d && u.y > FORT.y0 + 1 - d && u.x < FORT.x1 + d && u.y < FORT.y1 + d;
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const along = (g, u, line) => { // by the road, fighting whoever is met; at its end into the fort, through the fence if it must be
  u.leg ??= 1; while (u.leg < line.length - 1 && far(u, tiles(line[u.leg])) < 4) { u.leg++; if (u.order && u.order.t === 'amove') u.order = null; }
  if (!u.order) { const p = tiles(line[u.leg]); g.cmdMove([u], p.x + (u.id % 3) - 1, p.y + (u.id % 2), true); }
};

export const varkala = {
  places: { FORT, HEART, NGATE, SGATE, FORWARD, POST, RIDERS, POWDER, within, THROW }, // for the practice players
  names: ['Travancore', 'Dutch Company'], flags: ['travancore', 'dutch'], nobuild: true, notrain: true, weather: 'fair', most: 90,
  land: coast.with({
    starts: [M.Stockade, M.DutchCamp], sights: [['well', 65.5, 57.5], ['haystack', 75.5, 55.5], ['pots', 64.5, 50.5], ['cart', 83.5, 15.5], ['haystack', 79.5, 9.5], ['well', 87.5, 38.5], ['cart', 50.5, 82.5], ['campfire', 30.5, 86.5], ['campfire', 16.5, 59.5]],
    keep: (x, y) => (x > X0 - 6 && x < X1 + 6 && y > Y0 - 6 && y < Y1 + 7) || [M.DutchCamp, M.KollamCamp, M.Forward, [81, 13], M.Riders].some(([a, b]) => Math.hypot(x - a, y - b) < 9) || Math.hypot(x - M.Temple[0], y - M.Temple[1]) < 6 || Math.hypot(x - M.Papanasam[0], y - M.Papanasam[1]) < 6,
    grow(x, y, rnd) { const it = coast.grow.call(this, x, y, rnd); return Math.hypot(x - M.Temple[0], y - M.Temple[1]) < 4.6 ? 'tree' : it; }, // the Janardana temple: a grove closes its ground, so that no soldier of either side walks or fights on it
  }),
  story: 'The Dutch bought pepper on this coast and wanted to say what it cost. <b>Maharaja Marthanda Varma</b>, ruler of Travancore, stood in their way. He no longer listened to them, and he had taken the lands of small rulers who sold to them. Their governor threatened to invade Travancore. The Maharaja answered that he was thinking of invading Europe himself. Now Dutch soldiers were marching from Kollam, with the armies of Kollam and Kayamkulam beside them. And word came that the horsemen of Chanda Sahib were at his southern border. He had one army, and he had to divide it well.',
  hint: 'Hold the wooden fort at Varkala with half the men while the others ride south and come back.',
  truth: '<b>What happened that winter:</b> it went badly. On 12 November 1739 a hand grenade blew up the powder store near Kollam, and the Travancore army fled. It dug in on the hill of Varkala, but Chanda Sahib was coming in the south, and by 22 December the hill was given up without a fight. The battle for the fort is ours. In February 1740 the Dutch forced the river at Attingal, but not the palace behind it. A Dutch diary says that of Kollam’s 8,000 men fewer than 800 stayed. Then the Dutch waited for more soldiers, and few came. His neighbours had reason to fear the Maharaja: he had put to death many great nobles, forty-two by one account.',
  setup(g) {
    begin(g, { rode: [], came: [], wave: 0, body: 0, beaten: 0, south: 0, alone: 0, gone: 0, fuse: 0, blown: 0, back: 0, told: {} }); know(g, coast.open);
    clear(g, (e) => (e.x > FORT.x0 - 4 && e.x < FORT.x1 + 5 && e.y > FORT.y0 - 4 && e.y < FORT.y1 + 5) || far(e, FORWARD) < 7 || far(e, DUTCH) < 9 || far(e, KOLLAM) < 8 || far(e, POST) < 8 || far(e, RIDERS) < 6);
    ramparts(g, coast, 0); for (const e of g.ents) if (e.kind === 'building' && e.owner === 0) { if (e.type === 'wall') { e.style = 9; e.maxHp = e.hp = 300; } else { e.style = 9; e.maxHp = e.hp = 1000; } } // a fence of palm trunks with sand and stones between them
    for (const [type, x, y] of [['keralahouse', 61, 49], ['keralahouse2', 61, 52], ['keralahouse', 61, 55], ['keralahouse2', 61, 58], ['storehouse', 73, 51]]) { const b = calm(raise(g, type, 0, O + x, O + y)); if (b) b.style = 2; }
    for (const [x, y] of [[-6, -4], [-2, -7], [-7, 0]]) calm(raise(g, 'camp', 0, Math.round(POST.x) + x, Math.round(POST.y) + y));
    for (const [x, y] of [[-4, -3], [0, -5], [3, -1], [-5, 2], [0, 3]]) calm(raise(g, 'camp', 1, Math.round(DUTCH.x) + x, Math.round(DUTCH.y) + y));
    for (const [x, y] of [[-4, -2], [0, -4], [-3, 3], [2, 2]]) calm(raise(g, 'camp', 1, Math.round(KOLLAM.x) + x, Math.round(KOLLAM.y) + y));
    quarter(g, [[46, 83, 2, 2], [51, 86, 2, 1], [84, 34, 2, 2], [88, 38, 1, 2]]); // Edava and the village among the palms: nobody fights there
    for (const b of g.ents) if (b.kind === 'building') b.seen = true; mapped(g);
    // in the fort: the Maharaja, a guard, the guns and the powder
    put(g, 'marthanda', 0, HOUSE.x + 3, HOUSE.y + 3); put(g, 'nair', 0, HOUSE.x + 3, HOUSE.y + 5, 6, 6); put(g, 'nairarcher', 0, NGATE.x - 1, NGATE.y - 3, 6, 6);
    for (const [x, y, dir] of [[64.5, 59.5, 2], [73.5, 59.5, 2], [65.5, 48.6, 6], [74.5, 48.6, 6]]) { const [u] = put(g, 'stockadegun', 0, O + x, O + y); if (u) { u.dir = dir; u.post = { x: u.x, y: u.y }; } }
    put(g, 'powderload', 0, POWDER.x, POWDER.y); g.task.powder = 1; // it can be led about: keep it from grenades, and from the enemy's hands
    // the army, coming back from Kollam
    put(g, 'ramayyan', 0, FORWARD.x, FORWARD.y - 2); put(g, 'nair', 0, FORWARD.x - 3, FORWARD.y, 28, 7); put(g, 'nairarcher', 0, FORWARD.x - 3, FORWARD.y + 6, 12, 6); put(g, 'maravar', 0, FORWARD.x + 7, FORWARD.y - 2, 10, 5);
    for (const u of mine(g, 0)) if (u.def.hero) { u.maxHp = Math.round(u.maxHp * (g.difficulty === 'easy' ? 1.5 : 1.2)); u.hp = u.maxHp; }
    g.task.n = soldiers(g, 0).length;
  },

  judge(g) {
    tough(g, 1.02); mend(g);
    const T = g.task, lvl = g.difficulty, dt = g.time - (T.at ?? g.time); T.at = g.time; const K = hero(g, 'marthanda', 'Maharaja Marthanda Varma'), us = soldiers(g, 0).filter((u) => u.type !== 'powderload'), foes = soldiers(g, 1), P = mine(g, 0, 'powderload')[0];
    const once = (key, text, at, bad) => { if (T.told[key]) return false; T.told[key] = 1; say(g, text, bad); if (at) ping(g, at); return true; }, end = (why, over) => { T.end = why; g.over = over; };
    if (!K) return end('king', 'defeat');
    for (const u of mine(g, 0, 'ramayyan')) if (u.fled) { if (!u.gone) { u.gone = g.time + 4; say(g, 'Ramayyan Dalawa is wounded and is led away.', true); } else if (g.time > u.gone) leave(g, u); }
    for (const u of us) if (u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * (within(u) ? 0.014 : 0.006)); // rest heals, behind the fence sooner
    for (const u of mine(g, 0, 'stockadegun')) { if (u.order && u.order.t !== 'attack') u.order = null; if (T.blown) u.cooldown = Math.max(u.cooldown, 2); } // the guns stay where they are; without powder they are silent

    // ---- the first minute
    if (g.time > 2) once('m1', 'The powder store near Kollam has blown up! The army falls back.', FORWARD, true);
    if (g.time > 9) once('m2', 'Fall back to Varkala. The wooden fort must hold.', HEART);
    if (g.time > 30) once('m3', 'A rider from the south: Chanda Sahib is over the border.', POST, true);
    if (g.time > 39) once('m4', 'Half the army goes south. The other half stays here.', POST);
    if (g.time > 56) once('m4b', 'Three bodies of horsemen will come over the border, one after another. Beat each at the post, then come back.');

    // ---- the south: three bodies of horsemen, each rides for the border post
    const b = BODIES[T.body];
    if (b && g.time > b.t) { T.body++; const men = put(g, 'carnatichorse', 1, RIDERS.x, RIDERS.y, lot(g, b.n), 4); for (const u of men) u.rider = T.body; T.rode.push(men.length); ping(g, POST); say(g, T.body === 1 ? 'Horsemen of Chanda Sahib are riding for the border post!' : T.body === 2 ? 'A second body of horsemen is over the border.' : 'The third body of horsemen, the strongest. After these there are no more.', true); }
    const riders = soldiers(g, 1).filter((u) => u.rider);
    for (const u of riders) {
      if (u.fled) continue;
      const t = us.filter((v) => far(v, u) < 11 && far(v, POST) < 24).sort((p, q) => far(p, u) - far(q, u))[0];
      if (t) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } else if (far(u, POST) > 3.5) { if (!u.order || u.order.t !== 'move') g.cmdMove([u], POST.x + (u.id % 5) - 2, POST.y + (u.id % 3) - 1, false); } else still(u);
    }
    for (const u of us) if (!u.south && far(u, POST) < 16 && u.type !== 'stockadegun') u.south = 1; // those who went
    for (let k = 1; k <= T.body; k++) { const body = riders.filter((u) => u.rider === k); if (body.length && body.length <= T.rode[k - 1] * 0.3) for (const u of body) { u.fled = true; u.home = g.time; u.rider = 0; u.order = null; } } // the last of a body ride home
    for (const u of mine(g, 1)) if (u.home) { const to = u.type === 'carnatichorse' ? RIDERS : u.side === 's' || u.from === 's' ? KOLLAM : DUTCH; if (far(u, to) < 6 || g.time > u.home + 45) leave(g, u); else if (!u.order || u.order.t !== 'move') g.cmdMove([u], to.x, to.y, false); }
    if (T.body > T.beaten && !riders.some((u) => !u.fled)) { T.beaten = T.body; if (T.beaten < BODIES.length) say(g, T.beaten === 1 ? 'The first body rides back over the border. Two more will come.' : 'The second body is beaten. One more will come.'); }
    if (!T.south && T.beaten === BODIES.length) { T.south = g.time; say(g, 'The horsemen of Chanda Sahib are riding home. Now the men are needed at Varkala, and quickly.'); ping(g, SGATE); }
    if (b && g.time > b.t - 25 && !us.some((u) => far(u, POST) < 20)) once('nobody' + T.body, 'Nobody stands at the border post, and the horsemen are near. Send men south now.', POST, true); // said before they come, so that there is time to go
    const own = us.some((u) => far(u, POST) < 8), theirs = riders.some((u) => far(u, POST) < 8); T.alone = theirs && !own ? T.alone + dt : Math.max(0, T.alone - dt * 2);
    if (theirs && !own) once('alone' + T.body, 'The horsemen have the border post to themselves. The south is open!', POST, true);
    if (T.alone >= ALONE[lvl]) return end('south', 'defeat');

    // ---- the north: the Company, Kollam and Kayamkulam
    const w = ATTACKS[T.wave];
    if (w && g.time > w.t) {
      T.wave++; for (const [side, from, row] of [['n', DUTCH, w.n], ['s', KOLLAM, w.s]]) { let k = 0; for (const [key, n] of Object.entries(row || {})) { const at = key === 'gun' ? tiles([55, 78]) : from; for (const u of put(g, KIND[key], 1, at.x + 4, at.y - 4 + k * 2, key === 'hackert' ? 1 : key === 'gun' ? n : lot(g, n), 5)) { u.side = side; u.wave = T.wave; } k++; } }
      say(g, w.say, true); ping(g, DUTCH); if (w.s) ping(g, KOLLAM); if (T.wave === ATTACKS.length) T.first = soldiers(g, 1).filter((u) => u.wave === T.wave && u.type.startsWith('dutch')).length;
    }
    if (w && g.time > w.t) T.came.push(soldiers(g, 1).filter((u) => u.wave === T.wave && (u.type === 'kollamnair' || u.type === 'archer')).length);
    for (let k = 1; k <= T.wave; k++) { // Kollam's and Kayamkulam's men do not stay to the last: when more than half of a body are down, the others go home
      const body = soldiers(g, 1).filter((u) => u.wave === k && (u.type === 'kollamnair' || u.type === 'archer')); if (!body.length || body.length > T.came[k - 1] * (T.blown ? 0.15 : WAVER)) continue; // once they have seen the powder of the fort go up, they stay
      for (const u of body) { u.fled = true; u.home = g.time; u.from = u.side; u.side = null; u.order = null; } say(g, k === ATTACKS.length ? 'The men of Kollam and Kayamkulam are leaving the Company alone.' : 'The men of Kollam have had enough for today. They are going home.'); ping(g, body[0]);
    }
    const storm = soldiers(g, 1).filter((u) => u.side), bombs = storm.filter((u) => u.type === 'dutchgrenadier');
    if (STAND[lvl]) { // the men behind the fence need no order for each attack: whoever stands idle inside goes for the nearest enemy at a gate (not on Hard)
      const at = storm.filter((v) => !v.fled && (far(v, NGATE) < 13 || far(v, SGATE) < 13 || within(v)));
      if (at.length) { once('stand', 'The men behind the fence go to the gate that is attacked.'); for (const u of us) if (within(u, 1) && u.type !== 'stockadegun' && !u.def.hero && (!u.order || u.order.auto || u.order.t === 'wait')) { const t = at.reduce((b, v) => (far(u, v) < far(u, b) ? v : b)); if (far(u, t) < 20) { u.stood ??= [u.x, u.y]; g.cmdAttack([u], t); } } }
      else for (const u of us) if (u.stood && (!u.order || u.order.auto || u.order.t === 'wait')) { if (!within(u, -1)) g.cmdMove([u], u.stood[0], u.stood[1], false); u.stood = null; } // and back behind the fence when the gate is free again
    }
    for (const u of storm) {
      if (u.fled) continue;
      if (u.type === 'dutchgrenadier' && P && !T.blown && !within(u)) { // to the fence, as near to the powder as he can get
        const to = { x: Math.max(FORT.x0 + 1, Math.min(FORT.x1, P.x)), y: u.side === 's' ? FORT.y0 - 1.3 : FORT.y1 + 2.3 };
        if (far(u, P) < THROW) still(u); else if (u.leg >= (u.side === 's' ? 5 : 4)) { if (far(u, to) > 1.2 && (!u.order || u.order.t !== 'move')) g.cmdMove([u], to.x, to.y, false); } else along(g, u, u.side === 's' ? INLAND : NORTH);
        continue;
      }
      if (u.type === 'dutchgun') { const p = tiles([67.5, 68.5]); if (far(u, p) > 2.5 && !foesNear(g, u)) { if (!u.order) g.cmdMove([u], p.x + (u.id % 2) * 3 - 1.5, p.y, false); continue; } if (!u.order) { const gate = g.ents.find((e) => !e.dead && e.kind === 'building' && e.owner === 0 && e.def.door && far(e, NGATE) < 4) || g.ents.filter((e) => !e.dead && e.type === 'wall' && e.owner === 0 && far(e, u) < 9.5).sort((a, c) => far(a, u) - far(c, u))[0]; if (gate) g.cmdAttack([u], gate); } continue; }
      along(g, u, u.side === 's' ? INLAND : NORTH);
    }
    // grenades and the powder
    if (bombs.some((u) => far(u, HEART) < 22)) once('m5', 'The Dutch are throwing grenades at the fence. Keep the powder away!', P || POWDER, true);
    if (P && !T.blown) {
      const close = bombs.filter((u) => far(u, P) < THROW).length; T.fuse = close ? T.fuse + dt : Math.max(0, T.fuse - dt);
      if (T.fuse >= FUSE) {
        T.blown = g.time; ping(g, P); say(g, 'A grenade has fallen into the powder! The guns are silent, and the fence beside it is gone.', true); say(g, 'Kollam’s men see the smoke and take heart.', true);
        for (const u of [...us, ...foes]) if (!u.def.hero && (far(u, P) < 5.5 || (u.owner === 0 && within(u)))) { u.hp -= u.maxHp * (far(u, P) < 5.5 ? 0.6 : 0.3); u.lastHit = g.time; if (u.hp <= 0) g.kill(u); } // whoever stands near is thrown down, and everybody in the fort is shaken
        for (const e of g.ents) if (!e.dead && e.kind === 'building' && e.owner === 0 && e.type === 'wall' && far(e, P) < 7) g.kill(e); // and the fence beside it lies open
        T.powder = 0; leave(g, P);
      }
    }
    if (T.blown && !T.reserve && g.time > T.blown + RESERVE.after) { // without its guns the fort looks weak: the Company sends the men it had kept back
      T.reserve = g.time; for (const u of put(g, 'dutchmusket', 1, DUTCH.x + 4, DUTCH.y - 2, lot(g, RESERVE.n), 5)) { u.side = 'n'; u.wave = ATTACKS.length; } if (T.first) T.first += lot(g, RESERVE.n);
      say(g, 'The Company has seen the smoke over the fort. It sends the soldiers it had kept back.', true); ping(g, DUTCH);
    }
    if (!P && T.powder && !T.blown) { T.blown = g.time; T.powder = 0; say(g, 'The enemy has taken the powder. The guns of the fort are silent.', true); ping(g, HEART); }
    // the half that comes back
    const south = us.filter((u) => u.south && !within(u, 3));
    if (T.south && !T.back) { if (south.some((u) => far(u, SGATE) < 26)) once('m6', 'Dust in the south: the men are coming back from the border.', SGATE); if (us.filter((u) => u.south && far(u, SGATE) < 8).length >= Math.min(6, us.filter((u) => u.south).length)) { T.back = g.time; once('m7', 'The men from the south are back at the gate.', SGATE); } }

    // ---- is the fort still ours?
    const inside = us.filter((u) => within(u) && u.type !== 'stockadegun' && u !== K).length, theirsIn = storm.filter((u) => within(u) && !u.fled).length; T.in = inside; T.foesIn = theirsIn;
    if (g.time > 40 && inside < 6 && !T.off) once('empty', 'The wooden fort is almost empty. Without men behind the fence it is lost.', HEART, true);
    T.gone = theirsIn && !inside ? T.gone + dt : 0; if (theirsIn) once('in', 'The enemy is inside the fence!', HEART, true);
    if (T.gone >= GONE) return end('fort', 'defeat');
    if (us.filter((u) => u.type !== 'stockadegun').length < 8) return end('few', 'defeat');
    // beaten bodies go home; the last one decides
    const H = mine(g, 1, 'hackert')[0]; if (H && H.fled) { once('hackert', 'Captain Hackert is wounded. His soldiers take him back to the camp.', H); if (far(H, DUTCH) < 6) leave(g, H); else if (!H.order || H.order.t !== 'move') g.cmdMove([H], DUTCH.x, DUTCH.y, false); }
    const last = storm.filter((u) => u.wave === ATTACKS.length && !u.fled && u.type.startsWith('dutch')), first = T.first || 17;
    if (T.wave === ATTACKS.length && g.time > ATTACKS[ATTACKS.length - 1].t + 20 && !T.off && (last.length <= first * 0.25 || ((!H || H.fled) && last.length <= first * 0.5))) {
      T.off = g.time; for (const u of storm) { u.fled = true; u.home = g.time; u.from = u.side; u.side = null; u.order = null; } say(g, 'The soldiers of the Company are falling back to their camp.');
    }
    if (T.off && g.time > T.off + 6) { if (T.south) return end('held', 'victory'); once('nearly', 'The fort has held. Now only the south is open.'); }
    if (T.wave === ATTACKS.length && !storm.some((u) => !u.fled) && T.south) return end('held', 'victory');
  },

  rings(g) {
    const T = g.task, out = [], P = mine(g, 0, 'powderload')[0];
    if (!T.south) out.push({ ...POST, r: 8, bad: T.alone > 0 }); else if (!T.back) out.push({ ...SGATE, r: 5 });
    if (P && !T.blown && soldiers(g, 1).some((u) => u.type === 'dutchgrenadier')) out.push({ x: P.x, y: P.y, r: THROW, bad: T.fuse > 0 });
    if (g.time < 60) out.push({ ...HEART, r: 7 });
    return out;
  },
  tasks(g) {
    const T = g.task, K = mine(g, 0, 'marthanda')[0], next = ATTACKS[T.wave], b = BODIES[T.body], out = [];
    out.push({ text: `Hold the wooden fort of Varkala: ${T.in || 0} of your men inside${T.foesIn ? `, ${T.foesIn} of theirs` : ''}`, bad: !!T.foesIn && T.foesIn >= (T.in || 0) });
    out.push(next ? `Attack ${T.wave + 1} of ${ATTACKS.length} on the fort in ${clock(Math.max(0, next.t - g.time))}` : 'The last attack on the fort');
    if (!T.south) { out.push({ text: `Drive Chanda Sahib’s riders from the south and return: ${T.beaten} of ${BODIES.length} bodies beaten`, bar: T.beaten / BODIES.length }); if (b && T.beaten === T.body) out.push(`The next horsemen reach the border post in ${clock(Math.max(0, b.t + 4 - g.time))}`); }
    else out.push(T.back ? 'The riders are driven off, and your men are back' : { text: 'Drive Chanda Sahib’s riders from the south and return: now back to the fort!', bar: 1 });
    out.push(T.alone > 0 ? { text: `Lose neither border: the post is theirs in ${clock(Math.max(0, ALONE[g.difficulty] - T.alone))}`, bad: true } : T.gone > 0 ? { text: `Lose neither border: the fort is theirs in ${clock(Math.max(0, GONE - T.gone))}`, bad: true } : 'Lose neither border');
    if (T.fuse > 0 && !T.blown) out.push({ text: 'Grenades near the powder!', bar: T.fuse / FUSE, bad: true }); if (T.blown) out.push({ text: 'The powder is gone. The guns are silent', bad: true });
    out.push({ text: `Maharaja Marthanda Varma${health(K)}`, bar: K ? K.hp / K.maxHp : 0 });
    return out;
  },
  risks: (g) => { const T = g.task, b = BODIES[T.body]; return [alive('Maharaja Marthanda Varma', mine(g, 0, 'marthanda')[0]), !T.south && b && until('Horsemen', b.t - g.time)]; },

  ending(g) {
    if (g.over === 'victory') return ['Both borders hold', 'Both borders had held with one army. Now the Dutch had to wait for ships, and Travancore could breathe.'];
    const T = g.task, lost = { fort: T.blown ? 'The powder blew up, and without it the fence could not be held. Keep the grenadiers away from the powder.' : 'Too few men stood behind the fence when the gates were attacked. Leave about half the army in the wooden fort.', south: 'The south was left alone too long. Send men to the southern post before the horsemen come, and keep them there until the riders are driven off.', few: 'Too many men fell. Fight from behind the fence and at the post, not in the open.', king: 'The Maharaja stood too near the fighting. Keep him behind the men.' }[T.end] || 'One army was not enough for two borders this time. Send men south sooner, and bring them back faster.';
    return [{ king: 'Maharaja Marthanda Varma is wounded and carried away', fort: 'The wooden fort is lost', south: 'The south is open', few: 'Too few are left' }[g.task.end] || 'The winter is lost', lost];
  },
};
function foesNear(g, u) { return near(g, 0, u, 7).length > 0; }
