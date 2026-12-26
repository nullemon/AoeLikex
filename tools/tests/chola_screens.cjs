// SHOTS=<folder> PORT=8123 LOOK=x,y node tools/tests/chola_screens.cjs <legend> <chapter> <w|f|l> <mode> <second ...>: plays a chapter of the Chola emperors with its practice player and takes a picture at each of these seconds.
// LOOK: where to look, in tiles of the 72-tile square; without it at the emperor.
const { chromium } = require('playwright'), path = require('path'), SIZES = { w: [1440, 810], f: [1920, 1080], l: [844, 390, 1], p: [390, 844, 1] };
(async () => {
  const [legend, id, key, mode, ...at] = process.argv.slice(2), [width, height, touch] = SIZES[key], b = await chromium.launch(); let errors = 0;
  const c = await b.newContext({ viewport: { width, height }, hasTouch: !!touch, isMobile: !!touch, deviceScaleFactor: touch ? 2 : 1 }), p = await c.newPage(); p.setDefaultTimeout(90000);
  p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 600)); }); p.on('response', (r) => { if (r.status() >= 400) console.log('MISSING', r.url()); });
  await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=7`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  await p.evaluate(async ({ id, legend }) => { const { summon } = await import('/js/campaigns.js'); await summon(id); window.robot = (await import(`/tools/tests/${legend}_play.mjs`)); app.play = id; app.told.add(id); document.getElementById('btn-start').click(); }, { id, legend });
  await p.waitForFunction(() => app.game && app.game.mission && !app.paused); await p.waitForTimeout(1500);
  for (const t of at) {
    const said = await p.evaluate(({ id, mode, t, look }) => {
      const g = app.game, out = [], men = (o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o); let n = 0;
      while (g.time < t && !g.over) { g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') out.push(Math.round(g.time) + ' ' + e.text); if (g.time < t - 1.5) g.events.length = 0; if (++n % 45 === 0) robot.PLAY[id](g, mode, men(0)); }
      const P = g.ents.find((e) => !e.dead && e.type === 'wargateload') || g.ents.find((e) => !e.dead && e.type === 'jarcart') || g.ents.find((e) => e.umbrella && !e.dead && e.owner === 0) || g.ents.find((e) => !e.dead && e.owner === 0 && e.kind === 'unit' && e.type === 'cholaguard'); if (look) app.renderer.centerOn(look[0] + 29, look[1] + 29); else if (P) app.renderer.centerOn(P.x, P.y); return out;
    }, { id, mode, t: +t, look: process.env.LOOK ? process.env.LOOK.split(',').map(Number) : null });
    await p.waitForTimeout(1800); await p.screenshot({ path: path.join(process.env.SHOTS || '.', `${id}_${key}_${t}${process.env.LOOK ? '_' + process.env.LOOK.replace(',', '-') : ''}.png`) });
    if (said.length) console.log(said.join('\n'));
  }
  console.log(errors ? 'page errors: ' + errors : 'no page errors'); await b.close(); process.exitCode = errors ? 1 : 0;
})();
