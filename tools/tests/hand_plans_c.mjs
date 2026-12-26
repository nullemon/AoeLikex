// Plans as simple as a newcomer's, for slow_hand.cjs (share C): whole troops, few orders, only what the messages of the battle say.
import * as file from '../../js/missions/bajirao.js';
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
};
