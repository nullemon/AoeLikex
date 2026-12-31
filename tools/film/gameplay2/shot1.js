// 1. The first 1.2 seconds stand behind the tearing cloth of the shadow theatre (docs/next-work-31-gameplay.md); then straight in. Tarain, golden morning, the dry bed of the river, a road, palms and tall grass.
// Five war elephants, Govind Rai of Delhi on the first, walk through a line of spears; seven riders sweep round its flank to the archers behind it; far off the other side's riders come too late.
module.exports = { battle: 'tarain', seconds: 5.2, before: 1, lay: async (K) => {
  const { g } = K; K.empty(); K.age(3); K.C = [160, 160]; K.face(7); K.war(); K.wild(-22, 24, 5.5, 18, 0.6); K.wild(-22, 26, -18, -6, 0.5); K.clear(-14, 17, -5, 12);
  const pace = (U, v) => { for (const u of U) u.def = Object.assign(Object.create(u.def), { speed: v }); return U; }, put = (t, own, L, dir) => L.map(([l, w]) => K.man(t, own, l, w, dir)).filter(Boolean);
  const lead = K.man('govindrai', 0, -3.4, 0.4), E = pace([lead, ...put('elephant', 0, [[-5.4, -3.6], [-5.0, 4.4], [-8.4, -1.4], [-8.6, 6.8]])], 1.55);
  const F = pace(put(['guardsman'][0], 0, [[-7.0, 1.6], [-7.8, 2.6], [-8.8, 1.8], [-9.4, 3.2], [-10.4, 2.2], [-10.8, 3.6]]), 1.5), R = pace(put('rajput', 0, [[-7.6, 11.4], [-9.2, 10.4], [-9.4, 12.4], [-11.2, 11.2], [-11.8, 12.8], [-13.2, 10.6], [-13.8, 12.0]]), 4.4);
  const S = put('spearman', 1, [-5.4, -4.5, -3.6, -2.7, -1.8, -0.9, 0, 0.9, 1.8, 2.7, 3.6, 4.5, 5.4, 6.3].map((w, k) => [2.9 + 0.5 * Math.sin(w * 0.5) + (k % 2) * 0.35, w])), A = put('archer', 1, [[8.6, 0.6], [8.3, 1.7], [8.5, 2.9], [9.7, 1.2], [9.6, 2.4], [9.9, 3.6]]), H = pace(put('horseman', 1, [[15.5, -7.5], [17.0, -8.6], [17.4, -6.6], [19.0, -7.8], [19.4, -5.9]]), 3.6);
  K.tough([...E, ...R], 20); K.hold([...S, ...A]); K.lead = lead;
  K.when(-9, () => { K.go(E, 22); K.go(F, 18); K.go(R, 24, -1.0); K.go(H, -9, 3.0); }); K.when(1.0, () => K.against(A, E));
  K.when(2.35, () => { K.to(R.slice(0, 3), 17, 1.5, false, 1.8, 2); K.to(R.slice(3), 11.5, 1.0, false, 1.7, 2); }); /* round the end of the line, then up behind it */ K.trample(E, S, { reach: 1.4, side: 1.0 }); K.trample(R, [...A, ...S], { reach: 1.0, side: 0.6, far: 0.8 });
  K.when(1.5, () => { const L = K.live(S); K.against(L, E); }); K.when(2.9, () => { for (const u of H) g.cmdMove([u], ...K.T(24, -10 + K.I(u)[1] * 0.5), false); }); K.when(3.7, () => { for (const u of K.live(A)) { u.firm = 0; g.cmdMove([u], ...K.T(20, -3 + (u.id % 4)), false); } }); K.when(4.0, () => K.against(R.slice(3), K.live(A))); K.when(2.2, () => K.against(F, K.live(S))); K.when(3.6, () => { K.go(F, 8); K.go(E, 12); });
  K.camera([[-0.4, 2.75, -2.0, -0.4], [0.2, 2.7, -1.5, -0.3], [1.9, 1.95, 1.4, 1.4], [5.4, 2.15, 6.2, 0.8]]);
  K.light = { tone: ['#ffe6bc', 0.55], sun: [-0.05, -0.15, 0.95, '#ffa23c', 0.6], edge: 0.26 };
  return K.count();
} };
