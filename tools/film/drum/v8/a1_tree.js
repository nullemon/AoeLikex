// The first picture of the film: one villager fells a tree at sunrise. The axe lands at 0.5 and 1.5 s; with the second blow the tree gives way and strikes the ground at 3.0 s.
module.exports = { place: 'ganges', age: 1, seconds: 3, before: 3, lay: async (K) => {
  const { g } = K; K.empty(); K.age(1); const [C, worth] = K.find(-10, 10, -11, 11); K.gone((e) => (e.kind === 'node' || e.kind === 'building') && Math.hypot(e.x - C[0], e.y - C[1]) < 11); K.marks((m) => Math.hypot(m.x - C[0], m.y - C[1]) < 14); K.wild(-12, 12, -12, 12, 0.3); K.wild(-5, 5.5, -3.4, 6, 0);
  const t = await K.tree('teak_1', 0, 0); K.each((s) => { if (t) t.amount = t.def.amount * (s < -0.6 ? 0.9 : s < 1.5 ? 0.8 : 0.69); });
  K.works(K.who('villager'), 'chop', 0.95, 0.35, 3, 0.5, 1, 1.95, 'idle');
  for (const [n, l, w] of [['neem_1', -6.2, -4.6], ['mango_1', 3.6, -5.0], ['jamun_1', -2.6, -6.6], ['neem_2', 6.4, -2.2], ['mango_3', 1.0, -7.2], ['sal_1', -8.6, -1.4], ['jamun_2', 7.6, 3.4], ['teak_2', -4.6, -8.4], ['sal_2', 5.6, -7.6], ['mango_2', -0.6, -9.6], ['teak_3', 2.2, -3.6], ['mango_3', -6.8, 5.2]]) await K.tree(n, l, w); K.decor('woodpile', 2.9, 1.5); K.decor('log1', 1.9, 2.6);
  K.camera([[-1, 3.95, -0.5, -2.1], [4, 4.3, -0.75, -1.6]]); K.light = { tone: ['#dcc0b8', 0.62], sun: [-0.02, -0.06, 1.05, '#ff9a4c', 0.58], edge: 0.44 }; K.air = { grey: 0.14, deep: 0.55, glow: 0.28, far: [0.24, 5], near: [0.86, 6], mist: [['#f6d0ac', 0.3, 0, 0.5, 1], ['#b9b4d8', 0.1, 0.5, 1, 1.3]], beams: ['#ffb56c', 0.26, 0.5], motes: 0.45 };
  return { ...K.count(), C, worth };
} };
