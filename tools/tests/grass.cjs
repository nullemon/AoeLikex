// SHOTS=<folder> [WIDE=1366] [RICH=1: as on a quick computer, 0.4: as on a slow one] [ZOOM=1] [PEACE=1: no enemies among them] node tools/tests/grass.cjs <battle | single:<land>> [port]: the tall grass in the real page: the whole land, a dense stand at rest, forty men and horses going through it, and what they leave behind.
const { chromium } = require('playwright'), [id, port = 8123] = process.argv.slice(2), S = process.env.SHOTS || '.', W = +(process.env.WIDE || 1920), H = Math.round(W * 9 / 16);
(async () => {
  const b = await chromium.launch({ args: ['--mute-audio'] }), p = await b.newPage({ viewport: { width: W, height: H } }), own = id.startsWith('single:'), land = own ? id.slice(7) : null; p.on('pageerror', (e) => console.log('ERR', e.stack.slice(0, 400)));
  await p.goto(`http://localhost:${port}/?plain&all&seed=1${own ? '&land=' + land : ''}`); await p.waitForFunction(() => window.app && app.sprites && !document.getElementById('btn-start').disabled, {}, { timeout: 280000, polling: 500 });
  await p.evaluate((id) => { app.play = id; if (id) app.told.add(id); app.difficulty = 'standard'; document.getElementById('btn-start').click(); }, own ? null : id);
  await p.waitForFunction(() => app.game && !app.hold && app.renderer.tall && app.renderer.tall.ready && app.renderer.tall.G, {}, { timeout: 280000, polling: 500 }); await p.waitForTimeout(3000);
  if (process.env.RICH) await p.evaluate((v) => Object.defineProperty(app.renderer.tall, 'rich', { get: () => v, set() {} }), +process.env.RICH);
  const f = async (name) => { const file = `${S}/${id.replace(':', '_')}_${W}_${name}.png`; await p.screenshot({ path: file }); };
  const at = await p.evaluate(() => { // the thickest stand with room for a way through it, away from the edge
    const g = app.game, G = app.renderer.tall.G, N = g.map.size, sum = new Float32Array(N * N); for (let c = 0; c < G.n; c++) sum[Math.floor(G.y[c]) * N + Math.floor(G.x[c])]++;
    let best = null; for (let j = 14; j < N - 14; j += 2) for (let i = 14; i < N - 14; i += 2) { let s = 0; for (let b = -5; b <= 5; b++) for (let a = -5; a <= 5; a++) s += sum[(j + b) * N + i + a] * (g.passable && !g.passable(i + a, j + b) ? 0 : 1); if (!best || s > best.s) best = { s, x: i, y: j }; }
    const P = g.players[0]; P.explored.fill(1); window.eye = () => { P.visible.fill(1); }; const was = g.updateFog.bind(g); g.updateFog = () => { was(); eye(); }; g.updateFog(); return { ...best, n: G.n };
  }); console.log(id, W, 'clumps', at.n, 'thickest', at.x, at.y, at.s);
  await p.evaluate(() => { app.renderer.cam.zoom = 0.4; const N = app.game.map.size; app.renderer.centerOn(N / 2, N / 2); }); await p.waitForTimeout(1500); await f('0land');
  await p.evaluate((q) => { app.renderer.cam.zoom = q.zoom; app.renderer.centerOn(q.x, q.y); }, { ...at, zoom: +(process.env.ZOOM || 1) }); await p.waitForTimeout(1500); await f('1calm');
  await p.evaluate((q) => { const g = app.game, us = []; for (let n = 0; n < 40; n++) { const u = g.addUnit(n % 4 === 3 ? 'horseman' : 'spearman', q.peace ? 0 : n % 5 === 0 ? 1 : 0, q.x - 8 + (n % 8) * 0.8, q.y - 3 + Math.floor(n / 8) * 0.9); if (u) { u.stance = 'none'; us.push(u); } } window.us = us; for (const o of [0, 1]) g.cmdMove(us.filter((u) => u.owner === o), q.x + 9, q.y + (o ? 3 : 0)); }, { ...at, peace: !!process.env.PEACE });
  await p.waitForTimeout(4500); await f('2through'); await p.waitForTimeout(9000); await p.evaluate(() => { for (const u of us) u.hp = Math.max(u.hp, 1); }); await f('3after'); await b.close();
})().catch((e) => { console.log('FAILED', id, e.message.slice(0, 500)); process.exit(1); });
