// Does the conch sound when our people are attacked, once, and never for an ordinary message? And does the page Licences open? Needs Playwright and the game on http://localhost:8123.
//   node tools/tests/alarm.cjs [folder for pictures]
const { chromium, devices } = require('playwright'), out = process.argv[2]; let bad = 0; const ok = (is, what, more = '') => { if (!is) bad++; console.log(is ? 'ok   ' : 'WRONG', what, more); };
(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  for (const [kind, set] of [['computer', { viewport: { width: 1280, height: 720 } }], ['phone', devices['Pixel 7']], ['phone-wide', devices['Pixel 7 landscape']]]) {
    const c = await b.newContext(set), p = await c.newPage(), errs = [], got = []; p.on('pageerror', (e) => errs.push(e.message)); p.on('request', (r) => { if (/alarm_/.test(r.url())) got.push(r.url().replace(/^.*\//, '')); });
    await p.goto('http://localhost:8123/?seed=7'); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled, {}, { timeout: 170000 });
    await p.evaluate(() => document.getElementById('btn-start').click()); await p.waitForFunction(() => app.game, {}, { timeout: 90000 });
    if (kind === 'computer') {
      await p.waitForFunction(() => app.audio.takes.alarm && app.audio.takes.alarm[0] && app.audio.takes.error && app.audio.takes.error[0], {}, { timeout: 90000 }); ok(got.length === 1, 'one recording of the conch is fetched', got.join(' '));
      await p.evaluate(() => { window.H = []; app.audio.heard = (n) => { if (n === 'alarm' || n === 'error') H.push(n); }; app.game.events.push({ type: 'say', text: 'An ordinary bad message', bad: true }); }); await p.waitForTimeout(1500);
      const said = await p.evaluate(() => H.splice(0)); ok(said.join() === 'error', 'an ordinary message: the quiet sound, no conch', said.join());
      const hit = await p.evaluate(async () => { const g = app.game, t = g.ents.find((e) => e.owner === 0 && e.type === 'town'), v = g.ents.find((e) => e.owner === 0 && e.type === 'villager'); let n = 0; for (const e of g.ents) if (e.owner === 0 && e.kind === 'unit') { e.maxHp = 9999; e.hp = 9999; }
        app.renderer.centerOn(t.x, t.y); for (let i = 0; i < 4; i++) g.addUnit('swordsman', 1, v.x + 1 + i * 0.4, v.y + 1); const tick = g.tick.bind(g); g.tick = (d) => { tick(d); n += g.events.filter((e) => e.type === 'attacked' && e.owner === 0).length; };
        const from = g.time; for (let i = 0; i < 400 && !(n > 1 && H.length) && g.time - from < 60; i++) await new Promise((r) => setTimeout(r, 100)); const at = g.time; for (let i = 0; i < 200 && g.time - at < 6; i++) await new Promise((r) => setTimeout(r, 100)); return [n, H.join()]; });
      ok(hit[0] > 1 && hit[1] === 'alarm', 'attacked: the conch, once', `${hit[0]} blows, heard: ${hit[1]}`);
    }
    await p.evaluate(() => app.togglePause()); await p.waitForTimeout(600); if (out) await p.screenshot({ path: `${out}/licences-menu-${kind}.png` });
    const fits = (q) => p.evaluate((q) => { const r = document.querySelector(q).getBoundingClientRect(); return r.width > 0 && r.top >= 0 && r.bottom <= innerHeight + 0.5; }, q);
    await p.locator('#btn-licences').scrollIntoViewIfNeeded(); ok(await fits('#btn-licences'), kind + ': the button can be reached'); await p.locator('#btn-licences').click(); await p.waitForTimeout(400); if (out) await p.screenshot({ path: `${out}/licences-${kind}.png` });
    ok(/David Bolton/.test(await p.locator('#menu-licences').innerText()) && await p.locator('#menu-licences a[href*="licenses/by/2.5"]').isVisible() && await fits('#menu-licences .primary'), kind + ': the page names David Bolton and links the licence');
    await p.evaluate(() => { app.togglePause(); app.togglePause(); }); ok(await p.locator('#menu-licences').isHidden() && await p.locator('#btn-resume').isVisible(), kind + ': after closing, the menu is itself again'); ok(!errs.length, kind + ': no errors', errs.join(' | ')); await c.close();
  }
  console.log(bad ? `${bad} wrong` : 'all well'); await b.close(); process.exit(bad ? 1 : 0);
})().catch((e) => { console.log('FAIL', e.message); process.exit(1); });
