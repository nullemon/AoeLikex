// SHOTS=<folder> node tools/tests/glow.cjs [battle ...]: never the light of a hero without the hero. Needs Playwright and the server on port 8123.
// 1. When the curtain of a battle rises, the pictures of every hero in it are at hand. 2. One who comes later, his pictures held up on the way: no light and no flag until he is there himself.
const { chromium } = require('playwright'), path = require('path'), S = process.env.SHOTS, LIST = process.argv.slice(2);
let faults = 0; const check = (ok, what) => { console.log(ok ? '  ok   ' : '  FAULT', what); if (!ok) faults++; };
(async () => {
  const b = await chromium.launch();
  for (const [width, height] of [[1280, 800], [390, 780]]) for (const id of LIST.length ? LIST : ['kanchi', 'haldighati']) {
    const p = await b.newPage({ viewport: { width, height } }); let errors = 0, held = null; p.setDefaultTimeout(90000); console.log(`${width}x${height} ${id}`);
    p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 400)); }); p.on('response', (r) => { if (r.status() >= 400) { errors++; console.log(r.status(), r.url()); } });
    await p.goto('http://localhost:8123/?seed=7'); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
    await p.evaluate(async (id) => {
      const { faceOf } = await import(new URL('js/data.js', document.baseURI).href), R = app.renderer, draw = R.draw, image = CanvasRenderingContext2D.prototype.drawImage; window.seen = { draws: 0, bare: new Set(), pools: 0, heroes: new Set() };
      CanvasRenderingContext2D.prototype.drawImage = function (i, ...a) { if (i.width === 128 && i.height === 64 && a.length === 4) seen.pools++; return image.call(this, i, ...a); };
      R.draw = function (g, ...a) { seen.pools = 0; const r = draw.call(this, g, ...a); if (g === app.game && !app.hold) { seen.draws++; for (const e of g.ents) if (e.kind === 'unit' && e.def.hero && !e.dead) { seen.heroes.add(e.type); if (!app.sprites.there(faceOf(e))) seen.bare.add(e.type); } } return r; };
      const { summon } = await import(new URL('js/campaigns.js', document.baseURI).href); await summon(id); // the files of a battle are fetched when it is asked for
      app.play = id; app.told.add(id); // not the story before it
    }, id);
    await p.evaluate(() => document.getElementById('btn-start').click()); await p.waitForFunction(() => app.game && app.game.mission && !app.hold && seen.draws > 12, {}, { timeout: 240000 });
    const s = await p.evaluate(() => [[...seen.heroes], [...seen.bare]]); check(s[0].length && !s[1].length, `the curtain rises on ${s[0].join(', ')}; without a picture: ${s[1].join(', ') || 'nobody'}`);
    if (S) await p.screenshot({ path: path.join(S, `glow_${id}_${width}_open.png`) });
    await p.evaluate(() => { app.frame = () => {}; app.sprites.sheets.delete('bangash.png'); app.game.ents = app.game.ents.filter((e) => e.kind !== 'unit'); app.game.revealAll(); });
    await p.route(/bangash\.png/, async (r) => { await new Promise((ok) => { held = ok; }); r.continue(); });
    const look = () => p.evaluate(() => { const R = app.renderer; R.zoomTo = null; R.cam.zoom = 1.6; R.centerOn(window.H.x, window.H.y); R.draw(app.game, app.view, 1, 1 / 30); return [seen.pools, app.sprites.there('bangash')]; });
    await p.evaluate(() => { const g = app.game, c = g.map.N / 2; window.H = g.addUnit('bangash', 0, c, c); }); await look(); await p.waitForTimeout(400);
    let q = await look(); check(q[0] === 0 && !q[1], 'his pictures are on the way: no light on the ground'); if (S) await p.screenshot({ path: path.join(S, `glow_${id}_${width}_wait.png`) });
    if (held) held(); await p.waitForFunction(() => app.sprites.there('bangash')); q = await look(); check(q[0] === 1, 'he is there, and his light with him'); if (S) await p.screenshot({ path: path.join(S, `glow_${id}_${width}_there.png`) });
    check(!errors, 'no errors on the page'); await p.close();
  }
  await b.close(); console.log(faults ? faults + ' FAULTS' : 'all is well'); process.exit(faults ? 1 : 0);
})();
