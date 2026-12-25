// The story of one battle, before and after it: node tools/tests/chapter.cjs <battle> <outfolder> [folder with story files that are not in the game yet]    (server on 8123, Playwright)
// Every paragraph: its own drawing, its words, the second at which the narrator begins them. Then Back, Escape, and a phone held sideways and upright.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const [id, out, extra] = process.argv.slice(2), root = path.join(__dirname, '../../'), b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] }); let bad = 0; const is = (ok, what, more = '') => { console.log(ok ? 'ok  ' : 'BAD ', what, more); if (!ok) bad++; };
  const file = (f) => { const a = extra && path.join(extra, f); return JSON.parse(fs.readFileSync(a && fs.existsSync(a) ? a : path.join(root, 'assets/story', f), 'utf8')); }, plain = (t) => t.replace(/<[^>]*>/g, '').replace(/\s+/g, ' ').trim();
  const open = async (name, w, h, o = {}) => {
    const c = await b.newContext({ viewport: { width: w, height: h }, ...o }), p = await c.newPage(); p.on('pageerror', (e) => { console.log('ERROR', e.stack.slice(0, 600)); bad++; }); p.on('response', (r) => { if (r.status() >= 400 && r.url().includes('/assets/')) { console.log('MISSING', r.url()); bad++; } });
    if (extra) await p.route('**/assets/story/**', (r) => { const f = path.join(extra, new URL(r.request().url()).pathname.split('/assets/story/')[1]); return fs.existsSync(f) ? r.fulfill({ path: f }) : r.continue(); });
    await p.goto('http://localhost:8123/tools/tests/story.html?id=' + name); await p.waitForFunction(() => document.title === 'press', {}, { timeout: 120000 }); await p.mouse.click(5, 5); await p.waitForFunction(() => story.on, {}, { timeout: 60000 }); return p;
  };
  const drawn = (p, n) => p.waitForFunction((n) => story.n === n && story.ready, n, { timeout: 90000 });
  for (const name of ['before_' + id, id]) {
    const want = file(name + '.json').pages.flatMap((q) => { const s = JSON.parse(fs.readFileSync(path.join(root, 'assets/story/voice', q.voice + '.json'))); let n = 0; return q.parts.map((x) => { const t = plain(x.text), start = s.s[n]; let got = ''; while (n < s.t.length && got.length < t.length - 1) got = (got + ' ' + plain(s.t[n++])).trim(); return { picture: x.picture, text: t, start, whole: got === t }; }); });
    const p = await open(name, 1440, 810); is((await p.evaluate(() => story.parts.length)) === want.length, name + ': paragraphs', want.length);
    for (let i = 0; i < want.length; i++) {
      await drawn(p, i); const a = await p.evaluate(() => ({ picture: story.parts[story.n].picture, text: story.text, start: story.start, read: !!story.read })), g = want[i];
      is(a.picture === g.picture && plain(a.text) === g.text && g.whole && a.read && (Math.abs(a.start - g.start) < 0.25), `${name} ${i + 1}: ${a.picture}, "${plain(a.text).slice(0, 34)}..." from second ${a.start.toFixed(1)}`, plain(a.text) === g.text ? '' : a.text);
      await p.evaluate(() => story.rest()); await p.waitForTimeout(3500); await p.screenshot({ path: `${out}/${name}_${i + 1}.png` }); if (i < want.length - 1) await p.evaluate(() => story.open(story.n + 1)); // rest() would let the button leave the page
    }
    await p.context().close();
    let q = await open(name, 1440, 810); await q.click('[data-do="back"]'); is((await q.title()) === 'over back', name + ': Back'); await q.context().close(); q = await open(name, 1440, 810); await q.keyboard.press('Escape'); is((await q.title()) === 'over true', name + ': Escape skips'); await q.context().close();
    for (const [w, h] of [[844, 390], [390, 844]]) {
      q = await open(name, w, h, { reducedMotion: 'reduce', hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
      for (let i = 0; i < want.length; i++) { await drawn(q, i); await q.evaluate(() => story.rest()); await q.waitForTimeout(900); const r = await q.evaluate(() => ({ text: story.told.scrollHeight <= story.told.clientHeight + 1, size: parseFloat(getComputedStyle(story.words).fontSize), dos: story.dos.every((e) => { const x = e.getBoundingClientRect(); return x.left >= -1 && x.top >= -1 && x.right <= innerWidth + 1 && x.bottom <= innerHeight + 1; }) })); is(r.text && r.dos, `${name} ${i + 1} on ${w} x ${h}: words and buttons fit`, r.size.toFixed(1) + ' px'); if (i === 1) await q.screenshot({ path: `${out}/${name}_${w}.png` }); if (i < want.length - 1) await q.evaluate(() => story.open(story.n + 1)); }
      await q.context().close();
    }
  }
  await b.close(); console.log(bad ? bad + ' BAD' : 'all good'); process.exit(bad ? 1 : 0);
})();
