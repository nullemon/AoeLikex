(async () => { const D = await require('./marthanda_lib.cjs')('v4'), p = D.p; await D.enter('varkala');
  const S = () => p.evaluate(() => { const g = app.game, T = g.task, us = g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.owner === 0), c = (l) => l.length ? [Math.round(l.reduce((s, u) => s + u.x, 0) / l.length - 29), Math.round(l.reduce((s, u) => s + u.y, 0) / l.length - 29)] : null; return { t: Math.round(g.time), over: g.over, end: T.end, wave: T.wave, body: T.body, beaten: T.beaten, south: !!T.south, back: !!T.back, blown: !!T.blown, in: T.in, n: us.length, field: c(us.filter((u) => u.type === 'nair' && Math.hypot(u.x - 96.5, u.y - 83.5) > 9)), atPost: us.filter((u) => Math.hypot(u.x - 110, u.y - 42) < 16).length, sel: app.view.selected.size, speed: app.speed }; });
  const speed = (n) => p.evaluate((n) => { app.speed = n; }, n), until = async (t) => { for (;;) { const s = await S(); if (s.t >= t || s.over) return s; await D.wait(250); } };
  let s = await S(); console.log(JSON.stringify(s));
  // 0:05 look where the army is (the ping), by the small map
  await D.go(...(s.field || [40, 70])); await D.shot('army');
  await until(10); await p.click('#btn-army'); await D.wait(300); console.log('army sel', JSON.stringify(await D.sel())); await D.send(67.5, 54.5); await D.shot('sent_home');
  await until(25); s = await S(); await D.go(...(s.field || [67, 55])); await D.shot('march');
  await until(42); s = await S(); await D.go(...(s.field || [67, 55])); await D.shot('half_goes_south');
  // the horsemen and the Dalawa by their buttons, then a box over part of the column
  await D.clr(); await D.wait(250); await p.click('[data-act=folk][data-arg=maravar]'); await D.wait(200); await D.send(81, 15); await D.clr(); await D.wait(250); await p.click('[data-act=folk][data-arg=ramayyan]'); await D.wait(200); await D.send(81, 15);
  await D.go(67.5, 54.5); await D.wait(400); await D.shot('fort_before_box'); await D.drag(1000, 262, 1052, 672); await D.wait(300); console.log('box sel', JSON.stringify(await D.sel())); await D.shot('boxed'); await D.send(81, 15);
  await until(60); await D.go(67.5, 54.5); await D.shot('fort60');
  await until(80); await D.go(81, 13); await D.shot('post80');
  await until(100); await D.shot('post100'); await until(118); await D.shot('post118'); await D.go(67.5, 58); await D.wait(400); await D.shot('fort120');
  await until(135); await speed(3);
  let next = 150, moved = false, home = false, n = 0;
  for (;;) { s = await S(); if (s.over) break;
    if (s.t >= next) { next += 30; const fort = (n++ % 2 === 0); if (fort) await D.go(67.5, 55); else await D.go(81, 15); await D.wait(500); await D.shot((fort ? 'fort' : 'post') + s.t); console.log(JSON.stringify(s)); }
    if (!moved && s.wave >= 3) { moved = true; await speed(1); await D.go(69, 53); await D.wait(400); await D.shot('powder_before'); await D.clr(); await D.wait(250); await p.click('[data-act=folk][data-arg=powderload]'); await D.wait(300); console.log('powder sel', JSON.stringify(await D.sel())); await D.shot('powder_selected'); await D.send(67, 54.5); await D.wait(4000); await D.shot('powder_moving'); await speed(3); }
    if (!home && s.south) { home = true; await speed(1); await D.go(81, 15); await D.wait(500); await D.clr(); await D.wait(300); await p.click('#btn-army'); await D.wait(300); console.log('south sel', JSON.stringify(await D.sel())); await D.go(67.5, 54.5); await D.wait(500); await D.shot('south_selected'); await D.send(67.5, 54.5); await D.wait(1500); await speed(3); }
    await D.wait(400); }
  await D.wait(2500); await D.shot('end'); console.log(JSON.stringify(await S()), 'errors', D.errors);
  console.log(await p.evaluate(() => [...document.querySelectorAll('#screen-over, .over, [id*=over], [id*=end]')].filter((e) => e.offsetParent).map((e) => e.id + ': ' + e.innerText.slice(0, 600)).join('\n---\n')));
  await D.b.close(); })();
