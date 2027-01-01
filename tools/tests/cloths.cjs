// The cloths in the player's colour (js/cloths.js), a layer over a building: in every age, dry and wet, whole, battered and broken; none on a building site or a ruin; on the buttons, in the book of buildings and on the house under the pointer while one chooses a place; and nothing at all changes as long as there is no layer.
// Needs Playwright and the game served:  node tools/tests/cloths.cjs [address, default http://localhost:8123]       OTHER=<address of an untouched copy>: compare with that too, point for point      SHOTS=<folder>/: keep the pictures
// The layers are made here while the test runs and handed to the page in place of files; none of them lies in assets/.
const { chromium } = require('playwright'), zlib = require('zlib'), fs = require('fs'), path = require('path');
const at = process.argv[2] || 'http://localhost:8123', other = process.env.OTHER, shots = process.env.SHOTS; let bad = 0; const ok = (is, what, more = '') => { if (!is) bad++; console.log(is ? 'ok   ' : 'FAULT', what, more); };
const man = JSON.parse(fs.readFileSync(path.join(__dirname, '../../assets/sprites/manifest.json'))), B = man.buildings;

// a small picture: rects are [x, y, w, h], striped in magenta and pale cotton
function png(w, h, rects) {
  const raw = Buffer.alloc((w + 1) * h), chunk = (k, d) => { const b = Buffer.alloc(12 + d.length); b.writeUInt32BE(d.length); b.write(k, 4, 'latin1'); d.copy(b, 8); b.writeUInt32BE(zlib.crc32 ? zlib.crc32(b.subarray(4, 8 + d.length)) : crc(b.subarray(4, 8 + d.length)), 8 + d.length); return b; };
  for (const [x, y, a, b] of rects) for (let j = Math.max(0, y); j < Math.min(h, y + b); j++) for (let i = Math.max(0, x); i < Math.min(w, x + a); i++) raw[j * (w + 1) + 1 + i] = (i - x) % 14 < 10 ? 1 : 2;
  const head = Buffer.alloc(13); head.writeUInt32BE(w); head.writeUInt32BE(h, 4); head[8] = 8; head[9] = 3;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('PLTE', Buffer.from([0, 0, 0, 230, 0, 230, 226, 214, 190])), chunk('tRNS', Buffer.from([0, 255, 255])), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]);
}
function crc(b) { let c = ~0; for (const v of b) { c ^= v; for (let k = 0; k < 8; k++) c = (c >>> 1) ^ (c & 1 ? 0xedb88320 : 0); } return ~c >>> 0; }

const cloths = {}, files = {}, add = (k, m, rects, W, H) => { cloths[k] = { file: 'cloth_' + k + '.png', pixel: 2, ...m }; files['cloth_' + k + '.png'] = png(W, H, rects); };
for (const a of ['', '_a2', '_a3', '_a4']) {
  const b = B['barracks' + a], h = B['house' + a], g = 'gate_x', o = B[g + a], u = B[g + '_open' + a];
  add('barracks' + a, { w: 160, h: 120, ax: 80, ay: 110 }, [[10, 20, 60, 34], [90, 10, 60, 34]], 160, 120); // smaller than the picture of the building: only the foot point is the same
  add('house' + a, { w: h.w, h: h.h, ax: h.ax, ay: h.ay }, [[h.ax - 30, h.ay - 150, 50, 30], [h.ax - 30, h.ay - 60, 50, 24]], h.w, h.h);
  add(g + a, { w: o.w, h: o.h, ax: o.ax, ay: o.ay }, [[o.ax - 90, o.ay - 130, 180, 26]], o.w, o.h); add(g + '_open' + a, { w: u.w, h: u.h, ax: u.ax, ay: u.ay }, [[u.ax - 90, u.ay - 130, 180, 26]], u.w, u.h);
}
{ const f = []; for (let k = 0; k < 3; k++) f.push([k * 90, 0, 90, 60, 45, 70]); add('stable', { per: 3, frames: f }, [[5, 5, 80, 50], [95, 5, 50, 50], [185, 5, 20, 50]], 270, 60); } // three pictures of its own: whole, battered, broken

(async () => {
  const b = await chromium.launch();
  async function page(url, group) {
    const p = await b.newPage({ viewport: { width: 1280, height: 720 } }); p.on('pageerror', (e) => ok(false, 'error', e.stack.slice(0, 300)));
    if (!group) await p.route(/sprites\/manifest\.json/, (r) => r.fulfill({ json: { ...man, cloths: undefined } })); /* without the layers that are in the game by now */ if (group) { await p.route(/sprites\/manifest\.json/, (r) => r.fulfill({ json: { ...man, cloths: group } })); await p.route(/sprites\/cloth_/, (r) => { const f = files[/(cloth_\w+\.png)/.exec(r.request().url())[1]]; return f ? r.fulfill({ body: f, contentType: 'image/png' }) : r.fulfill({ status: 404 }); }); }
    await p.goto(url + '/?seed=7'); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled, null, { timeout: 90000 });
    await p.evaluate(() => { let g = app.game; Object.defineProperty(app, 'game', { configurable: true, get: () => g, set: (v) => { g = v; if (v) v.tick = () => {}; } }); document.getElementById('btn-start').click(); }); // time stands still from the first moment
    await p.waitForFunction(() => app.game && !app.hold, null, { timeout: 90000 });
    await p.evaluate(async () => {
      app.paused = true; /* the ground is painted bit by bit as time allows, never twice in the same steps: here a plain one */ window.requestAnimationFrame = () => 0; const g = app.game, R = app.renderer, W = app.weather, M = g.map; let t = 1e7; performance.now = () => t; R.life = R.folk = null; R.tall = { begin() {}, shadows() {}, upTo() {} }; // no grass in the wind, no beasts
      app.life = app.folk = null; app.savedAt = 1e12; R.drawTerrain = (c, m, l, r, t2, b2) => { c.fillStyle = '#6d7a45'; c.fillRect(l, t2, r - l, b2 - t2); };
      g.revealAll(); g.players[0].visible.fill(1); g.fogVersion++; g.ents = g.ents.filter((e) => e.kind !== 'beast' && e.kind !== 'unit'); g.time = 500; g.damp = 500;
      const home = g.ents.find((e) => e.owner === 0 && e.type === 'town'), free = (i, j, w, h) => { for (let y = j - 1; y <= j + h; y++) for (let x = i - 1; x <= i + w; x++) if (!M.inside(x, y) || M.terrain[M.idx(x, y)] > 1 || M.occ[M.idx(x, y)]) return false; return true; };
      window.T = {}; const put = (k, type, w, h) => { for (let r = 3; r < 24; r++) for (let a = -r; a <= r; a++) for (const [i, j] of [[a, r], [a, -r], [r, a], [-r, a]]) if (free(home.tx + i, home.ty + j, w, h)) { const e = T[k] = g.addBuilding(type, 0, home.tx + i, home.ty + j, true); e.look = 0; e.clean = 0; e.lush = 1; return; } };
      put('barracks', 'barracks', 3, 3); put('house', 'house', 2, 2); put('stable', 'stable', 3, 3); put('gate', 'gate_x', 4, 2); g.ents = [];
      const rnd = (s) => () => (s = (s * 16807) % 2147483647) / 2147483647; const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
      // one picture of the thing in the middle: all points, as the renderer left them
      window.shot = async (k, { age = 1, part = 1, wet = 0, site = 0, ruin = 0, z = 1, place = 0 } = {}) => {
        const e = T[k], c = document.getElementById('view'); g.players[0].age = age; R.effects.length = 0; R.harm = new WeakMap(); R.sites = new WeakMap(); e.hp = e.maxHp * part; e.built = !site; e.progress = site || 1; e.dead = !!ruin; g.ruins.length = 0;
        if (ruin) { g.ruins.push({ type: e.type, x: e.x, y: e.y, size: e.size, w: e.w, h: e.h, owner: 0, look: 0, age, t: 8 }); g.ents = []; } else g.ents = place ? [] : [e]; // it stands alone
        app.view.placing = place ? { type: e.type, tx: e.tx, ty: e.ty, ok: place > 0 } : null; // or is only about to be placed
        Object.assign(W, { cloud: 0, rain: 0, storm: 0, wind: 0, haze: 0, heat: 0, light: 0, flap: 0, drift: 0, pool: 0, run: 0, wet, q: 1 });
        for (let n = 0; n < 60; n++) { // until all of it has come, then four times more, for what is made one in a frame
          R.zoomTo = null; R.cam.zoom = z; R.centerOn(e.x, e.y); t += 1000; Math.random = rnd(77); W.last = n; W.t = 1e4 + n; R.draw(g, app.view, 1, 0); R.town.waves.length = 0; /* here the ages leap to and fro and the clock stands: no slow change from one age to the next (js/town.js) */ const late = [...app.sprites.sheets.values()].some((q) => !q.s && !q.bad); await wait(late ? 60 : 8); if (!late && n > 12) break; }
        t = 9e7 + age * 1e5; Math.random = rnd(77); W.t = 2e4; for (const f of W.films.values()) f.at = 0; R.centerOn(e.x, e.y); R.draw(g, app.view, 1, 0); R.draw(g, app.view, 1, 0);
        const d = c.getContext('2d').getImageData(0, 0, c.width, c.height); return { d: d.data, w: c.width, url: c.toDataURL() };
      };
      // the picture on a button, and the living picture of the book of buildings, at a moment that never moves on
      const { Stage } = await import(new URL('./js/almanacstage.js', location.href)), desk = document.createElement('canvas'); Object.assign(desk.style, { position: 'fixed', left: 0, top: 0, width: '520px', height: '360px', visibility: 'visible' }); document.body.append(desk); const stage = new Stage(app, desk);
      const whole = (c) => ({ d: c.getContext('2d').getImageData(0, 0, c.width, c.height).data, w: c.width, url: c.toDataURL() });
      window.button = async (k, { age = 1, wide = '' } = {}) => { let u; for (let n = 0; n < 40; n++) { u = app.sprites.icon('building', T[k] ? T[k].type : k, 0, age, wide); if (![...app.sprites.sheets.values()].some((q) => !q.s && !q.bad)) break; await wait(60); } u = app.sprites.icon('building', T[k] ? T[k].type : k, 0, age, wide); const i = new Image(); i.src = u; await i.decode(); const c = document.createElement('canvas'); c.width = i.naturalWidth; c.height = i.naturalHeight; c.getContext('2d').drawImage(i, 0, 0); return whole(c); };
      window.leaf = async (k, { age = 1 } = {}) => { const all = (await import(new URL('./js/almanac.js', location.href))), x = all.almanac(all.book('Magadha')).buildings.find((q) => q.type === (T[k] ? T[k].type : k)); for (let n = 0; n < 40; n++) { t = 5e7; stage.on = true; stage.show('buildings', { ...x, from: 1 }, age); stage.t0 = t - 4000; stage.draw(t); await wait(40); if (n > 3 && ![...app.sprites.sheets.values()].some((q) => !q.s && !q.bad)) break; } stage.draw(t); return whole(desk); };
      // in short: one number for the whole picture, and the points of the player's colour in the middle of it
      window.sum = async (k, how) => { if (how.on) app.view.placing = null; const q = await window[how.on || 'shot'](k, how), v = new Uint32Array(q.d.buffer); let h = 2166136261; for (let i = 0; i < v.length; i++) h = Math.imul(h ^ v[i], 16777619) >>> 0; window.LAST = q; return h; };
    });
    return p;
  }
  const dyed = (p) => p.evaluate(() => { const { d, w } = LAST, H = d.length / 4 / w, pl = app.view.placing, on = [109, 122, 69], wash = pl && (pl.ok ? [90, 235, 80, 0.24] : [235, 40, 25, 0.42]); let [r, g, bl] = [1, 3, 5].map((k) => parseInt(window.COLOUR.slice(k, k + 2), 16)); if (pl) [r, g, bl] = [r, g, bl].map((c, k) => (c * (1 - wash[3]) + wash[k] * wash[3]) * 0.88 + on[k] * 0.12); /* washed green or red over the plain ground (js/bits.js, washed) */ let n = 0; for (let y = Math.max(0, H / 2 - 220); y < Math.min(H, H / 2 + 80); y++) for (let x = Math.max(0, w / 2 - 150); x < Math.min(w, w / 2 + 150); x++) { const i = ((y | 0) * w + (x | 0)) * 4; if (Math.hypot(d[i] - r, d[i + 1] - g, d[i + 2] - bl) < 34) n++; } return n; });
  const states = []; for (const age of [1, 2, 3, 4]) for (const k of ['barracks', 'house', 'gate']) for (const [name, part] of [['whole', 1], ['battered', 0.5], ['broken', 0.2]]) for (const wet of part === 1 || age === 3 ? [0, 1] : [0]) states.push([`${k} age ${age} ${name} ${wet ? 'wet' : 'dry'}`, k, { age, part, wet }]);
  for (const [name, part] of [['whole', 1], ['battered', 0.5], ['broken', 0.2]]) states.push(['stable ' + name, 'stable', { part }]);
  const bare = []; for (const age of [1, 3]) for (const k of ['barracks', 'house']) { bare.push([`${k} age ${age} building site`, k, { age, site: 0.7 }]); bare.push([`${k} age ${age} ruin`, k, { age, ruin: 1 }]); }
  const other3 = []; for (const age of [1, 2, 3, 4]) for (const k of ['barracks', 'house', 'gate']) { other3.push([`button: ${k} age ${age}`, k, { on: 'button', age }]); if (k !== 'gate') other3.push([`book: ${k} age ${age}`, k, { on: 'leaf', age }]); other3.push([`place chosen: ${k} age ${age}`, k, { age, place: 1 }]); }
  other3.push(['button: stable', 'stable', { on: 'button' }], ['book: stable', 'stable', { on: 'leaf' }], ['place refused: stable', 'stable', { place: -1 }]);
  const plain3 = [['button: wall', 'wall', { on: 'button' }], ['book: wall', 'wall', { on: 'leaf' }], ['button: farm', 'farm', { on: 'button' }], ['button: the hall across', 'town', { on: 'button', wide: 'wide' }], ['book: archery', 'range', { on: 'leaf' }]];
  const run = async (p, keep, all = [...states, ...bare, ...other3, ...plain3]) => { const out = {}; for (const [name, k, how] of all) { out[name] = [await p.evaluate(([a, b]) => sum(a, b), [k, how]), keep ? await dyed(p) : 0]; if (keep && shots) fs.writeFileSync(shots + keep + '_' + name.replace(/ /g, '_') + '.png', Buffer.from((await p.evaluate(() => LAST.url)).split(',')[1], 'base64')); } return out; };
  const colour = (p) => p.evaluate(async () => { window.COLOUR = (await import('/js/data.js')).PLAYERS[0].color; });
  const p0 = await page(at); await colour(p0); const none = await run(p0, 'none'); // every page goes through the same row of pictures from its beginning: marks on the ground stay from one to the next
  if (other) { const p = await page(other), o = await run(p), diff = Object.keys(none).filter((k) => none[k][0] !== o[k][0]); ok(!diff.length, `without layers: ${Object.keys(o).length} pictures are the same, point for point, as in ${other}`, diff.join('; ')); await p.close(); }
  const e1 = await page(at, { nobody: cloths.house }), q = await run(e1), d1 = Object.keys(none).filter((k) => none[k][0] !== q[k][0]); ok(!d1.length, 'a building without a layer of its own does not change', d1.join('; ')); await e1.close(); await p0.close();
  const p = await page(at, cloths); await colour(p); const w = await run(p, 'cloth');
  for (const [name] of states) { const more = w[name][1] - none[name][1]; ok(w[name][0] !== none[name][0] && (/ (battered|broken)/.test(name) ? true : more > 150 || / wet/.test(name)), name + ': the cloth hangs', `${more} points more in the player's colour`); }
  for (const [name] of bare) ok(w[name][0] === none[name][0], name + ': nothing hangs');
  for (const [name] of other3) ok(w[name][0] !== none[name][0] && w[name][1] - none[name][1] > (/button/.test(name) ? 40 : 150), name + ': the cloth hangs', `${w[name][1] - none[name][1]} points more in the player's colour`);
  for (const [name] of plain3) ok(w[name][0] === none[name][0], name + ': has no layer and does not change');
  ok(w['stable whole'][1] > w['stable battered'][1] && w['stable battered'][1] > w['stable broken'][1], 'a layer with three pictures: whole, battered, broken', ['whole', 'battered', 'broken'].map((k) => w['stable ' + k][1]).join(', '));
  ok(await p.evaluate(() => Object.keys(app.sprites.man.cloths).every((k) => app.sprites.sheets.get(app.sprites.man.cloths[k].file)?.pin)), 'the layers were there before the match');
  const slow = await p.evaluate(async () => { const S = app.sprites, f = S.man.cloths.barracks.file, i = document.createElement('img'); i.dataset.pic = 'building:barracks:0:1'; document.body.append(i); S.sheets.delete(f); S.tinted.clear(); S.icons.clear(); app.ui.fillPics(document.body); const was = i.src; for (let n = 0; n < 50 && i.src === was; n++) await new Promise((ok) => setTimeout(ok, 100)); const is = i.src; S.icons.clear(); return [was.length > 500, is !== was, is === S.icon('building', 'barracks', 0, 1)]; });
  ok(slow.every(Boolean), 'a button drawn before its cloth was there gets it when it comes', slow.join());
  // a file that cannot be had keeps nobody out of a match
  const lost = await page(at, { barracks: { ...cloths.barracks, file: 'cloth_lost.png' } }), [n0, k0, h0] = states[0]; ok((await lost.evaluate(([a, b]) => sum(a, b), [k0, h0])) === none[n0][0], 'a layer that cannot be had: the match begins, the building stands without it');
  await b.close(); console.log(bad ? bad + ' FAULTS' : 'all well'); process.exit(bad ? 1 : 0);
})().catch((e) => { console.log('FAILED', e.stack.slice(0, 600)); process.exit(1); });
