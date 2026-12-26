// SHOTS=<folder> PORT=8131 [FAST=1] node tools/tests/skandagupta_mouse.cjs <bareearth|granaries>: plays a battle of Samrat Skandagupta as a newcomer would, BY MOUSE on the real page at 1920 by 1080.
// No practice player gives an order here: every order is a click on the Army button, a box drawn with the left button, a click on the little map, or a right click on the ground.
// The page is only read for what a player sees on it: the rings on the ground, the lines of the task panel, and where the own people stand. FAST=1 clicks the speed button of the menu twice.
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const [id] = process.argv.slice(2), b = await chromium.launch(), c = await b.newContext({ viewport: { width: 1920, height: 1080 } }), p = await c.newPage(); let errors = 0, shots = 0; p.setDefaultTimeout(120000);
  p.on('pageerror', (e) => { errors++; console.log('ERR', e.stack.slice(0, 600)); });
  const shot = async (name) => p.screenshot({ path: path.join(process.env.SHOTS || '.', `mouse_${id}_${String(++shots).padStart(2, '0')}_${name}.png`) });
  await p.goto(`http://localhost:${process.env.PORT || 8131}/?seed=7`); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  await p.click('[data-legend=skandagupta]'); await p.waitForFunction(() => document.getElementById('start-lede').textContent.length > 50);
  if (id !== 'bareearth') await p.evaluate(async (id) => { const { summon } = await import('/js/campaigns.js'); await summon(id); app.play = id; }, id); // the second chapter is closed until the first is won: this opens it, and is the only thing here that is not a click
  await p.click('#btn-start'); await p.waitForTimeout(1500);
  for (let k = 0; k < 40 && await p.evaluate(() => app.story.on); k++) { await p.mouse.click(960, 500); await p.waitForTimeout(700); } // the story page: a newcomer clicks through it
  await p.waitForFunction(() => app.game && app.game.mission && !app.paused && !app.hold); await p.waitForTimeout(1200); await shot('start');
  if (process.env.FAST) { await p.click('#btn-menu'); await p.waitForTimeout(400); await p.click('#btn-speed'); await p.click('#btn-speed'); await shot('menu'); await p.keyboard.press('Escape'); await p.waitForTimeout(500); if (await p.evaluate(() => app.paused)) await p.click('#btn-menu'); }

  await p.evaluate(async () => { window.places = await import('/js/missions/skandagupta.js'); });
  const see = () => p.evaluate(() => {
    const g = app.game, r = app.renderer, m = document.getElementById('minimap').getBoundingClientRect(), [kx, ky] = r.miniScale(), on = (q) => { const [x, y] = r.project(q.x, q.y); return { x: q.x, y: q.y, px: x, py: y, mx: m.left + (q.x - q.y) * kx + r.mw / 2, my: m.top + (q.x + q.y - r.N) * ky + r.mh / 2 }; };
    const mineU = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead), hero = mineU.find((e) => e.def.hero);
    return { time: g.time, over: g.over, end: !document.getElementById('screen-end').hidden, paused: app.paused, sel: app.input.view.selected.size,
      tasks: g.mission.tasks(g).map((t) => t.text), rings: (g.mission.rings ? g.mission.rings(g) : []).map((q) => { const v = q.r === 5.5 && places.VILLAGES.find((w) => Math.hypot(w.at.x - q.x, w.at.y - q.y) < 1); return { ...on(q), r: q.r, bad: !!q.bad, wanted: !!v && g.mission.tasks(g).some((t) => t.text.startsWith(v.short + ':') && /riders want/.test(t.text)) }; }), hero: hero && on(hero), // wanted: the panel says of this storehouse that the riders want it
      men: mineU.filter((e) => !e.fled && !e.def.hero && e.type !== 'supplycart').map((e) => ({ ...on(e), type: e.type, id: e.id, idle: !e.order })), carts: mineU.filter((e) => e.type === 'supplycart' && !e.parked).map(on),
      foes: g.ents.filter((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.fled && g.shown(e)).map(on), view: { top: document.getElementById('top').offsetHeight, bottom: innerHeight - document.getElementById('panel').offsetHeight } };
  });
  const told = async () => { for (let k = 0; k < 40 && await p.evaluate(() => app.story.on); k++) { await p.mouse.click(960, 500); await p.waitForTimeout(700); } }; // the story page at the end, clicked through
  const far = (a, q) => Math.hypot(a.x - q.x, a.y - q.y), inView = (q, S) => q.px > 280 && q.px < 1880 && q.py > S.view.top + 30 && q.py < S.view.bottom - 30;
  const look = async (q) => { await p.mouse.click(q.mx, q.my); await p.waitForTimeout(350); }; // a left click on the little map
  const send = async (q) => { await look(q); const S = await see(), [x, y] = await p.evaluate(([x, y]) => app.renderer.project(x, y), [q.x, q.y]); await p.mouse.click(x, Math.min(S.view.bottom - 20, Math.max(S.view.top + 20, y)), { button: 'right' }); await p.waitForTimeout(250); };
  const box = async (list) => { // a box round these people, drawn with the left button
    await look({ mx: list.reduce((s, u) => s + u.mx, 0) / list.length, my: list.reduce((s, u) => s + u.my, 0) / list.length }); const S = await see(), now = S.men.filter((u) => list.some((q) => q.id === u.id)); if (S.hero && list.includes('hero')) now.push(S.hero); if (!now.length) return 0;
    const x0 = Math.max(260, Math.min(...now.map((u) => u.px)) - 40), x1 = Math.min(1900, Math.max(...now.map((u) => u.px)) + 40), y0 = Math.max(S.view.top + 8, Math.min(...now.map((u) => u.py)) - 70), y1 = Math.min(S.view.bottom - 8, Math.max(...now.map((u) => u.py)) + 30);
    await p.mouse.move(x0, y0); await p.mouse.down(); await p.mouse.move((x0 + x1) / 2, (y0 + y1) / 2, { steps: 4 }); await p.mouse.move(x1, y1, { steps: 4 }); await p.mouse.up(); await p.waitForTimeout(250); return (await see()).sel;
  };
  const log = (S, ...a) => console.log(`${Math.floor(S.time / 60)}:${String(Math.floor(S.time % 60)).padStart(2, '0')}`, ...a);
  const T0 = Date.now(); let last = '', was = '', n = 0, S = await see();

  if (id === 'bareearth') {
    let goal = null, sent = 0;
    while (!S.end && Date.now() - T0 < 26 * 60000) {
      S = await see(); if (S.over) { await told(); await p.waitForTimeout(800); S = await see(); continue; } if (!S.hero) { await p.waitForTimeout(1500); continue; } const t = S.tasks.join(' | '); if (t.replace(/\d+:\d+/g, '') !== was) { was = t.replace(/\d+:\d+/g, ''); log(S, 'TASKS', t); }
      const fires = S.rings.filter((q) => !q.bad).sort((a, q) => far(a, S.hero) - far(q, S.hero)), camp = S.rings.find((q) => q.bad && q.r >= 12), dawn = /they wake|awake/.test(t);
      let to = fires[0], why = 'ring';
      if (!to && !dawn) { why = 'wait'; to = null; } // nothing is ringed any more and it is still dark: a newcomer reads "first light in ..." and waits where he is
      if (dawn && !fires.length) { to = S.foes.sort((a, q) => far(a, S.hero) - far(q, S.hero))[0] || camp; why = 'attack'; }
      if (dawn && fires.length && /wake in 0:|wake in 1:[0-2]/.test(t)) { to = S.foes[0] || camp; why = 'attack late'; }
      if (to && (why + Math.round(to.x) + ',' + Math.round(to.y) !== goal || S.time > sent + 14)) {
        await p.click('#btn-army'); await p.waitForTimeout(200); const sel = (await see()).sel; if (!to.mx) { to = camp; } if (!to) { await p.waitForTimeout(1500); continue; }
        await send(to); if (why + Math.round(to.x) + ',' + Math.round(to.y) !== goal) { log(S, why, 'to', Math.round(to.x), Math.round(to.y), 'chosen', sel, 'rings', S.rings.length); if (n++ % 2 === 0) await shot(why.replace(' ', '')); }
        goal = why + Math.round(to.x) + ',' + Math.round(to.y); sent = S.time; await look(S.hero);
      }
      await p.waitForTimeout(1500);
    }
  } else {
    // two bodies of riders, as they stand outside the wall at the beginning; everybody else stays where he is
    const riders = S.men.filter((u) => u.type === 'horseman'), A = riders.filter((u) => u.x - u.y < riders.reduce((s, q) => s + q.x - q.y, 0) / riders.length), B = riders.filter((u) => !A.includes(u)), home = S.hero, groups = [{ ids: A, at: null }, { ids: B, at: null }, { ids: S.men.filter((u) => u.type === 'spearman'), at: null }]; // and the spearmen, as a third body: a newcomer sees that two bodies are not enough for five villages
    while (!S.end && Date.now() - T0 < 26 * 60000) {
      S = await see(); if (S.over) { await told(); await p.waitForTimeout(800); S = await see(); continue; } const t = S.tasks.join(' | '); if (t.replace(/\d+%/g, '') !== was) { was = t.replace(/\d+%/g, ''); log(S, 'TASKS', t); }
      if (!S.hero) { await p.waitForTimeout(1000); continue; }
      if (far(S.hero, home) > 18 && S.time > (home.sent || 0) + 10) { await look(S.hero); const [x, y] = await p.evaluate(([x, y]) => app.renderer.project(x, y), [S.hero.x, S.hero.y]); await p.mouse.click(x, y - 20); await send(home); home.sent = S.time; log(S, 'the Samrat was carried along in a box: clicked on him and sent him home'); await shot('samrat'); } // the message says that he has left the walls
      const full = S.rings.filter((q) => q.r === 5.5); // the ringed storehouses: still full, or loading
      for (const G of groups) {
        const men = S.men.filter((u) => G.ids.some((q) => q.id === u.id)); if (!men.length) continue; const c = { x: men.reduce((s, u) => s + u.x, 0) / men.length, y: men.reduce((s, u) => s + u.y, 0) / men.length };
        const cart = S.carts.find((q) => far(q, c) < 9); if (cart) { if (G.say !== 'cart') { G.say = 'cart'; log(S, 'a cart rolls, the riders are with it', men.length); await look(cart); await shot('cart'); } continue; } // they go with it by themselves
        if (G.at && full.some((q) => far(q, G.at) < 2)) { if (far(c, G.at) > 6 && S.time > (G.sent || 0) + 12) { await box(men); await send(G.at); G.sent = S.time; } continue; } // still loading there
        const others = groups.filter((q) => q !== G && q.at).map((q) => q.at), next = full.filter((q) => !others.some((o) => far(q, o) < 2)).sort((a, q) => (q.wanted - a.wanted) || far(a, c) - far(q, c))[0]; G.at = next || null; G.say = ''; // first the one of which the panel says that the riders want it, then the nearest
        if (next) { const sel = await box(men); await send(next); G.sent = S.time; log(S, 'riders', men.length, 'boxed', sel, 'to the storehouse at', Math.round(next.x), Math.round(next.y), next.wanted ? '(the riders want it)' : ''); if (n++ % 2 === 0) await shot('send'); }
        else if (far(c, home) > 14 && S.time > (G.sent || 0) + 15) { await box(men); await send(home); G.sent = S.time; log(S, 'nothing left outside: riders back to the walls'); }
      }
      if (/riders$/.test(S.tasks[1]) && last !== 'host') { last = 'host'; log(S, 'the host comes'); await look(S.hero); await shot('host'); }
      await p.waitForTimeout(1500);
    }
  }
  S = await see(); await p.waitForTimeout(2500); await shot('end');
  console.log(S.end ? 'ended' : 'NOT ENDED', S.over, await p.evaluate(() => [app.game.task.end, document.getElementById('end-title').textContent, document.getElementById('end-stats').textContent].join(' | ')), `after ${Math.round((Date.now() - T0) / 1000)} s of the clock on the wall`);
  console.log(errors ? 'page errors: ' + errors : 'no page errors'); await b.close(); process.exitCode = errors ? 1 : 0;
})();
