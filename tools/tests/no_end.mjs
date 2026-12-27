// node tools/tests/no_end.mjs <battle> [mode ...]: does a match end when the player stops playing it through? Standard, seed 1.
// stop25: the practice player until minute 25, then not one order. defend: he builds and trains until the battle begins, then not one order.
// bare: he builds and trains; a minute after the battle has begun every soldier but the leaders is gone: villagers are left.
// A match with NO END is printed with what is left of both sides, the tasks at the top and the last words spoken. LIMIT=<seconds> (default 3600).
import { readdirSync } from 'node:fs';
import { Game } from '../../js/game.js';
import { summon, find } from '../../js/campaigns.js';
const [id, ...asked] = process.argv.slice(2), modes = asked.length ? asked : ['stop25', 'defend', 'bare'], LIMIT = +(process.env.LIMIT || 3600);
await summon(id); const legend = find(id).campaign.id;
let robot = null; for (const f of [`${legend}_play.mjs`, ...readdirSync(new URL('.', import.meta.url)).filter((q) => q.endsWith('_play.mjs') && q !== 'village_play.mjs' && q !== 'levels_play.mjs')]) { try { const m = await import(`./${f}`); if (m.PLAY && m.PLAY[id]) { robot = m; break; } } catch (e) {} }
if (!robot) { console.log(`${id} -: no practice player`); process.exit(0); }
const men = (g) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 0);
for (const mode of modes) {
  const g = new Game({ seed: 1, difficulty: 'standard', mission: id }), log = []; let n = 0, began = null, bare = false;
  const village = !!g.task.village;
  try {
    while (!g.over && g.time < LIMIT) {
      g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') log.push(`${Math.round(g.time)} ${e.text}`); g.events.length = 0;
      const t0 = g.task.village ? g.task.village.t0 : 0; if (began === null && t0 !== null) began = g.time;
      const plays = mode === 'stop25' ? g.time < 1500 : began === null;
      if (++n % 45 === 0 && plays) robot.PLAY[id](g, robot.GOOD[id][0], robot.men ? robot.men(g, 0) : men(g));
      if (plays && g.task.village && t0 === null && g.time > 370) g.mission.act(g, 'village');
      if (mode === 'bare' && !bare && began !== null && g.time > began + 60) { bare = true; for (const u of men(g)) if (u.type !== 'villager' && !u.def.hero) g.kill(u, 1); }
    }
    console.log(`${id} ${mode}${village ? '' : ' (no village)'}: ${g.over || 'NO END'} ${g.task.end || ''} ${(g.time / 60).toFixed(1)} min`);
    if (!g.over) {
      const count = (o) => Object.entries(g.ents.reduce((c, e) => { if (e.kind === 'unit' && !e.dead && !e.fled && e.owner === o) c[e.type] = (c[e.type] || 0) + 1; return c; }, {})).map(([k, v]) => `${k} ${v}`).join(', ');
      console.log(`    yours: ${count(0)}\n    theirs: ${count(1)}\n    tasks: ${g.mission.tasks(g).map((q) => q.text || q).join(' | ')}\n    said: ${log.slice(-4).join(' / ')}`);
    }
  } catch (e) { console.log(`${id} ${mode}: CRASH ${e.stack.split('\n').slice(0, 4).join(' ')}`); }
}
