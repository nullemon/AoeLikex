// A tower that burns badly is left by its archers and by whoever is inside, is silent until it is mended to half, and takes in whoever is sent in by the player's own order.
//   node tools/tests/burning_tower.mjs
import { Game } from '../../js/game.js';
import { freeze, thaw } from '../../js/save.js';

let bad = 0; const ok = (what, v, more = '') => { if (!v) bad++; console.log(`${v ? '  ok  ' : '  BAD '} ${what}${v || more === '' ? '' : ': ' + more}`); };
const begin = () => {
  const g = new Game({ seed: 5, size: 161, place: 'ganges', age: 2 }), h = g.map.starts[0]; let at = null;
  for (let r = 7; r < 16 && !at; r++) for (let a = 0; a < 32 && !at; a++) { const x = Math.round(h.x + Math.cos(a / 5) * r), y = Math.round(h.y + Math.sin(a / 5) * r); if (g.map.areaFree(x - 3, y - 3, 8)) at = [x, y]; }
  const b = g.addBuilding('tower', 0, at[0], at[1], true), men = [0, 1, 2, 3].map((k) => g.addUnit(k < 2 ? 'archer' : 'villager', 0, b.x + 2 + k * 0.4, b.y + 1.6)); return { g, b, men };
};
let words = 0, shots = 0; const run = (g, s, b) => { shots = 0; const from = g.shoot; g.shoot = (e, ...q) => { if (e.id === b.id) shots++; return from.call(g, e, ...q); }; for (let k = 0; k < s * 30; k++) { g.tick(1 / 30); for (const e of g.events) if (e.type === 'say' && /burning tower/.test(e.text)) words++; g.events.length = 0; } delete g.shoot; };
const foe = (g, b) => { const u = g.addUnit('spearman', 1, b.x - 3.5, b.y - 1); u.hp = u.maxHp = 1e6; u.fake = 1; return u; }, still = (g, u, b) => { u.order = null; u.path = null; u.x = b.x - 3.5; u.y = b.y - 1; };

let { g, b, men } = begin(); g.cmdEnter(men, b); run(g, 12, b); ok('four go into the whole tower', (b.guests || []).length === 4, (b.guests || []).length);
const u = foe(g, b); run(g, 6, b); ok('it shoots', shots > 0); still(g, u, b);
b.hp = b.maxHp * 0.36; run(g, 1, b); ok('a little fire: they stay', b.guests.length === 4 && b.quit === undefined);
b.hp = b.maxHp * 0.3; run(g, 1, b); ok('it burns badly: all four are outside and alive', b.guests.length === 0 && men.every((m) => !m.dead && g.byId.get(m.id) === m)); ok('one word about it', words === 1, words);
b.hp = b.maxHp * 0.3; run(g, 6, b); ok('it is silent', shots === 0, shots);
const free = g.addUnit('villager', 0, b.x + 3, b.y + 2); g.ring(0); run(g, 0.2, b); ok('the bell sends nobody into it', !g.active.some((e) => e.order && e.order.t === 'enter' && e.order.id === b.id)); g.allClear(0); run(g, 1, b);
b.hp = b.maxHp * 0.3; g.cmdEnter(men.slice(0, 2), b); run(g, 12, b); ok('the player\'s own order leads in again', b.guests.length === 2, b.guests.length); b.hp = b.maxHp * 0.3; still(g, u, b); run(g, 8, b); ok('and they stay and shoot', b.guests.length === 2 && shots > 0, `${b.guests.length} inside, ${shots} shots`);
const g2 = thaw(freeze(g, null)).game, b2 = g2.ents.find((e) => e.id === b.id); b2.hp = b2.maxHp * 0.3; run(g2, 2, b2); ok('the same after loading', b2.quit !== undefined && b2.guests.length === 2);
g.cmdOut(b); b.hp = b.maxHp * 0.45; run(g, 1, b); ok('half mended is not enough', b.quit !== undefined); b.hp = b.maxHp * 0.55; still(g, u, b); run(g, 6, b); ok('mended: its archers are up again and shoot', b.quit === undefined && shots > 0, shots);
console.log(bad ? `${bad} faults` : 'all well'); process.exit(bad ? 1 : 0);
