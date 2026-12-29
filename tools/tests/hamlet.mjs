// node tools/tests/hamlet.mjs: three soldiers who come to a village of the wide country are told once that it is nobody's, and where the enemy lies; not when they already know his town.
import { Game } from '../../js/game.js'; import { Tidings } from '../../js/tidings.js'; import { flora } from '../../js/flora.js'; import { NAMES } from '../../js/regions.js';
let bad = 0; const ok = (w, y, m = '') => { console.log((y ? 'ok   ' : 'BAD  ') + w + ' ' + m); if (!y) bad++; };
for (const knows of [false, true]) for (const place of NAMES.slice(0, 3)) {
  const said = [], g = new Game({ seed: 5, size: 188, place, difficulty: 'easy' }), T = new Tidings({ ui: { news: [], keep() {}, toast: (t) => said.push(t) } }), hut = flora(g.map).marks.find((m) => m.name === 'hut'); if (!hut) { console.log('     no village in', place); continue; }
  T.begin(g); g.time = 100; T.hear(g, []); const before = said.some((t) => /no kingdom/.test(t)); if (knows) g.ents.find((e) => e.kind === 'building' && e.owner === 1).seen = 1;
  for (let k = 0; k < 3; k++) g.addUnit('spearman', 0, hut.x + 3, hut.y + k); for (const t of [102, 104, 300]) { g.time = t; T.hear(g, []); }
  const l = said.filter((t) => /no kingdom/.test(t)); ok(`${place}${knows ? ', the enemy is known' : ''}`, !before && l.length === (knows ? 0 : 1) && (knows || /lies .* of the /.test(l[0])), l[0] || '');
}
process.exitCode = bad ? 1 : 0;
