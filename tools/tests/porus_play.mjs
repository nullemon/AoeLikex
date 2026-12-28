// The practice player for the Hydaspes, since the battle opens with a village (tools/tests/village_play.mjs).
// hydaspes: smart (gathers, builds houses, trains spearmen and archers; the army meets every landing together, King Porus stays near the Royal Hall and leaves a fight when he is hurt),
//           scatter (the same army, but every man runs at the nearest enemy alone, and the king with them), idle.
import { withVillage } from './village_play.mjs';
export const GOOD = { hydaspes: ['smart'] }, BAD = { hydaspes: ['scatter', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), foesOf = (g) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === 1);
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
export const PLAY = {
  hydaspes: withVillage((g, mode, me) => {
    const P = me.find((u) => u.type === 'porus'), hall = g.map.starts[0], men = me.filter((u) => u !== P), foes = foesOf(g); if (!men.length) return;
    const m = mid(men), near = foes.filter((f) => far(f, hall) < 60).sort((a, b) => far(a, hall) - far(b, hall));
    if (mode === 'scatter') { for (const u of me) if (foes.length && (!u.order || u.order.t !== 'attack')) g.cmdAttack([u], foes.reduce((b, q) => (far(q, u) < far(b, u) ? q : b))); return; }
    if (near.length) { const t = near[0]; for (const u of men) if (!u.order || (u.order.t !== 'attack' && Math.hypot((u.order.x ?? 0) - t.x, (u.order.y ?? 0) - t.y) > 5)) g.cmdMove([u], t.x, t.y, true); }
    else for (const u of men) if (!u.order && far(u, { x: hall.x + 4, y: hall.y - 9 }) > 8) g.cmdMove([u], hall.x + 4, hall.y - 9, true);
    if (P) { const hot = foes.filter((f) => far(f, P) < 5).length; if (P.hp < P.maxHp * 0.5 || far(P, hall) > 14 || (hot > 3 && far(m, P) > 6)) { if (!P.order || P.order.t !== 'move') g.cmdMove([P], hall.x + 2, hall.y + 3, false); } }
  }, { build: ['house', 'house'], train: { spearman: 3, archer: 2, swordsman: 1 }, villagers: 12, hold: (g) => ({ x: g.map.starts[0].x + 4, y: g.map.starts[0].y - 9 }) }),
};
