const lib = require('./lachit_lib.cjs'), dir = (process.env.SHOTS || require('os').tmpdir() + '/hand') + '/e'; require('fs').mkdirSync(dir, { recursive: true });
(async () => {
  const H = await lib.open('Lachit Borphukan', 'The Wall of Earth', ['itakhuli'], process.env.LEVEL || 'Standard', dir), P = H.p; await H.shot('story');
  await H.begin(); let lastShot = -99, n = 0, part = 0, since = 0, sent = {}; const pend = {};
  const S = () => H.q(`() => { const g = app.game, T = g.task, B = g.mission.places.BANK, O = 29; return { time: g.time, part: T.part, left: T.left, letters: T.letters, read: !!T.read, att: T.att ? T.att.k : -1, holes: (T.holes || []).map(([k, i]) => [B[k].tiles[i][0] + 0.5, B[k].tiles[i][1] + 0.5]), gaps: B.map((s, k) => ({ x: s.at.x - O, y: s.at.y - O, bx: s.behind.x - O, by: s.behind.y - O, open: s.gap.length - T.gap[k].n, hands: T.gap[k].hands || 0 })), HANDS: g.mission.places.HANDS, REACH: g.mission.places.REACH, over: g.over, end: T.end }; }`);
  const snap = async (tag) => { const t = await H.time(); await H.shot(`${String(Math.round(t)).padStart(3, '0')}_${tag}`); lastShot = t; };
  const back = (G, d) => { const l = Math.hypot(G.bx - G.x, G.by - G.y); return [G.x + (G.bx - G.x) * d / l, G.y + (G.by - G.y) * d / l]; };
  await H.wait(5); await snap('tour'); await H.wait(9); await snap('start'); await H.news();
  const c0 = await H.units('(e) => e.basket'); await H.look(c0[0].x, c0[0].y); await H.wait(1); await snap('carriers');
  for (;;) {
    await H.wait(2.5); const s = await S(); await H.news(); if (s.over) break; n++; if (s.part !== part) { part = s.part; since = s.time; console.log(Math.round(s.time), 'part', part, await H.tasks()); }
    H.FAST = !(s.time < 125 || s.time < since + 40); if (s.time - lastShot > 28) { if (s.part !== 1 && s.att >= 0) await H.look(s.gaps[s.att].x, s.gaps[s.att].y); await snap('p' + s.part); }
    if (s.part === 1) {
      if (await H.act('Send a letter')) { console.log(Math.round(s.time), 'letter sent'); await H.wait(1); await snap('letter'); }
      // carriers who stand about: a box round one cluster of them, and into the ring that lacks hands
      const idle = await H.units(`(e) => e.basket && (!e.order || e.order.t === 'wait') && !app.game.mission.places.BANK.some((s, k) => app.game.task.gap[k].n < s.gap.length && Math.hypot(e.x - s.at.x, e.y - s.at.y) < ${s.REACH})`);
      const want = [s.HANDS, 6, s.HANDS], need = s.gaps.map((G, k) => ({ k, G })).filter(({ G, k }) => G.open && G.hands + (pend[k] || 0) < want[k]);
      if (idle.length && need.length && n % 2 === 0) { const u = idle[0], near = idle.filter((v) => Math.hypot(v.x - u.x, v.y - u.y) < 7).slice(0, 12), ids = near.map((v) => v.id), to = need.sort((a, b) => Math.hypot(a.G.x - u.x, a.G.y - u.y) - Math.hypot(b.G.x - u.x, b.G.y - u.y) + (a.k === 1 ? 30 : 0) - (b.k === 1 ? 30 : 0))[0], room = want[to.k] - to.G.hands - (pend[to.k] || 0); near.length = Math.min(near.length, room); ids.length = near.length; pend[to.k] = (pend[to.k] || 0) + near.length; setTimeout(() => { pend[to.k] -= near.length; }, 45000);
        await H.look(u.x, u.y); const k = await H.box(`(e) => ${JSON.stringify(ids)}.includes(e.id)`, 14); const [sx, sy] = await H.at(to.G.x, to.G.y); if (sx > 5 && sx < 1915 && sy > 45 && sy < 905) await H.send(to.G.x, to.G.y); else { await H.mini(to.G.x, to.G.y); } console.log(Math.round(s.time), 'carriers', k, '-> gap', to.k); if (!sent.c) { sent.c = 1; await snap('boxed'); } }
      if (s.left < 55 && !sent.army) { sent.army = 1; await P.click('#btn-army'); await H.look(s.gaps[2].x, s.gaps[2].y); await H.send(...back(s.gaps[2], 4)); await snap('army'); }
    } else if (s.part === 2 || s.part === 4) {
      const G = s.gaps[s.att]; if (n % 3 === 0) { await H.look(G.x, G.y); if (await H.panel('Archer')) await H.send(...back(G, 3)); if (await H.panel('Matchlock')) await H.send(...back(G, 3.5)); const hole = s.holes[0]; if (await H.panel('Spearman')) { if (hole) await H.mini(hole[0] + (G.bx - G.x) * 0.25, hole[1] + (G.by - G.y) * 0.25); else await H.send(...back(G, 6)); } if (await H.panel('Swords')) { if (hole) await H.mini(hole[0] + (G.bx - G.x) * 0.3, hole[1] + (G.by - G.y) * 0.3); else await H.send(...back(G, 6.5)); } }
    } else if (s.part === 3) {
      const spot = s.holes[0] || null, G = s.gaps[s.att >= 0 ? s.att : 2]; if (n % 3 === 0) { const c = await H.units('(e) => e.basket'); if (c.length) { await H.look(c[0].x, c[0].y); await H.box('(e) => e.basket', 14); await H.mini(...(spot || [G.x, G.y])); } }
    }
  }
  await H.wait(3); await H.shot('end1'); await P.waitForTimeout(9000); await H.shot('end2'); console.log('OVER', JSON.stringify(await S()).slice(0, 300), await H.tasks()); await H.news(); await H.close();
})();
