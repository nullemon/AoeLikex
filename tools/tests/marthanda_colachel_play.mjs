// The practice players for Colachel (js/missions/marthanda_colachel.js), run by tools/tests/legend.mjs.
// ring: two guns with nine swordsmen and five archers to each battery, the others with Ramayyan Dalawa and the horsemen to the trench before the land gate; the Maharaja goes to the fisherman when he is called; after that the men of the trench guard the guns of the eastern battery.
// slow: the ring as a newcomer with a slow hand holds it: everybody is sent to a place once and fights there by himself; no order is given in a fight (called by name: legend.mjs colachel standard slow 1 2 3).
// land: every soldier at the trench, the guns alone in the batteries. beach: nobody at the trench. noask: the ring, but the Maharaja never goes to the village. idle: nothing.
import { colachel } from '../../js/missions/marthanda_colachel.js';
export const GOOD = { colachel: ['ring'] }, BAD = { colachel: ['land', 'beach', 'noask', 'idle'] };
const P = colachel.places, far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const go = (g, us, to, fight = false, slack = 3) => { const w = us.filter((u) => (!u.order || u.order.t !== 'attack') && (Math.hypot((u.rx ?? 1e9) - to.x, (u.ry ?? 1e9) - to.y) > 0.6 || (!u.order && far(u, to) > slack * 2))); for (const u of w) { u.rx = to.x; u.ry = to.y; } if (w.length) g.cmdMove(w, to.x, to.y, fight); }; // an order is given once, not every second
export const PLAY = {
  colachel(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, foes = g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 1 && !e.bastion), K = me.find((u) => u.type === 'marthanda');
    if (!T.role) { // who goes where
      T.role = 1; const n = { e: 0, s: 0 }, a = { e: 0, s: 0 }; let k = 0;
      for (const u of [...me].sort((p, q) => p.id - q.id)) {
        if (u.type === 'travgun') u.post = k++ < 2 ? 'e' : 's';
        else if (u.type === 'nair' && mode !== 'land' && far(u, P.CAMP) < 14) { const side = n.e <= n.s ? 'e' : 's'; if (n[side] < (mode === 'beach' ? 16 : 9)) { n[side]++; u.post = side; } else u.post = 't'; }
        else if (u.type === 'nairarcher' && mode !== 'land') { const side = a.e <= a.s ? 'e' : 's'; if (a[side] < (mode === 'beach' ? 8 : 5)) { a[side]++; u.post = side; } else u.post = 't'; }
        else u.post = mode === 'beach' ? (u.id % 2 ? 'e' : 's') : 't';
      }
    }
    const at = { e: { x: P.EAST.x - 0.5, y: P.EAST.y }, s: { x: P.SOUTH.x - 0.5, y: P.SOUTH.y + 0.5 }, t: P.TRENCH };
    for (const side of ['e', 's', 't']) {
      const moved = side === 't' && T.known && mode !== 'beach', post = moved ? { x: P.EAST.x - 2.5, y: P.EAST.y + 0.5 } : at[side], men = me.filter((u) => u.post === side && u !== K && u.type !== 'travgun'), near = foes.filter((v) => far(v, post) < (moved ? 8.5 : side === 't' ? 7.5 : 10));
      const foot = men.filter((u) => u.type !== 'nairarcher'), bows = men.filter((u) => u.type === 'nairarcher');
      for (const u of foot) { const t = mode === 'slow' ? null : near.sort((p, q) => far(p, u) - far(q, u))[0]; if (t) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } else go(g, [u], post, false, 3.2); }
      for (const u of bows) if (!u.order || u.order.t !== 'attack') go(g, [u], { x: post.x - (side === 't' ? 0 : 1.5), y: post.y - (side === 't' ? 2 : 0) }, false, 3);
      go(g, me.filter((u) => u.post === side && u.type === 'travgun' && (!u.order || u.order.t !== 'attack')), { x: at[side].x + 0.5, y: at[side].y + (side === 's' ? -1.4 : 1.6) }, false, 2.2); // behind the men, on the side away from the boats
    }
    if (K) { if (T.fish && !T.known && mode !== 'noask') go(g, [K], P.VILLAGE, false, 2.5); else go(g, [K], mode === 'beach' ? { x: P.EAST.x - 3, y: P.EAST.y - 2 } : { x: P.TRENCH.x - 2, y: P.TRENCH.y - 7 }, false, 3); }
  },
};
