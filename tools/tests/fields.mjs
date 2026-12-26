// node tools/tests/fields.mjs: fields differ in outline and crop and never lie on rock; the computer never sets a gate alone in the grass.
import { Game } from '../../js/game.js'; import { flora } from '../../js/flora.js'; import { within } from '../../js/ground.js'; import { Rampart } from '../../js/rampart.js'; import { REGIONS } from '../../js/regions.js';
let bad = 0; const check = (ok, what) => { console.log((ok ? 'ok   ' : 'FAULT') + ' ' + what); if (!ok) bad++; };
const crops = new Set(), cuts = new Set(); let all = 0, rock = 0, twin = 0, stacks = 0, bare = 0;
for (const place of [null, ...Object.keys(REGIONS).slice(0, 6)]) for (const seed of [1, 2, 3]) {
  const { map } = new Game({ seed, size: 120, difficulty: 'standard', place }), { fields, marks } = flora(map), N = map.size;
  for (const f of fields) { all++; crops.add(f.crop); cuts.add(f.cut); if (fields[0] !== f && fields[0].crop === f.crop && fields[0].cut === f.cut && fields[0].at === f.at && fields[0].turn === f.turn && fields[0].w === f.w && fields[0].h === f.h) twin++;
    for (let j = f.y - 2; j < f.y + f.h + 2; j++) for (let i = f.x - 2; i < f.x + f.w + 2; i++) if (map.inside(i, j) && map.steep && map.steep[j * N + i]) { rock++; j = 1e9; break; }
    const s = marks.some((m) => m.name === 'haystack' && Math.abs(m.x - f.x - f.w - 0.45) < 0.1 && Math.abs(m.y - f.y - 0.5) < 0.1); if (s && f.crop !== 1) bare++; if (s) stacks++; }
}
check(all > 20 && crops.size === 3 && cuts.size === 4, `${all} fields: ${crops.size} crops, ${cuts.size} outlines`); check(!rock, 'none within two tiles of a steep slope'); check(twin < all * 0.15, `${twin} like the first field of their land`); check(stacks && !bare, `${stacks} stacks, all beside stubble`);
const L = { x: 10, y: 10, w: 5, h: 4, cut: 2, at: 0 }; check(within(L, 11, 11) < 0 && within(L, 13.5, 12) > 0.5 && within({ ...L, cut: 0 }, 11, 11) === 1, 'a corner left out');
{ // the gate goes up only together with its pieces of wall
  const g = new Game({ seed: 1, size: 128, difficulty: 'hard' }), w = new Rampart(g, 1, 2), town = g.ents.find((e) => e.type === 'town' && e.owner === 1), mine = () => g.ents.filter((e) => e.owner === 1 && !e.dead && e.kind === 'building'), p = g.players[1]; p.age = Math.max(2, p.age);
  const run = (n) => { for (let q = 0; q < n; q++) { g.time += 4; w.update(town, mine(), [], {}, true); } };
  for (const r in p.res) p.res[r] = 0; for (let q = 0; q < 200 && !w.ring; q++) run(1); check(w.ring, 'a rampart is planned');
  p.res.stone = 60; p.res.wood = 60; run(3); check(!mine().some((e) => e.def.door), 'no goods for the wall: no gate'); for (const r in p.res) p.res[r] = 5000; run(1);
  const gates = mine().filter((e) => e.def.door), near = (e) => mine().filter((o) => o.type === 'wall' && Math.abs(o.x - e.x) + Math.abs(o.y - e.y) < 9).length;
  check(gates.length && gates.every((e) => near(e) >= 4), `${gates.length} gates with ${gates.map(near)} pieces of wall beside them`);
}
console.log(bad ? bad + ' FAULTS' : 'all well'); process.exit(bad ? 1 : 0);
