// 5. The monsoon: a small troop holds a wooden bridge over a swollen brown river. Bajiprabhu Deshpande cuts his way forward on the planks, riders wade through the ford beside it, archers on the bank loose together.
// About forty people in five groups, each with one thing to do; water and wet meadow fill the rest. The land: the river Daya in Odisha, two tiles wider than in the game; the bridge is the game's own wooden one.
module.exports = { battle: 'kalinga', seconds: 4, before: 2.2,
  // only for this shot: thick brown water through which no bed is seen, and riders who sink into it (K.wade below)
  film: {
    '/js/water.js': [["c.getContext('2d').drawImage(img, 0, -f * c.height);", "{ const g = c.getContext('2d'); g.drawImage(img, 0, -f * c.height); g.globalCompositeOperation = 'saturation'; g.fillStyle = '#808080'; g.fillRect(0, 0, c.width, c.height); g.globalCompositeOperation = 'soft-light'; g.drawImage(c, 0, 0); g.globalCompositeOperation = 'color'; g.fillStyle = '#8a6238'; g.fillRect(0, 0, c.width, c.height); }"]],
    '/js/groundfill.js': [['let R_ = 34 * deep, G_ = 146 * deep, B_ = 178 * deep, al = deep;', 'let R_ = 104 * deep, G_ = 74 * deep, B_ = 44 * deep, al = deep;'], ['R_ = R_ * (1 - silt) + 126 * silt; G_ = G_ * (1 - silt) + 214 * silt; B_ = B_ * (1 - silt) + 204 * silt;', 'R_ = R_ * (1 - silt) + 142 * silt; G_ = G_ * (1 - silt) + 106 * silt; B_ = B_ * (1 - silt) + 66 * silt;'], ['dep *= 1 - 0.74 * ff;', 'dep = Math.min(1, dep * 1.5); dep *= 1 - 0.35 * ff;']],
    '/js/bridgeview.js': [['q.img = img; })', "const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d'), wet = file.includes('_water'), over = (m, s) => { g.globalCompositeOperation = m; g.fillStyle = s; g.fillRect(0, 0, c.width, c.height); }; g.drawImage(img, 0, 0); if (wet) { over('color', '#7a5634'); over('multiply', '#a08468'); } else { over('saturation', 'rgba(128,128,128,0.35)'); over('multiply', '#8f8379'); } g.globalCompositeOperation = 'destination-in'; g.drawImage(img, 0, 0); q.img = c; })"]], // wet planks; brown water under them
    '/js/render.js': [['this.blit(ctx, e.yard ? inCourt(', '(window.K && K.wade && K.wade(this, ctx, e, f)) || this.blit(ctx, e.yard ? inCourt(']],
  },
  lay: async (K) => {
  const { g, M, R } = K, N = M.size; K.empty(); K.age(3); K.C = [171.5, 178.5]; K.face(6); K.war(); K.marks((m) => Math.hypot(m.x - K.C[0], m.y - K.C[1]) < 30);
  // ---- the land: the river one tile wider on either side, the bridge over it
  const T = M.terrain; for (let i = 150; i < 200; i++) { let a = 0, b = 0; for (let j = 170; j < 188; j++) if (T[j * N + i] >= 2) { a = a || j; b = j; } if (a) for (const [j, q] of [[a - 1, a], [b + 1, b]]) T[j * N + i] = T[q * N + i]; }
  K.gone((e) => e.kind === 'node' && T[M.idx(Math.floor(e.x), Math.floor(e.y))] >= 2); K.gone((e) => { const [l, w] = K.I(e); return e.kind === 'node' && Math.abs(w) < 5 && Math.abs(l) < 13; });
  M.ground = null; M.deep = null; M.waters = null; if (M.wash) { const W = Float32Array.from(T, (t) => (t >= 2 ? 1 : 0)); for (let j = 165; j < 192; j++) for (let i = 145; i < 205; i++) { let s = 0; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) s += W[(j + b) * N + i + a] * (a ? 1 : 2) * (b ? 1 : 2); M.wash[j * N + i] = s / 16; } }
  (await import('/js/bridges.js')).lay(M, [['wood', 169, 173, 'y', 12]]); R.chunks.clear(); R.lows.clear(); (await import('/js/ground.js')).groundFields(M).rapids.length = 0;
  K.wild(-16, 18, -16, 18, 0.62);
  { const D = (await import('/js/tallgrass.js')).meadow(M), old = D.like, bare = (x, y) => { const [l, w] = K.I({ x, y }); return (Math.abs(w) < 4.4 && Math.abs(l) < 9) || (l < -6 && l > -13 && w > 0.5 && w < 7) || (l > 6.4 && l < 9 && w < -3 && w > -8); }; D.like = (x, y) => (bare(x, y) ? -1 : old(x, y)); for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) if (bare(i + 0.5, j + 0.5)) D.tiles[j * N + i] = 0; } // no grass through the planks, nor over the archers
  for (const [l, w] of [[-13.4, 1.2], [-14.2, 2.4], [-7.5, 14.6], [-8.6, 15.4], [6.6, -8.4], [9.5, 2.6]]) { const [x, y] = K.T(l, w); K.node('tree', Math.floor(x), Math.floor(y)); }
  // ---- the people. K.T(l, w): l towards the far bank, w downstream
  const put = (t, own, L, dir) => L.map(([l, w]) => K.man(Array.isArray(t) ? t[(Math.abs(l * 7 + w * 3) | 0) % t.length] : t, own, l, w, dir)).filter(Boolean);
  const hero = K.man('bajiprabhu', 0, -3.4, 0.2), ours = put('mavala', 0, [[-4.2, -1.3], [-4.4, 1.4], [-5.4, -0.4], [-6.2, 0.9], [-6.8, -1.2]]);
  const foe = put('spearman', 1, [[2.4, -0.2], [2.9, 1.2], [3.1, -1.4], [4.6, 0.5], [5.4, -0.9], [6.6, 0.8], [8.2, -0.4], [9.4, 1.1]]);
  const ride = put('horseman', 1, [[4.7, 7.4], [5.5, 9.4], [6.2, 5.6], [6.9, 11.3], [9.8, 8.4], [10.8, 10.4], [12.4, 7]]);
  const post = [[-5.1, 5.7], [-4.9, 7.1], [-4.8, 8.4], [-4.9, 9.7], [-5.2, 11.1]], pikes = put('spearman', 0, post.map(([l, w], k) => [l - 3.2 - ((k * 0.618) % 1) * 1.6, w - 0.7 + (k % 2) * 0.5])), bows = put('archer', 0, [[-9.6, 2.2], [-9.9, 3.3], [-10.0, 4.4], [-9.9, 5.5], [-10.9, 2.8], [-11.2, 3.9], [-11.1, 5.0]]);
  const far = put('spearman', 1, [[11.6, -4.4], [12.4, -3.2], [13.2, -4.3], [14.1, -3.1]]); // more of the others, running to the bridge
  K.tough([hero], 9); K.tough(ours, 5); K.tough(foe, 0.6); K.tough(pikes, 5); K.hold(bows);
  for (const u of bows) u.def = Object.assign(Object.create(u.def), { range: 13, cooldown: 2.0 });
  K.when(-9, () => { K.go([hero, ...ours], 9, 0, true); K.go(foe, -10, 0, true); });
  ride.forEach((u, k) => { K.when(-9, () => K.go([u], -13.5, 0, false)); });
  K.each(() => { for (const u of ride) if (!u.dead) { const v = K.depth(u.x, u.y); if (!u.dry) { u.dry = u.def; u.def = Object.create(u.def); } u.def.speed = u.dry.speed * (1 - 0.42 * v) * (ride.indexOf(u) > 3 ? 0.82 : 1); } });
  for (const t of [-1.6, 0.45, 2.5]) K.when(t, () => { for (const u of bows) { u.cd = 0; } K.against(bows, ride); });
  K.when(-9, () => far.forEach((u, k) => g.cmdMove([u], ...K.T(2.6 + k * 0.7, -1 + (k % 2) * 1.2), true)));
  // the five spears run down to the edge of the water, brace, and strike when a horse is before them; each rider has his own way and his own man
  pikes.forEach((u, k) => { u.def = Object.assign(Object.create(u.def), { speed: 2.6 }); K.when(-1.3 + ((k * 0.381) % 1) * 0.5, () => { u.firm = 0; g.cmdMove([u], ...K.T(...post[k]), false); }); });
  const wait = new Set([...pikes, ...bows]), pic = R.sprites.unitFrame.bind(R.sprites); R.sprites.unitFrame = (type, own, dir, anim, a, v, u, ...q) => pic(type, own, dir, u && wait.has(u) && anim === 'idle' ? 'guard' : anim, a, v, u, ...q);
  K.each(() => { pikes.forEach((u) => { if (u.dead || u.path || u.struck) return; u.dir = 6; u.firm = 1; const f = ride.find((h) => Math.hypot(h.x - u.x, h.y - u.y) < 1.75); if (f) { u.struck = 1; u.firm = 0; g.cmdAttack([u], f); } }); });
  { const lane = [7.4, 9.5, 5.6, 11.4, 8.4, 10.4, 6.6]; K.each(() => ride.forEach((h, k) => { if (h.dead || h.set || h.anim !== 'walk') return; const d = Math.max(-0.012, Math.min(0.012, (lane[k] - K.I(h)[1]) * 0.05)); h.x += d; if (K.depth(h.x, h.y) > 0.4) h.dir = 2; })); }
  ride.slice(0, 4).forEach((h, k) => K.each(() => { if (!h.set && K.I(h)[0] < -1.6) { h.set = 1; g.cmdAttack([h], pikes[[1, 3, 0, 4][k]]); } }));
  { const puff = R.bits.puff.bind(R.bits); R.bits.puff = (x, y, a, how, ...q) => (how === 'water' ? undefined : puff(x, y, a, how, ...q)); } // no white foam in brown water
  // ---- in the water: how deep, 0 at the bank to 1; the horse sinks to its belly and the brown water closes over the legs
  K.depth = (x, y) => { let s = 0; for (const [a, b] of [[0, 0], [0.7, 0], [-0.7, 0], [0, 0.7], [0, -0.7], [0, 1.2], [0, -1.2]]) { const k = M.idx(Math.floor(x + a), Math.floor(y + b)); if (T[k] >= 2 && !M.deck[k]) s++; } return s / 7; };
  K.wade = (r, c, e, f) => { const v = K.depth(e.x, e.y); if (v < 0.15 || !f || (M.deck[M.idx(Math.floor(e.x), Math.floor(e.y))])) return false; const big = e.def.cls === 'cav', sink = (big ? 21 : 11) * v, y = e.sy + (big ? 2 : 1), t = g.time * 5 + e.id, a = ((f.dir ?? e.dir) * Math.PI) / 4, hx = Math.cos(a) - Math.sin(a), hy = (Math.cos(a) + Math.sin(a)) / 2, tilt = big && Math.abs(hx) > 0.5 ? Math.max(-0.4, Math.min(0.4, (hy / hx) * 0.75)) : 0;
    c.save(); c.beginPath(); c.moveTo(e.sx - 120, y - 260); c.lineTo(e.sx + 120, y - 260); for (let n = 24; n >= -24; n--) c.lineTo(e.sx + n * 5, y + n * 5 * tilt + Math.sin(n * 0.9 + t) * 1.1); c.closePath(); c.clip(); r.blit(c, f, e.sx, e.sy + sink); c.restore();
    c.save(); c.lineWidth = 1.3; for (let n = 0; n < 3; n++) { const q = ((g.time * 0.9 + n / 3 + e.id * 0.37) % 1), w = (big ? 24 : 11) * (0.8 + q * 0.7); c.globalAlpha = 0.34 * v * (1 - q); c.strokeStyle = n % 2 ? '#d9bd92' : '#4a321c'; c.beginPath(); c.ellipse(e.sx, y, w, w * 0.4, 0, 0, 7); c.stroke(); } c.restore(); return true; };
  // ---- grey light, heavy rain, no lightning
  K.sky([[-9, 0.7, 1, 1, 0.12, 1, 0.8, 1], [9, 0.7, 1, 1, 0.12, 1, 0.85, 1]]);
  K.camera([[-0.4, 1.9, 2.5, 2.3], [4.1, 2.45, 1.5, 1.5]]);
  K.light = { gain: '#404040', tone: ['#b0bec8', 0.36], edge: 0.3 }; K.lamps = (c, w, h) => { c.globalCompositeOperation = 'saturation'; c.globalAlpha = 0.26; c.fillStyle = '#808080'; c.fillRect(0, 0, w, h); }; K.lead = hero;
  return K.count();
} };
