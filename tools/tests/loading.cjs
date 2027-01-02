// How much is loaded, and how long it takes, until the start screen can be used and until the first picture of a match.
//   node tools/tests/loading.cjs [mbit=0 (as fast as it goes)] [open|<battle>]      CPU=4 (a processor four times slower) WAIT=0 (seconds somebody looks at the start screen before he begins) AGAIN=1 (and once more, as on a second visit) LIST=1 (the largest files)
// An own little server, which packs text as web servers do. The film at the very beginning is skipped at once. The delay of a slow line: 60 ms, above 20 Mbit 20 ms.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), http = require('http'), zlib = require('zlib'), E = process.env, ROOT = E.AOI || path.join(__dirname, '..', '..'), mbit = +(process.argv[2] || 0), what = process.argv[3] || 'open';
const TYPE = { html: 'text/html', js: 'text/javascript', css: 'text/css', json: 'application/json', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', svg: 'image/svg+xml', mp3: 'audio/mpeg', ogg: 'audio/ogg', mp4: 'video/mp4', webm: 'video/webm', woff2: 'font/woff2' };
const packed = new Map(), server = http.createServer((q, a) => { let f = path.join(ROOT, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (f.endsWith('/')) f += 'index.html';
  fs.readFile(f, (e, b) => { if (e) { a.writeHead(404); a.end(); return; } const x = path.extname(f).slice(1), h = { 'Content-Type': TYPE[x] || 'application/octet-stream', 'Cache-Control': 'max-age=3600', ETag: `"${b.length}-${fs.statSync(f).mtimeMs}"` }; if (q.headers['if-none-match'] === h.ETag) { a.writeHead(304, h); a.end(); return; }
    if (/^(html|js|css|json|svg)$/.test(x)) { if (!packed.has(f)) packed.set(f, zlib.gzipSync(b)); b = packed.get(f); h['Content-Encoding'] = 'gzip'; } h['Content-Length'] = b.length; a.writeHead(200, h); a.end(b); }); });
(async () => {
  await new Promise((k) => server.listen(0, '127.0.0.1', k)); const b = await chromium.launch({ args: ['--mute-audio'] }), c = await b.newContext({ viewport: { width: 1920, height: 1080 } });
  for (let visit = 1; visit <= (E.AGAIN ? 2 : 1); visit++) {
    const p = await c.newPage(); p.setDefaultTimeout(600000); p.on('pageerror', (e) => console.log('ERR', e.stack.slice(0, 300))); const s = await c.newCDPSession(p); await s.send('Network.enable');
    if (mbit) await s.send('Network.emulateNetworkConditions', { offline: false, latency: mbit > 20 ? 20 : 60, downloadThroughput: mbit * 125000, uploadThroughput: mbit * 30000 }); if (E.CPU) await s.send('Emulation.setCPUThrottlingRate', { rate: +E.CPU });
    const got = [], url = new Map(); s.on('Network.responseReceived', (e) => url.set(e.requestId, e.response.url)); s.on('Network.loadingFinished', (e) => got.push([(url.get(e.requestId) || '?').replace(/^https?:\/\/[^/]+\//, '').replace(/\?.*/, ''), e.encodedDataLength]));
    const now = () => ({ files: got.length, mb: +(got.reduce((q, g) => q + g[1], 0) / 1e6).toFixed(1), s: +((Date.now() - t0) / 1000).toFixed(1) }), t0 = Date.now(), out = {}, list = (k) => { if (!E.LIST) return; const d = {}; for (const [f, n] of got) { const g = f.split('/').slice(0, 2).join('/'); d[g] = (d[g] || 0) + n; } console.log(k, Object.entries(d).sort((x, y) => y[1] - x[1]).slice(0, 14).map(([f, n]) => `${f} ${(n / 1e6).toFixed(2)}`).join(', ')); console.log('   ', [...got].sort((x, y) => y[1] - x[1]).slice(0, +E.LIST > 1 ? +E.LIST : 12).map(([f, n]) => `${f} ${(n / 1e6).toFixed(2)}`).join(', ')); };
    await p.goto(`http://127.0.0.1:${server.address().port}/index.html?seed=7`, { waitUntil: 'commit' }); await p.waitForSelector('#btn-start', { state: 'attached' }); out['page'] = now();
    await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled, null, { polling: 50 }); out['start screen'] = now(); list('start screen');
    if (+E.WAIT) { await p.waitForTimeout(1000 * E.WAIT); out[`after ${E.WAIT} s there`] = now(); } const t1 = Date.now();
    if (what === 'open') await p.evaluate(() => document.getElementById('btn-start').click()); else await p.evaluate(async (id) => { const { summon } = await import('./js/campaigns.js'); await summon(id); app.play = id; app.told.add(id); document.getElementById('btn-start').click(); }, what).catch((e) => console.log('battle', e.message));
    await p.waitForFunction(() => app.game && !app.hold && document.getElementById('screen-wait').hidden, null, { polling: 50 }); out['match'] = { ...now(), waited: +((Date.now() - t1) / 1000).toFixed(1) }; list('match');
    console.log(`${mbit || 'free'} Mbit ${what}${E.CPU ? ` processor /${E.CPU}` : ''} visit ${visit}:`, JSON.stringify(out)); await p.close();
  }
  await b.close(); server.close(); process.exit(0);
})().catch((e) => { console.log('FAIL', e.message.slice(0, 500)); process.exit(1); });
