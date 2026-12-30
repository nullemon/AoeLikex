// PORT=8123 SHOTS=<folder> node tools/tests/task_buttons.cjs: the buttons under the tasks can be seen and pressed while the words above them change, and the bar shows stores only where there are any.
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(); let bad = 0; const tell = (ok, what) => { if (!ok) bad++; console.log(ok ? '  ok   ' : '  FAULT', what); };
  for (const [key, width, height] of [['w', 1440, 810], ['p', 390, 844]]) {
    const c = await b.newContext({ viewport: { width, height }, hasTouch: key === 'p', isMobile: key === 'p' }), p = await c.newPage(); p.setDefaultTimeout(90000);
    p.on('pageerror', (e) => tell(false, e.message));
    const open = async (id) => {
      await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=7&shivaji`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
      await p.evaluate(async (id) => { const { summon } = await import('/js/campaigns.js'); await summon(id); app.told.add(id); app.play = id; document.getElementById('btn-start').click(); }, id);
      await p.waitForFunction(() => app.game && app.game.mission && !app.paused); await p.waitForSelector('#tasks .asks p', { state: 'attached' }); await p.waitForTimeout(1500);
    };
    for (const id of ['purandar', 'pratapgad', 'panhala', 'chakan', 'kumbhalgarh', 'chittor', 'lasthunt', 'kalinga']) {
      await open(id); const s = await p.evaluate(() => { const seen = (i) => { const e = document.getElementById(i); return !!e && getComputedStyle(e).display !== 'none' && e.getClientRects().length > 0; }, t = document.getElementById('tasks').getBoundingClientRect(), last = { bottom: Math.max(...[...document.querySelectorAll('#tasks .asks > *, #tasks .does > *')].map((x) => x.getBoundingClientRect().bottom)) }; return { goods: seen('goods'), idle: seen('btn-idle'), mission: app.game.mission?.id, gap: Math.round(t.bottom - last.bottom), buttons: [...document.querySelectorAll('#tasks button')].map((x) => +getComputedStyle(x).opacity) }; });
      const rich = true; // every battle has a village now, and so goods and people without work
      tell(s.mission === id && s.goods === rich && s.gap < 24 && s.buttons.every((o) => o === 1), `${key} ${id}: ${JSON.stringify(s)}`);
      if (id === 'purandar') {
        tell(await p.evaluate(() => { const g = app.game; g.mission.act(g, 'village'); for (const b of g.ents.filter((e) => e.type === 'stoneheap')) g.addUnit('spearman', 0, b.x + 1.2, b.y + 1.2); /* somebody has to stand at each heap */ return app.game.task.village.t0 !== null; }), `${key}: the battle begins, and its own buttons come`); await p.waitForFunction(() => document.querySelectorAll('#tasks button').length === 3);
        const at = await p.evaluate(() => { window.first = document.querySelector('#tasks button'); const r = first.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; });
        await p.screenshot({ path: path.join(process.env.SHOTS || '.', `buttons_${key}.png`) }); await p.waitForTimeout(2600);
        tell(await p.evaluate(() => first.isConnected), `${key}: the button is still the same one after 2.6 s`);
        const slow = async () => { await p.mouse.move(...at); await p.mouse.down(); await p.waitForTimeout(1200); await p.mouse.up(); await p.waitForTimeout(500); }; await slow();
        tell(await p.evaluate(() => app.game.task.heaps.filter(Boolean).length === 3 && !!app.game.task.sure), `${key}: with nobody on the bend the first press only asks`); await slow();
        const r = await p.evaluate(() => ({ left: app.game.task.heaps.filter(Boolean).length, buttons: [...document.querySelectorAll('#tasks button')].filter((x) => !x.disabled && getComputedStyle(x).visibility !== 'hidden').length, places: document.querySelectorAll('#tasks button').length })); // the place of the first one stays empty while the pointer is on it (js/ui.js, places)
        tell(r.left === 2 && r.buttons === 2 && r.places === 3, `${key}: a slow press rolls one heap, two are left ${JSON.stringify(r)}`);
      }
    }
    await c.close();
  }
  await b.close(); console.log(bad ? `${bad} faults` : 'all well'); process.exitCode = bad ? 1 : 0;
})();
