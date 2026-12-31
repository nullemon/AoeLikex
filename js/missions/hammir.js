// The campaign of Hammir Dev Chauhan of Ranthambore. Stories: docs/writing/hammir.json (they are spoken: whoever changes one must have it recorded again). The ground: docs/places/<chapter>.md.
// The First Siege, spring 1291. Three stone throwers are pushed up the only path. On the steep part they are slow; at its end they break the gate, one bend farther they reach the hall.
// Whoever kills those who push stops a machine, and a few quiet breaths beside it with torches burn it. But riders wait in the valley, and they need only half a minute to come up.
import { UNITS } from '../data.js';
import rock from '../lands/ranthambore.js';
import hills from '../lands/hinduvat.js';
import siege from '../lands/stone.js';
import ran from '../lands/lastgate.js';
import { O, put, raise, clear, mend, mine, say, soldiers, health, hero, hunt, leave, clock, manned, unmanned, rise } from './kit.js';
import { T_DIRT, T_WATER, T_FORD } from '../map.js';
import { cheer, many, far, begin, know, mapped, ping, spot, calm } from './pratap_land.js';

const NAMES = ['Ranthambore', 'Delhi'], FLAGS = ['chauhan', 'khalji'];

// ================================================================ the rock, for all three sieges
const RIM = [[21, 52], [27, 52], [27, 50], [36, 50], [36, 47], [61, 47], [61, 51], [69, 51], [69, 60], [36, 60], [36, 58], [24, 58], [24, 55], [21, 55]]; // the wall, corner by corner, as in docs/places/ranthambore.md
export const GATE = spot(40, 47.5), HALL = spot(45, 53), inside = (RIM) => (u) => { let q = false; const x = u.x - O - 0.5, y = u.y - O - 0.5; for (let i = 0, j = RIM.length - 1; i < RIM.length; j = i++) { const [a, b] = RIM[i], [c, d] = RIM[j]; if (b > y !== d > y && x < ((c - a) * (y - b)) / (d - b) + a) q = !q; } return q; }, within = inside(RIM);
// Low houses of rubble with roofs of stone slabs, round the four tanks; the palace behind the gate, the drill ground east of the barracks. Where each house stood nobody knows.
const TOWN = [
  ['barracks', 48, 48], ['barracks', 51, 48], ['stable', 63, 52], ['storehouse', 47, 56], ['storehouse', 47, 58], ['market', 32, 55], // soldiers, horses, grain, stalls
  ['house', 29, 51], ['house', 33, 51], ['house', 23, 53], ['house', 25, 56], ['house', 29, 56], ['house', 37, 57], ['house', 40, 58], // the western quarter
  ['house', 51, 58], ['house', 55, 58], ['house', 59, 58], ['house', 63, 58], ['house', 67, 52], ['house', 67, 55], ['house', 67, 58], // the eastern one
];
const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : 1.5) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const ROCK = { rim: RIM, within, gate: GATE, door: [38, 47], hall: [43, 51], watch: [42, 48], towers: [[58, 48], [22, 55], [38, 58]], town: TOWN };
const fortress = (g, P = ROCK) => {
  const { rim: RIM, within, door: [X, Y], town: TOWN } = P; clear(g, (e) => within(e) || far(e, P.gate) < 6);
  const wall = (x, y) => { const k = g.map.idx(O + x, O + y); if (g.map.terrain[k] === T_WATER || g.map.terrain[k] === T_FORD) { g.map.terrain[k] = T_DIRT; (g.map.dried ||= []).push(k); } // a tank reaches under the wall at one corner: the wall stands on firm ground there
    if (g.canPlace(0, 'wall', O + x, O + y, true)) calm(g.addBuilding('wall', 0, O + x, O + y, true)); };
  const gate = g.addBuilding('gate_x', 0, O + X, O + Y, true); gate.hp = gate.maxHp = 700; gate.gate = 1;
  RIM.forEach(([x, y], i) => { const [a, b] = RIM[(i + 1) % RIM.length]; for (let n = Math.max(Math.abs(a - x), Math.abs(b - y)), k = 0; k < n; k++) { const p = x + Math.sign(a - x) * k, q = y + Math.sign(b - y) * k; if (q !== Y || p < X || p > X + 3) wall(p, q); } });
  raise(g, 'town', 0, O + P.hall[0], O + P.hall[1]); raise(g, 'tower', 0, O + P.watch[0], O + P.watch[1]);
  for (const [x, y] of P.towers) if (g.canPlace(0, 'tower', O + x, O + y, true)) calm(g.addBuilding('tower', 0, O + x, O + y, true));
  for (const [type, x, y] of TOWN) calm(raise(g, type, 0, O + x, O + y));
};
const heal = (g, own, foes, dt, within = ROCK.within) => { for (const u of own) if (within(u) && u.hp < u.maxHp && u.type !== 'stonethrower' && g.time - (u.lastHit || -99) > 6 && !foes.some((o) => far(o, u) < 8)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.03 * dt); };
const barred = (g, u, gate, within) => { if (!gate || within(u) || u.def.projectile || !u.order || u.order.t !== 'attack') return; const t = g.byId.get(u.order.id); if (t && t.kind === 'unit' && within(t)) { u.order = null; u.path = null; u.scanT = 2.5; } }; // nobody looks for a way to a man behind a wall that is still whole
const paces = new Map(), at = (type, speed) => { const k = type + speed; if (!paces.has(k)) paces.set(k, { ...UNITS[type], speed }); return paces.get(k); }; // the same man at another pace

// ================================================================ 1. The First Siege
export const WAY = [[74, 80], [71.6, 71.6], [74.9, 61.2], [70, 48], [60.5, 42.3], [53.4, 38.8], [47.5, 36.2], [43.8, 38.8]].map(([x, y]) => spot(x, y)), LAST = WAY.length - 1, STAND = WAY[LAST], BEND = spot(44.7, 43.4), SPUR = WAY[3], TENTS = spot(74, 80);
const START = [10, 98, 186], VALLEY = 1, STEEP = 0.33, FIRE = 5, QUIET = 3.6; // when each machine sets out; tiles a second in the valley and on the steep path; seconds beside it with torches; how near an enemy disturbs them
const CREW = [{ spearman: 7, swordsman: 5, archer: 4 }, { spearman: 8, swordsman: 6, archer: 5 }, { spearman: 9, swordsman: 8, archer: 6 }], RIDERS = 8, JHAIN = { easy: 9, standard: 6, hard: 5 }; // JHAIN: how many who fled from there take up arms when a machine burns, and half as many archers
const SAID = ['One machine burns. The whole valley can see it.', 'The second one burns too. In the camp below, old Sultan Jalaluddin Khalji asks how many men he has lost.', 'The last machine burns!'];

export const ranthambore = {
  names: NAMES, flags: FLAGS, weather: 'fair', folk: true, nobuild: true, notrain: true,
  village: { camp: { men: ['spearman', 'archer'], name: 'the camp of the Sultan' }, hall: 'own', folk: [], guard: 0.6, keep: ['stonethrower'], most: 90, foe: 'The army of Delhi', raises: { town: ['villager'], barracks: ['swordsman', 'spearman'], range: ['archer'], stable: ['horseman', 'rajput'] } },
  land: rock.with({ woods: 'hills', wells: 0, starts: [[42, 50], [74, 80]], sights: [['pavilion_g', 36.5, 53.5], ['well', 55.5, 56.5], ['cart', 50.5, 56.6], ['haystack', 61.8, 55.4], ['haystack', 80.6, 74.5], ['kund_sand', 51.5, 54.5], ['kund_sand', 64.5, 55.5], ['kund_sand', 42.5, 56.5], ['cart', 80.4, 78.8]] }),
  story: '<b>Hammir Dev Chauhan</b> was king of Ranthambore. His fort stood on a rock, and tigers lived in the hills around it. Jalaluddin, the Sultan of Delhi, had beaten the king’s general Gurdan Saini in the open and taken the town of Jhain. Now he wanted the rock too, and he had ordered machines that throw great stones. The path was steep, and the machines were heavy. From the wall his men could only wait for them. Outside the gate they could burn them. The Sultan was an old man, and he counted his dead.',
  hint: 'Gather, build and train soldiers first. Ride out and burn the three stone throwers while they are still on the steep path.',

  setup(g) {
    begin(g, { mach: START.map(() => ({ id: 0, s: 0, leg: 0, fire: 0 })), said: 0, alarm: 0, ride: 0 });
    fortress(g); clear(g, (e) => far(e, TENTS) < 9);
    for (const [x, y] of [[69, 75], [69, 79], [69, 83], [73, 85], [77, 84], [79, 80], [78, 76], [73, 81]]) calm(raise(g, 'camp', 1, O + x, O + y));
    put(g, 'hammira', 0, O + 53, O + 52); ranks(g, 'rajput', 0, O + 57, O + 49, 6, 3); ranks(g, 'horseman', 0, O + 57, O + 53, 6, 3);
    ranks(g, 'swordsman', 0, O + 40, O + 52, 12, 3); ranks(g, 'spearman', 0, O + 33, O + 53.6, 12, 6, 1.3); ranks(g, 'archer', 0, O + 48, O + 53, 6, 2); ranks(g, 'archer', 0, O + 44, O + 48.6, 6, 6, 1.2);
    for (const u of put(g, 'stonethrower', 0, O + 46, O + 49.6)) { u.keeps = 1; u.dir = 3; }
    for (const u of [...ranks(g, 'delhihorse', 1, TENTS.x + 1, TENTS.y - 2, many(g, 6), 3), ...ranks(g, 'spearman', 1, TENTS.x + 1, TENTS.y + 3.5, many(g, 12), 4, 1.3), ...ranks(g, 'archer', 1, TENTS.x - 1, TENTS.y - 5, many(g, 10), 5, 1.3)]) { u.camp = 1; u.post = { x: u.x, y: u.y }; }
    const old = put(g, 'jalaluddin', 1, TENTS.x - 2, TENTS.y + 1)[0]; old.camp = 1; old.post = { x: old.x, y: old.y }; old.dir = 3; old.umbrella = true; // the Sultan looks up at the rock from among his tents
    know(g, rock.open); mapped(g); for (const p of g.players) p.popCap = 140;
  },

  judge(g) {
    const T = g.task, H = hero(g, 'hammira', 'Hammir Dev Chauhan'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), out = own.filter((u) => !within(u)), gate = g.ents.find((b) => b.gate && !b.dead), hall = g.active.find((b) => b.type === 'town' && b.owner === 0 && !b.dead);
    for (const u of own) if (!u.torch && u.order && !u.order.auto && (u.order.t === 'move' || u.order.t === 'attack')) u.torch = 1; // the sally is the player's deed: only a man whom he has sent takes a torch; who merely defends himself has none
    heal(g, own, soldiers(g, 1), dt);
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'Their machines come one by one, fast in the valley and slowly on the steep path. Meet them on the path.'); ping(g, WAY[5]); }

    // the machines. s: 0 not yet, 1 on the way, 2 in its place before the gate, 3 at the bend, 4 burning, 5 burnt out
    for (const u of mine(g, 1)) if (u.machine && u.id !== T.mach[u.mach]?.id) leave(g, u); // there are three machines: a copy made where the enemy gets more men would only stand in the path and bar it
    T.mach.forEach((m, k) => {
      if (!m.s && g.time > START[k]) {
        m.s = 1; const M = put(g, 'stonethrower', 1, O + 73, O + 74)[0]; M.mach = k; M.machine = M.firm = 1; m.id = M.id; m.leg = 1;
        for (const [type, n] of Object.entries(CREW[k])) for (const u of put(g, type, 1, M.x, M.y + 1.5, many(g, n), 6)) u.mach = k;
      }
      const M = m.id && g.byId.get(m.id); if (!m.s || m.s > 4) return;
      if (m.s === 4) { m.fire += dt; if (M) { M.blaze = Math.min(1, m.fire / 5); if (m.fire > 32) leave(g, M); } if (m.fire > 32) m.s = 5; return; }
      if (!M || M.dead) { m.s = 5; T.burnt = (T.burnt || 0) + 1; return; }
      const crew = mine(g, 1).filter((u) => u.mach === k && !u.machine), by = crew.filter((u) => far(u, M) < 6), torch = own.filter((u) => u.torch && u.type !== 'stonethrower' && u.def.cls !== 'archer' && far(u, M) < 2.9).length;
      const calmly = torch >= 2 && !soldiers(g, 1).some((u) => !u.machine && far(u, M) < QUIET);
      m.fire = calmly ? m.fire + dt : Math.max(0, m.fire - dt * 0.5); M.blaze = m.fire > 0.5 ? Math.min(0.5, m.fire / FIRE / 2) : 0;
      if (m.fire >= FIRE) { // it burns, and nobody puts that out again
        m.s = 4; m.fire = 0; M.fled = true; M.order = null; M.path = null; T.burnt = (T.burnt || 0) + 1; say(g, SAID[T.burnt - 1]); ping(g, M); for (const u of crew) { u.mach = -1; u.order = null; }
        if (T.burnt < 3) { ranks(g, 'swordsman', 0, O + 30, O + 53.5, JHAIN[g.difficulty], 6); ranks(g, 'archer', 0, O + 56, O + 53, JHAIN[g.difficulty] >> 1, 4); T.jhain = g.time + 5; } return;
      }
      if (by.length < 2) { // nobody pushes: others are sent up from the camp
        if (M.order && m.s === 1) { M.order = null; M.path = null; } m.wait = (m.wait || 0) + dt;
        if (m.wait > 24) { m.wait = 0; for (const u of [...put(g, 'spearman', 1, O + 73, O + 75, many(g, 6), 3), ...put(g, 'swordsman', 1, O + 73, O + 74, many(g, 3), 3)]) u.mach = k; say(g, 'New men are sent up from the camp to push the machine.', true); }
        if (m.s === 1) return;
      } else m.wait = 0;
      if (m.s === 1) {
        const steep = m.leg > 3, d = at('stonethrower', steep ? STEEP : VALLEY); if (M.def !== d) M.def = d;
        if (steep && !m.told) { m.told = 1; say(g, ['The first stone thrower is on the path. It climbs very slowly.', 'The second one is on the path, with more men around it.', 'The last machine is moving. Do not let it reach the bend.'][k], true); ping(g, M); if (!k) T.go = g.time + 7; }
        if (far(M, WAY[m.leg]) < (m.balk > 60 ? 3.6 : m.leg === LAST ? 1 : 2)) { m.balk = 0; if (++m.leg > LAST) { m.s = 2; M.def = UNITS.stonethrower; M.order = null; M.path = null; say(g, `The ${['first', 'second', 'last'][k]} machine has found a place to stand. Stones on the gate!`, true); ping(g, M); return; } M.order = null; }
        if (!M.order || M.order.t !== 'move') { m.balk = (m.balk || 0) + 1; g.cmdMove([M], WAY[m.leg].x, WAY[m.leg].y, false); } // it may have shot at somebody by itself: on it goes. balk: its own men stand at the bend, so the next one is its aim
      } else if (gate && m.s === 2) { if (!M.order || M.order.id !== gate.id) g.cmdAttack([M], gate); } else if (m.s === 2) { // the gate is gone: one bend farther it reaches the hall
        const d = at('stonethrower', STEEP * 1.6), to = { x: BEND.x + (k - 1) * 1.8, y: BEND.y - Math.abs(k - 1) }; if (M.def !== d) M.def = d; if (far(M, to) < 1.4) { m.s = 3; M.def = UNITS.stonethrower; M.order = null; say(g, 'A machine stands at the bend. From there it reaches the hall!', true); ping(g, hall || M); } else if (!M.order || M.order.t !== 'move') g.cmdMove([M], to.x, to.y, false);
      } else if (hall && (!M.order || M.order.id !== hall.id)) g.cmdAttack([M], hall);
    });
    if (T.go && g.time > T.go) { T.go = 0; say(g, 'Now, while they push! Send men out to the machine. Only men you send carry torches.'); }

    if (T.jhain && g.time > T.jhain) { T.jhain = 0; say(g, 'People of Jhain, who fled to the rock, have seen the fire. Some of them take up arms.'); }

    // riders wait in the valley: they come up when somebody is at a machine
    const running = T.mach.map((m) => m.s > 0 && m.s < 4 && g.byId.get(m.id)).filter(Boolean), near = running.some((M) => out.filter((u) => far(u, M) < 6).length > 2);
    if (near && !T.alarm) T.alarm = g.time;
    if (T.alarm && !T.ride && g.time > T.alarm + 13) { T.ride = 1; T.rode = g.time; for (const u of put(g, 'delhihorse', 1, O + 73, O + 72, many(g, RIDERS), 3)) u.rides = 1; say(g, 'Their horsemen are coming up behind. Back inside, quickly!', true); ping(g, SPUR); }
    const foes = soldiers(g, 1).filter((u) => !u.machine), troop = foes.filter((u) => u.rides); if (T.ride && ((g.time > T.rode + 5 && !troop.length && !near) || (g.time > T.rode + 34 && out.length > 5))) { T.ride = 0; T.alarm = out.length > 5 ? g.time - 9 : 0; } // the next troop comes when somebody goes out again, or stays out too long

    const old = mine(g, 1, 'jalaluddin')[0]; if (old && old.fled) { leave(g, old); say(g, 'Sultan Jalaluddin Khalji is wounded and is led into his tent. His men stay.'); }

    let ways = 9;
    const go = (u, x, y, slack, attack) => { if (Math.hypot(u.x - x, u.y - y) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - x, u.order.y - y) > 4)) && --ways >= 0) g.cmdMove([u], x, y, attack); };
    const home = (u) => { if (far(u, TENTS) < 10) leave(g, u); else go(u, TENTS.x, TENTS.y - 7, 3, false); };
    for (const u of foes) {
      barred(g, u, gate, within); const m = u.mach >= 0 ? T.mach[u.mach] : null, M = m && m.s < 4 && g.byId.get(m.id), close = own.some((o) => far(o, u) < (within(o) && gate ? 4 : 7)), slow = M && !close && far(u, M) < 5 && m.s === 1, d = slow ? at(u.type, Math.max(0.5, M.def.speed * 1.5)) : UNITS[u.type]; if (u.def !== d) u.def = d;
      if (u.type === 'jalaluddin') continue; // he does not ride at anybody himself
      if (u.camp) { if (own.some((o) => far(o, u) < 11)) hunt(g, [u]); else if (!u.order && far(u, u.post) > 2) g.cmdMove([u], u.post.x, u.post.y, false); continue; }
      if (close && (!M || far(u, M) < 9 || (u.order && u.order.t === 'attack'))) { if (u.order && u.order.t === 'move') u.order = null; if (gate && !out.some((o) => far(o, u) < 9)) { if (u.order && u.order.t === 'attack') u.order = null; } else hunt(g, [u]); if (u.order || !M) continue; }
      if (u.rides) { const prey = out.reduce((b, o) => (!b || far(o, u) < far(b, u) ? o : b), null); if (prey) go(u, prey.x, prey.y, 2, far(prey, u) < 9); else if (gate) home(u); else go(u, HALL.x - 4, HALL.y, 3, true); continue; }
      if (!M) { if (gate) home(u); else go(u, HALL.x - 4, HALL.y, 3, true); continue; } // its machine is lost: down again
      if (!gate && m.s > 1 && (u.id % 3 || own.length < 6)) { go(u, HALL.x - 4, HALL.y, 3, true); continue; } // some stay with the machine, the others storm
      const a = u.id * 2.4, r = 1.7 + (u.id % 3) * 0.6; go(u, M.x + Math.cos(a) * r, M.y + Math.sin(a) * r, 2.2, false);
    }

    const done = (end, over) => { T.end = end; g.over = over; };
    if (!H) return done('king', 'defeat');
    if (!hall) return done('hall', 'defeat');
    if (T.mach.every((m) => m.s > 3)) { T.won = (T.won || 0) + dt; if (T.won > 5) return done('won', 'victory'); }
  },

  rings: (g) => g.task.mach.filter((m) => m.s && m.s < 4 && m.fire > 0).map((m) => g.byId.get(m.id)).filter(Boolean).map((M) => ({ x: M.x, y: M.y, r: QUIET })),

  tasks(g) {
    const T = g.task, out = [`Burn three stone throwers: ${T.burnt || 0} of 3`], hall = g.active.find((b) => b.type === 'town' && b.owner === 0 && !b.dead), gate = g.ents.find((b) => b.gate && !b.dead);
    T.mach.forEach((m, k) => { const name = ['The first', 'The second', 'The third'][k], M = m.id && g.byId.get(m.id); if (m.s && m.s < 4 && M) out.push(m.fire > 0.5 ? `${name} catches fire: ${Math.round((m.fire / FIRE) * 100)}%` : { text: `${name} ${m.s === 3 ? 'throws stones at the hall' : m.s === 2 ? (gate ? 'throws stones at the gate' : 'moves to the bend') : m.leg > 3 ? 'climbs the steep path' : 'is in the valley'}`, bad: m.s > 1 || m.leg > 3 }); });
    if (T.mach.some((m) => m.s && m.s < 4) && !soldiers(g, 0).some((u) => u.torch)) out.push({ text: 'Nobody has a torch: send men out', bad: true });
    if (T.ride) out.push({ text: 'Their horsemen are out', bad: true });
    out.push(gate ? `The gate holds${gate.hp < gate.maxHp ? health(gate) : ''}` : { text: 'The gate is broken', bad: true }, `Keep the hall standing${hall && hall.hp < hall.maxHp ? health(hall) : ''}`, `Keep Hammir Dev Chauhan safe${health(mine(g, 0, 'hammira')[0])}`); return out;
  },

  truth: '<b>What happened in 1290 or 1291:</b> Sultan Jalaluddin beat Hammir Dev Chauhan’s men, and Gurdan Saini was killed. In Jhain he admired the fine carvings, and then had the place destroyed; so his own poet tells it. Then he came before Ranthambore and gave up. Barani, a historian of Delhi, says that he ordered siege machines, but found after one look that the fort would cost too many of his soldiers. That the king’s men ride out with torches is our invention. The king soon had Jhain back. In 1296 the old Sultan was murdered on the orders of Alauddin, his nephew and son-in-law, who took the throne. Sultan Alauddin was a far harder enemy.',
  ending(g) {
    if (g.over === 'victory') return ['The rock is held', 'Three fires burned on the path. The old Sultan packed his camp. The rock would have cost him too many men.'];
    return g.task.end === 'king' ? ['Hammir Dev Chauhan is wounded and carried away', 'The king was outside too long, and their horsemen were quicker. His men carried him back up the rock.'] : ['The hall has fallen', 'The stone throwers had reached the top, and the hall had fallen. On such a path they should never have arrived.'];
  },
};

// ================================================================ 2. The Guests, about 1300. Where the pass of Hinduvat was, nobody knows; the poem alone tells of it: docs/places/hinduvat.md
// Three times they storm the pass. Twice they run away on purpose: whoever goes after them meets fresh riders on the low ground, as Bhimasimha did. Each climb tires them. When their horses are done,
// their camp in the plain is badly guarded, and then the whole army comes down.
export const PASS = spot(62, 50), NORTH = spot(62, 41), SOUTH = spot(60, 66), DEAD = spot(30, 53), ULUGH = spot(6.5, 49), LOW = 45; // whoever is farther out than tile LOW has left the height
const HEIGHTS = [[PASS, 9], [NORTH, 7], [SOUTH, 7]], high = (u) => HEIGHTS.some(([p, r]) => far(u, p) < r), UP = [[33, 58], [41, 50], [45, 44], [55, 44], [61, 48]].map(([x, y]) => spot(x, y)), BACKWAY = [[33, 66], [43, 71], [52, 68.5], [59, 66]].map(([x, y]) => spot(x, y));
const STORM = [{ delhihorse: 10, delhibow: 6, spearman: 9, archer: 5 }, { delhihorse: 5, delhibow: 4, swordsman: 6, spearman: 4 }, { delhihorse: 6, delhibow: 4, swordsman: 7, archer: 3 }], FRESH = { delhihorse: 14, delhibow: 10, swordsman: 14 }, MORE = { easy: 12, standard: 12, hard: 9 }, REST = 55, PATIENCE = 230, HELD = 14, SECOND = [{ delhihorse: 6, spearman: 6, archer: 3 }, { swordsman: 7, spearman: 4, archer: 4 }, { delhihorse: 6, swordsman: 5, delhibow: 4 }], LATER = 46, ROUND_HIM = { delhihorse: 7, swordsman: 6, delhibow: 4 }; // SECOND: the second line of each storm, LATER seconds behind the first; ROUND_HIM: the last guard of Ulugh Khan; what comes new each time; how long they stay away; how long they must hold the pass alone; PATIENCE: whoever lets the hour of the empty camp pass by so many seconds has a fresh army against him
const strong = {}, onHeight = (type) => (strong[type] ||= { ...UNITS[type], atk: UNITS[type].atk * 1.3, armor: (UNITS[type].armor || 0) + 2, range: UNITS[type].projectile ? UNITS[type].range + 1.5 : UNITS[type].range }), spent = {}, tired = (type) => (spent[type] ||= { ...UNITS[type], atk: UNITS[type].atk * 0.7, speed: UNITS[type].speed * 0.62 });

export const hinduvat = {
  names: NAMES, flags: FLAGS, weather: 'fair', nobuild: true, notrain: true,
  village: { standard: { war: { tire: 1100 } }, camp: { king: ['ulughkhan'], name: 'the camp of Ulugh Khan' }, guard: 0.6, keep: ['mongolguest'], most: 90, foe: 'Ulugh Khan', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['horseman', 'rajput'], elephantpen: ['elephant'] } },
  land: hills.with({ woods: 'hills', wells: 0, starts: [[62, 50], [6, 49]], sights: [['cart', 66.5, 47.5], ['well', 0.5, 63.5], ['cart', 1.5, 52.5], ['cart', 3.2, 54], ['haystack', 11.5, 41.5], ['haystack', -5.5, 60.5]] }),
  story: '<b>Hammir Dev Chauhan</b> had taken in two guests. Muhammad Shah and his brother had come to him with their men. They were Mongol soldiers from far away, and they had risen against the generals of Delhi. Ulugh Khan, the Sultan’s brother, asked him as a friendly king to kill them. His ministers thought that the kingdom was worth more than a few strangers. The king said that they were his guests. So now there was war. Hold the pass of Hinduvat with them. The king’s general Bhimasimha had left the height to fight below, and he was dead.',
  hint: 'Gather, build and train soldiers first. Stay on the height when the enemy runs away, and go down only when his army is worn out.',

  setup(g) {
    begin(g, { wave: 0, s: 'wait', t: 24, said: 0, alone: 0, trap: 0 });
    clear(g, (e) => HEIGHTS.some(([p, r]) => far(e, p) < r) || far(e, ULUGH) < 11);
    for (const [x, y] of [[-1, 43], [3, 42], [8, 42], [12, 44], [-3, 47], [-3, 51], [0, 55], [4, 56], [9, 55], [13, 52], [2, 47], [8, 47]]) calm(raise(g, 'camp', 1, O + x, O + y));
    for (const [x, y] of [[-4, 60], [-1, 61], [3, 61], [-3, 64], [0, 66], [4, 65]]) calm(raise(g, 'house', 1, O + x, O + y));
    for (const [x, y] of [[66, 50], [66, 54]]) calm(raise(g, 'camp', 0, O + x, O + y));
    for (const u of [...put(g, 'muhammadshah', 0, PASS.x + 1, PASS.y - 1), ...put(g, 'virama', 0, PASS.x - 2, PASS.y + 2)]) if (g.difficulty === 'hard') u.hp = u.maxHp = Math.round(u.maxHp * 1.4); // both ride at the head when the camp is stormed
    ranks(g, 'mongolguest', 0, PASS.x + 2, PASS.y - 5, 10, 5); ranks(g, 'spearman', 0, PASS.x - 4, PASS.y - 3, 14, 4); ranks(g, 'swordsman', 0, PASS.x - 1, PASS.y + 4, 12, 6);
    ranks(g, 'archer', 0, NORTH.x, NORTH.y - 1, 7, 4); ranks(g, 'archer', 0, SOUTH.x, SOUTH.y - 1, 7, 4); ranks(g, 'swordsman', 0, SOUTH.x - 2, SOUTH.y + 1.5, 5, 5);
    for (const u of [...put(g, 'ulughkhan', 1, ULUGH.x, ULUGH.y + 2), ...ranks(g, 'delhihorse', 1, ULUGH.x + 1, ULUGH.y + 4, many(g, 8), 4), ...ranks(g, 'spearman', 1, ULUGH.x + 4, ULUGH.y - 1, many(g, 10), 5), ...ranks(g, 'archer', 1, ULUGH.x - 2, ULUGH.y - 3, many(g, 8), 4)]) { u.camp = 1; u.post = { x: u.x, y: u.y }; }
    know(g, hills.open); mapped(g); for (const p of g.players) p.popCap = 160; g.task.t = 40; // time to look round
  },

  judge(g) {
    const T = g.task, M = hero(g, 'muhammadshah', 'Muhammad Shah'), V = hero(g, 'virama', 'Prince Virama'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), all = mine(g, 1), storm = all.filter((u) => u.wave), last = T.s === 'worn', below = own.filter((u) => u.x - O < LOW), khan = all.find((u) => u.type === 'ulughkhan');
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'The height is our wall. On the pass and on the two shoulders above it our men are stronger than below.'); ping(g, PASS); }
    for (const u of own) { const d = high(u) ? onHeight(u.type) : UNITS[u.type]; if (u.def !== d) u.def = d; }

    // wait -> up (they storm) -> run (on purpose, or in the end because they can no more) -> wait ... -> worn
    if (T.s === 'wait' && g.time > T.t) {
      const men = STORM[T.wave++]; T.s = 'up'; T.t0 = g.time; T.fought = 0; T.two = 0;
      for (const [type, n] of Object.entries(men)) put(g, type, 1, DEAD.x - 4, DEAD.y - 2, many(g, n), 6).forEach((u, k) => { u.wave = 1; u.path2 = T.wave > 1 && k % 3 === 0 ? 1 : 0; });
      for (const u of storm) { u.fled = false; u.order = null; u.leg = 0; } for (const u of mine(g, 1)) if (u.wave) u.leg = 0; T.n = mine(g, 1).filter((u) => u.wave).reduce((s, u) => s + u.hp, 0);
      say(g, ['They are coming up the road. Stay where you are. The height is our wall.', 'They have come back, as Muhammad Shah said they would. Some of them take the path over the southern shoulder.', 'Once more they climb, with everybody who can still ride. Their horses are tired.'][T.wave - 1], true); ping(g, UP[0]);
    }
    if (T.s === 'up' && T.wave > 3 && !storm.length) { T.s = 'worn'; T.t0 = g.time; T.late = 0; T.call = g.time + 3; } // the fresh army is beaten as well
    if (T.s === 'up' && T.wave < 4 && !T.two && g.time > T.t0 + LATER) { // the second line of this storm, one half of it over the southern shoulder
      T.two = g.time; T.fought = 0; for (const [type, n] of Object.entries(SECOND[T.wave - 1])) put(g, type, 1, DEAD.x - 4, DEAD.y - 2, many(g, n), 6).forEach((u, k) => { u.wave = 1; u.leg = 0; u.path2 = k % 2; T.n += u.hp; });
      say(g, ['A second line is coming up behind them. Some of them take the path over the southern shoulder.', 'And here is their second line. Hold the height!', 'The second line, the last men they can send up. Hold the height!'][T.wave - 1], true); ping(g, BACKWAY[1]);
    }
    if (T.s === 'up' && T.wave < 4 && T.two) {
      const men = mine(g, 1).filter((u) => u.wave), hp = men.reduce((s, u) => s + u.hp, 0); if (men.some((u) => own.some((o) => far(o, u) < 6))) T.fought += dt;
      if (g.time > T.two + 36 && (hp < T.n * [0.45, 0.4, 0.3][T.wave - 1] || T.fought > 50)) {
        T.s = 'run'; T.t0 = g.time; T.trap = 0; for (const u of men) { u.fled = true; u.order = null; u.def = UNITS[u.type]; }
        say(g, ['They run! General Bhimasimha saw the same thing. Do not follow.', 'They run again, and look back over their shoulders. Muhammad Shah shakes his head. Stay up here.', 'This time they are really running. Their horses are tired, and few men guard their camp.'][T.wave - 1]);
        { const n = MORE[g.difficulty]; ranks(g, 'spearman', 0, O + 70, O + 52, n, 4); ranks(g, 'archer', 0, O + 70, O + 56, n >> 1, 4); T.more = g.time + 7; }
        if (T.wave === 3) { T.s = 'worn'; T.t0 = g.time; T.call = g.time + 12; }
      }
    }
    if (last && !T.late && g.time > T.t0 + PATIENCE) { // too late: help has come to them, and now nobody runs away any more
      T.late = 1; T.s = 'up'; T.wave = 4; for (const [type, n] of Object.entries(FRESH)) for (const u of put(g, type, 1, ULUGH.x + 8, ULUGH.y, many(g, n), 6)) u.wave = 1;
      if (T.slow) { T.end = 'slow'; g.over = 'defeat'; return; } T.slow = 1; // nobody has gone down to his camp, and that for the second time
      for (const u of mine(g, 1)) if (u.wave) { u.fled = false; u.leg = 0; u.order = null; u.def = UNITS[u.type]; } say(g, 'That was too long. Fresh riders have come to Ulugh Khan, and all of them climb to the pass. If still more of them come, the pass is lost.', true); ping(g, ULUGH);
    }
    if (T.more && g.time > T.more) { T.more = 0; say(g, 'New men have come up the long valley from Ranthambore.'); }
    // Ulugh Khan is not driven off as long as his men stand before his tents; and before the end his last guard comes out
    const tents = all.filter((u) => !u.trap && !u.fled && !u.def.hero && far(u, ULUGH) < 24).length; if (last) T.host = Math.max(T.host || 0, tents);
    if (last && !T.guard && tents <= T.host * 0.5) { T.guard = g.time; for (const [type, n] of Object.entries(ROUND_HIM)) for (const u of put(g, type, 1, ULUGH.x - 6, ULUGH.y - 5, many(g, n), 6)) { u.camp = 1; u.post = { x: ULUGH.x + (u.id % 5) - 2, y: ULUGH.y + (u.id % 4) - 1 }; } T.host = all.filter((u) => u.camp && !u.fled).length; say(g, 'Ulugh Khan calls his last guard round his tent. Fall on them from all sides!', true); ping(g, ULUGH); }
    T.firm = khan && !T.won && (!last || !T.guard || g.time < T.guard + 3 || tents > 8) ? 1 : 0; if (T.firm && (khan.fled || khan.hp < khan.maxHp * 0.6)) { khan.fled = false; khan.hp = Math.max(khan.hp, khan.maxHp * 0.6); if (last && !T.told) { T.told = 1; say(g, 'Ulugh Khan is hard pressed, but his men still stand. Beat them too.', true, khan); } }
    if (T.call && g.time > T.call) { T.call = 0; say(g, 'Now! Down from all sides at once.'); ping(g, ULUGH); }
    if (T.s === 'run' && g.time > T.t0 + REST + (below.length > 2 ? 20 : 0)) { T.s = 'wait'; T.t = g.time; }
    // the trap: fresh riders in the side valleys, for whoever comes down too early
    if (!last && !T.trap && below.length > 2) {
      T.trap = 1; const b = below[0]; T.traps = (T.traps || 0) + 1; for (const [x, y] of [[26, 38], [36, 64]]) for (const u of [...put(g, 'delhihorse', 1, O + x, O + y, many(g, 9), 4), ...put(g, 'delhibow', 1, O + x, O + y + 2, many(g, 6), 4)]) u.trap = 1;
      for (const u of storm) if (u.fled) { u.fled = false; u.order = null; u.back = 1; } ping(g, b); say(g, 'Riders from both sides! That was the trap that caught General Bhimasimha. Back to the height!', true);
    }

    let ways = 10;
    const go = (u, p, slack, attack) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - p.x, u.order.y - p.y) > 4)) && --ways >= 0) g.cmdMove([u], p.x, p.y, attack); };
    for (const u of all) {
      const near = own.some((o) => far(o, u) < 7);
      if (u.camp) { const d = last && u.type !== 'ulughkhan' ? tired(u.type) : UNITS[u.type]; if (u.def !== d) u.def = d; if (u.fled) { if (far(u, ULUGH) > 22 || u.x - O < -12) leave(g, u); else go(u, spot(-6, 32), 3, false); } else if (u === khan && T.firm && (far(u, ULUGH) > 7 || !own.some((o) => far(o, u) < 6))) { if (far(u, u.post) > 3 && (!u.order || u.order.t !== 'move')) g.cmdMove([u], u.post.x, u.post.y, false); } /* as long as nobody can drive him off he stays among his tents */ else if (own.some((o) => far(o, u) < 11)) hunt(g, [u]); else if (!u.order && far(u, u.post) > 2) g.cmdMove([u], u.post.x, u.post.y, false); continue; }
      if (u.trap) { if (below.length) { if (near) hunt(g, [u]); else go(u, below.reduce((b, o) => (!b || far(o, u) < far(b, u) ? o : b), null), 2, true); } else if (far(u, DEAD) < 8) leave(g, u); else go(u, DEAD, 5, false); continue; }
      if (u.fled || T.s === 'run' || last) { // on the low ground they wait and breathe; at the end what is left crawls home and stands before the tents
        if (last) { u.fled = false; const d = tired(u.type); if (u.def !== d) u.def = d; if (own.some((o) => far(o, u) < 8)) hunt(g, [u]); else go(u, { x: ULUGH.x + 7, y: ULUGH.y + (u.id % 9) - 4 }, 4, false); continue; }
        if (!u.fled && near) hunt(g, [u]); else go(u, { x: DEAD.x + (u.id % 5) - 2, y: DEAD.y + (u.id % 7) - 3 }, 3, false); if (u.hp < u.maxHp * 0.6 && !u.order) u.hp += u.maxHp * 0.01 * dt; continue;
      }
      if (T.s !== 'up') continue;
      if (near) { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; }
      const W = u.path2 ? BACKWAY : UP; while (u.leg < W.length && far(u, W[u.leg]) < 4.5) { u.leg++; u.order = null; }
      if (u.leg < W.length) go(u, W[u.leg], 2, true); else go(u, PASS, 3, true);
    }

    // the wounded are cared for behind the pass while nobody attacks
    if (T.s !== 'up') for (const u of own) if (high(u) && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 5) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.018 * dt);
    const foe = soldiers(g, 1).some((u) => far(u, PASS) < 9), us = own.some((u) => far(u, PASS) < 9); T.alone = foe && !us && !last ? T.alone + dt : 0;
    const done = (end, over) => { T.end = end; g.over = over; };
    if (!M) return done('guest', 'defeat'); if (!V) return done('brother', 'defeat');
    if (T.alone > HELD) return done('pass', 'defeat');
    if (!khan || khan.fled) { if (!T.won) for (const u of all) { u.fled = true; u.order = null; } T.won = (T.won || 0) + dt; if (T.won <= dt) say(g, 'Ulugh Khan is leaving. His tents are still standing.'); if (T.won > 5) return done('won', 'victory'); }
  },

  rings: (g) => (g.task.s === 'worn' ? [{ x: ULUGH.x, y: ULUGH.y, r: 9, bad: true, name: 'Ulugh Khan' }] : HEIGHTS.map(([p, r]) => ({ x: p.x, y: p.y, r, name: 'Height' }))),

  tasks(g) {
    const T = g.task, khan = mine(g, 1, 'ulughkhan')[0], out = [];
    if (T.alone > 0) out.push({ text: `They hold the pass: ${Math.ceil(HELD - T.alone)}`, bad: true });
    out.push(T.s === 'worn' ? `${T.guard && !T.firm ? `Drive Ulugh Khan out of his camp${health(khan)}` : `Beat the men at his tents (${soldiers(g, 1).filter((u) => !u.trap && !u.def.hero && far(u, ULUGH) < 24).length} left)`}, before fresh riders come in ${clock(Math.max(0, T.t0 + PATIENCE - g.time))}` : T.s === 'up' ? { text: T.wave > 3 ? 'Hold the pass against the fresh army' : `Hold the pass: attack ${T.wave} of 3`, bad: true } : T.s === 'run' ? 'They run. Stay on the height!' : `Hold the pass: attack ${T.wave + 1} of 3 is coming`);
    out.push(`Keep Muhammad Shah safe${health(mine(g, 0, 'muhammadshah')[0])}`, `Keep Prince Virama, the king’s brother, safe${health(mine(g, 0, 'virama')[0])}`); return out;
  },

  truth: '<b>What happened about 1300:</b> Hammir Dev Chauhan’s generals and the Mongols won. According to a poem in his honour, written about a century later, they fell on Ulugh Khan’s camp from eight sides and took much of his gear. Barani, the historian of Delhi, does not tell of this defeat, and nobody knows today where the pass was. The poem also tells, with pride, that captured women were treated without respect. The king was hard on his own people too: he had a minister blinded, then took him back and let him press the farmers with taxes. Were the guests, men of another faith whom he protected, the reason for the war? The poem says so. Others say that Delhi wanted the fort anyway.',
  ending(g) {
    if (g.over === 'victory') return ['The pass is held', 'Ulugh Khan rode back to Delhi and left his tents behind. The guests had fought well for the king.'];
    if (g.task.end === 'slow') return ['Too many riders', 'Riders came from Delhi again and again, and in the end nobody could hold the pass.'];
    return [{ guest: 'Muhammad Shah is wounded and carried away', brother: 'Prince Virama is wounded and carried away' }[g.task.end] || 'The pass is lost', 'The day at Hinduvat was lost, and the road to Ranthambore lay open.'];
  },
};

// ================================================================ 3. The Stone, winter or spring 1300 to 1301
// Whoever sends a stone thrower somewhere aims it there (aim, called by js/game.js). A stone is two seconds in the air, and loading takes long. Nusrat Khan rides the same round through the gorge; near it
// a mound grows, and every stone on the mound is one that does not fly at him. When he is hit, both camps mourn: that is the hour for the sally.
const RIM3 = [[28, 54], [34, 54], [34, 51], [43, 51], [43, 49], [72, 49], [72, 52], [80, 52], [80, 63], [43, 63], [43, 60], [32, 60], [32, 58], [28, 58]]; export const GATE3 = spot(49, 49.5), HALL3 = spot(51, 56);
export const HEAP = spot(32.5, 62.5), KHAN = spot(58.7, 31), NUSRAT = spot(8.8, 56.6), ROUND = [[8.8, 56.6], [17.5, 56.3], [22, 60], [28, 63.6], [36, 64.2], [43.5, 65.3], [53.2, 66.3], [62.9, 67.4]].map(([x, y]) => spot(x, y)), TREE = ROUND.length - 1;
export const REACH = 17, LOAD = { easy: 13, standard: 16, hard: 19 }, SPEED3 = 6.5, within3 = inside(RIM3); // how far a stone flies; seconds of loading; tiles a second in the air
export const JHAIN3 = spot(84, 72); // the road to Jhain, where Ulugh Khan stands once more
const FULL = 360, BUILDERS = 12, SPOIL = 17, HOUR3 = { easy: 170, standard: 170, hard: 135 }, FIRST = 340, HELP3 = { easy: 1.6, standard: 1.6, hard: 0.9 }; // seconds until twelve men have built the mound; what one stone takes from it, in hundredths; how long both camps mourn; FIRST: when Nusrat Khan rides out for the first time; HELP3: how many of the king's lords and men ride out with him
const FORT3 = { rim: RIM3, within: within3, gate: GATE3, door: [47, 49], hall: [49, 54], watch: [51, 50], towers: [[78, 53], [29, 55], [40, 60], [73, 61], [48, 61]], town: [
  ['barracks', 56, 50], ['barracks', 60, 50], ['stable', 68, 53], ['storehouse', 56, 58], ['storehouse', 59, 58], ['market', 42, 55],
  ['house', 36, 52], ['house', 39, 52], ['house', 30, 55], ['house', 36, 58], ['house', 45, 58], ['house', 64, 61], ['house', 67, 61], ['house', 75, 61], ['house', 77, 57], ['house', 72, 53], ['house', 75, 53], ['house', 64, 50],
] };
const heap = (g, key, want, x, y) => { // a piece of a ramp or mound at one place: want: 0 none, else which of the three pictures
  const T = g.task, b = T[key] && g.byId.get(T[key]); if (b && !b.dead && b.type === (want ? 'bags' + want : '')) return b;
  if (b && !b.dead) { if (want) { g.stand(b, false); b.dead = true; } else g.kill(b); } T[key] = 0; if (!want) return null;
  const n = calm(g.addBuilding('bags' + want, 1, O + x, O + y, true)); n.seen = true; T[key] = n.id; return n;
};
const throwAt = (g, u, x, y, load, tell) => { // an order for one of your stone throwers: it stays where it is and throws there
  const d = Math.hypot(x - u.x, y - u.y), T = g.task; if (u.load > g.time) { tell(`Still loading: ${Math.ceil(u.load - g.time)} seconds.`); return; }
  if (d > REACH || d < 2.5) { tell(d < 3 ? 'That is too near for this stone thrower.' : 'That is too far for this stone thrower.'); return; }
  const a = g.rnd() * 6.283, miss = g.rnd() * 1.1; x += Math.cos(a) * miss; y += Math.sin(a) * miss; // no two stones weigh the same
  u.def = own3(); g.face(u, x - u.x, y - u.y); u.anim = 'attack'; u.animT = 0; g.shoot(u, { x, y, id: 0 }, u.def); u.load = g.time + load; T.stones.push({ x, y, t: g.time + d / SPEED3 }); T.told = g.time;
};
const teller = (g) => (text) => { const T = g.task; if (g.time - (T.told ?? -9) > 1.5) { T.told = g.time; say(g, text); } };
const sorry = {}, sad = (type) => (sorry[type] ||= { ...UNITS[type], atk: UNITS[type].atk * 0.85, speed: UNITS[type].speed * 0.8 });
const own3 = () => at3 ||= { ...UNITS.stonethrower, speed: 0, los: 14, atk: 420, splash: 1.7, armor: 60 }; let at3 = null;

export const stone = {
  names: NAMES, flags: FLAGS, weather: 'fair', nobuild: true, notrain: true,
  walkin: true,
  village: { camp: { king: ['ulughkhan'], men: ['spearman', 'archer'], name: 'the camp of the two generals' }, hall: 'own', folk: [], guard: 0.95, keep: ['stonethrower', 'mongolguest'], most: 95, foe: 'The army of Delhi', raises: { town: ['villager'], barracks: ['swordsman', 'spearman'], range: ['archer'], stable: ['horseman', 'rajput'] } },
  land: siege.with({ woods: 'hills', wells: 0, starts: [[51, 55.2], [58.7, 33]], sights: [['pavilion_g', 47.5, 54.5], ['well', 62.5, 57.5], ['cart', 58.5, 60.6], ['haystack', 70.5, 56.4], ['cart', 10.5, 60.5]], keep: (x, y) => Math.hypot(x - 47, y - 61) < 1.6 }), // the only ground in the crowded fort with room for the mill of the village (js/levels.js, homestead): no old tree may stand there
  story: '<b>Hammir Dev Chauhan</b> did not give up his guests. Two armies lay before his walls, one under Ulugh Khan and one under Nusrat Khan. Their messenger offered him peace if he paid with gold, elephants and his daughter, or gave up his guests. The king answered that the Sultan would get only his sword. Nusrat Khan rode along the gorge to see how the work went on. He was not a man who sent others, and he came too close. Now look down. The stone throwers need a long time to load. Aim well.',
  hint: 'Gather, build and train soldiers first. Watch the path of Nusrat Khan, aim at the place where he will be, and ride out as soon as he falls.',

  setup(g) {
    begin(g, { s: 'ride', leg: 0, way: 1, rest: 102, mound: 0, stones: [], wave: 0, next: 48, more: 0, said: 0 });
    fortress(g, FORT3); clear(g, (e) => far(e, KHAN) < 9 || far(e, NUSRAT) < 8 || far(e, HEAP) < 4 || ROUND.some((p, k) => k && Array.from({ length: 9 }, (_, i) => i / 8).some((q) => Math.hypot(e.x - ROUND[k - 1].x - (p.x - ROUND[k - 1].x) * q, e.y - ROUND[k - 1].y - (p.y - ROUND[k - 1].y) * q) < 1.6)));
    for (const [x, y] of [[53, 26], [57, 25], [61, 25], [65, 27], [66, 31], [66, 35], [51, 30], [62, 38]]) calm(raise(g, 'camp', 1, O + x, O + y));
    for (const [x, y] of [[4, 52], [8, 51], [12, 52], [3, 56], [4, 60], [8, 61]]) calm(raise(g, 'camp', 1, O + x, O + y));
    put(g, 'hammira', 0, O + 55, O + 55); put(g, 'muhammadshah', 0, O + 58, O + 54); put(g, 'virama', 0, O + 61, O + 54);
    ranks(g, 'rajput', 0, O + 64, O + 54, 8, 4); ranks(g, 'horseman', 0, O + 64, O + 57.5, 6, 3); ranks(g, 'mongolguest', 0, O + 71, O + 57.4, 6, 3);
    ranks(g, 'swordsman', 0, O + 46, O + 52.4, 14, 5); ranks(g, 'spearman', 0, O + 38, O + 56, 12, 6, 1.3); ranks(g, 'archer', 0, O + 52, O + 52.6, 6, 3, 1.2); ranks(g, 'archer', 0, O + 40, O + 54.6, 8, 8, 1.2);
    for (const u of soldiers(g, 0)) u.firm = true; // they stay where they are put, or they would run round the whole rock after somebody they see below
    for (const [x, y, d] of [[54, 51.4, 5], [44.8, 61.6, 3], [70.8, 61.4, 3]]) for (const u of put(g, 'stonethrower', 0, O + x, O + y)) { u.keeps = 1; u.firm = true; u.dir = d; u.mine = y < 52 ? 1 : x < 56 ? 2 : 3; u.post = { x: u.x, y: u.y }; u.load = 0; u.scanT = 1e9; u.def = own3(); }
    for (const [who, P, men] of [['ulughkhan', KHAN, { delhihorse: 14, spearman: 20, archer: 14 }], ['nusratkhan', NUSRAT, { spearman: 8, archer: 6 }]]) {
      const H = put(g, who, 1, P.x, P.y + 1)[0]; H.camp = 1; H.post = { x: H.x, y: H.y }; if (who === 'ulughkhan') H.hp = H.maxHp = 1500;
      Object.entries(men).forEach(([type, n], k) => { for (const u of ranks(g, type, 1, P.x + [0, 3, -3][k], P.y + 3 + k * 1.2, many(g, n), 4)) { u.camp = who === 'ulughkhan' ? 1 : 2; u.post = { x: u.x, y: u.y }; } });
    }
    for (const u of put(g, 'delhihorse', 1, NUSRAT.x + 2, NUSRAT.y, 3)) u.escort = 1;
    for (const u of put(g, 'spearman', 1, HEAP.x - 5, HEAP.y, BUILDERS >> 1, 3)) u.digs = 1;
    if (!g.canPlace(1, 'bags1', O + 31, O + 61, true)) console.warn('no place for the mound');
    know(g, siege.open); mapped(g); for (const p of g.players) p.popCap = 170; g.task.rest = FIRST;
  },

  aim(g, u, x, y) { // called for every order: true when the man at the ropes has understood it
    if (!u.mine) return false; throwAt(g, u, x, y, LOAD[g.difficulty], teller(g)); return true;
  },

  judge(g) {
    const T = g.task, H = hero(g, 'hammira', 'Hammir Dev Chauhan'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), arms = own.filter((u) => !u.mine), out = arms.filter((u) => !within3(u)), all = mine(g, 1), gate = g.ents.find((b) => b.gate && !b.dead), hall = g.active.find((b) => b.type === 'town' && b.owner === 0 && !b.dead);
    const N = all.find((u) => u.type === 'nusratkhan'), U = all.find((u) => u.type === 'ulughkhan'), mourn = T.s === 'mourn';
    heal(g, arms, soldiers(g, 1), dt, within3); for (const u of own) if (u.mine) { if (u.def !== own3()) u.def = own3(); u.x = u.post.x; u.y = u.post.y; } // the crowd does not push it away
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'Choose a stone thrower, then the place where the stone should fall. The western one also reaches the mound.'); ping(g, HEAP); }

    { const k = g.map.idx(O + 30, O + 64); if (g.map.block[k]) g.map.block[k] = 0; g.map.shifted(); } // a path past the mound: without it the mound shuts the only road, and he would ride round the whole mountain and past your gate

    for (const u of arms) if (!mourn && !T.late && u.firm === undefined) u.firm = true; // the men who were trained in the fort hold their places like the others

    // stones that have fallen
    for (const s of T.stones) if (g.time >= s.t) {
      s.done = 1; if (far(s, HEAP) < 2.7) { const was = T.mound; T.mound = Math.max(0, T.mound - SPOIL); if (was > 5 && !T.heap) { T.heap = 1; say(g, 'That was the mound: earth and wood roll down into the gorge.'); } continue; }
      if (N && !N.fled && T.leg && far(s, N) < 9 && N.hp > N.maxHp - 150) { const q = ROUND[T.leg]; const ahead = q && (s.x - N.x) * (q.x - N.x) + (s.y - N.y) * (q.y - N.y) > 0; T.miss = (T.miss || 0) + 1; say(g, T.miss % 2 && !ahead ? 'Too late! The stone fell behind him. Load again.' : 'Aim where he will be, not where he is.'); }
    }
    T.stones = T.stones.filter((s) => !s.done);

    // Nusrat Khan on his round: camp, mound, dead tree and back. He stays in his camp while your men are in the gorge.
    let ways = 10;
    const go = (u, p, slack, attack) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - p.x, u.order.y - p.y) > 2.5)) && --ways >= 0) g.cmdMove([u], p.x, p.y, attack); };
    if (N && T.s === 'ride') {
      const hit = N.hp < N.maxHp - 150, danger = out.some((u) => far(u, N) < 12 || (u.y > ROUND[4].y - 3 && u.x < ROUND[TREE].x + 4));
      if (hit) {
        T.s = 'hit'; T.t0 = g.time; N.fled = true; N.order = null; say(g, 'He is hit! They carry him to his tent.'); ping(g, N);
      } else if (danger && T.leg) { T.way = -1; }
      if (!hit) {
        const d = at('nusratkhan', 2.5); if (N.def !== d) N.def = d;
        if (T.rest > 0) { T.rest -= dt; if (T.rest <= 0 && !T.leg && danger) T.rest = 5; if (T.rest <= 0 && !T.leg) { T.leg = 1; T.way = 1; T.rode = (T.rode || 0) + 1; if (T.rode < 4) say(g, T.rode === 1 ? 'There he rides. At the dead tree in the ring he always stops and looks up at the walls. The southern stone thrower reaches it.' : 'He rides again.'); ping(g, N); } } else if (far(N, ROUND[T.leg]) < (T.leg && !N.order ? 3 : 1.3)) { // no order: his own men stand on the spot, and he has stopped beside them
          if (T.leg === TREE) { T.way = -1; T.rest = { easy: 8, standard: 6, hard: 2 }[g.difficulty]; } /* long enough for a hand that is new to it: a stone flies about three seconds */ else if (T.leg === 4) T.rest = 2; T.leg += T.way; if (T.leg < 1 && T.way < 0) { T.leg = 0; T.rest = 24; g.cmdMove([N], NUSRAT.x, NUSRAT.y, false); }
        }
        if (T.leg && T.rest <= 0) go(N, ROUND[T.leg], 0.6, false);
      }
    }
    if (N && N.fled) { const d = at('nusratkhan', 1.3); if (N.def !== d) N.def = d; if (far(N, NUSRAT) < 5) leave(g, N); else go(N, NUSRAT, 1, false); }
    if (T.s === 'hit' && g.time > T.t0 + 9) {
      T.s = 'mourn'; T.t0 = g.time; say(g, 'No drums in the camp today. Their general lies badly wounded.'); ping(g, KHAN); for (const u of all) if (u.storms || u.digs || u.climbs) { u.camp = u.storms ? 1 : 2; u.storms = u.digs = u.climbs = 0; const P = u.camp === 1 ? KHAN : NUSRAT; u.post = { x: P.x + (u.id % 7) - 3, y: P.y + 4 + (u.id % 5) }; u.order = null; }
      T.open = g.time + 12; const n = HELP3[g.difficulty]; ranks(g, 'rajput', 0, O + 58, O + 51.5, Math.round(16 * n), 8); ranks(g, 'horseman', 0, O + 66, O + 51.5, Math.round(10 * n), 5); ranks(g, 'spearman', 0, O + 52, O + 58, Math.round(12 * n), 6);
    }
    if (U && !mourn && (U.fled || U.hp < U.maxHp * 0.65)) { U.fled = false; U.hp = U.maxHp; if ((T.helps || 0) < 3 && g.time > (T.help || 0) && far(U, KHAN) < 9 && arms.filter((u) => far(u, KHAN) < 14).length > 3) { T.help = g.time + 18; T.helps = (T.helps || 0) + 1; for (const u of put(g, 'delhihorse', 1, KHAN.x + 1, KHAN.y - 3, many(g, 24), 7)) { u.camp = 1; u.post = { x: u.x, y: u.y }; } say(g, 'Nusrat Khan sends him help. Two armies at once are too many. First the stone!', true); } }
    if (T.open && g.time > T.open) { T.open = 0; say(g, 'The king’s lords stand ready with all their men. Now everybody rides out, and down to the camp of Ulugh Khan.'); }
    for (const u of arms) if (mourn && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 7) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.015 * dt); // a breath on the way
    // Ulugh Khan gives way when his camp is beaten, and stands once more on the road to Jhain, with Nusrat Khan's men beside him
    const tents = all.filter((u) => u.camp === 1 && u !== U && !u.fled); if (mourn && T.woken) T.host = Math.max(T.host || 0, tents.length);
    if (U && mourn && !T.road && !T.late) {
      if (T.woken && !T.mounted && tents.length < T.host * 0.55) { T.mounted = g.time; for (const [type, n, dx] of [['delhihorse', 12, 3], ['spearman', 8, -5], ['delhibow', 6, 8]]) for (const u of ranks(g, type, 1, KHAN.x + dx, KHAN.y - 5, many(g, n), 4)) { u.camp = 1; u.post = { x: u.x, y: u.y }; } say(g, 'Ulugh Khan’s riders have found their horses. Stand together!', true); }
      else if (T.mounted && g.time > T.mounted + 8 && tents.length <= T.host * 0.35) {
        T.road = g.time; T.t0 = g.time; rise(U, 0.6); for (const u of ranks(g, 'delhihorse', 1, JHAIN3.x, JHAIN3.y + 7, many(g, 8), 4)) u.camp = 1;
        for (const u of all.concat(mine(g, 1))) if (u.camp && !u.fled) { u.camp = 1; u.post = { x: JHAIN3.x + (u.id % 5) - 2, y: JHAIN3.y + (u.id % 6) - 1 }; u.order = null; u.path = null; } U.post = { x: JHAIN3.x, y: JHAIN3.y + 3 };
        cheer(g, 0.35); T.last = mine(g, 1).filter((u) => u.camp && !u.def.hero).length; say(g, 'Ulugh Khan gives up his camp. On the road to Jhain he gathers his men and those of Nusrat Khan once more. After him!'); ping(g, JHAIN3);
      } else { U.fled = false; U.hp = Math.max(U.hp, U.maxHp * 0.6); }
    }
    if (U && T.road && !T.late && (tents.length > T.last * 0.35 || g.time < T.road + 15)) { U.fled = false; U.hp = Math.max(U.hp, U.maxHp * 0.5); }
    if (U && T.late) { const n = all.filter((u) => !u.def.hero && !u.fled).length; T.both = Math.max(T.both || 0, n); if (n > T.both * 0.35) { U.fled = false; U.hp = Math.max(U.hp, U.maxHp * 0.5); } } // both armies have to be beaten then
    const away = T.road && g.time < T.road + 40; // on the way there nobody turns round

    if (mourn && g.time > T.t0 + (HOUR3[g.difficulty] || 170) + (T.road ? 60 : T.woken ? 40 : 0) && !T.late) { T.late = 1; T.next = g.time + 3; T.wave = 5; say(g, 'They have found new courage. Ulugh Khan leads both armies now, and they are coming.', true); }

    if (mourn && !T.woken && arms.filter((u) => far(u, KHAN) < 13).length > 5) { T.woken = 1; for (const [type, n, dx] of [['swordsman', 14, 5], ['archer', 8, 8], ['delhihorse', 6, -6]]) for (const u of ranks(g, type, 1, KHAN.x + dx, KHAN.y - 3, many(g, n), 5)) { u.camp = 1; u.post = { x: u.x, y: u.y }; } say(g, 'They run out of their tents and look for their arms.'); }

    // the mound, and those who build it
    const digs = all.filter((u) => u.digs), busy = digs.filter((u) => far(u, HEAP) < 4.5).length, war = !mourn && T.s !== 'hit';
    if (war) {
      if (T.mound < 100) T.mound = Math.min(100, T.mound + (dt * 100 / FULL) * (busy / BUILDERS)); T.more += dt;
      if (T.more > 26 && digs.length < BUILDERS) { T.more = 0; for (const u of put(g, 'spearman', 1, NUSRAT.x + 6, NUSRAT.y, Math.min(5, BUILDERS - digs.length), 3)) u.digs = 1; }
      if (T.mound > 45 && T.said < 2) { T.said = 2; say(g, 'They are building a mound against the wall. Do not forget it.', true); ping(g, HEAP); }
      if (T.mound >= 100 && !T.high) { T.high = 1; T.climb = 0; say(g, 'The mound is as high as the wall. They are climbing over!', true); ping(g, HEAP); } if (T.mound < 82) T.high = 0;
      if (T.high && (T.climb -= dt) <= 0) { T.climb = 15; for (const u of [...put(g, 'swordsman', 1, HEAP.x - 4, HEAP.y, many(g, 6), 3), ...put(g, 'archer', 1, HEAP.x - 6, HEAP.y, many(g, 3), 3)]) u.climbs = 1; }
    }
    heap(g, 'pile', T.mound < 4 ? 0 : T.mound < 40 ? 1 : T.mound < 80 ? 2 : 3, 31, 61);
    // Ulugh Khan tries the gate
    if ((war || T.late) && g.time > T.next && all.filter((u) => u.storms).length < (T.late ? 60 : 34)) { const k = T.late ? 5 : Math.min(4, T.wave++); T.next = g.time + 62; for (const [type, n] of Object.entries(k > 4 ? { swordsman: 18, spearman: 12, archer: 12, delhihorse: 10 } : { swordsman: 8 + 2 * Math.min(k, 2), spearman: 6 + 2 * Math.min(k, 2), archer: 5 + Math.min(k, 2) })) for (const u of put(g, type, 1, KHAN.x - 4, KHAN.y + 5, many(g, n), 5)) u.storms = 1; if (k < 2 || k > 4) { say(g, 'Ulugh Khan’s men are coming up the path to the gate.', true); ping(g, GATE3); } }

    for (const u of all) {
      if (u.type === 'nusratkhan') continue; barred(g, u, gate, within3); const close = arms.some((o) => far(o, u) < (within3(o) !== within3(u) && gate ? 5 : 8));
      if (u.camp) { const d = mourn && !T.late && u.type !== 'ulughkhan' ? sad(u.type) : UNITS[u.type]; if (u.def !== d) u.def = d; if (u.fled) { if (u.y > O + 86) leave(g, u); else go(u, spot(84.5, 88), 3, false); } else if (away && far(u, u.post) > 6) go(u, u.post, 3, false); else if (u === U && !mourn && !T.late && far(u, u.post) > 7) { if (!u.order || u.order.t === 'attack') g.cmdMove([u], u.post.x, u.post.y, false); } else if (out.some((o) => far(o, u) < 11)) hunt(g, [u]); else if (T.late && u.type !== 'ulughkhan' && u.id % 3) { u.camp = 0; u.storms = 1; } else if (!u.order && far(u, u.post) > 2.5) go(u, u.post, 2, false); continue; }
      if (u.escort) { if (N && !N.fled) { if (out.some((o) => far(o, u) < 6)) hunt(g, [u]); else go(u, { x: N.x - 1.6 * T.way, y: N.y }, 2.4, false); } else if (far(u, NUSRAT) < 6) leave(g, u); else go(u, NUSRAT, 3, false); continue; }
      if (u.digs) { if (out.some((o) => far(o, u) < 6)) hunt(g, [u]); else { const a = u.id * 2.4; go(u, { x: HEAP.x - 2.6 + Math.cos(a) * 1.3, y: HEAP.y + Math.sin(a) * 1.2 }, 1.8, false); } continue; }
      if (u.climbs && !within3(u)) { if (T.mound < 82) { u.climbs = 0; u.digs = 1; } else if (far(u, HEAP) < 3.4) { u.x = O + 33 + (u.id % 4); u.y = O + 58.4; u.px = u.x; u.py = u.y; u.order = null; u.path = null; } else go(u, { x: HEAP.x - 2.6, y: HEAP.y }, 1, false); continue; }
      if (close && (within3(u) || !gate || out.some((o) => far(o, u) < 8))) hunt(g, [u]); else if (gate && !within3(u)) { if (u.def.projectile && close) hunt(g, [u]); else if (!u.order || u.order.id !== gate.id) { if (far(u, GATE3) < 9) g.cmdAttack([u], gate); else go(u, { x: GATE3.x + 1.5, y: GATE3.y - 3 }, 4, true); } } else if (hall && (!u.order || u.order.id !== hall.id)) { if (far(u, HALL3) < 9) g.cmdAttack([u], hall); else go(u, HALL3, 4, true); }
    }

    const done = (end, over) => { T.end = end; g.over = over; };
    if (!H) return done('king', 'defeat'); if (!hall) return done('hall', 'defeat');
    if (!U || U.fled) { T.won = (T.won || 0) + dt; if (T.won <= dt) { say(g, 'Ulugh Khan is falling back towards Jhain.'); for (const u of all) { u.fled = true; u.order = null; if (!u.camp) u.camp = 1; } } if (T.won > 5) return done('won', 'victory'); }
  },

  rings(g) { const T = g.task, out = T.stones.map((s) => ({ x: s.x, y: s.y, r: 1.7, bad: true })); if (T.s === 'ride') out.push({ x: ROUND[TREE].x, y: ROUND[TREE].y, r: 1.4, name: 'The tree' }); if (T.road && !T.late) out.push({ x: JHAIN3.x, y: JHAIN3.y, r: 5, name: 'Road to Jhain', bad: true }); if (T.s === 'mourn' && !T.road && !T.late) out.push({ x: KHAN.x, y: KHAN.y, r: 10, bad: true, name: 'Camp of Ulugh Khan' }); return out; },

  tasks(g) {
    const T = g.task, gate = g.ents.find((b) => b.gate && !b.dead), hall = g.active.find((b) => b.type === 'town' && b.owner === 0 && !b.dead), U = mine(g, 1, 'ulughkhan')[0], out = [];
    out.push(T.s === 'ride' ? `Hit Nusrat Khan with a stone: ${T.leg ? (T.way > 0 ? 'he rides out' : 'he rides home') : 'he is in his camp'}` : T.road || T.late ? `Drive Ulugh Khan away${health(U)}` : T.s === 'hit' ? 'Nusrat Khan is hit' : 'Beat the men in the camp of Ulugh Khan');
    if (T.s === 'mourn' && !T.late) out.push(`Time to ride out: ${clock(T.t0 + (HOUR3[g.difficulty] || 170) + (T.road ? 60 : T.woken ? 40 : 0) - g.time)}`);
    if (T.s === 'ride') { for (const u of mine(g, 0, 'stonethrower')) if (u.mine > 1) out.push(`${u.mine < 3 ? 'Western' : 'Southern'} thrower: ${u.load > g.time ? `loading, ${Math.ceil(u.load - g.time)}` : 'ready'}`); out.push({ text: `The mound: ${Math.round(T.mound)}%`, bad: T.mound > 60 }); }
    out.push(gate ? `The gate holds${gate.hp < gate.maxHp ? health(gate) : ''}` : { text: 'The gate is broken', bad: true }, `Keep the hall standing${hall && hall.hp < hall.maxHp ? health(hall) : ''}`, `Keep Hammir Dev Chauhan safe${health(mine(g, 0, 'hammira')[0])}`); return out;
  },

  truth: '<b>What happened at Ranthambore:</b> Nusrat Khan came near the fort to direct the building of a mound, says Barani. A stone struck him, and he died two or three days later. That he rode the same round every day is our invention. According to later writers, Hammir Dev Chauhan then came out and drove Ulugh Khan back to Jhain. One of them gives him 200,000 men, which cannot be true. Amir Khusrau, the Sultan’s poet, speaks of about 10,000 horsemen. The success did not save the king, for now Sultan Alauddin came himself. A nephew tried to murder him on the way, and later a rebel seized Delhi behind his back. He still stayed.',
  ending(g) {
    if (g.over === 'victory') return ['The valley is empty', 'Nusrat Khan lay badly wounded, and Ulugh Khan had gone back to Jhain. For a while the valley below the rock was empty.'];
    return g.task.end === 'king' ? ['Hammir Dev Chauhan is wounded and carried away', 'Two armies were too many for one king outside his walls.'] : ['The hall has fallen', 'The hall had fallen while the stones were still in the air. Two armies were too many for one wall.'];
  },
};

// ================================================================ 4. The Last Gate, July 1301
// In truth Ranthambore fell. Here you win by holding out: the ramp of bags must be burnt three times, each time when it has come near the wall and enough men stand at the western tower; then the rains come.
// The grain runs out all the while. When it is gone, two generals lead their men away, and whoever stands close to them goes with them.
const RIM4 = [[33, 49], [39, 49], [39, 46], [50, 46], [50, 42], [81, 42], [81, 47], [91, 47], [91, 58], [50, 58], [50, 55], [37, 55], [37, 52], [33, 52]], HALL4 = spot(60, 50.5);
export const GATE4 = spot(56, 42.5), TOP = spot(45, 51.8), MINE = spot(62, 55.4), LOWER = spot(10.9, 51.1), RAN = spot(47.2, 80.8), RAMP = spot(45.5, 61.5), within4 = inside(RIM4);
const OLD = spot(66, 26), FOOT = spot(45.5, 67.6), PIT = spot(48, 75), CARRY = 14, NEAR = 68, LIT = 6, MEN = 5, TOLL = { easy: 4, standard: 6, hard: 7 }; // CARRY: how many carry bags; NEAR: from here on fire reaches the ramp; LIT: seconds the men need for it; TOLL: what a stone takes from it
const GROW = { easy: 135, standard: 128, hard: 112 }, EATEN = { easy: 285, standard: 250, hard: 230 }, RAINS = 330, SWAY = 2.6; // seconds for the whole ramp; seconds the grain lasts; the rains do not come sooner; how near a general his words reach (troops stand close: a wider ring takes the whole watch of the gate)
const TANKS4 = [['kund_sand', 59.5, 53.5], ['kund_sand', 68.5, 51.5], ['kund_sand', 84.5, 52.5]]; // the tanks of the fort
export const FORT4 = { rim: RIM4, within: within4, gate: GATE4, door: [54, 42], hall: [58, 48], watch: [58, 43], towers: [[89, 48], [34, 50], [40, 53], [48, 53], [66, 56]], town: [
  ['barracks', 63, 44], ['barracks', 67, 44], ['stable', 75, 45], ['storehouse', 65, 50], ['storehouse', 68, 50], ['market', 51, 49],
  ['house', 41, 47], ['house', 44, 47], ['house', 47, 47], ['house', 36, 50], ['house', 52, 56], ['house', 55, 56], ['house', 71, 56], ['house', 74, 56], ['house', 78, 56], ['house', 82, 56], ['house', 86, 56], ['house', 79, 49], ['house', 83, 49], ['house', 72, 44],
] };

export const lastgate = {
  names: NAMES, flags: FLAGS, weather: 'fair', folk: true, nobuild: true, notrain: true,
  village: { camp: { king: ['alauddin'], men: ['spearman', 'archer'], name: 'the camp of Sultan Alauddin Khalji' }, hall: 'own', folk: [], guard: 0.6, keep: ['stonethrower', 'mongolguest'], most: 95, foe: 'Sultan Alauddin Khalji', raises: { town: ['villager'], barracks: ['swordsman', 'spearman'], range: ['archer'], stable: ['rajput'] } },
  storm: (g) => { const T = g.task || {}; return T.rainAt ? Math.max(0, Math.min(1, (g.time - T.rainAt + 40) / 45)) : 0; },
  land: ran.with({ woods: 'hills', wells: 0, starts: [[58.4, 49.4], [47.2, 80.8]], sights: [['pavilion_g', 55.5, 47.5], ['well', 73.5, 51.5], ['cart', 67.5, 53.6], ['haystack', 78.5, 47], ['cart', 13.5, 47.6], ['cart', 14.2, 54.6], ['haystack', 7.5, 47.5], ['haystack', 52.5, 78.5], ...TANKS4] }),
  story: '<b>Hammir Dev Chauhan</b> still held the rock. The Sultan himself had come. His tents stood on the hill of Ran, and only a gorge lay between him and the wall. His men were filling it with bags of sand, one upon another. The king’s men had burnt the ramp, and the Sultan’s men had begun again. Inside, little grain was left. Two of the king’s generals talked too kindly of the Sultan’s camp. The king had offered to bring his guests to a safe place. Muhammad Shah refused. He ate what the king ate. Hold until the great rains come.',
  hint: 'Gather, build and train soldiers first. Destroy the ramp when it nears the wall, save grain, and do not give the best men to generals you doubt.',

  setup(g) {
    begin(g, { ramp: 30, burnt: 0, fire: 0, pause: 0, grain: 100, stones: [], up: [], climb: 0, wave: 0, next: 72, more: 0, mine: 0, mineAt: 140, oil: 0, said: 0, left: 0, rainAt: 0 });
    fortress(g, FORT4); for (const b of g.ents) if (b.gate) b.hp = b.maxHp = 1050; // the strongest gate of the rock
    clear(g, (e) => far(e, RAN) < 10 || far(e, OLD) < 6 || far(e, LOWER) < 8 || Math.abs(e.x - FOOT.x) < 4 && e.y > RAMP.y - 7 && e.y < RAN.y);
    for (const [x, y] of [[41, 78], [41, 82], [44, 85], [48, 86], [52, 84], [54, 80], [56, 76], [38, 86], [58, 83]]) calm(raise(g, 'camp', 1, O + x, O + y));
    for (const [x, y] of [[6, 48], [10, 46], [6, 52], [9, 56], [14, 57]]) calm(raise(g, 'camp', 1, O + x, O + y));
    heap(g, 'bag1', 1, 44, 63);
    put(g, 'hammira', 0, O + 57, O + 53); put(g, 'muhammadshah', 0, O + 55, O + 53); put(g, 'virama', 0, O + 59, O + 54); put(g, 'jaja', 0, O + 56, O + 46);
    ranks(g, 'rajput', 0, O + 63, O + 54.5, 6, 3); ranks(g, 'mongolguest', 0, O + 54.4, O + 54.4, 8, 4, 1.4);
    ranks(g, 'swordsman', 0, O + 65, O + 47.4, 12, 6); ranks(g, 'archer', 0, O + 42, O + 51.6, 12, 4, 1.3); ranks(g, 'spearman', 0, O + 57.4, O + 45.4, 8, 2);
    for (const [who, type, x, y] of [['ratipala', 'swordsman', 72, 48.6], ['ranamalla', 'spearman', 77, 52]]) { for (const u of [...put(g, who, 0, O + x, O + y - 1.6), ...ranks(g, type, 0, O + x, O + y, 8, 4)]) u.gen = who; }
    for (const u of soldiers(g, 0)) u.firm = true;
    for (const [x, y, d] of [[57, 47.6, 5], [49.4, 53.6, 3], [68.4, 54.4, 3]]) for (const u of put(g, 'stonethrower', 0, O + x, O + y)) { u.keeps = 1; u.firm = true; u.dir = d; u.mine = y < 52 ? 1 : x < 56 ? 2 : 3; u.post = { x: u.x, y: u.y }; u.load = 0; u.scanT = 1e9; u.def = own3(); }
    const post = (list) => { for (const u of list) { u.camp = 1; u.post = { x: u.x, y: u.y }; } };
    post(put(g, 'alauddin', 1, RAN.x + 1, RAN.y + 1)); post(ranks(g, 'guardsman', 1, RAN.x, RAN.y - 3, many(g, 10), 5)); post(ranks(g, 'delhihorse', 1, RAN.x + 7, RAN.y - 6, many(g, 12), 4)); post(ranks(g, 'archer', 1, RAN.x - 4, RAN.y - 6, many(g, 12), 6));
    post(ranks(g, 'delhihorse', 1, LOWER.x + 2, LOWER.y - 1, many(g, 5), 3)); post(ranks(g, 'spearman', 1, LOWER.x + 2, LOWER.y + 2, many(g, 8), 4));
    for (const [x, y] of [[40, 69], [52, 71]]) for (const u of put(g, 'stonethrower', 1, O + x, O + y)) { u.machine = 1; u.dir = 5; u.scanT = 1e9; }
    for (const u of put(g, 'spearman', 1, PIT.x, PIT.y, CARRY - 4, 4)) u.digs = 1;
    know(g, ran.open); mapped(g); for (const p of g.players) p.popCap = 160;
  },

  aim(g, u, x, y) { if (!u.mine) return false; throwAt(g, u, x, y, LOAD[g.difficulty], teller(g)); return true; },

  judge(g) {
    const T = g.task, H = hero(g, 'hammira', 'Hammir Dev Chauhan'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g); const M = mine(g, 0, 'muhammadshah')[0];
    const own = soldiers(g, 0), arms = own.filter((u) => !u.mine), out = arms.filter((u) => !within4(u)), all = mine(g, 1), foes = soldiers(g, 1), gate = g.ents.find((b) => b.gate && !b.dead), hall = g.active.find((b) => b.type === 'town' && b.owner === 0 && !b.dead), last = T.burnt >= 3, rain = T.rainAt && g.time >= T.rainAt;
    if (T.grain > 0) heal(g, arms, foes, dt, within4); else for (const u of arms) if (!u.def.hero && u.hp > u.maxHp * 0.4) u.hp -= u.maxHp * 0.0022 * dt; // hunger
    for (const u of own) if (u.mine) { if (u.def !== own3()) u.def = own3(); u.x = u.post.x; u.y = u.post.y; } // the crowd does not push it away
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'The ramp grows towards the western tower. Slow it with stones. When it is near, send men there to burn it.'); ping(g, TOP); }
    T.near = T.grain > 0 ? swayed(g).length : 0; // the player is told who they are and why their circle is red
    if (!T.doubt && g.time > 16 && T.grain > 0) { T.doubt = 1; const R = mine(g, 0, 'ratipala')[0]; say(g, 'Do not trust Ratipala and Ranamalla. Keep the other men out of their red circles, or they may go over to the Sultan with them.', true); if (R) ping(g, R); }

    // the ramp
    for (const s of T.stones) if (g.time >= s.t) { s.done = 1; if (Math.abs(s.x - RAMP.x) < 2.8 && s.y > RAMP.y - 6 && s.y < RAMP.y + 6 && T.ramp > 5) T.ramp = Math.max(5, T.ramp - TOLL[g.difficulty]); } T.stones = T.stones.filter((s) => !s.done);
    const digs = all.filter((u) => u.digs && !u.fled), at4 = arms.filter((u) => u.def.cls !== 'archer' && far(u, TOP) < 4.2).length, there = foes.some((u) => within4(u) && far(u, TOP) < 6);
    if (T.blaze) { for (const k of ['bag1', 'bag2', 'bag3']) { const b = T[k] && g.byId.get(T[k]); if (b) b.blaze = Math.min(1, (g.time - T.blaze) / 3); } if (g.time > T.blaze + 5) { T.blaze = 0; T.ramp = 0; T.pause = g.time + 7; } } else if (!rain) {
      if (g.time > T.pause) T.ramp = Math.min(100, T.ramp + (dt * 100 / GROW[g.difficulty]) * Math.min(1, digs.length / CARRY) * (last ? 1.5 : 1 + 0.12 * T.burnt));
      T.fire = T.ramp >= NEAR && at4 >= MEN && !there ? T.fire + dt : Math.max(0, T.fire - dt);
      if (T.ramp >= NEAR && !T.warned) { T.warned = 1; say(g, 'The ramp has reached the rocks below the western tower.', true); ping(g, TOP); }
      if (T.fire >= LIT) {
        T.blaze = g.time; T.fire = 0; T.warned = 0; T.high = 0; T.burnt++; say(g, T.burnt === 1 ? 'Fire and stones! The bags burst, and the sand runs down.' : T.burnt === 2 ? 'It burns a second time. On the hill of Ran they are already filling new bags.' : 'The third ramp slides down into the gorge.'); ping(g, RAMP);
        if (T.burnt === 3) { T.rainAt = Math.max(g.time + 62, RAINS); T.cloud = g.time + 8; }
      }
      if (T.ramp >= 100 && !T.high) { T.high = 1; T.climb = 0; say(g, 'They are over the wall at the western tower!', true); ping(g, TOP); } if (T.ramp < 85) T.high = 0;
      if (T.high && (T.climb -= dt) <= 0) { T.climb = 13; for (const u of [...put(g, 'swordsman', 1, FOOT.x, FOOT.y + 3, many(g, 6), 3), ...put(g, 'archer', 1, FOOT.x, FOOT.y + 5, many(g, 3), 3)]) u.climbs = 1; }
      T.more += dt; if (T.more > 17 && digs.length < CARRY) { T.more = 0; for (const u of put(g, 'spearman', 1, PIT.x, PIT.y + 1, Math.min(5, CARRY - digs.length), 5)) u.digs = 1; }
    }
    if (T.cloud && g.time > T.cloud) { T.cloud = 0; say(g, 'Clouds in the south. Hold the ramp once more!'); }
    if (rain && !T.wet) { T.wet = g.time; T.ramp = 0; say(g, 'Rain! The sandbags slide, and the lower camp stands in water.'); ping(g, RAMP); for (const u of foes) if (!within4(u) && !u.camp && !u.machine) { u.home = 1; u.order = null; } }
    heap(g, 'bag1', T.ramp > 4 || T.blaze ? 1 : 0, 44, 63); heap(g, 'bag2', T.ramp > 36 ? 2 : 0, 44, 60); heap(g, 'bag3', T.ramp >= NEAR ? 3 : 0, 44, 57);
    for (const u of T.up) if (g.time > u.t) { u.done = 1; put(g, u.type, 1, O + u.x, O + 53.2); } T.up = T.up.filter((u) => !u.done);

    // the grain, and the two generals
    if (T.grain > 0) {
      T.grain = Math.max(0, T.grain - (dt * 100 / EATEN[g.difficulty]) * (T.grain < 50 ? 0.85 : 1.15));
      if (T.grain < 50 && T.said < 2) { T.said = 2; say(g, 'Half of the grain is gone. Everyone eats once a day now.', true); }
      if (!T.raid && out.filter((u) => far(u, LOWER) < 6).length > 3 && !foes.some((u) => far(u, LOWER) < 7)) { T.raid = 1; T.grain = Math.min(100, T.grain + 35); say(g, 'Grain from the baggage of the Sultan! It will last some days longer.'); }
      if (T.grain <= 0) {
        const with2 = new Set(swayed(g)), chiefs = own.filter((u) => u.gen && u.def.hero), gone = arms.filter((u) => u.gen || with2.has(u));
        for (const u of gone) { u.fled = true; u.gone = 1; u.order = null; T.turned = T.turned || {}; if (!u.def.hero) T.turned[u.type] = (T.turned[u.type] || 0) + 1; }
        T.left = g.time; say(g, 'The grain is gone. Ratipala and Ranamalla have led their men out.', true); if (chiefs[0]) ping(g, chiefs[0]); T.still = g.time + 9; T.join = g.time + 45; if (!T.mine) T.mineAt = Math.max(T.mineAt, g.time + 80); // one blow at a time: the next tunnel only when those who changed sides have been met at the gate
      }
    }
    for (const u of mine(g, 0)) if (u.gone) { if (!within4(u) || (!gate && far(u, GATE4) < 4)) { if (far(u, GATE4) > 5) { leave(g, u); continue; } } if (!u.order) g.cmdMove([u], OLD.x, OLD.y, false); }
    if (T.still && g.time > T.still) { T.still = 0; if (M) { say(g, 'Muhammad Shah stands at the gate. “I am still here,” he says.'); cheer(g, 0.25); ping(g, M); } }
    if (T.join && g.time > T.join) { T.join = 0; for (const [type, n] of Object.entries(T.turned || {})) for (const u of put(g, type, 1, OLD.x, OLD.y + 3, n, 6)) u.storms = 1; }

    // those who dig: men with burning oil must stand above the tunnel in time
    if (g.time > T.mineAt && !rain) { if (!T.mine) { T.mine = g.time; T.oil = 0; say(g, 'They are digging below the wall. Pour burning oil into the tunnel!', true); ping(g, MINE); }
      T.oil = arms.filter((u) => far(u, MINE) < 3.6).length >= 3 ? T.oil + dt : 0;
      if (T.oil >= 5) { T.mine = 0; T.mineAt = g.time + 125; say(g, 'Smoke comes out of the hill. Nobody digs there any more.'); } else if (g.time > T.mine + 48) { T.mine = 0; T.mineAt = g.time + 125; for (const [type, n] of [['swordsman', T.left ? 5 : 9], ['spearman', T.left ? 2 : 5]]) for (const u of ranks(g, type, 1, MINE.x, MINE.y - 1, many(g, n), 4)) u.storms = 1; say(g, 'They come up out of the ground, inside the wall!', true); ping(g, MINE); } }

    // the gate
    if (!rain && g.time > T.next && foes.filter((u) => u.storms).length < 30) { const k = T.wave++; T.next = g.time + 74; for (const [type, n] of Object.entries({ swordsman: 6 + 1.5 * k, spearman: 5 + 0.7 * k, archer: 4 + 0.6 * k })) for (const u of put(g, type, 1, OLD.x - 1, OLD.y + 2, many(g, n), 5)) u.storms = 1; if (k < 2) { say(g, 'They are coming up the path to the gate as well.', true); ping(g, GATE4); } }

    let ways = 12;
    const go = (u, p, slack, attack) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - p.x, u.order.y - p.y) > 2.5)) && --ways >= 0) g.cmdMove([u], p.x, p.y, attack); };
    for (const u of all) {
      if (u.machine) { const d = u.def.range === 19 ? u.def : at19(); if (u.def !== d) u.def = d; if (!rain && !u.order) { const prey = arms.filter((o) => far(o, u) < 18.5); if (prey.length) g.cmdAttack([u], prey[Math.floor(g.rnd() * prey.length)]); } else if (u.order && u.order.t === 'attack') { const t = g.byId.get(u.order.id); if (!t || t.dead || far(t, u) > 19 || rain) { u.order = null; u.path = null; } } continue; }
      if (u.camp) { if (out.some((o) => far(o, u) < 10)) hunt(g, [u]); else if (!u.order && far(u, u.post) > 2.5) go(u, u.post, 2, false); continue; }
      if (u.home) { if (far(u, u.y > O + 60 ? RAN : OLD) < 9) leave(g, u); else go(u, u.y > O + 60 ? RAN : OLD, 5, false); continue; }
      if (u.digs) { if (out.some((o) => far(o, u) < 6)) hunt(g, [u]); else { const q = u.full ? { x: FOOT.x - 2 + (u.id % 5), y: FOOT.y + (u.id % 2) } : { x: PIT.x - 3 + (u.id % 7), y: PIT.y + (u.id % 3) }; if (far(u, q) < 1.6) { u.full = u.full ? 0 : 1; u.order = null; } else go(u, q, 1, false); } continue; }
      if (u.climbs) { if (T.ramp < 85) { u.climbs = 0; u.digs = 1; } else if (far(u, FOOT) < 2.6) { T.up.push({ type: u.type, t: g.time + 5, x: 43 + (u.id % 5) }); leave(g, u); } else go(u, FOOT, 1, false); continue; }
      barred(g, u, gate, within4); const here = within4(u), close = arms.some((o) => far(o, u) < (within4(o) !== here && gate ? 5 : 8));
      if (close && (here || !gate || u.def.projectile || out.some((o) => far(o, u) < 8))) hunt(g, [u]); else if (gate && !here) { if (!u.order || u.order.id !== gate.id) { if (far(u, GATE4) < 9) g.cmdAttack([u], gate); else go(u, { x: GATE4.x + 1.5, y: GATE4.y - 3 }, 4, true); } } else if (hall && (!u.order || u.order.id !== hall.id)) { if (far(u, HALL4) < 9) g.cmdAttack([u], hall); else go(u, HALL4, 4, true); }
    }

    const done = (end, over) => { T.end = end; g.over = over; };
    if (!H) return done('king', 'defeat'); if (!hall) return done('hall', 'defeat');
    const held = manned(g, foes.filter((u) => u.storms)); if (T.wet && g.time > T.wet + 7) { if (held) return done('won', 'victory'); unmanned(g, 'the gate'); }
  },

  rings(g) {
    const T = g.task, out = T.stones.map((s) => ({ x: s.x, y: s.y, r: 1.7, bad: true })); if (T.ramp >= NEAR && !T.blaze) out.push({ x: TOP.x, y: TOP.y, r: 4.2, name: 'Above the ramp' }); if (T.mine) out.push({ x: MINE.x, y: MINE.y, r: 3.6, name: 'The mine' });
    for (const u of mine(g, 0)) if (!u.fled && u.gen && u.def.hero) out.push({ x: u.x, y: u.y, r: SWAY, bad: true }); return out;
  },

  tasks(g) {
    const T = g.task, gate = g.ents.find((b) => b.gate && !b.dead), hall = g.active.find((b) => b.type === 'town' && b.owner === 0 && !b.dead), out = [];
    out.push(T.blaze ? 'The ramp burns' : T.ramp >= NEAR ? { text: T.fire > 0 ? `They set the ramp on fire: ${Math.round((T.fire / LIT) * 100)}%` : `${MEN} men to the western tower: burn the ramp!`, bad: true } : `The ramp: ${Math.round(T.ramp)}%`);
    out.push(T.rainAt ? (T.wet ? 'The great rains have come' : `Hold until the great rains: ${clock(T.rainAt - g.time)}`) : `Destroy the ramp three times: ${T.burnt} of 3`);
    if (T.mine) out.push({ text: `3 men with oil above the tunnel: ${Math.ceil(T.mine + 48 - g.time)}`, bad: true });
    out.push(T.grain > 0 ? { text: `Grain: ${Math.ceil(T.grain)}%`, bad: T.grain < 30 } : { text: 'The grain is gone', bad: true });
    if (T.near) out.push({ text: `${T.near} of the king’s men ${T.near > 1 ? 'stand' : 'stands'} too close to Ratipala and Ranamalla`, bad: true });
    for (const u of mine(g, 0, 'stonethrower')) if (u.mine === 2) out.push(`Stone thrower: ${u.load > g.time ? `loading, ${Math.ceil(u.load - g.time)}` : 'ready'}`);
    out.push(gate ? `The gate holds${gate.hp < gate.maxHp ? health(gate) : ''}` : { text: 'The gate is broken', bad: true }); if (hall && hall.hp < hall.maxHp) out.push(`Keep the hall standing${health(hall)}`);
    out.push(`Keep Hammir Dev Chauhan safe${health(mine(g, 0, 'hammira')[0])}`); return out;
  },

  truth: '<b>What happened in July 1301:</b> Ranthambore fell. Two generals had gone over to Sultan Alauddin, and by his own poet’s words one grain of rice cost two grains of gold. The women of the fort chose to die in the fire, the jauhar, rather than be captured. Hammir Dev Chauhan led his last few men out and died; so did his brother Virama. It is told that the Sultan found Muhammad Shah wounded and asked what he would do if he were healed. Kill you, he said, and make the king’s son king. He was put to death, but buried with honour. The generals who had changed sides were reportedly put to death as well. The rains came, but the Sultan stayed.',
  ending(g) {
    if (g.over === 'victory') return ['The great rains have come', 'The great rains had come, and the ramp slid back into the gorge. The gate had been held until the rains.'];
    return g.task.end === 'king' ? ['Hammir Dev Chauhan is wounded and carried away', 'Hammir Dev Chauhan was wounded on the ramp and carried inside, and his guests stood beside him to the end. Ranthambore belonged to the Sultan.'] : ['The hall has fallen', 'The hall was lost, and with it the last gate. Ranthambore belonged to the Sultan.'];
  },
};
// who stands so near the two generals that he will go over with them
const swayed = (g) => { const own = soldiers(g, 0), chiefs = own.filter((u) => u.gen && u.def.hero && !u.fled); return chiefs.length ? own.filter((u) => !u.mine && !u.gen && !u.def.hero && chiefs.some((c) => far(c, u) < SWAY)) : []; };
const at19 = () => (longer ||= { ...UNITS.stonethrower, range: 19, cooldown: 13, speed: 0 }); let longer = null; // from the edge of Ran they reach the western tower
