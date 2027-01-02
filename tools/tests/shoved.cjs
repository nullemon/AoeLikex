// node tools/tests/shoved.cjs: a stone thrower that stands and is pushed aside by another rolls, and does not slide. Needs Playwright and the server on port 8123 (URL=... for another).
// Measured in the running game: of the way that standing machines are pushed forwards or back, how much their wheels turn with it. Before 2 January 2027: nothing of it.
const { chromium } = require('playwright'); (async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1280, height: 800 } }); let errors = 0; p.setDefaultTimeout(110000); p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 400)); });
  await p.goto((process.env.URL || 'http://localhost:8123/') + '?seed=7'); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  await p.evaluate(() => document.getElementById('btn-start').click()); await p.waitForFunction(() => app.game && !app.hold, {}, { timeout: 110000 });
  const r = await p.evaluate(async () => {
    const g = app.game, R = app.renderer, S = app.sprites, h = g.ents.find((e) => e.type === 'town' && e.owner === 0); app.frame = () => {}; app.ai = null; g.revealAll();
    let at = null; for (let k = 8; k < 60 && !at; k++) for (let a = 0; a < 16 && !at; a++) { const x = Math.round(h.x + Math.cos(a) * k), y = Math.round(h.y + Math.sin(a) * k); if (g.map.inside(x - 8, y - 8) && g.map.inside(x + 8, y + 8) && g.map.areaFree(x - 7, y - 7, 14)) at = [x, y]; }
    const stand = [-1, 0, 1].map((k) => g.addUnit('thrower', 0, at[0] + k * 2.1, at[1])), goes = [0, 1].map((k) => g.addUnit('thrower', 0, at[0] - 5.5, at[1] + (k ? -1.1 : 1.1))); stand.forEach((u) => { u.dir = 0; });
    R.centerOn(at[0], at[1]); for (let n = 0; n < 60 && !S.there('stonethrower'); n++) { R.draw(g, app.view, 1, 1 / 30); await new Promise((ok) => setTimeout(ok, 100)); } for (const u of goes) g.cmdMove([u], at[0] + 6, u.y, false);
    let way = 0, turn = 0, all = 0; const m = S.man.units.stonethrower, was = new Map();
    for (let n = 0; n < 420; n++) {
      g.tick(1 / 30); g.events.length = 0; R.draw(g, app.view, 1, 1 / 30);
      for (const u of stand) { const s = S.steps.get(u), q = was.get(u); if (q && s && u.anim === 'idle' && !u.order) { const a = u.dir * Math.PI / 4, on = Math.cos(a) * (u.x - u.px) + Math.sin(a) * (u.y - u.py); let t = s.at - q; t -= Math.round(t); way += Math.abs(on); all += Math.hypot(u.x - u.px, u.y - u.py); turn += Math.abs(t) * m.anims.march[1] / m.pace.march; } if (s) was.set(u, s.at); }
    }
    return { great: stand[0].def.great, way, all, turn };
  });
  console.log(`pushed ${r.all.toFixed(2)} tiles in all, ${r.way.toFixed(2)} of it along the wheels; the wheels turned for ${r.turn.toFixed(2)}`); const ok = !errors && r.great && r.way > 0.2 && Math.abs(r.turn - r.way) < r.way * 0.25 + 0.05; console.log(ok ? 'all well' : 'FAULT'); await b.close(); process.exit(ok ? 0 : 1);
})();
