// A farmer works a young field at sunrise. The hoe lands at 0.5 and 1.5 s.
module.exports = { place: 'ganges', age: 1, seconds: 2.5, before: 3, lay: async (K) => {
  const { g } = K; K.empty(); K.age(1); const [C, worth] = K.find(-10, 10, -11, 11); K.gone((e) => (e.kind === 'node' || e.kind === 'building') && Math.hypot(e.x - C[0], e.y - C[1]) < 11); K.marks((m) => Math.hypot(m.x - C[0], m.y - C[1]) < 14); K.wild(-12, 12, -12, 12, 0.25); K.wild(-6, 6, -4, 3.5, 0);
  const F = [[0, 0], [-2.2, -2.2], [2.2, -2.2], [0, -4.4]].map(([l, w], k) => { const f = K.house('farm', l, w, { r: 1 }); if (f) K.each(() => { f.amount = f.def.food * [0.88, 0.74, 0.9, 0.7][k]; }); return f; }).filter(Boolean), q = K.Q(F[0]);
  K.works(K.who('villager'), 'hoe', q[0] - 0.3, q[1] + 0.5, 7, 0.5, 1); K.works(K.who('villagerw' in K.U ? 'villagerw' : 'villager'), 'hoe', q[0] + 2.5, q[1] - 2.0, 3, 0.9, 1);
  K.house('house', -5, -5.4, { r: 2, look: 1 }); for (const [n, l, w] of [['mango_1', 5.6, -7], ['neem_1', -8, -2.6], ['jamun_1', 7.4, -3]]) await K.tree(n, l, w); K.decor('pots', q[0] - 2.9, q[1] + 0.8); K.decor('cow', 4.4, 1.6);
  K.camera([[-1, 3.65, q[0] + 0.3, q[1] - 0.9], [3.5, 3.95, q[0] + 0.3, q[1] - 0.7]]); K.light = { tone: ['#dcc0b8', 0.62], sun: [-0.02, -0.06, 1.05, '#ff9a4c', 0.58], edge: 0.44 }; K.air = { grey: 0.14, deep: 0.55, glow: 0.28, far: [0.24, 5], near: [0.86, 6], mist: [['#f6d0ac', 0.3, 0, 0.5, 1], ['#b9b4d8', 0.1, 0.5, 1, 1.3]], beams: ['#ffb56c', 0.26, 0.5], motes: 0.45 };
  return { ...K.count(), C, worth, F: F.length };
} };
