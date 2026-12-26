// The practice player for the campaign of Emperor Rajaraja Chola, used by chola.mjs.
// kandalur: three (three parties wait in the dark before the three beaches and strike together: swords and spears at the hulls, the ship that is pushed furthest first; archers at the men who push),
// blob (everybody to the western beach, then along the sand), straight (the same, straight down the hill past the watch fire), fight (everybody strikes at the crews and nobody at a hull), boats (begins with the boats on the right), idle.
import * as file from '../../js/missions/rajaraja.js';
export const GOOD = { kandalur: ['three'] }, BAD = { kandalur: ['blob', 'straight', 'fight', 'boats', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const go = (g, us, to, slack = 3, fight = false) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t === 'attack' || Math.hypot((u.order.x ?? 1e9) - to.x, (u.order.y ?? 1e9) - to.y) > 3)); if (w.length) g.cmdMove(w, to.x, to.y, fight); };
const strike = (g, us, t) => { const w = us.filter((u) => !u.order || u.order.t !== 'attack' || u.order.id !== t.id); if (w.length) g.cmdAttack(w, t); };
export const PLAY = {
  kandalur(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, P = file.kandalur.places, K = me.find((u) => u.type === 'rajaraja'), rest = me.filter((u) => u !== K), foes = men(g, 1);
    if (T.home) { // back up to the hill: all together, the emperor in the middle and last through the gap
      if (!K || !rest.length) return; const c = { x: rest.reduce((n, u) => n + u.x, 0) / rest.length, y: rest.reduce((n, u) => n + u.y, 0) / rest.length }, spread = Math.max(...rest.map((u) => far(u, c)));
      if (mode === 'blob' || mode === 'three') { const f = foes.filter((u) => far(u, c) < 16 || far(u, K) < 12).sort((a, b) => far(a, K) - far(b, K))[0]; go(g, rest, f || (spread > 14 && far(c, P.START) > 20 ? c : P.START), f ? 2 : 4, true); go(g, [K], !f && far(c, P.START) < 12 ? P.START : { x: c.x + 2, y: c.y + 2 }, 2); }
      else { go(g, me, P.START, 3); } // everybody runs for it, each for himself
      return;
    }
    const hulls = (k, lit) => T.s.map((S, i) => ({ S, i, q: P.BERTHS[i], b: g.byId.get(S.id) })).filter((h) => (h.S.state === 'beach' || (lit && h.S.state === 'lit')) && h.b && !h.b.dead && (k === undefined || h.q.k === k));
    const crews = (k) => foes.filter((f) => f.ship !== undefined && P.BERTHS[f.ship].k === k && far(f, P.BERTHS[f.ship]) < 3.5);
    const work = (us, k) => { // one party at one beach: false when nothing is left to do there
      if (!us.length) return true; const unlit = hulls(k), all = hulls(k, true), bows = us.filter((u) => u.def.range > 2), blades = us.filter((u) => u.def.range <= 2); if (!all.length) return false;
      const order = unlit.sort((a, b) => b.S.out - a.S.out || a.i - b.i), n = Math.max(1, Math.min(order.length, Math.floor(blades.length / 5))), busy = crews(k).sort((a, b) => (T.s[b.ship].out + T.s[b.ship].wet * 9) - (T.s[a.ship].out + T.s[a.ship].wet * 9));
      blades.sort((a, b) => a.id - b.id).forEach((u, j) => {
        const threat = foes.filter((f) => far(f, u) < 3 && (f.ship === undefined || (f.order && f.order.t === 'attack'))).sort((a, b) => far(a, u) - far(b, u))[0];
        if (threat && (j % 2 === 0 || !order.length)) strike(g, [u], threat); else if (order.length) strike(g, [u], order[j % n].b); else if (busy.length) strike(g, [u], busy[j % busy.length]); else go(g, [u], P.BEACHES[k].at, 5, true);
      });
      bows.forEach((u, j) => { const t = busy.filter((f) => far(f, u) < 12)[j % 3] || busy[0]; if (t) strike(g, [u], t); else go(g, [u], P.BEACHES[k].at, 5, true); });
      return true;
    };
    if (mode === 'boats') { const b = g.ents.find((e) => e.fish && !e.dead); if (b) strike(g, rest, b); return; }
    const past = (us, gap) => { const way = [{ x: gap.x - 17, y: gap.y - 17 }, gap, { x: gap.x + 11, y: gap.y + 11 }]; for (const u of us) { u.leg ??= 0; while (u.leg < 3 && (far(u, way[u.leg]) < 5 || u.x + u.y > way[u.leg].x + way[u.leg].y + 2)) u.leg++; } for (let n = 0; n < 3; n++) go(g, us.filter((u) => u.leg === n), way[n], 3); return us.filter((u) => u.leg < 3); }; // through the dark between two watch fires
    if (mode === 'fight' || mode === 'blob' || mode === 'straight') {
      const k = [0, 1, 2].find((n) => hulls(n, true).length), late = mode === 'straight' ? [] : past(me, P.GAPS[1]); if (late.length) return;
      if (mode === 'fight') { if (k !== undefined) go(g, me, P.BEACHES[k].at, 4, true); return; }
      if (K) go(g, [K], k === undefined ? P.HILL : P.BEACHES[k].wait, 6); if (k !== undefined) work(rest, k); else go(g, rest, K || P.HILL, 6, true); return;
    }
    // three parties, by kind of soldier, so that each has swords, spears and bows
    const party = [[], [], []]; for (const type of ['cholaguard', 'swordsman', 'archer']) rest.filter((u) => u.type === type).sort((a, b) => a.id - b.id).forEach((u, j) => { u.party ??= j % 3; party[u.party].push(u); });
    if (K) K.party = 1;
    const ready = [0, 1, 2].every((k) => !party[k].length || party[k].filter((u) => far(u, P.BEACHES[k].wait) < 7).length >= party[k].length * 0.8); if (ready || T.first || g.time > 215) T.go ??= g.time;
    if (!T.go) { [0, 1, 2].forEach((k) => { const us = k === 1 && K ? [...party[k], K] : party[k], late = past(us, P.GAPS[k]); go(g, us.filter((u) => u.leg >= 3), P.BEACHES[k].wait, 4); }); return; }
    [0, 1, 2].forEach((k) => { if (work(party[k], k) === false) { const next = [1, 0, 2].find((n) => hulls(n, true).length); if (next !== undefined) work(party[k], next); else go(g, party[k], K || P.HILL, 5, true); } });
    if (K) { const mid = party[1].length ? party[1] : rest, c = mid.length ? { x: mid.reduce((s, u) => s + u.x, 0) / mid.length - 3, y: mid.reduce((s, u) => s + u.y, 0) / mid.length - 3 } : P.HILL; K.weak = K.hp < K.maxHp * (K.weak ? 0.8 : 0.5); go(g, [K], K.weak ? P.BEACHES[1].wait : c, 4); }
  },
};
