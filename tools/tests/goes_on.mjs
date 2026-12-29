// "Attack" on a place in sight of the enemy's houses: do all of them go on at the houses, and nobody stands and looks on? Hand play of Version 94, Khatoli 60:14.
// node tools/tests/goes_on.mjs
import { Game } from '../../js/game.js';
import { summon } from '../../js/campaigns.js'; import { LANDS_OF } from '../../js/single.js';
await summon('khatoli'); let bad = 0; const ok = (n, t, m = '') => { if (!t) bad++; console.log(t ? 'ok  ' : 'BAD ', n, m); };
for (const kind of [null, 'line']) {
  const g = new Game({ seed: 5, mission: 'khatoli', difficulty: 'standard' }); for (let i = 0; i < 60; i++) g.tick(1 / 20);
  const F = g.task.foe, h = g.byId.get(F.hall); for (const e of [...g.active]) if (e.owner === 1 && e.kind === 'unit') g.remove ? g.remove(e) : (e.dead = true);
  h.seen = true; const a = Math.atan2(g.map.size / 2 - h.y, g.map.size / 2 - h.x), P = { x: h.x + Math.cos(a) * 11, y: h.y + Math.sin(a) * 11 }, men = [];
  for (let i = 0; i < 24; i++) { const q = g.map.nearestPassable(Math.floor(P.x + Math.cos(a) * 8 + (i % 6)), Math.floor(P.y + Math.sin(a) * 8 + Math.floor(i / 6)), 6); men.push(g.addUnit('swordsman', 0, q[0] + 0.5, q[1] + 0.5)); }
  g.updateFog(); g.cmdMarch(men, P.x, P.y, { amove: true, kind }); let low = 9, most = 0;
  for (let i = 0; i < 80 * 20; i++) { g.tick(1 / 20); low = Math.min(low, h.dead ? 0 : h.hp / h.maxHp); most = Math.max(most, men.filter((u) => !u.dead && u.order && u.order.t === 'attack').length); }
  ok(`${kind || 'free'}: they go on`, most > 16, `${most} of 24`); ok(`${kind || 'free'}: the main house is struck`, low < 0.97, `down to ${Math.round(low * 100)} of 100`);
}
console.log(bad ? `${bad} BAD` : 'all well'); process.exit(bad ? 1 : 0);
