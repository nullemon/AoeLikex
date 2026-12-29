// PORT=8971 [SHOTS=<folder>] node tools/tests/press_again.cjs: the second press on "Army" and "Idle", and the button "The army is ready", with real mouse events on the real page (docs/writing/PLAY-VILLAGES.md, V2, V6, V18).
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--mute-audio'] }), p = await (await b.newContext({ viewport: { width: 1366, height: 768 } })).newPage(); let bad = 0; p.setDefaultTimeout(120000);
  const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (more !== '' ? `  (${more})` : '')); if (!yes) bad++; }, get = (f, a) => p.evaluate(f, a), shot = (n) => process.env.SHOTS && p.screenshot({ path: path.join(process.env.SHOTS, n + '.png') });
  p.on('pageerror', (e) => ok('no fault on the page', false, e.stack ? e.stack.slice(0, 300) : String(e)));
  await p.addInitScript(() => { try { localStorage.setItem('aoi-muted', '1'); } catch (e) { /* no storage */ } });
  await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=7`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  await get(async () => { const { summon } = await import('/js/campaigns.js'); await summon('khatoli'); app.told.add('khatoli'); app.play = 'khatoli'; document.getElementById('btn-start').click(); });
  await p.waitForFunction(() => app.game && app.game.mission && !app.paused && !app.hold); await p.waitForSelector('#tasks .does button'); await p.waitForTimeout(1500);
  await get(() => {
    const g = app.game, c = g.ents.find((e) => e.type === 'sanga'), t = g.ents.find((e) => e.type === 'town' && e.owner === 0), add = (type, n, x, y) => { for (let k = 0; k < n; k++) { const q = g.map.nearestPassable(Math.floor(x + k % 10), Math.floor(y + k / 10), 12); g.addUnit(type, 0, q[0] + 0.5, q[1] + 0.5); } };
    add('spearman', 72 - g.ents.filter((e) => e.owner === 0 && e.kind === 'unit' && !e.dead && !e.fled && e.type !== 'villager' && !g.ruler(e)).length, c.x, c.y + 3);
    for (const e of g.ents) if (e.owner === 0 && e.type === 'villager') { e.order = { t: 'gather', id: 0, busy: 1 }; } const near = g.nextId; add('villager', 9, t.x + 3, t.y + 5); const far = g.nextId; add('villager', 4, c.x - 14, c.y - 8); window.NEAR9 = [near, far];
    window.tickless = app.game.tick; app.game.tick = () => {}; // everybody stands still: only the choosing is looked at
    window.chosen = () => [...app.view.selected].map((i) => g.byId.get(i));
  });
  const army = () => p.click('#btn-army'), n = () => get(() => chosen().length), field = async (button) => { const q = await get(() => { for (let y = 300; y < 560; y += 20) for (let x = 500; x < 900; x += 20) if (document.elementFromPoint(x, y) === app.input.canvas && !app.input.entityAt(x, y, false)) return [x, y]; }); await p.mouse.click(q[0], q[1], { button }); };

  // V2
  await army(); const one = await n(); await army(); const two = await n(); ok('Army twice: sixty, and then the others', one === 60 && two === 12, `${one}, ${two}`);
  await field('left'); await army(); const a = await n(); await field('right'); await p.waitForTimeout(100); await army(); ok('Army after an order: the nearest sixty again', a === 60 && await n() === 60, `${a}, ${await n()}`);
  await p.click('#btn-idle'); await army(); ok('Army after somebody else was chosen: sixty', await n() === 60, await n());
  await p.keyboard.press(','); const k2 = await n(); await p.keyboard.press('h'); await p.keyboard.press(','); ok('the same with the keys', k2 === 12 && await n() === 60, `${k2}, ${await n()}`); await shot('army');

  // V18
  await p.waitForTimeout(3200); await field('left'); const idle = () => get(() => chosen().map((u) => u.id)), ids = await get(() => NEAR9);
  await p.click('#btn-idle'); const i1 = await idle(); await p.waitForTimeout(3300); await p.click('#btn-idle'); const i2 = await idle(); ok('Idle, and Idle again later: one, and then the next', i1.length === 1 && i2.length === 1 && i1[0] !== i2[0], `${i1} ${i2}`);
  await p.waitForTimeout(3300); await p.click('#btn-idle'); const first = (await idle())[0]; await p.waitForTimeout(900); await p.click('#btn-idle'); const all = await idle(), group = first < ids[1] ? 9 : 4; ok('a second press at once: all who wait near the first one', all.length === group && all.includes(first), `${all.length} of 13`); await shot('idle');
  await field('left'); await p.waitForTimeout(3300); await p.dblclick('#btn-idle'); const d = await idle(); ok('a double click does the same', d.length === 9 || d.length === 4, d.length);
  await field('left'); await p.waitForTimeout(3300); await p.click('#btn-idle'); await field('left'); await p.click('#btn-idle'); ok('something else in between: one again', (await idle()).length === 1, (await idle()).length);
  await get(() => { const g = app.game, t = g.ents.find((e) => e.type === 'town' && e.owner === 0); for (let k = 0; k < 70; k++) { const q = g.map.nearestPassable(Math.floor(t.x + 3 + k % 9), Math.floor(t.y + 6 + k / 9), 12); g.addUnit('villager', 0, q[0] + 0.5, q[1] + 0.5); } }); await p.waitForTimeout(3300); await p.dblclick('#btn-idle'); ok('never more than sixty', (await idle()).length <= 60 && (await idle()).length > 3, (await idle()).length);

  // V6
  await get(() => { app.game.tick = tickless; for (const e of app.game.ents) if (e.type === 'villager') e.order = null; }); await p.waitForTimeout(500); const box = await p.locator('#tasks .does button').boundingBox(), mid = [box.x + box.width / 2, box.y + box.height / 2], state = () => get(() => ({ begun: app.game.task.village.t0 !== null, label: (document.querySelector('#tasks .does button') || {}).textContent, plan: !!app.view.placing }));
  await p.click('#btn-idle'); await p.waitForTimeout(300); const place = p.locator('#panel [data-act="place"], #panel [data-act="build"]').first(); if (await place.count()) await place.click(); else await p.keyboard.press('h'); await p.waitForTimeout(400); let s = await state(); ok('a building is in the hand', s.plan); await p.mouse.move(...mid); await p.waitForTimeout(200); await shot('hand');
  ok('the click goes through to the ground', await get(([x, y]) => document.elementFromPoint(x, y) === app.input.canvas, mid)); await p.mouse.click(...mid); await p.waitForTimeout(400); s = await state(); ok('with a building in the hand the button takes no click', !s.begun && s.label === 'The army is ready', JSON.stringify(s));
  for (let k = 0; k < 4 && await get(() => !!app.view.placing || app.view.selected.size > 0); k++) { await p.keyboard.press('Escape'); await p.waitForTimeout(200); } ok('the match is not stopped by a menu', await get(() => !app.paused)); await p.waitForTimeout(400); await p.mouse.click(...mid); await p.waitForTimeout(500); s = await state(); ok('the first press asks', !s.begun && /^Begin now,/.test(s.label), s.label); await shot('ask');
  await p.waitForTimeout(1500); await p.mouse.click(...mid); await p.waitForTimeout(500); s = await state(); ok('the second press begins the battle', s.begun);
  await b.close(); console.log(bad ? `${bad} BAD` : 'all well'); process.exitCode = bad ? 1 : 0;
})();
