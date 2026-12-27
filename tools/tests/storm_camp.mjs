// node tools/tests/storm_camp.mjs <battle> [easy|standard|hard] [seed ...]: the second way to win. The village of the practice player is built up for its full time (READY=<seconds>, default 20 minutes on Medium), then the
// whole army goes for the enemy's home (js/missions/foecamp.js) and for nothing else. Prints how it ends, and when the main house falls.
import { readdirSync } from 'node:fs';
import { Game } from '../../js/game.js'; import { summon, find } from '../../js/campaigns.js';
const [id, level = 'standard', ...rest] = process.argv.slice(2); await summon(id); const legend = find(id).campaign.id; let robot = null;
for (const f of [`${legend}_play.mjs`, ...readdirSync(new URL('.', import.meta.url)).filter((q) => q.endsWith('_play.mjs') && !['village_play.mjs', 'levels_play.mjs'].includes(q))]) { try { const m = await import(`./${f}`); if (m.PLAY && m.PLAY[id]) { robot = m; break; } } catch { /* another legend */ } }
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), READY = +(process.env.READY || { easy: 1500, standard: 1150, hard: 850 }[level]);
for (const seed of rest.length ? rest : ['1']) {
  const g = new Game({ seed: +seed, difficulty: level, mission: id }); let n = 0, down = 0, set = 0, most = 0, near = 999, help = 0, first = 0, hint = 0;
  while (!g.over && g.time < 3600) {
    g.tick(1 / 30); hint += g.events.filter((e) => e.type === 'say' && /Leave some men/.test(e.text)).length; g.events.length = 0; if (++n % 45) continue;
    const men = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && !e.fled), F = g.task.foe, hall = F && g.byId.get(F.hall), wait = g.task.village && g.task.village.t0 === null; if (F && F.down && !down) down = g.time;
    if (wait && g.time < READY) { robot.PLAY[id](g, robot.GOOD[id][0], men); continue; } if (wait) { g.mission.act(g, 'village'); set = g.time; }
    const army = men.filter((u) => u.type !== 'villager' && !(u.def.unarmed)); most = Math.max(most, army.length); if (!F) break; near = Math.min(near, ...army.map((u) => far(u, F.at))); help = Math.max(help, g.ents.filter((e) => e.called && !e.dead).length); if (near < 24 && !first) first = g.time;
    const all = g.ents.filter((e) => e.base && !e.dead && !e.fled && e.kind === 'unit' && (F.down || far(e, F.at) < 26)), arms = all.filter((e) => e.type !== 'villager'), helpers = g.ents.filter((e) => e.called && !e.dead && !e.fled && far(e, F.at) < 40), base = arms.length || helpers.length ? [...arms, ...helpers] : hall && !hall.dead ? [] : all;
    for (const u of army) { if (u.def.hero && u.hp < u.maxHp * 0.5) { if (!u.order) { const h = g.ents.find((e) => e.owner === 0 && ['town', 'camp'].includes(e.type) && !e.dead); if (h) g.cmdMove([u], h.x, h.y + 4, false); } continue; } if (u.order && u.order.t === 'attack') continue; if (far(u, F.at) > 14 && !F.down) { if (!u.order) g.cmdMove([u], F.at.x + (u.id % 7) - 3, F.at.y + (u.id % 4), true); } else if (base.length) g.cmdAttack([u], base.reduce((m, e) => (far(e, u) < far(m, u) ? e : m))); else if (hall && !hall.dead) g.cmdAttack([u], hall); }
  }
  const by = g.task.yield ? (g.task.foe.down && !g.ents.some((e) => e.base && !e.dead && !e.fled && e.kind === 'unit') ? 'camp' : 'king') : g.task.end || '';
  console.log(`storm ${id} ${level} ${seed}: ${g.over || 'no end'} by ${by}, ${(g.time / 60).toFixed(1)} min in all, ${((g.time - set) / 60).toFixed(1)} after setting out, ${first ? ((g.time - first) / 60).toFixed(1) : '-'} at the camp, army ${most}, helpers ${help}, hint ${hint}x, main house fell ${down ? Math.round(down) : 'never'}, lost ${g.stats[0].lost}/${g.stats[1].lost}`);
}
