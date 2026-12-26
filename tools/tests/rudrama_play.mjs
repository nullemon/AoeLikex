// The practice player for the campaign of Rani Rudrama Devi, used by pulakeshin.mjs.
// orugallu: halls (from hall to hall in a good order, the village first when it burns, rest after a fight, the Rani behind her men, then all to the gate), wall (straight before the gate, and wait there), front (halls, but the Rani rides in the first row and nobody rests), idle.
import * as file from '../../js/missions/rudrama.js';
// warangal: walls (archers behind the wall where they come, foot soldiers behind the gate that is attacked, the horsemen wait for the last day), sally (the same, but the horsemen ride out at everything), idle.
// chandupatla: queen (the Rani goes to the side that is pressed, her general to the next one; horsemen and guardsmen clear the road with him, the messenger rides behind them), tent (the same, but the Rani stays in her tent), noroad (the Rani goes where she is needed, but nobody clears the road), idle.
export const GOOD = { orugallu: ['halls'], warangal: ['walls'], chandupatla: ['queen'] }, BAD = { orugallu: ['wall', 'front', 'idle'], warangal: ['sally', 'idle'], chandupatla: ['tent', 'noroad', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const flee = (g, us, to, slack = 2) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3.5)); if (w.length) g.cmdMove(w, to.x, to.y, false); };
const march = (g, us, to, slack = 4) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 5))); if (w.length) g.cmdMove(w, to.x, to.y, true); };
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length }), health = (us) => us.reduce((s, u) => s + u.hp, 0) / us.reduce((s, u) => s + u.maxHp, 0);
const work = (g) => { // the city works and trains: villagers to the fields, and a soldier of each kind whenever the stores allow it
      const hands = g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.owner === 0 && e.type === 'villager' && !e.order), farms = g.ents.filter((e) => e.kind === 'building' && !e.dead && e.owner === 0 && e.type === 'farm'); hands.forEach((v, n) => { if (farms.length) g.cmdGather([v], farms[n % farms.length]); });
      for (const [house, type] of [['range', 'archer'], ['stable', 'horseman'], ['barracks', 'spearman']]) { const b = g.ents.find((e) => e.kind === 'building' && !e.dead && e.owner === 0 && e.type === house); if (b && b.queue.length < 2) g.cmdTrain(b, type); } };
export const PLAY = {
  orugallu(g, mode, me) {
    if (mode === 'idle' || !me.length) return; work(g); me = me.filter((u) => u.type !== 'villager'); const T = g.task, P = file.orugallu.places, L = file.LORDS, R = me.find((u) => u.type === 'rudrama'), body = me.filter((u) => u !== R), here = body.length ? mid(body) : R, foes = men(g, 1);
    const open = (k) => T.l[k].s === 'waits' || T.l[k].s === 'out', danger = R && foes.some((u) => far(u, R) < 7), behind = (to, d = 5) => { const q = far(here, to) || 1; return { x: here.x + (here.x - to.x) / q * d, y: here.y + (here.y - to.y) / q * d }; };
    const rani = (to, close) => { if (!R) return; if (mode === 'front') return march(g, [R], to, 1); const f = foes.filter((u) => far(u, R) < 6).sort((x, y) => far(x, R) - far(y, R))[0]; if (f && body.length) { const q = far(here, f) || 1; return flee(g, [R], { x: here.x + (here.x - f.x) / q * 3, y: here.y + (here.y - f.y) / q * 3 }, 1); } R.weak = R.hp < R.maxHp * (R.weak ? 0.75 : 0.45); if (R.weak) flee(g, [R], behind(to, 6), 2); else flee(g, [R], close ? to : behind(to, danger ? 2.5 : 1.5), 1.5); };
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
  warangal(g, mode, me) {
    if (mode === 'idle' || !me.length) return; work(g);
    me = me.filter((u) => u.type !== 'villager'); const T = g.task, S = file.SIEGE, R = me.find((u) => u.type === 'rudrama'), horse = me.filter((u) => u.def.cls === 'cav' && u !== R), bows = me.filter((u) => u.type === 'archer'), foot = me.filter((u) => u !== R && !horse.includes(u) && !bows.includes(u)), foes = men(g, 1);
    const ang = (u) => Math.atan2(u.y - S.C.y, u.x - S.C.x), at = (r, a) => ({ x: S.C.x + r * Math.cos(a), y: S.C.y + r * Math.sin(a) }); if (R) flee(g, [R], S.C, 3);
    if (T.chase) { const prey = foes.filter((u) => u.goes); if (g.time < T.chase + 10) { march(g, [...horse, ...foot, ...bows], S.WEST, 4); return; } for (const [us, k] of [[horse, 1], [foot, 0], [bows, 0]]) { if (!us.length) continue; const m = mid(us), t = prey.sort((a, b) => far(a, m) - far(b, m))[0]; if (t) { const w = us.filter((u) => !u.order || u.order.t !== 'attack' || !g.byId.get(u.order.id) || g.byId.get(u.order.id).dead || g.byId.get(u.order.id).fled); if (w.length) g.cmdMove(w, t.x, t.y, true); } else march(g, us, k ? S.EXIT : S.OUT.W, 5); } return; }
    const threat = foes.filter((u) => u.party && far(u, S.C) < 34), inside = foes.filter((u) => far(u, S.C) < 21);
    if (inside.length) { const t = mid(inside); march(g, foot, t, 2); march(g, bows, at(Math.max(0, far(t, S.C) - 5), ang(t)), 2); if (inside.length > 5 || mode === 'sally') march(g, horse, t, 2); return; }
    if (!threat.length) { flee(g, bows, { x: S.C.x - 12, y: S.C.y }, 6); flee(g, foot, { x: S.C.x + 12, y: S.C.y }, 6); flee(g, horse, { x: S.C.x, y: S.C.y + 14 }, 6); return; }
    const groups = {}; for (const u of threat) (groups[u.party] ||= []).push(u); const list = Object.values(groups).sort((a, b) => b.length - a.length), main = list[0], a = ang(mid(main)), gate = main[0].what === 'gate';
    flee(g, bows, at(gate ? 18.5 : 20.6, a), 2); flee(g, foot, at(gate ? 15.5 : 16, a), 3);
    if (mode === 'sally') { const t = mid(main); march(g, horse, t, 3); } else flee(g, horse, { x: S.C.x, y: S.C.y + 14 }, 6);
  },
  chandupatla(g, mode) {
    if (mode === 'idle') return; const T = g.task, P = file.chandupatla.places, all = g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.owner === 0), foes = men(g, 1);
    const R = all.find((u) => u.type === 'oldrani'), M = all.find((u) => u.type === 'mallikarjuna'), Q = all.find((u) => u.type === 'ranimessenger'), body = all.filter((u) => !u.fled && !u.def.hero && u !== Q);
    const POST = { L: P.LEFT, R: P.RIGHT, F: P.FRONT }; for (const u of body) u.grp ??= u.def.cls === 'cav' || u.type === 'guardsman' ? 'X' : Object.keys(POST).sort((a, b) => far(u, POST[a]) - far(u, POST[b]))[0];
    const press = Object.fromEntries(Object.keys(POST).map((k) => [k, foes.filter((v) => far(v, POST[k]) < 13 && v.side !== 'road' && v.side !== 'hunt').length])), order = Object.keys(POST).sort((a, b) => press[b] - press[a]);
    const X = body.filter((u) => u.grp === 'X'), onroad = mode !== 'noroad' && !T.sent && g.time > 112, block = foes.filter((v) => (v.side === 'road' || v.side === 'hunt'));
    for (const k of Object.keys(POST)) march(g, body.filter((u) => u.grp === k), POST[k], 3.5);
    const behind = (k) => ({ x: POST[k].x + (P.TENT.x - POST[k].x) * 0.3, y: POST[k].y + (P.TENT.y - POST[k].y) * 0.3 });
    if (R && mode !== 'tent') { const a = order[0], b = order[1]; let to = P.TENT; if (press[a]) { to = behind(a); if (press[b] > press[a] * 0.5 && far(POST[a], POST[b]) < 15) to = { x: (POST[a].x + POST[b].x) / 2 - (POST[a].x + POST[b].x - 2 * P.TENT.x) * 0.12, y: (POST[a].y + POST[b].y) / 2 - (POST[a].y + POST[b].y - 2 * P.TENT.y) * 0.12 }; } flee(g, [R], to, 1.5); }
    if (onroad) {
      const lead = block.sort((a, b) => far(a, Q || P.BLOCK) - far(b, Q || P.BLOCK))[0], at = lead && far(lead, P.BLOCK) < 30 ? lead : P.BLOCK;
      const open = g.time > file.READY && !block.some((v) => far(v, Q) < 16 || far(v, P.BLOCK) < 10);
      if (Q) { if (T.rode || open) { const guard = X.length ? mid(X) : Q; if (far(Q, guard) < 7 || !X.length || far(Q, P.ROAD) < 8) flee(g, [Q], P.ROAD, 1); else flee(g, [Q], guard, 2); } }
      const goal = Q && T.rode ? (lead && far(lead, Q) < 14 ? lead : { x: Q.x + (P.ROAD.x - Q.x) * 0.25, y: Q.y + (P.ROAD.y - Q.y) * 0.25 }) : at;
      march(g, X, goal, 3); if (M) march(g, [M], X.length ? goal : P.TENT, 3);
    } else { march(g, X, press[order[0]] ? behind(order[0]) : P.TENT, 4); if (M) { const k = mode === 'tent' ? null : R && press[order[1]] && far(R, POST[order[1]]) > 8 ? order[1] : press[order[0]] && R && far(R, POST[order[0]]) > 8 ? order[0] : null; march(g, [M], k ? POST[k] : P.TENT, 3); } }
  },
};
