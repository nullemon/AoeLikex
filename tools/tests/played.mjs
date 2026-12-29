// node tools/tests/played.mjs: the faults a player by mouse found (docs/writing/PLAYED.md), each with its check
import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js';
let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (more ? '  (' + more + ')' : '')); if (!yes) bad++; };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), run = (g, s, each) => { for (let i = 0; i < s * 20 && !g.over; i++) { g.tick(1 / 20); if (each) each(g); g.events.length = 0; } };
const men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && e.owner === o && !e.dead);
const begun = (g) => { if (g.task.village && g.task.village.t0 === null) g.mission.act(g, 'village'); return g; }; // the village is built, the battle begins
const lines = (g) => g.mission.tasks(g).map((t) => t.text || t).join(' | ');

{ // 1. Haldighati: Man Singh, led out of the fight by his guard, does not stand among the Maharana's men, and the panel says where he is
  await summon('haldighati'); const g = begun(new Game({ seed: 3, difficulty: 'standard', mission: 'haldighati' })); run(g, 6);
  const man = men(g, 1).find((u) => u.type === 'mansingh'), camp = { x: man.x, y: man.y }; man.hp = man.maxHp * 0.5; run(g, 3);
  ok('Haldighati: pressed before the last act, Man Singh is led away', man.fled && man.away); ok('Haldighati: the panel says so', /led Kunwar Man Singh away/.test(lines(g)), lines(g));
  const mine = men(g, 0).filter((u) => !u.def.hero).slice(0, 8); for (const [k, u] of mine.entries()) { u.x = u.px = camp.x + 1 + (k % 4); u.y = u.py = camp.y + 2 + (k >> 2); u.order = null; u.path = null; }
  for (const u of men(g, 1)) if (u !== man && far(u, camp) < 14) g.kill(u);
  g.cmdAttack(mine, man); ok('Haldighati: an order to strike him while he is led away is a walk, not a fight that never ends', mine.every((u) => !u.order || u.order.t !== 'attack'));
  let near = 0, all = 0; run(g, 60, () => { if (g.time > 40) { all++; if (mine.some((u) => !u.dead && far(u, man) < 3)) near++; } });
  ok('Haldighati: he does not stand in the middle of our men', near < all * 0.1, `beside our men ${Math.round(100 * near / Math.max(1, all))} % of the time, ${Math.round(far(man, camp))} steps from his camp`);
}
{ // 2 and 3. Purandar: the bends fill and can be seen; an order to attack a tent burns it
  await summon('purandar'); let g = begun(new Game({ seed: 3, difficulty: 'standard', mission: 'purandar' })); const most = [0, 0, 0], when = [0, 0, 0]; let seen = 0;
  run(g, 230, () => { const r = g.mission.rings(g); seen = Math.max(seen, r.length); r.forEach((q, k) => { const n = men(g, 1).filter((u) => !u.fled && far(u, q) < q.r).length; if (n > most[k]) { most[k] = n; when[k] = Math.round(g.time); } }); });
  ok('Purandar: each heap shows the ring of its bend', seen === 3); ok('Purandar: the first attack fills every bend', most.every((n) => n >= 8), most.map((n, k) => `${n} men at ${when[k]} s`).join(', '));
  const tile = (q) => g.players[0].visible[Math.floor(q.y) * g.map.size + Math.floor(q.x)] === 1; g = begun(new Game({ seed: 3, difficulty: 'standard', mission: 'purandar' })); run(g, 5);
  ok('Purandar: the player sees every bend, to the edge of its ring, from the start', g.mission.rings(g).every((q) => [[0, 0], [5, 0], [-5, 0], [0, 5], [0, -5]].every(([a, b]) => tile({ x: q.x + a, y: q.y + b }))));
  const T = g.task; for (const u of men(g, 1)) if (!u.def.unarmed && u.type !== 'camp') g.kill(u); T.wave = 3; T.beaten = 1; T.next = 1e9; run(g, 2);
  const tents = g.ents.filter((e) => e.type === 'camp' && !e.dead), us = men(g, 0).filter((u) => !u.def.hero).slice(0, 4); ok('Purandar: three tents stand', tents.length === 3);
  for (const u of us) { u.x = u.px = tents[0].x + 9; u.y = u.py = tents[0].y + 9; } g.cmdAttack(us, tents[0]); run(g, 60);
  ok('Purandar: men ordered to attack a tent go to it and burn it', tents[0].dead && T.burnt === 1, `burnt ${T.burnt}`); ok('Purandar: the panel says how a tent burns', /set it on fire/.test(lines(g)));
}
{ // 4. open match: idle soldiers in sight come when a house of their town is attacked
  const g = new Game({ seed: 7, size: 120, difficulty: 'standard', place: 'ganges', age: 2 }), s = g.map.starts[0]; let at = null;
  for (let r = 10; r < 34 && !at; r++) for (let a = 0; a < 60 && !at; a++) { const x = Math.round(s.x + Math.cos(a / 9.5) * r), y = Math.round(s.y + Math.sin(a / 9.5) * r); if (g.map.areaFree(x - 4, y - 4, 9)) at = [x, y]; }
  const house = g.addBuilding('house', 0, at[0], at[1], true), guard = [0, 1, 2].map((k) => g.addUnit('swordsman', 0, at[0] - 9 + k, at[1] + 9)), foe = g.addUnit('swordsman', 1, at[0] + 3, at[1] + 1); foe.hp = foe.maxHp = 4000;
  const d0 = far(guard[0], house); g.cmdAttack([foe], house); let came = 0; run(g, 30, () => { if (guard.some((u) => far(u, foe) < 2.5)) came = came || g.time; });
  ok('open match: soldiers standing idle in sight defend a house that is attacked', came > 0, `they stood ${d0.toFixed(1)} steps away and were there after ${came ? came.toFixed(0) : '-'} s`);
  const tower = g.ents.find((e) => e.kind === 'building' && e.owner === 1 && !e.dead && e.def.atk > 0 && e.built), w = g.addUnit('villager', 0, at[0] - 8, at[1] + 10), sw = g.addUnit('swordsman', 0, at[0] - 7, at[1] + 10);
  if (tower) { g.events.length = 0; g.cmdAttack([w, sw], tower); ok('open match: villagers refuse to attack a building that shoots, soldiers go, and the player is told', (!w.order || w.order.t !== 'attack') && sw.order && sw.order.t === 'attack' && g.events.some((e) => e.type === 'say' && /will not attack/.test(e.text))); sw.order = null; } else console.log('     (no enemy building that shoots on this land)');
  const v = g.addUnit('villager', 0, at[0] - 9, at[1] + 10); run(g, 3); ok('open match: villagers do not run at the attacker', !v.order || v.order.t !== 'attack');
}
{ // 5. open match: a villager whose trees are cut down goes on to the next ones nearby; when none are near he waits, and the player is told
  const g = new Game({ seed: 7, size: 120, difficulty: 'standard', place: 'ganges', age: 2 }), s = g.map.starts[0], woods = () => g.ents.filter((e) => !e.dead && e.res === 'wood' && e.kind !== 'building' && e.amount > 0);
  const t = woods().sort((a, b) => far(a, s) - far(b, s))[0], v = g.addUnit('villager', 0, t.x + 1.5, t.y + 1.5); let next = null;
  for (const e of woods()) if (e !== t) { const d = far(e, t); if (!next && d > 12.5 && d < 15.5) next = e; else if (d < 17) { e.amount = 0; g.exhaust(e); } }
  g.cmdGather([v], t); t.amount = 3; let told = 0; const each = () => { told += g.events.filter((e) => e.type === 'idles' && e.why === 'spent').length; };
  if (next) { run(g, 40, each); ok('open match: the villager goes on to trees 13 to 15 steps away', v.order && v.order.t !== 'return' ? v.order.id === next.id : !!(v.order && v.order.then && v.order.then.id === next.id) || woods().includes(next) && !!v.order, `${far(next, t).toFixed(1)} steps`); ok('open match: no notice while he has work', told === 0); for (const e of woods()) if (far(e, t) < 34) { e.amount = 0; g.exhaust(e); } }
  else console.log('     (no trees at 13 to 15 steps on this land: the first half is not tried)');
  run(g, 60, each); ok('open match: with nothing of the kind near he waits without work', !v.order); ok('open match: and the player is told once, quietly', told === 1, `${told} notices`);
}
{ // 6. whoever gives no order does not win: at Chittor the masons wait for the player's word (the practice players' "idle" plans measure the whole battle: 0 of 6 on each level, also at Ranthambore, where only men who were sent carry torches)
  await summon('chittor'); const g = begun(new Game({ seed: 3, difficulty: 'standard', mission: 'chittor' })); run(g, 84); const masons = men(g, 0).filter((u) => u.mason) /* the village's own villagers are not masons */, open = g.ents.filter((e) => e.type === 'wall' && e.owner === 0 && !e.dead && !e.built);
  ok('Chittor: a piece of wall is open in the first night', open.length > 0, `${open.length} pieces`); ok('Chittor: without a word the masons wait', !g.task.sent && masons.every((u) => !u.order || u.order.t !== 'build')); ok('Chittor: the panel says so', /masons.* wait: send them to a gap/.test(lines(g)), lines(g));
  if (open.length) { g.cmdBuild(masons.slice(0, 1), open[0]); run(g, 3); ok('Chittor: one mason sent, and all go to work', !!g.task.sent && masons.filter((u) => u.order && u.order.t === 'build').length === masons.length, `${masons.filter((u) => u.order && u.order.t === 'build').length} of ${masons.length} at work`); }
}
{ // 7. six battles could be won without one order (docs/writing/LEVELS-all.md). Five open with a village now (docs/campaign-start.md, js/missions/village.js); at the Pass the men have halted behind it. Whole games: node tools/tests/village.mjs <battle> all idle
  for (const id of ['hydaspes', 'narmada', 'khatoli', 'narrai2', 'kolhapur']) {
    await summon(id); const g = new Game({ seed: 3, difficulty: 'standard', mission: id }), V = g.task.village, name = g.mission.title, own = men(g, 0), p = g.players[0];
    const hall = g.ents.find((e) => e.kind === 'building' && e.owner === 0 && e.type === 'town' && !e.fled), soldiers = own.filter((u) => u.type !== 'villager' && !u.def.unarmed && !u.def.hero).length, folk = own.filter((u) => u.type === 'countryfolk');
    ok(`${name}: opens with a hall, villagers and goods`, !!V && !!hall && own.filter((u) => u.type === 'villager').length >= 8 && p.res.food >= 500 && p.res.wood >= 400, `${own.filter((u) => u.type === 'villager').length} villagers, food ${p.res.food}, wood ${p.res.wood}`);
    ok(`${name}: only a guard stands`, soldiers >= 8 && soldiers <= 40, `${soldiers} soldiers`); ok(`${name}: building and training are open`, !g.mission.nobuild && !g.mission.notrain && g.trains(hall).includes('villager') && (g.lastAge === p.age || id === 'hydaspes')); // no battle outgrows its age; the Hydaspes may reach the second, as before
    run(g, 20); ok(`${name}: the battle waits while the village is built, and the panel says so`, V.t0 === null && !g.over && /Gather, build and train/.test(lines(g)) && g.mission.acts(g).some((a) => a.key === 'village'), lines(g));
    if (folk.length) { const f = folk[0], v = men(g, 0).find((u) => u.type === 'villager'), n = men(g, 0).filter((u) => u.type === 'villager').length; v.x = v.px = f.x + 2; v.y = v.py = f.y + 2; v.order = null; v.path = null; run(g, 3); ok(`${name}: villagers of the country join when somebody comes to them`, men(g, 0).filter((u) => u.type === 'villager').length > n && !men(g, 0).some((u) => u.type === 'countryfolk' && far(u, f) < 3)); }
    g.mission.act(g, 'village'); run(g, 3); ok(`${name}: the button begins the battle`, V.t0 !== null && !/Gather, build and train/.test(lines(g)), lines(g));
  }
  await summon('pavankhind'); const g = new Game({ seed: 3, difficulty: 'easy', mission: 'pavankhind' }); run(g, 6); ok('The Pass: opens with a village, and the panel says so', !!g.task.village && /Gather, build and train/.test(lines(g)), lines(g)); begun(g); const us = men(g, 0).filter((u) => u.type !== 'villager' && u.type !== 'countryfolk'), east = Math.max(...us.map((u) => u.x)); run(g, 20); // the word comes after fourteen seconds
  ok('The Pass: the men have halted behind the pass and hold their ground', us.every((u) => u.firm) && /stands open/.test(lines(g)), lines(g)); for (let k = 0; k < 120 && !g.over; k++) run(g, 10); // until it is over
  ok('The Pass: without an order nobody goes forward, and it is not won (Easy)', g.over !== 'victory' && Math.max(...men(g, 0).map((u) => u.x)) < east + 3, `${g.over}, ${g.task.end}, after ${Math.round(g.time)} s`);
}
console.log(bad ? `${bad} faults` : 'all well'); process.exit(bad ? 1 : 0);
