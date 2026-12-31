// The film driver of the gameplay trailer (docs/next-work-31-gameplay.md). It serves the game from this folder itself, starts it, lays out one scene (shot1.js ... shot8.js)
// and films it with the game's own clock: every picture is exactly 1/60 of a second later than the one before, however long the machine takes for it.
//   node film.cjs shot1                          the whole shot as out/shot1.mp4 (1920x1080, 60 a second, H.264 crf 8) and its sound as out/shot1.wav
//   node film.cjs shot1 --from 1 --to 2.5        only these seconds (out/shot1_1-2.5.mp4); the scene is always played from its beginning, so parts fit together
//   node film.cjs shot1 --stills                 two pictures, the first and the last moment: out/stills/shot1_first.jpg, shot1_last.jpg       --at 0,1.5,3: these moments
//   node film.cjs shot1 --quick                  a small test clip, 480x270, 12 pictures a second: out/quick/shot1.mp4
//   node film.cjs shot1 --events shot1.json      no film, but a list of everything that is heard in it, with time and place (sound.py)
//   --png: PNG files instead of a film (out/shot1/00000.png ...)   --gpu: the graphics card, with the installed Chrome or Edge   --out FOLDER   --crf N   --nosound
// Everything that is no land is switched off here and only here (panel, bars, life bars, rings, names, messages, pointer, hints); no file of the game is changed.
const fs = require('fs'), path = require('path'), http = require('http'), { spawn } = require('child_process');
const load = () => { for (const n of ['playwright', 'playwright-core']) for (const at of [__dirname, process.cwd(), ...(process.env.NODE_PATH || '').split(path.delimiter).filter(Boolean).map((d) => path.join(d, '..'))]) try { return require(require.resolve(n, { paths: [at] })); } catch (e) { /* the next place */ } return require('playwright'); };
const args = process.argv.slice(2), name = args[0], opt = {}; for (let i = 1; i < args.length; i++) if (args[i].startsWith('--')) opt[args[i].slice(2)] = args[i + 1] && !args[i + 1].startsWith('--') ? args[++i] : true;
if (!name) { console.log('node film.cjs shot1 [--stills | --quick | --from S --to S] [--at S,S] [--png] [--gpu] [--out FOLDER] [--crf N] [--nosound]'); process.exit(1); }
const ROOT = path.join(__dirname, '..', '..', '..'), OUT = path.resolve(opt.out || path.join(__dirname, 'out')), FPS = 60, LEAD = 20, SHOT = require(path.join(__dirname, name + '.js'));
const TYPE = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', svg: 'image/svg+xml', mp3: 'audio/mpeg', woff2: 'font/woff2', mp4: 'video/mp4' };
// What the film shows otherwise than the game. The files on the disk stay as they are: only the copy that this server hands to the browser of the film is changed. A place that is not found any more is named, and filming goes on without that change.
const FILM = {
  '/js/sprites.js': [["coat = file === 'spearman.png'", "coat = file.startsWith('spearman')"], /* his new walk has a sheet of its own: its coat is dyed as well */ ['if (!pool && open < 4 * shut) continue; // red cloth stays as it is', 'if (!pool && open < 4 * shut) { for (const i of spot) { const L = (from[i] & 255) / 255; to[i] = (0xff000000 | ((30 + 50 * L) << 16) | ((40 + 70 * L) << 8) | (55 + 90 * L)) >>> 0; } continue; }'], // spots between the limbs: earth brown
    ['const cut = pool ? Math.round(deep * 0.32) : 0;', 'for (const i of spot) to[i] = 0; continue; const cut = 0;'], // no blood under the fallen
    ['for (let k = 0; k < n; k++) {\n    if (seen[k] || !bloody(from[k])) continue;', 'for (let k = 0; k < n; k++) { const v = from[k], r = v & 255, g = (v >> 8) & 255, b = (v >> 16) & 255; if (v >>> 24 > 200 && r > 14 && g < 23 && b < 19 && r > 2 * Math.max(g, b)) to[k] = (0xff000000 | (r * 0.42 << 16) | (r * 0.56 << 8) | r * 0.7) >>> 0; }\n  for (let k = 0; k < n; k++) {\n    if (seen[k] || !bloody(from[k])) continue;']], // nor its dark rim in the shadow of the body, too dark for bloody(): dark earth
  '/js/glow.js': [["export const shines = (e) => e.kind === 'unit' && e.def.hero && !e.dead;", 'export const shines = () => false;']], // no golden light round a hero
  '/js/weather.js': [['Math.min(1000, 90 + R.vw * R.vh / 1150)', '2700'], ['if (on(x, y) > 2 || on(x - 3, y - 12) > 2 || on(x - 6, y - 24) > 2) continue;', ''], ['size = clamp(1 / z, 0.7, 1.3)', 'size = 0.95']], // the monsoon seen from high above: more and longer drops, also in front of the people
  '/js/boatview.js': [["const isFurled = (U, e) => e.anim === 'idle'", "const isFurled = (U, e) => false && e.anim === 'idle'"], // the sails stay set, also of a boat that lies still or shoots
    ['const pic = (type, dir) => S.unitFrame(type, e.owner, dir, e.anim, e.animT,', "const sets = e.anim === 'idle' || (e.anim === 'attack' && ((e.def.art || e.type) === 'galbat' || e.animT > 0.5)), pic = (type, dir) => S.unitFrame(type, e.owner, dir, sets ? 'walk' : e.anim, sets || e.anim === 'walk' ? game.time + (e.id % 7) * 0.13 : e.animT,"]],
};
const RIVER = SHOT.river && require(path.join(__dirname, 'river.js'))[SHOT.river]; // river: 'deep' in a shot
const forFilm = (at, b) => { const L = [...(FILM[at] || []), ...((RIVER && RIVER.film[at]) || []), ...((SHOT.film || {})[at] || [])]; if (!L.length) return b; let t = b.toString('utf8'); for (const [a, c] of L) { if (!t.includes(a)) console.log('NOT FOUND in', at + ':', a.slice(0, 60)); t = t.replace(a, () => c); } return Buffer.from(t); };
const server = http.createServer((q, a) => {
  const f = path.join(ROOT, decodeURIComponent(new URL(q.url, 'http://x').pathname)), file = /[\\/]$/.test(f) ? path.join(f, 'index.html') : f;
  fs.readFile(file, (e, b) => { if (e) { a.writeHead(404); a.end(); return; } b = forFilm(new URL(q.url, 'http://x').pathname, b); a.writeHead(200, { 'Content-Type': TYPE[path.extname(file).slice(1)] || 'application/octet-stream', 'Content-Length': b.length }); a.end(b); });
});
const T0 = Date.now(), say = (...a) => console.log(Math.round((Date.now() - T0) / 1000) + 's', name, ...a);

(async () => {
  await new Promise((k) => server.listen(0, '127.0.0.1', k));
  const quick = !!opt.quick, stills = !!(opt.stills || opt.at), secs = SHOT.seconds, from = +(opt.from || 0), to = Math.min(secs, +(opt.to || secs)), sound = !quick && !stills && !opt.nosound && !(to < secs);
  const { chromium } = load(), flags = ['--autoplay-policy=no-user-gesture-required']; let b;
  if (opt.gpu) { // the new headless Chrome uses the graphics card; the small one that Playwright brings does not
    for (const channel of ['chrome', 'msedge']) try { b = await chromium.launch({ channel, args: [...flags, '--ignore-gpu-blocklist', '--enable-gpu-rasterization'] }); say('graphics card:', channel); break; } catch (e) { say(channel, 'is not here'); }
  }
  if (!b) b = await chromium.launch({ args: flags });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: quick || opt.small || opt.events ? 0.25 : 1 }); p.setDefaultTimeout(400000);
  p.on('pageerror', (e) => console.log('ERR', e.stack.slice(0, 500)));
  await p.addInitScript(([len]) => {
    const mk = (s) => () => (s = (s * 16807) % 2147483647) / 2147483647; window.mk = mk; window.RB = mk(99); Math.random = window.RB; // chance is the same every time: a shot filmed twice is the same film
    const O = new OfflineAudioContext(2, len * 44100, 44100); window.SOUND = O; window.SOUND_T = 0;
    const f = new Proxy(O, { get(t, k) {
      if (k === 'currentTime') return window.SOUND_T; if (k === 'state') return 'running'; if (k === 'resume' || k === 'suspend' || k === 'close') return async () => {};
      if (k === 'createBufferSource' || k === 'createOscillator') return () => { const n = t[k](), s = n.start.bind(n), e = n.stop.bind(n); n.start = (w, ...r) => s(Math.max(w || 0, window.SOUND_T), ...r); n.stop = (w) => { try { e(Math.max(w || 0, window.SOUND_T)); } catch (x) { /* never begun */ } }; return n; };
      const v = t[k]; return typeof v === 'function' ? v.bind(t) : v;
    }, set(t, k, v) { t[k] = v; return true; } });
    window.AudioContext = window.webkitAudioContext = function () { return f; };
    try { localStorage.setItem('aoi-muted', '0'); } catch (e) { /* no storage */ }
  }, [LEAD + Math.ceil(secs) + 3]);

  // ?draw=old: the game draws every picture anew at its true size, also while the view comes nearer (otherwise it would enlarge one sheet, which is quicker and softer)
  await p.goto(`http://127.0.0.1:${server.address().port}/index.html?draw=old&seed=${SHOT.seed || 7}${SHOT.place ? '&land=' + SHOT.place : ''}`);
  await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled);
  if (SHOT.battle) await p.evaluate(async (L) => { const m = await import('/js/campaigns.js'); await m.summon(L); m.MISSIONS[L].village = undefined; }, SHOT.battle);
  await p.evaluate(([A, L]) => {
    if (L) { app.play = L; app.told.add(L); } else { app.startAge = A; document.querySelector('[data-age="' + A + '"]')?.click(); }
    document.getElementById('btn-start').click();
  }, [SHOT.age || 4, SHOT.battle || null]);
  await p.waitForFunction(() => app.game && !app.hold && app.weather.cells && app.weather.pools && app.sprites.whole); await p.waitForTimeout(2000); say('the land stands');
  await p.evaluate(() => { // from here on the clock is ours, and only the land is drawn
    let vt = performance.now(); performance.now = () => vt; window.step = (ms) => { vt += ms; }; window.requestAnimationFrame = () => 0;
    app.weather.pace = () => { app.weather.last = (app.weather.last || 0) + 1; app.weather.q = 1; }; app.weather.ms = 60; app.autosave = () => {}; app.savedAt = 1e12; app.music.update = () => {}; app.ui.update = () => {}; app.finish = () => {}; app.greet = null;
    const R = app.renderer, no = () => {}; R.padTop = R.padBottom = 0; for (const k of ['bar', 'ring', 'mark', 'goal', 'sign', 'reach', 'trail', 'frame', 'dot']) if (R.bits[k]) R.bits[k] = no; R.placeNames = R.word = R.drawMinimap = R.ping = R.ring = no; R.behind.draw = no; R.miniRows = no;
    app.view.selected.clear(); app.view.hover = null; R.judge = no; R.glideZoom = R.travel = no;
    window.RA = mk(4711); Math.random = window.RA;
  });
  await p.evaluate(fs.readFileSync(path.join(__dirname, 'kit.js'), 'utf8'));
  if (RIVER) await p.evaluate(`(${RIVER.page.toString()})(${SHOT.wade !== false})`);
  say('laid out:', JSON.stringify(await p.evaluate(`(async()=>{window.BEFORE=${SHOT.before ?? 2};const S=${SHOT.lay.toString()};const r=await S(window.K);await K.ready();return r})()`)));
  if (sound) for (let i = 0; i < 160; i++) { if (!(await p.evaluate(() => app.audio.busy + app.audio.queue.length)) && i > 4) break; await p.waitForTimeout(500); }
  await p.evaluate(([L, F]) => {
    window.SOUND_T = L; app.lastT = performance.now(); app.acc = 0; const R = app.renderer, draw = R.draw;
    window.go = (sec, show) => { // one sixtieth of a second
      const ms = 1000 / F; step(ms); window.SOUND_T = L + sec; Math.random = RA; K.at(sec);
      R.draw = show ? function (...a) { Math.random = RB; draw.apply(this, a); K.grade(sec); Math.random = RA; } : () => {}; app.frame(app.lastT + ms); R.draw = draw; Math.random = RB;
    };
    { // every piece of ground in sight is painted in full before a picture is taken, not a little in each picture
      const D = R.drawTerrain, x = document.createElement('canvas').getContext('2d'); x.canvas.width = x.canvas.height = 8; const C = 8, HWc = C * 32, HHc = C * 16;
      R.drawTerrain = function (c, map, l, r, t, b, dt) {
        if (this.chunkMap === map) for (let n = 0; n < 160; n++) {
          const fine = Math.max(this.k, this.dpr * (this.zoomTo || 0)) > 1.01, S = fine ? this.chunks : this.lows; let miss = false; const N = map.size;
          for (let cj = 0; cj * C < N && !miss; cj++) for (let ci = 0; ci * C < N; ci++) { const cx = (ci - cj) * HWc, cy = (ci + cj) * HHc; if (cx + HWc < l || cx - HWc > r || cy + HHc * 2 < t || cy > b) continue; const q = S.get(cj * 64 + ci); if ((!q || q.old) && !(this.beyond && this.beyond.has(cj * 64 + ci))) { miss = true; break; } }
          if (!miss) break; this.job = null; D.call(this, x, map, l, r, t, b, 0);
        }
        D.call(this, c, map, l, r, t, b, dt);
      };
    }
    window.warm = () => { // rain, puddles and pictures are all there before the first picture
      const W = app.weather, P = W.pools; Math.random = RB; for (let k = 0; k < (window.HASTE ? 6 : W.rain > 0.03 ? 80 : 30); k++) R.draw(app.game, app.view, 1, 0.03);
      const d = P.draw, x = document.createElement('canvas').getContext('2d'); x.canvas.width = x.canvas.height = 8; P.draw = function (c, ...a) { d.call(this, c, ...a); for (let k = 0; k < 400; k++) { d.call(this, x, ...a); if (!this.work && [...this.pieces.values()].every((q) => q.c && !q.old)) break; } };
      for (let k = 0; k < 4; k++) R.draw(app.game, app.view, 1, 0.02); P.draw = d; K.grade(window.now); Math.random = RA;
    };
    window.take = async (t, q) => { const B = await new Promise((k) => R.canvas.toBlob(k, t, q)); return new Promise((k) => { const r = new FileReader(); r.onload = () => k(r.result.slice(r.result.indexOf(',') + 1)); r.readAsDataURL(B); }); };
  }, [LEAD, FPS]);
  const shot = async (t, q) => Buffer.from(await p.evaluate(([t, q]) => take(t, q), [t, q]), 'base64');
  if (opt.small) await p.evaluate(() => { window.HASTE = 1; }); const PRE = Math.round((SHOT.before ?? 2) * FPS); // so many seconds are played before the first picture: the event is already going on in it
  let i = -PRE; const run = async (n) => { while (i < n) { const m = Math.min(n, i + 60); await p.evaluate(([a, b, F]) => { for (let k = a; k < b; k++) go(k / F, 0); }, [i, m, FPS]); i = m; } };
  const state = () => p.evaluate(() => JSON.stringify(K.count()));

  if (opt.events) { // no film: when and where something is heard, for sound.py. [second, what, place across the picture 0..1, place down it 0..1, height of a man in the picture, more]
    await p.evaluate(() => { const g = app.game, R = app.renderer, A = app.audio, E = (window.EV = []), n = (v) => +v.toFixed(3), on = (what, x, y, ...more) => { const q = x === undefined || x === null ? [960, 540] : R.project(x, y); E.push([n(window.now), what, n(q[0] / 1920), n(q[1] / 1080), n(R.sprites.unitTop('swordsman') * R.cam.zoom / 1080), ...more]); };
      const play = A.play.bind(A); A.play = (k, x, y, soft, take) => { on('snd:' + k, x, y, n(soft ?? 1)); return play(k, x, y, soft, take); }; const kill = g.kill.bind(g); g.kill = (e, ...r) => { const dead = e.dead, v = kill(e, ...r); if (!dead) on('kill:' + (e.type || e.kind), e.x, e.y, e.kind, e.def && e.def.cls); return v; };
      const was = new Map(), PACE = 4.5, ELE = 8.1; window.feet = () => { const M = g.map; for (const e of g.ents) if (e.kind === 'unit' && !e.dead && e.anim === 'walk') { const c = e.def.cls, wet = M.terrain[M.idx(Math.floor(e.x), Math.floor(e.y))] >= 2 && !(M.deck && M.deck[M.idx(Math.floor(e.x), Math.floor(e.y))]) ? 1 : 0; let f; if (c === 'cav' || c === 'elephant') { const q = R.gaits.get(e); if (!q) continue; f = Math.floor(q.d * (c === 'cav' ? PACE : ELE) + ((e.id * 0.618) % 1) * 8) % 8; } else { const s = R.sprites.steps.get(e); if (!s) continue; f = Math.floor(s.at * 2); } if (was.get(e) !== f) { was.set(e, f); const q = R.project(e.x, e.y); if (q[0] > -400 && q[0] < 2320 && q[1] > -250 && q[1] < 1450) on('foot:' + (c === 'cav' || c === 'elephant' ? c : 'man'), e.x, e.y, f, wet, e.type, e.owner, e.id); } } }; });
    await run(0); await p.evaluate((s) => { K.at(s); warm(); }, 0); const n = Math.round(secs * FPS); for (; i < n; i += 30) await p.evaluate(([a, b, F]) => { for (let k = a; k < b; k++) { go(k / F, 1); feet(); } }, [i, Math.min(n, i + 30), FPS]);
    fs.writeFileSync(opt.events, JSON.stringify({ shot: name, contact: await p.evaluate(() => K.contact || null), events: await p.evaluate(() => EV) })); say('events', opt.events, await state());
  } else if (stills) {
    const dir = path.join(OUT, 'stills'); fs.mkdirSync(dir, { recursive: true });
    const at = opt.at ? String(opt.at).split(',').map(Number) : [0, secs - 1 / FPS], names = opt.at ? at.map((s) => `${name}_at${s}`) : [`${name}_first`, `${name}_last`];
    for (let n = 0; n < at.length; n++) { const f = Math.round(at[n] * FPS); await run(f); await p.evaluate((s) => { K.at(s); warm(); go(s, 1); }, f / FPS); i++; const file = path.join(dir, names[n] + '.jpg'); fs.writeFileSync(file, await shot('image/jpeg', 0.92)); say(file, await state()); }
  } else {
    const every = quick ? 5 : 1, a = Math.round(from * FPS), z = Math.round(to * FPS), part = a > 0 || to < secs ? `_${from}-${to}` : '', dir = quick ? path.join(OUT, 'quick') : opt.png ? path.join(OUT, name + part) : OUT; fs.mkdirSync(dir, { recursive: true });
    const film = path.join(dir, name + part + '.mp4'), half = path.join(dir, name + part + '.part.mp4');
    const ff = !opt.png && spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', String(FPS / every), '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709', '-c:v', 'libx264', '-profile:v', 'high', '-preset', quick ? 'veryfast' : 'medium', '-crf', String(quick ? 20 : opt.crf || 8), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', half], { stdio: ['pipe', 'inherit', 'inherit'] });
    await run(a); await p.evaluate((s) => { K.at(s); warm(); }, a / FPS); say('the first picture', await state()); const t1 = Date.now(); let n = 0;
    for (; i < z; i++) {
      const show = (i - a) % every === 0; await p.evaluate(([s, w]) => go(s, w), [i / FPS, show]); if (!show) continue;
      const png = await shot('image/png'); if (opt.png) fs.writeFileSync(path.join(dir, String(i).padStart(5, '0') + '.png'), png); else if (!ff.stdin.write(png)) await new Promise((k) => ff.stdin.once('drain', k));
      if (++n % 60 === 0) say(i, 'of', z, ((Date.now() - t1) / n / 1000).toFixed(2) + ' s a picture', await state());
    }
    if (ff) { ff.stdin.end(); await new Promise((k) => ff.on('close', k)); fs.renameSync(half, film); }
    say('done', opt.png ? dir : film, n, 'pictures', ((Date.now() - t1) / n / 1000).toFixed(2) + ' s a picture', await state());
    if (sound) { // the game's own sounds of the whole shot
      const s = Buffer.from(await p.evaluate(async ([L, n]) => { const q = await SOUND.startRendering(), x = q.getChannelData(0), y = q.getChannelData(1), a = L * 44100, o = new Int16Array(Math.round(n * 44100) * 2), c = (v) => Math.max(-1, Math.min(1, v)) * 32767; for (let i = 0; i < o.length / 2; i++) { o[2 * i] = c(x[a + i]); o[2 * i + 1] = c(y[a + i]); } const u = new Uint8Array(o.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); }, [LEAD, secs]), 'base64');
      const h = Buffer.alloc(44); h.write('RIFF'); h.writeUInt32LE(36 + s.length, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(2, 22); h.writeUInt32LE(44100, 24); h.writeUInt32LE(176400, 28); h.writeUInt16LE(4, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(s.length, 40);
      fs.writeFileSync(path.join(OUT, name + '.wav'), Buffer.concat([h, s])); say('sound', path.join(OUT, name + '.wav'));
    }
  }
  await b.close(); server.close();
})().catch((e) => { console.log('FAIL', e.message.slice(0, 1500)); process.exit(1); });
