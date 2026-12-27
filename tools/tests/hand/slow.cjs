// A slow hand at the mouse for any battle that has a practice player: BASE=http://localhost:8123 SHOTS=<folder> SEED=7 LEVEL=standard node tools/tests/hand/slow.cjs <pratap|shivaji> <battle> <mode>
// What to do comes from tools/tests/<legend>_play.mjs (it knows the plan, and sees through the fog). HOW it is done is a hand: every order is caught and carried out with real mouse events on the page:
// look (a click on the small map), choose (a box with the right button, the Army button, a click, a picture in the panel), order (the right button). Each of these costs PACE seconds (1.5) of the battle.
// Between two of them the clock of the battle stands still, so that a slow machine changes nothing. Whoever stands among the chosen comes too, as with a real hand.
const { chromium } = require('playwright'), fs = require('fs');
const [who, id, mode] = process.argv.slice(2), PACE = +(process.env.PACE || 1.5), BASE = process.env.BASE || 'http://localhost:8123', dir = `${process.env.SHOTS || require('os').tmpdir() + '/hand'}/${id}_${process.env.SEED || 7}`, LIMIT = +(process.env.LIMIT || 1800);
fs.mkdirSync(dir, { recursive: true });
const clock = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
(async () => {
  const b = await chromium.launch(), p = await (await b.newContext({ viewport: { width: 1440, height: 810 } })).newPage(); p.setDefaultTimeout(90000); let errors = 0, orders = 0, clicks = 0, direct = {}; const sulk = {};
  p.on('pageerror', (e) => { errors++; console.log('PAGE ERROR', e.stack.slice(0, 400)); }); p.on('response', (r) => { if (r.status() >= 400 && !/voice/.test(r.url())) console.log('MISSING', r.url()); });
  await p.goto(`${BASE}/?seed=${process.env.SEED || 7}`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  await p.evaluate(async ([who, id, level]) => { window.robot = await import(`/tools/tests/${who}_play.mjs`); app.difficulty = level; app.play = id; app.told.add(id); app.life && 0; document.getElementById('btn-start').click(); }, [who, id, process.env.LEVEL || 'standard']);
  await p.waitForFunction(() => app.game && app.game.mission && !app.paused);
  await p.evaluate(() => { app.speed = 0; window.LOG = []; const g = app.game, tick = g.tick.bind(g); g.tick = (dt) => { tick(dt); for (const e of g.events) if (e.type === 'say' && !e._l) { e._l = 1; LOG.push([g.time, e.text]); } }; });
  const shot = async (tag) => { try { await p.screenshot({ path: `${dir}/${tag}.jpg`, type: 'jpeg', quality: 70 }); } catch (e) { /* the next one */ } };
  const frame = () => p.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  let stuck = 0, t0 = 0, seen = 0, lastShot = 0, over = '';
  const pass = async (s = PACE) => { // the battle goes on for so long
    const r = await p.evaluate((n) => { const g = app.game; for (let k = 0; k < n && !g.over; k++) { g.tick(1 / 30); if (k % 15 === 14) for (const e of g.events) e._l = 1; } return { t: g.time, over: g.over || '', log: LOG }; }, Math.round(s * 30)); await frame();
    for (const [t, text] of r.log.slice(seen)) console.log(`  ${clock(t)} ${text}`); seen = r.log.length; over = r.over;
    if (r.t - lastShot > (r.t < 130 ? 30 : 120)) { lastShot = r.t; await shot(clock(r.t).replace(':', '_').padStart(5, '0')); console.log(`# ${clock(r.t)} ${await tasks()}`); }
    if (await p.evaluate(() => app.paused && !app.game.over)) { stuck++; if (stuck === 1) await shot('stuck'); await p.keyboard.press('Escape'); await frame(); if (await p.evaluate(() => app.paused)) await p.locator('button:has-text("Resume"):visible').first().click({ timeout: 2000 }).catch(() => {}); }
    return r.t;
  };
  const tasks = () => p.evaluate(() => document.getElementById('tasks').innerText.replace(/\s*\n\s*/g, ' | '));
  const mark = async (sel) => { const l = p.locator(sel).first(); if (!(await l.count()) || !(await l.isVisible())) return false; try { await l.click({ timeout: 3000 }); } catch (e) { return false; } clicks++; await frame(); await pass(); return true; };
  const inView = ([x, y]) => x > 270 && x < 1420 && y > 60 && y < 610 || (x > 12 && x < 1420 && y > 330 && y < 610);
  const at = (x, y) => p.evaluate(([x, y]) => app.renderer.project(x, y), [x, y]);
  const look = async (x, y) => { // the small map, as a click there does it
    const m = await p.evaluate(([x, y]) => { const R = app.renderer, r = R.mini.getBoundingClientRect(); let best = null, bd = 1e9; for (let a = 2; a < r.width; a += 2) for (let c = 2; c < r.height; c += 2) { const [u, v] = R.miniPick(a, c), d = Math.hypot(u - x, v - y); if (d < bd) { bd = d; best = [r.left + a, r.top + c]; } } return best; }, [x, y]);
    await p.mouse.click(m[0], m[1]); clicks++; await p.mouse.move(700, 420); await frame(); await pass();
  };
  const units = (ids) => p.evaluate((ids) => { const g = app.game, want = new Set(ids); return g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.owner === 0 && (!e.fled || want.has(e.id))).map((e) => { const [sx, sy] = app.renderer.project(e.x, e.y); return { id: e.id, x: e.x, y: e.y, sx, sy, type: e.type, fled: !!e.fled, want: want.has(e.id), sel: app.view.selected.has(e.id), z: app.renderer.cam.zoom }; }); }, ids);
  const choose = async (ids) => { // false: they could not be chosen
    let us = await units(ids), W = us.filter((u) => u.want); if (!W.length) return false; const same = us.filter((u) => u.sel); if (same.length && same.every((u) => u.want) && same.length >= W.length * 0.9) return true;
    const army = us.filter((u) => u.type !== 'villager' && !u.fled); if (W.length >= army.length * 0.85 && W.length > 1 && W.every((u) => u.type !== 'villager')) { if (await mark('#btn-army')) return true; }
    const kinds = new Set(W.map((u) => u.type)), all = us.filter((u) => u.type === W[0].type && !u.fled);
    if (kinds.size === 1 && all.length === W.length && await p.locator(`button.cmd.folk[data-arg="${W[0].type}"]`).count() && await mark(`button.cmd.folk[data-arg="${W[0].type}"]`)) return true;
    if (kinds.size === 1 && !W[0].fled && W[0].type !== 'villager' && all.length === W.length) { // a leader, or all of one kind: the Army button, then his picture in the panel
      const chip = `button.chip[data-act="only"][data-arg="${W[0].type}"]`; await mark('#btn-army'); if (await mark(chip)) return true;
    }
    for (let go = 0; go < 2; go++) {
      us = await units(ids); W = us.filter((u) => u.want); if (!W.length) return false; const vis = W.filter((u) => inView([u.sx, u.sy - 12]));
      if (vis.length < W.length * 0.6 && !go) { const c = W.reduce((b, u) => { const n = W.filter((v) => Math.hypot(v.x - u.x, v.y - u.y) < 7).length; return n > b.n ? { n, u } : b; }, { n: -1 }).u; await look(c.x, c.y); continue; }
      if (!vis.length) return false;
      if (vis.length === 1) { const u = vis[0]; await p.mouse.click(u.sx, Math.max(62, u.sy - 14 * u.z)); clicks++; await frame(); await pass(); const now = await units(ids); if (now.some((v) => v.sel && v.want)) return true; }
      const box = async (l) => { const x0 = Math.min(...l.map((u) => u.sx)) - 22, x1 = Math.max(...l.map((u) => u.sx)) + 22, y0 = Math.min(...l.map((u) => u.sy)) - 34, y1 = Math.max(...l.map((u) => u.sy)) + 14; await p.mouse.move(Math.max(4, x0), Math.max(46, y0)); await p.mouse.down({ button: 'right' }); await p.mouse.move((x0 + x1) / 2, (y0 + y1) / 2 + 9, { steps: 3 }); await p.mouse.move(Math.min(1435, x1), Math.min(615, y1), { steps: 3 }); await p.mouse.up({ button: 'right' }); clicks++; await frame(); await pass(); };
      await box(vis); let now = await units(ids), S = now.filter((u) => u.sel); if (!S.some((u) => u.want)) continue;
      const wrong = S.filter((u) => !u.want); if (wrong.length > S.length * 0.3 && kinds.size === 1 && S.some((u) => u.type !== W[0].type)) await mark(`button.chip[data-act="only"][data-arg="${W[0].type}"]`);
      return true;
    }
    return false;
  };
  const press = async (x, y, fight, target) => { // the right button on a place or on somebody
    let q = await p.evaluate(([x, y, fight, target]) => { const g = app.game, e = target ? g.byId.get(target) : null, foe = e || (fight ? g.ents.filter((v) => v.owner > 0 && !v.dead && !v.fled && v.kind === 'unit' && g.shown(v)).map((v) => [Math.hypot(v.x - x, v.y - y), v]).sort((a, b) => a[0] - b[0]).filter((v) => v[0] < 4).map((v) => v[1])[0] : null); return foe && !foe.dead ? { x: foe.x, y: foe.y, id: foe.id, unit: foe.kind === 'unit' || foe.kind === 'beast', shown: g.shown(foe) } : { x, y }; }, [x, y, fight, target || 0]);
    let s = await at(q.x, q.y); if (!inView(s)) { await look(q.x, q.y); if (q.id) { const n = await p.evaluate((i) => { const e = app.game.byId.get(i); return e && !e.dead ? [e.x, e.y] : null; }, q.id); if (n) [q.x, q.y] = n; } s = await at(q.x, q.y); }
    if (fight && !q.id) { if (!(await p.evaluate(() => app.view.amove))) await mark('button[data-act="amove"]'); s = await at(q.x, q.y); }
    const z = await p.evaluate(() => app.renderer.cam.zoom); await p.mouse.click(Math.min(1430, Math.max(8, s[0])), Math.min(615, Math.max(48, s[1] - (q.unit ? 14 * z : 0))), { button: 'right' }); clicks++; orders++; await frame(); await pass();
  };
  const think = () => p.evaluate(([id, mode]) => { // what the practice player would do now, caught instead of done
    const g = app.game, out = [], G = Object.create(g), pt = (v) => (Array.isArray(v) ? v : [v]).map((u) => u.id), M = g.mission, act = M.act;
    G.cmdMove = (us, x, y, fight) => { out.push({ k: 'move', ids: pt(us), x, y, fight: !!fight }); }; G.cmdAttack = (us, e) => { if (e) out.push({ k: 'hit', ids: pt(us), x: e.x, y: e.y, target: e.id, fight: true }); }; G.cmdStop = (us) => { out.push({ k: 'stop', ids: pt(us) }); };
    G.cmdGather = (us, e) => { out.push({ k: 'hit', ids: pt(us), x: e.x, y: e.y, target: e.id }); }; G.cmdBuild = G.cmdGather;
    G.cmdTrain = (b, t) => { out.push({ k: 'train', ids: [b.id], x: b.x, y: b.y, t }); }; G.placeBuilding = (o, t, x, y, us) => { out.push({ k: 'place', ids: pt(us || []), t, x, y }); return {}; };
    const caught = (key) => { if (key) out.push({ k: 'act', key }); }; const had = []; for (const m of new Set([M, window.FILE])) if (m) { had.push([m, Object.getOwnPropertyDescriptor(m, 'act')]); m.act = (q, key) => caught(key); }
    try { robot.PLAY[id](G, mode, robot.men(g, 0)); } finally { for (const [m, d] of had) if (d) Object.defineProperty(m, 'act', d); else delete m.act; }
    const list = []; for (const o of out) { const s = o.k === 'move' && list.find((q) => q.k === 'move' && q.fight === o.fight && Math.hypot(q.x - o.x, q.y - o.y) < 4) || o.k === 'hit' && list.find((q) => q.k === 'hit' && (q.target === o.target || (q.fight && o.fight && Math.hypot(q.x - o.x, q.y - o.y) < 6))); /* neighbours are one target: a hand sends a troop, not one man after another */ if (s) s.ids.push(...o.ids); else list.push(o); }
    for (const o of list) o.home = o.k === 'train' || o.k === 'place' || (!!o.ids && !!o.ids.length && o.ids.every((i) => g.byId.get(i)?.type === 'villager')); // work of the village
    const sorted = list.sort((a, b) => (b.k === 'act') - (a.k === 'act') || b.ids?.length - a.ids?.length), war = sorted.filter((o) => !o.home), home = sorted.filter((o) => o.home);
    return war.length ? war : home; // while the army has something to do, nobody thinks of the village
  }, [id, mode]);
  await p.evaluate(async ([who, id]) => { const f = await import(`/js/missions/${who}.js`); window.FILE = f[id]; }, [who, id]);
  await frame(); await shot('00_start'); console.log('HINT', await p.evaluate(() => app.game.mission.hint)); console.log('PANEL', await tasks()); await pass(8); // eight seconds to read
  while (!over) {
    let t; const list = await think(); if (!list.length) { t = await pass(); if (t > LIMIT) break; continue; }
    for (const o of list.slice(0, 4)) {
      if (over) break;
      if (o.k === 'act') { if (!(await mark(`#tasks button[data-do="${o.key}"]`))) direct['no button ' + o.key] = (direct['no button ' + o.key] || 0) + 1; continue; }
      if (o.k === 'train') { if (sulk[o.ids[0]] > t0) { if (list.length === 1) await pass(); continue; } const s = await at(o.x, o.y); if (!inView(s)) await look(o.x, o.y); for (const up of [70, 45, 15]) { if (await p.evaluate((i) => app.view.selected.has(i), o.ids[0])) break; const n = await at(o.x, o.y), z = await p.evaluate(() => app.renderer.cam.zoom); if (!inView([n[0], n[1] - up * z])) { await look(o.x, o.y); continue; } await p.mouse.click(n[0], n[1] - up * z); clicks++; await frame(); await pass(); } /* men stand before it: the roof is free */ if (!(await mark(`button[data-act="train"][data-arg="${o.t}"]`))) { sulk[o.ids[0]] = t0 + 30; direct['train ' + o.t] = (direct['train ' + o.t] || 0) + 1; if (direct['train ' + o.t] === 1) { await shot('train_' + o.t); console.log('NO TRAIN', o.t, await p.evaluate((i) => JSON.stringify({ sel: [...app.view.selected].map((j) => app.game.byId.get(j)?.type), res: app.game.players[0].res, pop: app.game.players[0].pop, cap: app.game.players[0].popCap, want: i }), o.ids[0])); } } continue; }
      if (!(await choose(o.ids))) { direct.unchosen = (direct.unchosen || 0) + 1; await pass(); continue; }
      if (o.k === 'stop') { await mark('button[data-act="stop"]'); continue; }
      if (o.k === 'place') { await p.evaluate(([t, x, y, ids]) => { const g = app.game; g.placeBuilding(0, t, x, y, ids.map((i) => g.byId.get(i))); }, [o.t, o.x, o.y, o.ids]); direct['place ' + o.t] = (direct['place ' + o.t] || 0) + 1; await pass(3); continue; }
      await press(o.x, o.y, o.fight, o.target);
    }
    const was = t0; t = t0 = await p.evaluate(() => app.game.time); if (t === was) t0 = await pass(); if (t > LIMIT) break;
  }
  await shot('98_last'); const T = await p.evaluate(() => ({ t: app.game.time, end: app.game.task.end || '', lost: app.game.stats[0].lost, beat: app.game.stats[1].lost, say: app.game.over ? app.game.mission.ending(app.game) : ['', ''] })); await p.waitForTimeout(4000); await shot('99_end');
  console.log(`RESULT ${id} ${process.env.LEVEL || 'standard'} ${mode} seed ${process.env.SEED || 7}: ${over || 'NO END'} ${T.end} ${clock(T.t)} lost ${T.lost} beat ${T.beat} | clicks ${clicks} orders ${orders} | ${T.say.join(' / ')} | page errors ${errors} | menu by mistake ${stuck} | ${JSON.stringify(direct)}`); console.log('PANEL', await tasks()); await b.close();
})().catch((e) => { console.log('SCRIPT FAILED', e.stack.slice(0, 600)); process.exit(1); });
