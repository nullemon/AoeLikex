// The practice player for the campaign of Rani Rudrama Devi, used by pulakeshin.mjs.
// orugallu: halls (from hall to hall in a good order, the village first when it burns, rest after a fight, the Rani behind her men, then all to the gate), wall (straight before the gate, and wait there), front (halls, but the Rani rides in the first row and nobody rests), idle.
import * as file from '../../js/missions/rudrama.js';
export const GOOD = { orugallu: ['halls'] }, BAD = { orugallu: ['wall', 'front', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const flee = (g, us, to, slack = 2) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3.5)); if (w.length) g.cmdMove(w, to.x, to.y, false); };
const march = (g, us, to, slack = 4) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 5))); if (w.length) g.cmdMove(w, to.x, to.y, true); };
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length }), health = (us) => us.reduce((s, u) => s + u.hp, 0) / us.reduce((s, u) => s + u.maxHp, 0);
export const PLAY = {
  orugallu(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, P = file.orugallu.places, L = file.LORDS, R = me.find((u) => u.type === 'rudrama'), body = me.filter((u) => u !== R), here = body.length ? mid(body) : R, foes = men(g, 1);
    const open = (k) => T.l[k].s === 'waits' || T.l[k].s === 'out', danger = R && foes.some((u) => far(u, R) < 7), behind = (to, d = 5) => { const q = far(here, to) || 1; return { x: here.x + (here.x - to.x) / q * d, y: here.y + (here.y - to.y) / q * d }; };
    const rani = (to, close) => { if (!R) return; if (mode === 'front') return march(g, [R], to, 1); R.weak = R.hp < R.maxHp * (R.weak ? 0.75 : 0.45); if (R.weak || (danger && !close)) flee(g, [R], behind(to, 6), 2); else flee(g, [R], close ? to : behind(to, 4), 2); };
    if (mode === 'wall') { march(g, body, P.BEFORE, 5); return rani(P.BEFORE); }
    if (T.open) { march(g, body, P.INNER, 4); return rani(P.INNER); }
    if (T.with >= file.NEED) { if (mode === 'halls' && health(body) < 0.9 && far(here, P.MUSTER) < 9 && g.time < (T.rest ??= g.time + 45)) return; if (far(here, P.MUSTER) > 9 && !T.went) { march(g, body, P.MUSTER, 5); return rani(P.MUSTER); } T.went = 1; march(g, body, P.BEFORE, 5); if (R) flee(g, [R], { x: P.BEFORE.x - 3, y: P.BEFORE.y }, 2); return; }
    const order = [0, 1, 2, 3, 5, 4], k = order.find((n) => open(n) && !(L[n].ask === 'others' && T.with < 2 && order.some((m) => m !== n && open(m)))); if (k === undefined) return;
    const c = L[k], S = T.l[k], seekers = foes.filter((u) => u.seeks && far(u, here) < 14);
    const calm = !foes.some((u) => far(u, here) < 12); T.resting = mode === 'halls' && calm && !S.raid && S.s !== 'out' && health(body) < (T.resting ? 0.9 : 0.72); if (T.resting) { flee(g, body, here, 6); return rani(here, true); }
    if (seekers.length > 2 && !S.raid) { march(g, body, mid(seekers), 3); return rani(mid(seekers)); } // beat the riders first
    if (S.raid) { march(g, body, P.VILLAGE, 4); return rani(P.VILLAGE); }
    if (c.ask === 'siege') { march(g, body, c.at, 4); return rani(c.at); }
    if (c.ask === 'guest') { const wait = { x: c.at.x - 13, y: c.at.y - 4 }, six = body.filter((u) => u.def.cls === 'cav').slice(0, 5), rest = body.filter((u) => !six.includes(u)); march(g, rest, wait, 4); if (far(here, wait) < 12) { flee(g, six, c.at, 3); if (R) flee(g, [R], c.at, 2); } else rani(wait); return; }
    march(g, body, c.at, 5); if (R) { if (far(here, c.at) < 9 && !danger) flee(g, [R], c.at, 2); else rani(c.at); }
  },
};
