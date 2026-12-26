// SHOTS=<folder> PORT=8123 LOOK=x,y ZOOM=0.6 LEVEL=standard node tools/tests/legend_screens.cjs <chapter> <w|f|l> <mode> <second ...>: plays a battle of tools/tests/legend.mjs with its practice player
// and takes a picture at each of these seconds. LOOK: a place of the 72-tile square; without it the picture follows the hero. The battle need not stand in the menu yet.
const { chromium } = require('playwright'), path = require('path'), SIZES = { w: [1440, 810], f: [1920, 1080], l: [844, 390, 1], p: [390, 844, 1] };
(async () => {
  const [id, key, mode, ...at] = process.argv.slice(2), [width, height, touch] = SIZES[key], b = await chromium.launch(); let errors = 0;
  const c = await b.newContext({ viewport: { width, height }, hasTouch: !!touch, isMobile: !!touch, deviceScaleFactor: touch ? 2 : 1 }), p = await c.newPage(); p.setDefaultTimeout(90000);
  p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 600)); }); p.on('response', (r) => { if (r.status() >= 400) console.log('MISSING', r.url()); });
  await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=7`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  await p.evaluate(async ([id, level]) => {
    const { MISSIONS, CAMPAIGNS, find } = await import('/js/campaigns.js'), { FILES } = { FILES: { itakhuli: 'lachit', earthwall: 'lachit', alaboi: 'lachit', varkala: 'marthanda', colachel: 'marthanda', kayamkulam: 'marthanda' } };
    const file = await import(`/js/missions/${FILES[id]}_${id}.js`); MISSIONS[id] ||= { id, title: id, ...file[id] };
    if (!find(id)) CAMPAIGNS.push({ id: FILES[id] + '_trial', legend: 'Trial', house: 'Trial', age: 4, flag: 'ahom', face: 'unit:swordsman', chapters: [{ id, title: id, place: '', year: '' }] });
    window.robot = await import(`/tools/tests/${FILES[id]}_${id}_play.mjs`); window.men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
    app.difficulty = level; app.play = id; app.told.add(id); document.getElementById('btn-start').click();
  }, [id, process.env.LEVEL || 'standard']);
  await p.waitForFunction(() => app.game && app.game.mission && !app.paused); await p.waitForTimeout(1500);
  for (const t of at) {
    const said = await p.evaluate(({ id, mode, t, look, zoom }) => {
      const g = app.game, out = []; let n = 0;
      while (g.time < t && !g.over) { g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') out.push(Math.round(g.time) + ' ' + e.text); if (g.time < t - 1.5) g.events.length = 0; if (++n % 45 === 0 && mode !== 'none') robot.PLAY[id](g, mode, men(g, 0)); }
      const P = g.ents.find((e) => !e.dead && e.owner === 0 && e.def.hero && e.crown) || g.ents.find((e) => !e.dead && e.owner === 0 && e.def.hero); if (look) app.renderer.centerOn(look[0] + 29, look[1] + 29); else if (P) app.renderer.centerOn(P.x, P.y);
      if (zoom) app.renderer.zoomTo = Math.max(zoom, app.renderer.zoomMin()); if (g.over) out.push('OVER ' + g.over + ' ' + (g.task.end || '')); return out;
    }, { id, mode, t: +t, look: process.env.LOOK ? process.env.LOOK.split(',').map(Number) : null, zoom: +(process.env.ZOOM || 0) });
    await p.waitForTimeout(2200); await p.screenshot({ path: path.join(process.env.SHOTS || '.', `${id}_${key}_${t}.png`) });
    if (said.length) console.log(said.join('\n'));
  }
  console.log(errors ? 'page errors: ' + errors : 'no page errors'); await b.close(); process.exitCode = errors ? 1 : 0;
})();
