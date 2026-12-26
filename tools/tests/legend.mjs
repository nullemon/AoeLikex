// node tools/tests/legend.mjs <chapter> <easy|standard|hard|all> <mode|good|bad> <seed ...>: practice players for the battles of Lachit Borphukan and Maharaja Marthanda Varma.
// Each battle has its own file js/missions/<legend>_<chapter>.js and its own players tools/tests/<legend>_<chapter>_play.mjs ({ GOOD, BAD, PLAY }). In the middle the game is saved, loaded and played on.
import { Game } from '../../js/game.js';
import { MISSIONS } from '../../js/campaigns.js';
import { freeze, thaw } from '../../js/save.js';
export const FILES = { itakhuli: 'lachit', earthwall: 'lachit', alaboi: 'lachit', varkala: 'marthanda', colachel: 'marthanda', kayamkulam: 'marthanda' };
export const men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
export async function fetched(id) { // the battle and its players, also before it stands in the menu
  const file = await import(`../../js/missions/${FILES[id]}_${id}.js`), robot = await import(`./${FILES[id]}_${id}_play.mjs`);
  MISSIONS[id] ||= { id, title: id, ...file[id] }; return robot;
}
if (process.argv[1] && process.argv[1].endsWith('legend.mjs')) {
  const [chapter, level = 'all', how = 'good', ...rest] = process.argv.slice(2), talk = process.env.TALK, seeds = rest.length ? rest : ['1'], LIMIT = +(process.env.LIMIT || 1100); let bad = 0; const sum = {};
  const robot = await fetched(chapter), id = chapter;
  for (const difficulty of level === 'all' ? ['easy', 'standard', 'hard'] : [level]) for (const mode of how === 'good' ? robot.GOOD[id] : how === 'bad' ? robot.BAD[id] : [how]) for (const seed of seeds) {
    let g = new Game({ seed: +seed, difficulty, mission: id }), n = 0, saved = ''; const log = [], T0 = Date.now(), first = [men(g, 0).length, men(g, 1).length];
    while (!g.over && g.time < LIMIT) {
      g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') log.push(`${Math.round(g.time)} ${e.text}`); g.events.length = 0;
      if (process.env.TRACE && n % (+process.env.TRACE > 1 ? +process.env.TRACE : 600) === 0) console.log(Math.round(g.time), 'own', men(g, 0).length, 'foe', men(g, 1).length, JSON.stringify(g.task).slice(0, 260));
      if (++n % 45 === 0) robot.PLAY[id](g, mode, men(g, 0));
      if (n === 30 * 200) { // saved in the middle, loaded, and played on from there
        const s = freeze(g, null), r = thaw(s).game, a = JSON.parse(s), b = JSON.parse(freeze(r, null));
        for (const k in a) if (!['at', 'luck', 'players'].includes(k) && JSON.stringify(a[k]) !== JSON.stringify(b[k])) { saved += ` DIFF ${k}`; if (talk) console.log(JSON.stringify(a[k]).slice(0, 300), '//', JSON.stringify(b[k]).slice(0, 300)); }
        saved = saved || ` saved ${Math.round(s.length / 1024)} KB`; g = r;
      }
    }
    const text = g.over ? g.mission.ending(g) : ['', '']; if (saved.includes('DIFF') || text.length !== 2 || !g.over) bad++;
    const key = `${difficulty} ${mode}`; sum[key] ||= [0, 0]; sum[key][1]++; if (g.over === 'victory') sum[key][0]++;
    console.log(id, difficulty, mode, seed, '->', g.over || 'NO END', g.task.end || '', `${Math.floor(g.time / 60)}:${String(Math.round(g.time % 60)).padStart(2, '0')}`, `men ${first} left ${men(g, 0).length}/${men(g, 1).length}`, `${Date.now() - T0} ms` + saved);
    if (talk) { console.log(log.join('\n')); console.log(g.mission.tasks(g)); }
  }
  for (const k in sum) console.log(`   ${id} ${k}: won ${sum[k][0]} of ${sum[k][1]}`);
  process.exitCode = bad ? 1 : 0;
}
