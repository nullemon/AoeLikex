// SHOTS=<folder> PORT=8123 node tools/tests/rudrama_mouse.cjs <chapter>: a newcomer's first minute with the real mouse at 1920 by 1080: he clicks the leading figure, sends her somewhere with the
// right button, drags a frame round the soldiers nearby and sends them too. Says for each whether the click chose what he clicked and whether the order was taken, and takes a picture.
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const id = process.argv[2], b = await chromium.launch(); let errors = 0;
  const c = await b.newContext({ viewport: { width: 1920, height: 1080 } }), p = await c.newPage(); p.setDefaultTimeout(90000);
  p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 500)); });
  await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=7`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  await p.evaluate(async (id) => { const { summon } = await import('/js/campaigns.js'); await summon(id); app.play = id; document.getElementById('btn-start').click(); }, id);
  await p.waitForFunction(() => app.game && app.game.mission && !app.paused); await p.waitForTimeout(9000); // he reads, the camera comes home from its tour
  const at = (type) => p.evaluate((type) => { const g = app.game, u = g.ents.find((e) => e.owner === 0 && e.kind === 'unit' && !e.dead && e.type === type); if (!u) return null; app.renderer.centerOn(u.x, u.y); return { id: u.id, x: u.x, y: u.y }; }, type);
  const pos = (x, y) => p.evaluate(([x, y]) => { const r = app.renderer, [sx, sy] = r.project(x, y); return [sx, sy]; }, [x, y]);
  const chosen = () => p.evaluate(() => [...app.input.view.selected].map((i) => app.game.byId.get(i)).filter(Boolean).map((e) => e.type));
  for (const type of process.argv.slice(3)) {
    const u = await at(type); if (!u) { console.log(type, 'is not on the field'); continue; } await p.waitForTimeout(600);
    const [sx, sy] = await pos(u.x, u.y); await p.mouse.click(sx, sy - 14); await p.waitForTimeout(400); const sel = await chosen();
    await p.mouse.click(sx + 260, sy + 120, { button: 'right' }); await p.waitForTimeout(1500);
    const went = await p.evaluate((i) => { const e = app.game.byId.get(i); return e.order ? e.order.t : e.path ? 'path' : 'nothing'; }, u.id);
    console.log(type, 'clicked: chosen', JSON.stringify(sel), '| right click:', went);
    await p.mouse.move(sx - 330, sy - 230); await p.mouse.down(); await p.mouse.move(sx + 330, sy + 230, { steps: 12 }); await p.mouse.up(); await p.waitForTimeout(400);
    const many = await chosen(); console.log(type, 'frame: chosen', many.length, [...new Set(many)].join(' '));
    await p.screenshot({ path: path.join(process.env.SHOTS || '.', `mouse_${id}_${type}.png`) }); await p.keyboard.press('Escape');
  }
  console.log(errors ? 'page errors: ' + errors : 'no page errors'); await b.close();
})();
