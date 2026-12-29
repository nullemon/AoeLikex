// node tools/tests/spares.mjs: at Gagron the Sultan is to be taken alive. The line about the war for the camps must not say that it begins "when Sultan Mahmud Khalji is badly wounded" (docs/writing/PLAY-V94.md). Elsewhere the names stay.
import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js'; import { wayOut } from '../../js/missions/foecamp.js';
let bad = 0; const ok = (w, y, m = '') => { console.log((y ? 'ok   ' : 'BAD  ') + w + '  ' + m); if (!y) bad++; };
for (const [id, named] of [['gagron', false], ['dholpur', true]]) { await summon(id); const g = new Game({ seed: 2, difficulty: 'medium', mission: id }); for (let i = 0; i < 100; i++) { g.tick(1 / 20); g.events.length = 0; } const l = wayOut(g, g.mission.village || {}); ok(id, l && /war for their camps/.test(l) && /badly wounded/.test(l) === named, l); }
process.exitCode = bad ? 1 : 0;
