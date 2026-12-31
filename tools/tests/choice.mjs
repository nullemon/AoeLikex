// node tools/tests/choice.mjs: open matches. Whom a soldier goes for by himself (freeFoe, shotFoe, liking in js/game.js), and that arrows are not shot at the dead.
import { Game } from '../../js/game.js';
let bad = 0; const ok = (yes, what) => { console.log(yes ? 'ok  ' : 'BAD ', what); if (!yes) bad++; };
const start = () => { const g = new Game({ seed: 7, size: 188, difficulty: 'standard', place: null, age: 3 }), N = g.map.size, R = 13; let p, low = 1e9;
  for (let y = 30; y < N - 30; y += 3) for (let x = 30; x < N - 30; x += 3) { if (g.ents.some((e) => e.kind === 'building' && Math.hypot(e.x - x, e.y - y) < 40)) continue; let c = 0; for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) if (!g.map.passable(x + i, y + j)) c += g.byId.get(g.map.occ[g.map.idx(x + i, y + j)])?.kind === 'node' ? 1 : 50; if (c < low) { low = c; p = [x, y]; } }
  for (const e of g.ents) if (e.kind === 'node' && Math.abs(e.x - p[0]) < R + 1 && Math.abs(e.y - p[1]) < R + 1) g.kill(e); return [g, p]; };
const run = (g, s, f) => { const end = g.time + s; while (g.time < end) { g.tick(1 / 30); if (f) f(); g.events.length = 0; } };
const row = (g, type, o, n, x, y) => Array.from({ length: n }, (_, k) => g.addUnit(type, o, x + (k % 10) * 0.7 - 3.5, y + Math.floor(k / 10) * 0.7));
{ const [g, p] = start();
  for (const [me, near, far] of [['spearman', 'swordsman', 'horseman'], ['archer', 'horseman', 'spearman'], ['horseman', 'spearman', 'archer']]) for (const [d, want] of [[4.4, far], [5.9, near]]) {
    const us = [g.addUnit(me, 0, ...p), g.addUnit(near, 1, p[0] + 3.4, p[1]), g.addUnit(far, 1, p[0] - d, p[1])]; g.tick(1 / 30); us[0].def.los < d ? 0 : ok(g.foeNear(us[0])?.type === want, `${me}: ${near} at 3.4, ${far} at ${d}: goes for the ${want}`); for (const u of us) g.kill(u); g.tick(1 / 30); } }
{ const [g, p] = start(), A = row(g, 'archer', 0, 40, p[0], p[1]), B = row(g, 'spearman', 1, 40, p[0], p[1] - 9); let lost = 0, all = 0; const seen = new Set();
  g.cmdMove(B, p[0], p[1], true); run(g, 40, () => { for (const q of g.projectiles) { if (!seen.has(q)) { seen.add(q); all++; } if (q.t + 1 / 30 >= q.dur) { const t = g.byId.get(q.id); if (!t || t.dead) lost++; } } });
  ok(all > 100 && lost < all * 0.11, `${lost} of ${all} arrows came to men who were dead already (12 % before)`); ok(B.every((u) => u.dead), 'and the spearmen are beaten'); }
{ const [g, p] = start(), A = row(g, 'archer', 0, 12, ...p), B = row(g, 'horseman', 1, 3, p[0], p[1] - 5), aim = B[2]; for (const u of B) { u.hp = u.maxHp = 5000; u.firm = 1; } g.cmdAttack(A, aim); run(g, 6);
  ok(A.filter((u) => !u.dead).every((u) => u.order?.id === aim.id), 'an order to attack one man is kept by all'); }
{ const [g, p] = start(), b = g.addBuilding('tower', 0, p[0], p[1], true), E = row(g, 'spearman', 1, 4, p[0] + 1, p[1] - 3); for (const u of E) { u.hp = u.maxHp = 500; u.firm = 1; } run(g, 0.2); ok(g.cmdAim([b], E[3]) === 1, 'a tower still takes the order to shoot at one man'); run(g, 4); ok(E[3].hp < 500 && E[0].hp === 500, 'and shoots at him alone'); }
process.exit(bad ? 1 : 0);
