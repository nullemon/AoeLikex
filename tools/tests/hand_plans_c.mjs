// Plans as simple as a newcomer's, for slow_hand.cjs (share C): whole troops, few orders, only what the messages of the battle say.
import * as file from '../../js/missions/bajirao.js';
const withVillage = await import('./village_play.mjs').then((m) => m.withVillage, () => (play) => play); // battles that open with a village have it, older trees do not
import * as dish from '../../js/missions/chandragupta.js';
import { PLAY as B4 } from './bajirao_play.mjs';
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), foesOf = (g) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 1), mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
const go = (g, us, to, fight = false, slack = 5) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t === 'attack' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 5)); if (us.length && w.length > us.length * 0.3) g.cmdMove(us, to.x, to.y, fight); };
const O = file.CAMP.x - 58.5, at = (x, y) => ({ x: x + O, y: y + O }), mind = new WeakMap(), of = (g) => { if (!mind.has(g)) mind.set(g, { leg: 0, troop: {} }); return mind.get(g); };
export const PLAY = {
  // palkhed: Peshwa Bajirao rides from place to place and goes on while the Nizam is still well away; the riders wait far off; then one troop at each water place
  palkhed(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, P = me.find((u) => u.type === 'bajirao'), army = me.filter((u) => u !== P), M = of(g); if (!P) return;
    if (T.phase === 'ride') {
      const way = [[100, 63], [92, 65], [84, 67], [76, 70], [68, 72], [60, 73], [50, 74], [40, 74]].map(([x, y]) => at(x, y)); while (M.leg < way.length - 1 && far(way[M.leg], T.L) < 17) M.leg++;
      go(g, [P], way[M.leg], false, 2); go(g, army, at(46, 59), false, 7); return;
    }
    const post = [[41, 44], [40, 86], [81, 67], [65, 41]].map(([x, y]) => at(x, y)), foes = foesOf(g).filter((u) => u.party >= 0);
    for (const u of army) M.troop[u.id] ??= post.map((p, k) => [far(p, u) + army.filter((o) => M.troop[o.id] === k).length * 6, k]).sort((a, b) => a[0] - b[0])[0][1];
    post.forEach((p, k) => { const us = army.filter((u) => M.troop[u.id] === k), c = foes.filter((u) => u.party === k && far(u, file.CAMP) > 12); go(g, us, c.length ? file.WATER[k].at : p, c.length > 0, 5); });
    go(g, [P], at(34, 38), false, 4);
  },
  // bhopal: as the practice player until he marches out; then the whole army keeps on the road before him, between the two rings
  bhopal(g, mode, me) {
    if (mode === 'idle') return; const T = g.task; if (T.phase !== 'march') return B4.bhopal(g, 'starve', me);
    const P = me.find((u) => u.type === 'bajirao'), army = me.filter((u) => u !== P), C = T.C, m = mid(army), d = far(m, C), E = at(21, 5), w = far(E, C) || 1, to = { x: C.x + (E.x - C.x) / w * 17, y: C.y + (E.y - C.y) / w * 17 }; if (P) go(g, [P], { x: C.x + 22, y: C.y - 14 }, false, 6);
    if (d < 14 || d > 21) go(g, army, to, false, 4);
  },
  // hotdish: three whole troops, each on its own road: spearmen west, swordsmen and riders in the middle, bowmen east; from wood to wood while both troops of chariots drink
  hotdish(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, M = of(g), troop = (u) => (u.type === 'spearman' ? 0 : u.def.cls === 'archer' ? 2 : 1); M.at ||= [0, 0, 0];
    const drink = T.out && T.troop.every((q) => q.dry) && Math.min(...T.troop.map((q) => q.till)) - g.time > 26; if (drink && !M.gone) { M.gone = 1; for (let k = 0; k < 3; k++) M.at[k] = Math.min(3, M.at[k] + 1); } if (!drink) M.gone = 0;
    const foes = foesOf(g).filter((u) => !u.swift && !u.track);
    for (let k = 0; k < 3; k++) { const us = me.filter((u) => troop(u) === k), line = [...dish.ROADS[k].woods, dish.ROADS[k].end]; if (!us.length) continue; if (M.at[k] < 3 && g.time > 90 && foes.filter((u) => far(u, line[M.at[k]]) < 7).length > 3 && !(g.time < (M.fled ||= [])[k] + 20)) { M.at[k]++; M.fled[k] = g.time; } go(g, us, line[M.at[k]], false, M.at[k] === 3 ? 2 : 4.5); }
  },
  // seleucus: elephants and men are shared out over the three crossings once; when one column comes, the nearest troop goes to help; the Samrat waits behind the middle one, and goes to the tent alone
  seleucus(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, M = of(g), C = me.find((u) => u.type === 'chandraguptaking'), army = me.filter((u) => u !== C); M.n ||= {};
    if (T.tent) { if (C) go(g, [C], dish.TENT, false, 2); return; }
    for (const u of army) { const el = u.type === 'elephant'; if (M.troop[u.id] === undefined) { M.n[el] = (M.n[el] ?? -1) + 1; M.troop[u.id] = M.n[el] % 3; } }
    const named = T.cols.filter((q) => q.phase !== 'gone' && q.phase !== 'back'), one = named.length === 1 ? named[0].to : -1; // one column: the troop of the nearest crossing without an enemy comes to help
    const help = one < 0 ? -1 : one === 1 ? 0 : 1; dish.CROSS.forEach((c, k) => { const us = army.filter((u) => M.troop[u.id] === k); go(g, us, k === help ? dish.CROSS[one].near : c.near, false, 5.5); }); if (C) { const m = dish.CROSS[1].near; go(g, [C], { x: m.x + 8, y: m.y + 6 }, false, 4); }
  },
};
PLAY.seleucus = withVillage(PLAY.seleucus, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 2, horseman: 2 }, villagers: 12 });
