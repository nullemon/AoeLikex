// node tools/tests/afield.mjs: a later army of the war for the camps does not pitch its camp inside the fort that was just won, nor beside its old hall (The Cousin, Gudapura); at Bayana the short road from Hindaun is never the first (docs/writing/PLAY-V94.md).
import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js'; import { goOn } from '../../js/missions/goon.js'; import { walled } from '../../js/missions/foecamp.js';
let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + `  (${more})`); if (!yes) bad++; };
await summon('gudapura');
for (const seed of [1, 2, 3]) {
  const g = new Game({ seed, difficulty: 'standard', mission: 'gudapura' }), run = (s) => { for (let i = 0; i < s * 30 && !g.over; i++) { g.tick(1 / 30); g.events.length = 0; } };
  run(1); const own = g.ents.find((e) => e.owner === 1 && e.type === 'town'); if (seed === 1) ok('the fort of Gudapura is known as a fort, the village is not', walled(g, own) && !walled(g, g.ents.find((e) => e.owner === 0 && e.type === 'town')));
  g.mission.act(g, 'village'); g.over = 'victory'; g.task.end = 'x'; goOn(g, g.task.village, 'Won', true, g.mission.village); const S = g.task.village.free; S.next = 1e9;
  for (const C of S.camps) { const b = g.byId.get(C.hall); if (b) g.kill(b); } for (const e of g.ents.filter((e) => e.owner === 1 && e.kind === 'building' && !e.def.line && !e.def.door && e !== own && Math.abs(e.x - own.x) < 14 && Math.abs(e.y - own.y) < 14)) g.kill(e); /* the fort is won and burnt out: there is room in it */ run(3); g.ruins.length = 0; const n = S.camps.length; g.time = S.second; run(3); const more = S.camps.slice(n);
  ok(`seed ${seed}: the second army has camps, and none of them inside the fort or beside its hall`, more.length > 0 && more.every((C) => !walled(g, g.byId.get(C.hall))), more.map((C) => g.byId.get(C.hall)).map((b) => `${b.x},${b.y}`).join(' ') + `, the fort's hall ${own.x},${own.y}`);
}
await summon('bayana'); const first = []; for (let seed = 1; seed <= 24; seed++) first.push(new Game({ seed, difficulty: 'standard', mission: 'bayana' }).task.roads); ok('Bayana: the road from Hindaun is never the first, and still comes later', first.every((r) => r[0] !== 2 && r.slice(1).includes(2)), first.map((r) => r[0]).join(''));
console.log(bad ? bad + ' BAD' : 'all well'); process.exitCode = bad ? 1 : 0;
