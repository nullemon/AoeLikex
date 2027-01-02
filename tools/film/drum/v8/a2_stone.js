// One carries stone to the storehouse, another comes back for more. Sunrise.
module.exports = { place: 'ganges', age: 1, seconds: 2, before: 3, lay: async (K) => {
  const { g } = K; K.empty(); K.age(1); const [C, worth] = K.find(-10, 10, -11, 11); K.gone((e) => (e.kind === 'node' || e.kind === 'building') && Math.hypot(e.x - C[0], e.y - C[1]) < 11); K.marks((m) => Math.hypot(m.x - C[0], m.y - C[1]) < 14); K.wild(-12, 12, -12, 12, 0.25); K.wild(-6, 6, -4, 3.5, 0);
  const b = K.house('storehouse', 1.9, -2.3, { r: 1 }), [l, w] = K.Q(b);
  K.walks(K.who('villager'), [[l - 4.9, w + 3.9], [l - 1.1, w + 2.0]], 1.3, -0.4, 'stone'); K.walks(K.who('villager'), [[l - 7.6, w + 5.4], [l - 1.9, w + 2.6]], 1.25, -0.6, 'stone'); K.walks(K.who('villagerw' in K.U ? 'villagerw' : 'villager'), [[l + 0.6, w + 2.2], [l + 4.5, w + 4.6]], 1.25, -0.9);
  const r = [[-5.4, -4.6], [-4.6, -4.2]].map(([l, w]) => K.node('stone', ...K.P(l, w).map(Math.floor))); K.works(K.who('villager'), 'mine', -3.8, -3.4, 4, 0.5, 1);
  for (const [n, l, w] of [['neem_1', -6.6, -6.4], ['mango_1', 5.4, -5.2], ['jamun_1', 6.6, -1.8], ['mango_3', -2.2, -6.6], ['sal_1', -0.4, -8], ['teak_2', -4.2, -7.8], ['bananas_1', 4.6, -2.6], ['mango_2', 7.2, 3.8], ['jamun_2', -8, 1.8]]) await K.tree(n, l, w); K.decor('pots', 4.2, -0.6); K.decor('woodpile', -0.9, -2.6);
  K.camera([[-1, 3.9, -0.4, -0.7], [3, 4.2, 0.2, -0.9]]); K.light = { tone: ['#dcc0b8', 0.62], sun: [-0.02, -0.06, 1.05, '#ff9a4c', 0.58], edge: 0.44 }; K.air = { grey: 0.14, deep: 0.55, glow: 0.28, far: [0.24, 5], near: [0.86, 6], mist: [['#f6d0ac', 0.3, 0, 0.5, 1], ['#b9b4d8', 0.1, 0.5, 1, 1.3]], beams: ['#ffb56c', 0.26, 0.5], motes: 0.45 };
  return { ...K.count(), C, worth };
} };
