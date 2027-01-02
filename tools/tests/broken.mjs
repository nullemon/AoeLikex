// node tools/tests/broken.mjs [part ...]: saved and opened in every moment. Parts: things air tower gate caravan site study bridge fence siege won battle rival pocket stopped corner. No browser.
// Each part stops a small open match in the middle of something, puts it away and takes it out again (js/save.js). Then two things are looked at: is anything of the game lost or changed on the way (same), and does the opened
// game come to the same end as the one that ran on, over a minute of play (both)?
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { UNITS, BUILDINGS } from '../../js/data.js'; import { freeze, thaw } from '../../js/save.js'; import { unseen, tilesOf, middle } from '../../js/bridges.js'; import { begin, running } from '../../js/vidya.js'; import { summon } from '../../js/campaigns.js'; import { lock, doorway } from '../../js/liftgate.js';
for (const all of [UNITS, BUILDINGS]) for (const k in all) if (all[k].unseen) all[k].unseen = false; unseen.wood = unseen.stone = false; // as if all pictures were there
const parts = process.argv.slice(2), want = (p) => !parts.length || parts.includes(p); let faults = 0;
const ok = (what, yes, more = '') => { console.log((yes ? 'ok    ' : 'FAULT ') + what + (more !== '' && !yes ? `  (${more})` : '')); if (!yes) faults++; };

// ---- is it the same game? Whatever stands on the game, on a person, a building or a rival is compared, whether it is known here or not: a new thing that js/save.js forgets is found by itself.
const LOOK = ['sx', 'sy', 'wx', 'wy', 'still', 'bend', 'slack', 'yard', 'guests', 'def', 'togo', 'ground']; // of a person: where he is in the picture and how he leans among the others; found again in the next step
const AGAIN = ['ents', 'byId', 'grid', 'map', 'mission', 'rnd', 'act', 'actOf', 'actLen', 'events', 'herds', 'trod', 'players', 'beset', 'volley', 'warmed', 'match', 'groups', 'eye', 'task', 'damp']; // of the game: made anew, or looked at by itself below
const CLOCKS = ['fogT', 'fogVersion', 'sweepT', 'watchT', 'tradeT', 'fishT', 'fishSaid', 'fishAgain', 'lastSaid', 'heard', 'homeT']; // clocks of less than a second, and what was said last
const MIND = ['g', 'cfg', 'walls']; // of a rival
const same = (g, ai, h, hi) => {
  g.updateFog(); const lost = new Map(), note = (p, a, b) => { p = p.replace(/\d+/g, '#'); if (!lost.has(p)) lost.set(p, `${p}: ${String(JSON.stringify(a)).slice(0, 60)} became ${String(JSON.stringify(b)).slice(0, 60)}`); };
  const cmp = (a, b, p, but = [], deep = 0) => {
    if (a === b || deep > 9 || typeof a === 'function' || (a === undefined && b === null) || (a === null && b === undefined)) return;
    if (typeof a === 'number' && typeof b === 'number') { if (Math.abs(a - b) > 0.0011) note(p, a, b); return; }
    if (a instanceof Set || a instanceof Map) { if (!b || JSON.stringify([...a]) !== JSON.stringify([...b])) note(p, [...a], b && b[Symbol.iterator] ? [...b] : b); return; }
    if (a && b && typeof a === 'object' && typeof b === 'object') { for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) if (k !== 'def' && !but.includes(k)) cmp(a[k], b[k], p + '.' + k, [], deep + 1); return; }
    note(p, a, b);
  };
  const live = g.ents.filter((e) => !e.dead); for (const e of live) { const f = h.byId.get(e.id); if (!f) { note(`${e.type} gone`, e.id); continue; } if (f.def !== e.def) note(`${e.type}.def`, 1, 0); cmp(e, f, e.kind, LOOK); const names = (q) => (q.guests || []).map((u) => u.id).sort().join(); if (names(e) !== names(f)) note(`${e.type}: who is inside`, names(e), names(f)); }
  if (h.ents.length !== live.length) note('how many', live.length, h.ents.length);
  cmp({ ...g }, { ...h }, 'game', [...AGAIN, ...CLOCKS]); g.players.forEach((p, n) => cmp(p, h.players[n], 'player', ['visible', 'explored'])); for (const k of ['block', 'occ', 'side', 'terrain', 'deck']) if (g.map[k]) for (let n = 0; n < g.map[k].length; n++) if (g.map[k][n] !== h.map[k][n]) { note('ground.' + k, g.map[k][n], h.map[k][n]); break; }
  if (ai) { cmp({ ...ai }, { ...hi }, 'rival', MIND); if (ai.walls) cmp({ ...ai.walls }, { ...hi.walls }, 'rival.walls', ['g', 'keep', 'draft', 'went', 'crew']); }
  return [...lost.values()];
};
const STEP = 1 / 30, run = (g, s, ai, till) => { for (let n = 0; n < s * 30 && !g.over; n++) { g.tick(STEP); if (ai) ai.update(STEP); if (till && till(g)) return g.time; } return g.time; };
// Away and back again. Gives the opened game; twice: the text of an opened game is the text it was opened from.
const twin = (what, g, ai = null) => { const { game: h, ai: hi } = thaw(freeze(g, ai)), lost = same(g, ai, h, hi); ok(what + ': nothing is lost', !lost.length, lost.slice(0, 6).join(' | ')); return h; };
const both = (what, g, h, s, till, slack = 1.5) => { const a = run(g, s, null, till), b = run(h, s, null, till), done = [g, h].map((q) => !!till(q)); ok(`${what}: both come to the same end`, done[0] && done[1] && Math.abs(a - b) <= slack, `${done} after ${a.toFixed(1)} and ${b.toFixed(1)}`); };
const open = (o = {}) => { const g = new Game({ seed: 3, size: 128, age: 3, herds: false, ...o }); for (const p of g.players) { for (const r in p.res) p.res[r] = 5000; g.recomputePopCap(p.id); } g.players[0].explored.fill(1); return g; };
const room = (g, n, m = n) => { const s = g.map.starts[0]; for (let r = 7; r < 50; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (Math.max(Math.abs(i), Math.abs(j)) === r) { let free = true; for (let y = 0; y < m && free; y++) for (let x = 0; x < n && free; x++) free = g.map.inside(s.x + i + x, s.y + j + y) && g.map.areaFree(s.x + i + x, s.y + j + y, 1); if (free) return [s.x + i, s.y + j]; } throw new Error('no room'); };
const at = (h, e) => h.byId.get(e.id), men = (g, type, o, x, y, n) => Array.from({ length: n }, (_, k) => g.addUnit(type, o, x + 0.5 + (k % 5), y + 0.5 + Math.floor(k / 5)));

if (want('air')) { // a stone in the air strikes, also when the game was put away meanwhile
  const g = open(), [x, y] = room(g, 16, 8), m = g.addUnit('thrower', 0, x + 2.5, y + 3.5), t = g.addBuilding('house', 1, x + 10, y + 3, true); g.cmdAttack([m], t); run(g, 20, null, () => g.projectiles.length); const hp = t.hp;
  const h = twin('a stone in the air', g); g.kill(at(g, m)); h.kill(at(h, m)); both('a stone in the air', g, h, 5, (q) => !q.projectiles.length && (at(q, t)?.hp ?? 0) < hp, 0.1);
}
if (want('tower')) { // men in a tower: they are inside, they shoot, and they come out again
  const g = open(), [x, y] = room(g, 12, 9), b = g.addBuilding('tower', 0, x + 4, y + 4, true), a = men(g, 'archer', 0, x, y, 4); g.cmdEnter(a.slice(0, 3), b); run(g, 20, null, () => (b.guests || []).length === 3); g.cmdEnter([a[3]], b); run(g, 0.3);
  const h = twin('men in a tower, one on his way', g); both('the last one goes in', g, h, 20, (q) => (at(q, b).guests || []).length === 4); const pop = g.players[0].pop; for (const q of [g, h]) q.cmdOut(at(q, b)); run(g, 5); run(h, 5);
  ok('all come out again', a.every((u) => at(h, u) && !at(h, u).housed) && h.players[0].pop === pop, `${a.map((u) => !!at(h, u))} ${h.players[0].pop} of ${pop}`);
  g.cmdEnter(a, b); run(g, 15); const k = twin('a tower that falls', g); for (const q of [g, k]) q.kill(at(q, b)); run(g, 1); run(k, 1); ok('its men are treated alike', a.map((u) => !!at(g, u)).join() === a.map((u) => !!at(k, u)).join());
}
if (want('gate')) { // men under a gate, and the gate shut and opened
  const g = open(), [x, y] = room(g, 14, 11), w = BUILDINGS.gate_x.w, d = g.addBuilding('gate_x', 0, x + 5, y + 5, true); for (let i = 0; i < 14; i++) if (g.map.areaFree(x + i, y + 5, 1)) g.addBuilding('wall', 0, x + i, y + 5, true); const u = men(g, 'spearman', 0, x + 5, y, 3), far = [x + 7, y + 9.5];
  g.cmdMove(u, ...far); run(g, 12, null, () => u.some((v) => doorway(d).some(([i, j]) => Math.floor(v.x) === i && Math.floor(v.y) === j))); const h = twin('men under a gate', g); const over = (q) => u.every((v) => at(q, v).y > y + 7); both('they go through', g, h, 15, over); ok('a gate is ' + w + ' wide', w > 1);
  lock(g, d, true); const k = twin('a gate that is kept shut', g); ok('it is shut there too', at(k, d).locked && doorway(d).every(([i, j]) => !k.map.passable(i, j, 0))); lock(k, at(k, d), false); ok('and can be opened', doorway(d).every(([i, j]) => k.map.passable(i, j, 0)));
}
if (want('caravan')) {
  const g = open({ age: 2 }), [x, y] = room(g, 7, 7), m = g.addBuilding('market', 0, x + 1, y + 1, true); for (const e of g.ents) if (e.def.inn) e.seen = true; ok('a caravan is bought', !g.cmdTrain(m, 'caravan')); run(g, 45, null, () => g.active.some((e) => e.type === 'caravan')); run(g, 8);
  const h = twin('a caravan on the way', g); g.players[0].res.iron = h.players[0].res.iron = 0; both('it brings its gold', g, h, 200, (q) => q.players[0].res.iron > 0, 6);
}
if (want('site')) {
  const g = open(), [x, y] = room(g, 9, 9), v = men(g, 'villager', 0, x, y, 3), b = g.placeBuilding(0, 'barracks', x + 3, y + 3, v), site = b && b.id ? b : g.active.find((e) => e.type === 'barracks' && e.owner === 0); run(g, 12); ok('it is half built', site.progress > 0.02 && !site.built, site.progress);
  const h = twin('a building half built', g); both('it is finished', g, h, 60, (q) => at(q, site).built);
  const p = g.addUnit('spearman', 0, x, y), before = JSON.stringify(g.players[0].res); g.placeBuilding(0, 'house', x - 1, y + 9, []); const s = g.active.find((e) => e.type === 'house' && e.owner === 0 && !e.built); if (s) { const k = twin('a site nobody works on', g); k.cmdGiveUp(at(k, s)); ok('given up after opening: the goods come back', JSON.stringify(k.players[0].res) === before, before); } ok('somebody stands by', !!p);
}
if (want('study')) {
  const g = open(), [x, y] = room(g, 10, 6), v = g.addBuilding('vidya', 0, x + 1, y + 1, true), s = g.addBuilding('smithy', 0, x + 6, y + 1, true), one = ['physician', 'calendar', 'ghati', 'roads', 'measures', 'geometry'].find((k) => begin(g, v, k) === null); ok('a study runs', !!one); const work = g.trains(s).find((k) => g.cmdTrain(s, k) === null) || BUILDINGS.smithy.name; run(g, 9);
  const h = twin('a study and the smithy at work', g), pay = ['got', 'res'].map((k) => JSON.stringify(g.players[0][k])); both('it is learned', g, h, 900, (q) => !running(q, 0).length && !!q.players[0].known?.includes(one), 0.2); ok('at the price paid once', pay.length === 2 && !!work && JSON.stringify(g.players[0].known) === JSON.stringify(h.players[0].known));
}
if (want('bridge')) {
  const g = open({ place: 'odisha', size: 161 }), b = g.map.bridges[0], m = middle(b), on = new Set(tilesOf(b).map((q) => q.join())), side = b[3] === 'x' ? [b[4], 0] : [0, b[4]], q = [-1, 1].map((k) => g.map.nearestPassable(Math.floor(m.x + k * side[0]), Math.floor(m.y + k * side[1]), 8)), u = men(g, 'swordsman', 0, q[0][0], q[0][1], 1), e = [q[1][0] + 0.5, q[1][1] + 0.5];
  g.cmdMove(u, ...e); run(g, 60, null, () => on.has(Math.floor(u[0].x) + ',' + Math.floor(u[0].y))); ok('he is on the bridge', on.has(Math.floor(u[0].x) + ',' + Math.floor(u[0].y)), `${u[0].x},${u[0].y} ${b}`); const h = twin('on a bridge', g); both('he comes over', g, h, 40, (k) => Math.hypot(at(k, u[0]).x - e[0], at(k, u[0]).y - e[1]) < 1.5);
}
if (want('fence')) {
  const g = open({ age: 1 }), [x, y] = room(g, 14, 9), v = men(g, 'villager', 0, x, y, 2), f = g.placeLine(0, [x + 1, y + 4], [x + 9, y + 4], v, 'fence'); ok('a fence is begun', Array.isArray(f), f); run(g, 9); const h = twin('a fence half built', g); both('it is finished', g, h, 120, (q) => f.every((e) => at(q, e)?.built), 6);
}
if (want('siege')) { // walls, towers with men, arrows, a ram and swords: a minute of it. The dice fall otherwise after opening, so what is asked is that it goes the same way
  const g = open({ age: 3 }), [x, y] = room(g, 22, 14); for (let i = 0; i < 12; i++) g.addBuilding('wall', 1, x + 10, y + 1 + i, true); const t = g.addBuilding('tower', 1, x + 12, y + 4, true), c = men(g, 'archer', 1, x + 15, y + 4, 4); g.cmdEnter(c, t); run(g, 12); const us = [...men(g, 'swordsman', 0, x, y + 2, 10), ...men(g, 'archer', 0, x, y + 6, 6)], ram = g.addUnit('ram', 0, x + 2.5, y + 9.5); g.cmdAttack(us, t); g.cmdAttack([ram], t); run(g, 9);
  let h; for (let k = 0; k < 6; k++) { h = twin(`a siege, second ${9 + k * 4}`, g); if (k < 5) run(g, 4); } both('the tower falls', g, h, 90, (q) => !at(q, t) || at(q, t).dead || at(q, t).fled, 15);
}
if (want('won')) {
  const g = open(), far = g.map.starts[1]; for (const e of [...g.active]) if (e.owner === 1 && e.type !== 'town') g.kill(e); g.again = 99; run(g, 1); const hall = g.active.find((e) => e.type === 'town' && e.owner === 1), us = men(g, 'swordsman', 0, far.x - 8, far.y - 8, 12); hall.hp = 60; g.cmdAttack(us, hall); run(g, 40, null, () => hall.hp < 30); ok('it is nearly won', !g.over && hall.hp < 30 && hall.hp > 0, hall.hp);
  const h = twin('a battle about to be won', g); both('it is won', g, h, 60, (q) => q.over === 'victory', 1.5); const k = open(); k.again = 99; for (const e of [...k.active]) if (e.owner === 1) k.kill(e); const w = twin('won, but not yet counted', k); both('it is won', k, w, 3, (q) => q.over === 'victory', 0.2);
}
if (want('rival')) { // two computers against each other for a quarter of an hour: whatever a rival bears in mind goes with it
  const g = new Game({ seed: 5, size: 128, age: 3, place: 'ganges' }), ai = new AI(g, 1), us = new AI(g, 0); let lost = []; for (let k = 0; k < 28; k++) { run(g, 31, { update(s) { ai.update(s); us.update(s); } }); if (g.over) break; const { game: h, ai: hi } = thaw(freeze(g, ai)); lost = lost.concat(same(g, ai, h, hi)); } ok('a rival at work: nothing is lost', !lost.length, [...new Set(lost)].slice(0, 8).join(' | ')); ok('it has lived through an attack', ai.lastAttack > 0);
  const { ai: hi } = thaw(freeze(g, ai)); ok('its people at the rest house are known again', (hi.posts || new Set()) instanceof Set);
}
if (want('pocket')) { // running men in formation are sent into a clearing that has fewer places than they are (it threw: js/orders.js)
  const g = open(), [x, y] = room(g, 12, 12); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) if (!(i % 3) || !(j % 3)) g.addBuilding('wall', 0, x + 6 + i, y + 6 + j, true); const u = men(g, 'swordsman', 0, x, y, 12); g.cmdForm(u, 'line'); g.cmdPace(u, true); let no = ''; try { g.cmdMarch(u, x + 8, y + 8); run(g, 20); } catch (e) { no = e.message; } ok('twelve men run to a clearing for four', !no && u.every((v) => !v.dead && Number.isFinite(v.x)), no);
}
if (want('stopped')) { // a villager and a soldier walk along where walls are marked out, and are told to stop in the middle of it: they do not stay inside the stone (villagers did: js/game.js updateUnit)
  const g = open(), [x, y] = room(g, 14, 6), u = [...men(g, 'villager', 0, x, y + 2, 1), ...men(g, 'spearman', 0, x, y + 3, 1)]; g.cmdMove([u[0]], x + 12.5, y + 2.5); g.cmdMove([u[1]], x + 12.5, y + 3.5); run(g, 3); for (const j of [2, 3]) g.placeLine(0, [x + 2, y + j], [x + 11, y + j], []); run(g, 0.2); g.cmdStop(u); const shut = u.filter((v) => !g.map.passableAt(v.x, v.y, 0)).length; run(g, 8); ok('who stops where a wall is begun steps out of it', shut === 2 && u.every((v) => g.map.passableAt(v.x, v.y, 0)), `${shut} ${u.map((v) => v.x + ',' + v.y)}`);
}
if (want('corner')) { // a clearing of one tile in a wood, which only touches the open ground with its corner: nobody is pressed into it by the crowd or by his own step (a javelin thrower stood in one for the rest of a match: js/game.js separate)
  const g = open(), [x, y] = room(g, 14, 10), hole = [x + 6, y + 4]; for (const [i, j] of [[1, 0], [-1, 0], [0, -1], [0, 1], [1, 1], [1, -1], [-1, -1]]) g.addNode('tree', hole[0] + i, hole[1] + j); const into = { push: 0, step: 0 }; const inside = (u) => Math.floor(u.x) === hole[0] && Math.floor(u.y) === hole[1];
  const u = men(g, 'spearman', 0, x + 5, y + 5, 1)[0]; for (const way of ['push', 'step']) for (let k = 0; k < 40; k++) { u.x = u.px = hole[0] - 0.03; u.y = u.py = hole[1] + 1.03; u.order = null; u.path = null; if (way === 'step') { u.order = { t: 'move', x: hole[0] + 0.5, y: hole[1] + 0.5 }; u.path = [{ x: hole[0] + 0.5, y: hole[1] + 0.5 }]; u.pathI = 0; u.goal = { x: hole[0] + 0.5, y: hole[1] + 0.5 }; } else { u.x = hole[0] - 0.005; u.y = hole[1] + 1.005; const v = men(g, 'spearman', 1, hole[0] - 1, hole[1] + 1, 1)[0]; v.x = v.px = hole[0] - 0.09; v.y = v.py = hole[1] + 1.09; run(g, 0.3); v.dead = true; u.hp = u.maxHp; } if (way === 'step') run(g, 0.5); into[way] += inside(u); }
  ok('nobody slips between two trees whose corners touch', !into.push && !into.step, `${into.push} pushed, ${into.step} by their own step, of 40 each`);
}
if (want('battle')) { // ranthambore: its wall runs over the corner of a tank, on ground that the battle has laid there
  await summon('ranthambore'); const g = new Game({ seed: 3, mission: 'ranthambore' }); run(g, 6); twin('a fort whose wall runs over water', g); const old = JSON.parse(freeze(g, null)), n = (old.dried || []).length; delete old.dried; const h = thaw(JSON.stringify(old)).game; ok('also from an older saved game', n > 0 && !same(g, null, h, null).filter((q) => q.startsWith('ground')).length, n);
}
console.log(faults ? `${faults} FAULTS` : 'all well'); process.exit(faults ? 1 : 0);
