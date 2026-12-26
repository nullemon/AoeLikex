// node tools/tests/pulakeshin.mjs <chapter|all> <easy|standard|hard|all> <mode|good|bad> <seed ...>: practice players for the campaign of Pulakeshin. The modes: pulakeshin_play.mjs.
import { Game } from '../../js/game.js';
import { MISSIONS } from '../../js/campaigns.js';
import * as file from '../../js/missions/pulakeshin.js';
import * as gupta from '../../js/missions/samudragupta.js';
import * as hammir from '../../js/missions/hammir.js';
import * as sanga from '../../js/missions/sanga.js';
import { GOOD, BAD, PLAY, men } from './pulakeshin_play.mjs';
import * as two from './hammir_play.mjs';
import * as three from './sanga_play.mjs';
import * as bibi from '../../js/missions/chandbibi.js';
import * as four from './chandbibi_play.mjs';
import * as durgavati from '../../js/missions/durgavati.js';
import * as five from './durgavati_play.mjs';
import * as bajirao from '../../js/missions/bajirao.js';
import * as six from './bajirao_play.mjs';
import * as akbar from '../../js/missions/akbar.js';
import * as seven from './akbar_play.mjs';
import * as south from './samudragupta_play.mjs';
import * as maurya from '../../js/missions/chandragupta.js';
import * as eight from './chandragupta_play.mjs';
import * as raya from '../../js/missions/krishnadevaraya.js';
import * as nine from './krishnadevaraya_play.mjs';
import * as rudrama from '../../js/missions/rudrama.js';
import * as ten from './rudrama_play.mjs';
import * as skanda from '../../js/missions/skandagupta.js';
import * as eleven from './skandagupta_play.mjs';
import * as malava from '../../js/missions/yashodharman.js';
import * as twelve from './yashodharman_play.mjs';
import { freeze, thaw } from '../../js/save.js';
Object.assign(GOOD, two.GOOD); Object.assign(BAD, two.BAD); Object.assign(PLAY, two.PLAY);
Object.assign(GOOD, three.GOOD); Object.assign(BAD, three.BAD); Object.assign(PLAY, three.PLAY);
Object.assign(GOOD, four.GOOD); Object.assign(BAD, four.BAD); Object.assign(PLAY, four.PLAY);
for (const m of [five, six]) { Object.assign(GOOD, m.GOOD); Object.assign(BAD, m.BAD); Object.assign(PLAY, m.PLAY); }
for (const id in bajirao) if (bajirao[id] && bajirao[id].setup) MISSIONS[id] ||= { id, title: id, ...bajirao[id] };
for (const id in durgavati) if (durgavati[id] && durgavati[id].setup) MISSIONS[id] ||= { id, title: id, ...durgavati[id] };
for (const id in maurya) if (maurya[id] && maurya[id].setup) MISSIONS[id] ||= { id, title: id, ...maurya[id] };
for (const id in raya) if (raya[id] && raya[id].setup) MISSIONS[id] ||= { id, title: id, ...raya[id] };
for (const id in rudrama) if (rudrama[id] && rudrama[id].setup) MISSIONS[id] ||= { id, title: id, ...rudrama[id] };
for (const id in malava) if (malava[id] && malava[id].setup) MISSIONS[id] ||= { id, title: id, ...malava[id] };
Object.assign(GOOD, twelve.GOOD); Object.assign(BAD, twelve.BAD); Object.assign(PLAY, twelve.PLAY);
Object.assign(GOOD, ten.GOOD); Object.assign(BAD, ten.BAD); Object.assign(PLAY, ten.PLAY);
Object.assign(GOOD, nine.GOOD); Object.assign(BAD, nine.BAD); Object.assign(PLAY, nine.PLAY);
for (const id in skanda) if (skanda[id] && skanda[id].setup) MISSIONS[id] ||= { id, title: id, ...skanda[id] };
Object.assign(GOOD, eleven.GOOD); Object.assign(BAD, eleven.BAD); Object.assign(PLAY, eleven.PLAY);
Object.assign(GOOD, eight.GOOD); Object.assign(BAD, eight.BAD); Object.assign(PLAY, eight.PLAY);
Object.assign(GOOD, seven.GOOD); Object.assign(BAD, seven.BAD); Object.assign(PLAY, seven.PLAY);
for (const id in akbar) if (akbar[id] && akbar[id].setup) MISSIONS[id] ||= { id, title: id, ...akbar[id] };
for (const id in hammir) if (hammir[id] && hammir[id].setup) MISSIONS[id] ||= { id, title: id, ...hammir[id] };
for (const id in sanga) if (sanga[id] && sanga[id].setup) MISSIONS[id] ||= { id, title: id, ...sanga[id] };
for (const id in bibi) if (bibi[id] && bibi[id].setup) MISSIONS[id] ||= { id, title: id, ...bibi[id] };
Object.assign(GOOD, south.GOOD); Object.assign(BAD, south.BAD); Object.assign(PLAY, south.PLAY);
MISSIONS.puri ||= { id: 'puri', title: 'puri', ...file.puri };
for (const id of ['forestkings', 'kanchi']) MISSIONS[id] ||= { id, title: id, ...gupta[id] };
for (const id in file) MISSIONS[id] ||= { id, title: id, ...file[id] };
MISSIONS.threekings ||= { id: 'threekings', title: 'Three Kings', ...gupta.threekings };
const [chapter = 'all', level = 'all', how = 'good', ...rest] = process.argv.slice(2), talk = process.env.TALK, seeds = rest.length ? rest : ['1'];

let bad = 0;
for (const id of chapter === 'all' ? Object.keys(PLAY) : [chapter]) for (const difficulty of level === 'all' ? ['easy', 'standard', 'hard'] : [level]) for (const mode of how === 'good' ? GOOD[id] : how === 'bad' ? BAD[id] : [how]) for (const seed of seeds) {
  let g = new Game({ seed: +seed, difficulty, mission: id }), n = 0, saved = ''; const log = [], T0 = Date.now(), first = [men(g, 0).length, men(g, 1).length];
  while (!g.over && g.time < 900) {
    g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') log.push(`${Math.round(g.time)} ${e.text}`); g.events.length = 0;
    if (process.env.TRACE && n % (+process.env.TRACE > 1 ? +process.env.TRACE : 600) === 0) { const F = men(g, 1), I = men(g, 0); console.log(Math.round(g.time), 'own', I.length, 'hp', Math.round(I.reduce((s, u) => s + u.hp, 0)), 'foe', F.length, 'hp', Math.round(F.reduce((s, u) => s + u.hp, 0)), JSON.stringify({ breath: g.task.breath && Math.round(g.task.breath), over: g.task.over, felled: g.task.felled, day: g.task.day, his: g.task.his && Math.round(g.task.his), loads: g.task.loads, fed: g.task.fed && g.task.fed.join('') })); }
    if (++n % 45 === 0) PLAY[id](g, mode, men(g, 0));
    if (n === 30 * 240) { // saved in the middle, loaded, and played on from there
      const s = JSON.stringify({ ...JSON.parse(freeze(g, null)), luck: seed * 7919 }) /* else every loaded game has other luck, and no seed ends twice the same way */, r = thaw(s).game, a = JSON.parse(s), b = JSON.parse(freeze(r, null));
      for (const k in a) if (!['at', 'luck', 'players'].includes(k) && JSON.stringify(a[k]) !== JSON.stringify(b[k])) { saved += ` DIFF ${k}`; if (talk) console.log(JSON.stringify(a[k]).slice(0, 300), '//', JSON.stringify(b[k]).slice(0, 300)); }
      saved = saved || ` saved ${Math.round(s.length / 1024)} KB`; g = r;
    }
  }
  const text = g.over ? g.mission.ending(g) : ['', '']; if (saved.includes('DIFF') || text.length !== 2) bad++;
  console.log(id, difficulty, mode, seed, '->', g.over || 'NO END', g.task.end || '', `${Math.floor(g.time / 60)}:${String(Math.round(g.time % 60)).padStart(2, '0')}`, `men ${first} dead ${g.stats[0].lost}/${g.stats[1].lost}`, `${Date.now() - T0} ms` + saved);
  if (talk) { console.log(log.join('\n')); console.log(g.mission.tasks(g)); }
}
process.exitCode = bad ? 1 : 0;
