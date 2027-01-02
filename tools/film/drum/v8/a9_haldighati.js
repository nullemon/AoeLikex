// Haldighati, 1576: about three thousand against ten thousand. Out from the Rana at the head of the few to the many who stand before him.
module.exports = { battle: 'haldighati', river: 'deep', seconds: 4, before: 2, lay: async (K) => {
  const { g } = K; K.empty(); K.age(4); const [C, worth] = K.find(-20, 20, -17, 17); K.face(7); K.war(); K.gone((e) => (e.kind === 'node' || e.kind === 'building') && (() => { const [l, w] = K.Q(e); return Math.abs(l) < 22 && w > -15 && w < 19; })()); K.marks((m) => Math.hypot(m.x - C[0], m.y - C[1]) < 30); K.wild(-30, 30, -26, 26, 0.3);
  const X = -9.5, hero = (K.lead = K.man('pratap', 0, X + 1.6, 0.4)), ride = K.host(['mewarhorse', 'rajput'], 0, X - 0.2, 5, -5.5, 6.5, 0.98, { bend: 0.5, holes: 0, thin: 0.1 }), foot = K.host(['swordsman', 'spearman', 'archer'], 0, X - 5.4, 8, -7.5, 8.5, 0.72, { bend: 0.4, holes: 0, thin: 0.1 }), E = [[X - 2, -7.4], [X - 2.4, 8.6]].map(([l, w]) => K.man('warelephant', 0, l, w));
  const F = [[2.6, -11], [2.2, -4], [2.8, 3.4], [2.3, 10.4]].map(([l, w]) => K.man('warelephant', 1, l, w)), far = (L) => L.filter((u) => { const [l, w] = K.I(u); if (F.some((e) => { const [a, b] = K.I(e); return Math.abs(a - l) < 1.7 && Math.abs(b - w) < 1.1; })) { K.gone((q) => q === u); return false; } return true; });
  const van = far(K.host(['horseman', 'horseman', 'rajput'], 1, 1.6, 5, -16, 17, 1.0, { bend: 0.6, holes: 0, thin: 0.1 })), mass = far(K.host(['spearman', 'matchlockman', 'swordsman', 'guardsman'], 1, 7, 17, -17, 18, 0.74, { bend: 0.6, holes: 0.02, thin: 0.15 }));
  K.march([hero], 1.5, { sway: 0 }); K.march([...ride, ...foot, ...E], 1.5, { sway: 0.1 }); K.march([...van, ...mass, ...F], 0.55, { dl: -1, dir: 3, sway: 0.1 }); K.dusty = [[[hero, ...ride, ...E], 0.35, 0.9], [van, 0.3, 0.9]]; K.dustTone = '#e2c592';
  K.camera([[-1, 2.5, -7.6, -0.2], [0.3, 2.4, -7.2, -0.2], [3.4, 1.22, 1.0, 0], [5, 1.18, 1.3, 0]]);
  K.light = { tone: ['#ffdeaa', 0.55], sun: [-0.02, -0.06, 1, '#ffa84a', 0.5], edge: 0.4 }; K.air = { grey: 0.18, deep: 0.58, glow: 0.2, far: [0.18, 4], near: [0.9, 4], mist: ['#ffdfa6', 0.16, 0, 0.45, 1], beams: ['#ffc878', 0.22, 0.5], motes: 0.2 };
  return { ...K.count(), C, worth };
} };
