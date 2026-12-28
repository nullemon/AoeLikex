// node tools/tests/boats.mjs: boats on the real river at Saraighat. Thirty go through the narrow arm behind Umananda, in both directions, and fifteen against fifteen; none may touch land or ford, none may stay behind.
// Plain boats without pictures. node tools/tests/boats.mjs short: without the crowds of thirty. node tools/tests/boats.mjs track file.json: also writes down where everybody was, twice a second.
import { writeFileSync } from 'fs';
import { Game } from '../../js/game.js'; import { MISSIONS } from '../../js/campaigns.js'; import { UNITS } from '../../js/data.js'; import { BOATS, points } from '../../js/boats.js'; import { T_FORD, T_WATER } from '../../js/map.js'; import { freeze, thaw } from '../../js/save.js';
const saraighat = (await import(`../../js/lands/${process.env.LAND || 'saraighat'}.js`)).default; // LAND=<file in js/lands>: the same on another cut of the land
MISSIONS.boattest = { id: 'boattest', land: saraighat.with({ boats: true }), most: 200, setup() {}, update() {}, judge() {} };
let bad = 0; const check = (ok, what) => { console.log((ok ? 'ok   ' : 'FAULT') + ' ' + what); if (!ok) bad++; }, STEP = 1 / 30, { O } = await import('../../js/missions/kit.js'), track = process.argv[2] === 'track' ? {} : null;
// the bridge of boats is taken away and laid across the broad side of the river instead, so that the narrow arm is the only way
// Two cuts of the land are known here: the one with the long sand behind Umananda and a narrow arm south of it, and the one with the rock alone in a broad pool (proposed on 26 December).
// mid: north of this line lies the upper pool; shut: where the test lays a ford across the broad side so that the narrows are the only way; arm: has it gone through the narrows; stop: no boat comes farther up than the bridge.
const OLD = { mid: 27, shut: [79, [33, 34]], pool: (x, y, north) => (north ? y < 30 && !(x > 84 && y > 18) : y > 36), arm: (x, y) => y > 24 && y < 32 && x > 82, stop: 18, anchor: [[86.5, 27.5], [84.5, 32.5], [90.5, 21]] };
const NEW = { mid: 24, shut: [84, [24, 25]], pool: (x, y, north) => (north ? y < 22 || (x < 83 && y < 24) : y > 30), arm: (x, y) => y > 22 && y < 27 && x > 84, stop: 15, anchor: [[87.5, 24.5], [85.5, 29.5], [88.5, 20.5]] };
let CUT = OLD;
const begin = (bridge) => { const g = new Game({ seed: 3, mission: 'boattest' }), m = g.map; if (!bridge) { for (let k = 0; k < m.terrain.length; k++) if (m.terrain[k] === T_FORD) m.terrain[k] = T_WATER; for (let i = 60; i < CUT.shut[0]; i++) for (const j of CUT.shut[1]) { const k = m.idx(i + O, j + O); if (m.terrain[k] === T_WATER) m.terrain[k] = T_FORD; } m.deep = null; } return g; };
const kinds = (n, what) => Array.from({ length: n }, (_, k) => (what === 'mixed' ? ['bachari', 'bachari', 'kosa', 'galbat', 'bachari', 'rivghurab'][k % 6] : what));
// Boats lying side by side in the free river round a place, all on the same side of Umananda, bows along the river. They look for no enemy: this is about finding the way.
const launch = (g, list, owner, x, y) => { const m = g.map, put = [], c = Math.SQRT1_2, at = []; for (let j = -24; j <= 24; j++) for (let i = -24; i <= 24; i++) if (CUT.pool(x + i, y + j, y < CUT.mid)) at.push([x + i + 0.5, y + j + 0.5, Math.hypot(i, j)]); at.sort((a, b) => a[2] - b[2]);
  for (const type of list) { const d = BOATS[type], s = at.find(([a, b]) => m.passable(Math.floor(a + O), Math.floor(b + O), 100) && [1, -1].every((k) => !m.dry(a + O - k * c * d.long / 2, b + O + k * c * d.long / 2)) && put.every(([p, q, e]) => Math.abs((a - p) * c - (b - q) * c) > (d.long + e.long) / 2 || Math.abs((a - p) * c + (b - q) * c) > (d.beam + e.beam) / 2)); if (!s) throw new Error('no room to begin'); put.push([s[0], s[1], d, type]); }
  return put.map(([a, b, , type]) => { const u = g.addUnit(type, owner, a + O, b + O); u.dir = y < CUT.mid ? 3 : 7; u.scanT = 1e9; return u; }); };
const seen = new Map(), deep = new Map();
function run(g, name, most, over) { // until everybody has arrived
  const m = g.map, r = { land: 0, ford: 0, tip: 0, tips: 0, steps: 0, worst: 0, close: 0, t: 0, waver: 0, ms: 0, n: 0, deep: 0, deeps: 0 }, still = new Map(), turns = new Map(), rows = track && (track[name] = []); let frozen = 0;
  for (let n = 0; n < most * 30; n++) {
    const w0 = performance.now(); g.tick(STEP); r.ms += performance.now() - w0; r.n = n + 1; r.t = n * STEP; const us = g.ents.filter((e) => e.def.boat);
    for (const u of us) {
      r.steps++; const k = m.idx(Math.floor(u.x), Math.floor(u.y)); if (m.terrain[k] === T_FORD) r.ford++; else if (m.terrain[k] !== T_WATER) r.land++;
      /* the very ends */ const l = u.def.long / 2, c = Math.cos(u.dir * Math.PI / 4) * l, s = Math.sin(u.dir * Math.PI / 4) * l, a = m.dry(u.x + c, u.y + s), b = m.dry(u.x - c, u.y - s); if (a || b) { r.tips++; const q = (seen.get(u) || 0) + 1; seen.set(u, q); r.tip = Math.max(r.tip, q * STEP); } else seen.set(u, 0); { const k = (l - 0.15) / l; if (m.dry(u.x + c * k, u.y + s * k) || m.dry(u.x - c * k, u.y - s * k)) { r.deeps++; const q = (deep.get(u) || 0) + 1; deep.set(u, q); r.deep = Math.max(r.deep, q * STEP); } else deep.set(u, 0); }
      const w = turns.get(u) || []; if (!w.length || w[w.length - 1][0] !== u.dir) { w.push([u.dir, g.time]); if (w.length > 2 && w[w.length - 3][0] === u.dir && g.time - w[w.length - 3][1] < 2) r.waver++; turns.set(u, w); }
      const was = still.get(u); if (!was || Math.hypot(was.x - u.x, was.y - u.y) > 0.5 || !u.order) still.set(u, { x: u.x, y: u.y, t: g.time }); else frozen = Math.max(frozen, g.time - was.t);
    }
    if (n % 10 === 0) for (let a = 0; a < us.length; a++) for (let b = a + 1; b < us.length; b++) { const u = us[a], v = us[b]; if (Math.hypot(u.x - v.x, u.y - v.y) > 8) continue; r.close++; let least = 9; for (const p of points(u)) for (const q of points(v)) least = Math.min(least, Math.hypot(p[0] - q[0], p[1] - q[1]) / ((u.def.beam + v.def.beam) / 2)); if (least < 0.6) r.worst++; }
    if (rows && n % 15 === 0) rows.push(us.map((u) => [u.owner, +u.x.toFixed(2), +u.y.toFixed(2), u.dir, u.def.long, u.def.beam]));
    if (over(us, r.t) || us.every((u) => !u.order)) break;
  }
  r.frozen = frozen; return r;
}
const say = (r) => `${r.t.toFixed(0)} s; longest stop of one boat ${r.frozen.toFixed(1)} s; middle on land ${r.land}, on ford ${r.ford} of ${r.steps} steps; bow or stern over the bank ${(100 * r.tips / r.steps).toFixed(2)} % of the time, at most ${r.tip.toFixed(1)} s at once (by more than 0.15 of a tile: ${(100 * r.deeps / r.steps).toFixed(2)} %, at most ${r.deep.toFixed(1)} s); pairs lying over each other ${(100 * r.worst / Math.max(1, r.close)).toFixed(2)} % of ${r.close}; turned and turned back within 2 s: ${r.waver} times`;
const NORTH = [83, 15], SOUTH = [76, 45], near = (u, [x, y], d) => Math.hypot(u.x - O - x, u.y - O - y) < d;
// the arm: a boat has been through when it has passed Umananda on the narrow side
const through = (g, us, from) => { const half = new Set(); const north = new Map(us.map((u) => [u, u.y - O < CUT.shut[1][0]])); return { half, stays: (u) => { return north.get(u) === u.goal.y - O < CUT.shut[1][0]; }, step: () => { for (const u of us) { const x = u.x - O, y = u.y - O; if (CUT.arm(x, y)) half.add(u); } } }; };
// Through: it has come by way of the arm, or its place lies on this side because the other pool was full; and it has finished. At its place: no farther from it than its own length and a third.
const passed = (u, arm) => !u.order && (arm.half.has(u) || arm.stays(u)), home = (u) => Math.hypot(u.x - u.goal.x, u.y - u.goal.y) < u.def.long * 1.3;
const ONLY = +process.env.PART, skip = () => ONLY && ++skip.n !== ONLY; skip.n = 0; // PART=1 to 10: only that one of the ten crossings, for a crowded machine
const cross = (name, what, n, groups) => {
  if (skip()) return;
  const g = begin(false), all = groups.map(([owner, from, to, share]) => { const us = launch(g, kinds(share, what), owner, ...from); return { us, to, arm: through(g, us) }; });
  for (const { us, to } of all) { g.cmdMove(us, to[0] + O, to[1] + O); }
  const r = run(g, name, 400, () => { for (const a of all) a.arm.step(); return false; });
  const placed = all.reduce((s, { us }) => s + us.filter(home).length, 0), got = all.map(({ us, to, arm }) => us.filter((u) => passed(u, arm)).length), want = all.map((a) => a.us.length);
  check(got.every((v, k) => v === want[k]) && placed >= n * 0.8 && !r.land && !r.ford, `${name}: ${got.join(' + ')} of ${want.join(' + ')} through, ${placed} at their own places; ${say(r)}`);
  for (const { us, to, arm } of all) for (const u of us) if (!passed(u, arm) || !home(u)) console.log(`       ${passed(u, arm) ? 'elsewhere' : 'behind'}: ${u.type} of side ${u.owner} at ${(u.x - O).toFixed(1)}, ${(u.y - O).toFixed(1)}${arm.half.has(u) ? '' : ', never in the arm'}; wanted to ${(u.goal.x - O).toFixed(1)}, ${(u.goal.y - O).toFixed(1)}`); return g;
};
{ const m = begin(true).map; if (m.terrain[m.idx(86 + O, 20 + O)] === T_WATER) CUT = NEW; let open = 0, wide = 0; for (const v of m.afloat) { if (v) open++; if (v > 1) wide++; } console.log(`     Saraighat${CUT === NEW ? ', the rock in a broad pool' : ''}: ${open} tiles for boats, ${wide} for large ships`); }
// node tools/tests/boats.mjs crowd [arm|broad|fight] [30]: sixty at once, and what a step of the game costs with them
if (process.argv[2] === 'crowd') {
  const which = process.argv[3] || 'arm', N = +process.argv[4] || 30, cost = (r) => `; a step of the game ${(r.ms / r.n).toFixed(2)} ms`;
  if (which === 'arm') { const g = begin(false), all = [[0, NORTH, SOUTH], [1, SOUTH, NORTH]].map(([o, from, to]) => { const us = launch(g, kinds(N, 'bachari'), o, ...from); return { us, to, arm: through(g, us) }; }); for (const { us, to } of all) g.cmdMove(us, to[0] + O, to[1] + O);
    const r = run(g, 'crowd', 600, () => { for (const a of all) a.arm.step(); return false; }), got = all.map(({ us, arm }) => us.filter((u) => passed(u, arm)).length), placed = all.reduce((s, { us }) => s + us.filter(home).length, 0);
    for (const { us, arm } of all) for (const u of us) { const l = u.def.long / 2, c = Math.cos(u.dir * Math.PI / 4) * l, q = Math.sin(u.dir * Math.PI / 4) * l, tip = g.map.dry(u.x + c, u.y + q) || g.map.dry(u.x - c, u.y - q); if (!passed(u, arm) || tip) console.log(`       ${passed(u, arm) ? '' : 'behind '}${tip ? 'an end over the bank ' : ''}: side ${u.owner} at ${(u.x - O).toFixed(1)}, ${(u.y - O).toFixed(1)} bow ${u.dir}, wanted to ${(u.goal.x - O).toFixed(1)}, ${(u.goal.y - O).toFixed(1)}, order ${u.order ? u.order.t : 'none'}`); }
    check(got[0] + got[1] === 2 * N && !r.land && !r.ford, `${N} against ${N} through the arm: ${got.join(' + ')} of ${N} + ${N} through, ${placed} at their own places; ${say(r)}${cost(r)}`); }
  if (which === 'broad') { const g = begin(true), all = [[0, [72, 42], [56, 70]], [1, [56, 70], [72, 42]]].map(([o, from, to]) => ({ us: launch(g, kinds(N, 'bachari'), o, ...from), to })), us = all.flatMap((a) => a.us); for (const { us, to } of all) g.cmdMove(us, to[0] + O, to[1] + O);
    const r = run(g, 'crowd', 600, () => false), done = us.filter((u) => !u.order).length; check(done === 2 * N && !r.land && !r.ford, `${N} against ${N} past each other in the broad river: ${done} of ${2 * N} have arrived, ${us.filter(home).length} at their own places; ${say(r)}${cost(r)}`); }
  if (which === 'fight') { const g = begin(true), a = launch(g, kinds(N, 'bachari'), 0, 72, 42), b = launch(g, kinds(N, 'kosa'), 1, 56, 70); for (const u of [...a, ...b]) u.scanT = 0; g.cmdMove(a, 60 + O, 62 + O, true); g.cmdMove(b, 70 + O, 46 + O, true);
    let ms = 0, n = 0, dry = 0, most = 0; const left = (o) => g.ents.filter((e) => e.def.boat && !e.dead && e.owner === o).length; for (; n < 600 * 30 && left(0) && left(1); n++) { const w0 = performance.now(); g.tick(STEP); const d = performance.now() - w0; ms += d; most = Math.max(most, d); g.events.length = 0; for (const u of g.ents) if (u.def.boat && g.map.terrain[g.map.idx(Math.floor(u.x), Math.floor(u.y))] !== T_WATER) dry++; }
    check(!dry && (!left(0) || !left(1)), `${N} against ${N} fight in the broad river: over after ${(n * STEP).toFixed(0)} s, ${left(0)} and ${left(1)} left; on land or ford ${dry}; a step of the game ${(ms / n).toFixed(2)} ms, the longest ${most.toFixed(1)} ms`); }
  console.log(bad ? bad + ' FAULTS' : 'all well'); process.exit(bad ? 1 : 0);
}
if (process.argv[2] !== 'short') { // the crowds: twelve boats, the most a side has in a battle (thirty do not find room on this river)
cross('one war boat down the arm', 'bachari', 1, [[0, NORTH, SOUTH, 1]]);
cross('two that meet in the arm', 'bachari', 2, [[0, NORTH, SOUTH, 1], [1, SOUTH, NORTH, 1]]);
cross('12 war boats down the arm', 'bachari', 12, [[0, NORTH, SOUTH, 12]]);
cross('12 war boats up the arm', 'bachari', 12, [[0, SOUTH, NORTH, 12]]);
cross('6 against 6 in the arm', 'bachari', 12, [[0, NORTH, SOUTH, 6], [1, SOUTH, NORTH, 6]]);
cross('12 of four kinds down', 'mixed', 12, [[0, NORTH, SOUTH, 12]]);
cross('12 of four kinds up', 'mixed', 12, [[0, SOUTH, NORTH, 12]]);
// the land as it is, where the battle was fought: the broad river between Amrajuri, Aswakranta and Itakhuli
const broad = (name, what, groups) => {
  if (skip()) return;
  const g = begin(true), all = groups.map(([owner, from, to, n]) => ({ us: launch(g, kinds(n, what), owner, ...from), to })), us = all.flatMap((a) => a.us); for (const { us, to } of all) g.cmdMove(us, to[0] + O, to[1] + O);
  const r = run(g, name, 400, () => false), done = us.filter((u) => !u.order).length, placed = us.filter(home).length; check(done === us.length && placed >= us.length * 0.8 && !r.land && !r.ford, `${name}: ${done} of ${us.length} have arrived, ${placed} at their own places; ${say(r)}`);
};
const WEST = [56, 70], EAST = [72, 42];
broad('12 war boats up the broad river', 'bachari', [[0, WEST, EAST, 12]]);
broad('12 of four kinds down the broad river', 'mixed', [[0, EAST, WEST, 12]]);
broad('10 against 10 in the broad river', 'mixed', [[0, EAST, WEST, 10], [1, WEST, EAST, 10]]);
if (ONLY) { console.log(bad ? bad + ' FAULTS' : 'all well'); process.exit(bad ? 1 : 0); }
}
{ // the land as it is, with the bridge of boats: the arm is a blind end. Eight go in, and out again past each other
  const g = begin(true), m = g.map, us = launch(g, kinds(8, 'bachari'), 0, ...SOUTH); g.cmdMove(us, 88.5 + O, 24 + O); const a = run(g, 'in', 200, () => false); const inside = us.filter((u) => u.y - O < 36 && u.x - O > 80 && home(u)).length;
  g.cmdMove(us, SOUTH[0] + O, SOUTH[1] + O); const b = run(g, 'out', 200, () => false), back = us.filter((u) => near(u, SOUTH, 14)).length;
  check(inside >= (CUT === NEW ? 8 : 7) && back === 8 && !a.land && !a.ford && !b.land && !b.ford, `blind arm${CUT === NEW ? '' : ' (it holds seven of this width)'}: ${inside} of 8 in after ${a.t.toFixed(0)} s, ${back} of 8 out again after ${b.t.toFixed(0)} s; ${say(b)}`);
  const u = us[0]; g.cmdMove([u], 92 + O, 14 + O); run(g, 'bridge', 90, () => false); check(!m.dry(u.x, u.y) && u.y - O > CUT.stop, `nobody crosses the bridge of boats: it stops at ${(u.x - O).toFixed(1)}, ${(u.y - O).toFixed(1)}`);
  const man = g.addUnit('spearman', 0, 60 + O, 40 + O); man.x = 60 + O; const from = { x: man.x, y: man.y }; g.cmdMove([us[1], man], 56 + O, 44 + O); run(g, 'mixed', 60, () => false);
  check(m.passable(Math.floor(man.x), Math.floor(man.y), 0) && Math.hypot(man.x - from.x, man.y - from.y) > 2 && !m.dry(us[1].x, us[1].y) && us[1].x - O < 70, `a man and a boat sent to one place on land: he walks there, the boat goes to the bank (${(us[1].x - O).toFixed(1)}, ${(us[1].y - O).toFixed(1)})`);
}
{ // three lie at anchor in the arm, six want to pass
  const g = begin(false), idle = CUT.anchor.map(([x, y]) => { const u = g.addUnit('bachari', 0, x + O, y + O); u.dir = 3; u.scanT = 1e9; return u; }), us = launch(g, kinds(6, 'bachari'), 0, ...NORTH);
  g.cmdMove(us, SOUTH[0] + O, SOUTH[1] + O); const r = run(g, 'anchor', 200, () => false), got = us.filter((u) => near(u, SOUTH, 14)).length; check(got === 6 && !r.land && !r.ford, `three at anchor in the arm: ${got} of 6 pass; ${say(r)}`);
}
{ // a saved game goes on in the same way
  const g = begin(true), us = launch(g, kinds(6, 'mixed'), 0, ...SOUTH); g.cmdMove(us, 72 + O, 20 + O); for (let n = 0; n < 300; n++) g.tick(STEP); const { game: h } = thaw(freeze(g, null)), mine = (q) => q.ents.filter((e) => e.def.boat), kept = mine(h);
  const same = kept.length === 6 && mine(g).every((e, k) => Math.hypot(e.x - kept[k].x, e.y - kept[k].y) < 0.1 && e.dir === kept[k].dir); for (let n = 0; n < 1500; n++) h.tick(STEP); check(same && h.ents.filter((e) => e.def.boat).every((e) => !e.order && !h.map.dry(e.x, e.y) && near(e, [72, 20], 14)), 'saved on the way and loaded: all boats arrive');
}
// ---- fighting, sinking, boarding and landing
const wet = (g) => { let n = 0; for (const u of g.ents) if (u.def.boat) { const m = g.map, k = m.terrain[m.idx(Math.floor(u.x), Math.floor(u.y))]; if (k !== T_WATER) n++; } return n; };
const until = (g, most, over) => { let dry = 0, n = 0; for (; n < most * 30 && !over(); n++) { g.tick(STEP); g.events.length = 0; dry += wet(g); } return { t: n * STEP, dry }; };
const of = (g, o, boat = true) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.owner === o && !!e.def.boat === boat), wake = (us) => { for (const u of us) u.scanT = 0; };
{ // ten against ten in the broad river, to the end
  const g = begin(true), a = launch(g, kinds(10, 'bachari'), 0, ...SOUTH), b = launch(g, kinds(10, 'kosa'), 1, 52, 62); wake(a); wake(b);
  g.cmdMove(a, 60 + O, 56 + O, true); g.cmdMove(b, 70 + O, 50 + O, true); const r = until(g, 400, () => !of(g, 0).length || !of(g, 1).length);
  check((!of(g, 0).length || !of(g, 1).length) && !r.dry, `10 against 10: over after ${r.t.toFixed(0)} s, ${of(g, 0).length} and ${of(g, 1).length} left; on land or ford ${r.dry}`);
}
{ // four small ones against a large one: they get round it
  const g = begin(true), a = launch(g, kinds(4, 'bachari'), 0, ...SOUTH), b = launch(g, ['rivghurab'], 1, 56, 60); wake(a); wake(b); g.cmdAttack(a, b[0]);
  const r = until(g, 300, () => !of(g, 0).length || !of(g, 1).length); check((!of(g, 0).length || !of(g, 1).length) && !r.dry, `4 war boats against a ghurab: over after ${r.t.toFixed(0)} s, ${of(g, 0).length} and ${of(g, 1).length} left`);
}
const shore = (g, owner = 0) => { // places on the bank all round the river, 7 tiles apart, with water enough before them
  const m = g.map, out = []; for (let j = 8; j < 92; j++) for (let i = 8; i < 92; i++) { const x = i + O, y = j + O; if (!m.passable(x, y, owner) || !m.dry(x + 0.5, y + 0.5) || m.terrain[m.idx(x, y)] === T_FORD) continue; let by = false; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (!m.dry(x + a + 0.5, y + b + 0.5) && m.afloat[m.idx(x + a * 2, y + b * 2)]) by = true; if (by && out.every(([p, q]) => Math.hypot(p - x, q - y) >= 7)) out.push([x + 0.5, y + 0.5]); }
  return out; };
{ // men on two banks: archers hit a boat, swordsmen do not run up and down for nothing
  const g = begin(true), [b] = launch(g, ['kosa'], 1, 60, 56), at = shore(g).sort((p, q) => Math.hypot(p[0] - b.x, p[1] - b.y) - Math.hypot(q[0] - b.x, q[1] - b.y))[0], bows = [0, 1, 2, 3].map((k) => g.addUnit('archer', 0, Math.floor(at[0]), Math.floor(at[1]))), men = [0, 1, 2, 3].map(() => g.addUnit('spearman', 0, Math.floor(at[0]), Math.floor(at[1])));
  b.def.speed; b.order = null; const was = men.map((u) => [u.x, u.y]); g.cmdAttack([b], bows[0]); const r = until(g, 40, () => false);
  check(b.hp < b.maxHp && men.every((u, k) => Math.hypot(u.x - was[k][0], u.y - was[k][1]) < 5) && !r.dry, `archers on the bank against a boat: it has ${Math.round(b.hp)} of ${b.maxHp}, ${of(g, 0, false).length} of 8 men live, the spearmen stay on their bank`);
}
{ // a boat with eight on board is lost in the middle of the river
  const g = begin(true), [b] = launch(g, ['bachari'], 0, ...SOUTH), men = [0, 1, 2, 3, 4, 5, 6, 7].map(() => g.addUnit('spearman', 0, 60 + O, 40 + O)); b.guests = men; g.ents = g.ents.filter((e) => !men.includes(e)); for (const u of men) { u.housed = true; g.byId.delete(u.id); }
  const pop = g.players[0].pop; g.kill(b); g.tick(STEP); const swim = men.filter((u) => u.swim).length, { game: h } = thaw(freeze(g, null)); let r = null; for (const q of [g, h]) r = until(q, 60, () => !q.ents.some((u) => u.swim));
  const ok = (q) => { const l = of(q, 0, false); return l.length === 8 && l.every((u) => q.map.passableAt(u.x, u.y, 0) && u.hp <= u.maxHp / 2); }; check(swim === 8 && ok(g) && ok(h) && g.corpses[0].swim.length === 6 && pop - g.players[0].pop === b.def.pop, `lost with 8 on board: 8 swim, ${of(g, 0, false).length} ashore after ${r.t.toFixed(0)} s with half their strength; saved while they swim: ${of(h, 0, false).length} ashore`);
}
{ // on board, over the river, ashore: at every bank
  const g = begin(true), [b] = launch(g, ['bachari'], 0, ...SOUTH), all = shore(g), m = g.map, men = []; let went = 0, came = 0, left = [], dry = 0, time = 0;
  const reach = all.filter(([x, y]) => { const p = m.nearestPassable(Math.floor(x), Math.floor(y), 12, 100); if (!p) return false; m.findPath(b.x, b.y, { x: p[0] + 0.5, y: p[1] + 0.5 }, 100); return m.reached; });
  for (let k = 0; k < 8; k++) { const u = g.addUnit(k % 2 ? 'archer' : 'spearman', 0, Math.floor(reach[0][0]), Math.floor(reach[0][1])); men.push(u); }
  for (const [x, y] of [...reach.slice(1), reach[0]]) {
    g.cmdEnter(men, b); let r = until(g, 120, () => (b.guests || []).length === 8); dry += r.dry; time += r.t; if ((b.guests || []).length < 8) { left.push(`board ${(b.x - O).toFixed(0)},${(b.y - O).toFixed(0)}: ${(b.guests || []).length}`); break; } went++;
    g.cmdMove([b], x, y); r = until(g, 160, () => !b.order && !(b.guests || []).length); dry += r.dry; time += r.t; const ok = men.every((u) => !u.housed && m.passableAt(u.x, u.y, 0)); if (ok) came++; else { left.push(`land ${(x - O).toFixed(0)},${(y - O).toFixed(0)} boat ${(b.x - O).toFixed(1)},${(b.y - O).toFixed(1)}`); if (b.guests.length) { const p = [b.x, b.y]; for (const q of reach) { g.cmdMove([b], q[0], q[1]); until(g, 160, () => !b.order && !b.guests.length); if (!b.guests.length) break; } } } until(g, 3, () => false);
  }
  check(went === reach.length && came === reach.length && !dry, `eight men taken over to ${reach.length} banks one after another: ${went} times on board, ${came} times ashore, ${(time / reach.length).toFixed(0)} s each; boat on land or ford ${dry}${left.length ? '; not: ' + left.join('; ') : ''}`);
}
{ // animals: buffalo lie in the river. Boats of every kind are sent straight over each of them and on; no hull may come over one. A deer on the bank beside a fight is not harmed
  const g = begin(true), m = g.map, cows = m.flora.marks.filter((q) => q.name === 'buffalo'), { off } = await import('../../js/boats.js'); let least = 9, done = 0, sent = 0, dry = 0;
  for (const c of cows) for (const type of ['bachari', 'galbat', 'rivghurab']) {
    const from = m.nearestPassable(Math.floor(c.x - 7), Math.floor(c.y + 7), 9, 100) || m.nearestPassable(Math.floor(c.x + 7), Math.floor(c.y - 7), 9, 100); if (!from) continue; const u = g.addUnit(type, 0, from[0], from[1]); u.scanT = 1e9; sent++;
    for (const to of [[c.x, c.y], [2 * c.x - u.x, 2 * c.y - u.y], [c.x, c.y]]) { g.cmdMove([u], to[0], to[1]); const r = until(g, 60, () => { least = Math.min(least, off(u, c.x, c.y)); return !u.order; }); dry += r.dry; } if (!u.order) done++; g.kill(u); until(g, 1, () => false);
  }
  const deer = g.herds.add('chital', SOUTH[0] + O - 9, SOUTH[1] + O - 6), was = deer.hp, a = launch(g, kinds(4, 'bachari'), 0, ...SOUTH), b = launch(g, kinds(4, 'kosa'), 1, SOUTH[0] - 6, SOUTH[1] + 6); wake(a); wake(b); g.cmdMove(a, b[0].x, b[0].y, true); until(g, 200, () => !of(g, 0).length || !of(g, 1).length);
  check(sent > 0 && done === sent && least > 0.2 && !dry && deer.hp === was && !deer.dead, `${cows.length} buffalo in the river, ${sent} boats sent over them: the nearest a hull came is ${least.toFixed(2)} of a tile from the animal, ${done} went on; a deer on the bank beside a fight of boats: ${deer.hp} of ${was}`);
}
console.log(bad ? bad + ' FAULTS' : 'all well'); if (track) writeFileSync(process.argv[3], JSON.stringify(track)); process.exit(bad ? 1 : 0);
