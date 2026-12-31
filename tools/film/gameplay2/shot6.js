// 6. Boats, few of them: ours drives its bow into the side of an enemy before the coast of Odisha; one of theirs is already going down, two come up, two of ours follow. Eight in all, open water round each. Deep green-blue sea with a slow swell, palms and a village on the shore.
module.exports = { place: 'odisha', seconds: 4, before: 2.6,
  // only for this shot: deep water in place of the flat turquoise, and a swell that moves under the boats (K.river)
  film: {
    '/js/water.js': [["c.getContext('2d').drawImage(img, 0, -f * c.height);", "{ const g = c.getContext('2d'); g.drawImage(img, 0, -f * c.height); g.globalCompositeOperation = 'soft-light'; g.drawImage(c, 0, 0); g.globalCompositeOperation = 'multiply'; g.fillStyle = '#7fb0ad'; g.fillRect(0, 0, c.width, c.height); }"]],
    '/js/groundfill.js': [['let R_ = 34 * deep, G_ = 146 * deep, B_ = 178 * deep, al = deep;', 'let R_ = 8 * deep, G_ = 70 * deep, B_ = 92 * deep, al = deep;']],
    '/js/render.js': [['drawTide(ctx, this.', 'if (window.K && K.river) K.river(ctx, game.time); drawTide(ctx, this.']],
  },
  lay: async (K) => {
  const { g, M, R } = K, { lies } = await import('/js/boats.js'); K.empty(); K.C = K.P(33, 61); K.age(4);
  const ship = (t, own, l, w, d = own ? 3 : 7, k = 1) => { const U = K.U[t]; for (let r = 0; r < 4; r += 0.4) for (let a = 0; a < 6.28; a += 0.5) { const [x, y] = K.T(l + Math.cos(a) * r, w + Math.sin(a) * r); if (lies(M, U, x, y, d)) { const u = g.addUnit(t, own, x, y); u.stay = null; u.dir = d; u.vel = 2; u.def = Object.assign(Object.create(u.def), { speed: u.def.speed * k }); return u; } } return null; };
  const lead = ship('galbat', 0, -10.6, 0, 7, 1.35), a = [lead, ship('warboat', 0, -16, -6), ship('warboat', 0, -23, 3.6), ship('rivergalbat', 0, -11.5, 9.2, 7, 0.8)], hit = ship('rivergalbat', 1, 3.4, -2.6, 1, 0.42), lost = ship('galbat', 1, 7.6, -8.2, 2), b = [hit, lost, ship('rivergalbat', 1, 21, 4.6), ship('warboat', 1, 21, -3.6)];
  K.tough([...a, ...b], 6); const to = (u, l, w) => u && g.cmdMove([u], ...K.T(l, w), false);
  K.when(-9, () => { to(lead, 9, 0.2); to(a[1], 6, -5.4); to(a[2], 1, 3.6); to(a[3], 12, 9.2); to(hit, 3.4, 9); to(b[2], 12.5, 4.6); to(b[3], 11.5, -4); });
  K.when(-0.7, () => { if (lost && !lost.dead) g.kill(lost, 0); }); for (const [u, t] of [[a[3], 0.35], [b[2], 0.8], [a[1], 2.5]]) K.when(t, () => { if (u && !u.dead) K.gunsmoke(u, 0.6, 16); });
  { let done = 0; K.each((s) => { if (done || !hit || hit.dead || s < 0.4) return; const [l, w] = K.I(lead), [hl, hw] = K.I(hit); if (hl - l < lead.def.long / 2 + 1.0) { done = 1; K.contact = s; g.kill(hit, 0); for (let n = 0; n < 34; n++) { const q = K.rnd() * 6.28, r = K.rnd() * 1.2; R.bits.chip(['wood', 'splint', 'wood', 'bark'][n % 4], hit.x + Math.cos(q) * r, hit.y + Math.sin(q) * r, 0.2 + K.rnd() * 0.9, q, 0.6 + K.rnd() * 2, 1.2 + K.rnd() * 2.6); } for (let n = 0; n < 9; n++) R.bits.puff(hit.x + (K.rnd() - 0.5) * 2, hit.y + (K.rnd() - 0.5) * 2, 0.9 + K.rnd() * 0.6, 'water'); lead.def = Object.assign(Object.create(lead.def), { speed: 1.1 }); } }); }
  for (const [l, w, k] of [[-2, -17, 0], [3, -19, 1], [8, -21, 2], [13, -23, 0], [-7, -14, 2]]) K.house('house', l, w, { owner: 1, r: 4, look: k });
  // ---- the living sea: long swells, dark and light, that run slantwise to the shore; glints on their backs. Only where the water is open; in map pixels.
  { const HW = 32, HH = 16, at = (x, y) => [(x - y) * HW, (x + y) * HH], N = M.size, open = new Path2D(), [cx, cy] = K.C, wet = (i, j) => M.inside(i, j) && M.terrain[j * N + i] === 2;
    for (let j = Math.floor(cy) - 30; j < cy + 30; j++) for (let i = Math.floor(cx) - 30; i < cx + 30; i++) { let all = true; for (let q = -1; q <= 1 && all; q++) for (let p = -1; p <= 1; p++) if (!wet(i + p, j + q)) { all = false; break; } if (!all) continue; const P = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(([x, y]) => at(x, y)); open.moveTo(...P[0]); for (const p of P.slice(1)) open.lineTo(...p); open.closePath(); }
    const [X0, Y0] = at(cx, cy), rnd = mk(77), S = Array.from({ length: 150 }, () => ({ x: rnd() * 1900 - 950, y: rnd() * 1100 - 550, l: 50 + rnd() * 130, h: 4 + rnd() * 9, v: 9 + rnd() * 10, a: rnd() * 6.28, d: rnd() < 0.55 })), G = Array.from({ length: 420 }, () => ({ x: rnd() * 1900 - 950, y: rnd() * 1100 - 550, l: 3 + rnd() * 9, a: rnd() * 6.28, f: 1.6 + rnd() * 2.4 }));
    const lens = (c, x, y, l, h, t) => { c.beginPath(); c.moveTo(x - l, y + l * 0.12); c.quadraticCurveTo(x + Math.sin(t) * l * 0.2, y - h, x + l, y - l * 0.12); c.quadraticCurveTo(x + Math.sin(t) * l * 0.2, y + h * 0.7, x - l, y + l * 0.12); c.fill(); };
    K.river = (c, t) => { c.save(); c.clip(open); for (const s of S) { const u = ((s.x + 950 + t * s.v) % 1900) - 950, e = Math.min(1, (950 - Math.abs(u)) / 120), b = 0.75 + 0.25 * Math.sin(t * 0.8 + s.a); c.globalAlpha = (s.d ? 0.17 : 0.12) * e * b; c.fillStyle = s.d ? '#04303f' : '#a8e4dc'; for (const k of [1, 0.66, 0.36]) lens(c, X0 + u, Y0 + s.y + Math.sin(t * 0.9 + s.a) * 3, s.l * k, s.h * k * 1.6, t * 0.7 + s.a); }
      for (const s of G) { const f = Math.sin(t * s.f + s.a); if (f < 0.25) continue; const u = ((s.x + 950 + t * 12) % 1900) - 950; c.globalAlpha = 0.6 * (f - 0.25); c.fillStyle = '#f4fbef'; lens(c, X0 + u, Y0 + s.y, s.l, 1.1, s.a); } c.restore(); c.globalAlpha = 1; }; }
  K.sky([[0, 0.12, 0.75, 0, 0, 0, 0, 0]]);
  K.camera([[-0.4, 1.9, -1.6, -2.6], [1.3, 2.5, 0.8, -1], [2.6, 3, 2.6, -0.2], [4.4, 3.05, 4, 0]]);
  K.light = { tone: ['#fff1d2', 0.45], sun: [0.92, -0.15, 0.9, '#fff0c0', 0.3], edge: 0.25 };
  return { a: a.map((u) => u && u.type), b: b.map((u) => u && u.type) };
} };
