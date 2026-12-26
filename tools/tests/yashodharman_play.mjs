// The practice player for the campaign of King Yashodharman, used by pulakeshin.mjs and yashodharman_screens.cjs.
// risthal: ambush (everybody waits in a grove beside the road, the horsemen show themselves and bring the riders in; then the foot soldiers ring the elephants one after another, without archers,
//   and walk them home; Toramana is met at the cane field), crowd (everybody, archers too, straight at the column), chief (everybody at Toramana), idle.
// sondani: friends (eight men to the villages, the right wing changes to the left, the line holds, and all attack together; the watch stays at the villages), forget (hold the line and ask nobody),
//   half (the villages are watched, but the king's men keep the right for themselves), rush (the wishes are kept, but the king attacks the camp alone at once), idle.
import * as file from '../../js/missions/yashodharman.js';
export const GOOD = { risthal: ['ambush'], sondani: ['friends'] }, BAD = { risthal: ['crowd', 'chief', 'idle'], sondani: ['forget', 'half', 'rush', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const flee = (g, us, to, slack = 2) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3.5)); if (w.length) g.cmdMove(w, to.x, to.y, false); };
const march = (g, us, to, slack = 4) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 5))); if (w.length) g.cmdMove(w, to.x, to.y, true); };
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length }), nearest = (list, p) => list.slice().sort((a, b) => far(a, p) - far(b, p))[0];
export const PLAY = {
  risthal(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, K = me.find((u) => u.type === 'prakashadharma'), foe = men(g, 1), herd = g.ents.filter((e) => e.type === 'hunaelephant' && !e.dead), theirs = herd.filter((e) => e.owner === 1 && !e.bolt), led = herd.filter((e) => e.owner === 0 && !e.home);
    const riders = foe.filter((u) => u.troop !== undefined), tor = foe.find((u) => u.type === 'toramana'), body = me.filter((u) => u !== K);
    if (mode === 'crowd') { if (g.time < 30) return; const to = theirs.length ? nearest(theirs, mid(body)) : tor || file.CANE; march(g, body, to, 3); if (K) flee(g, [K], mid(body), 5); return; }
    if (mode === 'chief') { if (g.time < 30) return; if (tor) march(g, me, tor, 3); return; }
    const horse = body.filter((u) => u.type === 'horseman'), bows = body.filter((u) => u.type === 'archer'), foot0 = body.filter((u) => u.type === 'spearman' || u.type === 'swordsman');
    const swords = foot0.filter((u) => u.type === 'swordsman').sort((a, b) => a.id - b.id), guards = []; led.sort((a, b) => a.id - b.id).forEach((E, n) => { const mine = swords.slice(n * 4, n * 4 + 4); guards.push(...mine); flee(g, mine, E, 2.2); }); // four men walk beside each elephant that has been taken, whatever else happens
    const foot = T.tor === 'charge' ? foot0 : foot0.filter((u) => !guards.includes(u));
    if (T.tor === 'charge') { const to = foe.length ? nearest(foe, file.CANE) : file.CANE; if (far(to, file.CANE) < 26) march(g, body, to, 3); else flee(g, body, file.CANE, 6); if (K) flee(g, [K], { x: file.CANE.x + 3, y: file.CANE.y + 4 }, 3); return; }
    // which grove: the one nearest to the halt the column is walking to, or resting at; it is kept until the riders are beaten
    const ci = Math.max(0, T.cols.findIndex((C, k) => C.on && theirs.some((e) => e.col === k))), C = T.cols[ci], herdC = theirs.filter((e) => e.col === ci), head = herdC.length ? mid(herdC) : file.ROAD[C.leg], next = file.ROAD[Math.min(file.ROAD.length - 2, C.leg)], G = nearest(file.GROVES, next), close = riders.filter((u) => far(u, G) < 8.5);
    if (K) flee(g, [K], G, 3);
    const all4 = riders; { const chasing = T.r.map((S) => S.s === 'chase'); riders.splice(0, riders.length, ...all4.filter((u) => far(u, head) < 36 || chasing[u.troop] || far(u, G) < 12)); } // the riders of a part that is still far up the road do not count yet
    if (riders.length > 3) { // bring them in, and fight them among the trees
      const out = [...foot, ...bows, ...horse].filter((u) => far(u, G) > 8), inn = [...foot, ...bows, ...horse].filter((u) => far(u, G) <= 8); flee(g, out.filter((u) => !horse.includes(u) || close.length), G, 5);
      if (close.length) { march(g, inn, nearest(close, G), 2); return; }
      flee(g, [...foot, ...bows], G, 5); const c = horse.length ? mid(horse) : G, seen = T.r.some((S) => S.s === 'chase');
      if (seen || foot.filter((u) => far(u, G) > 10).length > foot.length / 4) flee(g, horse, G, 3); else flee(g, horse, nearest(riders, c), 7); return;
    }
    const rear = foe.filter((u) => u.rear); if (rear.length) { const c = mid(foot.length ? foot : body), r = nearest(rear, c); if (far(r, c) < 16) { march(g, [...foot, ...horse], r, 2); if (!theirs.some((E) => far(E, r) < 10)) march(g, bows, r, 2); return; } }
    flee(g, bows, far(G, head) < 26 ? file.HOME : G, 5); // the archers stay away from the elephants
    const ring = foot.concat(horse);
    if (herdC.length) { const E = nearest(herdC, mid(ring)), keepers = foe.filter((u) => far(u, E) < 7); if (keepers.length) march(g, ring, nearest(keepers, mid(ring)), 2); else flee(g, ring, E, 2.6); }
    else if (led.length) flee(g, ring, nearest(led, file.CANE), 3); else flee(g, ring, file.CANE, 6);
  },
  sondani(g, mode, all) {
    if (mode === 'idle' || !all.length) return; const T = g.task, me = all.filter((u) => u.ally === undefined), K = me.find((u) => u.type === 'yashodharman'), foe = men(g, 1), body = me.filter((u) => u !== K);
    if (mode === 'forget') { for (const u of body) { const f = foe.filter((v) => far(v, u) < 12)[0]; if (f && !u.order) g.cmdMove([u], f.x, f.y, true); } return; }
    if (!T.jobs) { // once: who watches the villages, who changes from the right to the left
      T.jobs = 1; const right = body.filter((u) => far(u, file.RIGHT) < file.HONOUR + 3).sort((a, b) => far(a, file.VILLAGES) - far(b, file.VILLAGES)); right.forEach((u, n) => { u.job = n < 8 ? 'watch' : 'left'; });
      for (const u of body) u.job ||= u.type === 'horseman' ? 'ride' : 'centre';
    }
    const watch = body.filter((u) => u.job === 'watch'), left = body.filter((u) => u.job === 'left'), centre = body.filter((u) => u.job === 'centre'), ride = body.filter((u) => u.job === 'ride'), M = foe.find((u) => u.type === 'mihirakula');
    const raid = foe.filter((u) => u.raid), waves = foe.filter((u) => u.wave), fight = (us, at, r, post, slack = 4) => { const f = foe.filter((v) => far(v, at) < r); if (f.length) march(g, us, nearest(f, us.length ? mid(us) : at), 2); else flee(g, us, post, slack); };
    if (mode === 'rush' && g.time > 45) { flee(g, watch, file.VILLAGES, 5); const us = [...left, ...centre, ...ride]; if (M) march(g, us, M, 3); if (K) flee(g, [K], mid(us), 6); return; }
    const going = T.go && !T.gap, attackers = [...left, ...centre, ...ride], wing = mode === 'half' ? file.RIGHT : file.LEFT;
    fight(watch, file.VILLAGES, file.HAMLET - 1.5, { x: file.VILLAGES.x + 2, y: file.VILLAGES.y - 2 }, 3);
    if (going) { const to = foe.length ? nearest(foe.filter((u) => !u.raid).length ? foe.filter((u) => !u.raid) : foe, mid(attackers)) : file.CAMP; march(g, attackers, to, 3); if (K) flee(g, [K], file.CENTRE, 4); return; }
    const w0 = waves.length ? nearest(waves, file.CENTRE) : null, help = w0 && far(w0, file.CENTRE) < 34 && far(w0, file.CAMP) > 22; // whoever is attacked, the king's men go to help him
    if (help) { if (mode === 'half') fight(left, wing, 6, wing, 3); else march(g, left, w0, 3); march(g, centre.filter((u) => u.type !== 'archer'), w0, 3); fight(centre.filter((u) => u.type === 'archer'), file.CENTRE, 13, { x: file.CENTRE.x - 2, y: file.CENTRE.y }, 5); } else { flee(g, left, wing, 4); flee(g, centre, { x: file.CENTRE.x - 2, y: file.CENTRE.y }, 5); }
    if (raid.some((u) => far(u, file.VILLAGES) < 22)) fight(ride, file.VILLAGES, 22, file.VILLAGES, 5); else if (waves.length) { const w = nearest(waves, file.KING); if (far(w, file.KING) < 30) march(g, ride, w, 3); else flee(g, ride, file.KING, 6); } else flee(g, ride, file.KING, 6);
    if (K) flee(g, [K], file.KING, 4);
  },
};
