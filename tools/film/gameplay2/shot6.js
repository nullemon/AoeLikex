// 6. Boats: a line of them strikes the enemy's before the coast of Odisha, turquoise water, palms and a village on the shore; one breaks and goes down.
module.exports = { place: 'odisha', seconds: 4, before: 2.6, lay: async (K) => {
  const { g } = K, { lies } = await import('/js/boats.js'); K.empty(); K.C = K.P(33, 61); K.age(4);
  const ship = (t, own, l, w) => { const U = K.U[t], d = own ? 3 : 7; for (let r = 0; r < 5; r += 0.4) for (let a = 0; a < 6.28; a += 0.5) { const [x, y] = K.T(l + Math.cos(a) * r, w + Math.sin(a) * r); if (lies(K.M, U, x, y, d) && !g.ents.some((e) => e.def && e.def.boat && Math.hypot(e.x - x, e.y - y) < 3.4)) { const u = g.addUnit(t, own, x, y); u.stay = null; u.dir = d; u.vel = 2; return u; } } return null; };
  const kinds = ['rivergalbat', 'galbat', 'warboat', 'rivergalbat', 'warboat', 'galbat', 'rivergalbat'], A = [], B = [];
  kinds.forEach((t, k) => { const w = -7 + k * 4.2; A.push(ship(t, 0, -7.6 - (k % 2) * 2.6, w)); B.push(ship(kinds[(k + 3) % 7], 1, 8 + (k % 2) * 2.6, w + 1.4)); }); for (let k = 0; k < 4; k++) { A.push(ship('warboat', 0, -15.5, -4 + k * 5)); B.push(ship('rivergalbat', 1, 16, -4 + k * 5)); }
  const a = A.filter(Boolean), b = B.filter(Boolean); K.tough(a, 4); K.tough(b, 2); const lost = b.slice().sort((p, q) => Math.hypot(...K.I(p).map((v, i) => v - [8, 1.5][i])) - Math.hypot(...K.I(q).map((v, i) => v - [8, 1.5][i])))[0];
  K.when(-9, () => { for (const u of a) g.cmdMove([u], ...K.T(K.I(u)[0] + 8, K.I(u)[1]), false); for (const u of b) g.cmdMove([u], ...K.T(K.I(u)[0] - 8, K.I(u)[1]), false); });
  [...a, ...b].filter((u) => K.U[u.type].long > 5).forEach((u, k) => { for (const t of [0.2 + (k * 0.37) % 1.3, 2.3 + (k * 0.53) % 1.6]) K.when(t, () => { if (!u.dead) K.gunsmoke(u, 0.8, 16); }); }); // the bow guns
  K.when(-0.6, () => { K.against(a.filter((u, k) => k % 3), b); K.against(b.filter((u, k) => k % 3), a); }); K.when(2.4, () => { K.against(a, b); K.against(b, a); }); K.when(0.9, () => { lost.hp = Math.min(lost.hp, 1); }); K.when(1.35, () => { if (!lost.dead) g.kill(lost, 0); });
  for (const [l, w, k] of [[-2, -17, 0], [3, -19, 1], [8, -21, 2], [13, -23, 0], [17, -21, 1], [-7, -14, 2]]) K.house('house', l, w, { owner: 1, r: 4, look: k });
  K.camera([[-0.4, 1.5, 0.2, -1.4], [4.4, 2.5, 2.4, 0.2]]);
  K.light = { tone: ['#fff3d6', 0.45], sun: [0.85, -0.2, 0.9, '#fff0c0', 0.25], edge: 0.2 };
  return { a: a.length, b: b.length, lost: lost && lost.type };
} };
