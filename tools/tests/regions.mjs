// node tools/tests/regions.mjs [region ...]: the real regions of the open match (js/regions.js). On every size of field (128: as saved games of 25 December have it) and in every age: is there a way from hall to hall,
// have both sides the same fruit, stone, iron, wood and animals near them, does each start with the same houses, is nobody shut in, does a saved game come back the same?
import { Game } from '../../js/game.js'; import { freeze, thaw } from '../../js/save.js'; import { NAMES, REGIONS, regionOf, taleOf } from '../../js/regions.js';
let bad = 0, runs = 0, slow = 0; const said = [], ok = (yes, what) => { if (!yes) { bad++; console.log('BAD ', what); } };
const names = process.argv.slice(2).length ? process.argv.slice(2) : NAMES, drawn = {};
for (let s = 1; s <= 8000; s++) drawn[regionOf(s)] = (drawn[regionOf(s)] || 0) + 1;
ok(NAMES.every((k) => drawn[k] > 800 && drawn[k] < 1200), 'chance favours a region: ' + JSON.stringify(drawn));
for (const place of names) for (const size of (process.env.SIZES || "128,161,188,219").split(",").map(Number)) for (const age of [1, 2, 3, 4]) {
  const seed = 11 * age + size, t = performance.now(), g = new Game({ seed, size, age, place }), m = g.map, s = m.starts, at = `${place} ${size} age ${age} seed ${seed}:`; slow = Math.max(slow, performance.now() - t); runs++;
  ok(m.land.names.length === 2 && taleOf(place, age)[1].replace(/<[^>]*>/g, '').length < 115, at + ' tale too long for the sheet');
  m.findPath(s[0].x + 4, s[0].y + 4, { x: s[1].x + 4, y: s[1].y + 4 }); ok(m.reached, at + ' no way to the other hall'); ok(m.fords.length >= 2 || !m.land.rivers.length, at + ' fewer than two fords');
  const near = (o, f, r) => g.ents.filter((e) => f(e) && Math.hypot(e.x - s[o].x, e.y - s[o].y) < r);
  for (const [type, r, least, off] of [['berry', 14.5, 10, 1], ['stone', 17.5, 4, 1], ['iron', 17.5, 4, 1], ['tree', 14, 15, 0.15], ['tree', 20, 40, 0.15]]) {
    const [a, b] = [0, 1].map((o) => near(o, (e) => e.type === type, r).length); ok(Math.min(a, b) >= least, `${at} only ${a} and ${b} of ${type} within ${r}`); const plan = [0, 1].map((o) => m.nodes.filter((q) => q.type === type && Math.hypot(q.i + 0.5 - s[o].x, q.j + 0.5 - s[o].y) < r).length); // how the land was laid out, before js/levels.js (unveil) takes the trees away that hide gold and stone
    ok(Math.abs(a - b) <= (off < 1 ? off * Math.min(a, b) : off), `${at} ${type} within ${r}: ${a} against ${b} (laid out: ${plan.join(' against ')})`);
  }
  ok(g.ents.filter((e) => e.type === 'tree').length > 5.5 * size && g.ents.filter((e) => e.type === 'iron').length > 11, at + ' the wider land is empty');
  const food = [0, 0], far = [0, 1].map((o) => (e) => Math.hypot(e.x - s[o].x, e.y - s[o].y)); for (const e of g.ents) if (e.kind === 'beast') { food[far[0](e) < far[1](e) ? 0 : 1] += e.amount; ok(m.passableAt(e.x, e.y), `${at} an animal stands in the way`); }
  ok(Math.abs(food[0] - food[1]) <= 0.12 * Math.max(...food), `${at} meat ${food}`);
  const homes = [0, 1].map((o) => g.ents.filter((e) => e.kind === 'building' && e.owner === o).map((e) => e.type).sort().join()); ok(homes[0] === homes[1] && homes[0].split(',').length >= 3, `${at} houses ${homes.join(' / ')}`);
  for (const o of [0, 1]) for (const u of g.ents.filter((e) => e.kind === 'unit' && e.owner === o)) { m.findPath(u.x, u.y, { x: s[1 - o].x + 4, y: s[1 - o].y + 4 }, o); ok(m.reached, `${at} a ${u.type} is shut in`); }
  if (age % 2) { const back = thaw(freeze(g, null)).game; ok(back.map.land.key === place && back.map.block.every((v, k) => v === m.block[k]) && back.ents.length === g.ents.length, at + ' not the same after saving'); }
}
console.log(`${runs} fields, the slowest laid out in ${slow.toFixed(0)} ms`, bad ? `${bad} FAULTS` : 'all well'); process.exit(bad ? 1 : 0);
