// The three levels of an open match, on the player's side: what he is given. How the rival plays on each is LEVELS in js/ai.js.
// The battles of the campaign keep their own tuning and get nothing of this. The key `standard` stays in code and in saved games; the player reads "Medium".
import { START_RES } from './data.js';

export const LEVEL_NAME = { easy: 'Easy', standard: 'Medium', hard: 'Hard' };
// one plain line each, under the three buttons of the first screen: [open match, battle of a campaign]
export const LEVEL_SAYS = {
  easy: ['More goods at the start, richer rocks and fields, a gentle rival.', 'A milder enemy, for a first try.'],
  standard: ['The usual start, and a rival who grows as you do.', 'The battle as it was planned.'],
  hard: ['Nothing extra, and a rival who comes early and in strength.', 'A stronger enemy, for those who know the battle.'],
};
// stock: what lies in the stores at the start. hands: villagers more than the usual four. Within `near` tiles of the hall fruit groves, stone and gold hold `rich` times
// as much, one more rock of gold and one of stone stand in sight of the hall, and deer graze close by. field: how much more a rice field holds.
// Medium and Hard: nothing; the two sides of the land are alike.
export const GIFT = { easy: { stock: { food: 400, wood: 400, stone: 250, iron: 150 }, hands: 2, near: 15, rich: 1.5, field: 1.25 } };
export const giftOf = (game) => (!game.mission && GIFT[game.difficulty]) || null;

// Called for every game, new or loaded: what holds for the whole match.
export function level(game) { const gift = giftOf(game); if (gift) game.players[0].field = gift.field; }
// Called once, when a new open match is laid out, after the halls stand and before the animals come.
export function ease(game, herds = true) {
  const gift = giftOf(game); if (!gift) return;
  const map = game.map, s = map.starts[0], p = game.players[0], far = (e) => Math.hypot(e.x - s.x, e.y - s.y);
  for (const r in gift.stock) p.res[r] += gift.stock[r] - START_RES[r];
  for (const e of game.ents) if (e.kind === 'node' && e.type !== 'tree' && far(e) < gift.near) e.amount = Math.round(e.amount * gift.rich);
  // a free tile with free ground all round, not behind the tall hall (there: smaller x and y), nearest to d tiles from it at the angle a
  const spot = (d, a, room = 1) => {
    for (let r = 0; r < 5; r += 0.5) for (const t of [0, 0.3, -0.3, 0.6, -0.6, 0.9, -0.9]) for (const q of r ? [d + r, d - r] : [d]) {
      const i = Math.round(s.x + Math.cos(a + t) * q), j = Math.round(s.y + Math.sin(a + t) * q);
      if (q >= 6 && map.areaFree(i - room, j - room, 1 + 2 * room) && map.passable(i, j)) return [i, j];
    }
    return null;
  };
  // the new rock stands on the way to the nearest rocks of its kind, so that whoever has used it up walks on to them by himself
  const rock = (type, d, a) => {
    const next = game.ents.filter((e) => e.kind === 'node' && e.type === type && far(e) < 26).sort((p, q) => far(p) - far(q))[0], at = spot(d, next ? Math.atan2(next.y - s.y, next.x - s.x) : a);
    if (at) game.addNode(type, at[0], at[1]).amount *= gift.rich;
  };
  rock('iron', 7.5, 0.35); rock('stone', 7.5, 1.25);
  for (let k = 0; k < gift.hands; k++) { const at = spot(6, [-0.45, 2.0][k % 2] + k * 0.1, 0); if (at) game.addUnit('villager', 0, at[0] + 0.5, at[1] + 0.5).dir = 3; }
  const at = herds && spot(11, 0.8, 1), herd = game.nextId;
  if (at) ['chital', 'hind', 'hind', 'hind'].forEach((type, n) => game.herds.add(type, at[0] + 0.5 + (n % 2) * 0.9, at[1] + 0.5 + (n >> 1) * 0.9, herd, at[0] + 0.5, at[1] + 0.5));
}
// Called after ease(): none of the player's people begins an open match behind a house or a tree. Whoever would takes the nearest open place.
export function inSight(game) {
  const map = game.map, own = game.ents.filter((e) => e.kind === 'unit' && e.owner === 0);
  for (const u of own) {
    const x = Math.floor(u.x), y = Math.floor(u.y); if (!game.veiled(x, y)) continue; let best = null, low = 1e9;
    for (let j = y - 9; j <= y + 9; j++) for (let i = x - 9; i <= x + 9; i++) {
      const d = Math.hypot(i - x, j - y); if (d >= low || !map.inside(i, j) || !map.passable(i, j) || map.occ[map.idx(i, j)] || game.veiled(i, j) || own.some((v) => v !== u && Math.hypot(v.x - i - 0.5, v.y - j - 0.5) < 0.9)) continue;
      low = d; best = [i + 0.5, j + 0.5];
    }
    if (best) { [u.x, u.y] = best; u.px = u.x; u.py = u.y; }
  }
}

// ------------------------------------------------------------ for the battles of the campaigns that begin with villagers and a small guard (the start kit)
// One rule for all of them, so that no battle needs its own three numbers. Nothing here is used by a battle until its start kit asks for it.
// stock: times the goods the battle gives at the start. quiet: times the seconds before the enemy first comes, and between his marches.
// force: times the size of what he sends. hands: villagers more or fewer than the battle names.
export const RULES = {
  easy: { stock: 1.5, quiet: 1.4, force: 0.75, hands: 2 },
  standard: { stock: 1, quiet: 1, force: 1, hands: 0 },
  hard: { stock: 0.8, quiet: 0.75, force: 1.2, hands: 0 },
};
export const rulesOf = (game) => RULES[game && game.difficulty] || RULES.standard;
// The goods of a start, by level: stockOf(game, { food: 300, wood: 200 }) gives 450 and 300 on Easy, 240 and 160 on Hard; rounded to tens.
export const stockOf = (game, base) => Object.fromEntries(Object.entries(base).map(([r, v]) => [r, Math.round(v * rulesOf(game).stock / 10) * 10]));
// When something of the enemy is due that the battle sets at `seconds` on Medium, and how many men a party of `n` has on this level (never fewer than one).
export const quietOf = (game, seconds) => Math.round(seconds * rulesOf(game).quiet);
export const forceOf = (game, n) => Math.max(1, Math.round(n * rulesOf(game).force));
