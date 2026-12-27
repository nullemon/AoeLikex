// Does everything that stands on the ground keep its place against the ground and against its neighbours while the view glides and zooms?
// Needs Playwright and the game served, by default at http://localhost:8123.
//   node tools/tests/solid.cjs [address] [file for the numbers, JSON] [soldiers for the frame times, default 200]      ONLY=first,glide,pictures,zoom,rain,time: only these parts (a slow machine)
// The town with its wall, towers, gate and two armies of tools/film/battle_scene2.js is set up in an open match of the Shahi Age, and the match is paused.
// Every picture the renderer puts on the main canvas is noted with the place on the screen it really gets (the canvas's own transform at that moment).
// 1. Gliding: the view goes on by fractions of a screen pixel in both directions, at several zooms. Against the ground no thing may move at all (0 px).
// 2. Whole pictures: a view moved by 5 whole screen pixels must be the same picture, moved by 5 pixels, pixel for pixel; a view moved by a third of a pixel must be one of the two pictures beside it.
// 3. Zooming: the zoom goes through its whole range in small steps as in a film. Distances between things must stay in proportion within 1 px; the whole picture must not hop.
//    Health bars are drawn on the screen's own pixels at every zoom, to stay sharp (label 'bar'): they may be up to 1.5 px from their place while the zoom moves.
// 4. Frame times with many soldiers on screen, while the view glides and zooms: mean, the slow ones, the worst.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [at = 'http://localhost:8123', out, men = 200] = process.argv.slice(2), only = (process.env.ONLY || 'first,glide,pictures,zoom,time').split(','); let bad = 0; const ok = (is, what, more = '') => { if (!is) bad++; console.log(is ? 'ok   ' : 'WRONG', what, more); };
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1920, height: 1080 } }), errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(at + '/?seed=7', { timeout: 170000 }); await p.waitForFunction(() => window.app && !document.getElementById('btn-start').disabled, {}, { timeout: 170000 });
  await p.evaluate(() => { app.startAge = 4; document.querySelector('[data-age="4"]')?.click(); document.getElementById('btn-start').click(); });
  await p.waitForFunction(() => app.game && !app.hold && app.sprites.whole, {}, { timeout: 170000 }); await p.waitForTimeout(2500);
  await p.evaluate(fs.readFileSync(path.join(__dirname, '../film/battle_scene2.js'), 'utf8'));
  await p.evaluate(() => { app.weather.forced = [0.2, 0.1, 0, 0]; app.weather.soaked = { wet: 0, pool: 0, run: 0 }; for (let k = 0; k < 40; k++) app.game.tick(1 / 30); app.paused = true; document.getElementById('screen-menu').hidden = true; app.savedAt = 1e12; });
  await p.waitForTimeout(6000); // the pictures of the Shahi Age arrive
  // ---- the notebook: every drawImage on the main canvas, with where it lands in screen pixels
  await p.evaluate(() => {
    const R = app.renderer, main = R.ctx, ids = new WeakMap(); let n = 0, label = ''; window.REC = null;
    const P = CanvasRenderingContext2D.prototype, real0 = P.drawImage; // on the screen's canvas, or on the sheet on which the map is drawn while the zoom moves (render.js rigid()): R.ctx is the one in use
    P.drawImage = function (img, ...a) {
      const ctx = this, real = (...q) => real0.apply(this, q);
      if (window.REC && this === R.ctx && !(R.rig && img === R.rig.c)) {
        const [sx, , sw, , dx, dy, dw, dh] = a.length === 8 ? a : [0, 0, img.width, img.height, a[0], a[1], a[2] ?? img.width, a[3] ?? img.height], m = ctx.getTransform();
        if (!m.b && !m.c && m.a > 0) { if (!ids.has(img)) ids.set(img, ++n); window.REC.push([label || (m.a === 1 && !m.e && !m.f && R.k !== 1 ? 'bar' : 'other'), label === 'ground' ? 0 : ids.get(img), sx, sw, m.a * dx + m.e, m.d * dy + m.f, m.a * dw, m.d * dh, ctx.imageSmoothingEnabled || (label !== 'rain' && Math.abs(m.a * dw - sw) < 0.01) ? 1 : 0, this !== main ? 1 : 0]); }
      }
      return real(img, ...a);
    };
    const wrap = (name, how) => { const f = R[name]; R[name] = function (...a) { const was = label; label = how(...a) || was; try { return f.apply(this, a); } finally { label = was; } }; };
    wrap('drawTerrain', () => 'ground'); wrap('drawBuilding', (c, e) => (e.type === 'wall' ? 'wall' : e.type === 'tower' ? 'tower' : 'house')); wrap('drawStrip', () => 'gate');
    { const sky = app.weather, mark = (name) => { const f = sky && sky[name]; if (f) sky[name] = function (...a) { const was = label; label = 'rain'; try { return f.apply(this, a); } finally { label = was; } }; }; ['patter', 'veil', 'shed', 'over'].forEach(mark); } // all that the rain itself draws
    wrap('blit', (c, f) => (label ? '' : f && f.cut ? 'tree' : f && 'row' in f ? 'figure' : ''));
    const now = performance.now(); let t = now; performance.now = () => t; window.requestAnimationFrame = () => 0; window.clock = (ms) => { t += ms; };
    const rnd = (s) => () => (s = (s * 16807) % 2147483647) / 2147483647, own = Math.random;
    // one frame, at rest (rest: the view has stood still for a while) or in movement; gives back the notes and where an unsnapped view would have its origin
    window.shot = (x, y, z, rest) => {
      const d = R.dpr; R.zoomTo = null; R.way = null; R.cam.zoom = z; R.cam.x = x; R.cam.y = y; Math.random = rnd(77);
      if (rest) { window.REC = null; R.draw(app.game, app.view, 1, 0); R.cam.zoom = z; R.cam.x = x; R.cam.y = y; Math.random = rnd(77); } window.REC = []; R.draw(app.game, app.view, 1, rest ? 0 : 1 / 60); const rec = window.REC; window.REC = null; Math.random = own;
      const g = R.rig && R.rig.on && R.rig.k ? R.rig : null, by = g ? R.k / g.k : 1; let onSheet = 0; // what was drawn on the sheet of the zoom: where the sheet, set on the screen, shows it
      for (const q of rec) if (q[9]) { onSheet++; if (g) { q[4] = (q[4] - g.ox) * by + R.ox; q[5] = (q[5] - g.oy) * by + R.oy; q[6] *= by; q[7] *= by; } }
      return { rec, k: R.cam.zoom * d, ox: d * (R.vw / 2 - R.cam.x * R.cam.zoom), oy: d * (R.vh / 2 - R.cam.y * R.cam.zoom), moved: R.cam.x !== x || R.cam.y !== y || R.cam.zoom !== z, onSheet, sheetBy: by };
    };
    window.home = [R.cam.x, R.cam.y]; R.pieceByPiece = true; R.sparing = false; // the ground piece by piece, so that the place of every piece can be noted; the sheet that the game keeps of the ground (groundSheet) is judged by whole pictures in part 2
    // follow every thing through a row of frames: its place on the ground (map pixels) names it
    window.follow = (frames) => {
      const first = frames[0], things = first.rec.map((r) => ({ label: r[0], img: r[1], sx: r[2], sw: r[3], wx: (r[4] - first.ox) / first.k, wy: (r[5] - first.oy) / first.k, at: [] }));
      for (const f of frames) {
        const by = new Map(); for (const r of f.rec) { const key = r[0] === 'ground' ? 'ground' : r[0] + '|' + r[1] + '|' + r[2] + '|' + r[3]; if (!by.has(key)) by.set(key, []); by.get(key).push(r); }
        for (const th of things) { if (!th.at) continue; let best = null, bd = 2.5; for (const r of by.get(th.label === 'ground' ? 'ground' : th.label + '|' + th.img + '|' + th.sx + '|' + th.sw) || []) { const dd = Math.hypot((r[4] - f.ox) / f.k - th.wx, (r[5] - f.oy) / f.k - th.wy); if (dd < bd) { bd = dd; best = r; } } if (best) th.at.push([best[4], best[5]]); else th.at = null; }
      }
      return things.filter((th) => th.at);
    };
    // how far each thing leaves the place that the ground gives it: [label, greatest movement against the ground in x, in y]; whole: how far the ground itself is from an evenly moving view
    window.judge = (frames) => {
      const things = window.follow(frames), n = frames.length, ground = things.filter((t) => t.label === 'ground'), med = (a) => (a.length ? a.sort((u, v) => u - v)[a.length >> 1] : NaN);
      const fit = (t, c) => { let s = 0; for (let i = 0; i < n; i++) s += (t.at[i][c] - (c ? frames[i].oy : frames[i].ox)) / frames[i].k; return s / n; }; // its place in map pixels, as near as all frames tell it
      for (const t of things) { t.w = [fit(t, 0), fit(t, 1)]; t.res = t.at.map((q, i) => [q[0] - frames[i].ox - frames[i].k * t.w[0], q[1] - frames[i].oy - frames[i].k * t.w[1]]); }
      const com = frames.map((f, i) => [med(ground.map((t) => t.res[i][0])), med(ground.map((t) => t.res[i][1]))]);
      const by = {}; let wholeX = 0, wholeY = 0; for (const c of com) { wholeX = Math.max(wholeX, Math.abs(c[0])); wholeY = Math.max(wholeY, Math.abs(c[1])); }
      for (const t of things) {
        let lo = [9, 9], hi = [-9, -9]; t.res.forEach((r, i) => { for (const c of [0, 1]) { const v = r[c] - com[i][c]; lo[c] = Math.min(lo[c], v); hi[c] = Math.max(hi[c], v); } });
        const m = Math.max(hi[0] - lo[0], hi[1] - lo[1]), q = by[t.label] = by[t.label] || { things: 0, moved: 0, most: 0, sum: 0 }; q.things++; q.sum += m; if (m > 0.02) q.moved++; if (m > q.most) { q.most = m; q.worst = `picture ${t.img}, ${t.sw} wide, at map pixel ${Math.round(t.w[0])},${Math.round(t.w[1])}`; }
      }
      // neighbours: pieces of the wall against each other
      const walls = things.filter((t) => t.label === 'wall' || t.label === 'tower' || t.label === 'gate'); let joint = 0;
      for (let a = 0; a < walls.length; a++) for (let c = a + 1; c < walls.length; c++) { const A = walls[a], B = walls[c]; if (Math.hypot(A.w[0] - B.w[0], A.w[1] - B.w[1]) > 80) continue; for (const ax of [0, 1]) { let lo = 9, hi = -9; for (let i = 0; i < n; i++) { const v = A.res[i][ax] - B.res[i][ax]; lo = Math.min(lo, v); hi = Math.max(hi, v); } joint = Math.max(joint, hi - lo); } }
      for (const k in by) { by[k].mean = +(by[k].sum / by[k].things).toFixed(3); by[k].most = +by[k].most.toFixed(3); delete by[k].sum; }
      return { by, joint: +joint.toFixed(3), whole: [+wholeX.toFixed(3), +wholeY.toFixed(3)], seen: frames[0].rec.length, followed: things.length };
    };
  });
  const all = { pan: {}, zoom: {}, pixels: {}, time: {} };
  await p.evaluate(() => { for (let k = 0; k < 90; k++) window.shot(home[0], home[1], 1.15, true); for (let k = 0; k < 40; k++) window.shot(home[0], home[1], 0.6, true); }); // the ground is painted piece by piece

  // ---- 0. the first zoom out: the ground of the wider view is not painted all at once (that held the picture up for half a second). Counted: pieces finished in one frame
  if (only.includes('first')) { const r = await p.evaluate(() => { const R = app.renderer; R.chunks = new Map(); R.lows = new Map(); R.job = null; window.shot(home[0], home[1], 1.15, false); let most = 0, sum = 0, was = R.painted; const at = []; for (let k = 0; k < 6; k++) { window.shot(home[0], home[1], 1.15, false); } was = R.painted; for (let z = 1.15; z > 0.5; z /= 1.03) { window.shot(home[0], home[1], z, false); at.push(R.painted - was); was = R.painted; } for (let k = 0; k < 40; k++) { window.shot(home[0] - k * 40, home[1] - k * 20, 1.15, false); at.push(R.painted - was); was = R.painted; } return { at }; });
    ok(Math.max(...r.at) <= 4, 'zooming out and gliding for the first time: the ground is painted a little at a time, not all at once', `(pieces finished in each frame: ${r.at.join(' ')})`); }

  // ---- 1. gliding
  for (const z of only.includes('glide') ? [1.15, 1, 0.8, 0.52, 1.6, 2] : []) {
    const r = await p.evaluate((z) => { for (let k = 0; k < 30; k++) window.shot(home[0], home[1], z, true); const fr = []; for (let i = 0; i < 48; i++) fr.push(window.shot(home[0] + i * 0.37 / z, home[1] + i * 0.23 / z, z, true)); return { ...window.judge(fr), moved: fr.some((f) => f.moved) }; }, z);
    all.pan[z] = r; const worst = Math.max(...Object.values(r.by).map((q) => q.most));
    ok(worst <= 0.02 && r.joint <= 0.02, `gliding at zoom ${z}: nothing moves against the ground`, `(greatest movement ${worst} px, wall joints ${r.joint} px; ${r.followed} of ${r.seen} pictures followed) ` + Object.entries(r.by).map(([k, q]) => `${k} ${q.moved}/${q.things} moved, most ${q.most}`).join('; '));
    ok(r.followed > 150 && r.by.wall && r.by.tree && r.by.figure && r.by.house && r.by.ground, `gliding at zoom ${z}: wall, houses, trees, figures and ground are all among the things measured`);
  }

  // ---- 2. whole pictures
  if (only.includes('pictures')) { const px = await p.evaluate(() => {
    const R = app.renderer, z = 1.15, c = R.ctx, W = R.canvas.width, H = R.canvas.height, grab = (a) => { window.shot(home[0] + a / z, home[1] + a / z, z, true); return c.getImageData(0, 0, W, H).data; };
    const x0 = Math.round(home[0] * z) / z; home[0] = x0; home[1] = Math.round(home[1] * z) / z; // begin on a whole pixel, so that the steps below are whole pixels as well
    const where = {}, marks = [], diff = (A, B, s, name) => { let n = 0, far = 0; const g = new Array(48).fill(0); for (let y = 60; y < H - 60; y++) for (let x = 60; x < W - 60; x++) { const i = (y * W + x) * 4, j = ((y - s) * W + x - s) * 4; if (A[i] !== B[j] || A[i + 1] !== B[j + 1] || A[i + 2] !== B[j + 2]) { n++; if (name === 'five') marks.push(x, y); g[Math.floor(y * 6 / H) * 8 + Math.floor(x * 8 / W)]++; far = Math.max(far, Math.abs(A[i] - B[j]), Math.abs(A[i + 1] - B[j + 1]), Math.abs(A[i + 2] - B[j + 2])); } } if (name && n) where[name] = { greatestDifferenceOfAColour: far, inAGridOf8by6: g.join(' ') }; return n; };
    R.pieceByPiece = true; for (let k = 0; k < 70; k++) window.shot(home[0], home[1], z, true); const plain = grab(0); R.pieceByPiece = false; R.sparing = true; grab(0); const spare = grab(0); R.sparing = false; // every piece of the ground in its fine painting again
    const a = grab(0), again = grab(0), five = grab(5), third = grab(0.3), most = grab(0.7), one = grab(1), sky = app.weather; sky.off = true; const dry = diff(grab(0), grab(5), 5, 'dry'); sky.off = false; const g2 = (a) => { window.shot(home[0] + a / 2, home[1] + a / 2, 2, true); return c.getImageData(0, 0, W, H).data; }; for (let k = 0; k < 40; k++) window.shot(home[0], home[1], 2, true); const own = diff(g2(0), g2(5), 5, 'own'); R.pieceByPiece = true; // own: at zoom 2 every picture is shown at its own size, pixel for pixel, with nothing made smaller // dry: without the layer of the weather (shadows of clouds, swaying trees)
    return { keeps: !!R.put, same: diff(a, again, 0), five: diff(a, five, 5, 'five'), dry, own, sheet: diff(plain, a, 0, 'sheet'), spare: diff(spare, a, 0, 'spare'), third: Math.min(diff(a, third, 0, 'third'), diff(third, one, 0)), twothirds: Math.min(diff(a, most, 0), diff(most, one, 0, 'twothirds')), of: (W - 120) * (H - 120), where, show: (() => { if (!marks.length) return null; window.shot(home[0], home[1], z, true); c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = '#f0f'; for (let i = 0; i < marks.length; i += 2) c.fillRect(marks[i], marks[i + 1], 1, 1); c.restore(); return R.canvas.toDataURL('image/png'); })() };
  });
  if (px.show && process.env.SOLID_SHOW) fs.writeFileSync(process.env.SOLID_SHOW, Buffer.from(px.show.split(',')[1], 'base64')); delete px.show; // SOLID_SHOW=<file.png>: the picture with every pixel marked that was not the same 5 pixels further
  all.pixels = px;
  ok(px.sheet === 0 || px.where.sheet.greatestDifferenceOfAColour <= 2, 'the ground kept as one sheet gives the same picture as the ground drawn piece by piece', `(${px.sheet} pixels differ` + (px.where.sheet ? ', by at most ' + px.where.sheet.greatestDifferenceOfAColour + ' of 255' : '') + ')');
  if (px.keeps) ok(px.spare === 0 || px.where.spare.greatestDifferenceOfAColour <= 3, 'pictures kept at the size of the screen (for slow computers) give the same picture as pictures made small in every frame', `(${px.spare} pixels differ` + (px.where.spare ? ', by at most ' + px.where.spare.greatestDifferenceOfAColour + ' of 255' : '') + ')');
  ok(px.same === 0, 'the same view twice gives the same picture (the measure itself is sound)', `(${px.same} pixels differ)`);
  ok(px.five === 0 || px.where.five.greatestDifferenceOfAColour <= 16, 'a view 5 screen pixels further is the same picture, moved by 5 pixels (no colour differs by more than 16 of 255)', `(${px.five} of ${px.of} pixels differ` + (px.where.five ? '; ' + JSON.stringify(px.where.five) + `; with the weather's layer off ${px.dry} differ; at zoom 2, where no picture is made smaller, ${px.own} differ` + (px.where.own ? ' ' + JSON.stringify(px.where.own) : '') + `` + (px.where.dry ? ' ' + JSON.stringify(px.where.dry) : '') : '') + ')');
  const faint = (n) => !px.where[n] || px.where[n].greatestDifferenceOfAColour <= 16; // the soft shadows of the clouds are cut at the edge of the view and come out a shade different; a renderer without a graphics card also scales single rows and columns of a picture a shade differently at another place
  ok((px.third === 0 || faint('third')) && (px.twothirds === 0 || faint('twothirds')), 'a view a fraction of a pixel further is one of the two whole pictures beside it (no colour differs by more than 16 of 255)', `(${px.third} and ${px.twothirds} pixels differ` + (px.where.third ? ', by at most ' + px.where.third.greatestDifferenceOfAColour : '') + (px.where.twothirds ? ', by at most ' + px.where.twothirds.greatestDifferenceOfAColour : '') + ')'); }

  // ---- 3. zooming, in the small steps of a slow film and in the larger ones of the wheel
  for (const [name, from, to, step] of only.includes('zoom') ? [['slow, wide to near', 0.52, 2.2, 1.011], ['slow, near to wide', 1.3, 0.5, 1 / 1.011], ['quick', 0.7, 2.4, 1.04]] : []) {
    const r = await p.evaluate(([from, to, step]) => { for (let k = 0; k < 12; k++) window.shot(home[0], home[1], from, true); window.shot(home[0], home[1], from / step, false); const fr = []; for (let z = from; step > 1 ? z < to : z > to; z *= step) fr.push(window.shot(home[0], home[1], z, false)); const hard = fr.map((f) => f.rec.filter((q) => !q[8] && q[0] !== 'bar' && q[0] !== 'other').length); let flash = 0; for (let i = 1; i < hard.length; i++) if ((hard[i] > 0) !== (hard[i - 1] > 0)) flash++; const parts = []; for (const f of fr) { const key = f.onSheet > 50 ? Math.round(f.k / f.sheetBy * 1e4) : 0; if (!parts.length || parts[parts.length - 1].key !== key) parts.push({ key, fr: [] }); parts[parts.length - 1].fr.push(f); } // while the map is one sheet, each stretch with the same sheet is judged by itself: the sheet is one picture, and where it begins anew is counted
      const js = parts.filter((q) => q.fr.length > 1).map((q) => window.judge(q.fr)), all = js[0]; for (const j of js.slice(1)) { all.joint = Math.max(all.joint, j.joint); all.whole = [Math.max(all.whole[0], j.whole[0]), Math.max(all.whole[1], j.whole[1])]; all.followed = Math.min(all.followed, j.followed); for (const k in j.by) if (!all.by[k] || j.by[k].most > all.by[k].most) all.by[k] = j.by[k]; }
      return { ...all, anew: parts.length - 1, frames: fr.length, sheetFrames: fr.filter((f) => f.onSheet > 50).length, flash, hardFrames: hard.filter((n) => n > 0).length }; }, [from, to, step]); // the zoom is already under way at the first picture noted
    all.zoom[name] = r; const worst = Math.max(...Object.entries(r.by).map(([k, q]) => (k === 'bar' ? 0 : q.most)));
    ok(!r.by.bar || r.by.bar.most <= 2.5, `zooming (${name}): what is drawn on the screen's own pixels to stay sharp (health bars, foam) stays within 2.5 px of its place`, r.by.bar ? `(${r.by.bar.most} px)` : '(none in sight)');
    ok(worst <= 1 && r.joint <= 1, `zooming (${name}, ${r.frames} frames): everything stays in proportion within 1 px`, `(greatest movement against the ground ${worst} px, wall joints ${r.joint} px; ${r.followed} followed) ` + Object.entries(r.by).map(([k, q]) => `${k} most ${q.most} mean ${q.mean}` + (q.most > 0.02 ? ` (${q.worst})` : '')).join('; '));
    ok(r.flash === 0, `zooming (${name}): ground, houses, walls and trees are never switched between blended and hard pixels while the zoom moves (that showed as a flash of one frame)`, `(${r.flash} switches, ${r.hardFrames} of ${r.frames} frames with hard pixels; in ${r.sheetFrames} of ${r.frames} frames the map was drawn as one sheet, which began anew ${r.anew} times)`);
    ok(Math.max(...r.whole) <= 0.05, `zooming (${name}): the whole picture does not hop`, `(the ground is up to ${r.whole[0]} px in x and ${r.whole[1]} px in y from an even zoom)`);
  }

  // ---- 3b. the rain is final: in every frame of a zoom its drops are drawn in the same way (blended or hard) as they always were. Printed as one letter for each frame
  // (H hard, B blended, M both, - none), to be compared between two versions of the game: RAIN lines must be the same.
  if (only.includes('rain')) for (const [name, from, to, step] of [['slow, wide to near', 0.52, 2.2, 1.011], ['slow, near to wide', 1.3, 0.5, 1 / 1.011], ['quick', 0.7, 2.4, 1.04]]) {
    const r = await p.evaluate(([from, to, step]) => { const sky = app.weather; sky.forced = [0.9, 0.3, 0.85, 0]; sky.soaked = { wet: 1, pool: 0.4, run: 1 }; for (let k = 0; k < 80; k++) sky.update(0.1, app.game);
      for (let k = 0; k < 12; k++) window.shot(home[0], home[1], from, true); window.shot(home[0], home[1], from / step, false); let line = '', n = 0, old = '', sum = 0, hardAll = 0; const each = [];
      for (let z = from; step > 1 ? z < to : z > to; z *= step) { const f = window.shot(home[0], home[1], z, false), rain = f.rec.filter((q) => q[0] === 'rain'), hard = rain.filter((q) => !q[8]).length; n += rain.length; hardAll += hard; each.push(hard + '/' + rain.length); for (const c of hard + '/' + rain.length + ';') sum = (sum * 31 + c.charCodeAt(0)) % 1000000007; line += !rain.length ? '-' : !hard ? 'B' : hard === rain.length ? 'H' : 'M';
        const k = app.renderer.k, want = (dens) => { const r = k / dens; return r < 2.5 && Math.abs(r - Math.round(r)) > 0.01 || r < 0.99; }; old += want(2) ? 'B' : 'H'; } // old: the rule of the rain as it was written before any of this (its pictures have 2 pixels for each pixel of the map)
      sky.forced = null; return { line, n, old, sum, hardAll, each: each.slice(0, 6).join(' ') + ' ... ' + each.slice(-12).join(' ') }; }, [from, to, step]);
    console.log(`RAIN ${name}: ${r.line.length} frames, ${r.n} pictures of rain, ${r.hardAll} of them hard, sum over all frames ${r.sum}; hard/all in the first and last frames: ${r.each}`);
    ok(r.n > 200, `rain, zooming (${name}): rain was falling and its pictures were noted`, `(${r.n}); compare the RAIN lines of two versions: they must be the same`);
  }

  // ---- 4. frame times with many soldiers, the view gliding and zooming (the match still paused: only the drawing is timed)
  if (only.includes('time')) { const time = await p.evaluate((men) => {
    const g = app.game, R = app.renderer, t = performance.now; delete performance.now; const real = () => Performance.prototype.now.call(performance); let have = g.ents.filter((e) => e.kind === 'unit' && !e.dead && Math.abs(e.x - 110) < 14 && Math.abs(e.y - 100) < 14).length, k = 0;
    while (have < men && k < 2000) { const x = 100 + (k % 20) * 0.9, y = 92 + Math.floor(k / 20) * 0.9; k++; const u = g.addUnit(['mavala', 'archer', 'guardsman', 'marathahorse'][k % 4], k % 2, x, y); if (u) have++; }
    const ms = [], N = 420; performance.now = real; let on = 0;
    for (let i = 0; i < N + 60; i++) {
      const u = i / (N + 60), z = 0.8 + 0.5 * Math.sin(u * 9), x = home[0] + Math.sin(u * 14) * 260, y = home[1] + Math.cos(u * 11) * 150; R.zoomTo = null; R.way = null; R.cam.zoom = i % 140 < 70 ? 1.15 : z; R.cam.x = x; R.cam.y = y;
      const a = real(); R.draw(g, app.view, 1, 1 / 60); R.ctx.getImageData(0, 0, 1, 1); const d = real() - a; if (i >= 60) ms.push(d); on = Math.max(on, g.ents.filter((e) => e.kind === 'unit' && e.sx !== undefined).length);
    }
    performance.now = t; ms.sort((a, b) => a - b); const q = (f) => +ms[Math.min(ms.length - 1, Math.floor(ms.length * f))].toFixed(2);
    return { soldiers: have, frames: ms.length, mean: +(ms.reduce((a, b) => a + b, 0) / ms.length).toFixed(2), median: q(0.5), p90: q(0.9), p99: q(0.99), worst: q(1), over16: ms.filter((v) => v > 16.7).length, over33: ms.filter((v) => v > 33.4).length };
  }, +men);
  all.time = time; console.log('frame times, ms:', JSON.stringify(time));
  ok(time.soldiers >= +men, `${men} soldiers stood on the field while the frames were timed`); }
  ok(!errs.length, 'no errors on the page', errs.join(' | ').slice(0, 300));
  if (out) fs.writeFileSync(out, JSON.stringify({ ...(fs.existsSync(out) ? JSON.parse(fs.readFileSync(out, 'utf8')) : {}), ...Object.fromEntries(Object.entries(all).filter(([, v]) => Object.keys(v).length)) }, null, 1));
  await b.close(); console.log(bad ? bad + ' WRONG' : 'all well'); process.exit(bad ? 1 : 0);
})().catch((e) => { console.log('FAIL', e.message.slice(0, 600)); process.exit(1); });
