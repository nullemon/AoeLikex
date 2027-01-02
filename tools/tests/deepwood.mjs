// node tools/tests/deepwood.mjs: whoever is sent deep into a wood, rock or a lake, farther than 12 tiles from open ground, goes as near to it as he can. Before 2 January 2027 he stood there as if nobody had heard the order.
import { readFileSync } from 'node:fs';
import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js'; import { bigsiege } from '../../js/bigsiege.js';
let bad = 0; const tell = (ok, what) => { console.log(ok ? '  ok   ' : '  FAULT', what); if (!ok) bad++; }, man = JSON.parse(readFileSync(new URL('../../assets/sprites/manifest.json', import.meta.url)));
for (const [id, x, y, X, Y] of [['tarain', 144.32, 292.55, 128.8, 308.1], ['chittor', 201.9, 45.66, 217.5, 30.1], ['stone', 207.51, 209.93, 185.5, 209.9], ['lastgate', 253.28, 268.47, 275.3, 268.5]]) {
  await summon(id); bigsiege(man);
  for (const type of ['stonethrower', 'swordsman']) {
    const g = new Game({ seed: 1, difficulty: 'standard', mission: id }), u = g.addUnit(type, 0, x, y); u.x = u.px = x; u.y = u.py = y; g.tick(1 / 30); const was = Math.hypot(u.x - X, u.y - Y), closed = !g.map.nearestPassable(Math.floor(X), Math.floor(Y), 12);
    g.cmdMove([u], X, Y, false); const end = (u.path || []).at(-1); for (let k = 0; k < 900 && u.order; k++) { g.tick(1 / 30); g.events.length = 0; if (g.over) g.over = null; } const now = Math.hypot(u.x - X, u.y - Y);
    tell(closed && (!end || Math.hypot(end.x - X, end.y - Y) < was) && now < was - 1, `${id}, ${type}: ${was.toFixed(1)} tiles from it before, ${now.toFixed(1)} after`);
  }
}
console.log(bad ? `${bad} faults` : 'all well'); process.exitCode = bad ? 1 : 0;
