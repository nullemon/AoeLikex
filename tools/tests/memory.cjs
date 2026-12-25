// Do the pictures stay small in memory, and is nobody ever missing on the screen because his sheet was put away? Needs Playwright and the server on
// port 8123: node tools/tests/memory.cjs   (SHOTS=<folder>/ keeps pictures; PHONE=1 as on a phone; URL=<address of the game> for another server)
const { chromium } = require('playwright'), at = process.env.URL || 'http://localhost:8123/', shots = process.env.SHOTS;
let faults = 0; const check = (ok, what, more = '') => { if (!ok) faults++; console.log(ok ? 'ok   ' : 'FAULT', what, more); };
(async () => {
  const b = await chromium.launch(), c = await b.newContext(process.env.PHONE ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } }), p = await c.newPage();
  p.on('pageerror', (e) => check(false, 'error', e.stack.slice(0, 300))); p.on('response', (r) => { if (r.status() >= 400) console.log('      missing:', r.url()); });
  const open = async () => { await p.goto(at + '?seed=7'); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled, null, { timeout: 90000 }); };
  // counts the pictures of people that were asked for and not there
  const watch = () => p.evaluate(() => { const s = app.sprites, f = s.unitFrame.bind(s); window.gone = {}; window.drawn = 0; s.unitFrame = (type, ...a) => { const r = f(type, ...a); window.drawn++; if (!r) window.gone[type] = (window.gone[type] || 0) + 1; return r; }; });
  const report = () => p.evaluate(() => ({ drawn: window.drawn, gone: window.gone, kept: app.sprites.kept(), hold: !!app.hold }));
  const shown = async (name) => { if (shots) await p.screenshot({ path: shots + 'memory_' + name + '.png' }); };

  await open(); await watch(); await p.waitForTimeout(3000); let r = await report();
  check(r.drawn > 0 && !Object.keys(r.gone).length, 'first screen: everybody is there', JSON.stringify(r));
  await p.click('#btn-start'); await p.waitForFunction(() => app.game && !app.hold, null, { timeout: 60000 }); await p.waitForTimeout(3000); r = await report();
  check(!Object.keys(r.gone).length, 'open match: everybody is there', JSON.stringify(r)); await shown('match');
  // training: the sheet is there before the man steps out
  await p.evaluate(() => { const g = app.game, t = g.ents.find((e) => e.owner === 0 && e.type === 'town'); window.T = t; for (const type of ['barracks', 'elephantpen']) for (let r = 4, done = 0; r < 14 && !done; r++) for (let k = -r; k <= r && !done; k++) if (g.canPlace(0, type, t.tx + k, t.ty + r, true)) { g.addBuilding(type, 0, t.tx + k, t.ty + r, true).queue.push({ type: type === 'barracks' ? 'swordsman' : 'elephant', t: 0, time: 3 }); done = 1; } });
  await p.waitForFunction(() => !app.sprites.sheets.get('elephant.png') || app.sprites.sheets.get('elephant.png').s, null, { timeout: 30000 }); await p.waitForTimeout(2500);
  await p.evaluate(() => { const g = app.game; g.addUnit('elephant', 0, T.x + 4, T.y + 4); }); await p.waitForTimeout(1500); r = await report();
  check(!Object.keys(r.gone).length, 'trained: his pictures were ready', JSON.stringify(r));
  // what is not needed is put away
  await p.evaluate(() => { const s = app.sprites; for (const e of app.game.ents) if (e.type === 'elephant') e.dead = true; app.game.ents = app.game.ents.filter((e) => !e.dead); app.game.corpses.length = 0; for (const b of app.game.ents) if (b.queue) b.queue.length = 0; for (const q of s.sheets.values()) q.used -= 100; s.next = 0; });
  await p.waitForTimeout(2500); r = await p.evaluate(() => [app.sprites.sheets.has('elephant.png'), app.sprites.sheets.has('villager.png'), app.sprites.kept()]);
  check(!r[0] && r[1], 'put away when nobody needs it, kept when somebody does', JSON.stringify(r)); check(r[2][0] < 80 && r[2][2] < 60, 'small in memory', JSON.stringify(r[2]) + ' MB in sheets, dyed buildings, frames');
  // away and back again after everything unused was let go: nothing on the screen may be missing in the very first picture
  r = await p.evaluate(async () => { const s = app.sprites, R = app.renderer, wait = (ms) => new Promise((ok) => setTimeout(ok, ms)), home = [T.x, T.y]; R.centerOn(5, 5); await wait(1500); for (const q of [...s.tinted.values(), ...s.frames.values()]) q.used -= 300; for (const q of s.sheets.values()) q.used -= 40; s.next = 0; await wait(1500); const was = [s.tinted.size, s.frames.size], b = s.building.bind(s); let none = 0, all = 0; s.building = (...a) => { const f = b(...a); all++; if (!f || !f.img) none++; return f; }; R.centerOn(...home); await wait(300); s.building = b; return { was, all, none, gone: window.gone }; });
  check(r.all > 0 && !r.none && !Object.keys(r.gone).length, 'back after a while: every house and everybody is there at once', JSON.stringify(r));
  r = await p.evaluate(() => { const n = document.createElement('div'); n.innerHTML = ['elephant', 'chariot', 'savar', 'cholaguard'].map((k) => `<img data-pic="unit:${k}:0">`).join(''); app.ui.fillPics(n); return [...n.children].map((i) => (i.getAttribute('src') || '').length); });
  check(r.every((n) => n > 500), 'portraits without their sheets', r.join());
  // a saved match goes on; then a battle
  await p.evaluate(() => document.getElementById('btn-save').click()); await open(); await watch(); await p.click('#btn-continue'); await p.waitForFunction(() => app.game && !app.hold, null, { timeout: 60000 }); await p.waitForTimeout(2500); r = await report();
  check(!Object.keys(r.gone).length, 'saved match: everybody is there', JSON.stringify(r));
  for (const id of ['hydaspes', 'tarain']) {
    await p.evaluate(() => { app.game.over = 'left'; localStorage.removeItem('age-of-india-save-auto'); }); await open(); await watch(); await p.evaluate((k) => { app.play = k; app.told.add(k); document.getElementById('btn-start').click(); }, id);
    await p.waitForFunction(() => app.game && !app.hold, null, { timeout: 90000 }); await p.waitForTimeout(3000); r = await report(); check(r.drawn > 0 && !Object.keys(r.gone).length, id + ': everybody is there', JSON.stringify(r)); await shown(id);
  }
  await b.close(); console.log(faults ? faults + ' FAULTS' : 'all well'); process.exit(faults ? 1 : 0);
})();
