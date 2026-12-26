// node tools/film/glide.cjs <address of the game> <film.mp4> [frames a second, default 60] [seconds, default 14]
// A film of the view itself, to judge whether the picture is solid and moves smoothly: the town and wall of battle_scene2.js (Shahi Age, seed 7), the Maratha army standing before it.
// The view is moved with the game's own controls, by a real pointer and real keys: a slow drag with the right button along the wall, a quick way back with the arrow key,
// the wheel in and out over a joint of the wall, and at the end a slow zoom as the film camera of film.cjs does it (zoom and place set anew for every picture).
// Every picture is exactly 1/fps second of the game's own clock later than the one before, whatever the machine takes for it: 1920x1080, PNG, then H.264 high, crf 16, yuv420p, faststart.
// The pictures go straight into the film and never lie on the disk (840 of them would be 2 GB). FILM_KEEP=<folder> FILM_FROM=<second> FILM_TO=<second>: these are kept as files too, to look closely at a part.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
(async () => {
  const [at, film, fps = 60, secs = 14] = process.argv.slice(2), E = process.env, dir = E.FILM_KEEP, FROM = +(E.FILM_FROM || 0), TO = +(E.FILM_TO || 1e9), [P0, P1] = (E.FILM_PART || '0,1e9').split(',').map(Number); if (dir) fs.mkdirSync(dir, { recursive: true });
  const ff = film && spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', String(fps), '-i', '-', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'medium', '-crf', process.env.FILM_CRF || '15', '-bf', '0', '-maxrate', '60M', '-bufsize', '120M', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', film], { stdio: ['pipe', 'inherit', 'inherit'] });
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.on('pageerror', (e) => console.log('ERR', e.stack.slice(0, 400)));
  await p.addInitScript(() => { try { localStorage.setItem('aoi-muted', '1'); } catch (e) { /* no storage */ } });
  await p.goto(at + '/?seed=7', { timeout: 170000 }); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled, {}, { timeout: 170000 });
  await p.evaluate(() => { app.startAge = 4; document.querySelector('[data-age="4"]')?.click(); document.getElementById('btn-start').click(); });
  await p.waitForFunction(() => app.game && !app.hold && app.sprites.whole, {}, { timeout: 170000 }); await p.waitForTimeout(2500);
  await p.evaluate(fs.readFileSync(path.join(__dirname, 'battle_scene2.js'), 'utf8'));
  await p.evaluate(() => {
    const g = app.game; for (const e of g.ents) if (e.kind === 'unit' && e.owner === 1) { e.x = e.px = 30; e.y = e.py = 60; } // the other army is not wanted here: everything stands
    app.weather.forced = [0.25, 0.2, 0, 0]; app.weather.soaked = { wet: 0, pool: 0, run: 0 }; app.savedAt = 1e12; app.autosave = () => {};
    const r = performance.now.bind(performance); let vt = r(); performance.now = () => vt; window.requestAnimationFrame = () => 0; // the game's clock is ours from here on
    const rnd = ((s) => () => (s = (s * 16807) % 2147483647) / 2147483647)(4711); Math.random = rnd;
    window.next = (ms) => { vt += ms; document.querySelectorAll('.toast').forEach((e) => e.remove()); app.frame(app.lastT + ms); };
    const R = app.renderer; R.zoomTo = null; R.cam.zoom = 1.15; R.centerOn(118, 97); app.lastT = vt;
    window.camera = (u) => { const e = u * u * (3 - 2 * u), w = Math.sin(e * Math.PI); R.zoomTo = null; R.cam.zoom = window.z0 * Math.exp(Math.log(1.55) * w); R.centerOn(window.c0[0] - 2.5 * e, window.c0[1] + 1.5 * e); }; // the film camera: in and out again while it travels
  });
  await p.waitForTimeout(5000); // pictures still on their way
  for (let k = 0; k < 150; k++) await p.evaluate((ms) => window.next(ms), 1000 / 30); // the ground is painted, everybody has found his place
  const N = Math.round(secs * fps), ms = 1000 / fps, T0 = Date.now(); let mx = 1250, my = 470, down = false, key = false, shots = 0; const did = new Set(), once = (k) => !did.has(k) && did.add(k);
  await p.mouse.move(mx, my);
  for (let i = 0; i < N; i++) {
    const t = i / fps;
    if (t >= 0.5 && t < 5) { if (!down) { await p.mouse.down({ button: 'left' }); down = true; } mx -= 1.37 * 60 / fps; my -= 0.61 * 60 / fps; await p.mouse.move(mx, my); } // 90 screen pixels a second, never a whole number of pixels
    else if (down) { await p.mouse.up({ button: 'left' }); down = false; await p.mouse.move(960, 520); }
    if (t >= 5.2 && t < 5.9) { if (!key) { await p.keyboard.down('ArrowLeft'); key = true; } } else if (key) { await p.keyboard.up('ArrowLeft'); key = false; }
    for (const [a, d] of [[6.5, -100], [6.8, -100], [7.1, -100], [7.4, -100], [8.5, 100], [8.8, 100], [9.1, 100], [9.4, 100], [9.7, 100], [10, 100], [10.6, -100], [10.9, -100]]) if (t >= a && once('w' + a)) await p.mouse.wheel(0, d);
    if (t >= 11.5 && once('cam')) await p.evaluate(() => { const R = app.renderer; window.z0 = R.cam.zoom; window.c0 = R.pick(R.vw / 2, (R.vh - (R.padBottom || 0) + (R.padTop || 0)) / 2); });
    await p.evaluate(([ms, u]) => { if (u >= 0) window.camera(Math.min(1, u)); window.next(ms); }, [ms, t >= 11.5 ? (t - 11.5) / Math.max(0.5, secs - 11.6) : -1]);
    if (t >= P1) break;
    if (t < P0) continue; // FILM_PART=<from>,<to> in seconds: only this part becomes a film (a slow machine films in parts, joined afterwards without loss)
    const png = await p.screenshot({ type: 'png' }); if (ff && !ff.stdin.write(png)) await new Promise((go) => ff.stdin.once('drain', go));
    if (dir && t >= FROM && t < TO) fs.writeFileSync(path.join(dir, String(shots++).padStart(5, '0') + '.png'), png);
    if (i % 120 === 0) console.log(i, 'of', N, Math.round((Date.now() - T0) / 1000) + 's');
  }
  await b.close();
  if (ff) { ff.stdin.end(); await new Promise((go) => ff.on('close', go)); console.log('film', film, fs.statSync(film).size); }
})().catch((e) => { console.log('FAIL', e.message.slice(0, 600)); process.exit(1); });
