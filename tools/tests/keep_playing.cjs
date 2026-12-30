// PORT=8971 node tools/tests/keep_playing.cjs: after a won open match the player may stay in his town: the match runs on, is saved and opened again, and does not end a second time. A battle and a defeat have no such button.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--mute-audio'] }), p = await (await b.newContext({ viewport: { width: 1280, height: 720 } })).newPage(); let bad = 0; p.setDefaultTimeout(60000);
  const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (more !== '' ? `  (${more})` : '')); if (!yes) bad++; }, get = (f, a) => p.evaluate(f, a), wait = (ms) => p.waitForTimeout(ms);
  p.on('pageerror', (e) => ok('no fault on the page', false, e.stack ? e.stack.slice(0, 300) : String(e)));
  await p.addInitScript(() => { try { localStorage.setItem('aoi-muted', '1'); } catch (e) { /* no storage */ } });
  await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=1`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled); await get(() => document.getElementById('btn-start').click()); await p.waitForFunction(() => app.game && !app.paused && !app.hold); await wait(1500);
  await get(() => { const g = app.game; g.time = 3000; for (const e of [...g.active]) if (e.owner === 1) e.kind === 'building' ? g.kill(e) : (e.dead = true); g.checkVictory(); });
  await p.waitForFunction(() => !document.getElementById('screen-end').hidden); await wait(1600); if (process.env.SHOT) await p.screenshot({ path: process.env.SHOT + '1.png' });
  ok('won, with the button', await get(() => app.game.over === 'victory' && !document.getElementById('btn-stay').hidden)); await p.click('#btn-stay');
  const t = await get(() => app.game.time); await wait(4000); if (process.env.SHOT) await p.screenshot({ path: process.env.SHOT + '2.png' });
  ok('the match runs on and does not end again', await get((t) => !app.game.over && app.game.time > t + 1 && document.getElementById('screen-end').hidden, t));
  const men = await get(() => { const g = app.game, h = g.ents.find((e) => e.type === 'town' && e.owner === 0); app.input.setSelection([h]); return h.queue ? h.queue.length : 0; }); await wait(900); await get(() => { app.game.players[0].res.food = 999; app.ui.dirty = true; }); await wait(500); await p.click('#cmds [data-arg="villager"]'); await wait(500);
  ok('villagers can be trained', await get((n) => { const h = app.game.ents.find((e) => e.type === 'town' && e.owner === 0); return h.queue.length > n; }, men));
  const back = await get(async () => { const { freeze, thaw } = await import('/js/save.js'); const g = thaw(freeze(app.game, app.ai)).game || thaw(freeze(app.game, app.ai)); g.checkVictory(); return [!!g.kept, g.over || null]; }); ok('saved and opened again it still runs', back[0] && !back[1], back.join());
  await get(() => { app.game.kept = false; app.game.over = 'defeat'; }); await p.waitForFunction(() => !document.getElementById('screen-end').hidden); ok('no such button after a defeat', await get(() => document.getElementById('btn-stay').hidden));
  await b.close(); console.log(bad ? `${bad} BAD` : 'all well'); process.exit(bad ? 1 : 0);
})();
