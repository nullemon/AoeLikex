// Five great machines, of both sides, in one battle among an ordinary army: how much room their pictures take, how long a picture of the game takes, how long the game stops when the first one appears; and is a machine ever not to be seen?
// Needs Playwright and the game served:  node tools/tests/greatsheets.cjs [address, default http://localhost:8123]
//   SHEETS=<folder>: with stonethrower/ and mahashila/ as the laptop delivers them (branch claude/laptop-reports, new/). Without it the test draws sheets of the same size and the same entries itself; none of them lies in assets/.
//   SHOTS=<folder>/: keep pictures.  MEASURE=1: only the numbers, nothing is judged (for an older version of the game).  SECONDS=<n>: how long the battle is watched (12)
// The headless browser has no graphics card: the times are those of the processor alone and depend on what else it is doing. The room and what is seen do not.
const { chromium } = require('playwright'), zlib = require('zlib'), fs = require('fs'), path = require('path');
const at = process.argv[2] || 'http://localhost:8123', from = process.env.SHEETS, shots = process.env.SHOTS, only = !!process.env.MEASURE, secs = +process.env.SECONDS || 12;
let bad = 0; const ok = (is, what, more = '') => { if (!is && !only) bad++; console.log(is ? 'ok   ' : only ? 'NOTE ' : 'FAULT', what, more); };
const man = JSON.parse(fs.readFileSync(path.join(__dirname, '../../assets/sprites/manifest.json'))), files = {};

// ---- sheets of our own, as large as the real ones: eight directions, each frame about 420 by 400 points, 256 colours, grainy (so that the browser has as much to unpack)
function crc(b) { let c = ~0; for (const v of b) { c ^= v; for (let k = 0; k < 8; k++) c = (c >>> 1) ^ (c & 1 ? 0xedb88320 : 0); } return ~c >>> 0; }
function made(name, hit, back, times) {
  const F = 1 + 8 + hit + back, frames = [], names = [], W = 2048, cw = 420, ch = 390, perRow = 4, rows = 10, all = 8 * F, pal = Buffer.alloc(768), seed = name.length; let r = seed * 7919 + 1;
  for (let k = 0; k < 256; k++) { const L = 40 + (k % 64) * 2; pal.set(k > 247 ? [230 - (k - 248) * 12, 0, 230 - (k - 248) * 12] : [L + 50, L + 20, L * 0.7], k * 3); } const clear = Buffer.alloc(256, 255); clear[0] = 0;
  const parts = Math.ceil(all / (perRow * rows));
  for (let n = 0; n < parts; n++) {
    const mine = Math.min(perRow * rows, all - n * perRow * rows), H = Math.ceil(mine / perRow) * ch, raw = Buffer.alloc((W + 1) * H), dots = Buffer.alloc(W * H);
    for (let f = 0; f < mine; f++) {
      const x0 = (f % perRow) * cw, y0 = Math.floor(f / perRow) * ch, no = n * perRow * rows + f, d = Math.floor(no / F), k = no % F, lean = Math.cos(d * Math.PI / 4), arm = k < 9 ? 0 : k < 9 + hit ? (k - 9) / hit : 1 - (k - 9 - hit) / back;
      frames.push([x0, y0, cw, ch, 200, 300, n]);
      for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) {
        const u = i - 200, v = j - 300, body = v > -70 && v < 40 && Math.abs(u) < 150 - Math.abs(v + 15) * 0.4, wheel = Math.hypot(Math.abs(u) - 100, v - 30) < 34, beam = v <= -70 && v > -100 - 180 * arm && Math.abs(u - lean * (v + 70) * 0.3) < 16, flag = v < -90 && v > -140 && u > 60 && u < 110;
        if (!body && !wheel && !beam && !flag && !(v > -80 && v <= -70 && Math.abs(u) < 60)) continue; r = (r * 1103515245 + 12345) >>> 0; dots[(y0 + j) * W + x0 + i] = flag ? 248 + (r >>> 28) % 8 : 1 + ((wheel ? 10 : 60) + (r >>> 24) % 90 + ((k * 7) % 40)) % 246;
      }
    }
    for (let y = 0; y < H; y++) { const o = y * (W + 1); raw[o] = 2; for (let x = 0; x < W; x++) raw[o + 1 + x] = dots[y * W + x] - (y ? dots[(y - 1) * W + x] : 0); }
    const chunk = (k, d) => { const b = Buffer.alloc(12 + d.length); b.writeUInt32BE(d.length); b.write(k, 4, 'latin1'); d.copy(b, 8); b.writeUInt32BE((zlib.crc32 || crc)(b.subarray(4, 8 + d.length)), 8 + d.length); return b; }, head = Buffer.alloc(13); head.writeUInt32BE(W); head.writeUInt32BE(H, 4); head[8] = 8; head[9] = 3;
    names.push(name + (n ? '_' + (n + 1) : '') + '.png'); files[names[n]] = { b: Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('PLTE', pal), chunk('tRNS', clear), chunk('IDAT', zlib.deflateSync(raw, { level: 3 })), chunk('IEND', Buffer.alloc(0))]), px: W * H };
  }
  return { file: names[0], pixel: 2, dirs: [0, 1, 2, 3, 4, 5, 6, 7], anims: { idle: [0, 1], walk: [1, 8], attack: [9, hit], wind: [9 + hit, back] }, top: 137.5, frames, times, files: names };
}
for (const [k, hit, times] of [['stonethrower', 10, { attack: 0.8, wind: 5.2 }], ['mahashila', 8, { attack: 1.28, wind: 4.6 }]]) {
  if (!from) { man.units[k] = made(k, hit, 8, times); continue; }
  man.units[k] = JSON.parse(fs.readFileSync(path.join(from, k, k + '.json'))).entry; for (const f of man.units[k].files) { const b = fs.readFileSync(path.join(from, k, f)); files[f] = { b, px: b.readUInt32BE(16) * b.readUInt32BE(20) }; }
}
const RGBA = Object.values(files).reduce((a, f) => a + f.px * 4, 0) / 1e6;

(async () => {
  const b = await chromium.launch({ args: ['--mute-audio'] }), p = await b.newPage({ viewport: { width: 1280, height: 720 } }); p.on('pageerror', (e) => ok(false, 'error', e.stack.slice(0, 300)));
  let slow = 0; await p.route(/sprites\/manifest\.json/, (r) => r.fulfill({ json: man }));
  await p.route(/sprites\/(stonethrower|mahashila)[_\d]*\.png/, async (r) => { const f = files[/(\w+\.png)/.exec(r.request().url())[1]]; if (slow) await new Promise((ok) => setTimeout(ok, slow)); return f ? r.fulfill({ body: f.b, contentType: 'image/png', headers: { 'cache-control': 'no-store' } }) : r.fulfill({ status: 404 }); });
  await p.goto(at + '/?seed=7'); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled, null, { timeout: 90000 });
  await p.evaluate(() => { app.startAge = 4; document.querySelector('[data-age="4"]')?.click(); document.getElementById('btn-start').click(); }); await p.waitForFunction(() => app.game && !app.hold && app.sprites.whole, null, { timeout: 170000 });
  console.log(`${Object.keys(files).length} sheets ${from ? 'of the laptop' : 'made for the test'}; unpacked by the browser itself, four bytes a point, they would take ${RGBA.toFixed(0)} MB`);
  // an ordinary army on open ground, fifty on each side; nobody dies, so that every run shows the same crowd
  await p.evaluate(() => {
    const g = app.game, M = g.map, R = app.renderer, S = app.sprites; app.ai = null; app.savedAt = 1e12; app.audio.ctx?.suspend(); app.story.play = () => Promise.resolve(false); g.revealAll(); g.players[0].visible.fill(1); g.players[0].explored?.fill(1); g.fogVersion++; g.updateFog = () => {};
    let spot = null, best = -1; const c = M.size / 2; for (let j = 16; j < M.size - 16; j += 2) for (let i = 16; i < M.size - 16; i += 2) { let n = 0; for (let y = -7; y <= 7; y++) for (let x = -9; x <= 9; x++) { const q = M.idx(i + x, j + y); if (M.terrain[q] < 2 && !M.occ[q]) n++; } n -= Math.hypot(i - c, j - c) * 0.1; if (n > best) { best = n; spot = [i, j]; } }
    for (const e of g.ents) if (e.kind === 'unit' || e.kind === 'beast') { e.x = e.px = 3; e.y = e.py = 3; } window.SPOT = spot; window.MEN = []; window.GREAT = [];
    const put = (t, o, x, y) => { const u = g.addUnit(t, o, spot[0] + x, spot[1] + y); if (u) { u.hp = u.maxHp = 1e6; MEN.push(u); } return u; }; window.put = put;
    for (const o of [0, 1]) for (let k = 0; k < 50; k++) put(['spearman', 'archer', 'swordsman', 'horseman', 'elephant'][k % 10 === 9 ? 4 : k % 4], o, (o ? 1 : -1) * (1.5 + (k % 5) * 0.9), (Math.floor(k / 5) - 4.5) * 0.9);
    for (const u of MEN) if (u.def.cls !== 'gun') g.cmdMove([u], spot[0], u.y, true);
    R.zoomTo = null; R.cam.zoom = 1; R.centerOn(...spot); window.T = []; window.LONG = []; window.GAPS = []; new PerformanceObserver((l) => { for (const e of l.getEntries()) LONG.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ entryTypes: ['longtask'] });
    const draw = R.draw.bind(R); let last = 0; R.draw = (...a) => { const t = performance.now(); if (last) GAPS.push(t - last); last = t; draw(...a); T.push(performance.now() - t); MADE += S.spent || 0; peak(); }; window.MADE = 0;
    // the most room that the pictures took at any time; and whoever was drawn without a picture
    window.TOP = [0, 0, 0]; let n = 0; const peak = () => { if (n++ % 15) return; const k = S.kept(); TOP = TOP.map((v, i) => Math.max(v, k[i])); };
    window.GONE = {}; window.ASKED = {}; const blit = R.blit.bind(R), frame = S.unitFrame.bind(S); S.unitFrame = (type, ...a) => { if (a[5]?.def?.lob) ASKED[type] = (ASKED[type] || 0) + 1; return frame(type, ...a); };
    R.blit = (ctx, f, x, y) => { if (!f || !f.img) { const u = GREAT.find((e) => e.sx === x && e.sy === y); if (u) GONE[u.type] = (GONE[u.type] || 0) + 1; } blit(ctx, f, x, y); };
    window.clean = () => { T.length = LONG.length = GAPS.length = 0; MADE = 0; GONE = {}; ASKED = {}; TOP = [0, 0, 0]; }; window.numbers = () => { const s = (l) => [...l].sort((x, y) => x - y), q = s(T), h = s(GAPS), r = (v) => Math.round(v * 10) / 10; return { pictures: q.length, median: r(q[q.length >> 1]), p95: r(q[Math.floor(q.length * 0.95)]), worst: r(q.at(-1)), gap: r(h[h.length >> 1]), gapWorst: r(h.at(-1)), longest: Math.max(0, ...LONG.map((l) => l[1])), making: r(MADE / q.length), room: TOP, now: S.kept(), gone: GONE, asked: ASKED }; };
  });
  const line = (w, n) => console.log(`     ${w}: ${n.pictures} pictures; one takes ${n.median} ms (median), ${n.p95} ms (95 of 100), ${n.worst} ms (worst), of that ${n.making} ms for new single frames; longest pause ${n.gapWorst} ms, longest piece of work ${n.longest} ms; sheets ${n.room[0]} MB, dyed houses ${n.room[1]} MB, single frames ${n.room[2]} MB at most`);
  const watch = async (w, s) => { await p.evaluate(() => clean()); await p.waitForTimeout(s * 1000); const n = await p.evaluate(() => numbers()); line(w, n); return n; }, shot = async (n) => { if (shots) await p.screenshot({ path: shots + 'great_' + n + '.png' }); };
  await p.waitForTimeout(5000); const plain = await watch('the army alone', secs);
  // the first one steps in from one moment to the next, as in a battle in which help arrives; its sheets were never asked for, and the line is slow
  const here = await p.evaluate(() => [...app.sprites.sheets.keys()].filter((f) => /^(stonethrower|mahashila)/.test(f) && app.sprites.sheets.get(f).s)); ok(!here.length, 'before anybody has or trains one no sheet of a machine is kept', here.join());
  slow = 700; await p.evaluate(() => { clean(); GREAT.push(put('thrower', 0, -6.5, -2)); }); await p.waitForTimeout(350); await shot('arrives'); await p.waitForFunction(() => app.sprites.there('thrower'), null, { timeout: 60000 }); await p.waitForTimeout(1500);
  const first = await p.evaluate(() => numbers()); line('the first machine appears', first); ok(!Object.keys(first.gone).length, 'it is seen from the first picture on, while its sheets are still on their way', JSON.stringify(first.gone)); await shot('there'); slow = 0;
  await p.evaluate(() => { clean(); const g = app.game; GREAT.push(put('mahashila', 0, -6.5, 2.5), put('thrower', 1, 6.5, -2.5), put('mahashila', 1, 6.5, 2), put('thrower', 0, -6.5, 6)); }); await p.waitForFunction(() => app.sprites.there('mahashila'), null, { timeout: 60000 }); await p.waitForTimeout(1500);
  const five = await p.evaluate(() => numbers()); line('four more appear', five); ok(!Object.keys(five.gone).length, 'all four are seen from the first picture on', JSON.stringify(five.gone));
  // they shoot, turn and drive about, all at once
  await p.evaluate(() => { const g = app.game; let k = 0; window.busy = setInterval(() => { k++; for (const [n, u] of GREAT.entries()) { if ((k + n) % 3 === 0) g.cmdMove([u], u.x + Math.cos(k + n) * 3, u.y + Math.sin(k * 1.7 + n) * 3); else { const foe = GREAT.filter((v) => v.owner !== u.owner).concat(MEN.filter((v) => v.owner !== u.owner).slice(0, 3)); g.cmdAttack([u], foe[k % foe.length]); } } }, 2500); });
  await watch('first moments of the battle', 6); const full = await watch('five machines in the battle', secs); await shot('battle'); ok(!Object.keys(full.gone).length && Object.values(full.asked).some((n) => n > 100), 'nobody is missing in any picture of the battle', JSON.stringify([full.gone, full.asked]));
  const own = await p.evaluate(() => { let n = 0; for (const [f, q] of app.sprites.sheets) if (/^(stonethrower|mahashila)/.test(f) && q.s) n += q.s.bytes; return Math.round(n / 1e5) / 10; }); ok(own > 0 && own < RGBA * 0.3, 'the sheets take a quarter of what the browser would need', `${own} MB`); ok(full.room[2] <= 121, /* ROOM in js/sprites.js: 120 MB on a computer since Version 110, 40 MB on a phone */ 'the single frames stay within their room', full.room[2] + ' MB');
  ok(full.median < plain.median * 1.6 + 4, 'an ordinary picture of the game takes about as long as without them', `${plain.median} and ${full.median} ms`);
  // both sides, one sheet
  const twice = await p.evaluate(() => [...app.sprites.sheets.keys()].filter((f) => /^(stonethrower|mahashila)/.test(f)).length); ok(twice === Object.keys(files).length, 'both sides use the same sheets', `${twice} are kept`);
  // looking elsewhere for a while and back
  await p.evaluate(() => { clean(); clearInterval(busy); app.renderer.centerOn(10, 10); }); await p.waitForTimeout(1200); await p.evaluate(() => { const S = app.sprites; for (const q of [...S.frames.values(), ...S.tinted.values(), ...S.sheets.values()]) if (!q.pin) q.used -= 300; }); await p.waitForTimeout(1300);
  await p.evaluate(() => { clean(); app.renderer.centerOn(...SPOT); }); await p.waitForTimeout(1500); const back = await p.evaluate(() => numbers()); line('back after looking away', back); ok(!Object.keys(back.gone).length && Object.keys(back.asked).length, 'they are there at once when the view comes back', JSON.stringify(back.gone));
  // a machine of the enemy far away, where nobody sees it, takes no room; when somebody comes near, it is fetched
  const far = await p.evaluate(async () => {
    const g = app.game, S = app.sprites, M = g.map, wait = (ms) => new Promise((ok) => setTimeout(ok, ms)), has = () => [...S.sheets.keys()].filter((f) => /^(stonethrower|mahashila)/.test(f)).length, seen = g.visibleAt.bind(g); g.ents = g.ents.filter((e) => !GREAT.includes(e)); for (const u of GREAT) u.dead = true; g.corpses.length = 0; g.visibleAt = () => false;
    let at = [0, 0, 0]; const own = g.ents.filter((e) => e.owner === 0); for (let j = 6; j < M.size - 6; j += 3) for (let i = 6; i < M.size - 6; i += 3) { if (M.terrain[M.idx(i, j)] > 1 || M.occ[M.idx(i, j)]) continue; const d = Math.min(...own.map((e) => Math.hypot(e.x - i, e.y - j))); if (d > at[2]) at = [i, j, d]; }
    const u = g.addUnit('thrower', 1, at[0], at[1]); u.hp = u.maxHp = 1e6; await wait(1200); for (const q of S.sheets.values()) if (!q.pin) q.used -= 600; await wait(2500); const away = has(); const s = g.addUnit('scout', 0, at[0] - 8, at[1]); await wait(4000); const near = has(); g.ents = g.ents.filter((e) => e !== u && e !== s); u.dead = s.dead = true; g.visibleAt = seen; return [away, near, Math.round(at[2])];
  }); if (far[2] > 38) ok(!far[0] && far[1], 'an unseen machine of the enemy far away takes no room; its sheets come when one of the player\'s men comes near', far.join(', ')); else console.log('     (no place far enough away on this land:', far.join(', ') + ')');
  // when the last of them has gone their sheets go too
  await p.evaluate(() => { const g = app.game; g.ents = g.ents.filter((e) => !GREAT.includes(e)); g.corpses.length = 0; for (const u of GREAT) u.dead = true; app.renderer.draw(g, app.view, 1, 0); for (const q of app.sprites.sheets.values()) if (!q.pin) q.used -= 600; }); await p.waitForTimeout(2500);
  const left = await p.evaluate(() => [[...app.sprites.sheets.keys()].filter((f) => /^(stonethrower|mahashila)/.test(f)), app.sprites.kept()]); ok(!left[0].length, 'when nobody has one any more their sheets are let go', `${left[1][0]} MB in all sheets`);
  await b.close(); console.log(bad ? bad + ' FAULTS' : only ? 'measured' : 'all well'); process.exit(bad ? 1 : 0);
})().catch((e) => { console.log('FAILED', e.stack.slice(0, 600)); process.exit(1); });
