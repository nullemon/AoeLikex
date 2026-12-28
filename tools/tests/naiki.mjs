// node tools/tests/naiki.mjs <chapter|all> <easy|standard|hard|all> <mode|good|bad> <seed ...>: practice players for Naiki Devi. The modes: naiki_play.mjs.
// The whole round is played, about an hour of the game. FIRST=1: only the first battle (rounds.mjs).
import { Game } from '../../js/game.js';
import { MISSIONS } from '../../js/campaigns.js';
import * as file from '../../js/missions/naiki.js';
import { GOOD, BAD, PLAY, men } from './naiki_play.mjs';
import { goes, result } from './rounds.mjs';
import { freeze, thaw } from '../../js/save.js';
for (const id in file) MISSIONS[id] ||= { id, title: id, ...file[id] };
const [chapter = 'all', level = 'all', how = 'good', ...rest] = process.argv.slice(2), talk = process.env.TALK, seeds = rest.length ? rest : ['1'];

let bad = 0;
for (const id of chapter === 'all' ? Object.keys(PLAY) : [chapter]) for (const difficulty of level === 'all' ? ['easy', 'standard', 'hard'] : [level]) for (const mode of how === 'good' ? GOOD[id] : how === 'bad' ? BAD[id] : [how]) for (const seed of seeds) {
  let g = new Game({ seed: +seed, difficulty, mission: id }), n = 0, saved = ''; const log = [], T0 = Date.now(), first = [men(g, 0).length, men(g, 1).length];
  while (goes(g)) {
    g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') log.push(`${Math.round(g.time)} ${e.text}`); g.events.length = 0;
    if (process.env.TRACE && n % 600 === 0) { const F = men(g, 1), I = men(g, 0); console.log(Math.round(g.time), 'own', I.length, 'hp', Math.round(I.reduce((s, u) => s + u.hp, 0)), 'foe', F.length, 'hp', Math.round(F.reduce((s, u) => s + u.hp, 0)), 'dry', g.task.dry.toFixed(2), 'queen', Math.round(I.find((u) => u.type === 'naiki')?.hp || 0)); }
    if (++n % 45 === 0) PLAY[id](g, mode, men(g, 0));
    if (n === 30 * 240) { // saved in the middle, loaded, and played on from there
      const s = JSON.stringify({ ...JSON.parse(freeze(g, null)), luck: seed * 7919 }), r = thaw(s).game, a = JSON.parse(s), b = JSON.parse(freeze(r, null));
      for (const k in a) if (!['at', 'luck', 'players'].includes(k) && JSON.stringify(a[k]) !== JSON.stringify(b[k])) { saved += ` DIFF ${k}`; if (talk) console.log(JSON.stringify(a[k]).slice(0, 300), '//', JSON.stringify(b[k]).slice(0, 300)); }
      saved = saved || ` saved ${Math.round(s.length / 1024)} KB`; g = r;
    }
  }
  const text = g.over ? g.mission.ending(g) : ['', '']; if (saved.includes('DIFF') || text.length !== 2) bad++;
  console.log(id, difficulty, mode, seed, '->', result(g), `${Math.floor(g.time / 60)}:${String(Math.round(g.time % 60)).padStart(2, '0')}`, `men ${first} dead ${g.stats[0].lost}/${g.stats[1].lost}`, `${Date.now() - T0} ms` + saved);
  if (talk) { console.log(log.join('\n')); console.log(g.mission.tasks(g)); }
}
process.exitCode = bad ? 1 : 0;
