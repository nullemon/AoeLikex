const lib = require('./lachit_lib.cjs'), dir = (process.env.SHOTS || require('os').tmpdir() + '/hand') + '/a'; require('fs').mkdirSync(dir, { recursive: true });
(async () => {
  const H = await lib.open('Lachit Borphukan', 'Alaboi', ['itakhuli', 'earthwall'], process.env.LEVEL || 'Standard', dir), P = H.p; await H.shot('story');
  await H.begin(); let lastShot = -99, n = 0, phase = '', since = 0, home = 0, stood = 0; const PLAN = (process.env.PLAN || '1,0;2,3;5,4;6,4').split(';').map((p) => p.split(',').map(Number));
  const S = () => H.q(`() => { const g = app.game, T = g.task, P = g.mission.places, O = 29; return { time: g.time, first: T.first || 0, body: T.body || 0, open: !!T.open, charge: T.charge || T.second || 0, sites: P.SITES.map((s, k) => ({ x: s.x - O, y: s.y - O, done: T.sites[k].work >= 3 * 690, work: T.sites[k].work })), gate: [P.GATE.x - O, P.GATE.y - O], camp: [P.CAMP.x - O, P.CAMP.y - O], keys: Object.keys(T).join(','), over: g.over, end: T.end }; }`);
  const snap = async (tag) => { const t = await H.time(); await H.shot(`${String(Math.round(t)).padStart(3, '0')}_${tag}`); lastShot = t; };
  await H.wait(5); await snap('tour'); await H.wait(10); await snap('start'); await H.news(); console.log(await H.tasks()); const s0 = await S(); console.log(s0.keys);
  const buttons = await P.evaluate(() => [...document.querySelectorAll('button.cmd.folk')].map((b) => b.textContent.trim())); console.log('panel', buttons.join(' | '));
  const kinds = buttons.filter((b) => !/Borphukan/.test(b)).map((b) => b.replace(/\d+$/, '')); const at = {};
  if (await H.panel('Borphukan')) { await H.mini(s0.gate[0] - 6.5, s0.gate[1] + 2.5); } await H.look(s0.sites[1].x + 3, s0.sites[1].y + 3);
  for (;;) {
    await H.wait(2.5); const s = await S(); await H.news(); if (s.over) break; n++; try { const ph = s.open ? 'home' : s.first ? 'line' : 'dig'; if (ph !== phase) { phase = ph; since = s.time; console.log(Math.round(s.time), 'phase', ph, await H.tasks()); }
    H.FAST = !(s.time < 125 || s.time < since + 45); if (s.time - lastShot > 28) await snap(phase);
    const behind = [(s.sites[1].x + s.sites[2].x) / 2 + 4.5, (s.sites[1].y + s.sites[2].y) / 2 + 4.5];
    if (phase === 'dig' && s.time < 285 - 22) { for (let k = 0; k < kinds.length; k++) { const plan = PLAN[k % PLAN.length], q = plan.find((q) => !s.sites[q].done); if (q === at[k]) continue; if (await H.panel(kinds[k])) { if (q === undefined) await H.mini(...behind); else await H.mini(s.sites[q].x, s.sites[q].y); at[k] = q; console.log(Math.round(s.time), kinds[k], '->', q === undefined ? 'behind' : 'ring ' + q); if (k === 0 && !stood) { stood = 1; await H.wait(1); await snap('sent'); } } } }
    else if (!s.open) { if (!home || n % 6 === 0) { home = 1; await P.click('#btn-army', { timeout: 3000 }); await H.mini(...behind); if (await H.panel('Borphukan')) await H.mini(s.gate[0] - 6.5, s.gate[1] + 2.5); await H.look(behind[0] - 3, behind[1] - 3); } }
    else { if (n % 3 === 0) { await P.click('#btn-army', { timeout: 3000 }); await H.mini(s.gate[0] + 5, s.gate[1]); const us = await H.units('(e) => e.owner === 0 && !e.def.hero'); if (us.length) { const far = us.sort((a, b) => Math.hypot(b.x - s.gate[0], b.y - s.gate[1]) - Math.hypot(a.x - s.gate[0], a.y - s.gate[1]))[0]; await H.look(far.x, far.y); } if (await H.panel('Borphukan')) await H.mini(s.gate[0] + 5, s.gate[1]); } }
    } catch (e) { console.log('slip', String(e).slice(0, 80)); }
  }
  await H.wait(3); await H.shot('end1'); await P.waitForTimeout(9000); await H.shot('end2'); console.log('OVER', JSON.stringify(await S()).slice(0, 200), await H.tasks()); await H.news(); await H.close();
})();
