// node tools/tests/turns.mjs [battle ...]: js/missions/turns.js. Each of the four turns begins, can be used, passes when nobody cares, and survives saving; none of them costs anything or ends the match.
const { summon } = await import('../../js/campaigns.js'), { Game } = await import('../../js/game.js'), { freeze, thaw } = await import('../../js/save.js'), { goOn, goals } = await import('../../js/missions/goon.js'), { put, raise } = await import('../../js/missions/kit.js');
let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (more !== '' ? `  (${more})` : '')); if (!yes) bad++; };
for (const id of process.argv.length > 2 ? process.argv.slice(2) : ['palkhed', 'kanchi']) { await summon(id);
  for (const use of [0, 1]) {
    let g = new Game({ seed: 1, mission: id, difficulty: 'standard' }), says = []; const run = (s, f) => { for (let k = 0; k < s * 10 && !g.over; k++) { g.tick(0.1); for (const e of g.events.splice(0)) if (e.type === 'say') says.push(e.text); if (f && k % 10 === 0 && f()) return true; } return false; };
    run(1); g.mission.act(g, 'village'); run(2); g.over = 'victory'; g.task.end = 'x'; goOn(g, g.task.village, 'Won', true, g.mission.village); const S = () => g.task.village.free, h = () => g.ents.find((e) => e.type === 'town' && e.owner === 0 && !e.dead); if (!h()) { const u = g.ents.find((e) => e.owner === 0 && e.kind === 'unit' && !e.dead); raise(g, 'town', 0, u.x + 5, u.y + 5); }
    put(g, 'spearman', 0, h().x, h().y + 7, 30, 8); for (const u of g.ents) if (u.owner === 0) { u.maxHp *= 40; u.hp = u.maxHp; } g.time = S().t + 325; S().wave = 1; const seen = [];
    for (let n = 0; n < 4; n++) {
      S().turn && (S().turn.next = g.time); if (!run(60, () => { S().next = g.time + 200; for (const u of g.ents) if (u.owner === 1 && u.sent) u.dead = true; return S().turn && S().turn.now; })) { if (S().turn.n >= 4) break; continue; }
      const T = S().turn.now, kind = T.kind; seen.push(kind); const line = goals(g).map((x) => x.text || x).join(' / '); ok(`${id}: ${kind} begins and stands among the goals`, /Carts|flee|captain|silent/.test(line)); 
      if (!use) { g = thaw(freeze(g, null)).game; const q = S().turn.now; ok(`${id}: ${kind} is still there after loading`, q && q.kind === kind); ok(`${id}: ${kind} passes by itself`, run(460, () => { S().next = Math.max(S().next, g.time + 60); return !S().turn.now; }) && !g.over, says.at(-1)); continue; }
      const men = g.ents.filter((u) => u.owner === 0 && u.type === 'spearman' && !u.dead), gold = g.players[0].res.iron, next = S().next;
      if (kind === 'carts') { for (const c of T.carts) g.cmdAttack(men, g.byId.get(c)); for (const u of men.slice(0, 6)) { const c = g.byId.get(T.carts[0]); u.x = c.x + 4; u.y = c.y; } ok(`${id}: a cart is taken`, run(60, () => S().turn.now === null || S().turn.now.had > 0) && g.players[0].res.iron >= gold + 200); }
      if (kind === 'captain') { const a = g.byId.get(T.captain); g.kill(a); run(2); ok(`${id}: without the captain the next attack is later`, S().next > next + 100, Math.round(S().next - next)); }
      if (kind === 'people') { for (const u of T.ids) g.byId.get(u) && (g.byId.get(u).dead = true); ok(`${id}: the people arrive and stay`, run(200, () => !S().turn.now) && T.folk.every((i) => !g.byId.get(i).dead), says.at(-1)); }
      if (kind === 'gate') { const C = S().camps.find((c) => c.base === T.base), tw = g.ents.filter((b) => b.type === 'tower' && b.owner === 1 && !b.dead && Math.hypot(b.x - C.at.x, b.y - C.at.y) < 26); for (const u of men.slice(0, 8)) if (tw[0]) { u.x = tw[0].x + 3; u.y = tw[0].y + 3; } run(3); ok(`${id}: its towers are silent`, tw.every((b) => b.cooldown > 1)); }
      run(5); S().turn.now && run(460, () => !S().turn.now);
    }
    ok(`${id}: all four came`, seen.length === 4, seen.join()); ok(`${id}: the match goes on`, !g.over, g.over || '');
  } }
console.log(bad ? `${bad} BAD` : 'all well'); process.exit(bad ? 1 : 0);
