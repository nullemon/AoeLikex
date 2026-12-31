// The tools every scene uses (window.K). Everything is the game's own: people, houses, weather, blows; only places, times, orders and the light are given here.
// On the picture l runs to the right and w downwards, in tiles; K.P(l, w) is that place in the land, seen from the middle K.C. A direction: 0 is the land's x; 7 looks to the right of the picture, 3 to the left.
(async () => {
  const g = app.game, R = app.renderer, M = g.map, Z = M.size, W = app.weather, L = app.life, H = Math.SQRT1_2, K = (window.K = { g, R, M, Z, W, L, H, C: [Z / 2, Z / 2], steps: [], did: {}, B: (await import('/js/data.js')).BUILDINGS, U: (await import('/js/data.js')).UNITS });
  g.revealAll(); for (const p of g.players) { p.visible.fill(1); if (p.explored) p.explored.fill(1); p.popCap = 900; } g.fogVersion++; g.updateFog = () => {}; app.ai = null; app.nudge = app.graze = app.advise = () => {}; R.zoomMin = () => 0.1;
  Object.defineProperty(g, 'over', { get: () => false, set() {} }); g.updateGoals = undefined;
  if (g.mission) { const own = g.mission; g.mission = new Proxy(own, { get: (t, k) => (k in K.rules ? K.rules[k] : t[k]) }); } K.rules = { judge: () => null, step: () => {}, update: () => {}, tick: () => {}, rings: undefined, signs: undefined, dust: undefined, night: undefined, lights: undefined };
  { const A = app.audio, play = A.play.bind(A); A.play = (n, ...r) => (['alarm', 'trained', 'built', 'error', 'click'].includes(n) ? undefined : play(n, ...r)); }
  app.handleEvent = ((f) => function (ev, ...r) { if (ev.type !== 'say') return f.call(this, ev, ...r); })(app.handleEvent); app.ui.toast = app.ui.keep = () => {};
  const rnd = (K.rnd = mk(31)); app.dress(0, 1); // ours red, the others blue
  K.age = (a, b = a) => { g.players[0].age = a; if (g.players[1]) g.players[1].age = b; };
  // ---- the land
  K.gone = (f) => { for (const e of g.ents) if (f(e)) { e.dead = true; g.byId.delete(e.id); if (e.kind === 'building' || e.kind === 'node') g.stand(e, false); } g.ents = g.ents.filter((e) => !e.dead); g.active = g.active.filter((e) => !e.dead); };
  K.empty = () => { K.gone((e) => e.kind === 'unit' || e.kind === 'beast'); g.corpses.length = 0; };
  K.P = (l, w) => [K.C[0] + (l + w) * H, K.C[1] + (w - l) * H]; K.Q = (e) => { const x = e.x - K.C[0], y = e.y - K.C[1]; return [(x - y) * H, (x + y) * H]; };
  K.clear = (l0, l1, w0, w1, what = (e) => e.kind === 'node') => K.gone((e) => { const [l, w] = K.Q(e); return l > l0 && l < l1 && w > w0 && w < w1 && what(e); });
  K.floor = (x, y) => (M.inside(Math.floor(x), Math.floor(y)) ? M.floor(M.idx(Math.floor(x), Math.floor(y))) : 9);
  K.free = (x, y) => { const i = Math.floor(x), j = Math.floor(y), k = M.inside(i, j) && M.idx(i, j); return k !== false && !M.block[k] && !M.occ[k] && M.floor(k) < 2; };
  // is this place within a ring of walls: from there one meets a wall in all four directions of the land
  K.inside = (l, w) => { const [x, y] = K.P(l, w); return [[1, 0], [-1, 0], [0, 1], [0, -1]].every(([a, b]) => { for (let n = 1; n < 16; n++) { const i = Math.floor(x + a * n), j = Math.floor(y + b * n), e = M.inside(i, j) && g.byId.get(M.occ[M.idx(i, j)]); if (e && (e.def.line || e.def.door)) return true; } return false; }); };
  // a building at a place of the picture; if there is no room, at the nearest one within r tiles
  K.house = (type, l, w, q = {}) => {
    const d = app.game.constructor, [x, y] = K.P(l, w); let b = null, own = q.owner || 0;
    const fits = (i, j, a, c) => { for (let n = -(q.lane ?? 0); n < c + (q.lane ?? 0); n++) for (let m = -(q.lane ?? 0); m < a + (q.lane ?? 0); m++) { if (!M.inside(i + m, j + n)) return false; const k = M.idx(i + m, j + n), o = M.occ[k] && g.byId.get(M.occ[k]); if (M.floor(k) >= 2 || (M.steep && M.steep[k]) || (o && o.kind !== 'node') || (M.block[k] && !o)) return false; } return true; };
    const D = K.B[type], a = D.w || (D.plan ? 6 : D.size), c = D.h || (D.plan ? 7 : D.size); let best = null, bd = 1e9; const r = q.r ?? 2;
    for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { const I = Math.round(x - a / 2) + i, J = Math.round(y - c / 2) + j, e = Math.hypot(i, j); if (e < bd && fits(I, J, a, c)) { bd = e; best = [I, J]; } }
    if (!best) return null;
    K.gone((e) => e.kind === 'node' && e.x > best[0] - 0.6 && e.x < best[0] + a + 0.6 && e.y > best[1] - 0.6 && e.y < best[1] + c + 0.6);
    b = g.addBuilding(type, own, best[0] + (D.plan ? 1 : 0), best[1], q.built !== false); if (!b) return null; if (q.look !== undefined) b.look = q.look; if (q.style) b.style = q.style; b.seen = true; return b;
  };
  { const marks = (await import('/js/flora.js')).flora(M).marks; K.marks = (f) => { for (let k = marks.length - 1; k >= 0; k--) if (f(marks[k])) marks.splice(k, 1); }; } // what stands about in the land: huts, wells, carts
  K.war = () => K.marks((m) => /^(cart|cow|buffalo|haystack|peacocks|peafan|wares|supply|pots|bed|well|pond|kund)/.test(m.name) && Math.hypot(m.x - K.C[0], m.y - K.C[1]) < 45); // no cart, no cow and no holy stone where men fight
  // tall grass and meadow over a part of the picture, in stands with open ground between them; `more` 0..1: how much of it is grown over
  { const TG = await import('/js/tallgrass.js'), LIE = (await import('/js/map.js')).T_GRASS; K.wild = (l0, l1, w0, w1, more = 0.5) => { const D = TG.meadow(M), old = D.like, N = M.size; D.like = (x, y) => { const [l, w] = K.Q({ x, y }), i = Math.floor(x), j = Math.floor(y); if (!(l > l0 && l < l1 && w > w0 && w < w1)) return old(x, y); if (i < 1 || j < 1 || i >= N - 1 || j >= N - 1 || M.terrain[j * N + i] !== LIE || M.out[j * N + i]) return -1; const s = Math.sin(l * 0.9 + w * 0.31) + Math.sin(w * 0.83 - l * 0.37 + 1.7) + Math.sin(l * 0.43 + w * 1.21 + 4) * 0.8; return 0.05 + (s / 2.8 - 1 + more * 2) * 0.16; };
    for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) D.tiles[j * N + i] = D.like(i + 0.5, j + 0.5) > -0.07 ? 1 : 0; M.tall = null; g.trod.v = null; g.trod.tiles = null; R.tall.map = null; }; }
  // things of the land: trees and rocks, scattered over a part of the picture where nothing stands
  K.scatter = (types, l0, l1, w0, w1, n, gap = 1.6) => { const put = []; for (let t = 0; t < n * 12 && put.length < n; t++) { const [x, y] = K.P(l0 + rnd() * (l1 - l0), w0 + rnd() * (w1 - w0)), i = Math.floor(x), j = Math.floor(y); if (!K.free(x, y) || put.some((q) => Math.hypot(q.x - x, q.y - y) < gap)) continue; const e = K.node(types[Math.floor(rnd() * types.length)], i, j); if (e) put.push(e); } return put; };
  K.node = (type, i, j) => { const e = g.addNode ? g.addNode(type, i, j) : null; return e; };
  // ---- people. The fight has its own right and left: K.face(7) forward is to the right of the picture, 0 down to the right (along the land's x), 6 up to the right. K.T(l, w): l forward, w to the right hand of whoever looks forward.
  K.face = (d) => { K.dir = d; K.F = [Math.cos(d * Math.PI / 4), Math.sin(d * Math.PI / 4)]; }; K.face(7);
  K.T = (l, w) => [K.C[0] + l * K.F[0] - w * K.F[1], K.C[1] + l * K.F[1] + w * K.F[0]]; K.I = (e) => { const x = e.x - K.C[0], y = e.y - K.C[1]; return [x * K.F[0] + y * K.F[1], y * K.F[0] - x * K.F[1]]; };
  K.man = (t, own, l, w, dir = own ? (K.dir + 4) % 8 : K.dir) => { const u = g.addUnit(t, own, ...K.T(l, w)); if (u) { u.stay = null; u.dir = dir; } return u; };
  // n men side by side (dw apart), k rows deep (dl apart), a little uneven as men stand
  K.rows = (t, own, l0, w0, n, k, dl, dw, wild = 0.12) => { const U = [], ts = [].concat(t); for (let r = 0; r < k; r++) for (let i = 0; i < n; i++) { const l = l0 + r * dl * (own ? 1 : -1) + (rnd() - 0.5) * wild * 4, w = w0 + (i - (n - 1) / 2) * dw + (r % 2) * dw * 0.45 + (rnd() - 0.5) * wild * 3; if (!K.free(...K.T(l, w))) continue; const u = K.man(ts[(r * n + i) % ts.length], own, l, w); if (u) U.push(u); } return U; };
  // A host as men truly stand and run: no ruler and no rows. Squads of one kind each, some ahead and some behind, the front bent, gaps between; l0 is where the front stands, depth how far the host reaches back, gap the room of one man.
  K.host = (t, own, l0, depth, w0, w1, gap, { bend = 1, holes = 0.12, thin = 0.5, squad = 3.6 } = {}) => {
    const U = [], ts = [].concat(t), way = own ? 1 : -1, a = rnd() * 6, b = rnd() * 6, S = [], put = []; for (let l = 0; l < depth + squad; l += squad) for (let w = w0; w < w1 + squad; w += squad) S.push({ l: l + (rnd() - 0.5) * squad * 0.9, w: w + (rnd() - 0.5) * squad * 0.9, t: ts[Math.floor(rnd() * ts.length)], ahead: (rnd() - 0.55) * 1.5, gone: rnd() < holes, gap: gap * (0.88 + rnd() * 0.4) });
    for (let n = Math.ceil((depth * (w1 - w0) * 22) / gap / gap); n > 0; n--) { const w = w0 + rnd() * (w1 - w0), q = rnd() * depth; let s = null, d = 1e9; for (const c of S) { const e = Math.hypot(c.l - q, c.w - w); if (e < d) { d = e; s = c; } } if (s.gone && d < squad * 0.42) continue;
      const l = l0 + way * (q - s.ahead + bend * (0.8 * Math.sin(w * 0.42 + a) + 0.45 * Math.sin(w * 1.13 + b))), g2 = s.gap * (1 + (thin * q) / depth * 0.5); if (put.some((p) => Math.hypot(p[0] - l, p[1] - w) < Math.max(g2, p[2] * 0.9)) || !K.free(...K.T(l, w))) continue; put.push([l, w, g2]); const u = K.man(s.t, own, l, w); if (u) U.push(u); }
    return U; };
  // men who stand upon a wall: they are painted as high as its walk, and stay there
  K.perch = (U, up = 50) => { for (const u of U) { u.up = up; u.firm = 1; u.px = u.x; u.py = u.y; } if (!K.lifted) { K.lifted = 1; const f = R.town.looks.bind(R.town); R.town.looks = (e) => { const q = f(e); return e.up ? { ...(q || {}), sx: 0, sy: -e.up, on: false } : q; }; } K.steps.push(() => { for (const u of U) if (!u.dead) { u.x = u.px; u.y = u.py; u.path = null; } }); return U; };
  K.onWall = (t, own, n, f, side = 0.34, walk = [74, 62]) => { const P = g.ents.filter((e) => e.kind === 'building' && e.type === 'wall' && e.owner === own && f(e, ...K.Q(e))), U = []; for (let k = 0; k < n && P.length; k++) { const e = P.splice(Math.floor(rnd() * P.length), 1)[0], ts = [].concat(t), u = g.addUnit(ts[k % ts.length], own, e.x + side, e.y + side); u.x = e.x + side; u.y = e.y + side; u.stay = null; u.dir = own ? 3 : 7; const at = (x, y) => g.ents.some((q) => q.kind === 'building' && (q.type === 'wall' || q.def.door) && Math.abs(q.x - x) < 0.6 && Math.abs(q.y - y) < 0.6), alongX = at(e.x - 1, e.y) || at(e.x + 1, e.y); u.walk = walk[alongX ? 0 : 1]; U.push(u); } K.perch(U); for (const u of U) u.up = u.walk; /* the middle of the walk, behind the battlements */ return U; };
  // where a man or beast stands in the finished picture, in points of 1920 x 1080: middle of the feet and height
  K.spot = (u) => { const [x, y] = R.project(u.x, u.y), h = R.sprites.unitTop(u.def.art || u.type) * R.cam.zoom; return { type: u.type, feet: [Math.round(x), Math.round(y)], height: Math.round(h) }; };
  K.tough = (U, q) => { for (const u of U) { u.maxHp *= q; u.hp = u.maxHp; } return U; };
  K.hold = (U, on = 1) => { for (const u of U) { u.firm = on; if (on) u.order = null; } return U; };
  K.live = (U) => U.filter((u) => u && !u.dead);
  K.go = (U, l, w = 0, strike = false) => { for (const u of K.live(U)) { u.firm = 0; g.cmdMove([u], u.x + l * K.F[0] - w * K.F[1], u.y + l * K.F[1] + w * K.F[0], strike); } };
  K.to = (U, l, w, strike = false, gap = 0.9, wide = 8) => { K.live(U).forEach((u, k) => { u.firm = 0; g.cmdMove([u], ...K.T(l - Math.floor(k / wide) * gap, w + (k % wide - (wide - 1) / 2) * gap), strike); }); };
  // everyone against the man who stands before him
  K.against = (U, F) => { for (const u of K.live(U)) { let b = null, t = 1e9; const [ul, uw] = K.I(u); for (const f of F) { if (f.dead) continue; const [fl, fw] = K.I(f), d = Math.abs(fl - ul) + Math.abs(fw - uw) * 2.2 + (f.sought || 0) * 0.8; if (d < t) { t = d; b = f; } } if (b) { b.sought = (b.sought || 0) + 1; u.firm = 0; g.cmdAttack([u], b); } } };
  // Whoever stands before the breast of a walking elephant or a galloping horse falls: the game's own fall, half a step aside.
  K.thrown = [];
  K.trample = (A, F, { reach = 1.5, side = 0.95, far = 0.7 } = {}) => K.steps.push((s) => {
    for (const a of A) { if (a.dead || a.anim === 'idle') continue; const [al, aw] = K.I(a), way = a.owner ? -1 : 1; for (const f of F) { if (f.dead) continue; const [l, w] = K.I(f), d = (l - al) * way; if (d > -0.4 && d < reach && Math.abs(w - aw) < side) { g.kill(f, a.owner); const c = g.corpses[g.corpses.length - 1]; if (c && c.id === f.id) { const p = way * far * (0.4 + rnd() * 0.6), q = (w - aw) * 0.6 + (rnd() - 0.5) * 0.5; K.thrown.push({ c, x: c.x, y: c.y, t: s, dx: p * K.F[0] - q * K.F[1], dy: p * K.F[1] + q * K.F[0] }); } } } }
  });
  // small things of the game's camps and yards that nobody owns (names: `decor` in assets/sprites/manifest.json)
  K.decor = (name, l, w) => { g.task ||= {}; const f = (g.task.foe ||= {}); (f.dress ||= []).push([name, ...K.P(l, w)]); };
  // people who go to and fro on a way: way is a list of places of the picture; load: what they carry one way
  K.stroll = (way, n, type = 'villager', load, own = 0) => { const U = []; for (let k = 0; k < n; k++) { const q = (k * way.length) / n | 0, [x, y] = K.P(way[q][0] + rnd() * 0.8 - 0.4, way[q][1] + rnd() * 0.8 - 0.4), u = g.addUnit(Array.isArray(type) ? type[k % type.length] : type, own, x, y); u.stay = null; u.at = q; u.leg = k % 2 ? 1 : -1; U.push(u); }
    K.steps.push(() => { for (const u of U) { if (u.dead || (u.order && u.order.t === 'move')) continue; u.at += u.leg; if (u.at < 0 || u.at >= way.length) { u.leg = -u.leg; u.at += 2 * u.leg; } if (load) u.carry = u.leg > 0 || u.id % 3 ? { res: load, n: 10 } : null; const [x, y] = K.P(way[u.at][0] + (u.id % 3) * 0.4 - 0.4, way[u.at][1] + (u.id % 2) * 0.5 - 0.25); g.cmdMove([u], x, y, false); } }); return U; };
  K.fell = (U, t0, t1) => U.forEach((u, k) => { const t = t0 + (t1 - t0) * ((k * 0.618) % 1); K.steps.push((s) => { if (!u.dead && s >= t) g.kill(u, u.owner ? 0 : 1); }); });
  // ---- time
  K.each = (f) => K.steps.push(f); K.when = (t, f) => { const k = K.steps.length; K.steps.push((s) => { if (!K.did[k] && s >= t) { K.did[k] = 1; f(s); } }); };
  K.sky = (keys) => { W.sky.glow = () => null; K.weather = (s) => { let i = 0; while (i < keys.length - 2 && keys[i + 1][0] <= s) i++; const a = keys[i], b = keys[i + 1] || a, v = a === b ? 0 : Math.max(0, Math.min(1, (s - a[0]) / (b[0] - a[0]))), m = a.map((q, n) => q + (b[n] - q) * v); W.forced = m.slice(1, 5); W.soaked = { wet: m[5], pool: m[6], run: m[7] }; [W.cloud, W.wind, W.rain, W.storm, W.wet, W.pool, W.run] = m.slice(1); }; }; // second, cloud, wind, rain, storm, wet, pools, running water
  K.sky([[0, 0.15, 0.3, 0, 0, 0, 0, 0]]);
  K.flash = (...at) => { W.sky.glow = () => { for (const [t, f] of at) if (window.now >= t && window.now < t + 3) return [g.time - (window.now - t), f]; return null; }; };
  // The camera: [second, zoom, l, w], one after the other, without a corner between them. The zoom never stands quite still, so that the picture glides and does not step from one point of the screen to the next.
  // K.cuts([[0, keys], [2, keys]]): from that second on another place, a cut within the shot.
  K.cuts = (list) => { const f = list.map(([t, keys]) => { K.camera(keys); return [t, K.cam]; }); K.cam = (s) => { let c = f[0][1]; for (const [t, q] of f) if (s >= t - 1e-6) c = q; c(s); }; };
  K.camera = (keys) => {
    const at = (s) => { let i = 0; while (i < keys.length - 2 && keys[i + 1][0] <= s) i++; const a = keys[i], b = keys[i + 1], v = Math.max(0, Math.min(1, (s - a[0]) / (b[0] - a[0]))); return [Math.log(a[1]) * (1 - v) + Math.log(b[1]) * v, a[2] + (b[2] - a[2]) * v, a[3] + (b[3] - a[3]) * v]; };
    K.cam = (s) => { const m = [0, 0, 0]; for (let k = -12; k <= 12; k++) at(s + k * 0.035).forEach((q, n) => { m[n] += q / 25; }); const o = s * 1e-4; R.zoomTo = null; R.cam.zoom = Math.exp(m[0] + o); R.centerOn(...K.P(m[1], m[2])); };
  };
  K.camera([[0, 2, 0, 0], [9, 2.2, 0, 0]]);
  // ---- light: laid over the finished picture as a painter's glaze. sun: [x, y, reach, colour, strength] a low sun from a side of the picture; tone: [colour, strength] multiplied; soft: [colour, strength]; edge: how dark the corners are; haze: [colour, strength] from the top
  K.light = {}; K.grade = (s) => {
    const q = typeof K.light === 'function' ? K.light(s) : K.light, c = R.ctx, w = R.canvas.width, h = R.canvas.height; c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
    K.drawSmoke(c, s); const over = (mode, a, fill) => { c.globalCompositeOperation = mode; c.globalAlpha = a; c.fillStyle = fill; c.fillRect(0, 0, w, h); };
    if (q.gain) over('color-dodge', 1, q.gain); // brighter as a lens does it, black stays black
    if (q.tone) over('multiply', q.tone[1], q.tone[0]);
    if (K.lamps) K.lamps(c, w, h, s);
    if (q.soft) over('soft-light', q.soft[1], q.soft[0]);
    if (q.haze) { const f = c.createLinearGradient(0, 0, 0, h); f.addColorStop(0, q.haze[0]); f.addColorStop(q.haze[2] || 0.75, 'rgba(255,255,255,0)'); over('source-over', q.haze[1], f); }
    if (q.sun) { const [x, y, r, col, a] = q.sun, f = c.createRadialGradient(x * w, y * h, 0, x * w, y * h, r * w); f.addColorStop(0, col); f.addColorStop(1, 'rgba(0,0,0,0)'); over('screen', a, f); }
    if (q.edge) { const f = c.createRadialGradient(w / 2, h / 2, h * 0.45, w / 2, h / 2, w * 0.62); f.addColorStop(0, 'rgba(10,6,4,0)'); f.addColorStop(1, 'rgba(10,6,4,1)'); over('source-over', q.edge, f); }
    c.restore();
  };
  // The smoke of a volley hangs over the men for some breaths and drifts away; the clouds are the game's own.
  { const S = [], M = R.bits.feats; K.smoke = (l, w, size = 1.5, up = 26) => S.push({ t: window.now, p: K.T(l, w), size, up, k: S.length });
    K.gunsmoke = (u, big = 1, up = 30) => { const a = (u.dir ?? 1) * Math.PI / 4, [l0, w0] = K.I(u), [l1, w1] = K.I({ x: u.x + Math.cos(a), y: u.y + Math.sin(a) }); for (let n = 0; n < 9; n++) K.when(window.now + n * 0.035, () => { const d = (1.5 + n * 0.42) * big ** 0.5, s = (K.rnd() - 0.5) * n * 0.16; K.smoke(l0 + (l1 - l0) * d - (w1 - w0) * s, w0 + (w1 - w0) * d + (l1 - l0) * s, (0.7 + n * 0.17 + K.rnd() * 0.3) * big, up + n * 3 + K.rnd() * 8); }); };
    K.drawSmoke = (c, s) => { const z = R.cam.zoom, k = R.canvas.width / 1920, LIFE = 3.6; if (!M || !M.cells) return; for (const q of S) { const a = s - q.t; if (a < 0 || a > LIFE) continue; const [x, y] = R.project(...q.p), C = M.cells['smoke' + (q.k % 3)], at = Math.min(C.length - 1.001, (0.03 + 0.97 * a / LIFE) ** 0.6 * C.length), i = Math.floor(at), e = q.size * 1.25 / M.cells.smokePixel; c.save(); c.scale(k * z, k * z); { const own = Math.sin(q.k * 12.9) * 0.5 + 0.5; c.translate(x / z + a * (5 + own * 16), y / z - q.up - a * (3 + own * 10)); } c.scale(q.k % 6 > 2 ? -1.25 : 1.25, 0.85); for (const [n, v] of [[i, 1], [i + 1, at - i]]) { const f = C[n]; if (!f) continue; c.globalAlpha = 0.6 * Math.min(1, a * 9) * Math.max(0, 1 - a / LIFE) ** 0.8 * v; c.drawImage(M.smokes, f[0], f[1], f[2], f[3], -f[4] * e, -f[5] * e, f[2] * e, f[3] * e); } c.restore(); } }; }
  // ----
  { const none = document.createElement('canvas'); none.width = none.height = 1; R.sprites.bloodPool = () => none; const f = R.bits.ground.bind(R.bits); R.bits.ground = (...a) => { R.bits.splats.length = 0; f(...a); }; const fl = R.bits.flash.bind(R.bits); R.bits.flash = (n, ...a) => (n === 'prick' || n === 'slash' || n === 'stab' ? null : fl(n, ...a)); Object.defineProperty(W, 'q', { get: () => 1, set: () => {} }); } // no blood in the film, neither on the ground nor in the air at a blow; the whole rain, however slow the machine is that films (what is painted under the fallen: film.cjs, FILM)
  K.quiet = true; // no animal of the land where men fight
  K.at = (s) => { window.now = s; for (const e of g.ents) if (!e.nofall && e.kind === 'unit' && (e.def.cls === 'cav' || e.def.cls === 'elephant')) { e.nofall = true; e.maxHp *= 200; e.hp = e.maxHp; } /* no horse and no elephant falls in the film */ if (K.quiet) { if (L.groups) L.groups.length = 0; if (L.air) L.air.length = 0; } K.weather(s); for (const f of K.steps) f(s); for (const q of K.thrown) { const v = 1 - (1 - Math.min(1, (s - q.t) / 0.5)) ** 3; q.c.x = q.x + q.dx * v; q.c.y = q.y + q.dy * v; } K.cam(s); };
  K.count = () => { const n = [0, 1].map((o) => g.ents.filter((e) => e.kind === 'unit' && e.owner === o && !e.dead)), z = R.cam.zoom, inside = (e) => { const [x, y] = R.project(e.x, e.y); return x > 0 && x < 1920 && y > 0 && y < 1100; }; return { men: n.map((l) => l.length).join(' v '), seen: n.map((l) => l.filter(inside).length).join(' v '), idle: n.map((l) => l.filter((u) => inside(u) && u.anim === 'idle').length).join(' v '), fallen: g.corpses.length, zoom: +z.toFixed(2), ...(K.lead ? { lead: K.spot(K.lead) } : {}), man: +((R.sprites.unitTop('swordsman') * z) / 1080).toFixed(3), elephant: +((R.sprites.unitTop('elephant') * z) / 1080).toFixed(3) }; };
  // all pictures that will be needed are fetched before the first one is taken
  K.need = /^$/; K.ready = async () => {
    const S = R.sprites, m = S.man, want = new Set(); for (const grp of ['falls', 'hurts', 'rises', 'hearths']) for (const k in m[grp] || {}) if (K.need.test(k)) want.add(m[grp][k].file);
    for (const e of g.ents) if (e.kind === 'unit') { const q = m.units[e.type] || m.units[e.def.art]; if (q) for (const f of q.files || [q.file]) want.add(f); }
    for (let n = 0; n < 300; n++) { let left = 0; for (const f of want) if (!S.sheet(f)) left++; if (!left) break; await new Promise((k) => setTimeout(k, 150)); }
    for (const n in W.runs) W.film({ file: n + '.png' }); K.at(-(window.BEFORE || 0)); for (let k = 0; k < 5; k++) { try { R.draw(g, app.view, 1, 0.02); } catch (e) { console.log(e.message); } await new Promise((q) => setTimeout(q, 700)); }
  };
})()
