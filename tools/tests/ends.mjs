// node tools/tests/ends.mjs: the page after every battle, won with more men than it began with, says no number below nought and no empty word.
import { Game } from '../../js/game.js';
import { summon, CAMPAIGNS } from '../../js/campaigns.js';
let bad = 0, n = 0;
for (const id of CAMPAIGNS.flatMap((c) => c.chapters.map((m) => m.id))) {
  if (id === 'pune') continue; /* counts who came home, and here nobody has walked yet */ await summon(id); const g = new Game({ seed: 1, difficulty: 'standard', mission: id }); g.told = true;
  for (let k = 0; k < 90; k++) g.tick(1 / 30);
  if (g.task && g.task.village) { // more men are trained while the battle runs: also those are counted
    g.mission.act(g, 'village'); for (let k = 0; k < 40; k++) g.tick(1 / 30);
    const at = g.active.find((u) => u.kind === 'unit' && u.owner === 0); for (let k = 0; k < 40; k++) g.addUnit('swordsman', 0, at.x, at.y);
  }
  g.over = 'victory'; let text; try { text = g.mission.ending(g).join(' '); } catch (e) { text = `undefined: ${e.message}`; }
  n++; if (/(^|\s)-\d|NaN|undefined|null/.test(text)) { bad++; console.log(`  FAULT ${id}: ${text.slice(0, 160)}`); }
}
console.log(`${n} pages, ${bad} faults`); process.exitCode = bad ? 1 : 0;
