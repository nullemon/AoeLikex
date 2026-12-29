// PORT=8123 node tools/tests/names.cjs: on a computer the buttons of the panel are small pictures without words. Each has its picture, says its name in the slip above when the mouse rests on it, lies inside its bar and covers no other.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--mute-audio'] }); let bad = 0; const tell = (ok, what) => { if (!ok) bad++; console.log(ok ? '  ok   ' : '  FAULT', what); };
  for (const [width, height, id] of [[1920, 1080, 'haldighati'], [1280, 720, 'panhala'], [1024, 768, 'haldighati']]) {
    const p = await (await b.newContext({ viewport: { width, height } })).newPage(); p.setDefaultTimeout(180000); p.on('pageerror', (e) => tell(false, e.message));
    await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=7`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
    await p.evaluate(async (id) => { const { summon } = await import('/js/campaigns.js'); await summon(id); app.told.add(id); app.play = id; document.getElementById('btn-start').click(); }, id);
    await p.waitForFunction(() => app.game && app.game.mission && !app.paused && document.querySelector('#kinds .royal')); await p.waitForTimeout(1200);
    for (const what of ['army', 'villager', 'barracks', 'market', 'mill', 'king']) {
      const r = await p.evaluate(async (what) => {
        const g = app.game, mine = g.ents.filter((e) => e.owner === 0 && !e.dead), men = mine.filter((e) => e.kind === 'unit' && e.type !== 'villager'), at = mine.find((e) => e.kind === 'unit');
        let l = what === 'army' ? men.slice(0, 30) : what === 'king' ? men.filter((e) => e.def.hero).slice(0, 1) : mine.filter((e) => e.type === what);
        if (!l.length) l = [what === 'villager' ? g.addUnit(what, 0, at.x + 1, at.y + 1) : g.addBuilding(what, 0, Math.floor(at.x) + 6, Math.floor(at.y) + 6, true)];
        app.input.setSelection(what === 'army' || what === 'villager' ? l : l.slice(0, 1)); await new Promise((f) => setTimeout(f, 900));
        const bar = document.getElementById('cmds'), box = bar.getBoundingClientRect(), all = [...document.querySelectorAll('#cmds button, #kinds button')].filter((q) => q.checkVisibility()), out = [], R = all.map((q) => q.getBoundingClientRect());
        all.forEach((q, n) => { const a = R[n], i = q.querySelector('img'), name = q.dataset.hint || q.title || q.getAttribute('aria-label'); if (!name) out.push('no name: ' + q.outerHTML.slice(0, 90)); if (i && i.complete && !i.naturalWidth) out.push('no picture: ' + name);
          if (q.closest('#cmds') && (a.right > box.right + 2 || a.bottom > innerHeight + 2)) out.push('outside: ' + name.slice(0, 30));
          if (!q.matches('.trade, .chip')) { const t = q.querySelector('span'); if (t && t.checkVisibility() && parseFloat(getComputedStyle(t).fontSize) > 0) out.push('words: ' + t.textContent); }
          for (let k = n + 1; k < all.length; k++) { const c = R[k]; if (Math.min(a.right, c.right) - Math.max(a.left, c.left) > 3 && Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top) > 3) out.push('over each other: ' + name.slice(0, 30)); } });
        return { n: all.length, out };
      }, what);
      tell(r.n > 0 && !r.out.length, `${width}x${height} ${id}, ${what}: ${r.n} buttons ${r.out.slice(0, 5).join(' | ')}`);
      if (process.env.SNAP) await p.screenshot({ path: `${process.env.SNAP}/n_${width}_${what}.png` });
    }
    await p.close();
  }
  await b.close(); console.log(bad ? `${bad} faults` : 'all well'); process.exitCode = bad ? 1 : 0;
})();
