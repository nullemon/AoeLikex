// Two computer players on real country: node tools/tests/land_ai.mjs haldighati 600 24.914,73.703 24.878,73.686   (seconds, and where the two halls stand)
import { MISSIONS } from '../../js/campaigns.js';
import { Game } from '../../js/game.js';
import { AI } from '../../js/ai.js';
import { O, raise, put } from '../../js/missions/kit.js';
import { freeze, thaw } from '../../js/save.js';
const [name = 'haldighati', secs = '600', a, b] = process.argv.slice(2), country = (await import(`../../js/lands/${name}.js`)).default;
const homes = [a, b].map((p, n) => (p ? country.at(...p.split(',').map(Number)) : country.starts[n])).map((p) => p.map(Math.round));
MISSIONS.trial = { id: 'trial', title: 'trial', land: country.with({ starts: homes }), judge() {}, tasks: () => [], setup(g) {
  g.task = {}; homes.forEach((h, p) => { raise(g, 'town', p, O + h[0] - 2, O + h[1] - 2); put(g, 'villager', p, O + h[0] + 4, O + h[1] + 1, 4); put(g, 'spearman', p, O + h[0] + 4, O + h[1] + 4, 1);
    let n = 0; for (let r = 5; r < 16 && n < 30; r++) for (let q = 0; q < 6; q++) { const t = r * 1.7 + q * 1.05, i = Math.round(O + h[0] + Math.cos(t) * r), j = Math.round(O + h[1] + Math.sin(t) * r); if (g.map.areaFree(i, j, 1)) { g.addNode(['berry', 'stone', 'iron', 'tree', 'tree', 'tree'][n % 6], i, j); n++; } } });
  g.herds.settle(); } };
const g = new Game({ mission: 'trial', seed: 5, difficulty: 'standard' }), ais = [new AI(g, 0), new AI(g, 1)], m = g.map; let on = 0, worst = 0, near = [999, 999], sum = 0, n = 0; const t0 = performance.now();
const beasts = g.ents.filter((e) => e.kind === 'beast').length;
while (g.time < +secs && !g.over && performance.now() - t0 < 80000) {
  const t = performance.now(); for (const q of ais) q.update(1 / 30); g.tick(1 / 30); const d = performance.now() - t; worst = Math.max(worst, d); sum += d; n++; g.events.length = 0;
  if (n % 15 === 0) for (const u of g.ents) if (u.kind === 'unit' && !u.dead) { if (m.steep[Math.floor(u.y) * m.size + Math.floor(u.x)]) on++; if (u.type !== 'villager') { const h = homes[1 - u.owner]; near[u.owner] = Math.min(near[u.owner], Math.hypot(u.x - O - h[0], u.y - O - h[1])); } }
}
console.log(name, homes, `time ${g.time.toFixed(0)} over ${g.over}; got ${JSON.stringify(g.players.map((p) => p.got))}; people ${g.players.map((p) => p.pop)}; ages ${g.players.map((p) => p.age)}; beasts at first ${beasts}`);
console.log(`walls ${[0, 1].map((o) => g.ents.filter((e) => e.kind === 'building' && e.owner === o && /wall|gate/.test(e.type)).length)}; buildings ${[0, 1].map((o) => g.ents.filter((e) => e.kind === 'building' && e.owner === o && !/wall|gate/.test(e.type)).length)}; soldiers came within ${near.map((v) => v.toFixed(0))} tiles of the other hall; on crags ${on}; tick mean ${(sum / n).toFixed(2)} worst ${worst.toFixed(0)} ms`);
const s = thaw(freeze(g, ais[1])); console.log('saved and loaded', s.game.ents.length === g.ents.filter((e) => !e.dead).length ? 'ok' : 'BAD'); process.exit(on ? 1 : 0);
