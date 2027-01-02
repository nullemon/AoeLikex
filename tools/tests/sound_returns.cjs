// PORT=8123 node tools/tests/sound_returns.cjs: the music comes back after the connection was gone for a moment (js/music.js), and the sound after it was taken away, as by a telephone call (js/main.js, js/audio.js).
const { chromium } = require('playwright'); const port = process.env.PORT || 8123; let faults = 0;
const check = (ok, what, more = '') => { console.log(ok ? '  ok   ' : '  FAULT', what, ok ? '' : more); if (!ok) faults++; };
(async () => {
  const b = await chromium.launch({ args: ['--mute-audio'] }), p = await b.newPage({ viewport: { width: 1280, height: 720 } }); let gone = true;
  await p.addInitScript(() => { window.__noFilm = 1; }); await p.route(/music\/[^/]+\.(mp3|json)/, (r) => (gone ? r.abort() : r.continue()));
  await p.goto(`http://localhost:${port}/?seed=7&still`); await p.waitForFunction(() => window.app && app.title && app.music);
  await p.evaluate(() => { if (app.intro && app.intro.on) app.intro.end?.(); }); await p.mouse.click(5, 5); await p.waitForTimeout(1500);
  const now = () => p.evaluate(() => ({ want: app.music.want, now: app.music.now && app.music.now.name, state: app.audio.ctx && app.audio.ctx.state }));
  let s = await now(); check(s.want === 'title' && !s.now && s.state === 'running', 'without a connection no music plays', JSON.stringify(s));
  gone = false; await p.waitForFunction(() => app.music.now, null, { timeout: 20000 }).catch(() => {}); s = await now(); check(s.now === 'title', 'the connection is back: the music plays', JSON.stringify(s));
  check(await p.evaluate(async () => Object.keys(await (app.music.facts ? app.music.facts() : app.music.info)).length > 10), 'and the loudness of the pieces is known');
  await p.keyboard.press('Shift'); await p.evaluate(() => app.audio.ctx.suspend()); s = await now(); check(s.state === 'suspended', 'the sound is taken away', s.state);
  await p.waitForTimeout(300); await p.keyboard.press('Shift'); await p.waitForTimeout(500); s = await now(); check(s.state === 'running', 'the next key brings it back', s.state);
  const asked = await p.evaluate(() => { const c = app.audio.ctx; let n = 0; Object.defineProperty(c, 'state', { configurable: true, get: () => 'interrupted' }); c.resume = () => { n++; return Promise.reject(new Error('not yet')); }; app.audio.start(); return n; }); check(asked === 1, 'also when the browser calls it "interrupted", as an iPhone does', asked);
  await b.close(); console.log(faults ? `${faults} FAULTS` : 'all well'); process.exit(faults ? 1 : 0);
})();
