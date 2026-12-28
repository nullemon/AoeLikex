// Where a house stood the earth stays bare and the tall grass lies flat; both are kept in a saved game.
import { Game } from '../../js/game.js'; import { freeze, thaw } from '../../js/save.js';
let bad = 0; const ok = (t, v, m = '') => { console.log(v ? 'ok  ' : 'BAD ', t, m); if (!v) bad++; };
const g = new Game({ seed: 3, size: 188, place: 'ganges' }); g.trod.begin(); const N = g.map.size; let at = null;
for (let j = 20; j < N - 20 && !at; j++) for (let i = 20; i < N - 20; i++) { let n = 0; for (let b = 0; b < 3; b++) for (let a = 0; a < 3; a++) n += g.trod.tiles[(j + b) * N + i + a] && g.map.passable(i + a, j + b) ? 1 : 0; if (n === 9) { at = [i, j]; break; } }
const h = g.addBuilding('house', 0, at[0], at[1], true); ok('nothing is down before', g.trod.level(h.x, h.y, 0) === 0); g.kill(h, 1);
ok('the grass under it lies flat', g.trod.level(h.x, h.y, g.time) > 1.2, g.trod.level(h.x, h.y, g.time).toFixed(2)); ok('its yard is remembered', g.yards.length === 1 && g.yards[0].id === h.id);
for (let k = 0; k < 90; k++) g.tick(1 / 30); const b = thaw(freeze(g)).game; ok('kept in a saved game', b.yards.length === 1 && b.trod.level(h.x, h.y, b.time) > 1.2);
const w = g.addBuilding('wall', 0, at[0] + 6, at[1] + 6, true); if (w) { g.kill(w, 1); ok('a wall leaves no yard', g.yards.length === 1); }
console.log(bad ? bad + ' faults' : 'all well'); process.exit(bad ? 1 : 0);
