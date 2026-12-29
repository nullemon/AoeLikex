// An army sent with "Attack" into a walled town goes up to the gate or the wall together and through it, and not in a long file round about (js/orders.js, barrier). And soldiers of the town come when villagers are struck in the woods round it.
const { Game } = await import('../../js/game.js'); let bad = 0; const ok = (w, c, m = '') => { if (!c) bad++; console.log(c ? 'ok  ' : 'BAD ', w, m); };
const run = (g, s, f) => { for (let k = 0; k < s * 30; k++) { g.tick(1 / 30); g.events.length = 0; if (f) f(); } };
import { storm } from '../../js/orders.js';
for (const [shut, house] of [[true, false], [true, true], [false, false]]) {
  const g = new Game({ seed: 3 }), n = 26; g.ai = []; let X = 0, Y = 0, d = 1e9; const h = g.ents.find((e) => e.type === 'town' && e.owner === 0);
  for (let y = 30; y < g.map.size - 60; y += 2) for (let x = 30; x < g.map.size - 60; x += 2) { if (!g.map.inside(x, y) || !g.map.inside(x + n, y + n)) continue; let wet = 0; for (let j = 0; j < n; j += 2) for (let i = 0; i < n; i += 2) if (g.map.terrain[g.map.idx(x + i, y + j)] > 1) wet++; const q = Math.hypot(x - h.x, y - h.y) + wet * 1000; if (q < d && Math.hypot(x + 13 - h.x, y + 13 - h.y) > 30) { d = q; X = x; Y = y; } }
  for (const e of g.ents) if (e.kind === 'node' && e.x > X - 2 && e.x < X + n + 2 && e.y > Y - 2 && e.y < Y + n + 2) { e.dead = true; g.occupy ? g.occupy(e, false) : 0; }
  for (let j = Y; j < Y + n; j++) for (let i = X; i < X + n; i++) { const o = g.byId.get(g.map.occ[g.map.idx(i, j)]); if (o && o.kind === 'node') g.map.setOcc(i, j, 0, 0, false); }
  // a wall of 24 with a gate in the middle; round about it is open on the far side only
  for (let i = 0; i < 24; i++) { if (i < 11 || i > 13) g.addBuilding('wall', 1, X + 1 + i, Y + 14, true); } g.addBuilding('gate_x', 1, X + 12, Y + 14, true);
  for (let j = 1; j < 11; j++) { g.addBuilding('wall', 1, X + 1, Y + 14 - j, true); g.addBuilding('wall', 1, X + 24, Y + 14 - j, true); }
  const goal = { x: X + 13, y: shut ? Y + 10 : Y + 22 }, men = []; for (let k = 0; k < 10; k++) men.push(g.addUnit(k < 4 ? 'elephant' : 'swordsman', 0, X + 8 + k, Y + 24)); for (const u of g.ents) if (u.kind === 'unit' && u.owner === 1) u.dead = true;
  const mark = house && g.addBuilding('house', 1, X + 12, Y + 7, true); // the same, sent with a right click against a house inside
  if (mark) { const left = storm(g, men, mark.x, mark.y, { t: 'attack', id: mark.id }); if (left.length) g.cmdAttack(left, mark); } else g.cmdMarch(men, goal.x, goal.y, { amove: true }); const first = men.filter((u) => u.order && (u.order.storm || (u.order.then && u.order.then.storm))).length;
  if (!shut) { ok('open ground: an ordinary march', first === 0, first); continue; }
  ok('all are told to storm', first === men.length, `${first} of ${men.length}`); let out = 0; run(g, 100, () => { for (const u of men) if (u.x < X - 1 || u.x > X + n + 1) out = Math.max(out, 1); }); const there = men.filter((u) => !u.dead && u.y < Y + 14).length; ok('they are through', there >= 7, `${there} of ${men.length} inside`); ok('nobody went round about', !out);
}
{ const g = new Game({ seed: 5 }), h = g.ents.find((e) => e.type === 'town' && e.owner === 0); g.ai = []; let at = null; for (let a = 0; a < 64 && !at; a++) { const p = [h.x + Math.cos(a / 10) * 38, h.y + Math.sin(a / 10) * 38]; if (g.map.inside(Math.floor(p[0]), Math.floor(p[1])) && g.map.passableAt(p[0], p[1])) { g.map.findPath(h.x, h.y + 5, { x: p[0], y: p[1] }, 0); if (g.map.reached) at = p; } }
  const v = g.addUnit('villager', 0, ...at), men = []; for (let k = 0; k < 6; k++) men.push(g.addUnit('swordsman', 0, h.x - 3 + k, h.y + 6)); run(g, 2); const foe = g.addUnit('swordsman', 1, at[0] + 1, at[1]); g.cmdAttack([foe], v); run(g, 6); const come = men.filter((u) => u.order && u.order.t === 'attack').length; ok('idle soldiers come to the villagers in the woods', come >= 5, `${come} of 6`); run(g, 90); ok('and go back to where they stood', men.every((u) => u.dead || Math.hypot(u.x - h.x, u.y - h.y) < 16), men.map((u) => Math.round(Math.hypot(u.x - h.x, u.y - h.y))).join()); }
console.log(bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0);
