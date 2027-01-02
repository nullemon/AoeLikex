// The campaign map of the game itself, picture by picture.   node mapfilm.cjs <address of the game> <out folder> [pictures] [every]
// The page's clock stands still and is moved on by hand, 1/24 s a picture. Menus are hidden. The way from battle to battle is drawn in as the game draws it after a victory.
const { chromium } = require('playwright'); const [, , URL_, OUT, N = '126', STEP = '1'] = process.argv;
(async () => {
  const b = await chromium.launch(), p = await (await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 })).newPage(); p.on('pageerror', (e) => console.log('ERR', e.message));
  await p.goto(`${URL_}/?seed=7&all`); await p.waitForFunction(() => window.app && app.title && !document.getElementById('btn-start').disabled, {}, { timeout: 150000 }); await p.waitForSelector('#boards:not([inert])', { timeout: 60000, state: 'attached' }); await p.waitForTimeout(500);
  await p.click('[data-board=legends]'); await p.waitForSelector('.cm-there', { timeout: 20000 }); await p.waitForTimeout(1500);
  await p.addStyleTag({ content: '.cm-back,.cm-turn,.court,.cm-top,.cm-say,.cm-head,.cm-legend.soon,.cm-legend small,.cm-title,#settings,.view > :not(.campmap):not(.court),button:not(.cm-legend):not(.cm-fight){opacity:0 !important;pointer-events:none} *{outline:none !important} .cm-fight{animation:none !important}' });
  await p.evaluate(() => { const all = [...document.querySelectorAll('button.cm-legend')]; document.activeElement?.blur(); return all.length; });
  await p.clock.install(); await p.clock.pauseAt(Date.now() + 2000);
  const GO = 34, LAND = 54; let gone = false;
  for (let k = 0; k < +N; k++) {
    if (k === GO) await p.evaluate(() => { document.querySelector('[data-campaign=bajirao]').click(); });
    await p.clock.runFor(1000 / 24); if (k >= GO && k < GO + 3) await p.waitForTimeout(250);
    await p.evaluate(([k, L]) => { document.activeElement?.blur(); for (const b of document.querySelectorAll('.cm-fight')) b.setAttribute('aria-pressed', 'false'); const S = [...document.querySelectorAll('.cm-sheet:not([hidden]) .cm-step')], F = [...document.querySelectorAll('.cm-fight')], ease = (u) => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
      S.forEach((s, i) => { const u = ease((k - L - 3 - i * 13) / 17); s.classList.remove('gone'); s.style.strokeDashoffset = String(1 - u); }); F.forEach((f, i) => { const u = i ? ease((k - L - 3 - (i - 1) * 13 - 13) / 8) : ease((k - L) / 6); f.style.opacity = u; f.style.scale = String(.7 + .3 * u); }); }, [k, LAND]);
    if (k % +STEP === 0) await p.screenshot({ path: `${OUT}/m${String(k).padStart(3, '0')}.jpg`, type: 'jpeg', quality: 95, animations: 'allow' });
  }
  await b.close();
})();
