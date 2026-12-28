// node tools/tests/tanks.mjs: where a battle sets a stepped tank over an old pool (land.sights, kund_*), no painted water is left round its stones.
import { Game } from '../../js/game.js'; import { summon, CAMPAIGNS } from '../../js/campaigns.js';
let bad = 0, n = 0;
for (const id of CAMPAIGNS.flatMap((c) => c.chapters.map((m) => m.id))) {
  let g; try { await summon(id); g = new Game({ seed: 1, difficulty: 'standard', mission: id }); } catch (e) { continue; } // coming soon
  const m = g.map, N = m.size; if (!m.wash) continue;
  for (const [name, x, y] of m.land.sights || []) {
    if (!name.startsWith('kund')) continue; let wet = 0; n++;
    for (let b = -5; b <= 5; b++) for (let a = -5; a <= 5; a++) { const i = Math.floor(x + m.off) + a, j = Math.floor(y + m.off) + b; let near = false; for (let q = -2; q <= 2; q++) for (let p = -2; p <= 2; p++) if (m.terrain[(j + q) * N + i + p] >= 2) near = true; if (!near && m.wash[j * N + i] > 0.05) wet++; }
    if (wet) { bad++; console.log(`  FAULT ${id}: ${name} at ${x}, ${y}: ${wet} tiles of painted water with no water near them`); }
  }
}
console.log(`${n} tanks, ${bad} faults`); if (bad) process.exitCode = 1;
