// NEW MEN ARE SEEN COMING. A battle puts its later men where they are needed; if the player is looking at that place, they must not stand there out of nothing.
// A battle that says `walkin: true` is asked here once a second, right after its judge(): men who were added in that second at a place in sight step out of the tents or
// houses close by, or they start at the nearest place from which there is a way and which nobody sees, and walk to where the battle wanted them.
//   walkin: { skip: ['ajja'], far: 60, tents: 9 }   skip: kinds that stay where they were put. far: how many tiles away they may start at most. tents: how near a tent or a house has to be
const HOMES = new Set(['camp', 'house', 'barracks', 'stable', 'range']), far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);

export function walkIn(g, first, how) {
  if (g.over) return; const H = how === true ? {} : how, vis = g.players[0].visible, N = g.map.size, at = (u) => Math.floor(u.y) * N + Math.floor(u.x);
  const fresh = g.active.filter((u) => u.kind === 'unit' && u.id >= first && !u.dead && !u.fled && u.type !== 'villager' && !(H.skip || []).includes(u.type)); if (!fresh.some((u) => vis[at(u)] === 1)) return;
  const taken = new Set(), foes = g.active.filter((u) => u.kind === 'unit' && !u.dead && u.id < first && u.type !== 'villager');
  for (const side of [0, 1]) for (const group of [...heaps(fresh.filter((u) => u.owner === side && !big(u))), ...heaps(fresh.filter((u) => u.owner === side && big(u)))]) {
    const mid = { x: group.reduce((s, u) => s + u.x, 0) / group.length, y: group.reduce((s, u) => s + u.y, 0) / group.length }; if (!group.some((u) => vis[at(u)] === 1)) continue;
    // out of the tents and houses beside them, as long as no enemy stands among these
    const homes = big(group[0]) ? [] : g.active.filter((b) => b.kind === 'building' && !b.dead && b.built && HOMES.has(b.type) && (b.owner === side || b.calm) && far(b, mid) < (H.tents ?? 9) && !foes.some((u) => u.owner !== side && far(u, b) < 6)).sort((a, b) => far(a, mid) - far(b, mid)).slice(0, 4);
    const free = (i, j, k) => g.map.passable(i, j, side) && !taken.has(k); let spots = [];
    if (homes.length) {
      const rings = homes.map((b) => { const r = Math.ceil(b.size / 2) + 1, list = []; for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (Math.max(Math.abs(i), Math.abs(j)) >= r - 1) { const x = Math.floor(b.x) + i, y = Math.floor(b.y) + j; if (free(x, y, y * N + x)) list.push([x, y]); } return list; });
      for (let k = 0; spots.length < group.length && rings.some((l) => l[k]); k++) for (const l of rings) if (l[k]) spots.push(l[k]);
    }
    if (spots.length < group.length) spots = unseen(g, mid, side, group.length, H.far ?? 60, foes, vis, taken);
    if (spots.length < group.length) continue; // everything round about is in sight: they stay
    group.sort((a, b) => far(a, mid) - far(b, mid)).forEach((u, k) => {
      const to = { x: u.x, y: u.y }, [i, j] = spots[k]; taken.add(j * N + i); u.x = u.px = i + 0.5; u.y = u.py = j + 0.5; u.path = null;
      const o = u.order; u.order = null; if (o && o.t === 'move') g.cmdMove([u], o.x, o.y, true); else g.cmdMove([u], to.x, to.y, true);
    });
  }
}

const big = (u) => (u.def.space || 0) > 0.9; // an elephant does not come out of a house
const heaps = (list) => { const out = []; for (const u of list) { const h = out.find((q) => q.some((o) => far(o, u) < 6)); if (h) h.push(u); else out.push([u]); } return out; }; // men who came at the same place
// The nearest ground on foot from there that the player does not see, with room for all, and not among enemies
function unseen(g, from, side, n, most, foes, vis, taken) {
  const N = g.map.size, s = g.map.nearestPassable(Math.floor(from.x), Math.floor(from.y), 12, side, true); if (!s) return [];
  const search = (start, ok, limit) => { const dist = new Map([[start, 0]]), line = [start], out = []; for (let h = 0; h < line.length; h++) { const k = line[h], d = dist.get(k); if (ok(k)) { out.push(k); if (out.length >= limit) break; } if (d >= most) continue; const i = k % N, j = (k - i) / N; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = i + a, y = j + b, q = y * N + x; if (!dist.has(q) && g.map.passable(x, y, side)) { dist.set(q, d + 1); line.push(q); } } } return out; };
  const against = foes.filter((u) => u.owner !== side), chiefs = against.filter((u) => u.def.hero).map((u) => [u, far(u, from) - 2]), /* never nearer to a leader than the battle wanted: not from behind his army */ hidden = (k) => !vis[k] && !taken.has(k), start = search(s[1] * N + s[0], (k) => { if (!hidden(k)) return false; const x = k % N, y = (k - x) / N; if ([[2, 0], [-2, 0], [0, 2], [0, -2]].some(([a, b]) => vis[(y + b) * N + x + a])) return false; return !against.some((u) => Math.hypot(u.x - x, u.y - y) < 9) && !chiefs.some(([u, d]) => Math.hypot(u.x - x, u.y - y) < d); }, 1)[0];
  return start === undefined ? [] : search(start, hidden, n).map((k) => [k % N, Math.floor(k / N)]);
}
