// node tools/tests/given_up.mjs: a camp that the battle itself gives up (Kalinga) does not stay standing where nobody can strike it; who is sent away is not counted among the dead; a soldier of the enemy who falls on his march is.
import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js';
let bad = 0; const ok = (what, yes, more = '') => { if (!yes) bad++; console.log(yes ? 'ok  ' : 'BAD ', what, more ? `(${more})` : ''); };
for (const id of ['kalinga']) {
  await summon(id); const g = new Game({ seed: 3, difficulty: 'standard', mission: id }), run = (s) => { for (let i = 0; i < s * 30 && !g.over; i++) { g.tick(1 / 30); g.events.length = 0; } }; run(1); if (g.task.village?.t0 === null) g.mission.act(g, 'village'); run(5);
  if (id === 'kalinga') { const n = g.stats[0].lost, v = g.ents.find((e) => e.owner === 0 && e.type === 'villager'); v.sent = true; g.kill(v); ok('sent away: not among the dead', g.stats[0].lost === n && g.tally.sides[0].sent === 1);
    const u = g.addUnit('spearman', 1, v.x, v.y), was = g.tally.sides[0].beat.spearman || 0; u.sent = 1; g.kill(u, 0); ok('an enemy who falls on his march counts as beaten', (g.tally.sides[0].beat.spearman || 0) === was + 1); }
  for (let k = 0; k < 6 && !g.task.village.free; k++) { const h = g.active.find((e) => e.kind === 'building' && e.owner === 1 && e.type === 'town' && !e.dead && !e.fled && e.id !== g.task.foe?.hall) || g.active.find((e) => e.kind === 'building' && e.owner === 1 && e.type === 'town' && !e.dead && !e.fled); if (h) g.kill(h, 0); run(70); }
  const left = g.active.filter((e) => e.kind === 'building' && e.owner === 1 && e.type === 'town' && !e.dead && e.fled && e.pitched); ok(`${id}: no camp stands that nobody can strike`, !left.length && !!g.task.village.free, `${left.length}, ${g.over}`);
}
console.log(bad ? `${bad} BAD` : 'all well'); process.exit(bad ? 1 : 0);
