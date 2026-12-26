// Do docs/writing/<legend>.json and js/missions say the same words? node tools/tests/texts.mjs [-v]
// story, hint and truth must be equal word for word (a fault). won, lost, goals and messages live inside the code of a battle:
// each one is looked for as written in the file of that battle; those not found are counted, and listed with -v.
import fs from 'node:fs';
const V = process.argv.includes('-v');
const NAMED = { shivaji: ['', 'purandar', 'pratapgad', 'kolhapur', 'panhala', 'pavankhind', 'chakan', 'umberkhind', 'pune', 'purandar1665', 'sinhagad', 'dindori', 'salher', 'panhala1673', 'umrani'], prithviraj: ['', 'gudapura', 'mahoba', 'tarain', 'tarain2'] };
const GAME = {}, CODE = {};
for (const f of fs.readdirSync('js/missions')) if (f.endsWith('.js')) { const src = fs.readFileSync('js/missions/' + f, 'utf8'); for (const [id, m] of Object.entries(await import('../../js/missions/' + f))) if (m?.story && m.truth) { GAME[id] = m; CODE[id] = src; } }
const all = Object.values(CODE).join('\n') + fs.readFileSync('js/data.js', 'utf8');
const plain = (s) => s.replace(/\\'/g, '’').replace(/'/g, '’');
let bad = 0, n = 0, loose = 0, notbuilt = [];
for (const f of fs.readdirSync('docs/writing')) if (f.endsWith('.json')) {
  const list = Object.values(JSON.parse(fs.readFileSync('docs/writing/' + f))); if (!list[0]?.story) continue;
  for (const c of list) {
    const id = c.id || NAMED[f.slice(0, -5)]?.[c.nr], m = GAME[id]; if (!m) { notbuilt.push(id || f + ' ' + c.title); continue; }
    for (const k of ['story', 'hint', 'truth']) { n++; if (c[k] !== m[k]) { bad++; console.log('FAULT', f, id, k, 'differs'); } }
    const code = plain(CODE[id]), every = plain(all);
    const seek = (k, s) => { n++; if (typeof s !== 'string') return; const t = plain(s); if (code.includes(t) || every.includes(t)) return; if (t.split(/(?<=[.!?])\s+/).every((p) => every.includes(p))) return; loose++; if (V) console.log('not in the code:', id, k, '|', s); };
    for (const k of ['won', 'lost']) seek(k, c[k]);
    (c.goals || []).forEach((s, i) => seek('goals ' + (i + 1), s)); (c.messages || []).forEach((s, i) => seek('messages ' + (i + 1), s));
  }
}
console.log(`${n} texts compared, ${bad} faults, ${loose} lines of the writing not found as written in the code${V ? '' : ' (-v lists them)'}; not built yet: ${notbuilt.join(', ')}`);
process.exit(bad ? 1 : 0);
