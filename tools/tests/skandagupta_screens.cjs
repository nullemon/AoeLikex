// SHOTS=<folder> PORT=8131 LOOK=<name|hero> ZOOM=<number> node tools/tests/skandagupta_screens.cjs <chapter> <mode> <second ...>: plays a chapter of Samrat Skandagupta with its practice player
// at 1920 by 1080 and takes a picture at each of these seconds. LOOK: cart (a cart on the road), foe (the first enemy), or a place the mission exports (CAMP, PICKET, FORT, YARD ...), or FIRES.2, VILLAGES.1; without it the hero is in the middle.
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const [id, mode, ...at] = process.argv.slice(2), b = await chromium.launch(); let errors = 0;
  const c = await b.newContext({ viewport: { width: 1920, height: 1080 } }), p = await c.newPage(); p.setDefaultTimeout(90000);
  p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 600)); }); p.on('response', (r) => { if (r.status() >= 400) console.log('MISSING', r.url()); });
  await p.goto(`http://localhost:${process.env.PORT || 8131}/?seed=7`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  await p.evaluate(async (id) => { const { summon } = await import('/js/campaigns.js'); await summon(id); window.robot = (await import('/tools/tests/skandagupta_play.mjs')); window.places = await import('/js/missions/skandagupta.js'); app.play = id; document.getElementById('btn-start').click(); }, id);
  await p.waitForFunction(() => app.game && app.game.mission && !app.paused); await p.waitForTimeout(1500);
  for (const t of at) {
    const said = await p.evaluate(({ id, mode, t, look, zoom }) => {
      const g = app.game, out = []; let n = 0;
      while (g.time < t && !g.over) { g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') out.push(Math.round(g.time) + ' ' + e.text); if (g.time < t - 1.5 && !g.over) g.events.length = 0; if (++n % 45 === 0) robot.PLAY[id](g, mode, g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 0)); }
      if (g.over) g.over = null; // the game's own loop finds the end once more, and shows it
      const P = g.ents.find((e) => e.owner === 0 && e.def.hero && !e.dead); let q = P; if (look === 'cart') q = g.ents.find((e) => e.type === 'supplycart' && !e.dead && !e.parked) || P; else if (look === 'foe') q = g.ents.find((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.fled) || P; else if (look) { const [name, k] = look.split('.'); q = k === undefined ? places[name] : places[name][+k].at || places[name][+k]; }
      if (zoom) app.renderer.cam.zoom = zoom; if (q) app.renderer.centerOn(q.x, q.y); return out;
    }, { id, mode, t: +t, look: process.env.LOOK || '', zoom: +process.env.ZOOM || 0 });
    await p.waitForTimeout(process.env.WAIT ? +process.env.WAIT : 1800); await p.screenshot({ path: path.join(process.env.SHOTS || '.', `skandagupta_${id}_${mode}_${t}${process.env.LOOK ? '_' + process.env.LOOK : ''}.png`) });
    if (said.length) console.log(said.join('\n'));
  }
  console.log(errors ? 'page errors: ' + errors : 'no page errors'); await b.close(); process.exitCode = errors ? 1 : 0;
})();
