// SHOTS=<folder> node tools/tests/campaign_screens.cjs [w m l p]: the way through a campaign on the real pages, with a picture of every step.
// Needs Playwright and the server on port 8123. Porus gets four chapters here (the later ones are Kalinga under new names), and more legends are added
// to try a long list; the game itself knows nothing of them. Leaves with an error if anything fails.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), S = process.env.SHOTS || './';
const SIZES = { w: [1440, 810], m: [1280, 720], l: [844, 390, 1], p: [390, 844, 1] };
const LIST = () => fs.readFileSync(path.join(__dirname, '../../js/campaigns.js'), 'utf8') + `
CAMPAIGNS[0].chapters.splice(1, 99, { id: 'two', title: 'Test Chapter', place: 'Odisha', year: '320 BCE' }, { id: 'three', title: 'Siege of the Test', place: 'Odisha', year: '319 BCE' }, { id: 'four', title: 'Last Test', place: 'Odisha', year: '318 BCE' });
const { kalinga } = await import('./missions/ashoka.js'); for (const c of CAMPAIGNS[0].chapters.slice(1)) MISSIONS[c.id] = { ...kalinga, id: c.id, title: c.title };
if (globalThis.many) for (let k = CAMPAIGNS.length + 1; k < 26; k++) CAMPAIGNS.push({ ...CAMPAIGNS[k % 3], id: 'x' + k, legend: 'Legend ' + k, chapters: [{ id: 'y' + k, title: 'T', place: 'P', year: '1' }] });`;
let faults = 0; const check = (ok, what) => { console.log(ok ? '  ok   ' : '  FAULT', what); if (!ok) faults++; };

async function way(b, key, refused) { // refused: a browser that keeps nothing
  const [width, height, touch] = SIZES[key]; let errors = 0; console.log(`${width}x${height}${refused ? ', storage refused' : ''}`);
  const c = await b.newContext({ viewport: { width, height }, hasTouch: !!touch, isMobile: !!touch, deviceScaleFactor: touch ? 2 : 1 });
  await c.route(/\/js\/campaigns\.js(\?|$)/, (r) => r.fulfill({ contentType: 'text/javascript', body: LIST() }));
  const page = async () => { const p = await c.newPage(); p.setDefaultTimeout(60000); p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 500)); }); await p.addInitScript(() => { setInterval(() => { const b = document.querySelector('[data-do="skip"]'); if (b && b.offsetParent) b.click(); }, 500); }); return p; }; // the told stories before and after a chapter (js/story.js) are passed over
  const ready = (p) => p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled, {}, { timeout: 90000 });
  const p = await page(), $ = (id) => p.locator('#' + id);
  if (refused) await p.addInitScript(() => { for (const n of ['localStorage', 'sessionStorage']) Object.defineProperty(window, n, { get() { throw new Error('refused'); } }); });
  const shot = async (n, q = p) => { await q.waitForTimeout(700); if (!refused) await q.screenshot({ path: path.join(S, `camp_${key}_${n}.png`) }); };
  const plates = () => p.$$eval('#legends .battle', (l) => l.map((e) => (e.disabled ? '-' : 'o')).join(''));
  const fits = () => p.evaluate(() => { const r = (q) => document.querySelector(q).getBoundingClientRect(), a = r('.court'); return a.bottom <= innerHeight && ['#battles', '#btn-start', '#btn-help', '.order .tale'].every((q) => r(q).bottom <= a.bottom + 1 && r(q).right <= a.right + 1); });
  const end = async (over) => { await p.waitForFunction(() => app.game && !app.game.over && !app.paused); await p.waitForTimeout(400); await p.evaluate((o) => { app.game.checkVictory = function () { this.over = o; }; }, over); await $('screen-end').waitFor({ state: 'visible' }); };
  const truth = async () => (await $('end-history').isVisible()) && /What happened/.test(await $('end-history').textContent());

  await p.goto('http://localhost:8123/?seed=7'); await ready(p); await shot('1_legends');
  check(await fits() && await p.evaluate(() => app.play === null), 'opens with the open match chosen');
  await p.click('[data-legend=porus]'); await p.waitForFunction(() => document.getElementById('start-lede').textContent.length > 50); await shot('2_chapters');
  check(await plates() === 'o---' && await fits(), 'only the first chapter is open');
  await p.click('#btn-start'); await end('defeat'); await shot('3_lost');
  check(await $('btn-next').isHidden() && await truth(), 'lost: the true story, and no next chapter');
  await p.click('#btn-again'); await end('victory'); await shot('4_won');
  check(await $('btn-next').isVisible() && await truth(), 'won: the true story, and the next chapter');
  await p.click('#btn-next'); await $('screen-next').waitFor({ state: 'visible' }); await shot('5_next');
  check(await $('next-title').textContent() === 'Test Chapter' && (await $('next-when').textContent()).startsWith('Chapter 2'), 'its opening story is told first');
  await p.click('#btn-march'); await p.waitForFunction(() => app.game.mission.id === 'two' && !app.paused && !app.hold && !app.game.over); check(await $('screen-next').isHidden(), 'the second chapter begins');
  if (refused) { await end('victory'); check(await $('btn-next').isVisible(), 'chapters still open one after the other'); check(!errors, 'no errors on the page'); await c.close(); return; }

  await p.evaluate(() => { app.autosave(); app.togglePause(); window.old = true; }); await p.click('#btn-title'); await p.waitForFunction(() => !window.old && window.app); await ready(p); await shot('6_back');
  check(await plates() === 'oo--' && await p.evaluate(() => app.play === 'two') && await fits(), 'the menu opens where one was');
  check(/Test Chapter/.test(await $('btn-continue').textContent()), 'the battle can be continued'); await p.click('#btn-continue'); await p.waitForFunction(() => app.game && app.game.mission.id === 'two'); check(true, 'and goes on');
  await p.close();

  const q = await page(); await q.addInitScript(() => { globalThis.many = true; }); await q.goto('http://localhost:8123/?seed=7'); await ready(q); await q.waitForTimeout(500);
  let pages = 1; while (await q.isEnabled('#legend-on') && pages < 30) { await q.click('#legend-on'); await q.waitForTimeout(150); pages++; }
  await shot('7_many', q); check(/ to 25 of 25/.test(await q.textContent('#legend-count')), `25 legends on ${pages} pages`);
  await q.click('[data-legend=x25]'); check(await q.evaluate(() => app.play === 'y25'), 'the last of them can be chosen');
  check(!errors, 'no errors on the page'); await c.close();
}
(async () => {
  const b = await chromium.launch(), keys = process.argv.slice(2);
  for (const key of keys.length ? keys : Object.keys(SIZES)) { await way(b, key, false); if (key === 'w') await way(b, key, true); }
  await b.close(); console.log(faults ? `${faults} FAULTS` : 'all well'); process.exit(faults ? 1 : 0);
})().catch((e) => { console.log('STOPPED', e.message); process.exit(1); });
