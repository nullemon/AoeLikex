// node tools/tests/defend.mjs: the stance Defend (cmdStance 'ward' in js/game.js): they meet whoever comes near their place and go back to it; they run after nobody; an order is obeyed, and then the new place counts.
import { Game } from '../../js/game.js'; import { freeze, thaw } from '../../js/save.js';
let bad = 0; const ok = (yes, what, more = '') => { console.log(yes ? 'ok  ' : 'BAD ', what, more); if (!yes) bad++; };
const start = () => { const g = new Game({ seed: 7, size: 188, difficulty: 'standard', place: null, age: 3 }), N = g.map.size, R = 17; let p, low = 1e9;
  for (let y = 30; y < N - 30; y += 3) for (let x = 30; x < N - 30; x += 3) { if (g.ents.some((e) => e.kind === 'building' && Math.hypot(e.x - x, e.y - y) < 52)) continue; let c = 0; for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) if (!g.map.passable(x + i, y + j)) c += g.byId.get(g.map.occ[g.map.idx(x + i, y + j)])?.kind === 'node' ? 1 : 50; if (c < low) { low = c; p = [x, y]; } }
  for (const e of g.ents) if (e.kind === 'node' && Math.abs(e.x - p[0]) < R + 1 && Math.abs(e.y - p[1]) < R + 1) g.kill(e); return [g, p]; };
const run = (g, s, f) => { const end = g.time + s; while (g.time < end) { g.tick(1 / 30); if (f) f(); g.events.length = 0; } };
const row = (g, type, o, n, x, y) => Array.from({ length: n }, (_, k) => g.addUnit(type, o, x + (k % 10) * 0.7 - 3.5, y + Math.floor(k / 10) * 0.7));
for (const type of ['swordsman', 'archer', 'horseman']) for (const how of ['ward', 0]) { const [g, p] = start(), F = row(g, type, 0, 8, ...p), at = F.map((u) => [u.x, u.y]), away = () => Math.max(...F.map((u, n) => u.dead ? 0 : Math.hypot(u.x - at[n][0], u.y - at[n][1]))); g.cmdStance(F, how);
  const E = row(g, 'spearman', 1, 1, p[0], p[1] - 5); E[0].hp = E[0].maxHp = 1e5; let far = 0; run(g, 3, () => { far = Math.max(far, away()); }); const met = F.some((u) => u.order?.t === 'attack'); g.cmdMove(E, p[0], p[1] - 16, false); run(g, 25, () => { far = Math.max(far, away()); });
  if (how) { ok(met, `${type}: they meet him who comes near`); ok(far < 9.5, 'they go only a few steps', far.toFixed(1)); ok(away() < 3 && F.every((u) => u.order === null), 'and stand at their places again', away().toFixed(1)); const k = thaw(freeze(g, null)).game; ok(k.ents.filter((u) => u.ward).length === 8, 'it is saved');
    g.cmdMove(F, p[0] + 8, p[1] + 4, false); run(g, 14); ok(F.every((u) => u.ward), 'it stays after an order'); g.cmdAttack(F, E[0]); run(g, 12); ok(F.some((u) => g.dist(u, E[0]) < 9 && Math.hypot(u.x - p[0] - 8, u.y - p[1] - 4) > 9), 'sent at him, they go all the way'); g.cmdStance(F, true); ok(F.every((u) => u.firm && !u.ward), 'Hold takes its place'); }
  else ok(met && far > 9.5, `${type}: without it they go farther`, far.toFixed(1)); }
process.exit(bad ? 1 : 0);
