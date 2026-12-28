// node tools/tests/orders.mjs [part ...]: the orders of js/orders.js. Parts: shapes open front charge woods gate hole boats guard patrol wait ranks pace stays save quiet. Without a part: all, one after the other.
// Leaves with an error if anything fails. Each part builds its own small field in an open match, so that no battle has to be fetched.
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { freeze, thaw } from '../../js/save.js'; import { T_WATER, T_GRASS } from '../../js/map.js';
import { shape, gapOf, FORMS, placesAt, wardsOf } from '../../js/orders.js'; import { points } from '../../js/boats.js';

const parts = process.argv.slice(2), want = (p) => !parts.length || parts.includes(p); let faults = 0;
const check = (ok, what) => { if (!ok) { faults++; console.log('  FAULT ' + what); } return ok; };
const MIX = [['spearman', 20], ['swordsman', 12], ['archer', 14], ['horseman', 8], ['elephant', 3], ['villager', 3]]; // sixty of six kinds
const KINDS = Object.keys(FORMS);

// A game with a bare field of w by h tiles; gives the game and the corner of the field.
function fieldGame(w, h, seed = 1) {
  const g = new Game({ seed, size: 128, herds: false }), N = g.map.size; let best = null, low = 1e9; for (const m of g.ents.filter((e) => e.type === 'mill' || e.def.inn)) g.kill(m); g.ents = g.ents.filter((e) => !e.dead); // its fields were measured before there was a mill
  for (let j = 4; j < N - h - 4; j += 3) for (let i = 4; i < N - w - 4; i += 3) {
    let bad = 0;
    for (let y = 0; y < h && bad < 1e6; y++) for (let x = 0; x < w; x++) { if (!g.map.inside(i + x, j + y) || g.map.terrain[g.map.idx(i + x, j + y)] === T_WATER) { bad = 1e6; break; } if (!g.map.passable(i + x, j + y, 0)) bad++; }
    if (g.ents.some((e) => e.kind === 'building' && e.x > i - 8 && e.x < i + w + 8 && e.y > j - 8 && e.y < j + h + 8)) bad += 1e5;
    if (bad < low) { low = bad; best = [i, j]; }
  }
  for (const e of g.ents) if (e.kind === 'node' && e.tx >= best[0] && e.tx < best[0] + w && e.ty >= best[1] && e.ty < best[1] + h) { g.stand(e, false); e.dead = true; }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const k = g.map.idx(best[0] + x, best[1] + y); g.map.block[k] = 0; g.map.occ[k] = 0; }
  g.tick(1 / 30);
  return { g, fx: best[0], fy: best[1] };
}
const troop = (g, x, y, mix = MIX, owner = 0) => { const out = []; let k = 0; for (const [t, n] of mix) for (let i = 0; i < n; i++) { out.push(g.addUnit(t, owner, x + (k % 8) * 0.9, y + Math.floor(k / 8) * 0.9)); k++; } return out; };
const run = (g, T, each) => { const end = g.time + T; while (g.time < end) { g.tick(1 / 30); g.events.length = 0; if (each && each() === true) return true; } return false; };
const body = (g) => Object.values((g.vyuhas && g.vyuhas.list) || {})[0];
const slotOf = (b, u) => { const [a, d] = b.slots[u.id]; return { x: b.x - Math.cos(b.ang) * d - Math.sin(b.ang) * a, y: b.y - Math.sin(b.ang) * d + Math.cos(b.ang) * a }; };
const apart = (g, units, part = 0.8) => { let n = 0; for (let i = 0; i < units.length; i++) for (let j = i + 1; j < units.length; j++) if (Math.hypot(units[i].x - units[j].x, units[i].y - units[j].y) < (gapOf(units[i]) + gapOf(units[j])) / 2 * part) n++; return n; };

if (want('shapes')) {
  console.log('shapes: every place is one man\'s alone');
  const g = new Game({ seed: 2, size: 100, herds: false });
  const troops = { sixty: MIX, eighty: [['spearman', 40], ['archer', 30], ['swordsman', 10]], riders: [['horseman', 12]], beasts: [['elephant', 6], ['horseman', 4]], led: [['spearman', 9], ['archer', 4], ['porus', 1]], two: [['spearman', 2]], guns: [['cannon', 3], ['matchlockman', 10], ['spearman', 8]] };
  for (const [name, mix] of Object.entries(troops)) {
    const units = troop(g, 50, 50, mix);
    for (const kind of KINDS) for (const wide of [0, 9]) {
      const sh = shape(units, kind, wide), P = [...sh.slots]; let close = 0;
      for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) if (Math.hypot(P[i][1][0] - P[j][1][0], P[i][1][1] - P[j][1][1]) < (gapOf(P[i][0]) + gapOf(P[j][0])) / 2 * 0.93) close++;
      check(P.length === units.length && !close, `${name} in ${kind}${wide ? ' of breadth 9' : ''}: ${P.length} places for ${units.length}, ${close} pairs too close`);
      check(sh.half < 20 && sh.deep < 45, `${name} in ${kind}: ${(sh.half * 2).toFixed(1)} broad, ${sh.deep.toFixed(1)} deep`);
    }
    const p = [...shape(units, 'line', 0).slots].find(([u]) => u.def.hero);
    if (p) check(p[1][1] > -shape(units, 'line', 0).deep / 2 + 0.5, `${name}: the leader stands in the first rank of the line`);
    for (const u of units) { u.dead = true; }
  }
}

if (want('open')) {
  console.log('open land: forty tiles, arrival together, places kept');
  for (const kind of KINDS) {
    const { g, fx, fy } = fieldGame(64, 30), units = troop(g, fx + 4, fy + 11);
    g.cmdForm(units, kind); run(g, 14);
    check(units.every((u) => !u.order), `${kind}: formed on the spot in 14 s (${units.filter((u) => u.order).length} still on the way)`);
    check(!apart(g, units), `${kind}: ${apart(g, units)} pairs stand in each other's place after forming`);
    const t0 = g.time; let first = 0, last = 0, worst = 0, seen = 0, off = 0;
    g.cmdMarch(units, fx + 50, fy + 15);
    run(g, 90, () => {
      const b = body(g), n = units.filter((u) => !u.order).length; if (n && !first) first = g.time; if (n === units.length) { last = g.time; return true; }
      if (b && b.s > 6 && !b.done && b.mode === 'form' && Math.round(g.time * 30) % 15 === 0) for (const u of units) { const p = slotOf(b, u), d = Math.hypot(u.x - p.x, u.y - p.y); seen++; if (d > 0.5) off++; if (d > worst) worst = d; }
      return false;
    });
    run(g, 0.1); const xs = units.map((u) => u.x), ys = units.map((u) => u.y), moved = Math.hypot((Math.min(...xs) + Math.max(...xs)) / 2 - fx - 50, (Math.min(...ys) + Math.max(...ys)) / 2 - fy - 15);
    console.log(`  ${kind}: ${(last - t0).toFixed(1)} s, first to last ${(last - first).toFixed(2)} s, farthest from a place on the march ${worst.toFixed(2)} tiles (${off} of ${seen} looks beyond half a tile), middle ${moved.toFixed(1)} from the goal`);
    check(last > 0, `${kind}: all arrive within 90 s`); check(last - first <= 2, `${kind}: they arrive together (${(last - first).toFixed(1)} s apart)`);
    check(worst <= 0.5, `${kind}: places kept within half a tile on the march (${worst.toFixed(2)})`); check(moved < 2.5, `${kind}: the middle of the troop is at the goal`);
    check(!apart(g, units), `${kind}: nobody in another's place at the goal (${apart(g, units)})`); check(units.every((u) => g.map.passableAt(u.x, u.y, 0)), `${kind}: everybody on free ground`);
    check(!g.vyuhas || !Object.keys(g.vyuhas.list).length, `${kind}: the body is gone when the march is over`);
  }
}

if (want('front')) {
  console.log('front: drawn with the right button, they stand where the dots were and look that way');
  const { g, fx, fy } = fieldGame(64, 30), units = troop(g, fx + 30, fy + 11), men = units.filter((u) => u.type !== 'villager');
  g.cmdForm(units, 'line'); run(g, 12);
  for (const [look, wide, X, Y] of [[-Math.PI / 2, 8, fx + 16, fy + 14], [0, 16, fx + 30, fy + 14], [Math.PI * 0.75, 5, fx + 44, fy + 12]]) {
    const dots = placesAt(g, units, 'line', X, Y, look, wide), t0 = g.time;
    g.cmdMarch(units, X, Y, { look, wide, kind: 'line' });
    check(run(g, 90, () => units.every((u) => !u.order)), 'they arrive within 90 s');
    let off = 0; for (const [u, p] of dots) { let d = 99; for (const v of units) if (v.type === u.type) d = Math.min(d, Math.hypot(p.x - v.x, p.y - v.y)); off = Math.max(off, d); }
    const dir = ((Math.round(look / (Math.PI / 4)) % 8) + 8) % 8, facing = men.filter((u) => u.dir === dir).length;
    console.log(`  breadth ${wide}: ${(g.time - t0).toFixed(1)} s, farthest dot from a man of its kind ${off.toFixed(2)}, ${facing} of ${men.length} look the way that was drawn`);
    check(off < 0.6, `breadth ${wide}: a man of the right kind on every dot (${off.toFixed(2)})`); check(facing === men.length, `breadth ${wide}: all look the way that was drawn`); check(!apart(g, units), `breadth ${wide}: places free`);
  }
}

if (want('charge')) {
  console.log('charge: on an attack-move they keep their ranks until the first of them touches the enemy');
  for (const kind of ['line', 'wedge']) {
    const { g, fx, fy } = fieldGame(64, 30), units = troop(g, fx + 4, fy + 11, MIX.filter((m) => m[0] !== 'villager')), foes = troop(g, fx + 40, fy + 10, [['spearman', 16], ['archer', 6]], 1);
    g.cmdStance(foes, 'hold'); g.cmdForm(units, kind); run(g, 12);
    g.cmdMarch(units, fx + 44, fy + 13, { amove: true });
    let off = 0, met = 0, seen = 0;
    run(g, 60, () => { const b = body(g); if (!b) return true; if (units.some((u) => u.order && u.order.t === 'attack')) { met = g.time; return true; } if (g.time % 0.5 < 0.04 && b.s > 3) { seen++; for (const u of units) { const p = slotOf(b, u); off = Math.max(off, Math.hypot(p.x - u.x, p.y - u.y)); } } return false; });
    const first = units.reduce((m, u) => Math.min(m, foes.reduce((n, f) => Math.min(n, Math.hypot(f.x - u.x, f.y - u.y)), 99)), 99);
    console.log(`  ${kind}: farthest from his place before the first blow ${off.toFixed(2)} (looked ${seen} times); the nearest enemy was then ${first.toFixed(1)} tiles away`);
    check(met > 0, `${kind}: they met the enemy`); check(seen > 8 && off < 0.75, `${kind}: ranks kept until then (${off.toFixed(2)})`); check(first < 8, `${kind}: nobody ran ahead from afar (${first.toFixed(1)})`);
    run(g, 90, () => foes.every((f) => f.dead)); const left = units.filter((u) => !u.dead);
    check(foes.every((f) => f.dead), `${kind}: the enemy is beaten (${foes.filter((f) => !f.dead).length} left)`);
    check(run(g, 60, () => left.every((u) => !u.order)), `${kind}: afterwards they go on to the place and stand (${left.filter((u) => u.order).length} still busy)`);
    const c = left.reduce((a, u) => [a[0] + u.x / left.length, a[1] + u.y / left.length], [0, 0]); check(Math.hypot(c[0] - fx - 44, c[1] - fy - 13) < 4, `${kind}: they stand at the place given (${(c[0] - fx).toFixed(1)}, ${(c[1] - fy).toFixed(1)})`);
  }
}

if (want('woods')) {
  console.log('woods: sent to a place among trees they do not grind: there within the time of open land and half as much again, and they stand still');
  for (const kind of ['wedge', 'line', 'ring']) {
    const times = [];
    for (const trees of [false, true]) {
      const { g, fx, fy } = fieldGame(64, 30), units = troop(g, fx + 4, fy + 11), X = fx + 46, Y = fy + 14; let n = 0;
      if (trees) for (let y = fy + 3; y < fy + 27; y++) for (let x = fx + 36; x < fx + 60; x++) if (((x * 7 + y * 13 + ((x * y) % 5)) % 9 < 3) && !(x === X && y === Y)) { g.addNode('tree', x, y); n++; }
      g.cmdForm(units, kind); run(g, 12);
      const t0 = g.time; g.cmdMarch(units, X + 0.5, Y + 0.5);
      const done = run(g, 200, () => units.every((u) => !u.order)); times.push(g.time - t0);
      if (!trees) continue;
      const c = units.reduce((a, u) => [a[0] + u.x / units.length, a[1] + u.y / units.length], [0, 0]), bad = units.filter((u) => !g.map.passableAt(u.x, u.y, 0)).length;
      const was = units.map((u) => [u.x, u.y]); run(g, 6); const moved = units.filter((u, k) => Math.hypot(u.x - was[k][0], u.y - was[k][1]) > 0.3).length, how = units.map((u, k) => [u.type, Math.hypot(u.x - was[k][0], u.y - was[k][1]).toFixed(1), u.order && u.order.t]).filter((q) => q[1] > 0.3).join(' '), far = Math.max(...units.map((u) => Math.hypot(u.x - X, u.y - Y)));
      console.log(`  ${kind}: open land ${times[0].toFixed(1)} s, among ${n} trees ${times[1].toFixed(1)} s; middle ${Math.hypot(c[0] - X, c[1] - Y).toFixed(1)} from the place, farthest man ${far.toFixed(1)}, too close ${apart(g, units, 0.45)}`);
      check(done, `${kind}: all stand within 200 s (${units.filter((u) => u.order).length} still busy)`); check(times[1] <= times[0] * 1.5, `${kind}: within the open-land time and half as much again (${times[1].toFixed(1)} against ${times[0].toFixed(1)})`);
      check(!bad, `${kind}: nobody stands in a tree (${bad})`); check(!moved, `${kind}: they stand still afterwards (${moved} moved: ${how})`); check(Math.hypot(c[0] - X, c[1] - Y) < 5 && far < 12, `${kind}: they are at the place, and nobody was left behind (${far.toFixed(1)})`); check(apart(g, units, 0.45) < 4, `${kind}: hardly anybody in another's place (${apart(g, units, 0.45)})`);
    }
  }
  for (const kind of ['line', 'wedge']) { // a very thick wood, four tiles in nine full: it may take its time, but everybody comes to the place that was found for him
    const { g, fx, fy } = fieldGame(64, 30), units = troop(g, fx + 4, fy + 11), X = fx + 46, Y = fy + 14, own = new Map(); let n = 0;
    for (let y = fy + 3; y < fy + 27; y++) for (let x = fx + 36; x < fx + 60; x++) if (((x * 7 + y * 13 + ((x * y + 3) % 5) + 3) % 9 < 4) && !(x === X && y === Y)) { g.addNode('tree', x, y); n++; }
    g.cmdForm(units, kind); run(g, 12); const t0 = g.time; g.cmdMarch(units, X + 0.5, Y + 0.5);
    const done = run(g, 120, () => { const b = body(g); if (b && b.end) for (const id in b.end) own.set(+id, b.end[id]); return units.every((u) => !u.order); }), off = units.map((u) => { const p = own.get(u.id); return p ? Math.hypot(p[0] - u.x, p[1] - u.y) : 99; });
    console.log(`  ${kind} in a thick wood of ${n} trees: ${(g.time - t0).toFixed(1)} s, farthest from his own place ${Math.max(...off).toFixed(1)} tiles`); check(done, `${kind}: all stand (${units.filter((u) => u.order).length} busy)`); check(Math.max(...off) < 1.5, `${kind}: nobody was left behind in the thick wood`);
  }
}

if (want('gate')) {
  console.log('gate: sixty through a gate two tiles wide, no jam');
  for (const kind of KINDS) {
    const { g, fx, fy } = fieldGame(64, 30), units = troop(g, fx + 4, fy + 11), X = fx + 26, Y = fy + 12;
    for (let y = fy - 16; y < fy + 46; y++) if ((y < Y || y >= Y + 4) && g.map.inside(X, y) && g.map.passable(X, y)) g.addBuilding('wall', 0, X, y, true);
    g.addBuilding('gate_y', 0, X, Y, true);
    g.cmdForm(units, kind); run(g, 12);
    const t0 = g.time, through = new Set(); let offDoor = 0, filed = 0, still = 0, was = new Map();
    g.cmdMarch(units, fx + 48, fy + 14);
    const done = run(g, 130, () => { const b = body(g); if (b && b.mode === 'file') filed++; for (const u of units) if (Math.floor(u.x) === X) { through.add(u.id); if (u.y < Y + 1 || u.y >= Y + 3) offDoor++; } return units.every((u) => !u.order); });
    console.log(`  ${kind}: ${(g.time - t0).toFixed(1)} s, ${through.size} through the door, in column for ${(filed / 30).toFixed(0)} s`);
    check(done, `${kind}: through the gate and formed within 130 s (${units.filter((u) => u.order).length} still on the way)`); check(through.size === units.length && !offDoor, `${kind}: everybody went through the door`);
    check(kind === 'column' || filed > 0, `${kind}: it fell into column by itself`); check(units.every((u) => u.x > X + 1), `${kind}: everybody is beyond the wall`); check(!apart(g, units), `${kind}: places free behind the gate (${apart(g, units)})`);
  }
}

if (want('boats')) {
  console.log('boats: in formation over open water, through a strait, to a crowded bank, into battle, on patrol and as an escort');
  const FLEET = [['bachari', 6], ['galbat', 4], ['rivghurab', 2]];
  const sea = (w, h, strait) => { // open water of w by h tiles with a bank of three tiles all round; strait: a dam across it with an opening so many tiles wide
    const f = fieldGame(w + 6, h + 6), m = f.g.map; for (let y = 3; y < h + 3; y++) for (let x = 3; x < w + 3; x++) m.terrain[m.idx(f.fx + x, f.fy + y)] = strait && x > w * 0.5 && x < w * 0.5 + 4 && Math.abs(y - (h / 2 + 3)) > strait / 2 ? T_GRASS : T_WATER;
    m.deep = null; return { ...f, fx: f.fx + 3, fy: f.fy + 3 };
  };
  const fleet = (g, x, y, mix = FLEET, owner = 0, peace = true) => { const out = []; let k = 0; for (const [t, n] of mix) for (let i = 0; i < n; i++, k++) { const u = g.addUnit(t, owner, 0, 0); u.x = x + (k % 2) * 8.5; u.y = y + Math.floor(k / 2) * 3; u.dir = 0; if (peace) u.scanT = 1e9; out.push(u); } return out; };
  const touch = (us) => { let n = 0; for (let i = 0; i < us.length; i++) for (let j = i + 1; j < us.length; j++) if (Math.hypot(us[i].x - us[j].x, us[i].y - us[j].y) < 8 && points(us[i]).some((p) => points(us[j]).some((q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < (us[i].def.beam + us[j].def.beam) * 0.4))) n++; return n; };
  const dry = (g, us) => us.filter((u) => g.map.dry(u.x, u.y)).length;
  for (const kind of KINDS) for (const strait of kind === 'line' || kind === 'loose' ? [0, 9] : [0]) {
    const { g, fx, fy } = sea(66, 32, strait), us = fleet(g, fx + 10, fy + 8, kind === 'column' ? [['bachari', 3], ['galbat', 2], ['rivghurab', 1]] : FLEET); let land = 0, close = 0, n = 0, off = 0, seen = 0, back = 0; const was = new Map();
    g.cmdForm(us, kind); const formed = run(g, 60, () => { land += dry(g, us); return us.every((u) => !u.order); }), t1 = g.time; run(g, 1);
    const X = fx + 50, Y = fy + 16, t0 = g.time; g.cmdMarch(us, X, Y); let filed = 0;
    const done = run(g, 150, () => { land += dry(g, us); n++; const b = body(g); if (b && b.mode === 'apart') filed++; if (n % 15 === 0) { close += touch(us); if (b && !b.done && b.mode === 'form' && b.s > b.len[b.len.length - 1] * 0.6) for (const u of us) { const p = slotOf(b, u), d = Math.hypot(p.x - u.x, p.y - u.y); seen++; if (d > 2.5) off++; } } for (const u of us) { if (was.has(u) && was.get(u) !== u.dir) back++; was.set(u, u.dir); } return us.every((u) => !u.order); });
    const t2 = g.time - t0; run(g, 6); const c = us.reduce((a, u) => [a[0] + u.x / us.length, a[1] + u.y / us.length], [0, 0]), far = Math.hypot(c[0] - X, c[1] - Y), look = us.filter((u) => u.dir === us[0].dir).length, last = Math.max(...us.map((u) => Math.hypot(u.x - X, u.y - Y)));
    console.log(`  ${kind}${strait ? ' through a strait of ' + strait + ' tiles' : ''}: formed in ${(t1).toFixed(0)} s; ${t2.toFixed(0)} s for the way; ${off} of ${seen} looks more than 2.5 tiles from the place in the second half; touching ${close}; turns of a bow ${(back / us.length).toFixed(1)} a boat; middle ${far.toFixed(1)} from the goal, farthest ${last.toFixed(1)}; ${look} of ${us.length} look one way`);
    check(formed, `${kind}: formed within 60 s (${us.filter((u) => u.order).length} busy)`); check(done, `${kind}: arrived within 150 s (${us.filter((u) => u.order).length} busy)`); check(!land, `${kind}: no boat on land (${land})`); check(!touch(us), `${kind}: no two lie on each other at the end (${touch(us)})`);
    check(far < 4 && last < 24, `${kind}: they are at the place`); check(strait || off <= seen * 0.12, `${kind}: they keep their places on the way (${off} of ${seen})`); check(look >= us.length - 1, `${kind}: they look one way (${look})`); if (strait) check(filed > 0, `${kind}: they go through the strait one by one`);
  }
  { // a front drawn close to the bank; and men and boats chosen together
    const { g, fx, fy } = sea(64, 30, 0), us = fleet(g, fx + 5, fy + 7), men = troop(g, fx + 20, fy - 2, [['spearman', 1]]); g.cmdForm(us, 'line'); g.cmdMarch(us, fx + 40, fy + 3, { look: 0, wide: 20 }); const done = run(g, 120, () => us.every((u) => !u.order));
    check(done && !dry(g, us) && !touch(us), `close to the bank they lie in the water and not on each other (${us.filter((u) => u.order).length} busy, ${dry(g, us)} on land, ${touch(us)} touching)`); check(placesAt(g, [...us, ...men], 'line', fx + 30, fy + 10, 0, 0).size >= us.length, 'dots for boats and men together');
  }
  { // into battle, and with the guns of the enemy silent again they go on
    const { g, fx, fy } = sea(64, 30, 0), us = fleet(g, fx + 5, fy + 7, FLEET, 0, false), foes = fleet(g, fx + 38, fy + 10, [['kosa', 5]], 1, false); for (const f of foes) f.dir = 4;
    g.cmdForm(us, 'line'); run(g, 30); g.cmdMarch(us, fx + 50, fy + 15, { amove: true }); run(g, 150, () => foes.every((f) => f.dead)); let left = us.filter((u) => !u.dead);
    check(foes.every((f) => f.dead) && left.length > 5, `the enemy's boats are beaten (${foes.filter((f) => !f.dead).length} left, ${left.length} of ours)`); const done = run(g, 100, () => left.every((u) => u.dead || !u.order)); left = left.filter((u) => !u.dead); const c = left.reduce((s, u) => s + u.x / left.length, 0); // a ball that was still in the air can sink one more
    console.log(`  battle: ${left.length} of ${us.length} left, then on to the place: ${(c - fx).toFixed(1)} of 50`); check(done && Math.abs(c - fx - 50) < 6, `and they go on to the place (${left.filter((u) => u.order).length} busy, ${(c - fx).toFixed(1)})`); check(!dry(g, left), 'nobody on land');
  }
  { // patrol in a column; an escort for a great ship; saved half way
    const { g, fx, fy } = sea(64, 30, 0), us = fleet(g, fx + 8, fy + 3, [['bachari', 4]]), ship = g.addUnit('rivghurab', 0, 0, 0), few = fleet(g, fx + 6, fy + 16, [['galbat', 3]]); ship.x = fx + 10; ship.y = fy + 22;
    g.cmdForm(us, 'column'); run(g, 20); g.cmdPatrol(us, [{ x: fx + 45, y: fy + 5 }]); g.cmdGuard(few, ship); run(g, 12); const far = () => Math.max(...few.map((u) => Math.hypot(u.x - ship.x, u.y - ship.y)));
    check(far() < 9, `the escort lies round the ship (${far().toFixed(1)})`); g.cmdMove([ship], fx + 50, fy + 22); let worst = 0, turns = 0, side = 0; const mid = () => us.reduce((s, u) => s + u.x, 0) / us.length - fx;
    run(g, 90, () => { worst = Math.max(worst, far()); const m = mid(); if (!side && m > 38) { side = 1; turns++; } else if (side && m < 18) { side = 0; turns++; } }); console.log(`  escort: at most ${worst.toFixed(1)} tiles from the ship on its way, ${far().toFixed(1)} at the end; the patrol turned ${turns} times`);
    check(worst < 13 && far() < 9, 'the escort goes with it'); check(turns >= 2, `the patrol goes to and fro (${turns})`); check(!touch([...few, ship]), 'nobody lies on the ship');
    const h = thaw(freeze(g, null)).game; turns = 0; h.map.terrain.set(g.map.terrain); h.map.deep = null; for (const u of [...us, ship, ...few]) { const v = h.byId.get(u.id); v.x = u.x; v.y = u.y; v.path = null; } const vs = us.map((u) => h.byId.get(u.id)); let lo = 99, hi = 0; run(h, 70, () => { const m = vs.reduce((s, u) => s + u.x, 0) / 4 - fx; lo = Math.min(lo, m); hi = Math.max(hi, m); }); check(hi - lo > 12, `the loaded patrol goes on (${lo.toFixed(0)} to ${hi.toFixed(0)})`);
  }
}

if (want('hole')) {
  console.log('a man pushed into a hole of one tile between trees comes out again');
  const { g, fx, fy } = fieldGame(30, 20), hx = fx + 6, hy = fy + 9; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { g.map.setBlock(hx + a, hy + b, 1, 1, true); check(!g.map.passable(hx + a, hy + b, 0), 'the side is shut'); }
  const [chief] = troop(g, fx + 20, fy + 10, [['elephant', 1]]), men = [0.3, 0.5, 0.7].map((q) => g.addUnit('spearman', 0, hx + q, hy + q)); g.cmdGuard(men, chief); run(g, 25);
  const far = Math.max(...men.map((u) => Math.hypot(u.x - chief.x, u.y - chief.y))); check(far < 4.2, `all stand with the elephant (${far.toFixed(1)} tiles)`);
}
if (want('guard')) {
  console.log('guard: they go with their charge, strike who strikes it, and come back');
  const { g, fx, fy } = fieldGame(60, 30), chief = g.addUnit('porus', 0, fx + 8, fy + 15), men = troop(g, fx + 5, fy + 10, [['spearman', 8], ['archer', 4]]);
  g.cmdGuard(men, chief); run(g, 6);
  const far = () => Math.max(...men.filter((u) => !u.dead).map((u) => Math.hypot(u.x - chief.x, u.y - chief.y)));
  check(far() < 4.2 && men.every((u) => u.order && u.order.t === 'guard'), `the guards stand round him (${far().toFixed(1)} tiles)`); check(chief.warded && wardsOf(g, men)[0] === chief, 'the mark knows whom they guard');
  g.cmdMove([chief], fx + 34, fy + 15); let worst = 0; run(g, 30, () => { worst = Math.max(worst, far()); return !chief.order; }); run(g, 3);
  console.log(`  on a march of 26 tiles the farthest guard was ${worst.toFixed(1)} tiles away, at the end ${far().toFixed(1)}`);
  check(far() < 4.2, `they went with him (${far().toFixed(1)})`); check(worst < 9, `nobody was left behind on the way (${worst.toFixed(1)})`);
  const foes = troop(g, fx + 46, fy + 14, [['spearman', 5]], 1); for (const f of foes) g.cmdAttack([f], chief);
  let fought = false; run(g, 40, () => { if (men.some((u) => u.order && u.order.t === 'attack')) fought = true; return foes.every((f) => f.dead); });
  check(fought, 'they fought for him'); check(foes.every((f) => f.dead), 'the attackers fell'); check(!chief.dead, 'he lives');
  run(g, 8); check(men.filter((u) => !u.dead).every((u) => u.order && u.order.t === 'guard') && far() < 4.2, `after the fight they are back with him (${far().toFixed(1)})`);
  const runner = g.addUnit('horseman', 1, fx + 50, fy + 15); runner.hp = runner.maxHp = 9999; g.cmdMove([runner], fx + 40, fy + 15); run(g, 6); g.cmdMove([runner], fx + 58, fy + 28); // one who shows himself and rides off
  let out = 0; run(g, 14, () => { out = Math.max(out, far()); }); console.log(`  after a rider who rode off the farthest guard went ${out.toFixed(1)} tiles`);
  check(out < 13, `nobody runs far after him (${out.toFixed(1)})`); runner.dead = true; run(g, 8); check(far() < 4.2, `and all are back (${far().toFixed(1)})`);
  // a building, and a spot
  const hall = g.addBuilding('house', 0, fx + 30, fy + 4, true), few = men.filter((u) => !u.dead).slice(0, 5), rest = men.filter((u) => !u.dead).slice(5);
  g.cmdGuard(few, hall); g.cmdGuard(rest, { x: fx + 20, y: fy + 24 }); run(g, 22);
  check(few.every((u) => g.dist(u, hall) < 3.5), 'guards of a house stand round it'); check(rest.every((u) => Math.hypot(u.x - fx - 20, u.y - fy - 24) < 3), 'guards of a spot stand on it');
  const more = troop(g, fx + 20, fy + 29, [['spearman', 2]], 1); run(g, 30, () => more.every((f) => f.dead)); run(g, 8);
  check(more.every((f) => f.dead), 'who comes near the spot is struck'); check(rest.filter((u) => !u.dead).every((u) => Math.hypot(u.x - fx - 20, u.y - fy - 24) < 3), 'and they return to it');
  chief.hp = 0; g.kill(chief); run(g, 1); check(men.filter((u) => !u.dead && !few.includes(u) && !rest.includes(u)).every((u) => !u.order || u.order.t !== 'guard'), 'no guard of one who is dead');
}

if (want('patrol')) {
  console.log('patrol: to and fro, and they fight what they meet');
  for (const kind of [null, 'line']) {
    const { g, fx, fy } = fieldGame(60, 30), men = troop(g, fx + 6, fy + 12, [['spearman', 8], ['horseman', 4]]);
    if (kind) g.cmdForm(men, kind);
    run(g, 6); g.cmdPatrol(men, [{ x: fx + 30, y: fy + 14 }]);
    let turns = 0, side = 0; const mid = () => men.reduce((s, u) => s + u.x, 0) / men.length - fx;
    run(g, 75, () => { const m = mid(); if (!side && m > 26) { side = 1; turns++; } else if (side && m < 11) { side = 0; turns++; } });
    check(turns >= 3, `${kind || 'as they stand'}: went there, back and there again in 75 s (${turns} turns)`);
    const foes = troop(g, fx + 18, fy + 13, [['spearman', 3]], 1); run(g, 40, () => foes.every((f) => f.dead));
    check(foes.every((f) => f.dead), `${kind || 'as they stand'}: the enemy on their way fell`);
    const before = turns; side = mid() > 18 ? 1 : 0; run(g, 60, () => { const m = mid(); if (!side && m > 26) { side = 1; turns++; } else if (side && m < 11) { side = 0; turns++; } });
    check(turns > before, `${kind || 'as they stand'}: after the fight the patrol goes on`);
    g.cmdStop(men); run(g, 2); check(men.every((u) => !u.order), `${kind || 'as they stand'}: Stop ends it`);
  }
}

if (want('wait')) {
  console.log('lying in wait: nobody strikes until one is struck');
  const { g, fx, fy } = fieldGame(60, 30), men = troop(g, fx + 10, fy + 12, [['spearman', 8], ['archer', 4]]);
  g.cmdLie(men, true); const walker = g.addUnit('spearman', 1, fx + 30, fy + 16); walker.hp = walker.maxHp = 600; g.cmdMove([walker], fx + 13, fy + 17);
  let stirred = false; run(g, 9, () => { if (men.some((u) => u.order)) stirred = true; return !walker.order; });
  check(!stirred && !walker.lastHit, 'an enemy walks past four tiles away and nobody moves');
  g.cmdAttack([walker], men[0]); run(g, 25, () => walker.dead);
  check(walker.dead, 'struck, they rise and strike back'); check(men.filter((u) => !u.dead).every((u) => !u.vyuha || !u.vyuha.lie), 'and lie in wait no longer');
}

if (want('ranks')) {
  console.log('the banner: with their leader near, they go back to their ranks after a fight');
  for (const led of [true, false]) {
    const { g, fx, fy } = fieldGame(60, 30), men = troop(g, fx + 8, fy + 10, [['spearman', 12], ['archer', 6], ...(led ? [['porus', 1]] : [])]);
    g.cmdForm(men, 'line'); run(g, 4); g.cmdMarch(men, fx + 20, fy + 14); run(g, 30, () => men.every((u) => !u.order)); run(g, 1);
    const at = new Map(men.map((u) => [u, [u.x, u.y]])), foes = troop(g, fx + 31, fy + 13, [['spearman', 4]], 1); for (const f of foes) g.cmdAttack([f], men[0]);
    run(g, 60, () => foes.every((f) => f.dead)); let moved = 0; for (const u of men) if (!u.dead && Math.hypot(u.x - at.get(u)[0], u.y - at.get(u)[1]) > 1) moved++;
    run(g, 14); const back = men.filter((u) => !u.dead && Math.hypot(u.x - at.get(u)[0], u.y - at.get(u)[1]) < 0.7).length, alive = men.filter((u) => !u.dead).length;
    console.log(`  ${led ? 'with' : 'without'} a leader: ${moved} had left their places in the fight, ${back} of ${alive} stand in them afterwards`);
    check(foes.every((f) => f.dead) && moved > 2, 'there was a fight that drew them out');
    if (led) check(back >= alive - 1, `they are back in their ranks (${back} of ${alive})`); else check(back < alive - 2, 'without a leader they stay where the fight ended');
  }
}

if (want('pace')) {
  console.log('pace: together at the pace of the slowest, or each at his own speed');
  const times = (rush, kind) => {
    const { g, fx, fy } = fieldGame(64, 30), men = troop(g, fx + 4, fy + 12, [['horseman', 2], ['elephant', 2], ['spearman', 4]]), work = troop(g, fx + 4, fy + 16, [['villager', 2]]);
    if (kind) { g.cmdForm(men, kind); run(g, 8); }
    if (rush) g.cmdPace([...men, ...work], true);
    const t0 = g.time, at = new Map(); g.cmdMarch([...men, ...work], fx + 46, fy + 14);
    run(g, 90, () => { for (const u of [...men, ...work]) if (!u.order && !at.has(u)) at.set(u, g.time - t0); return at.size === men.length + work.length; });
    const of = (t) => Math.max(...[...men, ...work].filter((u) => u.type === t).map((u) => at.get(u) ?? 999));
    return { horse: of('horseman'), tusk: of('elephant'), foot: of('spearman'), work: of('villager'), far: Math.max(...men.map((u) => Math.hypot(u.x - fx - 46, u.y - fy - 14))) };
  };
  const a = times(false, null), b = times(true, null), c = times(false, 'line'), d = times(true, 'line');
  console.log('  together', a, '\n  own speed', b, '\n  line, together', c, '\n  line, own speed', d);
  check(Math.abs(a.horse - a.tusk) < 3 && Math.abs(a.foot - a.tusk) < 3, 'together: riders, men on foot and elephants arrive within 3 s'); check(a.work < a.tusk - 2, 'villagers do not wait for the soldiers');
  check(b.horse < b.tusk - 5 && b.horse < a.horse - 5, 'each at his own speed: the riders are there long before the elephants'); check(Math.abs(b.tusk - a.tusk) < 4, 'and the elephants come at their own pace');
  check(Math.abs(c.horse - c.tusk) < 2 && d.horse < d.tusk - 5, 'the same in a line'); check(a.far < 6 && b.far < 6 && c.far < 6 && d.far < 6, 'all reach the place given');
}

if (want('stays')) {
  console.log('an order stays with the men when others are chosen and ordered about');
  const { g, fx, fy } = fieldGame(64, 30), one = troop(g, fx + 4, fy + 6, [['spearman', 10], ['archer', 5]]), two = troop(g, fx + 4, fy + 20, [['spearman', 6], ['horseman', 3]]), three = troop(g, fx + 12, fy + 24, [['swordsman', 5]]);
  g.cmdForm(one, 'line'); run(g, 5); g.cmdMarch(one, fx + 48, fy + 8); g.cmdMarch(three, fx + 50, fy + 25); run(g, 4);
  g.cmdForm(two, 'wedge'); g.cmdMarch(two, fx + 40, fy + 22); run(g, 3); g.cmdStop(two); g.cmdPace(two, true); g.cmdLie(two, true); g.cmdGuard(two.slice(0, 3), two[4]); run(g, 2);
  check(one.every((u) => u.order && u.order.t === 'form') && three.every((u) => u.order && u.order.t === 'move'), 'both first troops are still on their way after the third was ordered, stopped and ordered again');
  const copy = thaw(freeze(g, null)).game, c1 = one.map((u) => copy.byId.get(u.id)), c3 = three.map((u) => copy.byId.get(u.id)); // and a game that is saved and opened again
  for (const [name, game, a, b] of [['', g, one, three], ['after saving and loading: ', copy, c1, c3]]) {
    run(game, 60, () => a.every((u) => !u.order) && b.every((u) => !u.order));
    const m = (l) => [l.reduce((s, u) => s + u.x, 0) / l.length - fx, l.reduce((s, u) => s + u.y, 0) / l.length - fy];
    check(Math.hypot(m(a)[0] - 48, m(a)[1] - 8) < 2.5, `${name}the line reached its place (${m(a).map((v) => v.toFixed(1))})`); check(Math.hypot(m(b)[0] - 50, m(b)[1] - 25) < 3, `${name}the troop without a formation reached its place (${m(b).map((v) => v.toFixed(1))})`);
    check(a.every((u) => u.vyuha && u.vyuha.form === 'line' && u.vyuha.rank), `${name}they remember their formation and their places`);
  }
  check(two.every((u) => u.vyuha.form === 'wedge' && u.vyuha.rush && u.vyuha.lie), 'what the third troop was told stayed with it');
}

if (want('save')) {
  console.log('saving and loading keep formation, march, guard and patrol');
  const { g, fx, fy } = fieldGame(64, 30), units = troop(g, fx + 4, fy + 11), chief = g.addUnit('porus', 0, fx + 8, fy + 26), guards = troop(g, fx + 5, fy + 24, [['spearman', 6]]), round = troop(g, fx + 30, fy + 3, [['horseman', 4]]);
  g.cmdForm(units, 'wedge'); run(g, 10); g.cmdMarch(units, fx + 50, fy + 15); g.cmdGuard(guards, chief); g.cmdPatrol(round, [{ x: fx + 50, y: fy + 4 }]); run(g, 9);
  const text = freeze(g, null), h = thaw(text).game, b = body(g), c = body(h);
  check(c && c.kind === 'wedge' && c.ids.length === b.ids.length && Math.abs(c.s - b.s) < 0.01, 'the body on the march is there again, as far along its way');
  check(units.every((u) => h.byId.get(u.id).vyuha.form === 'wedge' && h.byId.get(u.id).order.t === 'form'), 'every man keeps his formation and his order');
  check(guards.every((u) => h.byId.get(u.id).order.t === 'guard' && h.byId.get(u.id).order.id === chief.id) && h.byId.get(chief.id).warded, 'the guards guard'); check(round.every((u) => h.byId.get(u.id).order.round), 'the patrol patrols');
  const twin = units.map((u) => h.byId.get(u.id)); let tg = 0, th = 0;
  run(g, 60, () => { if (units.every((u) => !u.order)) { tg = g.time; return true; } return false; }); run(h, 60, () => { if (twin.every((u) => !u.order)) { th = h.time; return true; } return false; });
  const worst = Math.max(...units.map((u, i) => Math.hypot(u.x - twin[i].x, u.y - twin[i].y)));
  console.log(`  arrival ${tg.toFixed(1)} s and, in the loaded game, ${th.toFixed(1)} s; places differ by at most ${worst.toFixed(2)} tiles`);
  check(tg && th && Math.abs(tg - th) < 2, 'the loaded troop arrives as the other does'); check(worst < 1, 'in the same places'); check(!apart(h, twin), 'in formation');
  let again = null; try { again = thaw(freeze(h, null)); } catch (e) { again = null; } check(again, 'a loaded game can be saved again');
}

if (want('quiet')) {
  console.log('nothing is left behind where no such order is given');
  const g = new Game({ seed: 5, size: 100 }), a = [new AI(g, 0), new AI(g, 1)];
  while (g.time < 240 && !g.over) { g.tick(1 / 30); for (const x of a) x.update(1 / 30); g.events.length = 0; }
  check(g.vyuhas === undefined, 'no body in a match of the computer against itself'); check(!g.ents.some((e) => e.vyuha || e.warded || e.hitBy), 'no man was told anything of it');
  check(!g.ents.some((e) => e.order && (e.order.t === 'form' || e.order.t === 'guard' || e.order.round)), 'no order of this kind');
  check(!/vyuha|warded|hitBy/.test(freeze(g, a[1])), 'and the saved game says nothing of it');
  const places = placesAt(g, g.ents.filter((e) => e.kind === 'unit' && e.owner === 0).slice(0, 4), 'line', g.map.starts[0].x + 6, g.map.starts[0].y + 6, 0, 0); check(places.size > 0, 'places can be asked for without ordering anything');
}

console.log(faults ? `${faults} FAULTS` : 'orders: all well');
process.exit(faults ? 1 : 0);
