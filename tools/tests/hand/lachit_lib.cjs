// A hand at the mouse: selects with a box or the panel, sends with the right button, looks around. It reads the game only to know where things are on the screen.
const { chromium } = require('playwright'), { execSync } = require('child_process'), O = 29;
exports.open = async (legend, chapter, won = [], level = 'Standard', dir = '.') => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 1920, height: 1080 } }), p = await c.newPage(); p.setDefaultTimeout(60000); let errors = 0;
  p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 500)); }); p.on('response', (r) => { if (r.status() >= 400) console.log('MISSING', r.url()); });
  await p.addInitScript((won) => { if (won.length) localStorage.setItem('age-of-india-campaigns', JSON.stringify({ v: 1, won: Object.fromEntries(won.map((w) => [w, 'standard'])) })); }, won);
  await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=${process.env.SEED || 7}`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled); await p.waitForTimeout(800);
  await p.locator('button.battle', { hasText: legend }).click(); await p.waitForTimeout(700);
  await p.locator('button.battle', { hasText: chapter }).click(); await p.waitForTimeout(700);
  const H = { p, b, FAST: !!process.env.FAST, said: [], seen: 0 };
  H.shot = async (name) => { const f = `${dir}/${name}.png`; await p.screenshot({ path: f }); execSync(`python3 -c "from PIL import Image; Image.open('${f}').convert('RGB').resize((1344,756)).save('${dir}/${name}.jpg',quality=72)"`); execSync(`rm ${f}`); };
  H.begin = async () => { await p.locator('button', { hasText: level }).first().click(); await p.click('#btn-start'); await p.waitForFunction(() => app.game && app.game.mission && !app.paused); await p.evaluate(() => { window.LOG = []; const g = app.game, tick = g.tick.bind(g); g.tick = (dt) => { tick(dt); for (const e of g.events) if (e.type === 'say' && !e._l) { e._l = 1; LOG.push(Math.round(g.time) + ' ' + e.text); } }; }); };
  H.time = () => p.evaluate(() => app.game.time);
  H.wait = async (s) => { if (H.FAST) { await p.evaluate(() => { app.speed = 8; }); await p.waitForTimeout(s * 1000 / 8); await p.evaluate(() => { app.speed = 1; }); } else await p.waitForTimeout(s * 1000); };
  H.ff = async (s) => { await p.evaluate(() => { app.speed = 8; }); await p.waitForTimeout(s * 1000 / 8); await p.evaluate(() => { app.speed = 1; }); }; // a quiet stretch: the game's own clock runs faster
  H.look = async (x, y) => { await p.evaluate(([x, y]) => app.renderer.centerOn(x, y), [x + O, y + O]); await p.waitForTimeout(250); };
  H.at = (x, y) => p.evaluate(([x, y]) => app.renderer.project(x, y), [x + O, y + O]);
  H.q = (fn, arg) => p.evaluate(`(${fn})(${JSON.stringify(arg ?? null)})`);
  H.units = (filter) => p.evaluate(`app.game.ents.filter((e) => e.kind === 'unit' && !e.dead && (${filter})(e)).map((e) => { const [sx, sy] = app.renderer.project(e.x, e.y); return { id: e.id, type: e.type, x: e.x - ${O}, y: e.y - ${O}, sx, sy, up: e.up, pot: e.pot, band: e.band, hero: !!e.def.hero, proj: !!e.def.projectile, owner: e.owner, sel: app.input.view.selected.has(e.id) }; })`);
  H.box = async (filter, pad = 26) => { // drag a box round the men that the filter names (whoever else stands among them comes too, as with a real hand)
    const us = await H.units(filter); if (!us.length) return 0; const vis = us.filter((u) => u.sx > 20 && u.sx < 1900 && u.sy > 60 && u.sy < 900); if (!vis.length) return 0;
    const x0 = Math.max(8, Math.min(...vis.map((u) => u.sx)) - pad), x1 = Math.min(1912, Math.max(...vis.map((u) => u.sx)) + pad), y0 = Math.max(50, Math.min(...vis.map((u) => u.sy)) - pad - 30), y1 = Math.min(905, Math.max(...vis.map((u) => u.sy)) + pad);
    await p.mouse.move(x0, y0); await p.mouse.down(); await p.mouse.move((x0 + x1) / 2, (y0 + y1) / 2, { steps: 4 }); await p.mouse.move(x1, y1, { steps: 4 }); await p.mouse.up(); await p.waitForTimeout(120); return vis.length;
  };
  H.click = async (x, y) => { const [sx, sy] = await H.at(x, y); await p.mouse.click(sx, sy); await p.waitForTimeout(100); };
  H.send = async (x, y) => { const [sx, sy] = await H.at(x, y); if (sx < 5 || sx > 1915 || sy < 45 || sy > 905) { console.log('send off screen', x, y); return false; } await p.mouse.click(sx, sy, { button: 'right' }); await p.waitForTimeout(120); return true; };
  H.mini = async (x, y) => { await H.look(x, y); return H.send(x, y); }; // a look at the place (as a click on the small map gives), then the right button there
  H.panel = async (text) => { let l = p.locator('button.cmd.folk', { hasText: text }).first(); if (!(await l.count())) { await p.keyboard.press('Escape'); await p.waitForTimeout(150); l = p.locator('button.cmd.folk', { hasText: text }).first(); } if (await l.count()) { try { await l.click({ timeout: 4000 }); } catch (e) { return false; } await p.waitForTimeout(120); return true; } return false; };
  H.act = async (label) => { const l = p.locator('button.plain', { hasText: label }).first(); if (await l.count() && await l.isVisible()) { await l.click(); await p.waitForTimeout(150); return true; } return false; };
  H.tasks = () => p.evaluate(() => { const g = app.game; return g.mission.tasks(g).map((t) => typeof t === 'string' ? t : t.text).join(' | '); });
  H.news = async () => { const l = await p.evaluate(() => LOG); const n = l.slice(H.seen); H.seen = l.length; for (const s of n) console.log('   say', s); return n; };
  H.over = () => p.evaluate(() => app.game.over || '');
  H.close = async () => { console.log(errors ? 'page errors: ' + errors : 'no page errors'); await b.close(); };
  return H;
};
