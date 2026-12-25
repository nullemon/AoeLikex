// Pictures of the story box at given moments: node tools/tests/story.cjs <outfolder> 1440x810 "0.5,6,9,14" [id] [touch]    (server on 8123, Playwright)
const { chromium } = require('playwright');
(async () => {
  const [out, size = '1440x810', at = '0.5,6,9', id = 'haldighati', touch] = process.argv.slice(2), [w, h] = size.split('x').map(Number), b = await chromium.launch();
  const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: !!touch, isMobile: !!touch, deviceScaleFactor: touch ? 2 : 1 }), p = await c.newPage();
  p.on('pageerror', (e) => console.log('ERROR', e.stack.slice(0, 500))); p.on('response', (r) => r.status() >= 400 && console.log('answer', r.status(), r.url())); p.on('console', (m) => m.type() === 'error' && console.log('console', m.text().slice(0, 200)));
  await p.goto(`http://localhost:8123/tools/tests/story.html?id=${id}`); await p.waitForFunction(() => window.story && story.on && story.box, {}, { timeout: 60000 });
  // the clock is turned by hand, so that a slow computer shows the same as a quick one
  await p.evaluate(() => { const f = story.frame.bind(story); window.run = async (to) => { story.frame = f; while (story.clock < to && story.on) { story.last = performance.now() - 50; const raf = window.requestAnimationFrame; window.requestAnimationFrame = () => 0; f(performance.now()); window.requestAnimationFrame = raf; await new Promise((ok) => setTimeout(ok, story.go && story.go.hold ? 60 : 0)); } }; story.frame = () => {}; });
  for (const t of at.split(',')) { await p.evaluate((q) => run(q), +t); await p.screenshot({ path: `${out}/story_${w}_${t}.png` }); console.log(t, await p.evaluate(() => [story.n, story.door.toFixed(2), story.line.textContent, story.clock.toFixed(1)].join(' | '))); }
  console.log(JSON.stringify(await p.evaluate(() => [...document.querySelectorAll('#screen-story .words, #screen-story button')].map((e) => { const r = e.getBoundingClientRect(); return [e.textContent.slice(0, 10), Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height), e.scrollHeight > e.clientHeight + 1 ? 'TOO LONG' : '']; }))));
  await b.close();
})();
