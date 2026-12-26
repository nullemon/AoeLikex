// SHOTS=<folder> PORT=8123 ROBOT=rudrama_play.mjs LEVEL=standard node tools/tests/mouse_play.cjs <chapter> <mode>: a whole battle on the real page at 1920 by 1080, in real time, where every
// order goes through the real mouse. The practice player only says what it wants (who, and where to); this script then does what a newcomer does: it brings the people into view, clicks twice on one of a kind (or drags a frame round
// part of them, or clicks a single figure), scrolls to the place and presses the right button there (for a march that fights on the way: Q, then the left button). So it meets what no robot meets: figures that cannot be chosen, frames that catch the wrong people,
// right clicks that land on a house or an enemy, orders that the page reads differently. It prints what was said, a line every half minute and the end, and takes a picture every minute.
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const [id, mode = 'x'] = process.argv.slice(2), robot = process.env.ROBOT || 'rudrama_play.mjs', b = await chromium.launch(); let errors = 0;
  const c = await b.newContext({ viewport: { width: 1920, height: 1080 } }), p = await c.newPage(); p.setDefaultTimeout(120000);
  p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 500)); });
  await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=${process.env.SEED || 7}`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  await p.evaluate(async ([id, robot, level, speed]) => { const { summon } = await import('/js/campaigns.js'); await summon(id); window.robot = await import('/tools/tests/' + robot); app.play = id; if (level) app.difficulty = level; app.speed = +speed || 1; document.getElementById('btn-start').click(); }, [id, robot, process.env.LEVEL || '', process.env.SPEED || 1]);
  await p.waitForFunction(() => app.game && app.game.mission && !app.paused); await p.waitForTimeout(2500);
  const OK = (x, y) => x > 290 && x < 1880 && y > 70 && y < 900; let orders = 0, missed = 0, hands = 0, trained = 0, next = 30, shot = 60;
  for (;;) {
    const s = await p.evaluate(([id, mode]) => {
      const g = app.game, want = [], work = [], real = g.cmdMove, said = []; for (const e of g.events) if (e.type === 'say') said.push(e.text);
      if (!g.over) { g.cmdMove = (us, x, y, fight) => { const kinds = {}; for (const u of us) (kinds[u.type] ||= []).push(u.id); for (const ids of Object.values(kinds)) want.push({ ids, x, y, fight: !!fight }); }; const realG = g.cmdGather, realT = g.cmdTrain; g.cmdGather = (us, node) => { for (const u of us) work.push({ who: u.id, at: node.id }); }; g.cmdTrain = (b, type) => { work.push({ house: b.id, type }); }; try { window.robot.PLAY[id](g, mode, g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 0)); } finally { g.cmdMove = real; g.cmdGather = realG; g.cmdTrain = realT; } }
      const men = g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled), panel = document.querySelector('#tasks'); // what stands on the goal panel
      return { t: g.time, over: g.over, end: g.task && g.task.end, want, work, mine: men.filter((e) => e.owner === 0).length, foes: men.filter((e) => e.owner === 1).length, paused: app.paused, panel: panel ? panel.innerText.replace(/\s+/g, ' ').slice(0, 260) : '' };
    }, [id, mode]);
    if (s.over) { await p.waitForTimeout(2500); await p.screenshot({ path: path.join(process.env.SHOTS || '.', `hand_${id}_${mode}_end.png`) }); const end = await p.evaluate(() => { const o = document.querySelector('#screen-end'); return o ? o.innerText.replace(/\s+/g, ' ').slice(0, 400) : ''; });
      console.log(`${id} ${mode} -> ${s.over} ${s.end} at ${Math.floor(s.t / 60)}:${String(Math.floor(s.t % 60)).padStart(2, '0')}, soldiers ${s.mine} against ${s.foes}; ${orders} orders by mouse, ${hands} villagers sent to work and ${trained} soldiers ordered by clicks, ${missed} frames caught nobody; ${errors ? 'page errors: ' + errors : 'no page errors'}`); if (end) console.log('END PANEL:', end); break; }
    if (s.t > next) { console.log(`${Math.round(s.t)} s: ${s.mine} against ${s.foes} | ${s.panel}`); next += 30; }
    if (s.t > shot) { await p.screenshot({ path: path.join(process.env.SHOTS || '.', `hand_${id}_${mode}_${shot}.png`) }); shot += 60; }
    for (const w of s.work.slice(0, 6)) { // the village by hand: a villager is clicked and sent to a field with the right button; a house is clicked and its soldier chosen on the panel
      const at = await p.evaluate((w) => { const g = app.game, e = g.byId.get(w.who ?? w.house), to = w.at && g.byId.get(w.at); if (!e || e.dead) return null; app.renderer.centerOn(e.x, e.y); const P = (q) => app.renderer.project(q.x, q.y), [x, y] = P(e);
        let hit = null; for (const dy of e.kind === 'unit' ? [-14, -24, -6, -34] : [0, -20, 20, -40]) for (const dx of [0, -8, 8]) { const f = app.input.entityAt(x + dx, y + dy, false); if (f && f.id === e.id) { hit = [x + dx, y + dy]; break; } if (hit) break; } return hit && { hit, to: to ? P(to) : null }; }, w);
      if (!at) { missed++; continue; } await p.waitForTimeout(60); await p.mouse.click(at.hit[0], at.hit[1]); await p.waitForTimeout(150);
      if (w.who) { const [tx, ty] = await p.evaluate((id) => { const f = app.game.byId.get(id); return app.renderer.project(f.x, f.y); }, w.at); if (OK(tx, ty)) { await p.mouse.click(tx, ty, { button: 'right' }); hands++; } else { await p.evaluate((id) => { const f = app.game.byId.get(id); app.renderer.centerOn(f.x, f.y); }, w.at); await p.waitForTimeout(80); const [ux, uy] = await p.evaluate((id) => { const f = app.game.byId.get(id); return app.renderer.project(f.x, f.y); }, w.at); await p.mouse.click(ux, uy, { button: 'right' }); hands++; } }
      else { const btn = p.locator(`button[data-act="train"][data-arg="${w.type}"]`).first(); if (await btn.count() && !(await btn.evaluate((b) => b.classList.contains('poor')))) { await btn.click(); trained++; } }
    }
    for (const w of s.want.sort((a, b) => a.ids.length - b.ids.length).slice(0, 9)) { // single figures first: they are the ones that matter
      const box = await p.evaluate((ids) => { const us = ids.map((i) => app.game.byId.get(i)).filter((u) => u && !u.dead); if (!us.length) return null; const mx = us.reduce((s, u) => s + u.x, 0) / us.length, my = us.reduce((s, u) => s + u.y, 0) / us.length; app.renderer.centerOn(mx, my);
        const ps = us.map((u) => app.renderer.project(u.x, u.y)); const all = app.game.ents.filter((e) => e.owner === 0 && e.kind === 'unit' && !e.dead && e.type === us[0].type && Math.hypot(e.x - mx, e.y - my) < 16).length, mid = us.slice().sort((a, b) => Math.hypot(a.x - mx, a.y - my) - Math.hypot(b.x - mx, b.y - my))[0];
        const aim = (u, kind) => { const [x, y] = app.renderer.project(u.x, u.y); for (const dy of [-14, -24, -34, -6, -44]) for (const dx of [0, -7, 7]) { const e = app.input.entityAt(x + dx, y + dy, false); if (e && (e.id === u.id || (kind && e.owner === 0 && e.type === u.type))) return [x + dx, y + dy + 14]; } return null; }; // he looks where he clicks
        let one = null; if (us.length > 1 && us.length >= all * 0.7) for (const u of us) if ((one = aim(u, true))) break; const lone = us.length === 1 ? aim(us[0]) : null;
        return { one, lone, n: us.length, x0: Math.min(...ps.map((q) => q[0])), y0: Math.min(...ps.map((q) => q[1])), x1: Math.max(...ps.map((q) => q[0])), y1: Math.max(...ps.map((q) => q[1])) }; }, w.ids);
      if (!box) continue; await p.waitForTimeout(60);
      if (box.n === 1) { if (!box.lone) { missed++; continue; } await p.mouse.click(box.lone[0], box.lone[1] - 14); }
      else if (box.one) { await p.mouse.click(box.one[0], box.one[1] - 14); await p.waitForTimeout(90); await p.mouse.click(box.one[0], box.one[1] - 14); } // two quick clicks choose all of his kind in view
      else { const x0 = Math.max(295, box.x0 - 16), y0 = Math.max(75, box.y0 - 38), x1 = Math.min(1875, box.x1 + 16), y1 = Math.min(895, box.y1 + 12); await p.mouse.move(x0, y0); await p.mouse.down(); await p.mouse.move((x0 + x1) / 2, (y0 + y1) / 2, { steps: 3 }); await p.mouse.move(x1, y1, { steps: 3 }); await p.mouse.up(); }
      if (!(await p.evaluate(() => app.input.view.selected.size))) { // they had moved on under the click: a frame round where they are now
        const q = await p.evaluate((ids) => { const ps = ids.map((i) => app.game.byId.get(i)).filter((u) => u && !u.dead).map((u) => app.renderer.project(u.x, u.y)); return ps.length ? [Math.min(...ps.map((q) => q[0])), Math.min(...ps.map((q) => q[1])), Math.max(...ps.map((q) => q[0])), Math.max(...ps.map((q) => q[1]))] : null; }, w.ids);
        if (q) { const x0 = Math.max(295, q[0] - 40), y0 = Math.max(75, q[1] - 60), x1 = Math.min(1875, q[2] + 40), y1 = Math.min(895, q[3] + 30); await p.mouse.move(x0, y0); await p.mouse.down(); await p.mouse.move((x0 + x1) / 2, (y0 + y1) / 2, { steps: 2 }); await p.mouse.move(x1, y1, { steps: 2 }); await p.mouse.up(); } }
      const got = await p.evaluate(([x, y]) => { const n = app.input.view.selected.size; app.renderer.centerOn(x, y); return n; }, [w.x, w.y]); if (!got) { missed++; if (process.env.DEBUG && missed < 12) console.log('missed', JSON.stringify(box), w.ids.length); continue; }
      await p.waitForTimeout(60); const [sx, sy] = await p.evaluate(([x, y]) => { const f = app.game.ents.filter((e) => e.owner === 1 && e.kind === 'unit' && !e.dead && !e.fled && Math.hypot(e.x - x, e.y - y) < 1.2)[0]; if (f) { const [fx, fy] = app.renderer.project(f.x, f.y); for (const dy of [-14, -24, -6]) { const e = app.input.entityAt(fx, fy + dy, false); if (e && e.owner === 1) return [fx, fy + dy]; } } return app.renderer.project(x, y); }, [w.x, w.y]); if (OK(sx, sy)) { if (w.fight) { await p.keyboard.press('q'); await p.mouse.click(sx, sy); } else await p.mouse.click(sx, sy, { button: 'right' }); orders++; } // a march that fights on the way: the key Q (or the banner button), then the left button
    }
    await p.keyboard.press('Escape'); await p.waitForTimeout(700);
  }
  await b.close();
})();
