// node tools/tests/lasthide.mjs <battle> [easy|standard|hard] [seconds] [seed]: a battle is played well until so many seconds (default 90) before its victory. From there on everybody goes into the houses, and nothing else is done.
// Beside it the same with nobody going in and no order given (stand). in: must not be won where the field has to be held until an hour has come. LIMIT=<seconds> (default 3600), READY=<seconds>.
import { readdirSync } from 'node:fs';
import { Game } from '../../js/game.js';
import { summon, find } from '../../js/campaigns.js';
const [id, difficulty = 'standard', secs = '90', seed = '1'] = process.argv.slice(2), LIMIT = +(process.env.LIMIT || 3600); await summon(id);
let robot = null; for (const f of [`${find(id).campaign.id}_play.mjs`, ...readdirSync(new URL('.', import.meta.url)).filter((q) => q.endsWith('_play.mjs') && q !== 'village_play.mjs' && q !== 'levels_play.mjs')]) { try { const m = await import(`./${f}`); if (m.PLAY && m.PLAY[id]) { robot = m; break; } } catch { /* not this one */ } }
const men = (g) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 0);
function play(until, then) {
  const g = new Game({ seed: +seed, difficulty, mission: id }); let n = 0;
  while (!g.over && g.time < LIMIT) {
    g.tick(1 / 30); g.events.length = 0; n++;
    if (g.time < until) { if (n % 45 === 0) robot.PLAY[id](g, robot.GOOD[id][0], robot.men ? robot.men(g, 0) : men(g)); if (g.task.village && g.task.village.t0 === null && g.time > (+process.env.READY || { easy: 500, standard: 370, hard: 280 }[difficulty])) g.mission.act(g, 'village'); }
    else if (then === 'in' && n % 150 === 0) g.cmdEnter(men(g).filter((u) => !u.housed && g.walksIn(u) && !(u.order && u.order.t === 'enter')));
  }
  return g;
}
const foes = (g) => g.ents.filter((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.fled && !e.base); const say = (g) => `${g.over || 'NO END'} ${g.task.end || ''} ${(g.time / 60).toFixed(1)} min, men ${men(g).length}, inside ${men(g).filter((u) => u.housed).length}, foes ${foes(g).length}, ${g.stats[1].lost} dead`;
const a = play(1e9), W = a.time; if (a.over !== 'victory') { console.log(id, difficulty, 'the good player:', say(a)); process.exit(0); }
if (!a.ents.some((e) => e.kind === 'building' && e.owner === 0 && a.shelters(e) && e.def.room)) { console.log(id, difficulty, 'no house of its own at the end'); process.exit(0); }
const stand = play(W - +secs, 'stand'), hid = play(W - +secs, 'in'); console.log(id, difficulty, hid.over === 'victory' ? 'WON INSIDE' : 'ok', '| good:', say(a), '| stand:', say(stand), '| in:', say(hid));
