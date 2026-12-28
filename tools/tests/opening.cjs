// PORT=8123 node tools/tests/opening.cjs [battles]: when a battle opens, at least four tenths of the picture are land the player can see, not the dark of unknown country. The shelter in the forts of Ranthambore stands in the way like a well.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--mute-audio'] }); let bad = 0; const tell = (ok, what) => { if (!ok) bad++; console.log(ok ? '  ok   ' : '  FAULT', what); };
  for (const id of process.argv[2] ? process.argv.slice(2) : ['kalinga', 'hydaspes', 'sinhagad', 'ranthambore']) {
    const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 } })).newPage(); p.setDefaultTimeout(180000); p.on('pageerror', (e) => tell(false, e.message));
    await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=1`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
    await p.evaluate(async (id) => { const { summon } = await import('/js/campaigns.js'); await summon(id); app.told.add(id); app.play = id; document.getElementById('btn-start').click(); }, id);
    await p.waitForFunction(() => app.game && !app.paused); await p.waitForTimeout(2500);
    const r = await p.evaluate(() => {
      const R = app.renderer, g = app.game, N = g.map.size, P = g.players[0]; let seen = 0, all = 0;
      for (let y = 60; y < R.vh - R.padBottom - 10; y += 20) for (let x = 10; x < R.vw; x += 20) { const sx = R.cam.x + (x - R.vw / 2) / R.cam.zoom, sy = R.cam.y + (y - R.vh / 2) / R.cam.zoom, i = Math.floor((sx / 32 + sy / 16) / 2), j = Math.floor((sy / 16 - sx / 32) / 2); all++; if (g.map.inside(i, j) && P.explored[j * N + i]) seen++; }
      const s = (g.map.land.sights || []).find((q) => q[0] === 'pavilion_g'); return { seen: seen / all, shut: s ? !!g.map.block[g.map.idx(Math.floor(s[1] + g.map.off), Math.floor(s[2] + g.map.off))] : null };
    });
    tell(r.seen > 0.4 && r.shut !== false, `${id}: ${Math.round(r.seen * 100)} % of the first picture is land${r.shut === null ? '' : ', the shelter stands in the way: ' + r.shut}`); await p.close();
  }
  await b.close(); console.log(bad ? `${bad} faults` : 'all well'); process.exitCode = bad ? 1 : 0;
})();
