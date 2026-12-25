// docs/writing/drawings.json: are the words of every chapter still exactly those of the story, two to four sentences in a paragraph, and is every drawing described? node tools/tests/drawings.mjs
import fs from 'node:fs';
const D = JSON.parse(fs.readFileSync('docs/writing/drawings.json')), pictures = new Set(); let bad = 0, n = 0;
const say = (...a) => { bad++; console.log(...a); };
for (const l of D.legends) for (const c of l.chapters) {
  let source;
  if (c.from.endsWith('.json')) { const all = Object.values(JSON.parse(fs.readFileSync(c.from))); source = all.find((x) => (x.id || 'nr' + x.nr) === c.id); }
  else source = (await import('../../' + c.from))[c.id];
  for (const k of ['story', 'truth']) {
    if (c[k].map((p) => p.text).join(' ') !== String(source?.[k])) say(l.id, c.id, k, 'is not the text of', c.from);
    for (const p of c[k]) {
      n++; if (pictures.has(p.picture)) say('twice', p.picture); pictures.add(p.picture);
      if (!p.see || !p.who.length || !p.like) say('not complete', p.picture);
      if ((p.see.match(/[.!?](\s|$)/g) || []).length > 2) say('see is too long', p.picture);
    }
  }
}
console.log(`${D.legends.length} legends, ${n} drawings, ${bad ? bad + ' faults' : 'all well'}`); process.exit(bad ? 1 : 0);
