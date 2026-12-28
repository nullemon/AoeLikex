// The Map Builder shows the four kingdoms in red, blue, yellow and green, whatever colour the player wears, gives the player's colour back, and no name runs over its button.
//   node tools/tests/mapcolours.cjs [port]      (tools/serve.py must run)
const { chromium } = require('playwright'), port = process.argv[2] || 8000;
(async () => {
  const b = await chromium.launch({ args: ['--mute-audio'] }), p = await (await b.newContext({ viewport: { width: 1920, height: 1080 } })).newPage(), bad = []; p.on('pageerror', (e) => bad.push(e.message));
  await p.goto(`http://localhost:${port}/?seed=6&mute=1`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled); await p.waitForTimeout(1200);
  const tints = await p.evaluate(async () => {
    app.cloth = 5; app.dress(5); const m = await import('/js/mapmaker.js'), O = await import('/js/ownmap.js'), M = window.M = await m.openMaker(app), S = new O.Sketch(161, 'ganges', 'My map'); [[60, 60], [70, 52], [60, 74], [72, 66]].forEach((q, n) => { S.starts[n] = q; }); M.close(); await M.begin(S);
    await new Promise((ok) => setTimeout(ok, 1500)); await document.fonts.ready;
    const hue = (r, g, l) => { const h = Math.max(r, g, l), d = h - Math.min(r, g, l); return d < 50 ? -1 : (h === r ? ((g - l) / d + 6) % 6 : h === g ? (l - r) / d + 2 : (r - g) / d + 4) * 60; }, WANT = [4, 211, 44, 118]; // vermilion, indigo, turmeric, leaf
    return WANT.map((want, n) => { const f = M.cloth(n, 0), c = document.createElement('canvas'); c.width = f.sw; c.height = f.sh; const x = c.getContext('2d'); x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh); const d = x.getImageData(0, 0, f.sw, f.sh).data; let all = 0, like = 0; for (let i = 0; i < d.length; i += 4) { if (d[i + 3] < 200) continue; const h = hue(d[i], d[i + 1], d[i + 2]); if (h < 0) continue; all++; if (Math.min(Math.abs(h - want), 360 - Math.abs(h - want)) < 14) like++; } return like / (all || 1); });
  });
  tints.forEach((t, n) => { if (t < 0.5) bad.push(`the flag of kingdom ${n + 1} is not ${['red', 'blue', 'yellow', 'green'][n]}: only ${Math.round(t * 100)} of 100 points are`); });
  const kits = await p.$$eval('#mapmaker .kits button', (q) => q.map((x) => x.textContent)); for (let n = 0; n < kits.length; n++) {
    await p.click(`#mapmaker .kits button >> nth=${n}`); if (kits[n] === 'Kingdoms') await p.click('#mapmaker .list button:has-text("House")'); await p.waitForTimeout(100);
    bad.push(...await p.$$eval('#mapmaker .cmd span', (q) => q.filter((s) => s.offsetParent).map((s) => { const r = document.createRange(); r.selectNodeContents(s); const w = r.getBoundingClientRect().width, c = s.getBoundingClientRect().width; return w > c ? `"${s.textContent}" is ${Math.round(w)} wide, its button ${Math.round(c)}` : ''; }).filter(Boolean)));
  }
  const after = await p.evaluate(() => { M.changed = false; const hall = (o) => app.sprites.dyeName(o); M.leave(); return hall(0); }); if (after !== '#8a3f9c') bad.push('the player does not wear his own colour again: ' + after);
  // on the smallest computer screen, with everything that still waits for its pictures (?standins): every tile has a picture, every name fits, and only the trees need to be pushed along
  await p.setViewportSize({ width: 1280, height: 720 }); await p.goto(`http://localhost:${port}/?seed=6&mute=1&standins`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled, null, { timeout: 90000 });
  await p.evaluate(async () => { const m = await import('/js/mapmaker.js'), O = await import('/js/ownmap.js'), M = window.M = await m.openMaker(app), S = new O.Sketch(161, 'ganges', 'My map'); [[60, 60], [70, 52], [60, 74], [72, 66]].forEach((q, n) => { S.starts[n] = q; }); M.close(); await M.begin(S); });
  const more = await p.$$eval('#mapmaker .kits button', (q) => q.map((x) => x.textContent)); if (!more.includes('Town')) bad.push('there is no list of the new buildings'); for (let n = 0; n < more.length; n++) {
    await p.click(`#mapmaker .kits button >> nth=${n}`); await p.waitForTimeout(more[n] === 'Trees' ? 2500 : 700);
    bad.push(...await p.evaluate((kit) => { const l = document.querySelector('#mapmaker .list'), out = kit !== 'Trees' && l.scrollWidth > l.clientWidth + 1 ? [`the list ${kit} is ${l.scrollWidth} wide and has ${l.clientWidth}`] : []; for (const s of document.querySelectorAll('#mapmaker footer .cmd span')) { if (!s.offsetParent) continue; const r = document.createRange(); r.selectNodeContents(s); if (r.getBoundingClientRect().width > s.getBoundingClientRect().width) out.push(`"${s.textContent}" is wider than its button`); if (s.previousSibling.hidden) out.push(`"${s.textContent}" has no picture`); } return out; }, more[n]));
  }
  for (const x of new Set(bad)) console.log('BAD ', x); console.log(bad.length ? `${new Set(bad).size} faults` : 'all well'); await b.close(); process.exit(bad.length ? 1 : 0);
})();
