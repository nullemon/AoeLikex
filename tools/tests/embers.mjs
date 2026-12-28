// node tools/tests/embers.mjs: whoever stands idle in a house that has just come down walks out of it on his own feet; who is ordered through it goes through; and nobody pushes a gun or a cart that stands.
import { Game } from '../../js/game.js';
let bad = 0; const tell = (ok, what) => { if (!ok) bad++; console.log(ok ? '  ok   ' : '  FAULT', what); };
const g = new Game({ seed: 3, difficulty: 'standard' }), hall = g.ents.find((e) => e.kind === 'building' && e.owner === 0), M = g.map; let X, Y;
seek: for (let r = 7; r < 30; r++) for (let a = 0; a < 40; a++) { X = Math.round(hall.x + Math.cos(a / 6.4) * r); Y = Math.round(hall.y + Math.sin(a / 6.4) * r); let ok = true; for (let j = -8; j <= 8 && ok; j++) for (let i = -8; i <= 8; i++) if (!M.passable(X + i, Y + j)) { ok = false; break; } if (ok) break seek; }
const run = (s, f) => { for (let k = 0; k < s * 30; k++) { g.tick(1 / 30); if (f) f(k); } }, inside = (u) => Math.abs(u.x - X) < 1.5 && Math.abs(u.y - Y) < 1.5;
const men = []; for (let k = 0; k < 9; k++) men.push(g.addUnit(k % 3 ? 'swordsman' : 'horseman', 0, X - 1 + (k % 3), Y - 1 + Math.floor(k / 3)));
g.ruins.push({ kind: 'ruin', type: 'barracks', owner: 1, x: X, y: Y, size: 3, look: 1, age: 2, t: 0 });
const old = new Map(); let slid = 0; run(8, () => { for (const u of men) { const q = old.get(u.id); if (q && u.anim !== 'walk' && q[2] !== 'walk' && Math.hypot(u.x - q[0], u.y - q[1]) > 0.01) slid++; old.set(u.id, [u.x, u.y, u.anim]); } });
tell(!men.some(inside), `after eight seconds ${men.filter(inside).length} of 9 stand in the embers`); tell(!slid, `slid without a step: ${slid}`);
g.cmdMove([men[1]], X, Y, false); let through = false; run(6, () => { through ||= inside(men[1]); }); tell(through, 'an order leads into it as before');
const c = g.addUnit('cannon', 0, X + 5, Y), at = [c.x, c.y]; for (let k = 0; k < 4; k++) { const e = g.addUnit('elephant', 1, c.x + 0.3 + k * 0.2, c.y + 0.2); e.fled = true; } run(4); tell(Math.hypot(c.x - at[0], c.y - at[1]) < 0.02, `a gun that stands has moved ${Math.hypot(c.x - at[0], c.y - at[1]).toFixed(2)} tiles`);
console.log(bad ? `${bad} faults` : 'all well'); process.exitCode = bad ? 1 : 0;
