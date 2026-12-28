// node tools/tests/rally.mjs: the flag of the hall on trees, a grove or gold: whoever is trained goes to work there; on open ground he walks there, and works if a grove or a rock stands beside it; soldiers go to the flag.
import { Game } from '../../js/game.js'; import { NAMES } from '../../js/regions.js'; let bad = 0; const ok = (w, y, m = '') => { console.log((y ? 'ok   ' : 'BAD  ') + w + ' ' + m); if (!y) bad++; };
for (const res of ['wood', 'food', 'iron', 'stone', null]) { const got = [];
  for (const place of NAMES) { const g = new Game({ seed: 5, size: 188, place, difficulty: 'easy' }), h = g.ents.find((e) => e.owner === 0 && e.type === 'town'), had = new Set(g.ents.map((e) => e.id)), n = res && g.findNode(h.x, h.y, res, 24, null); if (res && !n) continue; g.players[0].res.food = 900;
    if (n) g.cmdRally(h, n.x, n.y, n); else g.cmdRally(h, h.x + 6, h.y + 5, null); g.cmdTrain(h, 'villager'); for (let i = 0; i < 20 * 45; i++) { g.tick(1 / 20); g.events.length = 0; } const u = g.ents.find((e) => e.type === 'villager' && e.owner === 0 && !had.has(e.id)); got.push(u ? (u.order ? u.order.t : 'idle') : 'nobody'); }
  ok(res ? `flag on ${res}` : 'flag on the ground', got.length && got.every((k) => (res ? k === 'gather' || k === 'return' : ['idle', 'gather', 'return'].includes(k))), got.join(' ')); }
process.exitCode = bad ? 1 : 0;
