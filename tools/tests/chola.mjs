// node tools/tests/chola.mjs <chapter|all> <easy|standard|hard|all> <mode|good|bad> <seed ...>: practice players for the campaigns of the Chola emperors. The modes: rajaraja_play.mjs, rajendra_play.mjs.
import { Game } from '../../js/game.js';
import { MISSIONS } from '../../js/campaigns.js';
import { freeze, thaw } from '../../js/save.js';
import { existsSync } from 'fs';
const GOOD = {}, BAD = {}, PLAY = {}, men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
// every file of the two campaigns that is there: js/missions/<name>.js with its practice players in tools/tests/<name>_play.mjs
for (const name of ['rajaraja', 'rajaraja_guest', 'rajaraja_river', 'rajendra', 'rajendra_ganges', 'rajendra_sea']) {
  if (existsSync(new URL(`./${name}_play.mjs`, import.meta.url))) { const m = await import(`./${name}_play.mjs`); Object.assign(GOOD, m.GOOD); Object.assign(BAD, m.BAD); Object.assign(PLAY, m.PLAY); }
  if (existsSync(new URL(`../../js/missions/${name}.js`, import.meta.url))) { const file = await import(`../../js/missions/${name}.js`); for (const id in file) if (file[id] && file[id].setup) MISSIONS[id] ||= { id, title: id, ...file[id] }; }
}
const [chapter = 'all', level = 'all', how = 'good', ...rest] = process.argv.slice(2), talk = process.env.TALK, seeds = rest.length ? rest : ['1'];
let bad = 0; const sum = {};
for (const id of chapter === 'all' ? Object.keys(PLAY) : [chapter]) for (const difficulty of level === 'all' ? ['easy', 'standard', 'hard'] : [level]) for (const mode of how === 'good' ? GOOD[id] : how === 'bad' ? BAD[id] : [how]) for (const seed of seeds) {
  let g = new Game({ seed: +seed, difficulty, mission: id }), n = 0, saved = ''; const log = [], T0 = Date.now(), first = [men(g, 0).length, men(g, 1).length], half = 30 * (+process.env.SAVE || 170);
  while (!g.over && g.time < 1100) {
    g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') log.push(`${Math.round(g.time)} ${e.text}`); g.events.length = 0;
    if (++n % 45 === 0) PLAY[id](g, mode, men(g, 0));
    if (n === half) { // saved in the middle, loaded, and played on from there
      const s0 = JSON.parse(freeze(g, null)); s0.luck = +seed * 13 + 5; const s = JSON.stringify(s0), r = thaw(s).game, // the save draws its luck by chance (js/save.js): here it comes from the seed, so that a run can be repeated
        a = JSON.parse(s), b = JSON.parse(freeze(r, null));
      for (const k in a) if (!['at', 'luck', 'players'].includes(k) && JSON.stringify(a[k]) !== JSON.stringify(b[k])) { saved += ` DIFF ${k}`; if (talk) console.log(JSON.stringify(a[k]).slice(0, 300), '//', JSON.stringify(b[k]).slice(0, 300)); }
      saved = saved || ` saved ${Math.round(s.length / 1024)} KB`; g = r;
    }
  }
  const text = g.over ? g.mission.ending(g) : ['', '']; if (saved.includes('DIFF') || text.length !== 2) bad++;
  const key = `${id} ${difficulty} ${mode}`; sum[key] ??= [0, 0]; sum[key][1]++; if (g.over === 'victory') sum[key][0]++;
  console.log(id, difficulty, mode, seed, '->', g.over || 'NO END', g.task.end || '', `${Math.floor(g.time / 60)}:${String(Math.round(g.time % 60)).padStart(2, '0')}`, `men ${first} dead ${g.stats[0].lost}/${g.stats[1].lost}`, `${Date.now() - T0} ms` + saved);
  if (talk) { console.log(log.join('\n')); console.log(g.mission.tasks(g)); }
}
for (const k in sum) console.log(`${k}: won ${sum[k][0]} of ${sum[k][1]}`);
process.exitCode = bad ? 1 : 0;
