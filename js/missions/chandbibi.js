// The campaign of Sultana Chand Bibi of Ahmadnagar. Stories: docs/writing/chandbibi.json (they are spoken: whoever changes one must have it recorded again). The ground: docs/places/ahmednagar.md, sonpet.md.
import { UNITS } from '../data.js';
import plain from '../lands/ahmednagar.js';
import river from '../lands/sonpet.js';
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, leave, alive, atLeast, until } from './kit.js';
import { cheer, many, far, begin, know, mapped, ping, spot, calm } from './pratap_land.js';

const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' ? 2.6 : 1.5) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const made = new Map(), like = (type, key, change) => { const k = type + ':' + key; if (!made.has(k)) made.set(k, { ...UNITS[type], ...change(UNITS[type]) }); return made.get(k); }; // the same man, stronger or weaker for a while
const wear = (u, d) => { if (u.def !== d) u.def = d; };
const homes = (g, o, list) => { for (const [type, x, y] of list) calm(raise(g, type, o, Math.floor(O + x), Math.floor(O + y))); };
const post = (list, mark) => { for (const u of list) { Object.assign(u, mark); u.post = { x: u.x, y: u.y }; } return list; };
const walker = (g, ways = 10) => (u, p, slack, attack) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - p.x, u.order.y - p.y) > 4)) && --ways >= 0) g.cmdMove([u], p.x, p.y, attack); };

// ================================================================ 1. The Breach, December 1595 to February 1596. First one listens: along the wall lie five places, and at three of them somebody digs. A man who stands still there hears it.
// Two mines can be found and emptied; the last one goes off. Then a night begins. The gap is closed piece by piece from both ends, but only where nobody stands: who sends everybody into the gap has a gap in the morning.
// Chand Bibi has to stand near it. Without her the men lose heart.
export const RIM = [[72, 45], [72, 47], [76, 47], [76, 50], [77, 50], [77, 58], [76, 58], [76, 60], [74, 60], [74, 63], [73, 63], [73, 65], [71, 65], [71, 68], [69, 68], [69, 71], [63, 71], [63, 68], [59, 68], [59, 65], [55, 65], [55, 63], [54, 63], [54, 60], [52, 60], [52, 54], [54, 54], [54, 52], [55, 52], [55, 50], [59, 50], [59, 47], [64, 47], [64, 45]];
export const within = (u) => { const x = u.x - O - 0.5, y = u.y - O - 0.5; let c = false; for (let i = 0, j = RIM.length - 1; i < RIM.length; j = i++) { const [ax, ay] = RIM[i], [bx, by] = RIM[j]; if (ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax) c = !c; } return c; };
export const EARS = [[74.3, 48.7], [74.4, 58.4], [72.2, 61.6], [69.4, 66.4], [66, 47.2]].map(([x, y]) => spot(x, y)); // where one can put an ear to the ground
const CELLS = [51, 56, 52, 55, 53, 54]; // the gap in the wall at x = 77, in the order in which it is closed: from both ends to the middle
export const GAP = spot(77.5, 54), COURT = spot(73.4, 54), PALACE = spot(65, 57);
const MURAD = spot(92, 54), FUSE = 128, NIGHT = 500, HEARS = 4, EMPTY = 14, NEEDS = 4, NEAR = 8, HOLDERS = 8; // when the powder is lit; how long the night is; seconds to hear and to empty, and by how many; how near she has to be; so many of them inside, and the fort is lost
const REST = { easy: 1.15, standard: 1.25, hard: 1.2 }; // how much more time lies between two storms
const BREAKS = { easy: 34, standard: 30, hard: 26 }; // so many seconds may too many of them stand inside before the fort is lost
const STORM = { easy: 0.8, standard: 0.8, hard: 0.85 }; // how many come in a storm
const HANDS = 6; // so many work on the wall at once
const PACE = { easy: 22, standard: 29, hard: 30 }; // seconds until there is stone and clay for the next piece
const WAVES = [{ t: 16, swordsman: 9, spearman: 5 }, { t: 52, swordsman: 8, archer: 7 }, { t: 92, spearman: 10, matchlockman: 6, swordsman: 5 }, { t: 134, swordsman: 13, archer: 7 }, { t: 178, spearman: 9, swordsman: 9, matchlockman: 6 }, { t: 222, swordsman: 15, spearman: 8, archer: 7 }, { t: 262, swordsman: 12, spearman: 8 }, { t: 312, swordsman: 11, spearman: 7, archer: 5 }];
const blow = (g, x, y) => { const b = g.byId.get(g.map.occ[g.map.idx(O + x, O + y)]); if (b && b.type === 'wall') g.kill(b); for (const u of soldiers(g, 0)) if (far(u, spot(x + 0.5, y + 0.5)) < 1.8) u.hp = Math.max(1, u.hp - 30); };

export const ahmednagar = {
  names: ['Ahmadnagar', 'Mughals'], flags: ['ahmadnagar', 'mughal'], weather: 'fair', nobuild: true, notrain: true,
  village: { hall: 'own', folk: [], guard: 0.6, most: 90, foe: 'The storming party', camp: { at: [118, 47], name: 'the camp of Prince Murad' }, raises: { town: ['villager'], barracks: ['swordsman', 'spearman', 'matchlockman'], range: ['archer'] } },
  land: plain.with({ woods: 'plains', wells: 0, starts: [[65, 57], [92, 54]], sights: [['well', 59.5, 56.5], ['well', 69.5, 51.5], ['well', 70.5, 61.5], ['well', 61.5, 64.5], ['cart', 88.5, 60.5], ['cart', 95.5, 49.5], ['haystack', 93.5, 61.5]] }),
  story: 'Ahmadnagar had too many kings. Four parties each wanted a different one, and one of them had called in the Mughal army. Now it lay around the fort, under Prince Murad, and the man who had called it wished that he had not. <b>Sultana Chand Bibi</b> held the fort. She had once ruled Bijapur for a king who was too young, and now she held Ahmadnagar for a small boy, her brother’s grandson. The enemy was digging under the wall and filling the holes with powder. Find the mines. And if the wall falls, somebody must stand in the gap.',
  hint: 'Gather, build and train soldiers first. Find the mines before they go off, then hold the gap while the masons build.',

  setup(g) {
    begin(g, { s: 'dig', said: 0, found: 0, wave: 0, cell: 0, next: 0, t1: 0, away: 0, mines: [] });
    clear(g, (e) => within(e) || far(e, GAP) < 13 || far(e, MURAD) < 9 || RIM.some(([x, y]) => far(e, spot(x, y)) < 3));
    const wall = (x, y) => { if (g.canPlace(0, 'wall', O + x, O + y, true)) calm(g.addBuilding('wall', 0, O + x, O + y, true)); };
    calm(g.addBuilding('gate_y', 0, O + 52, O + 55, true));
    RIM.forEach(([x, y], i) => { const [a, b] = RIM[(i + 1) % RIM.length]; for (let n = Math.max(Math.abs(a - x), Math.abs(b - y)), k = 0; k < n; k++) wall(x + Math.sign(a - x) * k, y + Math.sign(b - y) * k); });
    homes(g, 0, [['town', 62, 54], ['house', 57, 60], ['house', 60, 61], ['house', 57, 52], ['house', 64, 64], ['house', 67, 61], ['house', 61, 49], ['storehouse', 66, 50], ['barracks', 64, 67]]);
    for (const [x, y] of [[88, 47], [92, 45], [96, 48], [97, 53], [97, 58], [94, 61], [89, 62]]) calm(raise(g, 'camp', 1, Math.floor(O + x), Math.floor(O + y)));
    const C = put(g, 'chandbibi', 0, PALACE.x + 3, PALACE.y + 2)[0]; C.umbrella = true;
    ranks(g, 'swordsman', 0, O + 68.6, O + 52.4, 15, 5); ranks(g, 'spearman', 0, O + 61, O + 58.4, 12, 6); ranks(g, 'archer', 0, O + 62.5, O + 51.4, 12, 6, 1.3); ranks(g, 'matchlockman', 0, O + 57, O + 56.4, 6, 3); put(g, 'villager', 0, O + 68, O + 57.6, 12, 4);
    const five = EARS.map((_, k) => k).sort((a, b) => ((g.seed * 7919 + a * 104729) % 97) - ((g.seed * 7919 + b * 104729) % 97)); g.task.mines = EARS.map((_, k) => ({ dug: five.indexOf(k) < 2 ? 1 : 0, ear: 0, heard: 0, out: 0, done: 0 })); g.task.hearing = EARS.map((e) => ({ x: e.x, y: e.y, r: 1.6 }));
    const M = put(g, 'murad', 1, MURAD.x + 2, MURAD.y)[0]; M.umbrella = true; post([M], { camp: 1 }); post(ranks(g, 'mughalhorse', 1, MURAD.x, MURAD.y - 4, many(g, 8), 4), { camp: 1 }); post(ranks(g, 'swordsman', 1, MURAD.x - 1, MURAD.y + 4, many(g, 10), 5), { camp: 1 });
    know(g, plain.open); mapped(g); for (const p of g.players) p.popCap = 160;
  },

  judge(g) {
    const T = g.task, C = hero(g, 'chandbibi', 'Sultana Chand Bibi'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), men = mine(g, 0), masons = mine(g, 0, 'villager'), foes = soldiers(g, 1), done = (end, over) => { T.end = end; g.over = over; };
    if (!C) return done('queen', 'defeat');
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'They are digging under the wall. Send men to the five places and let them listen.'); for (const e of EARS) ping(g, e); }

    if (T.s === 'dig') {
      T.mines.forEach((m, k) => {
        const here = men.filter((u) => far(u, EARS[k]) < 2.6 && !u.housed); if (m.done) return;
        if (!m.heard) { m.ear = here.some((u) => !u.order || u.order.t !== 'move') ? m.ear + dt : 0; if (m.ear >= HEARS) { m.heard = 1; if (m.dug) { say(g, 'Put your ear to the ground. Somebody is digging there.', true); ping(g, EARS[k]); } else { m.done = 2; say(g, 'Nothing to hear here. Try the next place.'); } } return; }
        const n = here.length; if (n >= NEEDS) m.out += dt * Math.min(1.6, n / 6); if (m.out < EMPTY) return;
        m.done = 1; T.found++; ping(g, EARS[k]); if (T.found > 1) { T.boom = g.time + 14; say(g, 'The second one too! But the third is lit. Everybody away from the wall!', true); } else say(g, 'The powder is out of the first mine. Fill it with earth and stones!');
      });
      if (T.said < 2 && g.time > FUSE - 25) { T.said = 2; say(g, 'It has grown quiet below the wall. They are laying the fuse!', true); }
      if (g.time > (T.boom || FUSE)) { // the last mine, and every one that nobody found
        T.s = 'night'; T.hearing = null; T.t1 = g.time; T.next = g.time + 12; T.cells = CELLS.map((y) => [77, y]);
        for (const [x, y] of T.cells) blow(g, x, y); const left = T.mines.filter((m) => m.dug && !m.done).length; if (left) { T.cells.push([77, 57], [77, 50]); for (const [x, y] of T.cells.slice(6)) blow(g, x, y); if (left > 1) { T.cells.push([76, 49], [76, 48]); for (const [x, y] of T.cells.slice(8)) blow(g, x, y); } T.cells.reverse(); }
        ping(g, GAP); say(g, 'The wall is down! A gap as wide as a street!', true); T.scared = 1;
        for (const u of own) if (u !== C && far(u, GAP) < 13) g.cmdMove([u], PALACE.x + 4 + (u.id % 3), PALACE.y - 2 + (u.id % 5), false);
      }
      for (const u of foes) if (own.some((o) => far(o, u) < 8)) hunt(g, [u]); else if (!u.order && far(u, u.post) > 2) g.cmdMove([u], u.post.x, u.post.y, false);
      return;
    }

    // ---- the night
    const t = g.time - T.t1, by = far(C, GAP) < NEAR; T.away = by ? 0 : T.away + dt;
    if (T.scared && by) { T.scared = 0; cheer(g, 0.25); say(g, 'The Sultana is standing in the gap. Those who had fled are coming back.'); for (const u of own) if (u !== C && !u.order) g.cmdMove([u], COURT.x - 1 + (u.id % 3), COURT.y - 3 + (u.id % 7), true); }
    if (C.housed) T.lone = 0; else if (!T.scared && T.away > 12 && !T.lone) { T.lone = 1; say(g, 'The men in the gap look round for the Sultana.', true); } if (by) T.lone = 0;
    for (const u of own) if (u !== C) wear(u, T.scared || T.lone ? like(u.type, 'low', (d) => ({ atk: d.atk * 0.6 })) : C.housed && T.away > 12 ? like(u.type, 'safe', (d) => ({ atk: d.atk * 0.88 })) : far(u, C) < 10 ? like(u.type, 'high', (d) => ({ atk: d.atk * 1.2, armor: (d.armor || 0) + 1 })) : UNITS[u.type]);

    // the masons: one piece after another, and only where nobody stands
    const at = (c) => g.byId.get(g.map.occ[g.map.idx(O + c[0], O + c[1])]), up = T.cells.filter((c) => { const b = at(c); return b && b.type === 'wall' && b.built; }), begun = T.cells.map(at).filter((b) => b && b.type === 'wall' && !b.built);
    T.up = up.length; if (begun.length > 1 || T.cells.every((c) => at(c))) T.way = 0;
    if (g.time > T.next && begun.length < 2) {
      const c = T.cells.find((q) => !at(q)); // the next hole
      if (c && (T.wave >= WAVES.length || T.cells.filter((q) => !at(q)).length > 1)) { // the last hole is closed only when the last storm has come
        const p = spot(c[0] + 0.5, c[1] + 0.5), crowd = (foes.some((u) => far(u, p) < 7) || men.filter((u) => far(u, p) < 2.2).length > 11 ? men.concat(foes) : foes).filter((u) => far(u, p) < 1.3).length; /* when no enemy is near, the men step aside by themselves, if they are not too many */
        T.way = crowd > 1 ? men.filter((u) => far(u, p) < 1.3).length : 0; if (crowd > 1) { if (g.time > (T.told || 0)) { T.told = g.time + 25; say(g, 'Make room for the masons. They need stones and clay.', true); } } else { const b = g.addBuilding('wall', 0, O + c[0], O + c[1], false); if (b) { g.stepAside([b]); T.next = g.time + PACE[g.difficulty]; begun.push(b); } }
      }
    }
    // In the village the villagers are at the trees and in the mine, and the wall would wait for ever: the six nearest come by themselves and go back to their work afterwards. Whoever has been sent somewhere else is left alone.
    if (begun.length) {
      const on = (u) => u.order && u.order.t === 'build' && begun.some((b) => b.id === u.order.id), hands = masons.filter((u) => !u.housed && !u.fled && !on(u) && (!u.order || ['gather', 'return'].includes(u.order.t) || (u.order.t === 'build' && T.cells.some((c) => far(u, spot(c[0] + 0.5, c[1] + 0.5)) < 4)))).sort((a, b) => far(a, begun[0]) - far(b, begun[0]));
      for (const u of hands.slice(0, Math.max(0, HANDS - masons.filter(on).length))) g.cmdBuild([u], begun.reduce((m, e) => (far(e, u) < far(m, u) ? e : m)));
      if (!masons.length && g.time > (T.none || 0)) { T.none = g.time + 40; say(g, 'Nobody is left to build the wall. Train villagers in the Royal Hall.', true); }
    }
    if (!T.high && T.up >= T.cells.length - 2 && T.wave >= WAVES.length - 1) { T.high = 1; say(g, 'It is getting light. The wall is as high as a man!'); }

    // they come over the ditch where it has been filled
    const w = WAVES[T.wave]; if (w && t > w.t * REST[g.difficulty]) { T.wave++; let k = 0; for (const type of ['swordsman', 'spearman', 'archer', 'matchlockman']) if (w[type]) for (const u of ranks(g, type, 1, MURAD.x - 5, MURAD.y - 2 + 3 * k++, band(g, w[type] * STORM[g.difficulty]), 5)) u.storm = 1; if (T.wave > 1) say(g, T.wave === WAVES.length ? 'The last storm before the morning!' : 'They are coming over the filled ditch again.', true); ping(g, spot(83, 53)); }
    if (!T.help && t > 118) { T.help = 1; for (const u of ranks(g, 'swordsman', 0, O + 58, O + 57, 10, 2)) g.cmdMove([u], COURT.x - 2, COURT.y, true); say(g, 'Raja Ali Khan of Khandesh serves the Mughals and looks the other way. Friends have slipped into the fort.'); ping(g, spot(56, 57)); }
    const go = walker(g), inside = foes.filter(within), hole = T.cells.some((c) => !at(c)); T.in = inside.length;
    for (const u of foes) {
      const close = own.some((o) => far(o, u) < (u.camp ? 8 : 6) && (within(o) === within(u) || hole));
      if (u.camp) { if (close) hunt(g, [u]); else if (!u.order && far(u, u.post) > 2) g.cmdMove([u], u.post.x, u.post.y, false); continue; }
      if (close) hunt(g, [u]); else if (within(u)) go(u, COURT, 3, true); else { const b = begun[0] || (hole ? null : T.cells.map(at)[u.id % T.cells.length]); if (b && far(u, GAP) < 5 && !u.def.projectile) { if (!u.order) g.cmdAttack([u], b); } else go(u, hole ? spot(76, 54) : GAP, 2, true); }
    }
    if (T.in >= HOLDERS) { T.hold = (T.hold || 0) + dt; if (!T.alarm) { T.alarm = 1; say(g, 'They are through the gap! Drive them out!', true); } } else { T.hold = Math.max(0, (T.hold || 0) - dt * 2); if (!T.in) T.alarm = 0; }
    if (T.hold > BREAKS[g.difficulty]) return done('in', 'defeat');
    if (T.up === T.cells.length && T.wave < WAVES.length) { if (!T.early) { T.early = 1; say(g, 'The gap is closed, but they will come again before the morning. Hold the wall!', true); } } else if (T.up === T.cells.length) { T.won ||= g.time; for (const u of foes) if (u.storm && !within(u)) { u.fled = true; g.cmdMove([u], MURAD.x + 4, MURAD.y, false); } if (g.time > T.won + 6 && !T.in) return done('won', 'victory'); } else T.won = 0;
    if (t > NIGHT + 8) return done('dawn', 'defeat');
  },

  night: (g) => { const T = g.task || {}; return T.t1 ? Math.max(0, Math.min(1, (g.time - T.t1) / 20, (T.t1 + NIGHT - g.time) / 40, T.won ? 1 - (g.time - T.won) / 6 : 1)) : 0; },
  lights: (g) => [{ x: COURT.x + 1, y: COURT.y - 3.4, r: 5 }, { x: COURT.x + 1, y: COURT.y + 4, r: 5 }, { x: PALACE.x, y: PALACE.y, r: 5 }, ...g.ents.filter((e) => e.type === 'camp' && !e.dead).map((e) => ({ x: e.x, y: e.y, r: 2.6 }))],
  rings: (g) => (g.task.s === 'dig' ? g.task.mines.flatMap((m, k) => (m.done ? [] : [{ x: EARS[k].x, y: EARS[k].y, r: 2.6, name: 'Listen here', bad: !!m.heard }])) : []),

  tasks(g) {
    const T = g.task, C = mine(g, 0, 'chandbibi')[0], out = [];
    if (T.s === 'dig') {
      const m = T.mines.find((q) => q.heard && !q.done); out.push(`Mines emptied: ${T.found} of 2`); if (m) out.push({ text: `${NEEDS} people or more: carry the powder out`, bar: Math.min(1, m.out / EMPTY) }); else if (T.found < 2) out.push('Listen: let somebody stand still in a ring');
      out.push({ text: `They light the fuse in ${clock(Math.max(0, (T.boom || FUSE) - g.time))}`, bad: true });
    } else {
      out.push({ text: `The wall: ${T.up || 0} of ${T.cells.length} pieces`, bar: (T.up || 0) / T.cells.length }, T.way > 1 && (T.up || 0) < T.cells.length ? { text: `${T.way} of your people stand in the gap. The masons need room there`, bad: true } : 'Fight behind the gap: the masons need room in it', { text: `Close it before morning: ${clock(Math.max(0, T.t1 + NIGHT - g.time))}`, bad: g.time > T.t1 + NIGHT - 60 });
      if (T.in > 2) out.push({ text: `${T.in} enemies are inside`, bad: true }); if (T.scared || T.lone) out.push({ text: 'Bring the Sultana to the gap', bad: true });
    }
    out.push(`Keep Sultana Chand Bibi safe${health(C)}`); return out;
  },
  risks: (g) => { const T = g.task; return [T.hold > 0 && { text: `Fort lost in ${Math.ceil(Math.max(0, BREAKS[g.difficulty] - T.hold))}`, bad: true, more: true }, alive('Sultana Chand Bibi', mine(g, 0, 'chandbibi')[0]), T.s === 'dig' ? until('Fuse', (T.boom || FUSE) - g.time) : until('Morning', T.t1 + NIGHT - g.time)]; },

  truth: '<b>What happened at Ahmadnagar:</b> in February 1596 a mine blew down a piece of wall about 25 metres long. The defenders had emptied two others. The attacks failed, and by dawn the wall stood two metres high again. Ferishta, who lived in the Deccan then, writes that Sultana Chand Bibi stood there in armour, with a veil and a drawn sword. Another writer of the time says that she refused to let elephants be placed before her as a shield. That she fired coins when the shot ran out is tradition. Both sides were hungry, and help was near. In the peace she gave up Berar and kept Ahmadnagar.',
  ending: (g) => (g.over === 'victory' ? ['The wall stands', 'The sun came up, and there was a wall where the gap had been. Until that day they had called her Lady. Now even the enemy said Sultana.'] : [g.task.end === 'queen' ? 'Sultana Chand Bibi is wounded and carried away' : g.task.end === 'dawn' ? 'It is morning, and the gap is open' : 'They are in the fort', 'The gap stayed open, and the fort was lost. Nobody could say that Sultana Chand Bibi had not stood in it.']),
};

// ================================================================ 2. Sonpet, February 1597. The day is won by the guns. Then it gets dark, and both armies fall apart. For two minutes everybody gathers whom he can find:
// a troop comes to Suhail Khan himself, or to a torch; but the enemy's gunners aim at the light. Drums sound the same on both sides. In the morning whoever has more men fights the rest of the battle.
export const SUHAIL = spot(68, 60), RAHIM = spot(54, 34), CARTS2 = spot(38, 44), TORCHES = [[68, 60], [56, 73], [83, 47], [76, 68]].map(([x, y]) => spot(x, y));
const DUSK = 212, DARK = 128, CALL = 7, LIGHT = 15, BURNS = 16; // when the sun goes down; how long the night is; how near Suhail Khan or a torch has to be; seconds until their gunners have found the light
const STRAY = [[41, 47], [36, 41], [37, 50], [54, 50], [63, 46], [79, 37], [86, 56], [57, 79], [48, 62]], BANDS = [[57, 42], [68, 34], [45, 54], [72, 44], [40, 33]]; // where the scattered men are, yours and his
export const dark = (g) => g.time >= DUSK && g.time < DUSK + DARK;
const lit = (g) => TORCHES.map((t) => soldiers(g, 0).some((u) => u.type !== 'suhail' && far(u, t) < 2 && (!u.order || u.order.t !== 'move')));

const band = (g, n) => many(g, n * { easy: 1, standard: 0.9, hard: 0.88 }[g.difficulty]); // the night costs enough as it is

export const sonpet = {
  names: ['Three Kingdoms', 'Mughals'], flags: ['bijapur', 'mughal'], weather: 'fair', nobuild: true, notrain: true,
  village: { hall: 'camp', guard: 0.6, keep: ['cannon'], most: 100, foe: 'Khan-i-Khanan Abdur Rahim', raises: { camp: ['villager'], barracks: ['swordsman', 'spearman'], range: ['archer'], stable: ['bijapurhorse'] } },
  land: river.with({ woods: 'plains', wells: 0, starts: [[68, 60], [54, 34]], sights: [['well', 23.5, 85.5], ['well', 29.5, 94.5], ['cart', 35.5, 44.5], ['cart', 39.5, 41.5], ['cart', 41.5, 44.5], ['cart', 38.5, 47.5], ['haystack', 26.5, 80.5], ['haystack', 80.5, 13.5]] }),
  story: 'Sultana Chand Bibi had written to Bijapur and Golconda, for the Mughals had taken more than the peace allowed. For once everybody listened. <b>Suhail Khan</b> was the general of Bijapur, and three kingdoms put their armies under him. Across from him stood Rahim, the Khan-i-Khanan, a poet and a dangerous soldier. The battle would last longer than the light. When it is dark, do not let the men run away to rob the carts. Whoever still has an army in the morning wins.',
  hint: 'Gather, build and train soldiers first. Win the day, gather the scattered men by torchlight, and break the centre of Khan-i-Khanan Abdur Rahim in the morning.',

  setup(g) {
    begin(g, { s: 'day', said: 0, wave: 0, bands: 0, came: 0, burn: TORCHES.map(() => 0), known: [] });
    clear(g, (e) => far(e, SUHAIL) < 13 || far(e, RAHIM) < 11 || far(e, CARTS2) < 9 || TORCHES.some((t) => far(e, t) < 6) || STRAY.concat(BANDS).some(([x, y]) => far(e, spot(x, y)) < 3) || far(e, spot(81, 81)) < 10 || far(e, spot(25, 88)) < 10);
    homes(g, 0, [['house', 19, 82], ['house', 24, 81], ['house', 29, 82], ['house', 20, 87], ['house', 30, 87], ['house', 19, 92], ['house', 25, 94], ['house', 31, 91], ['storehouse', 27, 90]]); homes(g, 0, [['house', 26, 49], ['house', 31, 50], ['house', 27, 54], ['house', 31, 55]]); homes(g, 0, [['house', 75, 13], ['house', 79, 17], ['house', 74, 18]]);
    for (const [x, y] of [[80, 75], [84, 77], [73, 82], [76, 85], [87, 80], [86, 85], [80, 83]]) calm(raise(g, 'camp', 0, Math.floor(O + x), Math.floor(O + y))); for (const [x, y] of [[50, 28], [55, 27], [34, 38], [59, 29], [20, 13], [25, 14], [22, 19]]) calm(raise(g, 'camp', 1, Math.floor(O + x), Math.floor(O + y)));
    const S = put(g, 'suhail', 0, SUHAIL.x + 1, SUHAIL.y + 1)[0]; S.umbrella = true;
    for (const [x, y] of [[60, 59], [62, 57], [64, 55], [66, 53]]) for (const u of put(g, 'cannon', 0, O + x, O + y)) { u.dir = 5; u.firm = 1; u.gun = 1; u.hp = u.maxHp = 320; }
    ranks(g, 'bijapurhorse', 0, O + 70, O + 64, 10, 5); ranks(g, 'swordsman', 0, O + 65, O + 60, 12, 4);
    ranks(g, 'bijapurhorse', 0, O + 79, O + 50, 8, 4); ranks(g, 'spearman', 0, O + 75, O + 47, 9, 3);
    ranks(g, 'spearman', 0, O + 57, O + 66, 9, 3); ranks(g, 'archer', 0, O + 60, O + 69, 10, 5); ranks(g, 'elephant', 0, O + 73, O + 67, 3, 3);
    const R = put(g, 'rahim', 1, RAHIM.x, RAHIM.y)[0]; R.umbrella = true; post([R], { lord: 1 }); post(ranks(g, 'mughalhorse', 1, RAHIM.x + 3, RAHIM.y + 1, band(g, 10), 5), { centre: 1 }); post(ranks(g, 'mughalbow', 1, RAHIM.x - 2, RAHIM.y + 5, band(g, 6), 3), { centre: 1 });
    know(g, river.open); mapped(g); for (const p of g.players) p.popCap = 160;
  },

  aim: (g, u) => !!u.lost && !g.task.sends, // they hear nobody until Suhail Khan or a torch is near

  judge(g) {
    const T = g.task, S = hero(g, 'suhail', 'Suhail Khan'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), R = mine(g, 1, 'rahim')[0], go = walker(g, 14), done = (end, over) => { T.end = end; g.over = over; };
    if (!S) return done('king', 'defeat');

    for (const u of own) if (u.gun) wear(u, like('cannon', 'great', (d) => ({ atk: d.atk * 1.5, range: d.range + 2, los: d.range + 3, cooldown: d.cooldown * 0.8, splash: 1.5 }))); // eight great pieces in truth, four here
    if (T.s === 'day') {
      const W = [{ t: 14, from: [38, 54], men: { mughalhorse: 13 }, say: 'Raja Ali Khan of Khandesh and Raja Jagannath ride straight at our guns.' }, { t: 62, from: [64, 29], men: { mughalhorse: 9, mughalbow: 6 }, say: 'The other wing is coming, against Ahmadnagar’s men on the right.' }, { t: 112, from: [44, 50], men: { swordsman: 7, spearman: 3, mughalbow: 3 }, say: 'Foot soldiers with bows are coming at the left, along the carts.' }, { t: 160, from: [46, 44], men: { mughalhorse: 9, swordsman: 7, mughalbow: 5 }, say: 'The Khan-i-Khanan sends in whoever he has left.' }];
      const w = W[T.wave]; if (w && g.time > w.t) { T.wave++; let k = 0; for (const type in w.men) for (const u of ranks(g, type, 1, O + w.from[0], O + w.from[1] + 3 * k++, band(g, w.men[type]), 5)) u.storm = T.wave; say(g, w.say, true); ping(g, spot(...w.from)); }
      if (T.said < 1 && g.time > 34) { T.said = 1; say(g, 'The guns have opened a gap in their line!'); ping(g, spot(63, 56)); }
      const to = [SUHAIL, spot(80, 49), spot(59, 66), spot(62, 62)];
      for (const u of own) if (!u.def.hero && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.012 * dt); // whoever is left alone for a while gets his breath back
      for (const u of foes) { const close = own.some((o) => far(o, u) < (u.storm ? 9 : 10)); if (close) hunt(g, [u]); else if (u.storm) go(u, to[u.storm - 1], 3, true); else if (!u.order && far(u, u.post) > 2) g.cmdMove([u], u.post.x, u.post.y, false); }
      if (g.time >= DUSK) { // the sun is down: nobody sees his neighbour any more
        T.s = 'night'; if (R) { R.fled = true; R.order = null; g.cmdMove([R], RAHIM.x, RAHIM.y, false); } /* nobody finds him in the dark */ for (const u of foes) if (u !== R && !u.centre) { u.fled = true; u.gone = 1; u.order = null; } const guns = []; let k = 0;
        for (const u of own.filter((q) => q !== S).sort((a, b) => far(a, S) - far(b, S))) { if (u.gun) { guns.push(u); continue; } if (k++ < 5) continue; u.lost = 1 + ((k * 7) % STRAY.length); u.fled = true; u.keeps = 1; u.order = null; }
        T.n = own.filter((u) => u.lost).length; say(g, 'The sun is going down. Both sides think that they have won.'); T.word = g.time + 7;
        BANDS.forEach(([x, y], b) => { for (const u of ranks(g, 'mughalhorse', 1, O + x, O + y, band(g, 3.45), 2)) { u.band = b + 1; u.post = { x: u.x, y: u.y }; } });
      }
    } else if (T.s === 'night') {
      const t = g.time - DUSK, fires = lit(g);
      if (T.word && g.time > T.word) { T.word = 0; say(g, 'Your men are running off to rob the carts. Call them back!', true); ping(g, CARTS2); }
      if (T.said < 2 && t > 22) { T.said = 2; say(g, 'Drums in the dark. Theirs or ours?'); }
      for (const u of mine(g, 0)) if (u.lost) {
        const p = spot(...STRAY[u.lost - 1]); if (t < 26 && far(u, p) < 4) u.off = 1; if (far(u, p) > 3 && !u.order) { T.sends = 1; g.cmdMove([u], p.x + (u.id % 3) - 1, p.y + (u.id % 4) * 0.7 - 1, false); T.sends = 0; }
        const torch = TORCHES.findIndex((q, k) => fires[k] && far(u, q) < LIGHT), called = far(u, S) < CALL || torch >= 0; if (!called || (t < 26 && !u.off)) continue;
        const n = u.lost; for (const q of mine(g, 0)) if (q.lost === n && far(q, u) < 8) { q.lost = 0; q.fled = false; q.keeps = 0; q.order = null; const at = torch >= 0 ? TORCHES[torch] : S; g.cmdMove([q], at.x + (q.id % 3) - 1, at.y + 1.5 + (q.id % 2), false); T.came++; } say(g, 'Another troop has found its way to your torches.');
      }
      fires.forEach((on, k) => { // their gunners see it too
        T.burn[k] = on ? T.burn[k] + dt : Math.max(0, T.burn[k] - dt * 2); if (T.burn[k] < BURNS) return; if (!T.warned) { T.warned = 1; say(g, 'They are aiming at the light. Away from the torch!', true); }
        T.burn[k] = BURNS - 4; const at = TORCHES[k], who = own.filter((u) => far(u, at) < 4)[0]; if (who) g.shoot({ kind: 'building', id: 0, owner: 1, x: at.x - 9, y: at.y - 9 }, who, { projectile: 'ball', sound: 'cannon', atk: 60, splash: 1.6 }); ping(g, at);
      });
      for (const u of foes) if (!u.lord && !u.centre) { const near = own.filter((o) => far(o, u) < 5.5); if (near.length) hunt(g, [u]); else if (u.band && t > 28 + u.band * 17) { go(u, R || RAHIM, 5, false); if (far(u, R || RAHIM) < 7) { u.band = 0; u.centre = 1; u.post = { x: u.x, y: u.y }; T.bands++; } } } else if (own.some((o) => far(o, u) < 6)) hunt(g, [u]);
      for (const u of own) if (u.gun) { u.order = null; u.path = null; }
      if (t > DARK) { // first light
        T.s = 'morning'; T.t2 = g.time; if (R) { R.fled = false; R.order = null; R.hp = Math.max(R.hp, R.maxHp * 0.8); foes.push(R); } for (const u of mine(g, 0)) if (u.lost) { u.gone = 1; u.lost = 0; } for (const u of foes) { u.centre = 1; u.band = 0; u.order = null; } for (const u of ranks(g, 'mughalhorse', 1, RAHIM.x - 1, RAHIM.y - 4, band(g, 5), 4)) u.centre = 1; for (const u of ranks(g, 'mughalbow', 1, RAHIM.x - 5, RAHIM.y + 1, band(g, 3), 3)) u.centre = 1;
        cheer(g, 0.55); say(g, 'The first light. There stands Khan-i-Khanan Abdur Rahim, and he has gathered men too.', true); ping(g, RAHIM); T.wait = g.time + 26;
      }
    } else {
      for (const u of foes) { const close = own.some((o) => far(o, u) < 10); if (close) hunt(g, [u]); else if (g.time > T.wait) go(u, S, 5, true); }
      if (!T.last && g.time > T.t2 + 62) { // his second line
        T.last = g.time; for (const u of [...ranks(g, 'mughalhorse', 1, RAHIM.x - 12, RAHIM.y - 8, band(g, 6), 4), ...ranks(g, 'mughalbow', 1, RAHIM.x - 13, RAHIM.y - 5, band(g, 3), 4)]) u.centre = 1; ping(g, spot(42, 27)); say(g, 'More riders of Khan-i-Khanan Abdur Rahim have found their way back to him. These are the last.', true);
      }
      if (R && !T.won && (!T.last || g.time < T.last + 34 || foes.length > 7)) { if (R.fled) { R.fled = false; R.order = null; } R.hp = Math.max(R.hp, R.maxHp * 0.5); } // as long as his men stand round him he is not driven off
      if (!R || R.fled) { T.won ||= g.time; for (const u of foes) { u.fled = true; u.gone = 1; u.order = null; } if (g.time > T.won + 4) return done('won', 'victory'); }
      if (own.filter((u) => u !== S).length < 3) return done('few', 'defeat'); if (g.time > T.t2 + 300) return done('late', 'defeat');
    }
    for (const u of g.ents) if (u.gone && !u.dead && u.kind === 'unit') { const at = u.owner ? spot(28, 22) : spot(84, 84); if (far(u, at) < 6) leave(g, u); else if (!u.order) g.cmdMove([u], at.x, at.y, false); }
  },

  night: (g) => Math.max(0, Math.min(1, (g.time - DUSK + 18) / 24, (DUSK + DARK + 10 - g.time) / 26)),
  lights: (g) => [...TORCHES.flatMap((t, k) => (g.task.s === 'night' && lit(g)[k] ? [{ x: t.x, y: t.y, r: 6.5 }] : [])), ...mine(g, 0, 'suhail').map((u) => ({ x: u.x, y: u.y, r: 4.6 })), ...g.ents.filter((e) => e.type === 'camp' && !e.dead).map((e) => ({ x: e.x, y: e.y, r: 2.4 }))],
  rings(g) { // drums in the dark: the same ring for yours and for his
    if (g.task.s !== 'night') return []; const us = STRAY.filter((_, k) => mine(g, 0).some((u) => u.lost === k + 1)), them = BANDS.filter((_, k) => soldiers(g, 1).some((u) => u.band === k + 1 && far(u, u.post) < 4));
    return [...us.concat(them).map(([x, y]) => ({ x: O + x, y: O + y, r: 2.4, name: 'Drums' })), ...TORCHES.map((t, k) => ({ x: t.x, y: t.y, r: 1.4, name: 'Torch', bad: g.task.burn[k] > BURNS - 6 }))];
  },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'suhail')[0], R = mine(g, 1, 'rahim')[0], out = [];
    if (T.s === 'day') out.push(`Hold until sunset: ${clock(DUSK - g.time)}`);
    else if (T.s === 'night') out.push({ text: `Your men gathered: ${T.came} of ${T.n}`, bar: T.n ? T.came / T.n : 1 }, 'Ride Suhail Khan to them, or put a man on a torch place (small ring)', { text: `Morning in ${clock(DUSK + DARK - g.time)}`, bad: DUSK + DARK - g.time < 30 });
    else out.push(`Break the centre of Khan-i-Khanan Abdur Rahim${health(R)}`, `Your men: ${soldiers(g, 0).length}. His: ${soldiers(g, 1).length}`);
    out.push(`Keep Suhail Khan safe${health(S)}`); return out;
  },
  risks: (g) => { const T = g.task; return [alive('Suhail Khan', mine(g, 0, 'suhail')[0]), T.s === 'day' ? null : T.s === 'night' ? until('Morning', DUSK + DARK - g.time) : until('Time', T.t2 + 300 - g.time, true), T.s !== 'day' && T.s !== 'night' && atLeast(Math.max(0, soldiers(g, 0).length - 1), 3, true)]; },

  truth: '<b>What happened near Sonpet:</b> on the first day Suhail Khan’s guns tore the Mughal line apart. In the dark both sides thought that they had won. Many of Suhail Khan’s men went off with what they had taken. In the morning Rahim beat him with a much smaller force, but was too weak to follow. Abul Fazl writes that understanding a battle is like the blind men and the elephant. In 1600 Sultana Chand Bibi wanted to give up the fort in return for the safety of its people. An officer called it treason, and she was killed. In August the Mughals took Ahmadnagar.',
  ending: (g) => (g.over === 'victory' ? ['The army is gathered', 'The first day belonged to Suhail Khan’s guns. At sunrise his scattered men stood together again and drove the centre of Khan-i-Khanan Abdur Rahim back. The three kingdoms had learned what they could do together.'] : [g.task.end === 'king' ? 'Suhail Khan is wounded and carried away' : 'The field is lost', 'Suhail Khan was wounded, and his people carried him from the field. The three armies went home on three different roads.']),
};
