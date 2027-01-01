// 10. The monsoon over a village on the coast of Odisha: lamps are lit inside, the last ones run home, puddles.
module.exports = { place: 'odisha', age: 1, river: 'deep', wade: false, seconds: 6.8, before: 2.5, lay: async (K) => {
  K.empty(); K.noBeasts(); K.C = [177, 109]; K.look(2.8, -1, 0.6); K.marks((m) => { const [l, w] = K.Q(m); return Math.abs(l) < 16 && Math.abs(w) < 17; }); K.clear(-20, 20, -30, 30, (e) => e.kind === 'node' && e.type !== 'tree');
  K.clear(-1.5, 5.4, 4, 15); K.clear(4, 11, -3, 8);
  const A = K.house('house', -5, -2, { r: 1, look: 0 }), B = K.house('house', 3, -4.6, { r: 1, look: 1 }), D = K.house('house', 8, 1, { r: 1, look: 2 }), E = K.house('house', -9.6, 4.6, { r: 1, look: 1 }), F = K.house('house', 1.8, 7.6, { r: 1, look: 0 }), G = K.house('house', -2.4, -9.4, { r: 1, look: 2 });
  K.light(A, 0.8, { k: 1.4, r: 4.6 }); K.light(D, 2.4, { k: 1.4, r: 4.2 }); K.light(B, 3.8, { k: 1.4, r: 4.2 }); K.light(F, -9, { k: 1.3, r: 4.4 }); K.light(E, 5);
  K.decors([['well', 1, 1.2], ['cart', 6.4, 5.6], ['pots', -2.8, -0.4], ['woodpile', -7.4, -1], ['haystack', -5.4, 7.4], ['bed', 5.2, -2.4]]);
  const no = await K.trees([['coconut_1', -8.8, -4.4], ['coconut_2', 5.8, -7.4], ['banana', -1.6, -5.2], ['coconut_3', 11, 4.6], ['mango_1', -12, 0.4], ['banana', 4.4, 10], ['coconut_1', -7.4, 9.8]].filter((q) => K.R.sprites.man.nodes[q[0]]));
  K.walk('villagerw', [[9, 6], [5, 3.4], [0, 2.8], [-2.6, 0.9]], 1.9, { cloth: 14, pot: true, d: 0, from: -0.4, then: (u) => { u.housed = true; } }); K.walk('villager', [[-13, 3], [-8, 2], [-3.4, 1]], 2, { cloth: 11, d: 0, from: -0.6, then: (u) => { u.housed = true; } }); K.walk('villager', [[-1, 12], [0.4, 4.6], [5, -1], [4.4, -2.4]], 2, { cloth: 12, load: 'wood', from: 0, then: (u) => { u.housed = true; } });
  K.stand('villager', -3.8, -1.2, 0, 'idle', { cloth: 13, rest: '' }); K.stand('villagerw', -4.25, -0.7, 1, 'idle', { cloth: 10, rest: 3 }); K.stand('villagerw', 4.0, -3.6, 1, 'idle', { cloth: 15, rest: '' }); K.steam([[-5, -2, 62, 40], [3, -4.6, 66, 30], [-9.6, 4.6, 66, 30]], () => 1.7);
  K.beast('cow', 4.4, 3.4, 3, 'stand', { sheet: 'cow_a' }); K.beast('cow', -3.4, 4.2, 7, 'lie', { sheet: 'ox' }); K.beast('cow', -1.4, 5.2, 3, 'lie', { sheet: 'cow_b' }); K.beast('dog', 5.6, 1.3, 2, 'lie');
  K.sky([[-3, 1, 0.5, 0.8, 0, 1, 0.75, 0.9], [7.4, 1, 0.5, 0.9, 0, 1, 0.95, 1]]);
  K.hour = () => ({ tone: '#a6b4ca', gain: '#2a2c32', deep: 0.3 }); K.glide(TALL ? [[0, 1.1, 0, 0], [6.8, 1, 0, 0]] : [[0, 1.18, 30, 0], [6.8, 1, -40, 20]]); return { no };
} };
