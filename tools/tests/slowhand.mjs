// node tools/tests/slowhand.mjs <file> <slow|idle|good> <seed> [level=standard] [battle ... | part/parts]: every battle once with one practice player, one line for each game, written to the file as soon as it is over.
// Started again with the same file it leaves out what is there already, so it can be cut off at any moment. LIMIT=<seconds of the game> (default 7200). SHARE=1: several of these at a time share the work: whoever begins a battle puts a mark into the folder <file>.taken (after a cut, delete that folder).
// slow: the good plan by a slow hand, one order every 4 to 5 seconds (village_play.mjs, slowly); he says that the army is ready after 370 seconds on Medium. idle: not one order, nor the button. A practice player is not a person.
// A line: battle, level, player, seed, result, reason, minutes of the game, when the battle began, the first battle (won, setback, or what ended it), attacks of the war, camps taken of all and at which minute, how many armies came, halls lost, how often a leader lay wounded, most soldiers, dead of both sides, seconds of the computer.
import { mkdirSync, appendFileSync, readFileSync, existsSync, readdirSync } from 'node:fs';
import { Game } from '../../js/game.js'; import { CAMPAIGNS, summon, find } from '../../js/campaigns.js'; import { slowly, withWar } from './village_play.mjs';
const [file, how = 'slow', seed = '1', level = 'standard', ...asked] = process.argv.slice(2), LIMIT = +(process.env.LIMIT || 7200), all = CAMPAIGNS.flatMap((c) => c.chapters.map((x) => x.id));
const share = (asked[0] || '').match(/^(\d+)\/(\d+)$/), ids = share ? all.filter((_, i) => i % +share[2] === +share[1] - 1) : asked.length ? asked : all;
const books = []; for (const f of readdirSync(new URL('.', import.meta.url))) if (f.endsWith('_play.mjs') && f !== 'village_play.mjs' && f !== 'levels_play.mjs') { try { books.push([f, await import(`./${f}`)]); } catch (e) { console.log(f, e.message); } }
const fit = (e) => e.kind === 'unit' && !e.dead && !e.fled, min = (s) => (s / 60).toFixed(1);
for (const id of ids) {
  const key = `${id} ${level} ${how} ${seed} `; if (existsSync(file) && readFileSync(file, 'utf8').split('\n').some((l) => l.startsWith(key))) continue;
  if (process.env.SHARE) try { mkdirSync(`${file}.taken/`, { recursive: true }); mkdirSync(`${file}.taken/${key.trim().replaceAll(' ', '-')}`); } catch { continue; }
  let line; const T0 = Date.now();
  try {
    await summon(id); const own = `${find(id).campaign.id}_play.mjs`, robot = (books.find(([f, m]) => f === own && m.PLAY && m.PLAY[id]) || books.find(([, m]) => m.PLAY && m.PLAY[id]) || [])[1]; if (!robot && how !== 'idle') throw new Error('no practice player');
    const g = new Game({ seed: +seed, difficulty: level, mission: id }), plan = how === 'idle' ? '' : process.env.PLAN || (how === 'slow' && robot.SLOW && robot.SLOW[id]) || robot.GOOD[id][0], men = () => (robot.men ? robot.men(g, 0) : g.ents.filter((e) => fit(e) && e.owner === 0)), log = [];
    let n = 0, hands = null, began = null, halls = 0, had = false, lay = 0, down = 0, top = 0, first = ''; const fell = []; const V = g.task.village;
    while (!g.over && g.time < LIMIT) {
      g.tick(1 / 30); if (process.env.TALK) for (const e of g.events) if (e.type === 'say') log.push(`${min(g.time)} ${e.text}`); g.events.length = 0; if (++n % 45) continue;
      if (how !== 'idle') { const play = () => (V && V.free ? withWar(g) : robot.PLAY[id](g, plan, men())); if (how === 'slow') hands = slowly(g, play, hands); else play();
        if (V && V.t0 === null && g.time > (+process.env.READY || { easy: 500, standard: 370, hard: 1e9 }[level])) g.mission.act(g, 'village'); }
      if (began === null && (!V || V.t0 !== null)) began = g.time; if (V && V.free && !first) first = `${V.free.won ? 'won' : 'setback'} (${V.free.why || '-'}) at ${min(g.time)}`;
      if (V && V.free) while (fell.length < V.free.camps.filter((c) => c.fell).length) fell.push(min(g.time));
      const hall = g.ents.some((e) => (e.type === 'town' || e.type === 'camp') && e.owner === 0 && !e.dead && !e.fled && e.built !== false); if (had && !hall) halls++; had = hall; const d = (g.task.leaders || []).filter((l) => l.down).length; if (d > down) lay += d - down; down = d; top = Math.max(top, g.ents.filter((e) => fit(e) && e.owner === 0 && e.type !== 'villager').length);
    }
    const S = V && V.free; line = `${key}| ${g.over || 'NO END'} | ${g.task.end || ''} | ${min(g.time)} | ${V ? '' : 'raid, '}began ${began === null ? '-' : min(began)} | ${first || '-'} | attacks ${S ? S.wave : 0} | camps ${S ? `${S.camps.filter((c) => c.fell).length}/${S.all}, army ${S.army}, fell at ${fell.join(' ') || '-'}` : '-'} | halls lost ${halls} | wounded ${lay} | men ${top} | dead ${g.stats[0].lost}/${g.stats[1].lost} | ${Math.round((Date.now() - T0) / 1000)} s`;
    if (process.env.TALK) console.log(log.join('\n'), JSON.stringify(g.mission.tasks(g)));
  } catch (e) { line = `${key}| CRASH ${e.stack.split('\n').slice(0, 3).join(' ')}`; }
  appendFileSync(file, line + '\n'); console.log(line);
}
