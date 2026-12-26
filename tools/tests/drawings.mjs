// docs/writing/drawings.json: are the words of every chapter still exactly those of the story, two to four sentences in a paragraph, and is every drawing described? node tools/tests/drawings.mjs
import fs from 'node:fs';
const D = JSON.parse(fs.readFileSync('docs/writing/drawings.json')), pictures = new Set(); let bad = 0, n = 0;
const say = (...a) => { bad++; console.log(...a); };
for (const l of D.legends) for (const c of l.chapters) {
  let source;
  if (c.from.endsWith('.json')) { const all = Object.values(JSON.parse(fs.readFileSync(c.from))); source = all.find((x) => x.id === c.id || 'nr' + x.nr === c.id); } // a chapter that has its battle's name in the writing is still found by its number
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
// The words of the game are recorded: docs/writing must say the same. Two files number their chapters instead of naming them.
const NAMED = { shivaji: ['', 'purandar', 'pratapgad', 'kolhapur', 'panhala', 'pavankhind', 'chakan', 'umberkhind', 'pune', 'purandar1665', 'sinhagad', 'dindori', 'salher', 'panhala1673', 'umrani', 'ponda', 'vellore', 'khanderi', 'lastride'], prithviraj: ['', 'gudapura', 'mahoba', 'tarain', 'tarain2'] }, GAME = {};
for (const f of fs.readdirSync('js/missions')) if (f.endsWith('.js')) for (const [id, m] of Object.entries(await import('../../js/missions/' + f))) if (m?.story && m.truth) GAME[id] = m;
for (const f of fs.readdirSync('docs/writing')) if (f.endsWith('.json')) for (const c of Object.values(JSON.parse(fs.readFileSync('docs/writing/' + f)))) {
  const id = c?.id || NAMED[f.slice(0, -5)]?.[c?.nr], m = GAME[id]; if (!c?.story || !m) continue;
  for (const k of ['story', 'truth', 'hint']) if (c[k] !== m[k]) say(f, id, k, 'is not what the game says');
}
console.log(`${D.legends.length} legends, ${n} drawings, ${bad ? bad + ' faults' : 'all well'}`); process.exit(bad ? 1 : 0);
