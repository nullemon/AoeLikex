// node tools/tests/village.mjs <battle> [easy|standard|hard|all] [good|idle|<mode>] [seed ...]: a battle that opens with a village, played by its practice player.
// good: the first good plan of its *_play.mjs. slow: the same plan by a slow hand (village_play.mjs, slowly): one order every 4 to 5 seconds. idle: not one order. Saved and loaded once in the middle, as the tests of the campaigns do it. LIMIT=<seconds> (default 2700).
import { readdirSync } from 'node:fs';
import { Game } from '../../js/game.js';
import { summon, find } from '../../js/campaigns.js';
import { slowly, withWar } from './village_play.mjs';
import { freeze, thaw } from '../../js/save.js';
const [id, level = 'all', how = 'good', ...rest] = process.argv.slice(2), seeds = rest.length ? rest : ['1'], LIMIT = +(process.env.LIMIT || 7200), talk = process.env.TALK;
await summon(id); const legend = find(id).campaign.id;
let robot = null; for (const f of [`${legend}_play.mjs`, ...readdirSync(new URL('.', import.meta.url)).filter((q) => q.endsWith('_play.mjs') && q !== 'village_play.mjs' && q !== 'levels_play.mjs')]) { try { const m = await import(`./${f}`); if (m.PLAY && m.PLAY[id]) { robot = m; break; } } catch (e) { if (talk) console.log(f, e.message); } }
if (!robot) throw new Error(`no practice player for ${id}`);
const men = (g) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 0);
for (const difficulty of level === 'all' ? ['easy', 'standard', 'hard'] : [level]) for (const mode of how === 'good' ? [robot.GOOD[id][0]] : [how]) {
  const out = [];
  for (const seed of seeds) {
    let g = new Game({ seed: +seed, difficulty, mission: id }), n = 0, saved = '', hands = null; const log = [], first = [g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && e.type !== 'villager' && !e.fled).length, g.ents.filter((e) => e.kind === 'unit' && e.owner === 1).length]; let began = 0, top = 0;
    while (!g.over && g.time < LIMIT) {
      if (process.env.DUMP && g.time > (g.told ??= 0) + 600) { g.told = g.time; const n = {}; for (const e of g.ents) if (!e.dead && e.owner >= 0 && e.owner < 2) { const k = (e.owner ? 'foe ' : '') + e.type + (e.fled ? ' FELL' : ''); n[k] = (n[k] || 0) + 1; } console.log(Math.round(g.time), Object.values(g.players[0].res).map(Math.round).join('/'), g.players[0].pop + '/' + g.players[0].popCap, JSON.stringify(n)); const F = g.task.village && g.task.village.free; if (F) { const f = g.ents.find((e) => e.owner === 1 && !e.dead && !e.fled && e.kind === 'unit' && g.players[0].home && Math.hypot(e.x - g.players[0].home.x, e.y - g.players[0].home.y) < 26); console.log('  camps', F.robot && F.robot.go, F.camps.map((C) => { const h = g.byId.get(C.hall); return `${C.name || ''} ${C.fell ? 'fell' : h ? h.type + ' ' + Math.round(h.hp) + (h.dead ? ' dead' : '') : 'no hall'} ${Math.round(C.at.x)},${Math.round(C.at.y)}`; }).join(' | '), 'men', JSON.stringify(g.ents.filter((e) => e.owner === 0 && e.kind === 'unit' && !e.dead && !e.fled && e.type !== 'villager').slice(0, 60).reduce((a, e) => { const k = (e.order ? e.order.t : '-') + (e.path ? '+' : '') + ' ' + Math.round(e.x / 10) * 10 + ',' + Math.round(e.y / 10) * 10; a[k] = (a[k] || 0) + 1; return a; }, {})), 'folk', JSON.stringify(g.ents.filter((e) => e.owner === 0 && e.type === 'villager' && !e.dead).reduce((a, e) => { const o = e.order, k = !o ? 'idle' : o.t + ' ' + (o.res || o.then?.res || ''); a[k] = (a[k] || 0) + 1; return a; }, {}))); } }
      g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') log.push(`${Math.round(g.time)} ${e.text}`); g.events.length = 0;
      if (++n % 45 === 0 && mode !== 'idle') { const play = () => g.task.village && g.task.village.free ? withWar(g) : robot.PLAY[id](g, how === 'slow' ? process.env.PLAN || (robot.SLOW && robot.SLOW[id]) || robot.GOOD[id][0] : mode, (robot.men ? robot.men(g, 0) : men(g))); if (how === 'slow') hands = slowly(g, play, hands); else play(); }
      if (mode !== 'idle' && g.task.village && g.task.village.t0 === null && g.time > (+process.env.READY || { easy: 500, standard: 370, hard: 1e9 }[difficulty])) g.mission.act(g, 'village'); // Easy and Medium: he begins earlier than he must. Hard: he uses the whole quiet time of the game, as whoever is good does; with 280 seconds, a third of it, he met the grown enemy with half an army (READY=<seconds>)
      if (!began && g.task.village && g.task.village.t0 !== null) began = g.time; top = Math.max(top, g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && e.type !== 'villager' && !e.fled).length);
      if (n === 30 * 200) { const s = JSON.stringify({ ...JSON.parse(freeze(g, null)), luck: seed * 7919 }), r = thaw(s).game, a = JSON.parse(s), b = JSON.parse(freeze(r, null)), same = (v) => JSON.stringify(v, (_, x) => (typeof x === 'number' ? Math.round(x * 1e6) / 1e6 : x)); for (const k in a) if (!['at', 'luck', 'players'].includes(k) && same(a[k]) !== same(b[k])) saved += ` DIFF ${k}`; g = r; }
    }
    out.push(g.over === 'victory' ? 1 : 0);
    console.log(id, difficulty, mode, seed, '->', g.over || 'NO END', g.task.end || '', `${(g.time / 60).toFixed(1)} min`, `began ${Math.round(began)}s`, `men at start ${first}, most ${top}, dead ${g.stats[0].lost}/${g.stats[1].lost}`, `goods ${Object.values(g.players[0].res).map(Math.round)}`, saved);
    if (talk) { console.log(log.join('\n')); console.log(g.mission.tasks(g)); }
  }
  console.log(`== ${id} ${difficulty} ${mode}: ${out.reduce((s, v) => s + v, 0)} of ${out.length}`);
}
