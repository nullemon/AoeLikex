// After a defeat the last page says "Next time: ..." (js/nexttime.js). No end of any battle may be without a line. The ends are read from the scripts of the battles themselves; a button that a line names in “ ” must stand there too.
//   node tools/tests/nexttime.mjs
import { readdirSync, readFileSync } from 'node:fs';
import { CAMPAIGNS } from '../../js/campaigns.js';
import { nextTime, causes } from '../../js/nexttime.js';
const D = new URL('../../js/missions/', import.meta.url), src = Object.fromEntries(readdirSync(D).map((f) => [f, readFileSync(new URL(f, D), 'utf8')]));
let bad = 0, lines = 0, battles = 0; const fail = (s) => { bad++; console.log('FAULT', s); }, quoted = (s) => [...s.matchAll(/'(\w+)'/g)].map((x) => x[1]);
const look = (where, text, body) => {
  lines++; if (!text) return fail(`${where}: no line`);
  if (/undefined|\bNaN\b|\[object/.test(text) || !/^[A-Z“].*[.!]$/.test(text)) fail(`${where}: ${text}`);
  if (/\byou are\b|\bram\b|\bgods?\b/i.test(text)) fail(`${where}: a word that does not belong here: ${text}`);
  if (text.length > 210) fail(`${where}: ${text.length} letters`);
  for (const [, b] of text.matchAll(/“([^”]+)”/g)) if (body && !body.includes(b.replace(/[.!]$/, ''))) fail(`${where}: there is no button “${b}”`);
};
for (const c of CAMPAIGNS) for (const { id } of c.chapters) {
  battles++; const file = Object.keys(src).find((k) => src[k].includes(`export const ${id} = {`)), s = src[file], at = s.indexOf(`export const ${id} = {`), next = [...s.matchAll(/\nexport const \w+ = \{\n/g)].map((x) => x.index).find((i) => i > at + 10) || s.length, body = s.slice(at, next), ends = new Set();
  for (const m of body.matchAll(/done\(([^)]*?), 'defeat'\)/g)) quoted(m[1].replace(/^[^?]*\?/, '')).forEach((q) => ends.add(q)); // done(a ? 'x' : 'y', 'defeat')
  for (const m of body.matchAll(/T\.end = ([^;]*);[^;]{0,40}g\.over = 'defeat'/g)) quoted(m[1].replace(/^[^?]*\?/, '')).forEach((q) => ends.add(q));
  for (const m of body.matchAll(/(?<!\w)end\('(\w+)'\)/g)) ends.add(m[1]); // Vellore
  for (const m of body.matchAll(/T\.end === '(\w+)'\) g\.over = 'defeat'/g)) ends.add(m[1]); // Chittor
  if (!/'defeat'/.test(body)) fail(`${id}: no defeat found in the script`); const told = causes(id);
  for (const e of ends) if (!told.includes(e)) fail(`${id}: lost by "${e}", and no line for it`);
  for (const e of told) if (ends.size && !ends.has(e)) fail(`${id}: a line for "${e}", but the battle never ends so`);
  for (const e of [...told, undefined]) for (const task of [{ met: [], k: [] }, { met: [1, 1], k: [2, 2, 2], sign: 1, phase: 'day', ever: 1, road: 1 }]) look(`${id} ${e}`, nextTime({ over: 'defeat', time: 900, mission: { id }, task: { ...task, end: e } }), body);
}
for (const g of [{ wonderWon: true }, { time: 300 }, { time: 2000 }]) look(`open match ${JSON.stringify(g)}`, nextTime({ over: 'defeat', ...g }));
if (nextTime({ over: 'victory', time: 1 })) fail('a line after a victory');
console.log(`${battles} battles, ${lines} lines read`); console.log(bad ? `${bad} faults` : 'all well'); process.exit(bad ? 1 : 0);
