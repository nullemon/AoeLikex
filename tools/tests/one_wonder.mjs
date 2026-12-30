// node tools/tests/one_wonder.mjs: with three rivals only one of them has a wonder at a time on Easy and Medium; on Hard each may (two hours in one window, 42 minutes).
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { LANDS_OF } from '../../js/single.js'; let bad = 0;
for (const [level, second] of [['easy', false], ['standard', false], ['hard', true]]) {
  const g = new Game({ seed: 4, size: 188, place: 'mewar', difficulty: level, age: 3, rules: { limit: 200, rich: true, names: LANDS_OF.mewar[3].slice(0, 4).map((k) => k.name), flags: [], ways: [null, 'even', 'even', 'even'] } }), n = g.players.length, all = [2, 3].map((k) => new AI(g, k)); g.time = 6000; g.players.forEach((p) => { p.age = 3; Object.assign(p.res, { food: 9000, wood: 9000, stone: 9000, iron: 9000 }); });
  for (const a of all) { a.host = () => 0; a.lost = () => false; a.known = {}; } const can = () => all.map((a) => a.strong(99)).join(), before = can(), s = g.map.starts[1]; let w = null;
  for (let r = 6; r < 30 && !w; r++) for (let k = 0; k < 24 && !w; k++) { const x = Math.floor(s.x + Math.cos(k / 3.8) * r), y = Math.floor(s.y + Math.sin(k / 3.8) * r); if (g.canPlace(1, 'wonder', x, y, true)) w = g.addBuilding('wonder', 1, x, y, true); }
  const after = can(); g.kill(w); const again = can(), ok = n === 4 && before === 'true,true' && after === `${second},${second}` && again === 'true,true'; if (!ok) bad++; console.log((ok ? 'ok   ' : 'BAD  ') + `${level}: ${n} sides, before ${before}, while one stands ${after}, when it has fallen ${again}`);
}
process.exitCode = bad ? 1 : 0;
