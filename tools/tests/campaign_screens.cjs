// [PORT=8123] [SHOTS=<folder>] node tools/tests/campaign_screens.cjs [w m]: the way through a campaign on the real pages of a computer: the board Campaigns, the map,
// Begin, a battle lost, its history, the same battle won, Next battle back to the map, the next battle begun, Save and leave, and the board Continue. Once more in a
// browser that keeps nothing. (The map itself, at every size and with keys and touch: tools/tests/campmap.cjs.) Needs Playwright and a server of the game.
const { chromium } = require('playwright'), path = require('path'), S = process.env.SHOTS, URL_ = `http://localhost:${process.env.PORT || 8123}/?seed=7`;
const SIZES = { w: [1920, 1080], m: [1366, 768] };
let faults = 0; const check = (ok, what) => { console.log(ok ? '  ok   ' : '  FAULT', what); if (!ok) faults++; };

async function way(b, key, refused) {
  const [width, height] = SIZES[key]; console.log(`${width}x${height}${refused ? ', storage refused' : ''}`);
  const c = await b.newContext({ viewport: { width, height } }), p = await c.newPage(); let errors = 0; p.setDefaultTimeout(90000);
  p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 500)); });
  if (refused) await p.addInitScript(() => { for (const n of ['localStorage', 'sessionStorage']) Object.defineProperty(window, n, { get() { throw new Error('refused'); } }); });
  await p.addInitScript(() => { setInterval(() => { const s = document.querySelector('[data-do="skip"]'); if (s && s.offsetParent && !window.reads) s.click(); }, 500); }); // the told stories (js/story.js)
  const shot = async (n) => { if (S) { await p.waitForTimeout(700); await p.screenshot({ path: path.join(S, `camp_${key}_${n}.png`) }); } };
  const ready = () => p.waitForFunction(() => window.app && app.title && !document.getElementById('btn-start').disabled);
  const playing = (id) => p.waitForFunction((i) => app.game && app.game.mission && app.game.mission.id === i && !app.hold && !app.paused && !app.game.over, id);
  const end = async (over) => { await p.waitForTimeout(400); await p.evaluate((o) => { app.game.checkVictory = function () { this.over = o; }; }, over); await p.locator('#screen-end').waitFor({ state: 'visible' }); };
  const history = async () => { if (!(await p.locator('#end-history').isVisible()) && await p.locator('#btn-tale').isVisible()) { await p.evaluate(() => { window.reads = 1; }); await p.click('#btn-tale'); const t0 = Date.now(), told = await p.waitForFunction(() => app.story.on && /This is what truly happened.{60}/s.test(document.getElementById('screen-story')?.textContent), null, { timeout: 10000 }).then(() => true, () => false); console.log('        the page of the history was there after', Date.now() - t0, 'ms'); await p.waitForTimeout(900); await p.evaluate(() => { window.reads = 0; }); await p.keyboard.press('Escape'); await p.waitForTimeout(1800); return told && p.locator('#screen-end').isVisible(); } if (await p.locator('#btn-truth').isVisible()) await p.click('#btn-truth'); await p.waitForTimeout(300); /* after a defeat it lies behind a button, after a victory it is there at once */ return (await p.locator('#end-history').isVisible()) && /What happened/.test(await p.textContent('#end-history')); };
  const fights = () => p.$$eval('.cm-near .cm-fight', (l) => l.map((e) => e.dataset.fight + (e.getAttribute('aria-pressed') === 'true' ? '*' : '')).join(' '));

  await p.goto(URL_); await ready(); const [one, two] = await p.evaluate(async () => (await import('./js/campaigns.js')).CAMPAIGNS.find((q) => q.id === 'pratap').chapters.map((q) => q.id));
  await p.click('[data-board=legends]'); await p.waitForSelector('.cm-there'); await p.waitForTimeout(900); await shot('1_map');
  await p.click('[data-campaign=pratap] .cm-thing'); await p.waitForSelector('.cm-near .cm-fight', { state: 'attached' }); await p.waitForTimeout(900); await shot('2_legend');
  check((await fights()) === one + '*', 'at first only the first battle, and it is chosen');
  await p.click('#btn-start'); await playing(one); await end('defeat'); await shot('3_lost');
  check(await p.locator('#btn-next').isHidden(), 'lost: no next battle'); check(await history(), 'lost: the history can be read');
  await p.click('#btn-again'); await playing(one); await end('victory'); await shot('4_won');
  check(await p.locator('#btn-next').isVisible(), 'won: the next battle'); check(await history(), 'won: the history can be read');
  await p.evaluate(() => { window.old = true; }); await p.click('#btn-next');
  if (refused) { await p.waitForFunction(() => !window.old && window.app); await ready(); check(!errors, 'no errors on the page'); await c.close(); return; } // nothing was kept: the start screen as for a first visit
  await p.waitForSelector('.cm-near .cm-fight', { state: 'attached' }); await p.waitForTimeout(1500); await shot('5_next');
  check((await fights()) === `${one} ${two}*` && (await p.evaluate(() => app.play)) === two, 'the map at the same legend, the second battle open and chosen');
  await p.click('#btn-start'); await playing(two); check(true, 'the second battle begins');
  await p.waitForTimeout(1500); await p.click('#btn-menu'); await p.evaluate(() => { window.old = true; }); await p.click('#btn-title');
  await p.waitForFunction(() => !window.old && window.app); await ready(); await p.waitForTimeout(2000);
  for (let n = 0; n < 3 && !(await p.locator('[data-board=on]').isVisible()); n++) { await p.keyboard.press('Escape'); await p.waitForTimeout(1200); } // from the map to the boards
  await shot('6_back'); check(await p.locator('[data-board=on]').isVisible(), 'the board Continue hangs there'); await p.click('[data-board=on]'); await playing(two); check(true, 'and the battle goes on');
  check(!errors, 'no errors on the page'); await c.close();
}
(async () => {
  const b = await chromium.launch(), keys = process.argv.slice(2);
  for (const key of keys.length ? keys : Object.keys(SIZES)) { await way(b, key, false); if (key === 'm') await way(b, key, true); }
  await b.close(); console.log(faults ? `${faults} FAULTS` : 'all well'); process.exit(faults ? 1 : 0);
})().catch((e) => { console.log('STOPPED', e.message); process.exit(1); });
