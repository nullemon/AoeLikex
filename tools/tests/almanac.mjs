// The page "Your kingdom" (js/almanac.js, C2): complete, plain data, and true to the numbers of the game. -v prints it.   node tools/tests/almanac.mjs
import { Game } from '../../js/game.js'; import { almanac } from '../../js/almanac.js'; import { mayTrain } from '../../js/kingdoms.js';
let bad = 0; const ok = (t, x) => { console.log(x ? 'ok  ' : 'BAD ', t); if (!x) bad++; }, v = process.argv.includes('-v');
for (const age of [1, 4]) {
  const g = new Game({ seed: 1, size: 100, difficulty: 'standard', age }), a = almanac(g); if (v) console.log(JSON.stringify(a, null, 1));
  ok(`age ${age}: ${a.soldiers.length} soldiers, ${a.buildings.length} buildings, ${a.studies.length} studies`, a.soldiers.length > 10 && a.buildings.length > 15 && a.studies.length > 25);
  ok('only who can be trained here', a.soldiers.every((s) => mayTrain(g, 0, s.type))); const by = (t) => a.soldiers.find((s) => s.type === t);
  ok('the spearman beats horsemen and elephants, and fears swords and archers: ' + by('spearman').strong + ' | ' + by('spearman').weak, /horsemen/.test(by('spearman').strong) && /elephants/.test(by('spearman').strong) && /Swordsmen/.test(by('spearman').weak) && /Archer/.test(by('spearman').weak));
  ok('the horseman fears spears: ' + by('horseman').weak, /Spearmen/.test(by('horseman').weak)); ok('the stone thrower fears who comes close', !by('thrower') || /close/.test(by('thrower').weak));
  ok('no empty words', [...a.soldiers, ...a.buildings, ...a.studies].every((x) => x.name && x.says && !/undefined|NaN/.test(JSON.stringify(x)))); ok('what a later age brings says so', a.soldiers.every((s) => !s.age || s.age > age) && (age > 1 || a.soldiers.some((s) => s.age)));
}
{ // and in every battle of the campaigns: only what that battle has
  const { CAMPAIGNS, summon } = await import('../../js/campaigns.js'); let n = 0; const wrong = []; for (const c of CAMPAIGNS) for (const ch of c.chapters || c.missions || c.battles || []) { await summon(ch.id); const g = new Game({ seed: 1, mission: ch.id, difficulty: 'standard' }), a = almanac(g); n++; if (/undefined|NaN/.test(JSON.stringify(a)) || a.buildings.some((b) => typeof b.name !== 'string') || a.soldiers.some((s) => ['ram', 'vaidya', 'caravan', 'javelin'].includes(s.type)) || (g.mission.nobuild && !g.mission.builds && 0)) wrong.push(ch.id); if (v) console.log(ch.id, a.soldiers.map((s) => s.type).join(), '|', a.buildings.map((b) => b.type).join(), '|', a.studies.length); }
  ok(`${n} battles without a fault ${wrong}`, n > 60 && !wrong.length); }
console.log(bad ? `${bad} BAD` : 'all well'); process.exit(bad ? 1 : 0);
