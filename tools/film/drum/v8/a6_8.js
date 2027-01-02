// A battle on the widest scale: two armies run into each other over the whole picture.
module.exports = { battle: 'kalinga', river: 'deep', seconds: 1.5, before: 1.6, lay: async (K) => {
  const { g } = K; K.empty(); K.age(3); const [C, worth] = K.find(-24, 24, -22, 22); K.face(7); K.war(); K.gone((e) => (e.kind === 'node' || e.kind === 'building') && (() => { const [l, w] = K.Q(e); return Math.abs(l) < 25 && w > -20 && w < 22; })()); K.marks((m) => Math.hypot(m.x - C[0], m.y - C[1]) < 30); K.wild(-30, 30, -26, 26, 0.3);
  const E = [[-3.4, -14], [-3.8, -9.5], [-3.2, -4.5], [-3.6, 1], [-3.2, 6], [-3.9, 11]].map(([l, w]) => K.man('elephant', 0, l, w)), F = [[3.8, -11], [3.6, -3], [3.9, 4], [3.4, 13]].map(([l, w]) => K.man('warelephant', 1, l, w));
  const apart = (U, B) => U.filter((u) => { const [l, w] = K.I(u); if (B.some((e) => { const [a, b] = K.I(e); return Math.abs(a - l) < 1.7 && Math.abs(b - w) < 1.1; })) { K.gone((q) => q === u); return false; } return true; });
  const a = apart(K.host(['swordsman', 'spearman', 'guardsman', 'spearman'], 0, -2.6, 13, -16, 15, 0.66, { bend: 0.8, holes: 0.03, thin: 0.25 }), E), b = apart(K.host(['spearman', 'guardsman', 'swordsman', 'spearman'], 1, 2.6, 15, -16, 15, 0.66, { bend: 0.8, holes: 0.03, thin: 0.25 }), F);
  const ra = K.host(['rajput', 'horseman'], 0, -4, 9, 11, 17, 1.05, { bend: 1, holes: 0 }); const A = [...a, ...E, ...ra], B = [...b, ...F]; K.tough([...A, ...B], 3);
  K.when(-1.6, () => { K.go(A, 20, 0, true); K.go(B, -20, 0, true); }); K.trample([...E, ...ra], b, { reach: 1.5, side: 0.8 }); K.trample(F, a, { reach: 1.5, side: 0.8 }); K.fell(a.filter((u) => K.I(u)[0] > -3.6), 0.4, 3.4); K.fell(b.filter((u) => K.I(u)[0] < 3.8), 0.3, 3);
  K.dusty = [[[...E, ...F, ...ra], 0.5, 1.2], [a.filter((u, k) => k % 3 === 0), 0.3, 0.9], [b.filter((u, k) => k % 3 === 0), 0.3, 0.9]]; K.dustTone = '#dcc09a';
  K.camera([[-1, 1.5, -0.6, -0.6], [2.6, 1.66, 0.5, 0]]); K.light = { tone: ['#ffd9ac', 0.58], sun: [-0.02, -0.06, 1.05, '#ff9e4a', 0.52], edge: 0.4 }; K.air = { grey: 0.2, deep: 0.6, glow: 0.2, far: [0.16, 4], near: [0.9, 4], mist: [['#ffdaa8', 0.16, 0, 0.4, 1]], beams: ['#ffc07a', 0.26, 0.5], motes: 0.15 };
  return { ...K.count(), C, worth };
} };
