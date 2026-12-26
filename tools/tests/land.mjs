// Real country: node tools/tests/land.mjs [name ...]. Is every open place reachable, do men keep off the crags, does a saved game come back, does an outdated one get refused?
import { readdirSync } from 'fs';
import { MISSIONS } from '../../js/campaigns.js';
import { Game } from '../../js/game.js';
import { freeze, thaw } from '../../js/save.js';
import { put, O } from '../../js/missions/kit.js';
const names = process.argv.slice(2).length ? process.argv.slice(2) : readdirSync(new URL('../../js/lands/', import.meta.url)).map((f) => f.replace('.js', '')).filter((f) => f !== 'regions');
const APART = ['sinhagad', 'panhala1673', 'umrani', 'saraighat', 'maski']; // the foot of the ropes and the fort above are two places on purpose; umrani and the pass of Nesari above it are nearly 160 km apart; at saraighat the Brahmaputra lies between the two banks, and only boats cross it; Maski and Vengi above it are 480 km apart
let bad = 0; const check = (ok, text) => { if (!ok) bad++; console.log(ok ? '  ok  ' : '  BAD ', text); };
for (const name of names) {
  const land = (await import(`../../js/lands/${name}.js`)).default; console.log(name);
  MISSIONS.trial = { id: 'trial', title: 'trial', land: name, setup(g) { g.task = {}; for (const p of g.players) for (const k in p.res) p.res[k] = 500; const [a, b] = land.starts; put(g, 'spearman', 0, O + a[0], O + a[1], 12, 4); put(g, 'horseman', 1, O + b[0], O + b[1], 6, 3); }, judge() {}, tasks: () => [] };
  const g = new Game({ mission: 'trial', seed: 3, difficulty: 'standard' }), m = g.map, N = m.size;
  let far = 0; for (let x = -20; x < 90; x += 7) for (let y = -20; y < 90; y += 7) { const [la, lo] = land.where(x, y), [p, q] = land.at(la, lo); far = Math.max(far, Math.hypot(p - x, q - y)); } check(far < 0.01, `tiles to degrees and back (${far.toFixed(4)})`);
  for (const [k, p] of Object.entries(land.marks)) console.log(`        ${k}: ${p}, ${land.kind(...p)}, ${land.height(...p).toFixed(0)} m`);
  let ground = 0, reach = 0, first = -1; const seen = new Uint8Array(N * N), go = [];
  for (let k = 0; k < N * N; k++) if (!m.out[k] && !m.steep[k] && m.terrain[k] !== 2) { ground++; if (first < 0 && !m.block[k] && Math.abs(k % N - N / 2) < 20 && !m.block[k + 1] && [1, 2, 3, 4, 5, 6].every((d) => m.passable(k % N, Math.floor(k / N) + d) && m.passable(k % N + d, Math.floor(k / N)))) first = k; } // a place with room around it
  go.push(first); seen[first] = 1; for (const k of go) { reach++; for (const d of [1, -1, N, -N]) if (!seen[k + d] && m.passable((k + d) % N, Math.floor((k + d) / N))) { seen[k + d] = 1; go.push(k + d); } }
  let free = 0; for (let k = 0; k < N * N; k++) if (m.passable(k % N, Math.floor(k / N))) free++;
  const lost = []; const mark = Uint8Array.from(seen); for (let k = 0; k < N * N; k++) if (!mark[k] && m.passable(k % N, Math.floor(k / N))) { const q = [k]; mark[k] = 1; for (const c of q) for (const d of [1, -1, N, -N]) if (!mark[c + d] && m.passable((c + d) % N, Math.floor((c + d) / N))) { mark[c + d] = 1; q.push(c + d); } if (q.length > 5) lost.push(`${q.length} at ${k % N - O}, ${Math.floor(k / N) - O}`); }
  if (lost.length) console.log('        shut in: ' + lost.join('; '));
  check(!lost.length || (APART.includes(name) && lost.length === 1), `${ground} of ${2 * m.W * m.H} tiles can be walked, ${free} are free of trees, ${reach} hang together`);
  const pts = go.filter((_, n) => n % 97 === 5); let miss = 0, n = 0, slow = 0, sum = 0;
  for (let a = 0; a < pts.length; a += 2) for (let b = 1; b < pts.length; b += 5) { const P = (k) => ({ x: k % N + 0.5, y: Math.floor(k / N) + 0.5 }), p = P(pts[a]), t = performance.now(), way = m.findPath(p.x, p.y, P(pts[b])), dt = performance.now() - t; n++; sum += dt; slow = Math.max(slow, dt); if (!m.reached) miss++; for (const w of way) if (m.steep[Math.floor(w.y) * N + Math.floor(w.x)]) miss++; }
  check(!miss, `${n} ways found, ${(sum / n).toFixed(1)} ms each, slowest ${slow.toFixed(1)} ms`);
  const mine = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0), aim = pts.map((k) => ({ x: k % N, y: Math.floor(k / N) })).sort((p, q) => Math.hypot(q.x - mine[0].x, q.y - mine[0].y) - Math.hypot(p.x - mine[0].x, p.y - mine[0].y))[0];
  g.cmdMove(mine, aim.x, aim.y, false); let on = 0; for (let t = 0; t < 20 * 150; t++) { g.tick(0.05); g.events.length = 0; for (const u of mine) if (!u.dead && m.steep[Math.floor(u.y) * N + Math.floor(u.x)]) on++; }
  const there = mine.filter((u) => !u.dead && Math.hypot(u.x - aim.x, u.y - aim.y) < 8).length; check(!on, 'nobody stood on a crag'); console.log(`        ${there} of ${mine.filter((u) => !u.dead).length} came to the far end within 150 s`);
  const text = freeze(g, null), h = thaw(text).game; check(h.ents.length === g.ents.filter((e) => !e.dead).length && h.map.block.every((v, k) => v === g.map.block[k]), 'saved and loaded: the same ground is closed');
  check(['high', 'relief', 'steep', 'shade'].every((f) => h.map[f].every((v, k) => v === m[f][k] && Number.isFinite(v))), 'the same relief after loading');
  let no = false; try { thaw(text.replace(/"land":\d+/, '"land":0')); } catch (e) { no = true; } check(no, 'a game saved on the old field is refused');
  const s = [...m.shade].filter((_, k) => !m.out[k]).sort((a, b) => a - b); console.log(`        shade ${s[0].toFixed(2)} to ${s[s.length - 1].toFixed(2)}; trees and rocks ${m.nodes.length}; flow ${m.flow ? m.flow.x.toFixed(2) + ', ' + m.flow.y.toFixed(2) : 'none'}`);
}
process.exit(bad ? 1 : 0);
