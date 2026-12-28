// Bridges of wood and of stone, the rules. A bridge is a part of the land, like a ford: nobody builds it and nobody pulls it down. Armies, carts and machines cross it, boats pass under
// one of stone and stop at one of wood. How it is drawn: js/bridgeview.js. Which pictures it needs and what is known of old bridges: docs/buildings/bridge.md.
// A bridge is a row [kind, x, y, dir, long]: kind 'wood' or 'stone'; x, y its upper corner in tiles; dir 'x' or 'y', the way it leads; long: tiles from end to end, always even, for its
// pieces are two tiles long. It is WIDE tiles broad, so that the largest machines find room. The outer RAMP tiles at each end rise from the bank; at least one of them lies on dry land.
// The water below stays water in map.terrain. map.deck: for each tile the number of its bridge in map.bridges, from 1 on; null where the land has none, as in every battle.
import { BUILDINGS } from './data.js';

export const WIDE = 5, RAMP = 2, LIFT = { wood: 8, stone: 14 }, LONGEST = 30; // LIFT: map pixels from the bank up to the deck
export const KINDS = ['wood', 'stone'], NAMES = { wood: 'Wooden bridge', stone: 'Stone bridge' };
export const unseen = { wood: true, stone: true }; // no open match and no list shows a kind before its pictures are there: js/standins.js
const WATER = 2, FORD = 3; // as in js/map.js

export const sizeOf = ([, , , dir, long]) => (dir === 'x' ? [long, WIDE] : [WIDE, long]);
export const middle = (b) => { const [w, h] = sizeOf(b); return { x: b[1] + w / 2, y: b[2] + h / 2 }; };
export function* tilesOf(b) { const [w, h] = sizeOf(b); for (let j = b[2]; j < b[2] + h; j++) for (let i = b[1]; i < b[1] + w; i++) yield [i, j]; }
export const covers = (b, i, j) => { const [w, h] = sizeOf(b); return i >= b[1] && j >= b[2] && i < b[1] + w && j < b[2] + h; };
// The two landings: a place on the bank, r tiles before each end.
export const landings = (b, r = 2) => { const m = middle(b), l = b[4] / 2 + r; return b[3] === 'x' ? [{ x: m.x - l, y: m.y }, { x: m.x + l, y: m.y }] : [{ x: m.x, y: m.y - l }, { x: m.x, y: m.y + l }]; };

// The bridge over the water at (x, y), the shorter of the two ways, or null when none fits here. what(i, j): 'wet', 'dry' or 'no' (rock, the edge of the land). dirs: only these ways.
export function fit(kind, x, y, what, dirs = 'xy') {
  x = Math.floor(x); y = Math.floor(y); let best = null; const side = WIDE >> 1;
  for (const dir of dirs) {
    const row = (l) => { let wet = 0; for (let s = -side; s <= side; s++) { const c = dir === 'x' ? what(x + l, y + s) : what(x + s, y + l); if (c === 'no') return -1; if (c === 'wet') wet++; } return wet; }; // how many of its tiles are wet here
    const bank = (way) => { for (let l = 0; Math.abs(l) < LONGEST; l += way) { const w = row(l); if (w < 0) return null; if (!w && l) return [1, 2, 3].every((q) => row(l + q * way) >= 0 && (q > 2 || !row(l + q * way))) ? l : null; } return null; };
    if (!row(0)) continue; const a = bank(-1), b = bank(1); if (a === null || b === null) continue;
    const from = a, long = b - a + 1 + ((b - a + 1) % 2); if (long > LONGEST || (best && best[4] <= long)) continue;
    best = dir === 'x' ? [kind, x + from, y - side, 'x', long] : [kind, x - side, y + from, 'y', long];
  }
  return best;
}
// All bridges of a land at once.
export function lay(map, list) {
  map.bridges = list; map.deck = list.length ? new Uint8Array(map.size * map.size) : null; map.deep = map.waters = null;
  list.forEach((b, n) => { for (const [i, j] of tilesOf(b)) if (map.inside(i, j)) map.deck[j * map.size + i] = n + 1; });
  if (map.shifted) map.shifted();
}
export const under = (map, x, y) => { if (!map.deck) return null; const i = Math.floor(x), j = Math.floor(y); return map.inside(i, j) && map.deck[j * map.size + i] ? map.bridges[map.deck[j * map.size + i] - 1] : null; };
// Is a tile on a bridge or within r tiles of one? Nothing grows there and nothing is set down.
export const close = (map, x, y, r) => map.deck !== null && map.bridges.some((b) => { const [w, h] = sizeOf(b); return x > b[1] - r - 1 && y > b[2] - r - 1 && x < b[1] + w + r && y < b[2] + h + r; });
// How high above the bank somebody stands who is on a bridge, in map pixels.
export function lift(map, x, y) { const b = under(map, x, y); if (!b) return 0; const l = b[3] === 'x' ? x - b[1] : y - b[2]; return LIFT[b[0]] * Math.max(0, Math.min(1, l / RAMP, (b[4] - l) / RAMP)); }

// ---- in an open match: in place of some fords. The kind goes by the age: wood in the first two, stone later.
export const kindFor = (age) => (age > 2 && !unseen.stone ? 'stone' : unseen.wood ? null : 'wood');
// For js/regions.js, while the land is laid out. kind: the signs of its tiles ('=' ford, '~' water, '#' rock); saved: the bridges of a saved game (an empty list when it had none), else undefined.
// The ford goes, and the river runs on under the bridge. Where a land has two crossings or more, one at least gets a bridge and one at least stays a ford.
export function span(map, kind, age, seed, saved) {
  const N = map.size, look = kindFor(age); if (saved ? !saved.length : !look || !map.fords.length) return;
  const what = (i, j) => { const k = j * N + i; return !map.inside(i, j) || kind[k] === '#' ? 'no' : kind[k] === '~' || kind[k] === '=' ? 'wet' : 'dry'; };
  const ford = (f) => { const s = [], seen = new Set(), k0 = Math.floor(f.y) * N + Math.floor(f.x); if (kind[k0] === '=') { s.push(k0); seen.add(k0); } for (const k of s) for (const m of [k + 1, k - 1, k + N, k - N]) if (kind[m] === '=' && !seen.has(m)) { seen.add(m); s.push(m); } return s; };
  const near = (b) => map.fords.filter((f) => covers(b, Math.floor(f.x), Math.floor(f.y))), put = [];
  if (saved) for (const b of saved) put.push([b, near(b)]);
  else {
    const dice = (n) => { let h = Math.imul((seed | 0) + n * 7919 + 13, 2654435761); h ^= h >>> 15; return (Math.imul(h, 1103515245) >>> 8 & 1023) / 1024; };
    const all = map.fords.map((f, n) => [fit(look, f.x, f.y, what), [f], dice(n)]).filter(([b]) => b && !map.starts.some((s) => { const m = middle(b); return Math.hypot(s.x - m.x, s.y - m.y) < 24; })).sort((a, b) => a[2] - b[2]);
    const most = map.fords.length > 1 ? Math.min(3, map.fords.length - 1) : all.length && all[0][2] < 0.6 ? 1 : 0;
    for (const [b, f, q] of all) if (put.length < most && (!put.length || q < 0.5) && !put.some(([o]) => { const m = middle(o), n = middle(b); return Math.hypot(m.x - n.x, m.y - n.y) < 26; })) put.push([b, f]);
  }
  for (const [b, fords] of put) for (const f of fords) { for (const k of ford(f)) kind[k] = '~'; Object.assign(f, middle(b), { f: middle(b).x - middle(b).y }); }
  lay(map, put.map(([b]) => b));
}

// ---- how the computer uses them. To the attack its columns cross by themselves: the way over a bridge is the good way (js/regions.js), and there is one more to go round by.
// Nobody forms up on a bridge or right before it, where he would bar the way to those behind him: k is the share of the way from its own hall, and it steps back along it.
export function clear(map, at, k) { let p = at(k); if (!map.deck) return p; for (let n = 0; n < 40 && k > 0.03 && map.bridges.some((b) => { const m = middle(b), [w, h] = sizeOf(b); return Math.abs(p.x - m.x) < w / 2 + 6 && Math.abs(p.y - m.y) < h / 2 + 6; }); n++) p = at(k -= 0.02); return p; }
// The bridges near enough to its town to be held, each with its landing on the home side: [{ b, at, d }], the nearest first.
export function mine(g, owner) {
  const map = g.map, s = map.starts[owner]; if (!map.deck || !s) return [];
  return map.bridges.map((b) => { const at = landings(b, 4).sort((p, q) => Math.hypot(p.x - s.x, p.y - s.y) - Math.hypot(q.x - s.x, q.y - s.y))[0]; return { b, at, d: Math.hypot(at.x - s.x, at.y - s.y) }; }).filter((q) => q.d < 46 && !map.starts.some((o, n) => n !== owner && g.foe(n, owner) && Math.hypot(o.x - q.at.x, o.y - q.at.y) < q.d)).sort((a, b) => a.d - b.d);
}
// In defence it meets an army on the bridge, where few can fight at a time: whoever is free at home goes to the landing while the enemy is still on the far bank or on the planks. Only when it can
// see them (somebody or something of its own stands near), and only with men enough to hold. True: they are on their way, and nobody calls them back to the square.
export function hold(ai, home) {
  const g = ai.g, me = ai.owner; if (g.mission || !g.map.deck || home.length < 6) return false;
  for (const { b, at } of mine(g, me)) {
    const m = middle(b), foes = []; let eye = false;
    g.forUnitsNear(m.x, m.y, b[4] / 2 + 12, (u) => { if (u.dead || u.fled || u.housed) return; if (g.foe(u.owner, me)) { if (u.def.cls !== 'villager' && !u.def.boat) foes.push(u); } else if (u.owner === me) eye = true; });
    if (foes.length < 3 || !(eye || g.active.some((e) => e.owner === me && e.kind === 'building' && e.built && !e.dead && Math.hypot(e.x - m.x, e.y - m.y) < b[4] / 2 + (e.def.los || 6) + 6))) continue;
    if (ai.power(foes) > ai.power(home) * 1.4) continue; // too many: they are awaited under the towers of the town
    const free = home.filter((u) => !u.def.walls && (!u.order || u.order.t !== 'attack') && Math.hypot(u.x - at.x, u.y - at.y) > 5 && !(u.order && u.order.t === 'amove' && Math.hypot(u.order.x - at.x, u.order.y - at.y) < 8));
    if (free.length && !(ai.heldT > g.time)) { ai.heldT = g.time + 4; g.cmdMove(free, at.x, at.y, true); }
    return true;
  }
  return false;
}
// Where a watchtower sees who comes over the bridge: beside the landing on the home side, not in the way. null: no bridge near enough.
export function watch(ai) {
  const g = ai.g; if (g.mission) return null; const size = BUILDINGS.lookout.size;
  for (const { b, at, d } of mine(g, ai.owner)) { if (d < 14 || g.active.some((e) => e.type === 'lookout' && e.owner === ai.owner && !e.dead && Math.hypot(e.x - at.x, e.y - at.y) < 14)) continue; const on = b[3] === 'x';
    for (const r of [WIDE / 2 + 3, -WIDE / 2 - 3, WIDE / 2 + 5, -WIDE / 2 - 5]) { const p = ai.site('lookout', on ? at.x : at.x + r, on ? at.y + r : at.y, 0, 2, false); if (p && !covers(on ? [b[0], b[1] - 9, b[2], 'x', b[4] + 18] : [b[0], b[1], b[2] - 9, 'y', b[4] + 18], p[0] + (size >> 1), p[1] + (size >> 1))) return p; } }
  return null;
}
