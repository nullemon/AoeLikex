// reads along while the slow hand plays; changes nothing
import { readdirSync } from 'node:fs'; import { Game } from './game/js/game.js'; import { summon, find } from './game/js/campaigns.js'; import { slowly, withWar } from './game/tools/tests/village_play.mjs';
const id = process.argv[2]; await summon(id); const books = []; for (const f of readdirSync(new URL('./game/tools/tests/', import.meta.url))) if (f.endsWith('_play.mjs') && f !== 'village_play.mjs' && f !== 'levels_play.mjs') try { books.push([f, await import('./game/tools/tests/' + f)]); } catch {}
const own = find(id).campaign.id + '_play.mjs', robot = (books.find(([f, m]) => f === own && m.PLAY?.[id]) || books.find(([, m]) => m.PLAY?.[id]))[1];
const g = new Game({ seed: 1, difficulty: 'standard', mission: id }), plan = robot.SLOW?.[id] || robot.GOOD[id][0], V = g.task.village; let n = 0, hands = null, next = 0, goes = 0, was = 0, away = 0, ticks = 0;
const men = () => robot.men ? robot.men(g, 0) : g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 0);
console.log(id, 'min | food wood iron stone gold | villagers farms | soldiers room | guard of the next camp, needed | marches so far, share of time on the march | dead own/enemy');
while (!g.over && g.time < 7200) { g.tick(1 / 30); g.events.length = 0; if (++n % 45) continue;
  hands = slowly(g, () => (V.free ? withWar(g) : robot.PLAY[id](g, plan, men())), hands); if (V.t0 === null && g.time > 370) g.mission.act(g, 'village');
  const W = V.free?.robot; if (W) { if (W.go && !was) goes++; was = W.go; ticks++; away += W.go; }
  if (g.time >= next) { next += 300; const A = g.ents.filter((e) => e.owner === 0 && !e.dead && !e.fled), r = g.players[0].res, C = V.free?.camps.find((c) => !c.fell), so = A.filter((e) => e.kind === 'unit' && e.type !== 'villager' && !e.def.unarmed).length;
    const gu = C ? g.ents.filter((e) => e.owner === 1 && e.kind === 'unit' && !e.dead && e.type !== 'villager' && Math.hypot(e.x - C.at.x, e.y - C.at.y) < 20).length : 0;
    console.log((g.time / 60).toFixed(0).padStart(3), '|', ['food', 'wood', 'iron', 'stone', 'gold'].map((k) => k in r ? Math.round(r[k]) : '-').join(' '), '|', A.filter((e) => e.type === 'villager').length, A.filter((e) => e.type === 'farm').length, '|', so, g.popMostOf(0), '|', C ? gu + ', ' + Math.min(44, g.popMostOf(0) * .46, gu * 2 + 12).toFixed(0) : '-', '|', goes, ticks ? Math.round(100 * away / ticks) + '%' : '-', '|', g.stats[0].lost + '/' + g.stats[1].lost); } }
console.log('end', g.over, (g.time / 60).toFixed(1));
