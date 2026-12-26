const lib = require('./lachit_lib.cjs'), dir = (process.env.SHOTS || require('os').tmpdir() + '/hand') + '/i'; require('fs').mkdirSync(dir, { recursive: true });
(async () => {
  const H = await lib.open('Lachit Borphukan', 'Itakhuli', [], process.env.LEVEL || 'Standard', dir), P = H.p; await H.shot('story');
  await H.begin(); const T = () => H.q('() => { const g = app.game, t = g.task; return { time: g.time, dawn: t.dawn, day: t.day, loud: t.loud, open: t.open, fell: t.fell, landed: t.landed, back: t.back, again: t.again, seen: t.seen, cries: t.cries || 0, wet: t.guns.map((G) => G.wet ? 1 : 0), over: g.over, end: t.end } }');
  const inFort = '(e) => app.game.mission.places.inFort(e)', FOOT = [31.3, 34], TOP = [34.6, 33.5], BANK = [30.2, 31.2], READY = [63, 37], LADDER = [47, 35.5], GATE_IN = [43.2, 39], HALL = [39.5, 39.5], WEST_IN = [34.5, 40.8];
  const STAND = [[36.6, 31.9], [39.7, 32.6], [43.4, 35.3], [32.1, 37.8], [31, 44.6], [43.6, 44.9]], ORDER = [0, 1, 4, 2, 3, 5]; let n = 0, lastShot = -99;
  const snap = async (tag) => { const t = await H.time(); await H.shot(`${String(Math.round(t)).padStart(3, '0')}_${tag}`); lastShot = t; };
  await H.wait(4); await snap('tour'); await H.wait(8); await snap('start'); await H.news();
  // the men with the pots: a box round them at Latasil, then the foot of the hill
  const lat = await H.units('(e) => e.band'); await H.look(lat[0].x, lat[0].y); await H.wait(1); console.log('band boxed', await H.box('(e) => e.band')); await snap('band'); await H.look(...FOOT); await H.send(...FOOT); await snap('foot');
  // the army: a box at the camp, then nearer the fort but out of sight
  const army = await H.units('(e) => e.owner === 0 && !e.band'); await H.look(army[0].x, army[0].y + 4); console.log('army boxed', await H.box('(e) => e.owner === 0 && !e.band', 30)); await snap('army'); await H.look(...READY); await H.send(...READY); await H.look(35, 35);
  let phase = 'up', target = null, hid = 0, storm = 0, pressed = 0;
  for (;;) {
    await H.wait(2.5); const t = await T(), tasks = await H.tasks(); await H.news(); if (t.over) break; n++; if (t.time > (+process.env.STOP || 760)) { console.log('STALL', JSON.stringify(await H.q(`() => { const g = app.game, O = 29, P = g.mission.places; return g.ents.filter((e) => e.kind === 'unit' && !e.dead).map((e) => [e.owner, e.type, Math.round(e.x - O), Math.round(e.y - O), e.gar ? 'gar' : '', e.relief || 0, e.fled ? 'fled' : '', e.sleeps ? 'sleeps' : '', e.out || 0, e.order ? e.order.t : '-', e.firm ? 'firm' : '', P.inFort(e) ? 'in' : 'out'].join(' ')); }`))); break; } try { H.FAST = !(t.time < 125 || (t.day && t.time < t.dawn + 50) || (t.landed && t.time < t.landed + 25));
    if (t.time - lastShot > 28) await snap(phase + (t.day ? '_day' : ''));
    const band = await H.units('(e) => e.band'), up = band.filter((u) => u.up > 0), pots = /Pots: (\d+) full, (\d+) empty/.exec(tasks), full = pots ? +pots[1] : 0, looking = /A guard is looking/.test(tasks);
    if (!t.day && !t.loud) {
      const late = t.dawn - t.time < 55;
      phase = 'up'; // empty pots find their own way now: the hand only sends full pots to a gun, and out of the light
      if (phase === 'up') { // those who are up go to a gun together; back when a guard looks
        if (up.length) { await H.look(37, 37); const W = await H.units('(e) => e.owner === 1 && e.watch && !e.sleeps'), safe = (k) => Math.min(99, ...W.map((w) => Math.hypot(w.x - STAND[k][0], w.y - STAND[k][1]))), begun = /In the gun/.test(tasks) && target !== null && !t.wet[target] && safe(target) > 3.4 ? target : undefined, best = ORDER.filter((k) => !t.wet[k] && safe(k) > 4.6).sort((a, b) => safe(b) - safe(a))[0], k = begun ?? best ?? (ORDER.some((k) => !t.wet[k]) ? -1 : undefined); if (k === -1 || (target !== null && target >= 0 && safe(target) < 3.2)) { if (await H.box('(e) => e.band && e.up > 0')) await H.send(TOP[0] + 0.6, TOP[1] + 0.3); target = null; continue; } if (k === undefined || late || (!full && up.length === band.length)) { phase = 'down'; console.log(Math.round(t.time), 'down'); continue; }
          if (looking) { if (await H.box('(e) => e.band && e.up > 0')) await H.send(TOP[0] + 0.5, TOP[1] - 2.6); hid = t.time; target = null; }
          else if (t.time - hid > 5 && (target !== k || n % 4 === 0)) { if (await H.box('(e) => e.band && e.up > 0 && e.pot')) { await H.send(...STAND[k]); target = k; } } }
        
      } else if (phase === 'down') { await H.look(35, 34); if (up.length) { if (await H.box('(e) => e.band && e.up > 0')) await H.send(...TOP); } else phase = late ? 'home' : 'fill'; }
      else if (phase === 'fill') { await H.look(32, 33); if (full < band.length) { if (n % 3 === 0 && await H.box('(e) => e.band && !(e.up > 0)')) await H.send(...BANK); } else { await H.box('(e) => e.band'); await H.send(...FOOT); phase = 'up'; target = null; } }
      else if (phase === 'home') { await H.look(32, 33); if (!pressed && n % 3 === 0) { await H.box('(e) => e.band'); await H.send(BANK[0] - 0.5, BANK[1] - 2); if (await H.act('Wait for the morning')) { pressed = 1; console.log(Math.round(t.time), 'pressed: wait for the morning'); await snap('button'); } } }
      
    } else if (!t.day) { if (!pressed && n % 3 === 0) { await H.look(35, 34); if (up.length && await H.box('(e) => e.band && e.up > 0')) await H.send(...TOP); await H.look(32, 33); if (await H.box('(e) => e.band && !(e.up > 0)')) await H.send(BANK[0] - 0.5, BANK[1] - 2); if (await H.act('Wait for the morning')) pressed = 1; } }
    else { // the day
      if (!storm) { storm = 1; await H.look(...READY); await H.wait(1); await snap('morning'); }
      const back = t.again > t.time && !t.open;
      if (!t.open) { await H.look(55, 37); if (back) { /* they fall back by themselves */ } else if (n % 2 === 0) { if (await H.box('(e) => e.owner === 0 && !e.band && !e.def.hero && !app.game.mission.places.inFort(e)' + (t.time - t.dawn < 14 ? ' && !e.def.projectile' : ''), 30)) await H.send(...LADDER); }
        await H.look(41, 38); if (await H.box('(e) => e.owner === 0 && !e.band && app.game.mission.places.inFort(e)')) await H.send(...GATE_IN); }
      else { const foes = await H.units('(e) => e.owner === 1 && e.gar && !e.fled && !e.sleeps && app.game.mission.places.inFort(e)'), to = foes.length ? [foes.reduce((s, u) => s + u.x, 0) / foes.length, foes.reduce((s, u) => s + u.y, 0) / foes.length] : t.fell ? WEST_IN : HALL;
        await H.look(40, 39); if (n % 2 === 0 && await H.box('(e) => e.owner === 0 && !e.band && !e.def.hero', 30)) await H.send(...to); }
    }
    } catch (e) { console.log('slip', String(e).slice(0, 80)); }
  }
  await H.wait(3); await H.shot('end1'); await P.waitForTimeout(9000); await H.shot('end2'); console.log('OVER', JSON.stringify(await T()), await H.tasks()); await H.news(); await H.close();
})();
