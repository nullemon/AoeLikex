// The living river of the film: a switch of a shot,   river: 'deep'   beside `battle` and `seconds` (film.cjs reads it). Deep green-blue to olive, darkest in the middle, clear and stony only at the edges,
// no hard line between shallow and deep, dark threads and glints of the sky that run with the stream, soft rings round the legs of whoever wades. No white foam.
//   wade: false     beside it, if a shot paints its own waders.      K.river (what runs on the water) and K.wade (a wader's picture) may be replaced in the shot's lay().
// Nothing of the game is changed: `film` are the pieces the film's own server hands out otherwise, `page` runs in the page after kit.js and before the shot is laid out.
const paint = (mode, col) => `g.globalCompositeOperation = '${mode}'; g.fillStyle = '${col}'; g.fillRect(0, 0, c.width, c.height);`;
exports.deep = {
  film: {
    '/js/ground.js': [['F.ford[k] = T[k] === T_FORD ? 1 : 0; }', "F.ford[k] = T[k] === T_FORD ? 1 : 0; } for (let t = 0; t < 4; t++) { const was = Float32Array.from(F.ford); for (let k = N + 1; k < n - N - 1; k++) if (T[k] === T_WATER) F.ford[k] = Math.max(was[k], 0.78 * Math.max(was[k - 1], was[k + 1], was[k - N], was[k + N]) - 0.04); }"]], // the ground sinks away slowly beside the ford
    '/js/water.js': [ // the moving surface: its waves stay, its turquoise goes
      ["c.getContext('2d').drawImage(img, 0, -f * c.height);", `{ const g = c.getContext('2d'); g.drawImage(img, 0, -f * c.height); ${paint('saturation', '#808080')} g.globalCompositeOperation = 'soft-light'; g.drawImage(c, 0, 0); ${paint('color', '#48707c')} ${paint('multiply', '#c2d2d0')} }`],
      ['if (x1 > 0 && y1 > 0 && x < vw && y < vh) ctx.drawImage(foam.c', 'if (x1 > 0 && y1 > 0 && x < vw && y < vh && (ctx.globalAlpha = 0.2)) ctx.drawImage(foam.c'], // the lapping at the shore is only a breath
      ['ctx.setTransform(m); ctx.imageSmoothingQuality = blend;', 'ctx.setTransform(m); ctx.imageSmoothingQuality = blend; ctx.globalAlpha = 0.34;'], // round the stones no white water
      ['w / d, h / d); ctx.restore(); }\n  }\n}', 'w / d, h / d); ctx.restore(); }\n  }\n  ctx.globalAlpha = 1;\n}'],
    ],
    '/js/groundfill.js': [ // seen from below: the bed fades slowly under olive water into the dark
      ['(edge - 0.5) * 2.3 *', '(edge - 0.5) * 1.95 *'], ['(ford + wob * 0.5 - 0.16) * 1.35))', '(ford + wob * 0.7 + 0.02) * 0.85))'], ['dep *= 1 - 0.74 * ff;', 'dep *= 1 - 0.72 * ff * ff * (3 - 2 * ff);'],
      ['const deep = 0.30 * dep * dep * (3 - 2 * dep), silt = 0.42 * Math.exp(-dep * 2.2), bed = 0.94 * Math.exp(-dep * (4.6 - ff * 0.6))', 'const deep = 0.50 * dep * dep * (3 - 2 * dep), silt = 0.50 * Math.exp(-dep * 1.7), bed = 0.94 * Math.exp(-dep * (4.3 - ff * 0.9))'],
      ['let R_ = 34 * deep, G_ = 146 * deep, B_ = 178 * deep, al = deep;', 'let R_ = 28 * deep, G_ = 68 * deep, B_ = 80 * deep, al = deep;'],
      ['R_ = R_ * (1 - silt) + 126 * silt; G_ = G_ * (1 - silt) + 214 * silt; B_ = B_ * (1 - silt) + 204 * silt;', 'R_ = R_ * (1 - silt) + 88 * silt; G_ = G_ * (1 - silt) + 120 * silt; B_ = B_ * (1 - silt) + 100 * silt;'],
    ],
    '/js/render.js': [['drawTide(ctx, this.', 'if (window.K && K.river) K.river(ctx, game.time, left, right, top, bottom); drawTide(ctx, this.'], ['this.blit(ctx, e.yard ? inCourt(', '(window.K && K.wade && K.wade(this, ctx, e, f)) || this.blit(ctx, e.yard ? inCourt(']],
  },
  page: async (wade) => {
    const { g, M, R } = K, N = M.size, { rivers } = await import('/js/water.js'), rnd = mk(77), HW = 32, HH = 16;
    const kind = (x, y) => { const i = Math.floor((y / HH + x / HW) / 2), j = Math.floor((y / HH - x / HW) / 2); return M.inside(i, j) ? M.terrain[M.idx(i, j)] : 0; }; // x, y: map pixels
    const pieces = (rivers(M) || { pieces: [] }).pieces, clips = new Map();
    // threads and glints: each belongs to a piece of the river and runs along it, from piece to piece
    let far = 0; const run = pieces.map((o) => { const q = { o, from: o.first ? (far = 0) : far }; far += o.l; return q; });
    const T = Array.from({ length: 900 }, () => [rnd(), rnd(), rnd(), rnd(), rnd()]), width = (o) => o.half - 2.4 * 45.25;
    const at = (o, u, w) => [o.a + o.x * u - o.y * w, (o.b + o.y * u + o.x * w) / 2];
    const place = (k, u, w) => { while (k < run.length - 1 && u > run[k].o.l && !run[k + 1].o.first) { u -= run[k].o.l; k++; } return at(run[k].o, u, w); };
    const lens = (c, k, u, w, l, d, a) => { d *= 1 - 0.62 * Math.abs(run[k].o.y); /* a stream that runs down the picture is not foreshortened across */ c.beginPath(); for (let n = 0; n <= 10; n++) { const v = n / 10; c[n ? 'lineTo' : 'moveTo'](...place(k, u + l * v, w + 5 * Math.sin((u + l * v) * 0.03 + a) - d * Math.sin(v * Math.PI))); } for (let n = 10; n >= 0; n--) { const v = n / 10; c.lineTo(...place(k, u + l * v, w + 5 * Math.sin((u + l * v) * 0.03 + a) + d * Math.sin(v * Math.PI))); } c.fill(); };
    K.river = (c, t, x0, x1, y0, y1) => {
      const near = []; run.forEach((q, k) => { const o = q.o; if (o.x1 > x0 - 200 && o.x0 < x1 + 200 && o.y1 > y0 - 200 && o.y0 < y1 + 200) near.push(k); }); if (!near.length) return;
      c.save(); c.lineCap = c.lineJoin = 'round';
      // the deep: a broad shadow along the middle, faint at the fords, soft at its edge because it is laid on many times
      for (const k of near) { const o = run[k].o, W = width(o); for (let n = 0; n < 4; n++) { const u = o.l * (n + 0.5) / 4, [x, y] = at(o, u, 0), f = kind(x, y) === 2 ? 1 : 0.15; for (let m = 1; m <= 6; m++) { const r = W * (0.30 + m * 0.13); c.globalAlpha = 0.028 * f; c.fillStyle = '#04140f'; c.save(); c.translate(x, y); c.scale(1, 0.5); c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill(); c.restore(); } } }
      const wet = (x, y, m) => kind(x, y) >= 2 && kind(x - m, y) >= 2 && kind(x + m, y) >= 2 && kind(x, y - m / 2) >= 2 && kind(x, y + m / 2) >= 2;
      for (const k of near) { const q = run[k], o = q.o, W = width(o) * 0.92, LAP = 2240; // every thread lives on a round of so many pixels and comes by again
        for (let n = 0; n < 900; n++) { const [a, b, e, d, h] = T[n], w = (b * 2 - 1) * W, v = 34 * (1.15 - 0.6 * Math.abs(b * 2 - 1)) * (0.85 + e * 0.3), s = (a * LAP + t * v) % LAP, u = ((s - q.from) % LAP + LAP) % LAP; if (u >= o.l) continue;
          const [x, y] = at(o, u, w); if (!wet(x, y, 26)) continue; const shoal = kind(x, y) === 3 ? 0.55 : 1;
          if (n % 8 < 3) { c.globalAlpha = 0.30 * shoal * Math.min(1, h + 0.4); c.fillStyle = '#071b16'; lens(c, k, u, w, 30 + d * 70, 0.8 + e * 1.7, a * 6); } // dark threads
          else if (n % 8 < 5) { c.globalAlpha = 0.24 * shoal * (0.6 + 0.4 * Math.sin(t * 1.3 + a * 40)); c.fillStyle = '#b4d0c8'; lens(c, k, u, w, 26 + d * 60, 1.0 + e * 2.6, a * 6); } // the pale sky
          else { const f = Math.sin(t * 3.3 + h * 40); if (f > 0) { c.globalAlpha = 0.62 * f * (0.6 + 0.4 * shoal); c.fillStyle = '#e4efe6'; lens(c, k, u, w, 6 + d * 15, 0.85, a * 6); } } } } // glints
      c.restore(); };
    if (!wade) return;
    // whoever wades sinks a little, the water closes softly over the legs, and rings run out from him
    const depth = (x, y) => { let s = 0; for (const [a, b] of [[0, 0], [0.6, 0], [-0.6, 0], [0, 0.6], [0, -0.6]]) { const i = Math.floor(x + a), j = Math.floor(y + b); if (M.inside(i, j) && M.terrain[M.idx(i, j)] >= 2 && !(M.deck && M.deck[M.idx(i, j)])) s++; } return s / 5; };
    K.wade = (r, c, e, f) => { if (e.kind !== 'unit' || !f || e.def.boat || e.def.wet || e.up) return false; const v = depth(e.x, e.y); if (v < 0.15) return false; const big = e.def.cls === 'elephant' ? 2 : e.def.cls === 'cav' ? 1 : 0, sink = [5, 8, 11][big] * v, y = e.sy + [1, 2, 4][big], t = g.time * 5 + e.id, a = ((f.dir ?? e.dir) * Math.PI) / 4, hx = Math.cos(a) - Math.sin(a), hy = (Math.cos(a) + Math.sin(a)) / 2, tilt = big && Math.abs(hx) > 0.5 ? Math.max(-0.4, Math.min(0.4, (hy / hx) * 0.75)) : 0;
      const wide = [9, 21, 30][big]; c.save(); for (let n = 0; n < 4; n++) { const q = (g.time * 0.75 + n / 4 + e.id * 0.37) % 1, w = wide * (0.75 + q * 0.95); c.lineWidth = 1.5 - q * 0.8; c.globalAlpha = (n % 2 ? 0.30 : 0.38) * v * (1 - q) * Math.min(1, q * 6); c.strokeStyle = n % 2 ? '#c6d8d0' : '#08201a'; c.beginPath(); c.ellipse(e.sx - hx * 5 * q, y - hy * 5 * q, w, w * 0.42, 0, 0, 7); c.stroke(); } c.restore();
      c.save(); c.beginPath(); c.moveTo(e.sx - 160, y - 320); c.lineTo(e.sx + 160, y - 320); for (let n = 32; n >= -32; n--) c.lineTo(e.sx + n * 5, y + n * 5 * tilt + Math.sin(n * 0.9 + t) * 0.9); c.closePath(); c.clip(); r.blit(c, f, e.sx, e.sy + sink); c.restore(); return true; };
    { const puff = R.bits.puff.bind(R.bits); R.bits.puff = (x, y, a, how, big, more) => (how === 'water' ? puff(x, y, a * 0.35, how, false, more) : puff(x, y, a, how, big, more)); } // drops, no foam
  },
};
