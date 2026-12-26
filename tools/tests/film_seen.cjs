// [PORT=8123] node tools/tests/film_seen.cjs [visits]: the start menu wakes up on every visit, with the opening film and after it was seen. Needs Playwright and the server.
// index.html leaves the film out for browsers that call themselves automatic, so every other test runs without it; this one hides that mark and sees what a player sees.
// 1. First visit: the film comes, the boards rest; a click skips it, the boards wake. 2. Every later visit: no film, the boards wake. 3. The same with the menu's script slow to arrive.
const { chromium } = require('playwright'), PORT = process.env.PORT || 8123, VISITS = +process.argv[2] || 3;
let faults = 0; const check = (ok, what) => { console.log(ok ? '  ok   ' : '  FAULT', what); if (!ok) faults++; };
(async () => {
  const b = await chromium.launch({ args: ['--disable-blink-features=AutomationControlled'] }), c = await b.newContext({ viewport: { width: 1366, height: 768 } }), p = await c.newPage(); let errors = 0;
  p.setDefaultTimeout(120000); p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 400)); });
  const awake = () => p.waitForFunction(() => window.app?.title && document.getElementById('boards')?.inert === false, null, { timeout: 60000 }).then(() => true, () => false);
  const opens = async () => { // a real click; how long it takes is said, since a busy machine makes it slow and a dead board never answers
    const from = Date.now(), took = () => ((Date.now() - from) / 1000).toFixed(1) + ' s';
    try { await p.click('[data-board="help"]', { timeout: 60000 }); } catch (e) { console.log('        the click did not get through in', took(), e.message.split('\n').slice(0, 9).join(' | ')); return false; }
    const clicked = took(), ok = await p.waitForSelector('[data-board="help"][aria-expanded="true"]', { timeout: 20000 }).then(() => true, () => false);
    console.log(`        clicked after ${clicked}, ${ok ? 'open' : 'NOT open'} after ${took()}`); return ok;
  };
  await p.goto(`http://localhost:${PORT}/`);
  check(await p.evaluate(() => window.FILM), 'the page takes this browser for a player\'s');
  check(await p.waitForFunction(() => window.app?.intro?.on && document.getElementById('intro')).then(() => true, () => false), 'first visit: the film comes');
  await p.waitForTimeout(3000); await p.mouse.click(600, 400); check(await awake(), 'first visit: film skipped, the menu is awake'); check(await opens(), 'first visit: a board can be pressed');
  for (let k = 2; k <= VISITS + 2; k++) {
    const slow = k === VISITS + 2, name = slow ? 'slow connection' : `visit ${k}`;
    if (slow) await p.route(/\/js\/startmenu\.js/, async (r) => { await new Promise((q) => setTimeout(q, 5000)); await r.continue(); });
    await p.reload(); check(await awake(), `${name}: the menu is awake`); check(await opens(), `${name}: a board can be pressed`); check(await p.evaluate(() => !document.getElementById('intro')), `${name}: no film`);
  }
  check(!errors, 'no errors'); await b.close(); console.log(faults ? `${faults} faults` : 'all right'); process.exit(faults ? 1 : 0);
})().catch((e) => { console.log('STOPPED', e.message); process.exit(1); });
