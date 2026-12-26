// The practice player for the campaign of Emperor Krishnadevaraya, used by pulakeshin.mjs.
// diwani: posts (horsemen wait on the roads, everybody else strikes one camp after another from the outside in, lets the one who packs go, and steps back when the Sultan falls), crowd (everybody together, nobody on the roads), blind (posts, but nobody steps back from the Sultan), centre (straight at the Sultan's camp), idle.
import * as file from '../../js/missions/krishnadevaraya.js';
export const GOOD = { diwani: ['posts'] }, BAD = { diwani: ['crowd', 'blind', 'centre', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const flee = (g, us, to, slack = 2) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3.5)); if (w.length) g.cmdMove(w, to.x, to.y, false); };
const march = (g, us, to, slack = 4) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 5))); if (w.length) g.cmdMove(w, to.x, to.y, true); };
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length }), health = (us) => us.reduce((s, u) => s + u.hp, 0) / us.reduce((s, u) => s + u.maxHp, 0);
export const PLAY = {
  diwani(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, C = file.CAMPS, open = (k) => T.c[k].state === 'camp' || T.c[k].state === 'fight', K = me.find((u) => u.type === 'krishnadevaraya'), S = g.ents.find((u) => u.sultan && !u.dead);
    const horse = me.filter((u) => u.type === 'horseman'), split = mode === 'posts' || mode === 'blind', body = me.filter((u) => u !== K && !(split && u.type === 'horseman')), here = body.length ? mid(body) : K; if (K) { K.weak = K.hp < K.maxHp * (K.weak ? 0.8 : 0.5); flee(g, [K], K.weak ? file.HOME : here, 4); }
    if (T.sultan === 2 && mode !== 'blind') { const w = me.filter((u) => far(u, S) < 8); for (const u of w) g.cmdMove([u], S.x + (u.x - S.x || 1) * 12 / Math.max(1, far(u, S)), S.y + (u.y - S.y || 1) * 12 / Math.max(1, far(u, S)), false); return; }
    const slow = body.filter((u) => far(u, here) > 11).length > body.length * 0.25, close = (to) => { if (slow && far(here, to) > 14) march(g, body, here, 5); else march(g, body, to, 5); };
    if (T.back) { march(g, horse, here, 6); if (!T.go && g.time < T.back + 60 && health(body) < 0.92) return; T.go = 1; return close(file.FOOT); }
    const next = mode === 'centre' ? [2, 0, 4, 1, 3].find(open) : [0, 1, 4, 3, 2].find((k) => open(k) && !T.c[k].pack); if (next === undefined) return;
    if (mode === 'centre') return close(C[next].at);
    if (g.time < 55) return;
    // after each camp back to the own camp: rest, and take the new men along
    if (K && T.beaten !== (K.homed || 0)) { const t = file.HOME; if (far(here, t) < 9 && !slow && (g.time > T.watch - 6 && (health(body) > 0.93 || T.left < 100))) K.homed = T.beaten; else { flee(g, body, t, 7); flee(g, horse, t, 7); return; } }
    const posts = file.ROADS.filter((r) => (r.a === next || r.b === next) && open(r.a) && open(r.b)), group = posts.map(() => []); if (split) horse.sort((a, b) => a.id - b.id).forEach((u, n) => { if (posts.length) group[n % posts.length].push(u); else body.push(u); }); if (!split) return close(C[next].at);
    if (split && T.c[next].state === 'fight' && T.c[next].sent && !T.riders) march(g, horse, C[next].at, 5); /* the letters are stopped: now into their back */ else
    posts.forEach((r, k) => { const rider = men(g, 1).find((u) => u.rider && far(u.rider.via, r.post) < 1); if (rider && !rider.rider.past && far(rider, r.post) < 13) g.cmdAttack(group[k], rider); else flee(g, group[k], r.post, 3); });
    const ready = posts.every((r, k) => group[k].filter((u) => far(u, r.post) < 6).length >= Math.min(6, group[k].length)) || T.c[next].state === 'fight', wait = far(here, C[next].at); if (next === 4 && mode !== 'crowd' && far(here, C[4].at) > far(C[0].at, C[4].at) + 3) { march(g, body, C[0].at, 5); return; } /* round by the east, not past the Sultan */ if (ready || wait > 24) close(C[next].at); else march(g, body, here, 6);
  },
};
