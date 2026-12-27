// node tools/tests/sights.mjs: no well, cart, haystack, shelter or memorial stone stands in the water or in a building when a battle begins.
import { Game } from '../../js/game.js'; import { summon, CAMPAIGNS } from '../../js/campaigns.js'; import { flora } from '../../js/flora.js';
const R = { well: 0.48, cart: 0.48, haystack: 0.4, herostone: 0.3, pavilion_g: 0.4 }; let bad = 0, n = 0;
for (const id of CAMPAIGNS.flatMap((c) => c.chapters.map((m) => m.id))) {
  let g; try { await summon(id); g = new Game({ seed: 1, difficulty: 'standard', mission: id }); } catch (e) { continue; } // coming soon
  const m = g.map, N = m.size;
  for (const s of flora(m).marks) {
    const r = R[s.name]; if (!r || m.occ[Math.floor(s.y) * N + Math.floor(s.x)]) continue; /* wholly under something: not drawn (js/render.js) */ const at = new Set(); n++;
    for (const [a, b] of [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]]) {
      const k = Math.floor(s.y + b) * N + Math.floor(s.x + a), o = g.byId.get(m.occ[k]); if (m.terrain[k] === 2) at.add('water'); if (o && o.kind === 'building' && o.type !== 'farm') at.add(o.type);
    }
    if (at.size) { bad++; console.log(`  FAULT ${id}: ${s.name} at ${(s.x - m.off).toFixed(1)}, ${(s.y - m.off).toFixed(1)} stands in: ${[...at].join(', ')}`); }
  }
}
console.log(`${n} sights, ${bad} faults`); if (bad) process.exitCode = 1;
