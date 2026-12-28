// Writes js/needs.js: whose pictures the battles of a campaign may need, read out of the files of its battles and lands. Run it when a battle gets new people:  node tools/needs.mjs
// node tools/needs.mjs check   only looks whether the list is up to date (and fails if not).
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), M = path.join(ROOT, 'js/missions/'), OUT = path.join(ROOT, 'js/needs.js');
const VILLAGE = ['swordsman', 'scout', 'hunter', 'trader', 'mastersmith', 'supplycart']; // may come into every battle with a village, and stand in no file of a battle
await import('../js/boats.js'); const { UNITS } = await import('../js/data.js'), { CAMPAIGNS } = await import('../js/campaigns.js');
const lines = CAMPAIGNS.filter((c) => fs.existsSync(M + c.id + '.js')).map((c) => {
  const seen = new Set(), words = new Set(VILLAGE);
  const read = (f) => {
    if (seen.has(f) || !fs.existsSync(f)) return; seen.add(f); const text = fs.readFileSync(f, 'utf8').replace(/(^|\s)\/\/.*$/gm, '');
    for (const w of text.match(/\b[a-z][a-z0-9]+\b/gi) || []) words.add(w); // too many rather than too few: "scout" in a sentence counts as well
    for (const m of text.matchAll(/(?:from\s*|import\(?\s*)['"](\.[^'"]+)['"]/g)) { const p = path.resolve(path.dirname(f), m[1]); if (/[\\/](missions|lands)[\\/]/.test(p)) read(p); }
    for (const m of text.matchAll(/\bland:\s*['"](\w+)['"]/g)) read(path.join(ROOT, 'js/lands', m[1] + '.js'));
  };
  read(M + c.id + '.js');
  return `  ${c.id}: '${Object.keys(UNITS).filter((k) => words.has(k) && !UNITS[k].fleet).join(' ')}',`;
});
const text = `// Who may come into the battles of a campaign: js/sprites.js bring() fetches their pictures. Written by tools/needs.mjs, never by hand.\nconst LIST = {\n${lines.join('\n')}\n};\nexport const NEEDS = Object.fromEntries(Object.entries(LIST).map(([k, v]) => [k, v.split(' ')]));\n`;
if (process.argv[2] === 'check') { const same = fs.existsSync(OUT) && fs.readFileSync(OUT, 'utf8') === text; console.log(same ? 'js/needs.js is up to date' : 'js/needs.js is OUT OF DATE: node tools/needs.mjs'); process.exit(same ? 0 : 1); }
fs.writeFileSync(OUT, text); console.log('written', lines.length, 'campaigns');
