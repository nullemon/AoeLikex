// A newcomer at the mouse: the eyes read the page, the hands are only mouse clicks and drags (no practice player). Server on port 8132. SHOTS=<folder> node tools/tests/yashodharman_mouse.cjs <risthal|sondani> <naive|care>
const { chromium } = require('playwright'), path = require('path');
const SHOTS = process.env.SHOTS || '.';
(async () => {
  const [id, plan] = process.argv.slice(2), b = await chromium.launch(), c = await b.newContext({ viewport: { width: 1920, height: 1080 } }), p = await c.newPage(); let errors = 0; p.setDefaultTimeout(90000);
  p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 400)); });
  await p.goto('http://localhost:8132/?seed=7'); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  await p.evaluate(async (id) => { const { summon } = await import('/js/campaigns.js'); await summon(id); window.file = await import('/js/missions/yashodharman.js'); app.play = id; document.getElementById('btn-start').click(); }, id);
  await p.waitForFunction(() => app.game && app.game.mission && !app.paused); await p.waitForTimeout(1000);
  const shot = async (name) => { await p.screenshot({ path: path.join(SHOTS, `mouse_${id}_${plan}_${name}.png`) }); };
  const see = (fn, arg) => p.evaluate(fn, arg);
  const miniXY = (x, y) => see(([x, y]) => { const R = app.renderer, [kx, ky] = R.miniScale(), r = R.mini.getBoundingClientRect(); return [r.left + (x - y) * kx + R.mw / 2, r.top + (x + y - R.N) * ky + R.mh / 2]; }, [x, y]);
  const look = async (x, y) => { const [mx, my] = await miniXY(x, y); await p.mouse.click(mx, my); await p.waitForTimeout(150); };
  const onScreen = (x, y) => see(([x, y]) => { const [sx, sy] = app.renderer.project(x, y), r = app.renderer.canvas ? app.renderer.canvas.getBoundingClientRect() : { left: 0, top: 0 }; return [sx + r.left, sy + r.top]; }, [x, y]);
  const send = async (x, y) => { const [sx, sy] = await onScreen(x, y); if (sx > 280 && sx < 1880 && sy > 120 && sy < 880) await p.mouse.click(sx, sy, { button: 'right' }); else { const [mx, my] = await miniXY(x, y); await p.mouse.click(mx, my, { button: 'right' }); } await p.waitForTimeout(120); };
  const sendAt = async (u) => { await look(u.x, u.y); const [sx, sy] = await onScreen(u.x, u.y); await p.mouse.click(sx, sy - 8, { button: 'right' }); await p.waitForTimeout(120); };
  const none = async () => { await p.mouse.click(1500, 880 - 40 + 0, { button: 'left' }).catch(() => {}); };
  const army = async () => { await p.click('#btn-army'); await p.waitForTimeout(120); };
  const type = async (t) => { for (let n = 0; n < 3; n++) { try { if (await p.$(`.cmd.folk[data-arg="${t}"]`)) { await p.click(`.cmd.folk[data-arg="${t}"]`, { timeout: 1500 }); return true; } await army(); if (!(await p.$(`[data-act="only"][data-arg="${t}"]`))) return false; await p.click(`[data-act="only"][data-arg="${t}"]`, { timeout: 1500 }); await p.waitForTimeout(120); return true; } catch (e) { await p.waitForTimeout(200); } } return false; };
  const state = () => see(() => { const g = app.game, T = g.task, far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), U = g.ents.filter((e) => e.kind === 'unit' && !e.dead), me = U.filter((u) => u.owner === 0 && !u.fled), foe = U.filter((u) => u.owner === 1 && !u.fled), slim = (u) => ({ x: u.x, y: u.y, t: u.type, id: u.id, troop: u.troop, keeper: u.keeper, rear: u.rear, col: u.col, home: u.home, owner: u.owner });
    return { time: g.time, over: g.over, end: T.end, T: JSON.parse(JSON.stringify(T)), me: me.map(slim), foe: foe.map(slim), el: U.filter((u) => u.type === 'hunaelephant').map(slim), tasks: [...document.querySelectorAll('#tasks li, .task, .tasks div')].map((e) => e.textContent).slice(0, 8), sel: (app.view.selected || app.view.sel || []).length ?? 0, F: Object.fromEntries(Object.entries(file).filter(([k, v]) => v && typeof v === 'object' && ('x' in v || Array.isArray(v)))) }; });
  const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), nearest = (l, q) => l.slice().sort((a, b) => far(a, q) - far(b, q))[0], mid = (l) => ({ x: l.reduce((s, u) => s + u.x, 0) / l.length, y: l.reduce((s, u) => s + u.y, 0) / l.length });
  const log = (s, ...a) => console.log(Math.round(s.time) + 's', ...a);
  let s = await state(); await shot('start'); log(s, 'tasks', s.tasks, 'selected', s.sel); let step = 0, lastShot = 0;
  const plans = {
    async risthal_naive() { // everybody straight at the elephants, as somebody would who has not read the hint
      if (step === 0 && s.time > 8) { await army(); const E = s.el[0]; await send(E.x, E.y); step = 1; }
      else if (step === 1 && s.time > 40) { await army(); const E = nearest(s.el.filter((e) => e.owner === 1), mid(s.me)); if (E) await sendAt(E); }
    },
    async risthal_care() {
      const F = s.F, G = nearest(F.GROVES, F.ROAD[Math.min(4, s.T.cols[s.T.cols[0].on && s.el.some((e) => e.owner === 1 && e.col === 0) ? 0 : 1].leg)]), riders = s.foe.filter((u) => u.troop !== undefined), rnear = riders.filter((u) => far(u, G) < 40), theirs = s.el.filter((e) => e.owner === 1), led = s.el.filter((e) => e.owner === 0 && !e.home), body = s.me.filter((u) => u.t !== 'prakashadharma');
      if (s.T.tor === 'charge') { if (step !== 9) { step = 9; await army(); await send(F.CANE.x, F.CANE.y); await look(F.CANE.x, F.CANE.y); } else { const f = nearest(s.foe, F.CANE); if (f && far(f, F.CANE) < 14) { for (const t of ['spearman', 'swordsman', 'horseman', 'archer']) if (await type(t)) await send(f.x, f.y); } } return; }
      if (rnear.length > 3) { // wait among the trees; the horsemen show themselves once
        if (mid(body) && far(mid(body), G) > 7) { await army(); await send(G.x, G.y); await look(G.x, G.y); step = 2; }
        else if (step === 2 && s.T.r.every((S) => S.s !== 'chase')) { const r = nearest(rnear, G); const bait = s.me.some((u) => u.t === 'horseman') ? 'horseman' : 'swordsman'; if (await type(bait)) { await send(G.x + (r.x - G.x) * 0.6, G.y + (r.y - G.y) * 0.6); step = 3; } }
        else if (step === 3 && s.T.r.some((S) => S.s === 'chase')) { await army(); await send(G.x, G.y); step = 2; }
        return;
      }
      // the riders are gone: foot and horse to the guards and the elephants, archers stay
      const E = theirs.length ? nearest(theirs, mid(body)) : null;
      if (E && far(E, G) < 45) { const k = s.foe.filter((u) => far(u, E) < 7 && u.t !== 'hunaelephant'), to = k.length ? nearest(k, mid(body)) : E; for (const t of ['spearman', 'horseman', ...(led.length ? [] : ['swordsman'])]) if (await type(t)) { if (k.length) await sendAt(to); else await send(E.x + 0.5, E.y + 0.5); } step = 5; }
      else if (led.length && step !== 6) { step = 6; }
    },
    async sondani_care() {
      const F = s.F;
      if (step === 0 && s.time > 12) { // the swordsmen stand on the right: they go and guard the villages; the spearmen of the right go to the left
        if (await type('swordsman')) await send(F.VILLAGES.x + 1, F.VILLAGES.y - 1); step = 1; }
      else if (step === 1) { // drag a box round the spearmen who stand on the right, and send them to the left
        await look(F.RIGHT.x, F.RIGHT.y); const [sx, sy] = await onScreen(F.RIGHT.x - 2, F.RIGHT.y - 2); await p.mouse.move(sx - 170, sy - 110); await p.mouse.down(); await p.mouse.move(sx, sy, { steps: 6 }); await p.mouse.move(sx + 170, sy + 110, { steps: 6 }); await p.mouse.up(); await p.waitForTimeout(200); await shot('drag'); await send(F.LEFT.x, F.LEFT.y); step = 2; }
      else if (step >= 2 && !s.T.a[1].moved && s.time - (this.left || 0) > 25) { this.left = s.time; if (await type('spearman')) await send(F.LEFT.x, F.LEFT.y); console.log('spearmen to the left at', Math.round(s.time)); }
      else if (step >= 2 && s.T.a[1].moved && s.time > 120 && !s.T.go && s.T.watch < 8 && s.time - (this.sent || 0) > 40 && s.me.some((u) => u.t === 'archer')) { this.sent = s.time; if (await type('archer')) await send(F.VILLAGES.x - 1, F.VILLAGES.y + 1); console.log('archers to the villages at', Math.round(s.time)); }
      else if (step >= 2 && !s.T.go) { const w = s.foe.filter((u) => far(u, F.CAMP) > 24 && far(u, F.VILLAGES) > 16); if (w.length && step === 2) { const f = nearest(w, F.CENTRE); for (const t of ['horseman', 'spearman']) if (await type(t)) await send(f.x, f.y); step = 3; } else if (!w.length && step === 3) { if (await type('spearman')) await send(F.LEFT.x, F.LEFT.y); if (await type('horseman')) await send(F.KING.x + 5, F.KING.y); step = 2; } }
      else if (s.T.go && step !== 8) { step = 8; for (const t of ['spearman', 'horseman', 'archer']) if (await type(t)) await send(F.CAMP.x - 3, F.CAMP.y); await look(F.CAMP.x - 6, F.CAMP.y); }
      else if (s.T.go && s.time % 20 < 4) { const f = nearest(s.foe, mid(s.me.filter((u) => u.t === 'spearman').concat(s.me.slice(0, 1)))); if (f) for (const t of ['spearman', 'horseman', 'archer']) if (await type(t)) await send(f.x, f.y); }
    },
  };
  const t0 = Date.now();
  while (!s.over && Date.now() - t0 < 24 * 60000) {
    await plans[`${id}_${plan}`](); await p.waitForTimeout(3500); s = await state();
    if (s.time - lastShot > 45) { lastShot = s.time; await shot(String(Math.round(s.time)).padStart(3, '0')); log(s, 'step', step, 'men', s.me.length, 'foes', s.foe.length, 'home', s.T.home, 'tasks', JSON.stringify(s.tasks).slice(0, 300)); }
  }
  await p.waitForTimeout(2500); await shot('end'); log(s, 'OVER', s.over, s.end, 'men', s.me.length); console.log(errors ? 'page errors ' + errors : 'no page errors'); await b.close();
})();
