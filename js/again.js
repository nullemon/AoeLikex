// Single Player, the owner's rule (27 December 2026): a round is a long one, 50 to 60 minutes at the least. When the last rival falls sooner, his house does not give up: a prince of it comes with
// people and soldiers and founds a new town in another part of the country. It is told and shown on the small map. Twice at most, the second time stronger, and never after minute 48: three small towns one after the other were the dull part of a match (three hand plays).
import { PLAYERS } from './data.js';
import { put, raise } from './missions/kit.js';
import { sideOf } from './tidings.js';

const LONG = 2880, TIMES = 2, SHARE = { easy: 0.25, standard: 0.45, hard: 0.6 }, LEAST = { easy: 5, standard: 9, hard: 14 }, STOCK = { easy: 500, standard: 900, hard: 1400 };
const TOWN = [['house', -7, -3], ['house', -7, 1], ['house', 7, -3], ['house', 7, 1], ['barracks', -3, -9], ['range', 3, -9], ['storehouse', -7, 5], ['tower', 6, 6], ['tower', -6, 9]];
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);

function place(g, from, [ROOM, APART, BURNT, FREE, MANY] = [45, 22, 40, 0.75, 10]) { // open ground with goods near, far from the player's houses, not seen just now, and with a way to it
  const map = g.map, own = g.active.filter((e) => e.owner === 0 && e.kind === 'building' && !e.def.line && !e.dead), men = g.active.filter((e) => e.owner === 0 && e.kind === 'unit' && !e.dead), all = [], R = 10;
  const goods = g.ents.filter((e) => e.kind === 'node' && !e.dead && e.type !== 'tree' && !e.def?.wet);
  for (let y = R + 3; y < map.size - R - 3; y += 4) for (let x = R + 3; x < map.size - R - 3; x += 4) {
    if (!map.inside(x, y) || !map.passable(x, y)) continue; const c = { x, y }, d = Math.min(...own.map((e) => far(e, c)), 200); if (d < ROOM || men.some((e) => far(e, c) < APART) || (g.burnt || []).some((q) => far(q, c) < BURNT)) continue; // and never again where a town of theirs has been burned
    let free = 0, n = 0; for (let b = -R; b <= R; b += 2) for (let a = -R; a <= R; a += 2) { n++; if (map.inside(x + a, y + b) && map.passable(x + a, y + b)) free++; }
    if (free < n * FREE) continue; all.push([free / n * 20 + Math.min(14, goods.filter((e) => far(e, c) < 20).length) * 1.2 - Math.abs(d - 75) * 0.12, c]);
  }
  all.sort((a, b) => b[0] - a[0]); const tried = [];
  for (const [, c] of all) { if (tried.some((q) => far(q, c) < 12)) continue; tried.push(c); if (tried.length > MANY) break; map.findPath(from.x, from.y, { x: c.x + 0.5, y: c.y + 0.5 }, 0); if (map.reached) return c; } // 0: his own gates open for him
  return null;
}
// So many new towns can still come: the goal says so, and nobody says before that the match is won.
export const towns = (g) => (g.mission || !mayCome(g) ? 0 : TIMES - (g.again || 0));
// Whether a new town may still follow when the last one falls: nobody is promised the victory before (js/tidings.js).
export const mayCome = (g) => !(g.time > LONG || (g.again || 0) >= TIMES || g.map.land.own || g.rules?.short);
// Asked when the player would win (js/game.js, checkVictory). True: the match goes on.
export function again(g) {
  if (!mayCome(g)) return false;
  const olds = g.map.starts.slice(1).filter(Boolean).map((s) => ({ x: s.x, y: s.y })); g.burnt = [...(g.burnt || []), ...olds];
  const o = g.sides > 2 ? g.lastFell || g.against[0].at(-1) : 1, from = g.active.find((e) => e.owner === 0 && e.kind === 'building' && e.type === 'town' && !e.dead) || g.active.find((e) => e.owner === 0 && !e.dead), at = from && (place(g, from) || place(g, from, [36, 16, 24, 0.6, 24])); /* a country full of the player's houses and men: he is content with less */ if (!at) return false;
  const hall = raise(g, 'town', o, at.x - 2, at.y - 2); if (!hall) return false; const p = g.players[o], lv = g.difficulty, k = 1.5 + (g.again || 0) * 0.6; g.again = (g.again || 0) + 1; g.fallen[o] = false; g.map.starts[o] = { ...g.map.starts[o], x: Math.floor(hall.x), y: Math.floor(hall.y) };
  for (const e of [...g.active]) if (e.owner === o && e.kind === 'building' && !e.dead && e !== hall && far(e, hall) > 25) g.kill(e); // the last huts of the old town are given up
  for (const [type, x, y] of TOWN) raise(g, type, o, hall.x + x - 1, hall.y + y - 1);
  put(g, 'villager', o, hall.x, hall.y + 5, 10, 5); const us = g.active.filter((e) => e.owner === 0 && e.kind === 'unit' && !e.dead && e.type !== 'villager').length, n = Math.round(Math.max(LEAST[lv] || 9, us * (SHARE[lv] || 0.45)) * k); put(g, 'spearman', o, hall.x - 3, hall.y + 8, Math.ceil(n * 0.6), 6); put(g, 'archer', o, hall.x + 4, hall.y + 8, Math.floor(n * 0.4), 5);
  for (const r in p.res) p.res[r] = Math.max(p.res[r], Math.round((STOCK[lv] || 900) * k)); g.recomputePopCap(o);
  const N = g.map.size, seen = g.players[0].explored; for (let j = -6; j <= 6; j++) for (let i = -6; i <= 6; i++) { const x = Math.floor(hall.x) + i, y = Math.floor(hall.y) + j; if (g.map.inside(x, y) && i * i + j * j < 38) seen[y * N + x] = 1; } hall.seen = true;
  const side = sideOf(g, hall.x, hall.y), name = p.realm || PLAYERS[o].name, left = towns(g); g.events = g.events.filter((e) => !(e.type === 'say' && / has fallen\.$/.test(e.text) && e.text.toLowerCase().startsWith(name.toLowerCase()))); // not both at once: they have fallen, and they have not
  g.events.push({ type: 'say', text: `The old town has fallen, but ${name} does not give up! A prince has founded a new town${side ? ` in the ${side}` : ''}. ${left ? `After this one ${left === 1 ? 'one more can' : `${left} more can`} follow, but none after minute ${LONG / 60}.` : 'It is the last: when it falls, the match is won.'}`, bad: true, x: hall.x, y: hall.y }, { type: 'land', x: hall.x, y: hall.y }); return true;
}
