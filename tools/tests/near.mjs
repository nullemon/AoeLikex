// The shortest distance of stone throwers and cannon (B3): who stands close is safe from them; sent at him they go back first; no battle of a campaign knows it.   node tools/tests/near.mjs
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { UNITS } from '../../js/data.js'; import { wits } from '../../js/wits.js';
let bad = 0; const ok = (t, x) => { console.log(x ? 'ok  ' : 'BAD ', t); if (!x) bad++; };
const field = () => { const g = new Game({ seed: 3, size: 100, difficulty: 'standard', age: 3 }); g.ents = g.ents.filter((e) => e.kind !== 'node' && e.kind !== 'beast'); return g; };
const run = (g, s, each) => { for (let i = 0; i < s * 20; i++) { g.tick(1 / 20); if (each) each(); } };
const post = (g, v) => { v.def = { ...v.def, atk: 0, speed: 0 }; v.hp = v.maxHp = 900; return v; };
let spot = null; { const g = field(); for (let y = 34; y < 66 && !spot; y++) for (let x = 34; x < 60 && !spot; x++) { let free = true; for (let j = -5; j <= 5 && free; j++) for (let i = -5; i <= 12; i++) if (!g.map.passableAt(x + i, y + j)) { free = false; break; } if (free) spot = [x, y]; } } console.log('field at', spot); const [X, Y] = spot;
for (const k of ['thrower', 'mahashila', 'cannon']) {
  let g = field(), u = g.addUnit(k, 0, X, Y), v = post(g, g.addUnit('swordsman', 1, X + 2, Y)); run(g, 12); ok(`${k}: who stands beside it is not hit`, v.hp === 900);
  g = field(); u = g.addUnit(k, 0, X, Y); v = post(g, g.addUnit('swordsman', 1, X + 2, Y)); const w = post(g, g.addUnit('swordsman', 1, X + 7, Y)); run(g, 14); ok(`${k}: it hits the one farther off instead`, w.hp < 900 && v.hp === 900);
  g = field(); u = g.addUnit(k, 0, X, Y); v = post(g, g.addUnit('swordsman', 1, X + 2, Y)); g.cmdAttack([u], v); run(g, 20); ok(`${k}: sent at him it goes back to ${g.dist(u, v).toFixed(1)} and hits`, g.dist(u, v) >= 3 && v.hp < 900);
  g = field(); u = g.addUnit(k, 0, X, Y); u.firm = true; v = post(g, g.addUnit('swordsman', 1, X + 2, Y)); g.cmdAttack([u], v); run(g, 14); ok(`${k}: holding its ground it stays and waits`, Math.hypot(u.x - X, u.y - Y) < 0.3 && v.hp === 900);
}
{ const g = field(), u = g.addUnit('thrower', 0, X, Y), b = g.addBuilding('house', 1, X + 1, Y - 1, true), h = b.hp; g.cmdAttack([u], b); run(g, 25); ok(`a house right before it: it goes back to ${g.dist(u, b).toFixed(1)} and breaks it`, b.dead || b.hp < h); }
{ const g = field(); g.mission = { tasks: () => [] }; ok('in a campaign battle there is no shortest distance', g.shortest({ def: UNITS.cannon }) === 0); g.mission = null; ok('in an open match three steps', g.shortest({ def: UNITS.cannon }) === 3); }
{ // the computer sends somebody at a stone thrower that shoots its men, before it goes for the archers
  const g = field(), ai = new AI(g, 1), men = [0, 1, 2, 3, 4].map((n) => g.addUnit('swordsman', 1, X + 7, Y - 2 + n)), t = g.addUnit('thrower', 0, X, Y), a = g.addUnit('archer', 0, X + 1, Y + 3); for (const m of men) m.lastHit = g.time; g.tick(1 / 20); for (const m of men) { m.order = null; m.lastHit = g.time; } g.difficulty = 'easy'; wits(ai, men, [], { x: 0, y: 0 }, { x: 90, y: 90 });
  const at = men.map((m) => m.order && m.order.t === 'attack' && m.order.id).filter(Boolean); ok('the computer runs at the stone thrower first', at.length > 0 && at[0] === t.id && a.id !== at[0]); }
console.log(bad ? `${bad} BAD` : 'all well'); process.exit(bad ? 1 : 0);
