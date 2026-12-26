// A driver that plays by mouse. const D = await require('./marthanda_lib.cjs')(name)
const { chromium } = require('playwright');
module.exports = async (name) => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 1920, height: 1080 } }), p = await c.newPage(); p.setDefaultTimeout(90000);
  const D = { p, b, errors: 0, n: 0 };
  p.on('pageerror', (e) => { D.errors++; console.log('ERR', e.stack.slice(0, 500)); }); p.on('response', (r) => { if (r.status() >= 400) console.log('MISSING', r.url()); });
  D.shot = async (tag) => { const at = process.env.SHOTS || require("os").tmpdir() + "/hand"; require("fs").mkdirSync(at, { recursive: true }); const f = `${at}/${name}_${String(D.n++).padStart(2, '0')}_${tag}.png`; await p.screenshot({ path: f }); const t = await p.evaluate(() => window.app && app.game ? Math.round(app.game.time) : -1); console.log('SHOT', f, 't=' + t); };
  D.at = (x, y) => p.evaluate(([x, y]) => { const q = app.renderer.project(x, y); return Array.isArray(q) ? q : [q.x, q.y]; }, [x, y]);
  D.drag = async (x0, y0, x1, y1) => { await p.mouse.move(x0, y0); await p.mouse.down(); await p.mouse.move((x0 + x1) / 2, (y0 + y1) / 2, { steps: 4 }); await p.mouse.move(x1, y1, { steps: 4 }); await p.mouse.up(); };
  D.right = (x, y) => p.mouse.click(x, y, { button: 'right' });
  D.left = (x, y) => p.mouse.click(x, y);
  D.wait = (ms) => p.waitForTimeout(ms);
  D.skip = async (sec) => { const out = await p.evaluate((sec) => { const g = app.game, out = [], end = g.time + sec; while (g.time < end && !g.over) { g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') out.push(Math.round(g.time) + ' ' + e.text); g.events = g.events.filter((e) => g.time > end - 1); } return out; }, sec); if (out.length) console.log(out.join('\n')); };
  D.panel = () => p.evaluate(() => { const g = app.game; return { time: Math.round(g.time), over: g.over, end: g.task && g.task.end, tasks: g.mission.tasks(g).map((t) => typeof t === 'string' ? t : t.text), acts: g.mission.acts ? g.mission.acts(g) : [] }; });
  D.buttons = () => p.evaluate(() => [...document.querySelectorAll('button')].filter((e) => e.offsetParent).map((e) => `#${e.id} .${e.className} [${[...e.attributes].filter((a) => a.name.startsWith('data-')).map((a) => a.name + '=' + a.value)}] ${e.textContent.trim().slice(0, 50)}`).filter((s) => !s.includes('data-legend') && !s.includes('data-colour') && !s.includes('data-size')).join('\n'));
  await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=${process.env.SEED || 7}`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled); await p.waitForTimeout(800);
  return D;
};
// more helpers, added to every driver
const more = (D) => { const p = D.p;
  D.mini = async (x, y) => p.evaluate(([x, y]) => { const m = app.renderer.mini, r = m.getBoundingClientRect(); let best = null, bd = 1e9; for (let a = 2; a < r.width; a += 3) for (let b = 2; b < r.height; b += 3) { const [wx, wy] = app.renderer.miniPick(a, b), d = Math.hypot(wx - x, wy - y); if (d < bd) { bd = d; best = [r.left + a, r.top + b]; } } return best; }, [x, y]);
  D.go = async (x, y) => { const q = await D.mini(x + 29, y + 29); await p.mouse.click(q[0], q[1]); await p.mouse.move(960, 500); await D.wait(350); }; // look there by a click on the small map (place of the 72-tile square)
  D.T = async (x, y) => D.at(x + 29, y + 29); // screen place of a tile of the square
  D.box = async (x0, y0, x1, y1) => { const a = await D.T(x0, y0), b = await D.T(x1, y1); const xs = [a[0], b[0]], ys = [a[1], b[1]]; await D.drag(Math.max(20, Math.min(...xs) - 30), Math.max(60, Math.min(...ys) - 50), Math.min(1900, Math.max(...xs) + 30), Math.min(900, Math.max(...ys) + 30)); await p.mouse.move(960, 500); };
  D.send = async (x, y) => { const a = await D.T(x, y); if (a[0] < 10 || a[0] > 1910 || a[1] < 50 || a[1] > 900) { const q = await D.mini(x + 29, y + 29); await p.mouse.click(q[0], q[1], { button: 'right' }); } else await D.right(a[0], a[1]); await p.mouse.move(960, 500); };
  D.sel = () => p.evaluate(() => { const g = app.game, c = {}; for (const id of app.view.selected) { const e = g.byId.get(id); if (e) c[e.type] = (c[e.type] || 0) + 1; } return c; });
  D.enter = async (chapter, level = 'standard') => {
    await p.click('[data-legend=marthanda]'); await D.wait(600); await p.click(`[data-chapter=${chapter}]`); await D.wait(400); await p.click(`[data-diff=${level}]`); await D.wait(300); await D.shot('chosen');
    await p.click('#btn-start'); await D.wait(2500); await D.shot('afterbegin'); console.log(await D.buttons());
  };
};
const make = module.exports; module.exports = async (name, won = []) => { const D = await make(name); more(D); if (won.length) { await D.p.evaluate((won) => localStorage.setItem('age-of-india-campaigns', JSON.stringify({ v: 1, won: Object.fromEntries(won.map((id) => [id, 'standard'])) })), won); await D.p.reload(); await D.p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled); await D.wait(800); } return D; };
const make2 = module.exports; module.exports = async (...a) => { const D = await make2(...a); D.clr = async () => { if (await D.p.evaluate(() => app.view.selected.size > 0)) { await D.p.keyboard.press('Escape'); await D.wait(200); } }; return D; };
