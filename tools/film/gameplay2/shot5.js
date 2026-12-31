// 5. The monsoon: rain, lightning, two armies meet in a narrow pass between the hills. The Pass on the way to Vishalgad; before ours: Bajiprabhu Deshpande.
module.exports = { battle: 'pavankhind', seconds: 4, before: 2.2, lay: async (K) => {
  const { g } = K; K.empty(); K.age(4); K.C = K.P(8, -12); K.face(0); K.war(); K.gone((e) => { const [l, w] = K.I(e); return Math.abs(w) < 6.5 && l > -22 && l < 24; });
  const hero = K.man('bajiprabhu', 0, -1.2, 0.4), A = K.host(['mavala', 'mavala', 'swordsman', 'spearman'], 0, -1.6, 9, -9.5, 8.5, 0.8), bow = K.rows('archer', 0, -10.4, 0, 13, 2, 1.2, 1, 0.25), ride = K.rows(['horseman', 'rajput'], 0, -13.6, 0, 7, 2, 2, 1.7, 0.25);
  const F = K.host(['swordsman', 'spearman', 'guardsman', 'spearman'], 1, 1.2, 9.4, -9, 9, 0.8), fb = K.rows('archer', 1, 11, 0, 13, 2, 1.2, 1, 0.25), fr = K.rows('horseman', 1, 15.4, 0, 7, 2, 2, 1.7, 0.25);
  K.tough([hero], 5); K.tough(A, 1.5); K.tough(F, 0.55);
  K.when(-9, () => { K.go([hero, ...A], 8, 0, true); K.go(F, -8, 0, true); K.against(bow, F); K.against(fb, A); K.go(ride, 6, 0, true); fr.forEach((u) => { u.def = Object.assign(Object.create(u.def), { speed: 0.9 + K.rnd() * 0.5 }); K.go([u], -8, 0); }); });
  K.when(3, () => K.against(fr, A));
  K.sky([[-9, 0.5, 0.9, 1, 0.12, 1, 0.75, 1], [9, 0.5, 0.95, 1, 0.12, 1, 0.8, 1]]); const L = [[0.45, 0.9], [2.55, 1]]; K.flash(...L);
  K.camera([[-0.4, 2.0, -0.6, -0.4], [4.1, 3, 0.4, 0.3]]);
  K.light = (s) => { let f = 0; for (const [t, k] of L) for (const [d, a, q] of [[0, 1, 0.09], [0.16, 0.6, 0.22]]) if (s >= t + d) f = Math.max(f, k * a * Math.exp(-(s - t - d) / q)); return { gain: '#4c4c4c', tone: ['#a9bedb', 0.4 * (1 - f)], sun: f > 0.02 ? [0.7, -0.2, 1.3, '#cfe0ff', 0.5 * f] : null, edge: 0.3 * (1 - f * 0.6) }; };
  return K.count();
} };
