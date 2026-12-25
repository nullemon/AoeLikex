// The practice player for the campaign of Padshah Akbar, used by pulakeshin.mjs in the same way as pulakeshin_play.mjs.
// haldighati_amber: plain (the front goes back to Rakt Talai, all fight there together, drums when the charge is tired), stand (everybody stays below the pass and fights there, drums when tired), early (as plain, but drums at once), silent (as plain, no drums), chase (everybody straight at the pass), idle.
import * as file from '../../js/missions/akbar.js';
export const GOOD = { haldighati_amber: ['plain'] }, BAD = { haldighati_amber: ['stand', 'early', 'chase', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const march = (g, us, to, slack = 5) => { for (const u of us) if (far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3))) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to, slack = 2) => { if (far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3)) g.cmdMove([u], to.x, to.y, false); };
export const PLAY = {
  haldighati_amber(g, mode, me) {
    const T = g.task, M = me.find((u) => u.type === 'mansingh'), army = me.filter((u) => u !== M), P = file.PLAIN; if (mode === 'idle' || !M) return;
    if (T.go && !T.beat && mode !== 'silent' && g.time > T.go + 13 && (mode === 'early' || T.breath < 29)) g.mission.act(g, 'drums');
    const foes = men(g, 1).filter((u) => u.body < 4), line = mode === 'stand' ? { x: file.FRONT.x, y: file.FRONT.y } : mode === 'chase' ? { x: file.FRONT.x + 1, y: file.FRONT.y + 18 } : P;
    army.forEach((u, n) => {
      const shoots = !!u.def.projectile, home = { x: line.x - 9 + (n % 10) * 2, y: line.y + (shoots ? -4 : 2) + Math.floor(n / 10) * 0.9 };
      const f = foes.filter((q) => far(q, line) < (mode === 'stand' || T.turn ? 14 : 8.5)).sort((a, b) => far(a, u) - far(b, u))[0];
      if (f && (T.turn || mode === 'stand' || mode === 'chase' || far(u, line) < 12)) { if (!u.order || u.order.t === 'move') { if (!shoots || far(f, u) > u.def.range) march(g, [u], f, 1); } } else if (far(u, line) > 11) flee(g, u, home, 2); else march(g, [u], home, 2.5);
    });
    flee(g, M, M.hp < M.maxHp * 0.5 ? { x: line.x - 4, y: line.y - 14 } : { x: line.x, y: line.y - 5 }, 2);
  },
};
