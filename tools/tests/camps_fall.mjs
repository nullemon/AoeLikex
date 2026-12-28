// The main house of an enemy camp falls to men on foot (js/game.js AXES): 35 of the plainest men before each camp whose guard is beaten. Seconds until it has fallen.
const { summon } = await import('../../js/campaigns.js'), { Game } = await import('../../js/game.js'), { goOn } = await import('../../js/missions/goon.js');
let bad = 0;
for (const id of process.argv.slice(2).length ? process.argv.slice(2) : ['bazbahadur', 'ahmednagar', 'narrai', 'khatoli']) { await summon(id); const g = new Game({ seed: 1, mission: id, difficulty: 'standard' }); g.tick(1 / 30); g.mission.act(g, 'village'); g.over = 'defeat'; g.task.end = 'x'; goOn(g, g.task.village, 'Lost', false, g.mission.village);
  const kind = ((g.mission.raises || {}).barracks || ['spearman'])[0]; g.task.village.free.next = 1e9;
  for (const C of g.task.village.free.camps) { const h = g.byId.get(C.hall); for (const e of g.ents) if (e.owner === 1 && (e.kind === 'unit' || (e.base && e !== h && e.type !== 'town' && e.def.atk))) e.dead = true; g.ents = g.ents.filter((e) => !e.dead);
    const men = Array.from({ length: 35 }, (_, k) => g.addUnit(kind, 0, C.at.x - 6 + k % 7, C.at.y + 3 + Math.floor(k / 7))); const t0 = g.time, hp = h.hp; g.cmdAttack ? g.cmdAttack(men, h) : g.cmdOrder(men, h); let t = 0;
    while (!h.dead && !h.fled && t < 300) { for (let k = 0; k < 30; k++) g.tick(1 / 30); t++; g.over = null; g.events.length = 0; for (const e of g.ents) if (e.owner === 1 && e.kind === 'unit') e.dead = true; g.ents = g.ents.filter((e) => !e.dead); }
    const ok = t < 200 && t > 15; if (!ok) bad++; console.log(ok ? 'ok  ' : 'BAD ', id, C.name, kind, h.type, Math.round(hp), 'health,', t, 's,', men.filter((m) => !m.dead).length, 'men left'); for (const m of men) m.dead = true; } }
console.log(bad ? bad + ' faults' : 'all well'); process.exit(bad ? 1 : 0);
