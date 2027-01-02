// Gathering: a mango tree comes down, ore is broken, fruit is picked, loads go to the storehouse. Forenoon.
module.exports = { place: 'ganges', age: 2, seconds: 1.5, before: 3, lay: async (K) => {
  const { g } = K; K.empty(); K.quiet = false; K.age(2); const [C, worth] = K.find(-11, 11, -12, 12); K.gone((e) => (e.kind === 'node' || e.kind === 'building') && (() => { const [l, w] = K.Q(e); return Math.abs(l) < 12 && w > -9 && w < 12; })()); K.marks((m) => Math.hypot(m.x - C[0], m.y - C[1]) < 14);
  const V = ['villager', 'villagerw'];
  const t = await K.tree('mango_2', 3.6, -1.4); K.each((s) => { if (t) t.amount = t.def.amount * (s < -0.25 ? 0.8 : 0.69); });
  K.works(K.who('villager'), 'chop', 4.5, -1.0, 3, -0.25, 0.5, -0.1, 'idle'); K.works(K.who('villager'), 'chop', 4.2, -0.3, 4, -0.5, 0.5, -0.1, 'idle');
  for (const [n, l, w] of [['neem_1', 8.4, -6], ['mango_1', 5.4, -7.4], ['jamun_1', -9.4, -7], ['mango_3', -5, -9], ['neem_2', 10.4, -1.4]]) await K.tree(n, l, w);
  const rock = [[-4.6, -1.2], [-3.9, -0.6]].map(([l, w]) => K.node('stone', ...K.P(l, w).map(Math.floor))).filter(Boolean); for (const r of rock) r.amount = r.def.amount * 0.6;
  [[-5.4, -0.2, 7, 0], [-4.4, 0.6, 6, 0.25], [-3.1, 0.3, 5, 0.12], [-5.7, -1.4, 0, 0.37]].forEach(([l, w, d, a], k) => K.works(K.who(V[k % 2] in K.U ? V[k % 2] : 'villager'), 'mine', l, w, d, a, 0.75));
  const bush = [[3.2, 4.4], [4.3, 4.9]].map(([l, w]) => K.node('berry', ...K.P(l, w).map(Math.floor))).filter(Boolean); [[2.3, 5.3, 7], [4, 6.1, 5], [5.5, 5.2, 4]].forEach(([l, w, d], k) => K.works(K.who(k % 2 ? 'villager' : V[1] in K.U ? V[1] : 'villager'), 'forage', l, w, d, k * 0.3, 1));
  K.house('storehouse', -2.4, -5.6, { r: 2 }); K.decor('woodpile', -0.4, -4.4); K.decor('cart', -5.6, -4.6); K.decor('pots', 1.2, 6.2);
  [['wood', [[6.8, 1.6], [5.2, -2.6], [1.4, -5.6]], 1.2], ['stone', [[-3, 2.4], [-0.9, 0.3], [-1.9, -3.6]], 1.15], ['food', [[1.4, 5], [-0.8, 2.8], [-1, -2]], 1.2], ['stone', [[-7, 4], [-2.6, 2.6], [-1.3, 0]], 1.1]].forEach(([r, way, v], k) => K.walks(K.who(k % 2 ? 'villager' : V[1] in K.U ? V[1] : 'villager'), way, v, -2.2 - k * 0.3, r)); K.walks(K.who('villager'), [[-2.4, -3.2], [-1.2, 1.6], [0.4, 4]], 1.3, -1.5);
  K.camera([[-1, 3.0, -0.4, -0.9], [2.6, 3.25, 0, -0.7]]); K.light = { tone: ['#ffe8c0', 0.5], sun: [-0.02, -0.1, 1, '#ffbc62', 0.42], edge: 0.32 }; K.air = { grey: 0.12, deep: 0.5, glow: 0.2, far: [0.2, 4], near: [0.88, 4], mist: ['#ffe2b0', 0.14, 0, 0.45, 1], beams: ['#ffcf8a', 0.24, 0.5], motes: 0.3 };
  return { ...K.count(), C, worth, t: !!t, rock: rock.length, bush: bush.length };
} };
