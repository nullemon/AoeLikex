// node tools/tests/freedom.mjs [part/parts] [battle ...]: in every battle, at several moments: an enemy with a weapon who stands on the field can be struck by whoever is sent at him, also by men who hold their ground;
// a leader sent somewhere goes there and stays there, and left alone strikes whoever comes near. Towers shoot at every enemy who shoots at them.
// A great gun of the story cannot be broken, but it must not go on shooting for ever: at the end of the test, with its guard beaten and men beside it, it has to be silent. (Narrai: its shots end with the battle's own story. The nailing itself is not tried here.)
// OPEN at Purandar (purandar1665 is red for good reason): the nails belong to the battle's own story, which ends at second 540; in the free war after it the three guns go on shooting, and nobody can strike or nail them. A line for everything that does not hold.
import { Game } from '../../js/game.js'; import { CAMPAIGNS, summon } from '../../js/campaigns.js';
const args = process.argv.slice(2), sh = (args[0] || '').match(/^(\d+)\/(\d+)$/), all = CAMPAIGNS.flatMap((c) => c.chapters.map((x) => x.id)), ids = sh ? all.filter((_, i) => i % +sh[2] === +sh[1] - 1) : args.length ? args : all;
let bad = 0; const no = (...a) => { bad++; console.log('NO', ...a); }, far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
for (const id of ids) {
  await summon(id); const g = new Game({ seed: 3, difficulty: 'standard', mission: id }), shot = new Map(), seen = new Set(), keep = () => { for (const e of g.ents) if (e.owner === 0 && !e.dead) e.hp = e.maxHp; };
  const shoot = g.shoot, all = {}; g.shoot = function (a, b, ...r) { if (a && a.kind === 'unit' && a.owner > 0) all[a.id] = (all[a.id] || 0) + 1; if (a && a.kind === 'unit' && a.owner > 0 && a.fled && b && b.owner === 0) shot.set(a.type, [Math.round(g.time), (shot.get(a.type)?.[1] || 0) + 1]); return shoot.call(this, a, b, ...r); };
  let begun = false; const errors = [];
  for (const until of [40, 420, 700, 1000]) {
    while (!g.over && g.time < until) { g.tick(1 / 15); g.events.length = 0; keep(); if (!begun && g.time > 45 && g.task.village && g.task.village.t0 === null) { begun = true; g.mission.act(g, 'village'); } }
    if (g.over) break;
    // the leader goes where he is sent
    const lord = g.ents.find((e) => g.ruler(e) && !e.dead && !e.housed && !e.def.boat && !e.swim && !e.climb);
    if (lord && until < 700) { let to = null; for (const r of [14, 10, 7]) for (let k = 0; k < 12 && !to; k++) { const x = lord.x + Math.cos(k / 2) * r, y = lord.y + Math.sin(k / 2) * r; if (g.map.passableAt(x, y) && g.map.lineClear(lord.x, lord.y, x, y)) to = { x, y }; }
      if (to) { g.cmdMove([lord], to.x, to.y, false); for (let n = 0; n < 15 * 25 && !g.over; n++) { g.tick(1 / 15); keep(); } if (!lord.dead && far(lord, to) > 5 && !(lord.order && lord.order.t === 'attack')) no(id, until, lord.type, 'did not go or did not stay', far(lord, to).toFixed(1), JSON.stringify(lord.order)?.slice(0, 90)); } }
    // each kind of enemy with a weapon, struck by three swordsmen put beside him, who hold their ground
    for (const foe of g.ents.filter((e) => e.kind === 'unit' && e.owner > 0 && !e.dead && !e.housed && g.foe(0, e.owner) && e.def.atk > 0 && !e.def.boat && !e.swim && !e.behind && !e.spared)) {
      if (g.over) break; const key = foe.type + (foe.fled ? ' (fled)' : ''); if (seen.has(key) || foe.dead) continue; seen.add(key); if (foe.fled) continue;
      const men = []; for (let k = 0; k < 3; k++) { const s = g.map.nearestPassable(Math.floor(foe.x + 3 * Math.cos(k * 2)), Math.floor(foe.y + 3 * Math.sin(k * 2)), 5); if (s) { const u = g.addUnit('swordsman', 0, s[0] + 0.5, s[1] + 0.5); if (u) { u.firm = u.holds = 1; u.maxHp = u.hp = 9000; men.push(u); } } }
      if (!men.length) continue; const hp = foe.hp; g.cmdStance(men, false); g.cmdAttack(men, foe); let hurt = false; for (let n = 0; n < 15 * 14 && !hurt && !g.over; n++) { g.tick(1 / 15); keep(); hurt = foe.dead || foe.hp < hp; }
      if (!hurt && !foe.fled && !foe.housed && men.some((u) => far(u, foe) < 6)) no(id, until, 'cannot be struck:', foe.type, far(men[0], foe).toFixed(1), JSON.stringify(men[0].order)?.slice(0, 80)); for (const u of men) { if (g.byId.get(u.id)) { u.def = { ...u.def }; g.kill(u); } }
    }
  }
  const dumb = new Set(); for (const t of shot.keys()) { // the guard is beaten, six men stand beside the gun: within 40 seconds it is silent, and it stays silent for the next 20
    if (g.over) break; const gun = g.ents.find((e) => e.type === t && e.owner > 0 && e.fled && !e.dead && e.def.cls === 'gun'); if (!gun) continue;
    const alone = () => { for (const e of g.ents) if (e.kind === 'unit' && e.owner > 0 && e !== gun && !e.dead && far(e, gun) < 14 && e.def.cls !== 'gun') g.kill(e); }, men = []; alone();
    for (let k = 0; k < 6; k++) { const s = g.map.nearestPassable(Math.floor(gun.x + 1.6 * Math.cos(k)), Math.floor(gun.y + 1.6 * Math.sin(k)), 4); if (s) men.push(g.addUnit('swordsman', 0, s[0] + 0.5, s[1] + 0.5)); }
    for (const u of men) u.maxHp = u.hp = 9000; g.cmdAttack(men, gun); let before = 0; for (let n = 0; n < 15 * 60 && !g.over; n++) { if (n % 15 === 0) alone(); if (n === 15 * 40) before = all[gun.id] || 0; g.tick(1 / 15); g.events.length = 0; keep(); }
    if (g.over || gun.dead || gun.owner === 0 || (all[gun.id] || 0) === before) { dumb.add(t); console.log('     ', id, t, 'cannot be broken, and is silent in the end'); }
  }
  for (const [t, [s, n]] of shot) if (n > 5 && !dumb.has(t)) no(id, s, n, t, 'shoots, but nobody may strike at it, and it is not silent in the end, even with men beside it');
  console.log('done', id, Math.round(g.time), g.over || '');
}
console.log(bad ? `${bad} faults` : 'all well'); process.exit(bad ? 1 : 0);
