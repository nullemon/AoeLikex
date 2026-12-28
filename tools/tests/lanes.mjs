// node tools/tests/lanes.mjs : a house set beside another leaves a lane by itself (js/lanes.js); fields, towers and walls may touch; where there is no room it stays where it was asked for.
import { Game } from '../../js/game.js';
import { BUILDINGS } from '../../js/data.js';
import { beside, touches } from '../../js/lanes.js';
BUILDINGS.fort.unseen = false; let bad = 0; const ok = (what, v, more = '') => { console.log(v ? '  ok  ' : '  BAD ', what, more); if (!v) bad++; };
const g = new Game({ seed: 7, difficulty: 'easy', herds: false }); g.ai = null; g.revealAll(); for (const e of [...g.ents]) if (e.kind === 'resource' || e.type === 'tree') g.remove?.(e);
const hall = g.ents.find((e) => e.type === 'town' && e.owner === 0); let n = 0, moved = 0, stayed = 0, far = 0;
for (const type of ['house', 'barracks', 'market', 'fort']) for (let y = -14; y < 14; y++) for (let x = -14; x < 14; x++) { const X = Math.round(hall.x + x), Y = Math.round(hall.y + y); if (!g.canPlace(0, type, X, Y)) continue; n++; const at = beside(g, type, X, Y); if (at[0] !== X || at[1] !== Y) { moved++; far = Math.max(far, Math.hypot(at[0] - X, at[1] - Y)); if (touches(g, type, ...at) || !g.canPlace(0, type, ...at)) bad++; } else if (touches(g, type, X, Y)) stayed++; }
ok('places looked at', n > 200, n); ok('those that touched moved aside', moved > 20, `${moved} moved, ${stayed} had no room`); ok('never farther than two tiles and a half', far < 2.6, far.toFixed(2)); ok('almost none stays squeezed', stayed <= moved / 4, stayed);
let f = null; for (let y = -14; y < 14 && !f; y++) for (let x = -14; x < 14 && !f; x++) { const X = Math.round(hall.x + x), Y = Math.round(hall.y + y); if (g.canPlace(0, 'farm', X, Y) && touches(g, 'farm', X, Y)) f = [X, Y]; }
ok('a field may lie against a house', f && beside(g, 'farm', ...f).join() === f.join(), String(f)); console.log(bad ? bad + ' wrong' : 'all well'); process.exit(bad ? 1 : 0);
