// Higher ground (docs/next-work-8.md, B4): from the slope of a hill an arrow hits a quarter harder down on the plain, and from the plain a quarter weaker up at the slope. Open matches only; no battle changes.
// It holds only where the picture shows it: on the bare, broken ground that belongs to a painted hill, at most two steps from its rocks (js/lands.js relief: the hill itself is closed, nobody walks there). Flat lands have none of it.
//   high(map, x, y)          does this place lie on such a slope?
//   edge(map, a, b)          what an arrow from a is worth against b: 1.25, 0.75 or 1
//   sign(g, u)               the panel's little arrows beside the values of a soldier: { at: 'atk' or 'armor', up: does it help him, says: the short line, why }, or null when the ground does not matter now
//   climb(ai, men)           the computer: archers on their way to an enemy take their stand on a slope, if one lies near and reaches him
export const EDGE = 0.25; const REACH = 2, INSIDE = 5, kept = new WeakMap();
const slopes = (map) => {
  let f = kept.get(map.relief); if (f) return f; const N = map.size; f = new Uint8Array(N * N); f.any = false; kept.set(map.relief, f);
  // Only a hill that really rises in the picture: a closed ground of a few tiles is painted as a flat rock. deep: how far inside the hill, in tiles.
  const n = N * N, deep = new Uint8Array(n), rises = new Uint8Array(n); for (let k = 0; k < n; k++) deep[k] = map.steep[k] && !(map.out && map.out[k]) ? 1 : 0;
  for (let d = 1; d < INSIDE; d++) { const was = Uint8Array.from(deep); for (let k = N; k < n - N; k++) if (was[k] === d && was[k - 1] >= d && was[k + 1] >= d && was[k - N] >= d && was[k + N] >= d) deep[k] = d + 1; }
  const ring = REACH + INSIDE - 1; for (let j = ring; j < N - ring; j++) for (let i = ring; i < N - ring; i++) if (deep[j * N + i] >= INSIDE) for (let b = -ring; b <= ring; b++) for (let a = -ring; a <= ring; a++) rises[(j + b) * N + i + a] = 1;
  for (let j = REACH; j < N - REACH; j++) for (let i = REACH; i < N - REACH; i++) { const k = j * N + i; if (!rises[k] || deep[k] || (map.out && map.out[k]) || map.relief[k] <= 0.5) continue; let by = false; for (let b = -REACH; b <= REACH && !by; b++) for (let a = -REACH; a <= REACH; a++) if (deep[k + b * N + a]) { by = true; break; } if (by) { f[k] = 1; f.any = true; } }
  return f;
};
export function high(map, x, y) { if (!map.relief || !map.steep) return false; const i = Math.floor(x), j = Math.floor(y); return map.inside(i, j) && !!slopes(map)[j * map.size + i]; }
export function edge(map, a, b) { if (!map.relief || !map.steep || !slopes(map).any) return 1; const p = high(map, a.x, a.y), q = high(map, b.x, b.y); return p === q ? 1 : p ? 1 + EDGE : 1 - EDGE; }
export const shoots = (d) => !!d.projectile && d.cls !== 'gun'; // arrows, javelins and bullets of men and towers; the stones and balls of the engines come with their own weight

export function sign(g, u) {
  if (g.mission || u.kind !== 'unit' || u.def.caravan || u.def.boat) return null; const own = high(g.map, u.x, u.y);
  if (u.owner === 0 && shoots(u.def) && u.order && u.order.t === 'attack') { const t = g.byId.get(u.order.id); if (t && !t.dead && edge(g.map, u, t) < 1) return { at: 'atk', up: false, says: 'Shoots uphill: hits weaker', why: 'Arrows shot up at a hillside hit a quarter weaker' }; } // whom he shoots at stands higher
  if (!own) return null; return shoots(u.def) ? { at: 'atk', up: true, says: 'On a hillside: hits harder', why: 'Arrows shot down from a hillside hit a quarter harder' } : { at: 'armor', up: true, says: 'On a hillside: safer', why: 'Arrows from below hit a quarter weaker' };
}

export function climb(ai, men) {
  const g = ai.g, map = g.map; if (g.mission || !map.relief || !map.steep || !slopes(map).any) return; let n = 3; // so many at a time
  for (const u of men) {
    if (n <= 0) return; if (!shoots(u.def) || u.def.boat || !u.order || u.order.t !== 'attack' || high(map, u.x, u.y) || (u.climbT || 0) > g.time) continue;
    const t = g.byId.get(u.order.id); if (!t || t.dead || t.kind !== 'unit') continue; const d = g.dist(u, t), far = u.def.range; if (d < far - 1 || d > far + 6) continue; // he shoots already, or it is still a long way
    let best = null, bd = 5; for (let j = -4; j <= 4; j++) for (let i = -4; i <= 4; i++) { const x = Math.floor(u.x) + i + 0.5, y = Math.floor(u.y) + j + 0.5, w = Math.hypot(x - u.x, y - u.y); if (w >= bd || !high(map, x, y) || !map.passableAt(x, y) || Math.hypot(x - t.x, y - t.y) > far || !map.lineClear(u.x, u.y, x, y)) continue; bd = w; best = [x, y]; }
    if (best) { u.climbT = g.time + 20; g.cmdMove([u], best[0], best[1], false); n--; }
  }
}
