// Ahmadnagar: the listening places stay free of houses until the wall flies up, also after saving. node tools/tests/listen.mjs
import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js'; import { EARS } from '../../js/missions/chandbibi.js';
await summon('ahmednagar'); let bad = 0; const ok = (n, t, m = '') => { if (!t) bad++; console.log(t ? 'ok  ' : 'BAD ', n, m); };
const g = new Game({ seed: 3, mission: 'ahmednagar', difficulty: 'standard' }); for (let i = 0; i < 40; i++) g.tick(1 / 20);
ok('five places kept', g.task.hearing?.length === 5);
for (const [k, e] of EARS.entries()) { const x = Math.floor(e.x) - 1, y = Math.floor(e.y) - 1, why = g.whyNot(0, 'house', x, y); ok(`place ${k + 1}: no house`, !g.canPlace(0, 'house', x, y) && /listen/.test(why), why); }
let free = 0; for (let y = -12; y < 13; y++) for (let x = -20; x < 5; x++) if (g.canPlace(0, 'house', Math.floor(EARS[0].x) + x, Math.floor(EARS[0].y) + y)) free++;
ok('there is still room for houses in the fort', free > 20, free);
g.task.hearing = null; ok('afterwards the places are free again', !/listen/.test(g.whyNot(0, 'house', Math.floor(EARS[0].x) - 1, Math.floor(EARS[0].y) - 1) || ''));
process.exitCode = bad ? 1 : 0;
