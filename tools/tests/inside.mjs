// node tools/tests/inside.mjs [battle|all] [parts|idle|hide|crowd|none] [easy|standard|hard] [seed]: people go into the houses of a battle, its leader first of all, and come out again.
// parts: the leader goes in, stays 60 seconds and comes out; goes in again and the game is saved and loaded; goes in and the house falls. idle: one order at the start, into the nearest
// house, and nothing more. hide: again into the next house as soon as he is outside. crowd: everybody who can. None of the three may ever win. none: not one order, to compare. LIMIT=<seconds> (default 3600).
import { Game } from '../../js/game.js';
import { CAMPAIGNS, summon } from '../../js/campaigns.js';
import { freeze, thaw } from '../../js/save.js';
const [which = 'all', part = 'parts', difficulty = 'standard', seed = '1'] = process.argv.slice(2), LIMIT = +(process.env.LIMIT || 3600);
if (which === 'all') { // several battles side by side, else it takes more than four minutes
  const { spawn } = await import('node:child_process'), { cpus } = await import('node:os'), left = CAMPAIGNS.flatMap((c) => c.chapters.map((q) => q.id)); let wrong = 0;
  await Promise.all(Array.from({ length: Math.max(2, cpus().length) }, async () => {
    while (left.length) { const id = left.shift(), out = await new Promise((done) => { let t = ''; const p = spawn(process.execPath, [process.argv[1], id, part, difficulty, seed]); p.stdout.on('data', (d) => t += d); p.stderr.on('data', (d) => t += d); p.on('close', (code) => { wrong += !!code; done(t); }); }); process.stdout.write(out.replace(/^(all right|\d+ wrong)\n/m, '')); }
  }));
  console.log(wrong ? `${wrong} wrong` : 'all right'); process.exit(wrong ? 1 : 0);
}
const ids = which === 'all' ? CAMPAIGNS.flatMap((c) => c.chapters.map((q) => q.id)) : which.split(','); let bad = 0;
const run = (g, secs, until = () => false) => { const end = g.time + secs; while (g.time < end && !g.over && !until()) { g.tick(1 / 30); g.events.length = 0; } };
const men = (g) => g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && !e.fled), homes = (g) => g.ents.filter((e) => e.kind === 'building' && e.owner === 0 && g.shelters(e) && e.def.room);
const king = (g) => men(g).find((u) => g.ruler(u)) || men(g).find((u) => u.def.hero && g.walksIn(u)) || men(g).find((u) => g.walksIn(u) && u.type !== 'villager');
const go = (g, u) => { if (!u || !g.cmdEnter([u])) return false; run(g, 400, () => u.dead || u.housed || !u.order || u.order.t !== 'enter'); return !!u.housed; };
for (const id of ids) {
  await summon(id); const fresh = () => new Game({ seed: +seed, difficulty, mission: id }); let g = fresh();
  if (!homes(g).length) { if (which !== 'all') console.log(id, 'has no house of its own'); continue; }
  if (part !== 'parts') {
    while (!g.over && g.time < LIMIT) {
      if (part === 'none') { run(g, 10); continue; } if (part === 'crowd') g.cmdEnter(men(g).filter((u) => !u.housed && g.walksIn(u) && !(u.order && u.order.t === 'enter')));
      else { const u = men(g).find((q) => g.ruler(q)) || king(g); if (u && !u.housed && (part === 'hide' || g.time < 3) && !(u.order && u.order.t === 'enter')) g.cmdEnter([u]); }
      run(g, part === 'crowd' ? 10 : 3);
    }
    const won = g.over === 'victory'; bad += won; console.log(won ? 'BAD' : 'ok ', id, difficulty, part, seed, '->', g.over || 'NO END', g.task.end || '', `${(g.time / 60).toFixed(1)} min`, `men ${men(g).length} inside ${men(g).filter((u) => u.housed).length} houses ${homes(g).length} foes ${g.ents.filter((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.fled).length}`); continue;
  }
  const wrong = [], ok = (what, v) => { if (!v) wrong.push(what); }, listed = (g, u) => g.ents.includes(u) && g.byId.get(u.id) === u, lost = (g, u) => (g.task.leaders || []).some((l) => l.id === u.id && (l.out || l.away));
  run(g, 1.5); let u = king(g); const pop = g.players[0].pop, type = u.type;
  if (!go(g, u)) { ok(`${type} does not get in (${g.over || (u.dead ? 'dead' : u.order ? u.order.t : 'no order')}, ${homes(g).length} houses)`, false); }
  else {
    let b = g.byId.get(u.housed); const hp = u.hp = u.maxHp * 0.5; ok('one inside', b.guests.length === 1 && b.guests[0] === u); run(g, 60);
    ok('ended: ' + g.over + ' ' + g.task.end, !g.over); ok('still on the list', listed(g, u) && !u.dead && !lost(g, u)); ok('still inside', u.housed === b.id || b.dead); ok('gets well', u.hp > hp); ok('nobody meets him', !g.grid.some((c) => c.includes(u)));
    g.cmdOut(b); ok('is out', !u.housed && listed(g, u) && !b.guests.length && g.map.passableAt(u.x, u.y, 0)); run(g, 1); ok('stays out', !u.housed); ok('rides again', u.type === type && g.players[0].pop >= pop - 40);
    g = fresh(); run(g, 1.5); u = king(g); if (go(g, u)) { // saved while inside
      const others = men(g).filter((q) => q !== u && g.walksIn(q)).slice(0, 2); b = g.byId.get(u.housed); g.cmdEnter(others, b); run(g, 90, () => others.every((q) => q.housed)); run(g, 1); const n = b.guests.length, all = g.ents.length, m = men(g).length;
      const r = thaw(freeze(g, null)).game, v = r.byId.get(u.id), h = r.byId.get(b.id); ok(`saved: ${n} inside, then ${h.guests && h.guests.length}`, h.guests && h.guests.length === n && h.guests.includes(v)); ok('saved: nobody twice', men(r).length === m && new Set(r.ents.map((e) => e.id)).size === r.ents.length && all >= r.ents.length);
      run(r, 5); ok('saved: still inside', v.housed === h.id && !v.dead); r.cmdMove([v], h.x + 6, h.y + 6); run(r, 1); ok('an order brings him out', !v.housed && h.guests.length === n - 1 && v.order);
      ok('fall: before', !!u.housed); const inn = [...b.guests]; const w = thaw(freeze(g, null)).game, hb = w.byId.get(b.id); g.kill(b, 1); w.cmdOut(hb); w.kill(hb, 1); w.checkVictory(); g.checkVictory(); ok('the end is not that of the house alone', w.over === g.over); ok('the house falls: all outside and alive', inn.every((q) => !q.dead && !q.housed && listed(g, q) && Math.hypot(q.x - b.x, q.y - b.y) < 9)); if (g.over) { console.log('ok ', id, type, `(the battle hangs on this ${b.type}: ${g.task.end})`); continue; } run(g, 1);
      const foe = g.addUnit('swordsman', 1, u.x + 3, u.y + 3); // whoever is after him goes for the house
      const c = homes(g).find((q) => q !== b); if (c && !u.dead) { g.cmdAttack([foe], u); u.housed = c.id; (c.guests ||= []).push(u); u.order = u.path = null; u.px = u.x; u.py = u.y; g.doAttack(foe, foe.order || { t: 'attack', id: u.id }, 1 / 30); ok('the enemy goes for the house', foe.order && (foe.order.id === c.id || foe.order.breach)); }
    }
  }
  bad += !!wrong.length; console.log(wrong.length ? 'BAD' : 'ok ', id, type, wrong.join('; '));
}
console.log(bad ? `${bad} wrong` : 'all right'); process.exit(bad ? 1 : 0);
