// node bigpic.cjs <address> <battle> <out> [whole|play|perf] : pictures and measures
const { chromium } = require('playwright'), fs = require('fs');
(async () => {
  const [at, id, out, mode = 'play'] = process.argv.slice(2), whole = mode === 'whole';
  const b = await chromium.launch({ args: ['--enable-precise-memory-info', '--js-flags=--expose-gc'] }), p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.setDefaultTimeout(400000);
  p.on('pageerror', (e) => console.log('ERR', e.stack.slice(0, 600)));
  await p.addInitScript(() => { try { localStorage.setItem('aoi-muted', '1'); } catch (e) {} });
  await p.goto(at + '/?seed=7'); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  const t = await p.evaluate(async (id) => { app.play = id; app.told.add(id); await app.sprites.muster(); const C = await import(performance.getEntriesByType('resource').map((r) => r.name).find((n) => /\/js\/campaigns\.js/.test(n))); await C.summon(id); app.autosave = () => {}; const t = performance.now(); app.start(null); return performance.now() - t; }, id);
  await p.waitForFunction(() => app.game && !app.hold); await p.waitForTimeout(3000);
  if (mode === 'play') { await p.waitForTimeout(9000); await p.screenshot({ path: out }); }
  if (whole) {
    const info = await p.evaluate(async () => { const g = app.game, R = app.renderer, m = g.map; g.revealAll(); g.players[0].visible.fill(1); g.updateFog = () => { g.fogVersion = (g.fogVersion || 0) + 1; }; app.weather.forced = [0.1, 0.1, 0, 0]; document.querySelectorAll('.toast').forEach((e) => e.remove()); app.paused = true; app.frame = () => {}; window.requestAnimationFrame = () => 0;
      const z = 1900 / (2 * m.W * 32), W = Math.round(2 * m.W * 32 * z), H = Math.round(2 * m.H * 16 * z); return { W, H, z, N: m.size, off: m.off }; });
    await p.setViewportSize({ width: info.W, height: info.H + 1 }); await p.addStyleTag({ content: '#hud,.toast,#toasts{display:none!important}' });
    const n = await p.evaluate(async ({ z }) => { const R = app.renderer, g = app.game; R.zoomMin = () => z; R.padTop = R.padBottom = 0; R.resize(); R.padTop = R.padBottom = 0; R.cam.zoom = z; R.zoomTo = null; R.cam.x = 0; R.cam.y = g.map.size * 16; const t = performance.now(); for (let k = 0; k < 60; k++) { R.draw(g, app.view, 1, 0.05); await new Promise((r) => setTimeout(r, 60)); } R.updateFog(g); R.draw(g, app.view, 1, 0.05); return performance.now() - t; }, info);
    await p.screenshot({ path: out, type: 'png' }); fs.writeFileSync(out + '.json', JSON.stringify(info)); console.log('whole', id, JSON.stringify(info), Math.round(n));
  }
  if (mode === 'perf') {
    const r = await p.evaluate(async () => { const g = app.game, R = app.renderer, o = {}; app.paused = true; const real = app.frame.bind(app); app.frame = () => {}; await new Promise((r) => setTimeout(r, 300)); window.requestAnimationFrame = () => 0;
      const med = (a) => { a.sort((x, y) => x - y); return [a[a.length >> 1], a[Math.floor(a.length * 0.95)], a[a.length - 1]].map((v) => +v.toFixed(1)).join('/'); }, run = (n, f) => { const a = []; for (let k = 0; k < n; k++) { const t = performance.now(); f(k); a.push(performance.now() - t); } return med(a); };
      for (let k = 0; k < 90; k++) R.draw(g, app.view, 1, 0.016);
      o.draw_home = run(40, () => R.draw(g, app.view, 1, 0.016)); o.tick = run(90, () => { g.tick(1 / 30); g.events.length = 0; });
      R.cam.zoom = R.zoomMin(); o.zmin = +R.cam.zoom.toFixed(2); for (let k = 0; k < 40; k++) R.draw(g, app.view, 1, 0.016); o.draw_out = run(40, () => R.draw(g, app.view, 1, 0.016)); o.scroll = run(40, (k) => { R.cam.x += 12; R.draw(g, app.view, 1, 0.016); });
      const m = g.map, u = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0)[0], pts = []; for (let k = 0; k < m.size ** 2; k += 977) if (m.passable(k % m.size, Math.floor(k / m.size))) pts.push([k % m.size + 0.5, Math.floor(k / m.size) + 0.5]); let n = 0; const ways = pts.slice(0, 30); if (u) { o.path = run(ways.length, () => { const [x, y] = ways[n++]; m.trails = []; m.findPath(u.x, u.y, { x, y }, 0); }); }
      o.fogdata = run(8, () => { g.updateFog(); R.updateFog(g); }); o.mini = run(8, () => R.drawMinimap(g, app.view)); o.pieces = R.chunks.size + '+' + R.lows.size; o.ents = g.ents.length; if (window.gc) gc(); o.heap = Math.round(performance.memory.usedJSHeapSize / 1e6); return o; });
    console.log(id, 'start', Math.round(t), 'ms', JSON.stringify(r));
  }
  await b.close();
})().catch((e) => { console.log('FAIL', e.message.slice(0, 500)); process.exit(1); });
