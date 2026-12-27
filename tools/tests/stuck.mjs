// node tools/tests/stuck.mjs [part ...]: nobody stands still for no reason. Parts: gate bridge ford both held spot rock pocket wall corner save cost. Without a part: all, one after the other.
// Leaves with an error if anything fails. Each part builds its own small field in an open match, so that no battle has to be fetched.
import { Game } from '../../js/game.js'; import { freeze, thaw } from '../../js/save.js'; import { T_WATER, T_FORD, T_DIRT, T_GRASS } from '../../js/map.js';

const parts = process.argv.slice(2), want = (p) => !parts.length || parts.includes(p); let faults = 0;
const check = (ok, what) => { if (!ok) faults++; console.log(`  ${ok ? 'ok   ' : 'FAULT'} ${what}`); return ok; };
// A game with a bare field of w by h tiles, far from every building; gives the game and the corner of the field.
function field(w, h, seed = 3) {
  const g = new Game({ seed, size: 128, herds: false }), M = g.map, N = M.size; let best = null, low = 1e9; for (const m of g.ents.filter((e) => e.type === 'mill')) g.kill(m); g.ents = g.ents.filter((e) => !e.dead);
  for (let j = 4; j < N - h - 4; j += 3) for (let i = 4; i < N - w - 4; i += 3) {
    let bad = 0; for (let y = 0; y < h && bad < 1e6; y++) for (let x = 0; x < w; x++) { if (!M.inside(i + x, j + y)) { bad = 1e6; break; } if (!M.passable(i + x, j + y, 0)) bad++; }
    if (g.ents.some((e) => e.kind === 'building' && e.x > i - 8 && e.x < i + w + 8 && e.y > j - 8 && e.y < j + h + 8)) bad += 1e5;
    if (bad < low) { low = bad; best = [i, j]; }
  }
  const [fx, fy] = best;
  for (const e of g.ents) if (e.kind === 'node' && e.tx >= fx && e.tx < fx + w && e.ty >= fy && e.ty < fy + h) { g.stand(e, false); e.dead = true; }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const k = M.idx(fx + x, fy + y); M.block[k] = 0; M.occ[k] = 0; M.terrain[k] = T_GRASS; }
  g.ents = g.ents.filter((e) => !e.dead); g.tick(1 / 30); return { g, fx, fy };
}
const troop = (g, x, y, mix, owner = 0) => { const out = []; let k = 0; for (const [t, n] of mix) for (let i = 0; i < n; i++) { out.push(g.addUnit(t, owner, x + (k % 6) * 1.1, y + Math.floor(k / 6) * 1.1)); k++; } return out; };
const run = (g, T, each) => { const end = g.time + T; while (g.time < end) { g.tick(1 / 30); g.events.length = 0; if (each && each()) return true; } return false; };
const block = (g, x, y, on = true) => g.map.setBlock(x, y, 1, 0, on);
// A bar right across the land at column x (from edge to edge of the map, so that nobody walks round it), with a way of `wide` tiles through it at row y.
function bar(g, fx, fy, x, y, kind, wide, deep) {
  const M = g.map, N = M.size;
  for (let j = 0; j < N; j++) for (let i = fx + x; i < fx + x + deep; i++) {
    if (!M.inside(i, j)) continue; const k = M.idx(i, j), way = j >= fy + y && j < fy + y + wide; const e = g.byId.get(M.occ[k]); if (e) { g.stand(e, false); e.dead = true; } M.block[k] = 0; M.occ[k] = 0;
    if (kind === 'gate') { if (j >= fy + y && j < fy + y + 4) M.terrain[k] = T_DIRT; else block(g, i, j); } else M.terrain[k] = way ? (kind === 'ford' ? T_FORD : T_DIRT) : T_WATER;
  }
  M.deep = null; g.ents = g.ents.filter((e) => !e.dead);
  if (kind === 'gate') { const b = g.addBuilding('gate_y', 0, fx + x, fy + y, true, true); return b; }
  return null;
}
const TROOPS = { 'sixty men': [['spearman', 24], ['swordsman', 16], ['archer', 20]], 'sixty with riders and elephants': [['spearman', 26], ['archer', 18], ['horseman', 10], ['elephant', 6]], 'cannon and elephants': [['cannon', 4], ['elephant', 6], ['spearman', 10]] };
const WAY = { gate: [2, 1], bridge: [2, 7], ford: [4, 4] };

// How long did somebody stand with an order to walk and not come on? The longest of all, in seconds. Two who lie nearly on one point count as pushed together.
function watch(units) {
  const at = new Map(); let worst = 0; return { step(g) { for (const u of units) { if (u.dead) continue; const s = at.get(u.id); if (!u.order || !s || Math.hypot(u.x - s.x, u.y - s.y) > 0.5) at.set(u.id, { x: u.x, y: u.y, t: g.time }); else worst = Math.max(worst, g.time - s.t); } return false; }, get worst() { return worst; } };
}
const pressed = (units) => { let n = 0; for (let i = 0; i < units.length; i++) for (let j = i + 1; j < units.length; j++) if (Math.hypot(units[i].x - units[j].x, units[i].y - units[j].y) < (units[i].def.radius + units[j].def.radius) * 0.5) n++; return n; };
function passes(kind, name, order) {
  const { g, fx, fy } = field(44, 24), [wide, deep] = WAY[kind], gate = bar(g, fx, fy, 20, 11, kind, wide, deep), units = troop(g, fx + 3, fy + 5, TROOPS[name]); run(g, 1);
  const goal = { x: fx + 34, y: fy + 12 }, w = watch(units), over = () => units.filter((u) => u.x > fx + 20 + deep).length;
  if (order === 'march') g.cmdMarch(units, goal.x, goal.y); else g.cmdMove(units, goal.x, goal.y, order === 'amove');
  const t0 = g.time; let through = 0; run(g, 150, () => { w.step(g); if (!through && over() === units.length) through = g.time - t0; return through && units.every((u) => !u.order); });
  const late = units.filter((u) => u.order).length; run(g, 5);
  check(over() === units.length && !late && w.worst < 8 && pressed(units) < 3, `${kind}, ${name}, ${order}: ${over()} of ${units.length} over in ${through.toFixed(0)} s, ${late} still on the way, longest halt ${w.worst.toFixed(1)} s, ${pressed(units)} pairs pressed together`); return gate;
}
for (const kind of ['gate', 'bridge', 'ford']) if (want(kind)) { console.log(`${kind}: a troop goes through, nobody stays behind`); for (const name in TROOPS) for (const order of ['move', 'amove', 'march']) passes(kind, name, order); }
if (want('both')) {
  console.log('both: two troops of one side meet in the way');
  for (const kind of ['gate', 'bridge', 'ford']) {
    const { g, fx, fy } = field(44, 24), [wide, deep] = WAY[kind]; bar(g, fx, fy, 20, 11, kind, wide, deep); const a = troop(g, fx + 8, fy + 9, [['spearman', 26], ['elephant', 2]]), b = troop(g, fx + 28, fy + 9, [['archer', 26], ['horseman', 4]]), w = watch([...a, ...b]); run(g, 1);
    g.cmdMove(a, fx + 34, fy + 12, false); g.cmdMove(b, fx + 8, fy + 12, false); const end = run(g, 120, () => { w.step(g); return [...a, ...b].every((u) => !u.order); }), n = a.filter((u) => u.x > fx + 20 + deep).length + b.filter((u) => u.x < fx + 20).length;
    check(end && n === a.length + b.length && w.worst < 8, `${kind}: ${n} of ${a.length + b.length} are on the other side, longest halt ${w.worst.toFixed(1)} s`);
  }
}
if (want('held')) {
  console.log('held: some of ours stand idle in the way itself');
  for (const kind of ['gate', 'bridge', 'ford']) for (const type of ['spearman', 'elephant']) {
    const { g, fx, fy } = field(44, 24), [wide, deep] = WAY[kind]; bar(g, fx, fy, 20, 11, kind, wide, deep); const y0 = fy + 11 + (kind === 'gate' ? 1 : 0), n0 = type === 'elephant' ? 1 : 4, idle = []; for (let k = 0; k < n0; k++) idle.push(g.addUnit(type, 0, fx + 20.5 + (k >> 1), y0 + 0.5 + (k % 2) * 0.9)); const units = troop(g, fx + 6, fy + 8, TROOPS['sixty with riders and elephants']), w = watch(units); run(g, 1);
    g.cmdMove(units, fx + 34, fy + 12, false); const end = run(g, 150, () => { w.step(g); return units.every((u) => !u.order); }), n = units.filter((u) => u.x > fx + 20 + deep).length;
    check(end && n === units.length && w.worst < 8, `${kind} with ${n0} ${type} in it: ${n} of ${units.length} over, longest halt ${w.worst.toFixed(1)} s`);
  }
}
const ring = (g, x, y, r) => { for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (Math.max(Math.abs(i), Math.abs(j)) === r) block(g, x + i, y + j); }; // rock all round a place
if (want('spot')) {
  console.log('spot: sixty are sent into the gate, onto the bridge, into the ford');
  for (const kind of ['gate', 'bridge', 'ford']) {
    const { g, fx, fy } = field(44, 24), [wide, deep] = WAY[kind]; bar(g, fx, fy, 20, 11, kind, wide, deep); const units = troop(g, fx + 4, fy + 6, TROOPS['sixty with riders and elephants']), w = watch(units); run(g, 1); g.cmdMove(units, fx + 20 + deep / 2, fy + 12, false);
    const end = run(g, 60, () => { w.step(g); return units.every((u) => !u.order); }); check(end && w.worst < 8 && pressed(units) < 4, `${kind}: ${units.filter((u) => u.order).length} still walk after ${g.time.toFixed(0)} s, longest halt ${w.worst.toFixed(1)} s, ${pressed(units)} pairs pressed together`);
  }
}
if (want('rock')) {
  console.log('rock: the one he goes for is shut in; another can be reached');
  for (const [name, give] of [['on the march', (g, u, a) => g.cmdMove([u], a.x, a.y, true)], ['told to go for him', (g, u, a) => g.cmdAttack([u], a)]]) for (const owner of [0, 1]) {
    const { g, fx, fy } = field(40, 24), a = g.addUnit('spearman', 1 - owner, fx + 20.5, fy + 12.5); ring(g, fx + 20, fy + 12, 2); const b = g.addUnit('spearman', 1 - owner, fx + 24.5, fy + 12.5); a.firm = b.firm = 1; b.hp = 5; const u = g.addUnit('swordsman', owner, fx + 14.5, fy + 12.5); run(g, 0.2); give(g, u, a);
    const end = run(g, 40, () => b.dead); check(end && !a.dead, `${owner ? 'an enemy' : 'one of ours'}, ${name}: the other one is ${b.dead ? `beaten after ${g.time.toFixed(0)} s` : 'never reached'}`);
  }
}
if (want('pocket')) {
  console.log('pocket: he is shut in, a step from the enemy: he stands quietly, and goes as soon as there is a way');
  const { g, fx, fy } = field(40, 24), u = g.addUnit('swordsman', 0, fx + 20.5, fy + 12.5), a = g.addUnit('spearman', 1, fx + 23.5, fy + 12.5); a.firm = 1; ring(g, fx + 20, fy + 12, 1); let n = 0; const f = g.map.findPath; g.map.findPath = function (...q) { n++; return f.apply(this, q); }; run(g, 1); g.cmdMove([u], a.x + 3, a.y, true);
  run(g, 14); n = 0; let walks = 0; run(g, 30, () => { if (u.anim === 'walk') walks++; }); check(walks < 90 && n < 60, `he walks on the spot ${(walks / 30).toFixed(1)} of 30 s and looks for a way ${n} times`);
  g.map.setBlock(fx + 19, fy + 12, 1, 0, false); g.cmdMove([u], a.x + 3, a.y, true); check(run(g, 40, () => a.hp < a.maxHp || a.dead), 'the way is open: he is at the enemy');
}
if (want('wall')) {
  console.log('wall: a wall that the battle has taken out of the fight (fled) is no target; an ordinary one is broken through');
  for (const spared of [true, false]) {
    const { g, fx, fy } = field(40, 24); bar(g, fx, fy, 20, 11, 'gate', 1, 1); for (const e of g.ents) if (e.type === 'gate_y') { g.stand(e, false); e.dead = true; } g.ents = g.ents.filter((e) => !e.dead);
    const W = []; for (let k = 0; k < 4; k++) { g.map.block[g.map.idx(fx + 20, fy + 11 + k)] = 0; const b = g.addBuilding('wall', 0, fx + 20, fy + 11 + k, true); b.hp = 40; if (spared) b.fled = true; W.push(b); } const units = troop(g, fx + 12, fy + 10, [['swordsman', 6]], 1); run(g, 0.2); let turns = 0; const was = new Map();
    g.cmdMove(units, fx + 30, fy + 12, true); run(g, 60, () => { for (const u of units) { const t = u.order && u.order.t; if (was.get(u) !== t) turns++; was.set(u, t); } return units.every((u) => u.x > fx + 21); });
    if (spared) check(turns < 150 && W.every((b) => b.hp === 40), `spared: nobody strikes it, ${turns} changes of mind among six in a minute`); else check(units.every((u) => u.x > fx + 21), `ordinary: ${units.filter((u) => u.x > fx + 21).length} of 6 are through after ${g.time.toFixed(0)} s`);
  }
}
if (want('corner')) {
  console.log('corner: a place a hair behind the tip of a corner');
  const { g, fx, fy } = field(30, 20), u = g.addUnit('archer', 0, fx + 9.986, fy + 10.054); block(g, fx + 9, fy + 9); u.order = { t: 'move', x: fx + 10.011, y: fy + 9.876, look: 6 }; check(run(g, 5, () => !u.order), u.order ? 'he walks on the spot for ever' : 'he stands there');
}
if (want('save')) {
  console.log('save: saved in the middle of it, the game goes on in the same way');
  const { g, fx, fy } = field(40, 24), a = g.addUnit('spearman', 1, fx + 20.5, fy + 12.5); ring(g, fx + 20, fy + 12, 2); const b = g.addUnit('spearman', 1, fx + 24.5, fy + 12.5); a.firm = b.firm = 1; const units = troop(g, fx + 8, fy + 10, [['swordsman', 5]]); run(g, 0.2); g.cmdAttack(units, a); run(g, 7);
  const s = JSON.stringify({ ...JSON.parse(freeze(g, null)), luck: 5 }), p = thaw(s).game, q = thaw(s).game; run(p, 20); run(q, 20); const look = (h) => JSON.stringify(h.ents.filter((e) => e.kind === 'unit').map((e) => [e.id, Math.round(e.x * 1000), Math.round(e.y * 1000), Math.round(e.hp), e.order && e.order.t])); check(look(p) === look(q) && units.length === 5, 'two games from one save stay the same'); check(p.ents.every((e) => e.id !== b.id) || p.byId.get(b.id).hp < b.maxHp, 'and they have gone for the one who can be reached');
}
if (want('cost')) {
  console.log('cost: three hundred people, milliseconds for one step');
  for (const [name, set] of [['march', (g, fx, fy, A, B) => { g.cmdMove(A, fx + 60, fy + 20, false); g.cmdMove(B, fx + 6, fy + 20, false); }], ['fight', (g, fx, fy, A, B) => { g.cmdMove(A, fx + 60, fy + 20, true); g.cmdMove(B, fx + 6, fy + 20, true); }], ['all shut out', (g, fx, fy, A, B) => { bar(g, fx, fy, 34, -50, 'river', 0, 3); g.cmdMove(A, fx + 60, fy + 20, true); g.cmdMove(B, fx + 6, fy + 20, true); }]]) {
    const { g, fx, fy } = field(70, 40), A = troop(g, fx + 4, fy + 6, [['spearman', 90], ['archer', 60]]), B = troop(g, fx + 56, fy + 6, [['swordsman', 100], ['horseman', 50]], 1); run(g, 1); set(g, fx, fy, A, B); const t = []; run(g, 30, () => { const a = performance.now(); g.tick(1 / 30); t.push(performance.now() - a); }); t.sort((a, b) => a - b);
    console.log(`       ${name}: ${(t.reduce((a, b) => a + b, 0) / t.length).toFixed(2)} on average, ${t[Math.floor(t.length * 0.99)].toFixed(1)} at most in 99 of 100, ${t.at(-1).toFixed(1)} the longest`);
  }
}
console.log(faults ? `${faults} faults` : 'all well'); process.exit(faults ? 1 : 0);
