// Real country: node tools/tests/land.mjs [name ...]. Is every open place reachable, do men keep off the crags, does a saved game come back, does an outdated one get refused?
import { readdirSync } from 'fs';
import { MISSIONS } from '../../js/campaigns.js';
import { Game } from '../../js/game.js';
import { freeze, thaw } from '../../js/save.js';
import { MOVE } from '../../js/map.js';
import { put, O } from '../../js/missions/kit.js';
const names = process.argv.slice(2).length ? process.argv.slice(2) : readdirSync(new URL('../../js/lands/', import.meta.url)).map((f) => f.replace('.js', '')).filter((f) => !f.startsWith('regions'));
const LONE = {}; // so many places apart instead of one
const APART = ['sinhagad', 'panhala1673', 'umrani', 'saraighat']; // the foot of the ropes and the fort above are two places on purpose; umrani and the pass of Nesari above it are nearly 160 km apart; at saraighat the Brahmaputra lies between the two banks, and only boats cross it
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
  const lost = [], banks = []; const mark = Uint8Array.from(seen); for (let k = 0; k < N * N; k++) if (!mark[k] && m.passable(k % N, Math.floor(k / N))) { const q = [k]; mark[k] = 1; for (const c of q) for (const d of [1, -1, N, -N]) if (!mark[c + d] && m.passable((c + d) % N, Math.floor((c + d) / N))) { mark[c + d] = 1; q.push(c + d); } if (q.length > 5) (m.core && !q.some((c) => m.core[c]) ? banks : lost).push(`${q.length} at ${k % N - O}, ${Math.floor(k / N) - O}`); }
  if (banks.length) console.log('        in the country, beyond water or rock: ' + banks.join('; '));
  if (lost.length) console.log('        shut in: ' + lost.join('; '));
  check(!lost.length || (APART.includes(name) && lost.length === (LONE[name] || 1)), `${ground} of ${2 * m.W * m.H} tiles can be walked, ${free} are free of trees, ${reach} hang together`);
  const each = Math.max(97, Math.round(go.length / 140)), pts = go.filter((_, n) => n % each === 5); let miss = 0, n = 0, slow = 0, sum = 0;
  for (let a = 0; a < pts.length; a += 2) for (let b = 1; b < pts.length; b += 5) { const P = (k) => ({ x: k % N + 0.5, y: Math.floor(k / N) + 0.5 }), p = P(pts[a]), t = performance.now(), way = m.findPath(p.x, p.y, P(pts[b])), dt = performance.now() - t; n++; sum += dt; slow = Math.max(slow, dt); if (!m.reached) miss++; for (const w of way) if (m.steep[Math.floor(w.y) * N + Math.floor(w.x)]) miss++; }
  check(!miss, `${n} ways found, ${(sum / n).toFixed(1)} ms each, slowest ${slow.toFixed(1)} ms`);
  // the wide country (js/bigland.js): the field inside it, and the place for the player's village
  if (!land.far) console.log('        this land has no wide country yet: tools/geo/bigland.py ' + name);
  for (const b of [land.base, land.base2]) if (b) {
    const h = b[2] || 12, all = (2 * h + 1) ** 2; let open = 0, own = 0; for (let y = -h; y <= h; y++) for (let x = -h; x <= h; x++) { const i = b[0] + O + x, j = b[1] + O + y, k = j * N + i; if (m.passable(i, j)) open++; if (m.core[k]) own++; }
    const way = (s) => { m.trails = []; if (!m.passable(O + Math.floor(s[0]), O + Math.floor(s[1]))) { const q = m.nearestPassable(O + s[0], O + s[1]); if (q) s = [(q.x ?? q[0]) - O, (q.y ?? q[1]) - O]; } const w = m.findPath(O + s[0] + 0.5, O + s[1] + 0.5, { x: b[0] + O + 0.5, y: b[1] + O + 0.5 }, 0); let d = 0; w.forEach((q, n) => { const p = n ? w[n - 1] : { x: O + s[0] + 0.5, y: O + s[1] + 0.5 }; d += Math.hypot(q.x - p.x, q.y - p.y); }); return m.reached ? Math.round(d) : 0; }, a = way(land.starts[0]), c = way(land.starts[1]);
    const near = (type, r) => g.ents.filter((e) => e.kind === 'node' && e.type === type && Math.hypot(e.x - b[0] - O, e.y - b[1] - O) < r).length; let wet = 99; for (let k = 0; k < N * N; k++) if (m.terrain[k] >= 2 ) wet = Math.min(wet, Math.hypot(k % N - b[0] - O, Math.floor(k / N) - b[1] - O));
    check(open >= all * 0.975 && a && (c || name === 'saraighat') && Math.min(a, c || a) < 100, `base at ${b}: ${open} of ${all} tiles free (${own} of them on the field), ${a} tiles to walk from one side's place, ${c} from the other's; within 25 tiles ${near('tree', 25)} trees, ${near('berry', 25)} fruit, ${near('stone', 25)} stone, ${near('iron', 25)} gold; water ${Math.round(wet)} tiles away`);
  }
  // trail: a known path that feet have worn into a slope too steep in the measured ground (Sinhagad, since Version 79): there, and only there, rock has become a slope
  const beside = (x, y) => land.trail.slice(1).some(([c, d], k) => { const [a, b] = land.trail[k], l = (c - a) ** 2 + (d - b) ** 2 || 1, t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / l)); return Math.hypot(x - a - t * (c - a), y - b - t * (d - b)) < 1.7; }), worn = (i, j, now, was) => !!land.trail && was === '#' && now === '^' && beside(i + 0.5 - O + MOVE, j + 0.5 - O + MOVE);
  if (land.far) { let same = true; const o = land.narrow(() => land.read()), M = o.N, w = land.read(); for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) if (land.within(i, j) && !(w.ways && w.ways[(j + MOVE) * N + i + MOVE]) && ((w.kind[(j + MOVE) * N + i + MOVE] !== o.kind[j * M + i] && !worn(i, j, w.kind[(j + MOVE) * N + i + MOVE], o.kind[j * M + i])) || w.high[(j + MOVE) * N + i + MOVE] !== o.high[j * M + i])) same = false; check(same, 'the field of the battle is as it was cut, tile for tile (but for the ways that were added and the worn path)'); }
  const mine = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0), aim = pts.map((k) => ({ x: k % N, y: Math.floor(k / N) })).sort((p, q) => Math.hypot(q.x - mine[0].x, q.y - mine[0].y) - Math.hypot(p.x - mine[0].x, p.y - mine[0].y))[0];
  g.cmdMove(mine, aim.x, aim.y, false); let on = 0; for (let t = 0; t < 20 * 150; t++) { g.tick(0.05); g.events.length = 0; for (const u of mine) if (!u.dead && m.steep[Math.floor(u.y) * N + Math.floor(u.x)]) on++; }
  const there = mine.filter((u) => !u.dead && Math.hypot(u.x - aim.x, u.y - aim.y) < 8).length; check(!on, 'nobody stood on a crag'); console.log(`        ${there} of ${mine.filter((u) => !u.dead).length} came to the far end within 150 s`);
  const text = freeze(g, null), h = thaw(text).game; check(h.ents.length === g.ents.filter((e) => !e.dead).length && h.map.block.every((v, k) => v === g.map.block[k]), 'saved and loaded: the same ground is closed');
  check(['high', 'relief', 'steep', 'shade'].every((f) => h.map[f].every((v, k) => v === m[f][k] && Number.isFinite(v))), 'the same relief after loading');
  let no = false; try { thaw(text.replace(/"land":\d+/, '"land":0')); } catch (e) { no = true; } check(no, 'a game saved on the old field is refused');
  const s = [...m.shade].filter((_, k) => !m.out[k]).sort((a, b) => a - b); console.log(`        shade ${s[0].toFixed(2)} to ${s[s.length - 1].toFixed(2)}; trees and rocks ${m.nodes.length}; flow ${m.flow ? m.flow.x.toFixed(2) + ', ' + m.flow.y.toFixed(2) : 'none'}`);
}
process.exit(bad ? 1 : 0);
