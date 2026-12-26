// The practice players for Alaboi (js/missions/lachit_alaboi.js), used by tools/tests/legend.mjs.
// trenches: four parties dig, two in the front row and two on the road back; everybody stands behind the front trenches when the first line comes, and goes home as soon as the gate is open, spearmen last.
// front: the same, but all trenches in the front row and none on the road back. stand: as trenches, but nobody goes home: they wait for the great charge behind what is left of the trenches.
// open: no digging; the first line is met in the open, then home. run: no digging, everybody waits at the gate from the start. idle: nothing.
import { alaboi, DIG, WORK } from '../../js/missions/lachit_alaboi.js';
export const GOOD = { alaboi: ['trenches'] }, BAD = { alaboi: ['stand', 'open', 'run', 'front', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), P = alaboi.places;
const walk = (g, us, to, slack = 2) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t !== 'move' || far(u.order, to) > 2.5)); if (w.length) g.cmdMove(w, to.x, to.y, false); };
const fight = (g, us, to, slack = 5) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && far(u.order, to) > 4))); if (w.length) g.cmdMove(w, to.x, to.y, true); };
const PLAN = { trenches: [[1, 0], [2, 3], [5, 4], [6, 4]], front: [[1, 0], [2, 3], [0, 1], [3, 2]], stand: [[1, 0], [2, 3], [5, 4], [6, 4]] }; // each party: its trenches, one after the other
export const PLAY = {
  alaboi(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, L = me.find((u) => u.type === 'lachit'), men = me.filter((u) => u !== L && !u.bank), lvl = g.difficulty, wait = { x: P.GATE.x - 6.5, y: P.GATE.y + 2.5 };
    const behind = { x: (P.SITES[1].x + P.SITES[2].x) / 2 + 4.5, y: (P.SITES[1].y + P.SITES[2].y) / 2 + 4.5 }, digs = PLAN[mode], comes = DIG[lvl] - 12;
    if (L) walk(g, [L], T.open ? P.INSIDE : wait, 1.5); // out of the way from the start, and home with the first
    if (mode === 'run') return walk(g, men, T.open ? P.INSIDE : wait, T.open ? 1.5 : 5);
    if (T.open && mode !== 'stand') { // home: the spearmen stay a few steps behind the others
      const mid = men.reduce((s, u) => s + far(u, P.GATE), 0) / men.length, rear = men.filter((u) => u.type === 'spearman'), rest = men.filter((u) => u.type !== 'spearman');
      walk(g, rest, P.INSIDE, 1.5); const foe = g.ents.some((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.fled && rear.some((u) => far(u, e) < 7));
      if (mode === 'trenches' && foe && rest.some((u) => far(u, P.GATE) > 12)) return; walk(g, rear, P.INSIDE, 1.5); return;
    }
    if (digs && g.time < comes && !T.first) { // dig
      men.sort((a, b) => a.id - b.id).forEach((u, n) => { const mine = digs[n % digs.length], k = mine.find((q) => T.sites[q].work < 3 * WORK); if (k === undefined) walk(g, [u], behind, 6); else walk(g, [u], { x: P.SITES[k].x + (u.id % 3) - 1, y: P.SITES[k].y + ((u.id >> 2) % 3) - 1 }, 2.4); });
      return;
    }
    if (mode === 'open') return fight(g, men, P.LINES, 6);
    // behind the piece that can still stop most horses, on the far side from their camp: in the front row first, and at the mouth of the narrow way once their third body is beaten (trenches)
    const riders = g.ents.filter((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.fled && e.line === 1 && e.body <= T.body && !e.def.hero).length, back = mode === 'trenches' && (T.back ||= T.body >= 3 && riders <= 2 && g.time > T.first + 160 ? 1 : 0);
    const mid = { x: (P.SITES[1].x + P.SITES[2].x) / 2, y: (P.SITES[1].y + P.SITES[2].y) / 2 }, pick = (row) => { let best = null, most = 0; P.SITES.forEach((q, k) => { if (q.row === row) T.sites[k].ids.forEach((id, n) => { const p = q.pieces[[1, 0, 2][n]], v = id ? T.sites[k].left[n] - far(p, mid) / 40 : 0; if (v > most) { most = v; best = p; } }); }); return best; };
    const best = (back && pick(2)) || pick(1), from = back ? { x: 29 + 80, y: 29 + 73 } : P.CAMP, b = best || behind, d = far(b, from) || 1, to = best ? { x: b.x + (b.x - from.x) / d * 4.5, y: b.y + (b.y - from.y) / d * 4.5 } : behind;
    const foe = g.ents.some((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.fled && far(e, to) < 7); if (foe) fight(g, men, to, 6); else walk(g, men, to, 4.5); // they do not run after riders who turn away
  },
};
