// node tools/tests/foe_village.mjs [battle ...]: the enemy's village lives like the player's: his people bring goods home, houses, fields and barracks rise beside his hall, and when his people and barracks are gone nothing more comes. Nothing counts down.
import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js';
let bad = 0; const ok = (w, y, m = '') => { console.log((y ? 'ok   ' : 'BAD  ') + w + ' ' + m); if (!y) bad++; };
const list = process.argv.slice(2);
for (const id of list.length ? list : ['hydaspes', 'khanwa', 'pratapgad']) {
  await summon(id); const g = new Game({ seed: 3, mission: id, difficulty: 'standard' }), F = g.task.foe; if (!F) { ok(id, true, 'has no camp of its own'); continue; }
  const have = (t) => g.ents.filter((e) => e.base === 1 && !e.dead && (t ? e.type === t : e.kind === 'building')).length, b0 = have(), v0 = have('villager'), seen = []; let clocked = false;
  while (g.time < 1080 && !g.over) { g.tick(1 / 20); g.events.length = 0; if (g.mission.count && g.mission.count(g)) clocked = true; }
  ok(id, have() > b0 + 5 && have('villager') > v0, `buildings ${b0} -> ${have()} (${(F.vill.what || []).join(' ')}), workers ${v0} -> ${have('villager')}, stores ${JSON.stringify(g.players[1].res, (k, v) => (typeof v === 'number' ? Math.round(v) : v))}`); ok(`${id}: no clock`, !clocked);
}
process.exitCode = bad ? 1 : 0;
