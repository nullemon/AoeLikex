// [PLACE=ganges] node tools/tests/walls.mjs [seed ...]: does the computer wall its town well? Side 1 is left in peace on Hard, side 0 has a hall and nothing else.
// It has to close the rampart, keep every villager, storehouse and mine within reach of the hall, leave the gates open to its own people and shut to the others,
// close the gaps where trees are felled, and mend what is broken. Then an army comes and must break in. Leaves with an error if anything fails.
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { freeze, thaw } from '../../js/save.js';
const seeds = process.argv.slice(2).map(Number); let faults = 0;
const SHOW = process.env.MAP;
for (const seed of seeds.length ? seeds : [1, 2, 3, 4]) {
  const said = [], check = (ok, what) => { if (!ok) { faults++; said.push('FAULT ' + what); } };
  const g = new Game({ seed, size: [161, 188, 219][seed % 3], difficulty: 'hard', place: process.env.PLACE || null }), ai = new AI(g, 1); ai.cfg = { ...ai.cfg, firstAttack: 1e9, raid: 0, wonder: 1e9 };
  const s = g.map.starts, N = g.map.size, mine = (f) => g.ents.filter((e) => e.owner === 1 && !e.dead && f(e));
  const seenFrom = (who) => { // all tiles somebody of this side reaches from the hall of side 1 (or from outside, for the enemy)
    const from = who === 1 ? [s[1].x + 3, s[1].y + 3] : [s[0].x + 4, s[0].y + 4], seen = new Uint8Array(N * N), list = [from[1] * N + from[0]]; seen[list[0]] = 1;
    for (let n = 0; n < list.length; n++) { const i = list[n] % N, j = (list[n] - i) / N; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const q = (j + b) * N + i + a; if (g.map.passable(i + a, j + b, who) && !seen[q]) { seen[q] = 1; list.push(q); } } }
    return seen;
  };
  const near = (seen, e) => { for (let j = e.ty - 1; j <= e.ty + e.size; j++) for (let i = e.tx - 1; i <= e.tx + e.size; i++) if (g.map.inside(i, j) && seen[j * N + i]) return true; return false; };
  let planned = 0, shut = 0, most = 0, before = null, lockedFor = new Map(), idle = 0, people = 0;
  const step = (T, until = () => false, brain = true) => { const end = g.time + T; let n = 0; while (g.time < end && !until()) {
    g.tick(1 / 30); if (brain) ai.update(1 / 30); g.events.length = 0;
    if (++n % 150 === 0) {
      if (!planned && ai.walls.ring) { planned = g.time; const seen = seenFrom(1); before = g.ents.filter((e) => e.kind === 'node' && e.res !== 'wood' && Math.hypot(e.x - s[1].x, e.y - s[1].y) < 26 && near(seen, e)).map((e) => e.id); }
      if (!shut && ai.walls.shut) shut = g.time;
      if (shut) { const seen = seenFrom(1); for (const v of mine((e) => e.kind === 'unit' && !e.def.boat)) { const ok = [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => seen[Math.floor(v.y + b) * N + Math.floor(v.x + a)]); lockedFor.set(v.id, ok ? 0 : (lockedFor.get(v.id) || 0) + 5); most = Math.max(most, lockedFor.get(v.id)); } }
      for (const v of mine((e) => e.type === 'villager')) { people++; if (!v.order) idle++; }
    } } };
  step(2400, () => shut && g.time > shut + 240);
  check(planned, 'no rampart was planned'); check(shut, 'the rampart was not closed');
  let holes = 0;
  if (shut) {
    const out = g.map.nearestPassable(s[0].x + 4, s[0].y + 4, 5, 1), own = seenFrom(1), foe = seenFrom(0), gates = mine((e) => e.def.door);
    check(gates.length && gates.every((e) => e.built), 'gates not built'); check(gates.every((e) => near(own, e)), 'a gate nobody reaches');
    check(!foe[(s[1].y + 3) * N + s[1].x + 3] || !ai.walls.shut, 'the enemy can walk in'); check(own[out[1] * N + out[0]], 'its own people cannot get out');
    check(most <= 45, `somebody locked in for ${most} s`);
    const cut = before.filter((id) => g.byId.get(id) && !near(own, g.byId.get(id))); check(!cut.length, `${cut.length} of ${before.length} mines and groves cut off`);
    check(mine((e) => e.kind === 'building' && !e.def.passive).every((b) => near(own, b)), 'a building nobody reaches');
    const back = thaw(freeze(g, ai)); check(JSON.stringify(back.ai.walls.ring) === JSON.stringify(ai.walls.ring) && back.game.map.block.every((v, i) => v === g.map.block[i]), 'not the same after saving');
    // two pieces are broken: they have to rise again
    const wall = mine((e) => e.type === 'wall' && e.built); for (const w of wall.slice(0, 2)) g.kill(w); step(5); ai.walls.shut = false; const t = g.time; step(180, () => ai.walls.shut); check(ai.walls.shut, 'a hole was not closed again'); holes = Math.round(g.time - t);
    if (SHOW) { const r = ai.walls.ring; for (let j = r.y0 - 4; j <= r.y1 + 4; j++) { let line = ''; for (let i = r.x0 - 4; i <= r.x1 + 4; i++) { const e = g.map.inside(i, j) && g.byId.get(g.map.occ[j * N + i]); line += !g.map.inside(i, j) ? ' ' : e ? { tree: 't', stone: 's', iron: 'i', berry: 'b', wall: '#', gate_x: 'G', gate_y: 'G', farm: ',', house: 'h', town: 'H', storehouse: 'S' }[e.type] || 'B' : g.map.terrain[j * N + i] === 2 ? '~' : g.map.terrain[j * N + i] === 3 ? '=' : g.map.block[j * N + i] ? 'w' : '.'; } console.log(line); } }
    // the attack: twenty swordsmen and three elephants against the walls, the defenders gone
    for (const u of mine((e) => e.kind === 'unit')) g.kill(u); g.tick(1 / 30);
    const way = g.map.land.way, p = way ? { x: way[way.length >> 1][0], y: way[way.length >> 1][1] } : g.map.fords[Math.floor(g.map.fords.length / 2)], men = [];
    for (let n = 0; n < 23; n++) { const at = g.map.nearestPassable(Math.floor(p.x) + (n % 5) - 2, Math.floor(p.y) + Math.floor(n / 5) - 2, 9); men.push(g.addUnit(n < 20 ? 'swordsman' : 'elephant', 0, at[0] + 0.5, at[1] + 0.5)); }
    g.cmdMove(men, s[1].x + 3, s[1].y + 3, true); const t1 = g.time, inside = () => men.filter((u) => !u.dead && ai.walls.inside(u.x, u.y)).length;
    step(300, () => inside() >= 8, false); check(inside() >= 8, `the attackers did not get in: ${inside()} of ${men.filter((u) => !u.dead).length}`); said.push(`stormed in ${Math.round(g.time - t1)} s, ${wall.length - mine((e) => e.type === 'wall').length} pieces and ${gates.filter((e) => e.dead).length} gates broken`);
  }
  console.log(`walls seed ${seed} size ${g.map.area}: planned ${planned | 0}, closed ${shut | 0}, pieces ${mine((e) => e.def.line).length}, gates ${ai.walls.ring ? ai.walls.ring.gates.length : 0}, idle ${(100 * idle / Math.max(1, people)).toFixed(1)}%, hole closed after ${holes} s; ${said.join('; ')}`);
}
console.log(faults ? `${faults} FAULTS` : 'all well'); process.exit(faults ? 1 : 0);
