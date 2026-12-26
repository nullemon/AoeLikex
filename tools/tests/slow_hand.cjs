// SHOTS=<folder> PORT=8123 LEVEL=standard SEED=1 [WAIT=1.5] node tools/tests/slow_hand.cjs <robot file> <battle> <plan>: a whole battle by real mouse events on the real page, at the pace of a slow newcomer.
// The battle clock is moved from here: every click costs WAIT seconds of the battle, so the result does not hang on how fast this machine draws. The practice player says what it wants (its plan, not its speed); the hand gathers those
// wishes into groups, takes one group at a time, looks for it on the small map, chooses it (the button Army, a box, two clicks, one click), looks for the place and presses the right button there (Q and the left button for a march that fights).
// It prints what is said and when, what the goals say, and the end. Plan "idle" gives no order at all.
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const [robot, id, mode = 'idle'] = process.argv.slice(2), WAIT = +(process.env.WAIT || 1.5), SEED = process.env.SEED || 1, MOST = +(process.env.MOST || 1500), dir = process.env.SHOTS || '.', T0 = Date.now();
  const b = await chromium.launch(), p = await (await b.newContext({ viewport: { width: 1920, height: 1080 } })).newPage(); let faults = 0; p.setDefaultTimeout(180000);
  p.on('pageerror', (e) => { faults++; console.log('PAGE FAULT', e.stack.slice(0, 400)); }); p.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource|ERR_/.test(m.text())) { faults++; console.log('CONSOLE FAULT', m.text().slice(0, 300)); } });
  await p.addInitScript(() => { try { localStorage.setItem('aoi-muted', '1'); } catch (e) {} });
  await p.goto(`http://localhost:${process.env.PORT || 8123}/?seed=${SEED}`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  await p.evaluate(async ([id, robot, level]) => { const C = await import(performance.getEntriesByType('resource').map((r) => r.name).find((n) => /\/js\/campaigns\.js/.test(n)) || '/js/campaigns.js'); await C.summon(id); window.robot = await import('/tools/tests/' + robot); app.play = id; app.told.add(id); app.told.add('before_' + id); app.difficulty = level; document.getElementById('btn-start').click(); }, [id, robot, process.env.LEVEL || 'standard']);
  await p.waitForFunction(() => app.game && app.game.mission && !app.hold && !app.story.on); await p.waitForTimeout(1500);
  await p.evaluate(() => { // the clock in our hand
    const raf = window.requestAnimationFrame, frame = app.frame, draw = app.renderer.draw; app.frame = () => {}; app.greet && (app.renderer.draw(app.game, app.view, 1, 0), app.greet(), app.greet = null, app.cover(false)); app.speed = 1; window.said = []; window.dead = 0;
    const hear = app.handleEvents; app.handleEvents = function () { for (const e of this.game.events) if (e.type === 'say') said.push([Math.round(this.game.time), e.text]); return hear.call(this); };
    window.look = () => draw.call(app.renderer, app.game, app.view, 1, 0.016);
    window.pass = (s) => { let now = app.lastT || performance.now(); window.requestAnimationFrame = () => 0; app.renderer.draw = () => {}; const end = app.game.time + s; try { for (let k = 0; k < s * 40 && app.game.time < end - 1e-6 && !app.game.over; k++) { now += 50; frame.call(app, now); } } finally { window.requestAnimationFrame = raf; delete app.renderer.draw; } app.renderer.clampCam(); return app.game.time; };
    // what stands under the pointer: only the land itself, no panel
    window.free = (x, y) => x > 4 && y > 4 && x < innerWidth - 4 && y < innerHeight - 4 && document.elementFromPoint(x, y) === app.input.canvas;
    window.aim = (u, kind) => { const [x, y] = app.renderer.project(u.x, u.y), z = app.renderer.cam.zoom; for (const dy of u.kind === 'unit' ? [-14, -24, -34, -6] : [0, -20, -40, 20, -70]) for (const dx of [0, -8, 8]) { const a = x + dx * z, c = y + dy * z; if (!free(a, c)) continue; const e = app.input.entityAt(a, c, false); if (e && (e.id === u.id || (kind && e.owner === u.owner && e.type === u.type && !e.fled))) return [a, c]; } return null; };
    window.spotOn = (x, y) => { const R = app.renderer, [ox, oy] = [app.game.map.size, 0], a = R.miniPick(0, 0), m = R.mini.getBoundingClientRect(), f = (px, py) => R.miniPick(px, py), e = 1, [x0, y0] = a, [x1, y1] = f(e, 0), [x2, y2] = f(0, e), A = x1 - x0, B = x2 - x0, C = y1 - y0, D = y2 - y0, d = A * D - B * C; return [m.left + ((x - x0) * D - (y - y0) * B) / d, m.top + ((y - y0) * A - (x - x0) * C) / d]; };
    window.wish = (id, mode) => { const g = app.game, out = [], keep = { m: g.cmdMove, a: g.cmdAttack, c: g.mission.act }; if (g.over || mode === 'idle') return out;
      g.cmdMove = (us, x, y, f) => { for (const u of us) out.push({ u: u.id, x, y, f: !!f }); }; g.cmdAttack = (us, t) => { for (const u of us) out.push({ u: u.id, x: t.x, y: t.y, f: true, at: t.id }); }; const own = Object.prototype.hasOwnProperty.call(g.mission, 'act'); if (keep.c) g.mission.act = (q, key) => out.push({ key });
      try { robot.PLAY[id](g, mode, g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 0)); } finally { delete g.cmdMove; delete g.cmdAttack; if (keep.c) { if (own) g.mission.act = keep.c; else delete g.mission.act; } }
      return out; };
  });
  let clicks = 0, orders = 0, missed = 0, shot = 0, heard = 0, goals = ''; const SHOT = [2, 45, 100, 240, 420, 660, 900, 1200], given = new Map();
  const pass = async (s) => { const t = await p.evaluate((s) => pass(s), s); if (t > (SHOT[shot] ?? 1e9)) { await p.evaluate(() => { for (let k = 0; k < 3; k++) look(); }); await p.screenshot({ path: path.join(dir, `slow_${id}_${mode}_${SEED}_${String(SHOT[shot]).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 80 }); shot++; } return t; };
  const click = async (x, y, o) => { clicks++; await p.mouse.click(x, y, o); if (!(clicks % 12)) await p.evaluate(() => look()); await pass(WAIT); };
  const goTo = async (x, y) => { const [mx, my] = await p.evaluate(([x, y]) => spotOn(x, y), [x, y]); await click(mx, my); };
  const seen = (x, y, m = 60) => p.evaluate(([x, y, m]) => { const [a, c] = app.renderer.project(x, y); return a > 290 && c > 90 && a < innerWidth - m && c < innerHeight - 200 && free(a, c); }, [x, y, m]);
  const report = async () => { const s = await p.evaluate((n) => ({ t: app.game.time, said: said.slice(n), goals: document.querySelector('#tasks').innerText.replace(/\s+/g, ' ').trim(), over: app.game.over, end: app.game.task && app.game.task.end }), heard); for (const [t, x] of s.said) console.log(`  ${t} s says: ${x}`); heard += s.said.length; const plain = s.goals.replace(/[\d:%.]+/g, '#'); if (plain !== goals) { goals = plain; console.log(`  ${Math.round(s.t)} s goals: ${s.goals}`); } return s; };
  await pass(1); let s = await report(); await pass(mode === 'idle' ? 1 : 5); // reads first
  for (;;) {
    s = await report(); if (s.over || s.t > MOST) break;
    if (mode === 'idle') { await pass(5); continue; }
    const want = await p.evaluate(([id, mode]) => { const g = app.game, W = wish(id, mode), key = W.find((w) => w.key); if (key) return { key: key.key }; const cl = []; // wishes for nearly the same place are one order
      for (const w of W) { const u = g.byId.get(w.u); if (!u || u.dead || (u.fled && !['oldrani', 'ranimessenger', 'supplycart'].includes(u.type)) || u.owner !== 0) continue; /* nobody may strike the old Rani, her messenger or a grain cart (fled), but they take orders */ const hero = !!u.def.hero; const c = cl.find((c) => c.f === w.f && c.hero === hero && Math.hypot(c.x - w.x, c.y - w.y) < 7 && Math.hypot(c.ux - u.x, c.uy - u.y) < 13 && !hero); if (c) { c.us.push(u.id); if (w.at && c.at !== w.at) c.many = 1; } else cl.push({ us: [u.id], x: w.x, y: w.y, f: w.f, at: w.at, hero, ux: u.x, uy: u.y, weak: u.hp < u.maxHp * 0.6 }); }
      return { cl, all: g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 0 && e.type !== 'villager').length }; }, [id, mode]);
    if (want.key) { const at = await p.evaluate((k) => { const b = document.querySelector(`#tasks [data-do="${k}"]`); if (!b) return null; const r = b.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }, want.key); if (at) { console.log(`  ${Math.round(s.t)} s presses the button ${want.key}`); await click(...at); orders++; } else { missed++; console.log(`  ${Math.round(s.t)} s the button ${want.key} is not on the screen`); await pass(WAIT); } continue; }
    const pick = (want.cl || []).filter((c) => { const q = given.get(c.us[0] + (c.f ? 'f' : 'm')); return !(q && s.t - q.t < 14 && Math.hypot(q.x - c.x, q.y - c.y) < 5); }).sort((a, c) => (c.hero && c.weak ? 1000 : 0) + (c.hero ? 6 : 0) + c.us.length - (a.hero && a.weak ? 1000 : 0) - (a.hero ? 6 : 0) - a.us.length)[0];
    if (!pick) { await pass(WAIT); continue; }
    for (const u of pick.us) given.set(u + (pick.f ? 'f' : 'm'), { x: pick.x, y: pick.y, t: s.t });
    // ---- choose them
    const held = pick.us.length === 1 && await p.evaluate((i) => app.view.selected.size === 1 && app.view.selected.has(i), pick.us[0]); // he is still chosen from the last order
    let sel = 0; const army = !held && pick.us.length >= want.all * 0.75 && want.all > 3 && (await p.evaluate(() => { const b = document.querySelector('#btn-army, [data-act="army"]') || [...document.querySelectorAll('button')].find((b) => /^\W*\d*\s*army/i.test(b.innerText.trim()) || /army/i.test(b.id)); if (!b) return null; const r = b.getBoundingClientRect(); return r.width ? [r.x + r.width / 2, r.y + r.height / 2] : null; }));
    if (army) { await click(...army); }
    else if (!held) {
      const mid = await p.evaluate((ids) => { const us = ids.map((i) => app.game.byId.get(i)).filter((u) => u && !u.dead); if (!us.length) return null; const m = [us.reduce((s, u) => s + u.x, 0) / us.length, us.reduce((s, u) => s + u.y, 0) / us.length]; return us.reduce((a, u) => (Math.hypot(u.x - m[0], u.y - m[1]) < Math.hypot(a.x - m[0], a.y - m[1]) ? u : a)); }, pick.us).then((u) => u && [u.x, u.y]); if (!mid) continue;
      if (!(await seen(...mid, 200))) await goTo(...mid);
      const how = await p.evaluate((ids) => { const g = app.game, R = app.renderer, set = new Set(ids), us = ids.map((i) => g.byId.get(i)).filter((u) => u && !u.dead); if (!us.length) return null; const at = (u) => { const [x, y] = R.project(u.x, u.y); return [x, y - 12 * R.cam.zoom]; }, inside = (u) => { const [x, y] = at(u); return x > 290 && y > 80 && x < innerWidth - 20 && y < innerHeight - 190; };
        const mine = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && inside(e)), vis = us.filter(inside); if (!vis.length) return { none: 1 };
        if (us.length === 1) return { one: aim(us[0], false) };
        const P = vis.map(at), box = [Math.min(...P.map((q) => q[0])) - 14, Math.min(...P.map((q) => q[1])) - 14, Math.max(...P.map((q) => q[0])) + 14, Math.max(...P.map((q) => q[1])) + 14], caught = mine.filter((e) => { const [x, y] = at(e); return x >= box[0] && x <= box[2] && y >= box[1] && y <= box[3]; });
        const kinds = {}; for (const u of vis) (kinds[u.type] ||= []).push(u); const k = Object.values(kinds).sort((a, c) => c.length - a.length)[0], same = mine.filter((e) => e.type === k[0].type).length;
        if (vis.length / caught.length >= 0.7 && free(box[0], box[1])) return { box }; if (k.length > 1 && k.length / same >= 0.6 && k.length >= vis.length * 0.4) for (const u of k) { const q = aim(u, true); if (q) return { two: q }; } if (free(box[0], box[1]) && (vis.length / caught.length > 0.45 || vis.length > 2)) return { box }; for (const u of k) { const q = aim(u, false); if (q) return { one: q }; } return { none: 1 }; }, pick.us);
      let card = null; if (how && !how.box && !how.two && !how.one && pick.hero) { await p.keyboard.press('Escape'); await pass(0.5); card = await p.evaluate((i) => { const b = document.querySelector(`#panel .cmd[data-act="folk"][data-arg="${app.game.byId.get(i)?.type}"]`); if (!b) return null; const r = b.getBoundingClientRect(); return r.width ? [r.x + r.width / 2, r.y + r.height / 2] : null; }, pick.us[0]); } // somebody stands before him: he has a card of his own in the bar
      if (card) await click(...card); else if (!how || how.none || (!how.box && !how.two && !how.one)) { missed++; await pass(WAIT); continue; }
      if (card) { /* done */ } else if (how.box) { clicks++; const [x0, y0, x1, y1] = how.box; await p.mouse.move(x0, y0); await p.mouse.down({ button: 'right' }); await p.mouse.move((x0 + x1) / 2, (y0 + y1) / 2, { steps: 3 }); await p.mouse.move(Math.max(x1, x0 + 24), Math.max(y1, y0 + 24), { steps: 3 }); await p.mouse.up({ button: 'right' }); await pass(WAIT); }
      else if (how.two) { clicks++; await p.mouse.click(how.two[0], how.two[1], { clickCount: 1 }); await p.mouse.click(how.two[0], how.two[1]); await pass(WAIT); } else await click(...how.one);
    }
    sel = await p.evaluate(() => app.input.ownUnits().length); if (!sel) { missed++; continue; }
    // ---- and send them
    const goal = pick.at && !pick.many ? await p.evaluate((i) => { const e = app.game.byId.get(i); return e && !e.dead ? [e.x, e.y] : null; }, pick.at) : [pick.x, pick.y]; if (!goal) continue;
    if (!(await seen(...goal))) await goTo(...goal);
    const to = await p.evaluate(([x, y, at]) => { const e = at && app.game.byId.get(at); if (e && !e.dead) { const q = aim(e, true); if (q) return { q, foe: 1 }; } const [a, c] = app.renderer.project(x, y); return free(a, c) ? { q: [a, c] } : null; }, [...goal, pick.at && !pick.many ? pick.at : 0]);
    if (!to) { missed++; await p.keyboard.press('Escape'); continue; }
    if (pick.f && !to.foe) { await p.keyboard.press('q'); await pass(0.5); await click(...to.q); } else await click(...to.q, { button: 'right' }); orders++;
    if (process.env.DEBUG) console.log(`  ${Math.round(s.t)} s order: ${sel} chosen (wanted ${pick.us.length}) ${pick.f ? 'fight' : 'go'} to ${goal.map(Math.round)}`);
  }
  const end = await p.evaluate(() => ({ t: app.game.time, over: app.game.over, end: app.game.task && app.game.task.end, text: app.game.over ? app.game.mission.ending(app.game) : ['', ''], lost: app.game.stats[0].lost, foe: app.game.stats[1].lost, left: app.game.ents.filter((e) => e.kind === 'unit' && !e.dead && e.owner === 0).length }));
  await p.waitForTimeout(300); await p.evaluate(() => { for (let k = 0; k < 2; k++) look(); }).catch(() => {}); await p.screenshot({ path: path.join(dir, `slow_${id}_${mode}_${SEED}_end.jpg`), type: 'jpeg', quality: 80 });
  console.log(`${id} ${process.env.LEVEL || 'standard'} ${mode} seed ${SEED} -> ${end.over || 'NO END'} ${end.end || ''} ${Math.floor(end.t / 60)}:${String(Math.floor(end.t % 60)).padStart(2, '0')} | own left ${end.left}, lost ${end.lost}, foes lost ${end.foe} | ${clicks} clicks, ${orders} orders, ${missed} missed | faults ${faults} | took ${Math.round((Date.now() - T0) / 1000)} s | ${end.text.join(': ')}`);
  await b.close();
})().catch((e) => { console.log('HAND FAILED', e.stack.slice(0, 700)); process.exit(1); });
