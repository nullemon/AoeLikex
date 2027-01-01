// The camera for the pictures of the Steam page (docs/steam/screenshots-new, docs/steam/moving). It is the film driver of tools/film/gameplay2/film.cjs with its kit.js and river.js, cut down to what a shop page needs.
// True pictures of the running game: nothing is painted in afterwards. The game's own files are not changed; only the copy that this server hands to the browser (the list FILM) leaves out blood and the ring of light round heroes, and the page switches panel, bars, rings, names and pointer off.
//   node shoot.cjs elephants --at 1.2,1.6        pictures at these seconds of the scene: out/elephants_1.2.jpg (--png: without loss)
//   node shoot.cjs m_charge --loop               the pictures of a moving one: out/m_charge/00000.png ...; then  python3 loop.py m_charge
// A scene (elephants.js ...) says: battle or place, age, seconds, before, colours: [ours, theirs] (COLOURS in js/data.js), lay(K); a moving one also loop, fold (seconds melted into the beginning) and fps.
const fs = require('fs'), path = require('path'), http = require('http');
const load = () => { for (const n of ['playwright', 'playwright-core']) for (const at of [__dirname, process.cwd(), ...(process.env.NODE_PATH || '').split(path.delimiter).filter(Boolean).map((d) => path.join(d, '..'))]) try { return require(require.resolve(n, { paths: [at] })); } catch (e) { /* the next place */ } return require('playwright'); };
const args = process.argv.slice(2), name = args[0], opt = {}; for (let i = 1; i < args.length; i++) if (args[i].startsWith('--')) opt[args[i].slice(2)] = args[i + 1] && !args[i + 1].startsWith('--') ? args[++i] : true;
if (!name) { console.log('node shoot.cjs scene [--at S,S] [--loop] [--png] [--gpu] [--out FOLDER]'); process.exit(1); }
const ROOT = path.join(__dirname, '..', '..', '..'), OUT = path.resolve(opt.out || path.join(__dirname, 'out')), FPS = 60, LEAD = 20, KIT = path.join(__dirname, '..', 'gameplay2'), SHOT = require(path.join(__dirname, name + '.js'));
const TYPE = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', svg: 'image/svg+xml', mp3: 'audio/mpeg', woff2: 'font/woff2', mp4: 'video/mp4' };
// What the film shows otherwise than the game. The files on the disk stay as they are: only the copy that this server hands to the browser of the film is changed. A place that is not found any more is named, and filming goes on without that change.
const FILM = {
  '/js/sprites.js': [['if (!pool && open < 4 * shut) continue; // red cloth stays as it is', 'if (!pool && open < 4 * shut) { for (const i of spot) { const L = (from[i] & 255) / 255; to[i] = (0xff000000 | ((30 + 50 * L) << 16) | ((40 + 70 * L) << 8) | (55 + 90 * L)) >>> 0; } continue; }'], // spots between the limbs: earth brown
    ['const cut = pool ? Math.round(deep * 0.32) : 0;', 'for (const i of spot) to[i] = 0; continue; const cut = 0;'], // no blood under the fallen
    ['for (let k = 0; k < n; k++) {\n    if (seen[k] || !bloody(from[k])) continue;', 'for (let k = 0; k < n; k++) { const v = from[k], r = v & 255, g = (v >> 8) & 255, b = (v >> 16) & 255; if (v >>> 24 > 200 && r > 14 && g < 23 && b < 19 && r > 2 * Math.max(g, b)) to[k] = (0xff000000 | (r * 0.42 << 16) | (r * 0.56 << 8) | r * 0.7) >>> 0; }\n  for (let k = 0; k < n; k++) {\n    if (seen[k] || !bloody(from[k])) continue;']], // nor its dark rim in the shadow of the body, too dark for bloody(): dark earth
  '/js/glow.js': [["export const shines = (e) => e.kind === 'unit' && e.def.hero && !e.dead;", 'export const shines = () => false;']], // no golden light round a hero
};
const RIVER = SHOT.river && require(path.join(KIT, 'river.js'))[SHOT.river]; // river: 'deep' in a shot
const forFilm = (at, b) => { const L = [...(FILM[at] || []), ...((RIVER && RIVER.film[at]) || []), ...((SHOT.film || {})[at] || [])]; if (!L.length) return b; let t = b.toString('utf8'); for (const [a, c] of L) { if (!t.includes(a)) console.log('NOT FOUND in', at + ':', a.slice(0, 60)); t = t.replace(a, () => c); } return Buffer.from(t); };
const server = http.createServer((q, a) => {
  const f = path.join(ROOT, decodeURIComponent(new URL(q.url, 'http://x').pathname)), file = /[\\/]$/.test(f) ? path.join(f, 'index.html') : f;
  fs.readFile(file, (e, b) => { if (e) { a.writeHead(404); a.end(); return; } b = forFilm(new URL(q.url, 'http://x').pathname, b); a.writeHead(200, { 'Content-Type': TYPE[path.extname(file).slice(1)] || 'application/octet-stream', 'Content-Length': b.length }); a.end(b); });
});
const T0 = Date.now(), say = (...a) => console.log(Math.round((Date.now() - T0) / 1000) + 's', name, ...a);

(async () => {
  await new Promise((k) => server.listen(0, '127.0.0.1', k));
  const quick = false, stills = !opt.loop, secs = SHOT.loop ? SHOT.loop + SHOT.fold : SHOT.seconds, from = +(opt.from || 0), to = Math.min(secs, +(opt.to || secs)), sound = false;
  const { chromium } = load(), flags = ['--autoplay-policy=no-user-gesture-required']; let b;
  if (opt.gpu) { // the new headless Chrome uses the graphics card; the small one that Playwright brings does not
    for (const channel of ['chrome', 'msedge']) try { b = await chromium.launch({ channel, args: [...flags, '--ignore-gpu-blocklist', '--enable-gpu-rasterization'] }); say('graphics card:', channel); break; } catch (e) { say(channel, 'is not here'); }
  }
  if (!b) b = await chromium.launch({ args: flags });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: opt.loop ? (opt.wide ? 1 : 0.642) : opt.small ? 0.5 : 1 }); p.setDefaultTimeout(400000);
  p.on('console', (m) => { if (/^(no tree|no room|in the water)/.test(m.text())) say(m.text()); }); p.on('pageerror', (e) => console.log('ERR', e.stack.slice(0, 500)));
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
  if (SHOT.colours) await p.evaluate((c) => { window.COLOURS_OF = c; }, SHOT.colours); await p.evaluate(fs.readFileSync(path.join(KIT, 'kit.js'), 'utf8')); await p.evaluate(`(${require('./more.js').toString()})()`);
  if (SHOT.colours) await p.evaluate(() => app.dress(...COLOURS_OF)); if (RIVER) await p.evaluate(`(${RIVER.page.toString()})(${SHOT.wade !== false})`);
  say('laid out:', JSON.stringify(await p.evaluate(`(async()=>{window.BEFORE=${SHOT.before ?? 2};const S=${SHOT.lay.toString()};const r=await S(window.K);await K.ready();return r})()`)));
  if (false) for (let i = 0; i < 160; i++) { if (!(await p.evaluate(() => app.audio.busy + app.audio.queue.length)) && i > 4) break; await p.waitForTimeout(500); }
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
      for (let k = 0; k < (W.rain > 0.03 ? 40 : 4); k++) { if (W.rain > 0.03) step(100); R.draw(app.game, app.view, 1, 0.02); } /* the lamps in the houses need four seconds to be lit (js/hearth.js) */ P.draw = d; app.lastT = performance.now(); K.grade(window.now); Math.random = RA;
    };
    window.take = async (t, q) => { const B = await new Promise((k) => R.canvas.toBlob(k, t, q)); return new Promise((k) => { const r = new FileReader(); r.onload = () => k(r.result.slice(r.result.indexOf(',') + 1)); r.readAsDataURL(B); }); };
  }, [LEAD, FPS]);
  const shot = async (t, q) => Buffer.from(await p.evaluate(([t, q]) => take(t, q), [t, q]), 'base64');
  if (opt.small) await p.evaluate(() => { window.HASTE = 1; }); const PRE = Math.round((SHOT.before ?? 2) * FPS); // so many seconds are played before the first picture: the event is already going on in it
  let i = -PRE; const run = async (n) => { while (i < n) { const m = Math.min(n, i + 60); await p.evaluate(([a, b, F]) => { for (let k = a; k < b; k++) go(k / F, 0); }, [i, m, FPS]); i = m; } };
  const state = () => p.evaluate(() => JSON.stringify({ ...K.count(), crowded: K.crowded().slice(0, 12) }));

  fs.mkdirSync(OUT, { recursive: true });
  if (stills) {
    for (const t of String(opt.at ?? secs).split(',').map(Number)) { const f = Math.round(t * FPS); await run(Math.max(i, f - Math.round((SHOT.roll || 0) * FPS))); while (i < f) { await p.evaluate(([a, b, F]) => { for (let k = a; k < b; k++) go(k / F, k % 4 === 0); }, [i, Math.min(f, i + 24), FPS]); i = Math.min(f, i + 24); } /* roll: so many seconds are also painted, a fall and its smoke begin only when they are seen */ await p.evaluate((s) => { K.at(s); warm(); go(s, 1); }, f / FPS); i++; const file = path.join(OUT, `${name}_${t}.${opt.png ? 'png' : 'jpg'}`); fs.writeFileSync(file, await shot(opt.png ? 'image/png' : 'image/jpeg', 0.95)); say(file, await state()); }
  } else {
    const every = Math.round(FPS / (SHOT.fps || 20)), dir = path.join(OUT, name), n0 = opt.every ? +opt.every : 1; fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true }); await run(0); await p.evaluate(() => { K.at(0); warm(); }); say('the first picture', await state());
    let n = 0; const t1 = Date.now(); for (; i < secs * FPS - 0.5; i++) { const show = i % (every * n0) === 0; await p.evaluate(([s, w]) => go(s, w), [i / FPS, show]); if (show) fs.writeFileSync(path.join(dir, String(n++).padStart(5, '0') + '.png'), await shot('image/png')); }
    say('done', dir, n, 'pictures', ((Date.now() - t1) / n / 1000).toFixed(2) + ' s a picture', await state());
  }
  await b.close(); server.close();
})().catch((e) => { console.log('FAIL', e.message.slice(0, 1500)); process.exit(1); });
