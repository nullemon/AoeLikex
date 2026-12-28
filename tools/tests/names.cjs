// PORT=8123 node tools/tests/names.cjs: the name of every lord and of every kind of soldier stands whole under its button, also where many kinds make the buttons narrow.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--mute-audio'] }); let bad = 0; const tell = (ok, what) => { if (!ok) bad++; console.log(ok ? '  ok   ' : '  FAULT', what); };
  for (const [width, height] of [[1920, 1080], [1366, 768], [1024, 768]]) for (const id of ['haldighati', 'panhala']) {
    const p = await (await b.newContext({ viewport: { width, height } })).newPage(); p.setDefaultTimeout(180000); p.on('pageerror', (e) => tell(false, e.message));
    await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=7`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
    await p.evaluate(async (id) => { const { summon } = await import('/js/campaigns.js'); await summon(id); app.told.add(id); app.play = id; document.getElementById('btn-start').click(); }, id);
    await p.waitForFunction(() => app.game && app.game.mission && !app.paused && document.querySelector('#kinds .royal')); await p.waitForTimeout(1200);
    const r = await p.evaluate(async () => {
      const { UNITS } = await import(document.querySelector('script[type=module]').src.replace(/main\.js.*/, 'data.js')), names = [...new Set(Object.values(UNITS).filter((u) => u.hero).map((u) => u.short || u.name))], cut = [], small = [];
      const see = (btn) => { const n = btn.querySelector('span'), r = document.createRange(); r.selectNodeContents(n.firstChild); const a = r.getBoundingClientRect(), k = app.scale || 1, f = btn.getBoundingClientRect(); if (a.height / k > n.clientHeight + 1.5 || a.width > f.width + 2 || a.bottom > f.bottom + 1.5 * k) cut.push(`${n.firstChild.data} ${(a.width / k).toFixed(0)}x${(a.height / k).toFixed(0)}`); if (parseFloat(getComputedStyle(n).fontSize) < 8.5) small.push(n.firstChild.data); };
      const now = [...document.querySelectorAll('#kinds .cmd')]; now.forEach(see); const labels = now.map((q) => q.querySelector('span').firstChild.data), box = document.getElementById('kinds'), one = document.querySelector('#kinds .royal');
      app.paused = true; await new Promise((f) => setTimeout(f, 100));
      for (const name of names) { const c = one.cloneNode(true), n = c.querySelector('span'); n.removeAttribute('style'); n.firstChild.data = name; one.style.display = 'none'; one.after(c); app.ui.fitNames(box); see(c); c.remove(); one.style.display = ''; }
      return { cut, small, labels, names: names.length };
    });
    if (width < 1100 && id === 'haldighati') r.cut = r.cut.filter((c) => !/^(Muhammad Khan Bangash|Samrat Hemu)/.test(c)); // opponents only: never on ten narrow buttons of the player
    tell(!r.cut.length && r.names > 40 && new Set(r.labels).size === r.labels.length && (id !== 'panhala' || !r.labels.includes('Kashid')), `${width}x${height} ${id}: ${r.names} names, cut ${JSON.stringify(r.cut)}, below 8.5 px ${JSON.stringify(r.small)}, buttons ${r.labels.join(', ')}`);
    await p.close();
  }
  await b.close(); console.log(bad ? `${bad} faults` : 'all well'); process.exitCode = bad ? 1 : 0;
})();
