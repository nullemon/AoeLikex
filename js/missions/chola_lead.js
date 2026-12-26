// A leader of the Cholas does not fight alone. When enemies are close and hardly any of his own men are beside him,
// and the player has not just ordered him to march somewhere, he falls back to his nearest soldiers.
import { soldiers, mine, clear } from './kit.js';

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

// A wood can close a few steps of ground in on all sides. A crowd can push a man in there, and he never finds the way out. So the forest trees
// that close such a spot in are left out when the battle is set up. (Pipal, banyan and khejri are sights and not forest: they are not touched.)
export function glades(g) {
  const m = g.map, N = m.size, ok = (i, j) => m.inside(i, j) && m.passable(i, j, 0);
  for (let round = 0; round < 5; round++) {
    const seen = new Int32Array(N * N), parts = [null];
    for (let k0 = 0; k0 < N * N; k0++) {
      if (seen[k0] || !ok(k0 % N, (k0 - (k0 % N)) / N)) continue;
      const part = [k0], id = parts.push(part) - 1; seen[k0] = id;
      for (let n = 0; n < part.length; n++) {
        const a = part[n] % N, b = (part[n] - a) / N;
        for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) {
          if ((!x && !y) || !ok(a + x, b + y) || seen[(b + y) * N + a + x] || (x && y && (!ok(a + x, b) || !ok(a, b + y)))) continue;
          seen[(b + y) * N + a + x] = id; part.push((b + y) * N + a + x);
        }
      }
    }
    const shut = new Set(); // the ground just round the small closed spots
    for (const part of parts) if (part && part.length < 60) for (const k of part) { const a = k % N, b = (k - a) / N; for (const [x, y] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) shut.add((b + y) * N + a + x); }
    const gone = g.ents.filter((e) => e.kind === 'node' && e.type === 'tree' && !e.dead && shut.has(Math.floor(e.y) * N + Math.floor(e.x)));
    if (!gone.length) return;
    const out = new Set(gone.map((e) => e.id)); clear(g, (e) => out.has(e.id));
  }
}
