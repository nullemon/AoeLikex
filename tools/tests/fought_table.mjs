// node tools/tests/fought_table.mjs <folder with one JSON file per game of fought.mjs> [battle ...]: for every won game, what the enemy still owed.
// never came: a group of 4 or more, with the word that announced it, that came in another game of this battle and not in this one. unmet: a group of 4 or more that came, and fewer than half of it struck or were struck.
// Both are only hints: endless help, or men who are sent only when the player is slow, are listed too. The rule of the battle (judge) must be read before anything is called too short.
import { readdirSync, readFileSync } from 'node:fs';
const [dir, ...only] = process.argv.slice(2), by = {};
for (const f of readdirSync(dir)) { if (!f.endsWith('.json')) continue; let d; try { d = JSON.parse(readFileSync(`${dir}/${f}`, 'utf8')); } catch { console.log('cannot be read:', f); continue; } if (!only.length || only.includes(d.id)) (by[d.id] ||= []).push(d); }
const key = (q) => (q.say || Object.keys(q.kinds).sort().join('+')).replace(/\d+/g, '#').slice(0, 110);
const parts = (q) => (q.say ? q.say.split(' / ') : []); // two messages can fall into the same moment: one of them is enough to know the group again
for (const id of Object.keys(by).sort()) {
  const runs = by[id], known = new Map(); for (const d of runs) for (const q of d.groups) if (q.n >= 4 && !q.first) { const k = key(q), o = known.get(k) || { n: 0, at: [], runs: new Set(), parts: parts(q) }; o.n = Math.max(o.n, q.n); o.at.push(q.at); o.runs.add(d.how + d.seed); known.set(k, o); }
  const wins = runs.filter((d) => d.over === 'victory'); console.log(`\n### ${id}: ${wins.length} won of ${runs.length}`);
  const lines = {}; for (const d of runs.sort((a, b) => a.how.localeCompare(b.how) || a.seed - b.seed)) {
    const o = (lines[d.how] ||= { won: 0, of: 0, secs: [], part: [], never: {}, unmet: {}, lords: {} }); o.of++; if (d.over !== 'victory') continue; o.won++; o.secs.push(d.secs); o.part.push(Math.round((100 * d.fought) / Math.max(1, d.all)));
    const here = new Set(d.groups.flatMap((q) => [key(q), ...parts(q)])); for (const [k, q] of known) if (!here.has(k) && !q.parts.some((p) => here.has(p))) (o.never[k] ||= []).push(d.seed);
    for (const q of d.groups) if (q.n >= 4 && q.fought < q.n / 2) (o.unmet[key(q)] ||= []).push(`${d.seed}: ${q.fought}/${q.n} came ${d.secs - q.at}s before the end, stand ${q.stands}`);
    for (const h of d.heroes) if (/stands|unmet/.test(h)) (o.lords[h] ||= []).push(d.seed);
  }
  for (const [how, o] of Object.entries(lines)) { console.log(`- ${how}: ${o.won}/${o.of}${o.won ? ` at ${o.secs.join(', ')} s, fought ${o.part.join(', ')} %` : ''}`); if (!o.won) continue;
    for (const [k, v] of Object.entries(o.never)) { const q = known.get(k); console.log(`    never came (seed ${v.join(', ')}): ${k} [${q.n} men, else at ${Math.min(...q.at)} to ${Math.max(...q.at)} s, in ${q.runs.size} games]`); }
    for (const [k, v] of Object.entries(o.unmet)) console.log(`    unmet: ${k} [${v.join('; ')}]`); for (const [k, v] of Object.entries(o.lords)) console.log(`    leader ${k} (seed ${v.join(', ')})`); }
}
