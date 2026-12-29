// Do the pictures stay small in memory, and is nobody ever missing on the screen because his sheet was put away? Needs Playwright and the server on
// port 8123: node tools/tests/memory.cjs   (SHOTS=<folder>/ keeps pictures; PHONE=1 as on a phone; URL=<address of the game> for another server)
const { chromium } = require('playwright'), at = process.env.URL || 'http://localhost:8123/', shots = process.env.SHOTS;
let faults = 0; const check = (ok, what, more = '') => { if (!ok) faults++; console.log(ok ? 'ok   ' : 'FAULT', what, more); };
(async () => {
  const b = await chromium.launch(), c = await b.newContext(process.env.PHONE ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } }), p = await c.newPage(); if (process.env.PHONE) await c.addInitScript(() => Object.defineProperty(Navigator.prototype, 'deviceMemory', { get: () => 4 })); // LEAN in js/sheets.js: the browser of the test says that it has a mouse
  p.on('pageerror', (e) => check(false, 'error', e.stack.slice(0, 300))); p.on('response', (r) => { if (r.status() >= 400) console.log('      missing:', r.url()); });
  const open = async (old) => { await p.goto(at + '?seed=7' + (old ? '&plain' : '')); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled, null, { timeout: 90000 }); };
  // Counts the people that were to be drawn and were not. `frugal` (js/render.js): he has a picture from the frame before and keeps it if too many new ones are wanted at once, so he is there. Whoever gets another picture for the
  // time being (`meanwhile` in js/sprites.js, his portrait) is there too, but is counted by himself: lent. Behind the cover, before a match begins, nobody sees anything.
  const watch = () => p.evaluate(() => { const s = app.sprites, f = s.unitFrame.bind(s), m = s.meanwhile.bind(s); let last = ''; window.gone = {}; window.lent = {}; window.drawn = 0; s.unitFrame = (type, ...a) => { const r = f(type, ...a); last = ''; if (app.hold) return r; window.drawn++; if (!r && !s.frugal) { last = type; window.gone[type] = (window.gone[type] || 0) + 1; } return r; }; s.meanwhile = (type, ...a) => { const r = m(type, ...a); if (r && last === type) { if (!--window.gone[type]) delete window.gone[type]; window.lent[type] = (window.lent[type] || 0) + 1; } last = ''; return r; }; });
  const enough = () => p.waitForFunction(() => window.drawn > 60, null, { timeout: 60000 }).catch(() => {}), report = () => p.evaluate(() => ({ drawn: window.drawn, gone: window.gone, lent: window.lent, kept: app.sprites.kept(), hold: !!app.hold })), all = (r) => r.drawn > 0 && !Object.keys(r.gone).length, own = (r) => all(r) && !Object.keys(r.lent).length; // own: and each in his own picture
  const shown = async (name) => { if (shots) await p.screenshot({ path: shots + 'memory_' + name + '.png' }); };

  await open(true); await watch(); await p.waitForTimeout(3000); let r = await report(); // the older start screen with its village: the new one shows no people
  check(all(r), 'the village of the older start screen: everybody is there', JSON.stringify(r));
  const begin = () => p.evaluate(() => document.getElementById('btn-start').click()); // the button lies in the set-up panel, which opens beside the boards of the start screen
  await open(); await watch(); await begin(); await p.waitForFunction(() => app.game && !app.hold, null, { timeout: 60000 }); await p.waitForTimeout(3000); await enough(); r = await report();
  check(own(r), 'open match: everybody is there', JSON.stringify(r)); await shown('match');
  // training: the sheet is there before the man steps out (here he takes long enough for that; in a match an elephant takes many seconds too)
  await p.evaluate(() => { const g = app.game, t = g.ents.find((e) => e.owner === 0 && e.type === 'town'); window.T = t; for (const type of ['barracks', 'elephantpen']) for (let r = 4, done = 0; r < 14 && !done; r++) for (let k = -r; k <= r && !done; k++) if (g.canPlace(0, type, t.tx + k, t.ty + r, true)) { g.addBuilding(type, 0, t.tx + k, t.ty + r, true).queue.push({ type: type === 'barracks' ? 'swordsman' : 'elephant', t: 0, time: 900 }); done = 1; } });
  await p.waitForFunction(() => app.sprites.there('elephant'), null, { timeout: 30000 }); // fetched because he is in training, while nobody of his kind stands anywhere
  await p.evaluate(() => { const g = app.game; g.addUnit('elephant', 0, T.x + 4, T.y + 4); }); await p.waitForTimeout(1500); r = await report();
  check(own(r), 'trained: his pictures were ready', JSON.stringify(r));
  // what is not needed is put away
  await p.evaluate(() => { const s = app.sprites; for (const e of app.game.ents) if (e.type === 'elephant') e.dead = true; app.game.ents = app.game.ents.filter((e) => !e.dead); app.game.corpses.length = 0; for (const b of app.game.ents) if (b.queue) b.queue.length = 0; for (const q of s.sheets.values()) q.used -= 100; s.next = 0; });
  await p.waitForTimeout(2500); r = await p.evaluate(() => [app.sprites.sheets.has('elephant.png'), app.sprites.sheets.has('villager.png'), app.sprites.kept()]);
  check(!r[0] && r[1], 'put away when nobody needs it, kept when somebody does', JSON.stringify(r));
  // Whose sheets are still unpacked, and how much that is in each group (megabytes). Kept on purpose for the whole match: all houses in all ages, the building stages of the ages now in use, the animals of the land. Of people only those who are there.
  const left = await p.evaluate(async () => { const s = app.sprites, { faceOf } = await import(new URL('./js/data.js', location.href)), who = new Set([...app.game.ents, ...app.game.corpses].filter((e) => e.kind === 'unit' || !e.kind).flatMap((e) => s.sheetsOf(faceOf(e)))), fixed = new Set(s.pins), rise = new Set(Object.values(s.man.rises || {}).map((m) => m.file)), out = { houses: 0, stages: 0, animals: 0, people: 0, others: 0 }, names = []; for (const [f, q] of s.sheets) { if (!q.s) continue; const g = f.startsWith('life_') ? 'animals' : fixed.has(f) || f.startsWith('cloth_') ? 'houses' : rise.has(f) ? 'stages' : who.has(f) ? 'people' : 'others'; out[g] += q.s.bytes / 1e6; if (g === 'others') names.push(f); } return { ...out, names }; });
  check(left.others < 4, 'nothing is kept that nobody needs', left.names.join()); check(left.houses < 60 && left.stages < 25 && left.animals < 75 && left.people < 25 && r[2][0] < 165 && r[2][2] < 60, 'small in memory', JSON.stringify(left, (k, v) => (typeof v === 'number' ? Math.round(v) : v)) + ' ' + JSON.stringify(r[2]) + ' MB in sheets, dyed buildings, frames');
  // away and back again after everything unused was let go: nothing on the screen may be missing in the very first picture
  r = await p.evaluate(async () => { const s = app.sprites, R = app.renderer, wait = (ms) => new Promise((ok) => setTimeout(ok, ms)), home = [T.x, T.y]; R.centerOn(5, 5); await wait(1500); for (const q of [...s.tinted.values(), ...s.frames.values()]) q.used -= 300; for (const q of s.sheets.values()) q.used -= 40; s.next = 0; await wait(1500); const was = [s.tinted.size, s.frames.size], b = s.building.bind(s); let none = 0, all = 0; s.building = (...a) => { const f = b(...a); all++; if (!f || !f.img) none++; return f; }; R.centerOn(...home); await wait(300); s.building = b; return { was, all, none, gone: window.gone }; });
  check(r.all > 0 && !r.none && !Object.keys(r.gone).length, 'back after a while: every house and everybody is there at once', JSON.stringify(r));
  await p.waitForFunction(() => app.sprites.whole, null, { timeout: 120000 }); // from then on the portraits of all who can be trained have been cut (js/sprites.js, rest); before that a button gets its picture a little later
  r = await p.evaluate(() => { const n = document.createElement('div'); n.innerHTML = ['elephant', 'chariot', 'savar', 'cholaguard'].map((k) => `<img data-pic="unit:${k}:0">`).join(''); app.ui.fillPics(n); return [...n.children].map((i) => (i.getAttribute('src') || '').length); });
  check(r.every((n) => n > 500), 'portraits without their sheets', r.join());
  // a saved match goes on; then a battle
  await p.evaluate(() => document.getElementById('btn-save').click()); await open(); await watch(); await p.evaluate(() => document.getElementById('btn-continue').click()); await p.waitForFunction(() => app.game && !app.hold, null, { timeout: 60000 }); await p.waitForTimeout(2500); await enough(); r = await report();
  check(own(r), 'saved match: everybody is there', JSON.stringify(r));
  for (const id of ['hydaspes', 'tarain']) {
    await p.evaluate(() => { app.game.over = 'left'; localStorage.removeItem('age-of-india-save-auto'); }); await open(); await watch(); await p.evaluate((k) => { app.play = k; app.told.add(k); document.getElementById('btn-start').click(); }, id);
    await p.waitForFunction(() => app.game && !app.hold, null, { timeout: 90000 }); await p.waitForTimeout(3000); await enough(); r = await report(); check(own(r), id + ': everybody is there', JSON.stringify(r)); await shown(id);
  }
  await b.close(); console.log(faults ? faults + ' FAULTS' : 'all well'); process.exit(faults ? 1 : 0);
})();
