// The owner: "we only lose if our house is destroyed and our king is wounded". In every battle with a village: the leader falls and the hall stands: carried home and back again; only then the hall falls: the fight goes on;
// leader and hall both gone: lost. node tools/tests/leader_home.mjs [part/parts]
const { CAMPAIGNS, summon } = await import('../../js/campaigns.js'), { Game } = await import('../../js/game.js'), { freeze, thaw } = await import('../../js/save.js');
const [part, parts] = (process.argv[2] || '1/1').split('/').map(Number); let n = 0, bad = 0, seen = 0;
for (const c of CAMPAIGNS) for (const ch of c.chapters) { if (n++ % parts !== part - 1) continue; try { await summon(ch.id);
  let g = new Game({ seed: 1, mission: ch.id, difficulty: 'standard' }); if (!g.task.village) continue; const says = []; const run = (s) => { for (let k = 0; k < s * 30 && !g.over; k++) { g.tick(1 / 30); for (const e of g.events.splice(0)) if (e.type === 'say') says.push(e.text); } };
  g.mission.act(g, 'village'); run(3); const { goOn } = await import('../../js/missions/goon.js'); if (!g.task.village.free) { g.over = 'defeat'; g.task.end = 'xx'; goOn(g, g.task.village, 'A setback', false, g.mission.village); } g.task.village.free.next = g.time + 9999; run(2);
  const L = () => (g.task.leaders || []).filter((l) => !l.soft && !l.away), out = [], tent = !g.active.some((e) => e.owner === 0 && e.type === 'town'), hall = () => g.active.find((e) => e.kind === 'building' && e.owner === 0 && (e.type === 'town' || (tent && /^(camp|tent)/.test(e.type))) && !e.dead && !e.fled);
  if (!L().length) { console.log('--  ', ch.id, 'no leader'); continue; } if (!hall()) { console.log('--  ', ch.id, 'no hall'); continue; } seen++;
  for (const u of g.active) if (u.owner === 1 && u.kind === 'unit') u.fled = true; // nobody disturbs the measuring
  const l = L()[0]; g.kill(g.byId.get(l.id)); run(5); out.push(!g.over || 'lost at once'); out.push(!!l.down || 'not carried'); g = thaw(freeze(g, null)).game; g.mission.risks?.(g); run(80); const m = L()[0], u = g.byId.get(m.id); out.push((u && !u.dead && !m.out) || 'not back');
  g.kill(hall()); run(5); out.push(!g.over || 'lost with the leader alive'); g.kill(g.byId.get(L()[0].id)); run(3); out.push((g.over === 'defeat' && g.task.end === 'leader') || `not lost: ${g.over} ${g.task.end}`); const e = g.mission.ending(g); out.push(!!e[0] || 'no words');
  const w = out.filter((x) => x !== true); if (w.length) bad++; console.log(w.length ? 'BAD ' : 'ok  ', ch.id, w.join('; '), process.env.SAY ? e.join(' | ') + '\n' + says.join('\n') : ''); } catch (e) { bad++; console.log('ERR', ch.id, e.stack.split('\n').slice(0, 3).join(' ')); } }
console.log(seen, 'battles;', bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0);
