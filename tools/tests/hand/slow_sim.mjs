// The slow hand without the page, for many seeds in a short time: node tools/tests/hand/slow_sim.mjs <root of the game> <pratap|shivaji> <battle> <mode> <level> <seconds for one click> <seed> ...
// The plan of the practice player is asked, its orders are put together into orders for troops as in slow.cjs, and each of them costs three clicks (look, choose, order), four for a march that fights. It only helps to find numbers; the page itself has the last word.
const [B, who, id, mode, level, pace, ...seeds] = process.argv.slice(2); const { Game } = await import(B + '/js/game.js'), { MISSIONS } = await import(B + '/js/campaigns.js'), file = await import(B + `/js/missions/${who}.js`), P = await import(B + `/tools/tests/${who}_play.mjs`);
MISSIONS[id] ||= { id, title: id, ...file[id] }; const men = P.men || ((g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o)), C = +pace, out = []; let wins = 0;
for (const s of seeds) {
  const g = new Game({ seed: +s, difficulty: level, mission: id }), M = g.mission, act0 = M.act, F = file[id], run = (sec) => { for (let k = Math.round(sec * 30); k > 0 && !g.over; k--) { g.tick(1 / 30); g.events.length = 0; } }; let last = ''; run(8);
  while (!g.over && g.time < 1800) {
    const list = [], G = Object.create(g), pt = (v) => (Array.isArray(v) ? v : [v]);
    G.cmdMove = (us, x, y, fight) => { list.push({ k: 'move', us: pt(us), x, y, fight: !!fight }); }; G.cmdAttack = (us, e) => { if (e) list.push({ k: 'hit', us: pt(us), x: e.x, y: e.y, e }); }; G.cmdStop = (us) => { list.push({ k: 'stop', us: pt(us) }); };
    G.cmdGather = (us, e) => { list.push({ k: 'gather', us: pt(us), x: e.x, y: e.y, e }); }; G.cmdBuild = (us, e) => { list.push({ k: 'build', us: pt(us), x: e.x, y: e.y, e }); }; G.cmdTrain = (b, t) => { list.push({ k: 'train', us: [b], t }); }; G.placeBuilding = (o, t, x, y, us) => { list.push({ k: 'place', us: pt(us || []), t, x, y }); return {}; };
    const had = Object.getOwnPropertyDescriptor(F, 'act'); F.act = (q, key) => { if (key) list.push({ k: 'act', key }); }; if (M !== F) M.act = F.act; try { P.PLAY[id](G, mode, men(g, 0)); } finally { if (had) Object.defineProperty(F, 'act', had); if (M !== F) M.act = act0; }
    const L = []; for (const o of list) { const q = L.find((v) => v.k === o.k && (o.k === 'move' ? v.fight === o.fight && Math.hypot(v.x - o.x, v.y - o.y) < 4 : o.k === 'hit' ? Math.hypot(v.x - o.x, v.y - o.y) < 6 : false)); if (q) q.us.push(...o.us); else L.push(o); }
    L.sort((a, b) => (b.k === 'act') - (a.k === 'act') || (b.us?.length || 0) - (a.us?.length || 0)); if (!L.length) { run(C); continue; }
    const t0 = g.time; for (const o of L.slice(0, 4)) { if (g.over) break; const us = (o.us || []).filter((u) => !u.dead);
      if (o.k === 'act') { if (g.mission.acts(g).some((a) => a.key === o.key)) { run(C); act0.call(M, g, o.key); run(C); break; } continue; }
      const who_ = us.map((u) => u.id).sort().join(); run(who_ === last ? C : C * 2); last = who_; if (!us.length || g.over) continue;
      if (o.k === 'move') { g.cmdMove(us, o.x, o.y, o.fight); } else if (o.k === 'hit') { if (!o.e.dead) g.cmdAttack(us, o.e); } else if (o.k === 'stop') g.cmdStop(us); else if (o.k === 'gather') g.cmdGather(us, o.e); else if (o.k === 'build') g.cmdBuild(us, o.e); else if (o.k === 'train') g.cmdTrain(us[0], o.t); else if (o.k === 'place') g.placeBuilding(0, o.t, o.x, o.y, us); run(C); } if (g.time === t0) run(C);
  }
  if (g.over === 'victory') wins++; out.push(`${g.over === 'victory' ? 'won' : g.over ? 'lost' : 'open'}${g.task.end ? ' ' + g.task.end : ''} ${Math.floor(g.time / 60)}:${String(Math.floor(g.time % 60)).padStart(2, '0')}`);
}
console.log(`${id} ${level} ${mode}: ${wins}/${seeds.length} | ${out.join(', ')}`);
