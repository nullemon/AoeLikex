// SHOTS=<folder> PORT=8123 LOOK=x,y node tools/tests/shivaji_screens.cjs <chapter> <w|f|l> <mode> <second ...>: plays a chapter with a practice player and takes a picture at each of these seconds.
const { chromium } = require('playwright'), path = require('path'), SIZES = { w: [1440, 810], f: [1920, 1080], l: [844, 390, 1], p: [390, 844, 1] };
(async () => {
  const [id, key, mode, ...at] = process.argv.slice(2), [width, height, touch] = SIZES[key], b = await chromium.launch(); let errors = 0;
  const c = await b.newContext({ viewport: { width, height }, hasTouch: !!touch, isMobile: !!touch, deviceScaleFactor: touch ? 2 : 1 }), p = await c.newPage(); p.setDefaultTimeout(90000);
  p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 600)); }); p.on('response', (r) => { if (r.status() >= 400) console.log('MISSING', r.url()); });
  await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=7&shivaji`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  await p.evaluate(async (id) => { const { summon, CAMPAIGNS, find } = await import('/js/campaigns.js'); if (!find(id)) { const C = CAMPAIGNS.find((c) => c.id === 'shivaji'); if (C) C.chapters.push({ id, title: id, place: '', year: '' }); else CAMPAIGNS.push({ id: 'shivaji', legend: 'Shivaji', house: 'Maratha', age: 4, flag: 'maratha', face: 'unit:swordsman', chapters: [{ id, title: id, place: 'Maharashtra', year: '' }] }); } await summon(id); /* a chapter that is not in the menu yet */ window.robot = (await import('/tools/tests/shivaji_play.mjs')); app.play = id; app.told.add(id); document.getElementById('btn-start').click(); }, id);
  await p.waitForFunction(() => app.game && app.game.mission && !app.paused); await p.waitForTimeout(1500);
  for (const t of at) {
    const said = await p.evaluate(({ id, mode, t, look }) => {
      const g = app.game, out = []; let n = 0;
      while (g.time < t && !g.over) { g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') out.push(Math.round(g.time) + ' ' + e.text); if (g.time < t - 1.5) g.events.length = 0; if (++n % 45 === 0) robot.PLAY[id](g, mode, robot.men(g, 0)); }
      const P = (look === null && g.ents.find((e) => e.type === "supplycart" && !e.dead && id === "gogunda" && g.visibleAt(e.x, e.y))) || g.ents.find((e) => e.umbrella && !e.dead) || g.ents.find((e) => !e.dead && e.id === g.task.litters?.[g.task.king]) || g.ents.find((e) => !e.dead && ["shivaji", "shivajirides", "bajiprabhu", "firangoji"].includes(e.type)); if (look) app.renderer.centerOn(look[0] + app.game.map.off, look[1] + app.game.map.off); else if (P) app.renderer.centerOn(P.x, P.y); return out;
    }, { id, mode, t: +t, look: process.env.LOOK ? process.env.LOOK.split(',').map(Number) : null });
    await p.waitForTimeout(1800); await p.screenshot({ path: path.join(process.env.SHOTS || '.', `shivaji_${id}_${key}_${t}.png`) });
    if (said.length) console.log(said.join('\n'));
  }
  console.log(errors ? 'page errors: ' + errors : 'no page errors'); await b.close(); process.exitCode = errors ? 1 : 0;
})();
