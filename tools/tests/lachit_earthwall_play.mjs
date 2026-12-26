// The practice players for The Wall of Earth (js/missions/lachit_earthwall.js), used by legend.mjs.
// plan: letters as soon as one can be written, twelve carriers at the river gap and twelve at the north gap from the first moment, the rest at the middle; archers and guns behind the piece that is attacked, spears behind them; between the attacks the bank is mended.
// noletters: the same, but nobody writes. small: letters, but all carriers close the small gap first, then the north gap, and the widest last. late: the plan, but the letters only when he is nearly there. stay: letters and baskets as in the plan, but the soldiers stay at their camp. idle: nothing.
import * as file from '../../js/missions/lachit_earthwall.js';
export const GOOD = { earthwall: ['plan'] }, BAD = { earthwall: ['noletters', 'small', 'late', 'stay', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), { BANK, POST, HANDS, REACH } = file.earthwall.places;
const walk = (g, us, to, slack = 2.5) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3)); if (w.length) g.cmdMove(w, to.x, to.y, false); };
const stand = (g, us, to, slack = 5) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot((u.order.x ?? 1e9) - to.x, (u.order.y ?? 1e9) - to.y) > 4))); if (w.length) g.cmdMove(w, to.x, to.y, false); };
const back = (s, d) => { const l = far(s.at, s.behind); return { x: s.at.x + (s.behind.x - s.at.x) * d / l, y: s.at.y + (s.behind.y - s.at.y) * d / l }; };
export const PLAY = {
  earthwall(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, hands = g.ents.filter((e) => e.type === 'basketman' && !e.dead), open = (k) => T.gap[k].n < BANK[k].gap.length;
    const shots = me.filter((u) => u.type === 'archer' || u.type === 'matchlockman'), spears = me.filter((u) => u.type === 'spearman');
    if (T.part === 1) {
      const may = g.mission.acts(g).length > 0; if (may && mode !== 'noletters' && (mode !== 'late' || T.left < 45)) g.mission.act(g, 'letter');
      if (mode === 'small') { const k = [1, 0, 2].find(open); if (k !== undefined) walk(g, hands, BANK[k].at, REACH - 1.5); }
      else { // every carrier has a gap; when it is closed he goes where hands are missing
        const count = [0, 0, 0]; for (const u of hands) { if (u.gap === undefined) u.gap = -1; if (u.gap >= 0 && open(u.gap)) count[u.gap]++; else u.gap = -1; }
        for (const u of hands.filter((u) => u.gap < 0).sort((a, b) => a.id - b.id)) { const k = [2, 0, 1].filter((q) => open(q) && count[q] < (q === 1 ? 6 : HANDS)).sort((a, b) => far(u, BANK[a].at) - far(u, BANK[b].at) + (count[a] - count[b]) * 0.01)[0]; if (k !== undefined) { u.gap = k; count[k]++; } }
        for (const k of [0, 1, 2]) walk(g, hands.filter((u) => u.gap === k), BANK[k].at, REACH - 1.5);
      }
      if (T.left < 60 && mode !== 'stay') { stand(g, shots, back(BANK[2], 3)); stand(g, spears, back(BANK[2], 7)); } // nobody knows yet where they will come: wait in the middle of the line
      return;
    }
    if (T.part === 3) {
      const k = 2 - T.att.k, s = BANK[k]; if (mode !== 'stay') { stand(g, shots, back(s, 2.5), 4); stand(g, spears, back(s, 6), 4); }
      const hole = T.holes[0], spots = hole ? [{ x: 29 + BANK[hole[0]].tiles[hole[1]][0] + 0.5, y: 29 + BANK[hole[0]].tiles[hole[1]][1] + 0.5 }] : [BANK[T.att.k].at]; walk(g, hands, spots[0], REACH - 2); return;
    }
    if (mode === 'stay') return; const s = BANK[T.att.k], side = T.part === 4 ? shots.filter((u) => u.id % 5 === 0) : [], main = shots.filter((u) => !side.includes(u)), broken = T.holes.length > 0;
    stand(g, main, back(s, 3), 4); stand(g, side, back(BANK[1], 2.5), 3);
    if (broken) { const h = T.holes[T.holes.length - 1], p = { x: 29 + BANK[h[0]].tiles[h[1]][0] + 0.5, y: 29 + BANK[h[0]].tiles[h[1]][1] + 0.5 }, q = back({ at: p, behind: BANK[h[0]].behind }, 2); const w = spears.filter((u) => far(u, q) > 3 && (!u.order || u.order.t !== 'attack')); if (w.length) g.cmdMove(w, q.x, q.y, true); } else stand(g, spears, back(s, 5), 4);
  },
};
