// node tools/tests/holes_saved.mjs: the holes that shot has torn in walls and gates are kept in a saved game (js/save.js, scars), a game without them opens as before, and nonsense in their place breaks nothing.
import { Game } from '../../js/game.js';
import { freeze, thaw } from '../../js/save.js';
let bad = 0; const ok = (what, yes) => { console.log((yes ? 'ok    ' : 'WRONG ') + what); if (!yes) bad++; };
const g = new Game({ seed: 7, difficulty: 1 }); for (let k = 0; k < 60; k++) g.tick(1 / 30);
const c = g.map.size / 2 | 0, A = g.addBuilding('wall', 1, c, c, true), B = g.addBuilding('gate_x', 1, c + 4, c, true), C = g.addBuilding('wall', 1, c, c + 5, true);
const run = (q) => { for (let k = 0; k < 300; k++) q.tick(1 / 30); return q.ents.map((e) => [e.id, e.type, +e.x?.toFixed(3), +e.y?.toFixed(3), +(e.hp ?? 0).toFixed(2)].join()).join('|'); };
const plain = freeze(g, null); ok('no holes: no word of them', !plain.includes('"scars"'));
g.scars = new Map([[A.id, { at: { L0: 1, R1: 0 }, order: ['L0', 'R1'], low: A.hp, n: 2, seen: 'x', hide: { L0: 1 } }], [B.id, { at: { 2: 0 }, order: ['2'], low: B.hp, n: 1 }], [C.id, { at: { L1: 0 }, order: ['L1'], low: 5, n: 1 }], [999999, { at: { L1: 0 }, order: ['L1'], low: 5, n: 1 }]]); C.dead = true;
const text = freeze(g, null), t = thaw(text).game; C.dead = false;
ok('holes of a wall and a gate come back', JSON.stringify([...t.scars].map(([id, r]) => [id, r.at, r.order])) === JSON.stringify([[A.id, { L0: 1, R1: 0 }, ['L0', 'R1']], [B.id, { 2: 0 }, ['2']]]));
ok('written again it is the same', JSON.stringify(JSON.parse(freeze(t, null)).scars) === JSON.stringify(JSON.parse(text).scars));
const old = thaw(plain).game; ok('an older game opens, with no holes', !old.scars);
const s = JSON.parse(text), none = { ...s }; delete none.scars; const [p, q] = [thaw(text).game, thaw(JSON.stringify(none)).game]; ok('ten seconds later both games are the same', run(p) === run(q));
for (const junk of [5, 'x', {}, [], [null, 3, [1], [A.id, null, null], [A.id, { L0: 7 }, ['L0'], 1, 1], [A.id, { L0: 1 }, ['R0'], 1, 1], [A.id, {}, [], 1, 1]]]) { let fine = true; try { const z = thaw(JSON.stringify({ ...s, scars: junk })).game; fine = !z.scars || !z.scars.size; } catch (e) { fine = false; console.log(e.message); } ok('nonsense: ' + JSON.stringify(junk).slice(0, 50), fine); }
console.log(bad ? bad + ' wrong' : 'all well'); process.exit(bad ? 1 : 0);
