// node tools/tests/mendhall.mjs: the own hall is half burnt and it is quiet again. The game says once that villagers can mend it, not while it is struck, not while somebody mends it (docs/writing/PLAY-V94.md: at Gudapura it stood at 121 of 2480 for minutes).
import { Game } from '../../js/game.js'; import { Tidings } from '../../js/tidings.js';
let bad = 0; const ok = (w, y, m = '') => { console.log((y ? 'ok   ' : 'BAD  ') + w + ' ' + m); if (!y) bad++; };
const said = [], g = new Game({ seed: 5, size: 120, place: 'kaveri', difficulty: 'easy' }), T = new Tidings({ ui: { news: [], keep() {}, toast: (t) => said.push(t) } }), h = g.ents.find((e) => e.type === 'town' && e.owner === 0), v = g.ents.find((e) => e.type === 'villager' && e.owner === 0);
const n = () => said.filter((t) => /can mend it/.test(t)).length, at = (t) => { g.time = t; T.hear(g, []); }; T.begin(g);
at(100); ok('whole: nothing', n() === 0); h.hp = h.maxHp * 0.3; h.lastHit = 100; at(103); ok('while it is struck: nothing', n() === 0);
v.order = { t: 'build', id: h.id }; at(120); ok('while somebody mends it: nothing', n() === 0); v.order = null; at(125); ok('quiet: it is said', n() === 1, said.find((t) => /mend/.test(t))); at(130); at(300); ok('once', n() === 1); at(430); ok('again after five minutes', n() === 2);
process.exitCode = bad ? 1 : 0;
