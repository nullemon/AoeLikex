// Do the sounds and the music really start? Needs Playwright and the game on http://localhost:8123.   node tools/tests/sound.cjs [phone]
// Counts what is started, which files are missing, what a battle of a hundred plays, and that the ends of the rounds fit to the sample.
const { chromium, devices } = require('playwright'), phone = process.argv[2] === 'phone';
let bad = 0; const ok = (is, what, more = '') => { if (!is) bad++; console.log(is ? 'ok   ' : 'WRONG', what, more); };
(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=document-user-activation-required'] }), c = await b.newContext(phone ? devices['Pixel 7'] : { viewport: { width: 900, height: 560 } }), p = await c.newPage();
  const errs = [], miss = [], got = []; p.on('pageerror', (e) => errs.push(e.message)); p.on('response', (r) => { const f = r.url().replace(/^.*?8123\//, ''); if (r.status() >= 400) miss.push(f); if (/^assets\/(sound|music)/.test(f)) got.push(f); });
  await p.addInitScript(() => { // Chromium without a window lets sound begin at once; here it is held back until the first touch, as real browsers do
    const C = window.AudioContext, R = C.prototype.resume, touched = () => window.hand; for (const e of ['pointerdown', 'touchstart', 'keydown']) addEventListener(e, (v) => { if (v.isTrusted) window.hand = true; }, true); // (navigator.userActivation is no use: every p.evaluate counts as a touch)
    C.prototype.resume = function () { return touched() ? R.call(this) : Promise.resolve(); }; window.AudioContext = class extends C { constructor(o) { super(o); if (!touched()) this.suspend(); } };
  });
  await p.addInitScript(() => { window.N = { all: 0, live: 0, most: 0 }; const s = AudioBufferSourceNode.prototype.start; AudioBufferSourceNode.prototype.start = function (...a) { N.all++; N.live++; N.most = Math.max(N.most, N.live); this.addEventListener('ended', () => N.live--); return s.apply(this, a); }; });
  await p.goto('http://localhost:8123/?seed=7'); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled, {}, { timeout: 170000 });
  const early = [...got], before = await p.evaluate(() => app.audio.ctx && app.audio.ctx.state);
  ok(!early.some((f) => /sound\//.test(f)) && early.filter((f) => /mp3/.test(f)).length <= 1, 'the start screen fetches one piece of music at most', early.join(' ')); ok(before !== 'running', 'no sound before the first touch', before);
  if (phone) await p.touchscreen.tap(200, 30); else await p.mouse.click(450, 20);
  await p.waitForFunction(() => app.audio.ctx.state === 'running' && app.music.now, {}, { timeout: 20000 }); ok(await p.evaluate(() => app.music.now.file) === 'banners', 'banners comes first');
  await p.evaluate(() => document.getElementById('btn-start').click()); await p.waitForFunction(() => app.game, {}, { timeout: 90000 }); await p.waitForFunction(() => app.music.now && app.music.now.name === 'calm', {}, { timeout: 60000 });
  await p.waitForFunction(() => app.audio.busy + app.audio.queue.length === 0, {}, { timeout: 90000 }); ok(await p.evaluate(() => Object.values(app.audio.takes).flat().filter(Boolean).length) > 120, 'the recorded takes are there', await p.evaluate(() => Object.values(app.audio.takes).flat().filter(Boolean).length));
  await p.evaluate(() => {
    window.H = {}; app.audio.heard = (n, v, pan, real) => { (H[n] ||= [0, 0])[real ? 0 : 1]++; };
    const g = app.game, t = g.ents.find((e) => e.owner === 0 && e.type === 'town'), A = ['swordsman', 'guardsman', 'spearman', 'elephant', 'archer', 'horseman', 'cannon'], Z = ['swordsman', 'spearman', 'horseman', 'archer', 'elephant'];
    for (let i = 0; i < 50; i++) { const y = t.y - 5 + Math.floor(i / 5) * 0.9; g.addUnit(A[i % 7], 0, t.x + 6 + (i % 5) * 0.8, y); g.addUnit(Z[i % 5], 1, t.x + 12 + (i % 5) * 0.8, y); }
    app.renderer.centerOn(t.x + 9, t.y); g.cmdMove(g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && e.type !== 'villager'), t.x + 13, t.y, true);
    window.cost = [0, 0]; const s = app.audio.play.bind(app.audio); app.audio.play = (...a) => { const q = performance.now(); s(...a); cost[0] += performance.now() - q; cost[1]++; };
  });
  await p.waitForTimeout(15000);
  const r = await p.evaluate(() => ({ N, H, cost, file: app.music.now && app.music.now.name, bufs: app.music.bufs.size, whole: app.music.now && app.music.now.whole ? app.music.now.buf.duration - app.music.now.loop : 0 }));
  ok(Object.keys(r.H).length > 6, 'a battle is heard [recorded, made in code]', JSON.stringify(r.H)); ok(['battle', 'last'].includes(r.file), 'music of battle', r.file); ok(r.bufs <= 3, 'pieces kept unpacked', r.bufs);
  ok(r.N.most <= 34, 'sources at once at most', r.N.most); ok(Math.abs(r.whole) < 1e-4, 'the round is exact'); console.log('      time spent on starting sounds:', (r.cost[0] / Math.max(1, r.cost[1])).toFixed(2), 'ms each,', r.cost[1], 'asked for');
  await p.evaluate(() => { app.audio.setMuted(true); app.music.refresh(); }); await p.waitForTimeout(1500); const n = await p.evaluate(() => N.all); await p.waitForTimeout(3000); ok(await p.evaluate(() => N.all) === n, 'silent when sound is turned off');
  const t = await p.evaluate(async () => { app.audio.setMuted(false); app.paused = true; app.music.want = null; const at = await app.music.film('intro', 'title'); return [at, app.audio.ctx.currentTime, app.music.now.file]; }); ok(t[0] !== null && t[2] === 'intro', 'film() plays the intro and tells when', t.join(' '));
  ok(!errs.length, 'no errors', errs.join(' | ')); ok(!miss.some((f) => /sound|music|voice/.test(f)), 'no sound file is missing', miss.join(' ')); console.log(bad ? `${bad} wrong` : 'all well'); await b.close(); process.exit(bad ? 1 : 0);
})().catch((e) => { console.log('FAIL', e.message); process.exit(1); });
