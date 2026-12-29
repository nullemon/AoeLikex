// node tools/tests/to_zero.mjs [part/parts] [battle ...]: every leader of the other side who can be struck loses health with every blow until nothing is left, and is then out of the fight; nobody is held at half, and the battle goes on without an error.
import { Game } from '../../js/game.js'; import { CAMPAIGNS, summon } from '../../js/campaigns.js';
const args = process.argv.slice(2), sh = (args[0] || '').match(/^(\d+)\/(\d+)$/), all = CAMPAIGNS.flatMap((c) => c.chapters.map((x) => x.id)), ids = sh ? all.filter((_, i) => i % +sh[2] === +sh[1] - 1) : args.length ? args : all;
let bad = 0; const no = (...a) => { bad++; console.log('NO', ...a); };
for (const id of ids) {
  await summon(id); const g = new Game({ seed: 3, difficulty: 'standard', mission: id }), out = []; let begun = false; const keep = () => { for (const e of g.ents) if (e.owner === 0 && !e.dead) e.hp = e.maxHp; }, done = new Set();
  for (const until of [60, 420, 800]) {
    while (!g.over && g.time < until) { g.tick(1 / 15); g.events.length = 0; keep(); if (!begun && g.time > 45 && g.task.village && g.task.village.t0 === null) { begun = true; g.mission.act(g, 'village'); } }
    if (g.over) break;
    for (const u of g.ents.filter((e) => e.kind === 'unit' && e.owner > 0 && g.foe(0, e.owner) && e.def.hero && !e.dead && !e.fled && !e.housed && !e.spared && !done.has(e.id))) {
      done.add(u.id); const p = g.map.nearestPassable(Math.floor(u.x) + 2, Math.floor(u.y), 6); if (!p || g.over) continue; const man = g.addUnit('swordsman', 0, p[0] + 0.5, p[1] + 0.5); let low = u.hp, stuck = 0, n = 0; const from = Math.round(u.hp / u.maxHp * 100);
      for (; n < 600 && !g.over && !u.dead && !u.fled && u.owner; n++) { const was = u.hp; g.damage({ ...man.def, atk: Math.max(20, u.maxHp / 25) }, 0, man, u); for (let k = 0; k < 3; k++) { g.tick(1 / 15); keep(); } if (u.hp >= low - 0.5) stuck++; low = Math.min(low, u.hp); }
      const end = !u.owner ? 'joins us' : u.dead ? 'dead' : u.fled ? 'zero' : 'STANDS'; if (g.byId.get(man.id)) g.kill(man); for (let k = 0; k < 15 * 12 && !g.over; k++) { g.tick(1 / 15); keep(); }
      out.push(`${u.type} ${end}${u.retired ? ' gone' : u.away ? ' led away' : ''} ${n}`); if (end === 'STANDS' || n > 45) no(id, until, u.type, end, 'lowest', Math.round(low), 'of', u.maxHp, 'held', stuck); if (!g.over && !u.dead && !u.fled && !u.away && u.owner && end !== 'STANDS') out.push(`(${u.type} stands again ${Math.round(u.hp / u.maxHp * 100)}%)`);
    }
  }
  console.log('done', id, Math.round(g.time), g.over || '', '|', out.join(', '));
}
console.log(bad ? `${bad} faults` : 'all well'); process.exit(bad ? 1 : 0);
