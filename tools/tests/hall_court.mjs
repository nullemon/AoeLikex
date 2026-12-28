// node tools/tests/hall_court.mjs [part/parts]: the Royal Hall with its court (SABHA in js/data.js).
// 1. Open matches, every land, seeds 1-4: both halls have their court, the court can be walked into, a villager with a load goes in to the stairs,
//    and each side knows the ground at its nearest gold and stone.
// 2. Every battle: which halls have their court and which stand alone on the old plot because something is in the way (told with what).
// 3. A game is kept and taken up again: the court is still open ground, the hall still its own.
const shelf = new Map();
Object.defineProperty(globalThis, 'localStorage', { configurable: true, value: { getItem: (k) => (shelf.has(k) ? shelf.get(k) : null), setItem: (k, v) => shelf.set(k, String(v)), removeItem: (k) => shelf.delete(k) } });
const C = await import('../../js/campaigns.js'), { Game } = await import('../../js/game.js'), { BUILDINGS, SABHA } = await import('../../js/data.js'), { NAMES } = await import('../../js/regions.js');
const [k0, parts] = (process.argv[2] || '0/1').split('/').map(Number); let bad = 0; const fail = (...a) => { bad++; console.log('FAULT', ...a); };
const halls = (g) => g.ents.filter((e) => e.type === 'town' && !e.dead);
function check(g, h, where) {
  const m = g.map;
  for (let j = 0; j < 7; j++) for (let i = 0; i < 6; i++) { const c = SABHA.plan[j][i], x = h.tx + i, y = h.ty + j, k = m.idx(x, y);
    if (c === '#' && (m.passable(x, y, h.owner) || m.occ[k] !== h.id)) fail(where, 'tile', i, j, 'should be built on');
    if (c === '.' && (!m.passable(x, y, h.owner) || m.occ[k] !== h.id)) fail(where, 'court tile', i, j, 'should be open and the hall\'s'); }
  // out of the court: flood from a court tile; it must reach ground more than three tiles from the plot
  const seen = new Set([m.idx(h.tx + 2, h.ty + 4)]), todo = [[h.tx + 2, h.ty + 4]]; let out = false;
  while (todo.length && !out) { const [x, y] = todo.pop(); if (x < h.tx - 3 || y < h.ty - 3 || x > h.tx + 8 || y > h.ty + 8) { out = true; break; }
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = m.idx(x + a, y + b); if (m.inside(x + a, y + b) && !seen.has(k) && m.passable(x + a, y + b, h.owner)) { seen.add(k); todo.push([x + a, y + b]); } } }
  if (!out) fail(where, 'the court is shut in: nobody gets in or out');
}
if (k0 === 0) {
  const lands = NAMES; let n = 0, known = 0, sides = 0;
  for (const land of lands) for (const seed of [1, 2, 3, 4]) {
    const g = new Game({ seed, difficulty: 'standard', place: land }); n++;
    for (const h of halls(g)) { const w = `${land} seed ${seed} side ${h.owner}`; if (!h.plan) { fail(w, 'hall without court'); continue; } check(g, h, w);
      sides++; const ex = g.players[h.owner].explored; let ok = 0;
      for (const type of ['iron', 'stone']) { const r = g.ents.filter((e) => e.kind === 'node' && e.type === type).sort((a, b) => Math.hypot(a.x - h.x, a.y - h.y) - Math.hypot(b.x - h.x, b.y - h.y))[0]; if (r && ex[g.map.idx(Math.floor(r.x), Math.floor(r.y))]) ok++; else fail(w, 'does not know its nearest', type); }
      if (ok === 2) known++; }
    if (seed === 1) { // a villager with a load walks in to the stairs
      const h = halls(g)[0], v = g.ents.find((e) => e.type === 'villager' && e.owner === 0); v.x = v.px = h.tx + 3.5; v.y = v.py = h.ty + 9.5; v.carry = { res: 'wood', n: 10 }; v.order = { t: 'return' }; const was = g.players[0].res.wood; let deep = 0;
      for (let t = 0; t < 600 && v.carry; t++) { g.tick(0.05); if (v.y < h.ty + 6) deep = 1; }
      if (v.carry) fail(land, 'the load was not brought'); else if (!deep || g.players[0].res.wood !== was + 10) fail(land, 'the load was not brought into the court', v.x - h.tx, v.y - h.ty);
    }
  }
  console.log(`open matches ${n}: sides that know gold and stone ${known} of ${sides}`);
  // kept and taken up again
  const S = await import('../../js/save.js'), g = new Game({ seed: 2, difficulty: 'standard' }); for (let t = 0; t < 100; t++) g.tick(0.05);
  const back = S.thaw(S.freeze(g, null)).game; for (const h of halls(back)) check(back, h, 'after keeping, side ' + h.owner);
  const old = JSON.parse(S.freeze(g, null)); old.v = 2; let refused = ''; try { S.thaw(JSON.stringify(old)); } catch (e) { refused = e.message; } if (!/another version/.test(refused)) fail('an older save is not refused:', refused);
  console.log('kept and taken up: well; an older save answers:', refused);
}
const ids = C.CAMPAIGNS.flatMap((c) => c.chapters.map((x) => x.id)).filter((_, k) => k % parts === k0); let court = 0, alone = 0;
const { court: setCourt } = await import('../../js/data.js');
for (const id of ids) {
  await C.summon(id); setCourt(false); const was = new Game({ seed: 3, difficulty: 'standard', mission: id }); setCourt(true); const g = new Game({ seed: 3, difficulty: 'standard', mission: id }), m = g.map;
  if (halls(g).length) { // what stands elsewhere than it did when the hall had no court
    const key = (e) => `${e.type} ${e.owner} ${e.tx},${e.ty}`, list = (q) => q.ents.filter((e) => e.kind === 'building' && e.type !== 'town').map(key), a = list(was), b = list(g), gone = a.filter((k) => !b.includes(k)), came = b.filter((k) => !a.includes(k));
    const nodes = (q) => q.ents.filter((e) => e.kind === 'node').length;
    if (gone.length || came.length || nodes(was) !== nodes(g) || was.ents.filter((e) => e.kind === 'unit').length !== g.ents.filter((e) => e.kind === 'unit').length) console.log(`${id} MOVED: was [${gone.join('; ')}] now [${came.join('; ')}] trees and rocks ${nodes(was)} -> ${nodes(g)}`);
  }
  for (const h of halls(g)) {
    if (h.plan) { court++; check(g, h, id); console.log(`${id} hall ${h.owner}@${h.tx + 1},${h.ty}: with court`); continue; }
    alone++; const hit = new Map();
    if (SABHA.alone.includes(id)) hit.set('by choice (SABHA.alone)', 1);
    for (let j = 0; j < 7; j++) for (let i = 0; i < 6; i++) { if (SABHA.plan[j][i] === ' ' || (i > 0 && i < 5 && j < 4)) continue; const x = h.tx - 1 + i, y = h.ty + j; if (g.tileFree(h.owner, BUILDINGS.town, x, y, true)) continue;
      const e = m.inside(x, y) && g.byId.get(m.occ[m.idx(x, y)]), w = !m.inside(x, y) ? 'edge' : e ? (e.kind === 'building' ? e.type : e.type) : m.terrain[m.idx(x, y)] >= 2 ? 'water' : 'cliff, well or tank'; hit.set(w, (hit.get(w) || 0) + 1); }
    console.log(`${id} hall ${h.owner}@${h.tx},${h.ty}: ALONE on the old plot; in the way: ${[...hit].map(([w, n]) => w + ' ' + n).join(', ')}`);
  }
}
console.log(`battles ${ids.length}: halls with court ${court}, alone ${alone}; faults ${bad}`); process.exit(bad ? 1 : 0);
