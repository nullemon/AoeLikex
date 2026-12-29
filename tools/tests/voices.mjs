// node tools/tests/voices.mjs: in a long match thousands fall. What is remembered of who cried out when (js/cries.js) must not grow with them, and a cry of the match before is not heard in the next. No browser, no sound.
import { Game } from '../../js/game.js'; import { Cries } from '../../js/cries.js';
let faults = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok    ' : 'FAULT ') + what + (yes ? '' : `  (${more})`)); if (!yes) faults++; };
const g = new Game({ seed: 3, size: 128 }), c = new Cries({ vol: { cries: 1, answer: 1 }, ctx: null, muted: true }), s = g.map.starts[0], heard = []; c.voice = async (name) => { heard.push(name); };
const row = (n, x) => Array.from({ length: n }, (_, k) => g.addUnit('spearman', 0, s.x + x + (k % 6) * 0.5, s.y + 8 + Math.floor(k / 6) * 0.5));
for (let k = 0; k < 120; k++) { const men = row(12, 3); for (let n = 0; n < 12; n++) { g.time += 1.2; c.blow(g, men[n].id); c.sounding = [1e15, 1e15, 1e15]; c.further(g, men[n], c.sideOf(men[n]), 20); /* others sound already, as in a great battle */ } for (const u of men) { u.dead = true; g.byId.delete(u.id); } g.ents = g.ents.filter((e) => !e.dead); }
ok('the dead are forgotten', c.men.size < 320 && c.said.size < 330, `${c.men.size} and ${c.said.size} remembered of 1440`);
const men = row(20, 4), side = c.sideOf(men[0]); for (const u of men) side.fighters.set(u.id, g.time); g.time += 60; c.further(g, men[0], side, 20); const n = heard.length; c.begin(); await new Promise((z) => setTimeout(z, 1100)); ok('no voice of the match before in the next one', heard.length === n, heard.length - n);
console.log(faults ? `${faults} FAULTS` : 'all well'); process.exit(faults ? 1 : 0);
