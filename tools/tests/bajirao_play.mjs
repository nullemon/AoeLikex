// The practice player for the campaign of Peshwa Bajirao. Used by pulakeshin.mjs and durgavati_screens.cjs like durgavati_play.mjs.
// palkhed: ring (rides before the Nizam, then a troop at each water place), straight (the same, but the shortest way), storm (attacks the camp), river (everybody at one ford), idle.
// jaitpur: choose (six men to each road, the rest frees the fort and then meets the son), heap (all together from place to place), ringonly (all to the roads, none to the fort), blind (nobody turns against the son), camp (storms the camp), idle.
import * as file from '../../js/missions/bajirao.js';
export const GOOD = { palkhed: ['ring'], jaitpur: ['choose'] }, BAD = { palkhed: ['storm', 'river', 'idle'], jaitpur: ['heap', 'ringonly', 'blind', 'camp', 'idle'] };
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
  jaitpur(g, mode, me) {
    const T = g.task, P = me.find((u) => u.type === 'bajirao'), O = file.POSTS[0].at.x - 14, at = (x, y) => ({ x: x + O, y: y + O }), foes = men(g, 1), gate = at(54, 43.5), round = (us, to) => { for (const u of us) { const by = to.y < at(0, 40).y && u.y > at(0, 52).y && u.x < at(38, 0).x ? at(33, 50) : to.y > at(0, 60).y && u.y < at(0, 42).y && u.x < at(38, 0).x ? at(33, 50) : to; if (by === to) march(g, [u], to, 3); else flee(g, u, by); } }, post = file.POSTS.map((p) => p.at); if (mode === 'idle' || !P) return;
    if (mode === 'camp') { march(g, me, at(16, 46), 3); return; }
    if (mode === 'heap') { const list = [post[2], gate, post[1], post[0], post[3]]; T.robot ||= 0; const to = list[T.robot % 5]; if (far(P, to) < 6 && !foes.some((u) => far(u, to) < 8)) T.robot++; march(g, me, to, 4); return; }
    const riders = me.filter((u) => u.type === 'marathahorse'), foot = me.filter((u) => u.type !== 'marathahorse' && u !== P); T.robot ||= 0;
    riders.forEach((u) => { u.q ??= mode === 'ringonly' ? u.id % 4 : u.id % 66 < 30 ? u.id % 4 : 4; });
    if (g.time < 60 && mode !== 'x') { // two troops sweep the four roads
      const a = riders.filter((u) => u.q === 2 || u.q === 1), b = riders.filter((u) => u.q === 3 || u.q === 0), clean = (k) => !foes.some((u) => far(u, post[k]) < 7); march(g, a, clean(2) ? post[1] : post[2], 3); round(b, clean(3) ? post[0] : post[3]);
      if (clean(2) && a.length > 11) a.slice(0, 6).forEach((u) => { u.q = 2; }); if (clean(3)) b.slice(0, 6).forEach((u) => { u.q = 3; });
      march(g, a.filter((u) => u.q === 2), post[2], 3); march(g, b.filter((u) => u.q === 3), post[3], 3);
    } else for (let k = 0; k < 4; k++) { const all = riders.filter((u) => u.q === k); if (all.length < 6) { const f = riders.filter((u) => u.q === 4).sort((a, b) => far(a, post[k]) - far(b, post[k]))[0]; if (f && mode !== 'ringonly') f.q = k; } else if (all.length > 6 && mode !== 'ringonly') all.slice(6).forEach((u) => { u.q = 4; }); round(all, post[k]); }
    const main = riders.filter((u) => u.q === 4), danger = post.findIndex((p) => foes.filter((u) => far(u, p) < 12).length > 3), son = foes.filter((u) => u.son && far(u, at(45, 9)) < 34);
    let to = T.free ? (son.length && mode !== 'blind' ? at(42, 24) : danger >= 0 ? post[danger] : T.son === 2 ? at(30, 60) : mode === 'blind' ? at(48, 60) : at(42, 26)) : gate; if (mode === 'ringonly') return march(g, [P], post[2], 3);
    round(main, to); march(g, foot, mode === 'blind' ? gate : son.length || T.son !== 2 ? at(42, 27) : post[1], 4); if (P.hp < P.maxHp * 0.6) flee(g, P, at(53, 49)); else flee(g, P, to === gate ? at(48, 62) : to === post[0] ? at(22, 27) : to === post[3] ? at(30, 80) : to === post[2] ? at(52, 72) : at(49, 32));
  },
};
