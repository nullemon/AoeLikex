// No sentence may say, or let one think, that a wounded leader ends a battle with a village: he or she is carried home, and only hall and leader together lose it (js/missions/goon.js). Read are the
// descriptions of all people (js/data.js), every text of the battles, the tablets, the tips and the help page; then each kind of battle is truly lost and its last page read.
//   node tools/tests/losing.mjs [table]     table: what ends each battle, taken from the battles themselves (docs/writing/LOSING-V94.md)
import { readdirSync, readFileSync } from 'node:fs';
const { CAMPAIGNS, summon } = await import('../../js/campaigns.js'), { Game } = await import('../../js/game.js'), { UNITS } = await import('../../js/data.js'), { nextTime } = await import('../../js/nexttime.js'), { mortal, signs, mine } = await import('../../js/missions/kit.js');
const root = new URL('../../', import.meta.url), read = (f) => readFileSync(new URL(f, root), 'utf8'), table = process.argv[2] === 'table'; let bad = 0, n = 0; const ok = (what, good, more = '') => { n++; if (!good) { bad++; console.log('FAULT', what, more); } };

// ---- the words. What a leader's wound must not be said to do; and nobody "loses" by a number of men, that is only a setback.
const WRONG = [/\b(he|she|the \w+|\w+ \w+) (is|must) [^.!?]{0,30}(carried|leave|flee|wounded)[^.!?]{0,40}\b(all|the battle|the war|everything|the siege|the night|the day|the army) (is|breaks|goes home|has)\b/i, /\bif s?he (leaves|falls)\b[^.!?]*\b(lost|over|breaks)\b/i, /\bmust live to win\b/i, /\bor (the battle|all|the day|the war|the fort) is (lost|over)\b/i, /\b(you|we) lose\b/i];
const files = [...readdirSync(new URL('js/', root)).filter((f) => f.endsWith('.js')).map((f) => 'js/' + f), ...readdirSync(new URL('js/missions/', root)).map((f) => 'js/missions/' + f)], RAID = ["', or the battle is lost.'"]; // said only where it is true: mortal() in kit.js
for (const f of files) for (const [i, line] of read(f).split('\n').entries()) { const code = line.replace(/(^|\s)\/\/ .*$/, '').replace(/\/\*.*?\*\//g, ''); for (const m of code.matchAll(/'((?:[^'\\\n]|\\.)*)'|`((?:[^`\\\n]|\\.)*)`/g)) { const t = m[1] ?? m[2]; if (!/ /.test(t) || RAID.includes(m[0]) || /<b>/.test(t)) continue; for (const w of WRONG) ok(`${f}:${i + 1}`, !w.test(t.replace(/\$\{[^}]*\}/g, 'X')), t.slice(0, 200)); } }
for (const w of WRONG) ok('index.html', !w.test(read('index.html').replace(/<script[^]*?<\/script>/g, '').replace(/<[^>]*>/g, ' ')), String(w));
ok('the help page tells the rule', /badly wounded is carried home/.test(read('index.html')));

// ---- the rule, battle by battle
const rows = [], kinds = { hall: 0, camp: 0 };
for (const c of CAMPAIGNS) for (const ch of c.chapters) {
  await summon(ch.id); const g = new Game({ seed: 1, mission: ch.id, difficulty: 'standard' }), K = g.mission.village || {}, V = g.task.village; g.tick(1 / 30); if (V) g.mission.act(g, 'village'); for (let k = 0; k < 90; k++) g.tick(1 / 30);
  const L = (g.task.leaders || []).filter((l) => !l.soft && !l.away), tent = K.hall === 'camp', own = (K.final || []).join(', ');
  rows.push([ch.title, ch.id, V ? 'village' : 'raid', L.map((l) => l.name).join(' and ') || '-', own ? { caught: 'the palanquin of Shivaji Maharaj is taken on the night of the escape', brothers: 'both brothers are badly wounded in the night of the climb' }[own] || own : '-', !V ? 'the leader is badly wounded, or nobody is left' : L.length ? `${tent ? 'camp or Royal Hall' : 'Royal Hall'} fallen and ${L.length > 1 ? 'one of the two' : 'the leader'} badly wounded, or nobody left` : 'Royal Hall fallen and nobody left']);
  for (const l of L) { const u = UNITS[l.type]; ok(`${ch.id}: ${l.name}`, !V || !WRONG.some((w) => w.test(u.desc + ' ' + u.brief)), u.desc); }
  ok(`${ch.id}: mortal`, mortal(g) === (!V || /brothers/.test(own))); if (!V || !L.length || !tent && kinds.hall > 7) continue;
  // the warning while hall or camp stands, and the last page when both are gone before the war for the camps has begun
  g.events.length = 0; const u = g.byId.get(L[0].id); if (!u || u.dead) continue; kinds[tent ? 'camp' : 'hall']++; g.task['hero:' + L[0].type] = null; u.hp = u.maxHp * Math.max(0.12, (u.def.flees > 0 ? +u.def.flees : 0) + 0.05); signs(g, L[0].type, L[0].name, u);
  const said = g.events.filter((e) => e.type === 'say').map((e) => e.text).join(' '); ok(`${ch.id}: the warning`, /badly wounded/.test(said) && !/lost/.test(said), said);
  for (const b of g.active) if (b.kind === 'building' && b.owner === 0 && (b.type === 'town' || /^(camp|tent)/.test(b.type))) g.kill(b); g.kill(u); for (let k = 0; k < 120 && !g.over; k++) g.tick(1 / 30);
  const e = g.mission.ending(g), tip = nextTime(g); ok(`${ch.id}: lost with both`, g.over === 'defeat', g.over); ok(`${ch.id}: the last page`, /^The (Royal Hall|camp) has fallen, and .* badly wounded$/.test(e[0]) && (tent === /^The camp/.test(e[0])), e[0]); ok(`${ch.id}: next time`, /nothing is lost/.test(tip), tip);
}
if (table) { console.log('| Battle | Kind | Leaders who count | Its own final end | Lost when |\n|---|---|---|---|---|'); for (const r of rows) console.log(`| ${r[0]} (\`${r[1]}\`) | ${r[2]} | ${r[3]} | ${r[4]} | ${r[5]} |`); }
console.log(`${rows.length} battles, ${rows.filter((r) => r[2] === 'raid').length} of them raids; ${kinds.hall} with a hall and ${kinds.camp} with a tent lost on purpose; ${n} checks;`, bad ? bad + ' FAULTS' : 'all well'); process.exit(bad ? 1 : 0);
