import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { freeze, thaw } from '../../js/save.js';
const [size, seed, T] = process.argv.slice(2).map(Number);
const g = new Game({ seed, size, difficulty: 'standard' }), a = [new AI(g, 0), new AI(g, 1)];
const s = g.map.starts; g.map.findPath(s[0].x + 4, s[0].y + 4, { x: s[1].x + 4, y: s[1].y + 4 }); const way = g.map.reached;
let first = 0, worst = 0, t0 = Date.now();
while (g.time < T && !g.over) { const t = performance.now(); g.tick(1 / 30); for (const x of a) x.update(1 / 30); worst = Math.max(worst, performance.now() - t); if (!first && g.stats && g.ents.some((e) => e.owner === 0 && e.lastHit)) first = g.time | 0; g.events.length = 0; }
const n = {}; for (const e of g.ents) if (e.kind === 'node') n[e.type] = (n[e.type] || 0) + 1;
let same = 'ok'; try { const b = thaw(freeze(g, a[1])).game; if (b.map.area !== size || b.ents.length !== g.ents.filter((e) => !e.dead).length) same = 'DIFFERENT'; } catch (e) { same = e.message; }
console.log('size', size, 'seed', seed, 'reach', way, 'first hit', first, 'time', g.time | 0, 'over', g.over, 'ages', g.players.map((p) => p.age), 'pop', g.players.map((p) => p.pop), JSON.stringify(n), 'worst tick', worst.toFixed(1), 'save', same, (Date.now() - t0) / 1000 + 's');
