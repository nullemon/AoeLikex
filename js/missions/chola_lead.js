// A leader of the Cholas does not fight alone. When enemies are close and hardly any of his own men are beside him,
// and the player has not just ordered him to march somewhere, he falls back to his nearest soldiers.
import { soldiers, mine } from './kit.js';

const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);

export function lead(g, A) {
  if (!A || A.dead || A.fled || (A.order && A.order.t === 'move')) return false;
  const men = soldiers(g, 0).filter((u) => u !== A && !u.def.hero).sort((a, b) => far(a, A) - far(b, A)).slice(0, 6);
  if (men.length < 4 || far(men[3], A) < 5) return false; // four of his men are beside him
  if (!mine(g, 1).some((u) => far(u, A) < 8)) return false;
  const c = { x: men.reduce((s, u) => s + u.x, 0) / men.length, y: men.reduce((s, u) => s + u.y, 0) / men.length };
  if (far(A, c) < 3.5) return false;
  g.cmdMove([A], c.x, c.y);
  return true;
}
