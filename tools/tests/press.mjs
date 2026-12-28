// node tools/tests/press.mjs [root of another copy of the game]: do people of one side push each other? (under a minute)
// Counts for the player's own people: slides (he moves though his picture stands), steps back against the way he walks, how far who stands is carried off when others
// walk through his troop, pairs that stand on one point for more than three seconds, and the time a troop needs through a gate, over a ford and to one single point.
// Leaves with an error if somebody is pushed. With SPEED=1: only how long separate() takes with 300 people.
import { pathToFileURL } from 'node:url'; import { resolve } from 'node:path';
const root = process.argv[2] ? pathToFileURL(resolve(process.argv[2])).href : new URL('../..', import.meta.url).href.replace(/\/$/, '');
const { Game } = await import(root + '/js/game.js'), { T_WATER, T_GRASS } = await import(root + '/js/map.js');
let faults = 0; const check = (ok, what) => { if (!ok) { faults++; console.log('  FAULT ' + what); } };

// a bare field of 64 by 40 tiles, without trees, water or beasts
function field() {
  const g = new Game({ seed: 3, size: 128, herds: false }), N = g.map.size, fx = 32, fy = 44;
  g.checkVictory = () => {}; // nobody wins here
  for (const e of g.ents) if (e.x > fx - 3 && e.x < fx + 67 && e.y > fy - 3 && e.y < fy + 43) { if (e.kind !== 'unit') g.stand(e, false); e.dead = true; }
  for (let y = fy; y < fy + 40; y++) for (let x = fx; x < fx + 64; x++) { const k = y * N + x; g.map.terrain[k] = T_GRASS; g.map.block[k] = 0; g.map.occ[k] = 0; }
  g.tick(1 / 30); return { g, fx, fy };
}
const add = (g, type, n, x, y, wide = 5, owner = 0, gap = 0.7) => Array.from({ length: n }, (_, k) => g.addUnit(type, owner, x + (k % wide) * gap, y + Math.floor(k / wide) * gap));
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);

// Runs for T seconds or until each() says so, and watches the units.
function watch(g, units, T, each) {
  const r = { slides: 0, slid: 0, back: 0, turns: 0, on: 0, close: 0, t: 0 }, was = new Map(), pairs = new Map(), end = g.time + T, t0 = g.time; let done = false;
  while (g.time < end && !done) {
    for (const u of units) was.set(u.id, { x: u.x, y: u.y, anim: u.anim, way: u.path, i: u.pathI, w: u.path && u.path[u.pathI] ? { ...u.path[u.pathI] } : null, d: was.get(u.id)?.n });
    g.tick(1 / 30); g.events.length = 0;
    for (const u of units) {
      if (u.dead) continue; const p = was.get(u.id), dx = u.x - p.x, dy = u.y - p.y, l = Math.hypot(dx, dy); p.n = l > 0.004 ? [dx / l, dy / l] : null;
      if (u.anim !== 'walk' && p.anim !== 'walk' && l > 0.001) { r.slides++; r.slid += l; }
      if (u.anim === 'walk' && p.w && u.path === p.way && u.pathI === p.i && l > 0.002) { const wx = p.w.x - p.x, wy = p.w.y - p.y, q = Math.hypot(wx, wy); if (q > 0.3 && (dx * wx + dy * wy) / (q * l) < -0.2) r.back++; }
      if (p.n && p.d && p.n[0] * p.d[0] + p.n[1] * p.d[1] < -0.5) r.turns++; // forth and back within two pictures
    }
    for (let a = 0; a < units.length; a++) for (let b = a + 1; b < units.length; b++) {
      const u = units[a], v = units[b], k = a * 1000 + b, d = !u.dead && !v.dead && u.anim !== 'walk' && v.anim !== 'walk' && u.owner === v.owner ? far(u, v) : 9, q = pairs.get(k) || [0, 0];
      q[0] = d < 0.12 ? q[0] + 1 : 0; q[1] = d < 0.3 ? q[1] + 1 : 0; if (q[0] === 90) r.on++; if (q[1] === 90) r.close++; if (q[0] || q[1]) pairs.set(k, q); else pairs.delete(k);
    }
    if (each && each()) done = true;
  }
  r.t = g.time - t0; r.done = done; return r;
}
const tell = (name, r, more = '') => console.log(`${name}: slides ${(r.slides / 30).toFixed(1)} man-seconds over ${r.slid.toFixed(2)} tiles, back ${r.back}, forth and back ${r.turns}, on one point ${r.on}, closer than 0.3 ${r.close}${more ? '; ' + more : ''}`);
const quiet = (name, r) => { check(r.slid < 0.05, `${name}: nobody slides`); check(!r.back, `${name}: nobody is pushed back`); check(!r.on, `${name}: no two on one point`); };
const inWalls = (g, units) => units.filter((u) => !u.dead && !g.map.passableAt(u.x, u.y, u.owner)).length;

if (!process.env.SPEED) {
for (const [name, kind, other] of [['20 swordsmen through 20 spearmen', 'swordsman', 'spearman'], ['20 horsemen through 20 spearmen', 'horseman', 'spearman'], ['6 elephants through 20 horsemen', 'elephant', 'horseman'], ['20 villagers through 20 villagers', 'villager', 'villager']]) {
  const { g, fx, fy } = field(), stand = add(g, other, 20, fx + 26, fy + 18, 5, 0, other === 'horseman' ? 1.4 : 0.7), go = add(g, kind, kind === 'elephant' ? 6 : 20, fx + 8, fy + 18, 5, 0, kind === 'elephant' ? 2.4 : kind === 'horseman' ? 1.4 : 0.7);
  watch(g, stand, 4); const at = stand.map((u) => ({ x: u.x, y: u.y })); g.cmdMove(go, fx + 46, fy + 19.5);
  const r = watch(g, [...stand, ...go], 60, () => go.every((u) => !u.order)), off = stand.map((u, k) => far(u, at[k]));
  tell(name, r, `who stood is carried off ${(off.reduce((a, b) => a + b, 0) / 20).toFixed(2)} tiles, at most ${Math.max(...off).toFixed(2)}; through in ${r.t.toFixed(1)} s`); quiet(name, r); check(Math.max(...off) < 0.05, `${name}: who stands keeps his place`); check(r.done, `${name}: all arrive`);
}
{ const { g, fx, fy } = field(), a = add(g, 'swordsman', 20, fx + 10, fy + 18), b = add(g, 'spearman', 20, fx + 44, fy + 18); g.cmdMove(a, fx + 46, fy + 19.5); g.cmdMove(b, fx + 11, fy + 19.5);
  const r = watch(g, [...a, ...b], 60, () => [...a, ...b].every((u) => !u.order)); tell('two troops of 20 through each other', r, `${r.t.toFixed(1)} s`); quiet('two troops', r); check(r.done, 'two troops: all arrive'); }
for (const node of ['tree', 'iron', 'stone']) { const { g, fx, fy } = field(), n = g.addNode(node, fx + 30, fy + 20), v = add(g, 'villager', 12, fx + 18, fy + 19, 4); g.cmdGather(v, n); let first = 0;
  const r = watch(g, v, 25, () => { if (!first && v.every((u) => u.anim === 'chop' || u.anim === 'mine')) first = g.time; }); tell(`12 villagers round one ${node}`, r, first ? `all at work after ${first.toFixed(1)} s` : `${v.filter((u) => u.anim === 'chop' || u.anim === 'mine').length} at work after 25 s`); quiet(node, r); }
{ const { g, fx, fy } = field(), v = add(g, 'villager', 12, fx + 18, fy + 19, 4), b = g.placeBuilding ? g.addBuilding('house', 0, fx + 30, fy + 19, false) : null; g.cmdBuild(v, b); const r = watch(g, v, 14); tell('12 villagers build a house', r); quiet('house', r); }
{ const { g, fx, fy } = field(), a = add(g, 'spearman', 30, fx + 8, fy + 14, 6); for (const u of a) g.cmdMove([u], fx + 34, fy + 20); const r = watch(g, a, 60, () => a.every((u) => !u.order)), rest = watch(g, a, 5), wide = Math.max(...a.map((u) => Math.hypot(u.x - fx - 34, u.y - fy - 20)));
  tell('30 men sent one by one to one point', r, `${r.done ? 'all stand after' : 'NOT ALL after'} ${r.t.toFixed(1)} s, farthest ${wide.toFixed(1)} tiles off; afterwards still ${rest.slid.toFixed(2)} tiles of sliding, ${rest.close} pairs closer than 0.3`); quiet('one point', r); quiet('one point, afterwards', rest); check(r.done, 'one point: all arrive'); check(!rest.close, 'one point: everybody has a place'); }
for (const way of ['gate', 'ford']) { const { g, fx, fy } = field(), a = add(g, 'spearman', 40, fx + 6, fy + 16, 8), X = fx + 26, Y = fy + 18;
  if (way === 'gate') { for (let y = fy - 1; y < fy + 41; y++) if ((y < Y || y >= Y + 4) && g.map.passable(X, y)) g.addBuilding('wall', 0, X, y, true); g.addBuilding('gate_y', 0, X, Y, true); }
  else for (let y = fy - 20; y < fy + 60; y++) for (let x = X; x < X + 3; x++) if (y !== Y && y !== Y + 1 && g.map.inside(x, y)) { const k = g.map.idx(x, y); g.map.terrain[k] = T_WATER; }
  g.cmdMove(a, fx + 46, fy + 20); let wall = 0; const r = watch(g, a, 90, () => { wall += inWalls(g, a); return a.every((u) => !u.order); }), over = a.filter((u) => u.x > X + 1).length;
  tell(`40 men through a ${way}`, r, `${over} through, ${r.done ? 'all stand after' : 'NOT ALL after'} ${r.t.toFixed(1)} s`); quiet(way, r); check(r.done && over === 40, `${way}: all through`); check(!wall, `${way}: nobody in a wall`); }
{ let r = null, end = []; const { g, fx, fy } = field(), a = add(g, 'swordsman', 20, fx + 14, fy + 18), b = add(g, 'swordsman', 20, fx + 34, fy + 18, 5, 1); g.cmdMove(a, fx + 34, fy + 19.5, true); g.cmdMove(b, fx + 16, fy + 19.5, true);
  r = watch(g, [...a, ...b], 45, () => { end = [a, b].map((l) => l.filter((u) => !u.dead).length); return !end[0] || !end[1]; }); tell('20 against 20, sword in hand', r, `${end.join(' : ')} left after ${r.t.toFixed(0)} s`); }
} else { const { g, fx, fy } = field(), a = [...add(g, 'spearman', 80, fx + 4, fy + 6, 10), ...add(g, 'horseman', 40, fx + 4, fy + 20, 8, 0, 1.3), ...add(g, 'archer', 80, fx + 40, fy + 6, 10), ...add(g, 'villager', 100, fx + 40, fy + 20, 10)]; const ms = [], all = [], mid = (l) => l.sort((p, q) => p - q)[l.length >> 1];
  const own = g.separate.bind(g); g.separate = () => { const t = performance.now(); own(); ms.push(performance.now() - t); };
  for (const [x, y] of [[30, 20], [50, 10], [12, 30], [32, 18]]) { for (const l of [a.slice(0, 150), a.slice(150)]) g.cmdMove(l, fx + x, fy + y); for (let k = 0; k < 450; k++) { const t = performance.now(); g.tick(1 / 30); g.events.length = 0; all.push(performance.now() - t); } }
  console.log(`300 people: separate() ${mid(ms).toFixed(3)} ms in the middle step, the whole step ${mid(all).toFixed(3)} ms`); }
console.log(faults ? `${faults} FAULTS` : 'all well'); process.exitCode = faults ? 1 : 0;
