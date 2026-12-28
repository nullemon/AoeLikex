// node tools/tests/pratap.mjs <chapter|all> <easy|standard|hard|all> <mode|good|bad> <seed ...>: simple practice players for the campaign of Maharana Pratap.
// Modes. haldighati: field (one body after another, then Man Singh), pass (the umbrella to the Jhala, and home), rush (everybody at the centre at once), idle.
// gogunda: roads (from one road to the next), town (straight at the wall), idle. mohi: wait (strike when the columns have gone), early (strike at once).
// dewair: fires (riders to the beacon first), crowd (everybody at the nearest enemy, no beacon held), alone (the Rana rides ahead by himself).
// chittor: hold (gaps by day, captains away from the torches), sally (and break the trenches by night), torch (captains at the gap by night), out (at the guns by day), idle.
// kumbhalgarh: wait (until no picket is left), soon (at one), run (at once), stay. lasthunt: move (before the smoke is full), stay, charge (at the posts at once).
// good: the modes that should win. bad: those that should lose. Prints the result, the length, the dead, and DIFF when a saved game does not come back as it was.
// The whole round is played, about an hour of the game. FIRST=1: only the first battle (rounds.mjs).
import { Game } from '../../js/game.js';
import { MISSIONS } from '../../js/campaigns.js';
import * as file from '../../js/missions/pratap.js';
import { GOOD, BAD, PLAY, men } from './pratap_play.mjs';
import { goes, result } from './rounds.mjs';
import { freeze, thaw } from '../../js/save.js';
for (const id in file) MISSIONS[id] ||= { id, title: id, ...file[id] };
const [chapter = 'all', level = 'all', how = 'good', ...rest] = process.argv.slice(2), talk = process.env.TALK, seeds = rest.length ? rest : ['1'];

let bad = 0;
for (const id of chapter === 'all' ? Object.keys(PLAY) : [chapter]) for (const difficulty of level === 'all' ? ['easy', 'standard', 'hard'] : [level]) for (const mode of how === 'good' ? GOOD[id] : how === 'bad' ? BAD[id] : [how]) for (const seed of seeds) {
  let g = new Game({ seed: +seed, difficulty, mission: id }), n = 0, saved = ''; const log = [], T0 = Date.now(), first = [men(g, 0).length, men(g, 1).length];
  while (goes(g)) {
    g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') log.push(`${Math.round(g.time)} ${e.text}`); g.events.length = 0;
    if (++n % 45 === 0) PLAY[id](g, mode, men(g, 0));
    if (n === 30 * 240) { // saved in the middle, loaded, and played on from there
      const s = JSON.stringify({ ...JSON.parse(freeze(g, null)), luck: seed * 7919 }), r = thaw(s).game, a = JSON.parse(s), b = JSON.parse(freeze(r, null));
      const same = (v) => JSON.stringify(v, (_, x) => (typeof x === 'number' ? Math.round(x * 1e9) / 1e9 : x)); // the last digit of a fraction does not count
      for (const k in a) if (!['at', 'luck', 'players'].includes(k) && same(a[k]) !== same(b[k])) { saved += ` DIFF ${k}`; if (talk) console.log(JSON.stringify(a[k]).slice(0, 300), '//', JSON.stringify(b[k]).slice(0, 300)); }
      saved = saved || ` saved ${Math.round(s.length / 1024)} KB`; g = r;
    }
  }
  const text = g.over ? g.mission.ending(g) : ['', '']; if (saved.includes('DIFF') || text.length !== 2) bad++;
  console.log(id, difficulty, mode, seed, '->', result(g), `${Math.floor(g.time / 60)}:${String(Math.round(g.time % 60)).padStart(2, '0')}`, `men ${first} dead ${g.stats[0].lost}/${g.stats[1].lost}`, `${Date.now() - T0} ms` + saved);
  if (talk) { console.log(log.join('\n')); console.log(g.mission.tasks(g)); }
}
process.exitCode = bad ? 1 : 0;
