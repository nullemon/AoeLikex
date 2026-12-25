// The practice player for the campaign of Peshwa Bajirao. Used by pulakeshin.mjs and durgavati_screens.cjs like durgavati_play.mjs.
// palkhed: ring (rides before the Nizam, then a troop at each water place), straight (the same, but the shortest way), storm (attacks the camp), river (everybody at one ford), idle.
import * as file from '../../js/missions/bajirao.js';
export const GOOD = { palkhed: ['ring'] }, BAD = { palkhed: ['storm', 'river', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const march = (g, us, to, slack = 5) => { for (const u of us) if (far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 4))) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to) => { if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3) g.cmdMove([u], to.x, to.y, false); };
export const PLAY = {
  palkhed(g, mode, me) {
    const T = g.task, P = me.find((u) => u.type === 'bajirao'), army = me.filter((u) => u !== P), O = file.CAMP.x - 58.5, at = (x, y) => ({ x: x + O, y: y + O }); if (mode === 'idle' || !P) return;
    if (T.phase === 'ride') {
      if (mode === 'storm') { march(g, me, T.L, 2); return; }
      const way = [[104, 62], [96, 64], [88, 66], [79, 69], [70, 72], [60, 73], [50, 74], [45, 74]].map(([x, y]) => at(x, y)); T.robot ||= 0;
      if (far(P, T.L) < (mode === 'straight' ? 19.5 : 12.5) && far(P, way[T.robot]) < 3 && T.robot < way.length - 1) T.robot++;
      flee(g, P, way[T.robot]); for (const u of army) flee(g, u, at(44 + (u.id % 6), 58 + (u.id % 5))); return;
    }
    if (mode === 'storm') { march(g, me, file.CAMP, 3); return; }
    if (mode === 'river') { me = army; flee(g, P, at(30, 32)); march(g, me, file.WATER[0].at, 5); return; }
    const foes = men(g, 1).filter((u) => u.party >= 0), carry = foes.filter((u) => u.type === 'watercarrier'), post = [[41, 44], [40, 86], [81, 67], [65, 41]].map(([x, y]) => at(x, y));
    army.forEach((u) => { u.q ??= post.reduce((b, p, k) => (far(p, u) + me.filter((o) => o.q === k).length * 6 < far(post[b], u) + me.filter((o) => o.q === b).length * 6 ? k : b), 0); });
    post.forEach((p, k) => { const mine = army.filter((u) => u.q === k), c = foes.filter((u) => u.party === k); if (c.length && far(c[0], file.CAMP) > 14) march(g, mine, carry.find((u) => u.party === k) || c[0], 1.5); else for (const u of mine) if (far(u, p) > 4) flee(g, u, p); });
    const big = foes.reduce((b, u) => { b[u.party] = (b[u.party] || 0) + 1; return b; }, {}), k = Object.keys(big).sort((a, b) => big[b] - big[a])[0]; const c = k !== undefined && foes.find((u) => u.party === +k && far(u, file.CAMP) > 14);
    if (big[k] > 20) for (const u of army) if (far(u, c || post[k]) > 14 || !u.order) march(g, [u], c || post[k], 4); const back = post[c ? c.party : 0]; flee(g, P, { x: back.x + (back.x - file.CAMP.x) * 0.3, y: back.y + (back.y - file.CAMP.y) * 0.3 });
  },
};
