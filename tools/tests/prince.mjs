// node tools/tests/prince.mjs: when the rival falls early and a prince founds a new town, nobody is told before that the match would be won, nor that the kingdom has fallen; the goal then says where the new town lies.
import { Game } from '../../js/game.js'; import { Tidings } from '../../js/tidings.js';
let bad = 0; const ok = (w, y, m = '') => { console.log((y ? 'ok   ' : 'BAD  ') + w + ' ' + m); if (!y) bad++; };
for (const late of [false, true]) {
  const said = [], g = new Game({ seed: 5, size: 188, place: 'kaveri', difficulty: 'easy' }), T = new Tidings({ ui: { news: [], keep() {}, toast: (t) => said.push(t) } }); T.begin(g); g.time = late ? 3000 : 1500;
  const his = () => g.active.filter((e) => e.owner === 1 && e.kind === 'building' && !e.dead), kill = (l) => { for (const e of l) g.kill(e); }, hear = () => { const l = g.events.splice(0); for (const e of l) if (e.type === 'say') said.push(e.text); T.hear(g, l); g.time += 3; T.hear(g, []); };
  hear(); kill(his().filter((e) => e.type === 'town')); hear(); const first = said.find((t) => /is destroyed\. Strike now/.test(t)) || '';
  ok(late ? 'after minute 48 the victory is promised' : 'before minute 48 it is not', late ? /the match is won/.test(first) : /this town is beaten/.test(first), first);
  g.fall(1); hear(); g.checkVictory(); hear(); // it asks for peace (js/ai.js)
  if (late) ok('the match is won', g.over === 'victory'); else { ok('a new town, and nobody says that the kingdom has fallen', !g.over && said.some((t) => /founded a new town/.test(t)) && !said.some((t) => / has fallen\.$/.test(t))); ok('the goal says where', T.goal(g).lines.some((t) => /lies .* of the /.test(t)), T.goal(g).lines.join(' / ')); }
}
process.exitCode = bad ? 1 : 0;
