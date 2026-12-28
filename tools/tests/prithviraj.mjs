// node tools/tests/prithviraj.mjs <chapter|all> <easy|standard|hard|all> <mode|good|bad> <seed ...>: simple practice players for the campaign of Prithviraj Chauhan (chapter 3: tarain.mjs).
// Modes. gudapura: trust (the king rides to whoever is attacked, takes the works, then the gate), order (everybody sent at the gate, the king stays behind), alone (the king and his guard), idle.
// mahoba: plan (buys and takes grain on one road, goes home by the other), greedy (takes from every village), proud (takes nothing at all), stay (never goes home).
// tarain2: hold (wakes the camp, stands close round the king, eats when it is quiet), chase (everybody after the archers), idle.
// good: the modes that should win. bad: those that should lose. Prints the result, the length, the dead, and DIFF when a saved game does not come back as it was.
// The whole round is played, about an hour of the game. FIRST=1: only the first battle (rounds.mjs).
import { Game } from '../../js/game.js';
import { summon } from '../../js/campaigns.js'; await summon('tarain');
import { GOOD, BAD, PLAY, men } from './prithviraj_play.mjs';
import { goes, result } from './rounds.mjs';
import { freeze, thaw } from '../../js/save.js';
const [chapter = 'all', level = 'all', how = 'good', ...rest] = process.argv.slice(2), talk = process.env.TALK, seeds = rest.length ? rest : ['1'];

let bad = 0; const sum = {};
for (const id of chapter === 'all' ? Object.keys(PLAY) : [chapter]) for (const difficulty of level === 'all' ? ['easy', 'standard', 'hard'] : [level]) for (const mode of how === 'good' ? GOOD[id] : how === 'bad' ? BAD[id] : [how]) for (const seed of seeds) {
  let g = new Game({ seed: +seed, difficulty, mission: id }), n = 0, saved = '', long = 0; const log = [], T0 = process.cpuUsage().user, first = [men(g, 0).length, men(g, 1).length];
  while (goes(g)) {
    const a = process.cpuUsage().user; g.tick(1 / 30); long = Math.max(long, process.cpuUsage().user - a); for (const e of g.events) if (e.type === 'say') log.push(`${Math.round(g.time)} ${e.text}`); g.events.length = 0;
    if (++n % 45 === 0) PLAY[id](g, mode, men(g, 0));
    if (n === 30 * 200) { // saved in the middle, loaded, and played on from there
      const s = JSON.stringify({ ...JSON.parse(freeze(g, null)), luck: seed * 7919 }), r = thaw(s).game, a = JSON.parse(s), b = JSON.parse(freeze(r, null));
      for (const k in a) if (!['at', 'luck', 'players'].includes(k) && JSON.stringify(a[k]) !== JSON.stringify(b[k])) { saved += ` DIFF ${k}`; if (talk) console.log(JSON.stringify(a[k]).slice(0, 300), '//', JSON.stringify(b[k]).slice(0, 300)); }
      saved = saved || ` saved ${Math.round(s.length / 1024)} KB`; g = r;
    }
  }
  const text = g.over ? g.mission.ending(g) : ['', '']; if (saved.includes('DIFF') || text.length !== 2 || !g.over) bad++;
  const key = `${id} ${difficulty} ${mode}`; (sum[key] ||= [0, 0])[1]++; if (g.over === 'victory') sum[key][0]++;
  console.log(id, difficulty, mode, seed, '->', result(g), `${Math.floor(g.time / 60)}:${String(Math.round(g.time % 60)).padStart(2, '0')}`, `men ${first} dead ${g.stats[0].lost}/${g.stats[1].lost}`, `${Math.round((process.cpuUsage().user - T0) / 1000 / Math.max(0.1, g.time / 60))} ms a minute, longest step ${Math.round(long / 1000)}` + saved);
  if (talk) { console.log(log.join('\n')); console.log(g.mission.tasks(g)); }
}
for (const k in sum) console.log(`${k}: won ${sum[k][0]} of ${sum[k][1]}`);
process.exitCode = bad ? 1 : 0;
