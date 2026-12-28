// node tools/tests/goldword.mjs   Open matches on every land: whoever never digs is told where the gold is, twice at most; whoever digs is told nothing.
import { Game } from '../../js/game.js'; import { Tidings } from '../../js/tidings.js'; import { NAMES } from '../../js/regions.js'; import { LANDS_OF } from '../../js/single.js';
let bad = 0; const ok = (what, yes) => { console.log((yes ? 'ok   ' : 'BAD  ') + what); if (!yes) { bad++; process.exitCode = 1; } };
for (const land of NAMES) for (const digs of [false, true]) {
  const g = new Game({ seed: 5, size: 188, place: land, difficulty: 'easy', rules: { limit: 200, rich: false, names: LANDS_OF[land][1].slice(0, 2).map((k) => k.name), flags: [], ways: [null, 'even'] } }), said = [], t = new Tidings({ ui: { news: [], keep() {}, toast: (text) => said.push([Math.round(g.time), text]) } });
  const v = g.ents.filter((e) => e.owner === 0 && e.type === 'villager'), hall = g.ents.find((e) => e.owner === 0 && e.type === 'town'); g.players[0].res.stone = 0; if (NAMES.indexOf(land) % 2) g.players[0].res.iron = 0; for (let i = v.length; i < 10; i++) v.push(g.addUnit('villager', 0, v[0].x, v[0].y));
  for (const [i, u] of v.entries()) { const res = digs && i < 2 ? ['iron', 'stone'][i] : 'wood', n = g.findNode(hall.x, hall.y, res, 40, u); if (n) g.cmdGather([u], n); }
  for (let i = 0; i < 20 * 60 * 20; i++) { g.tick(1 / 20); t.hear(g, g.events); g.events.length = 0; if (digs) g.players[0].res.iron = Math.min(g.players[0].res.iron, 20); }
  const w = said.filter(([, s]) => /^Nobody gathers/.test(s)); ok(`${land}, ${digs ? 'digs' : 'only cuts wood'}: ${w.map(([a, s]) => a + ' s ' + s).join(' | ') || 'nothing said'}`, !t.fault && (digs ? !w.length : w.length > 0 && w.length < 3 && w[0][0] >= 360));
}
