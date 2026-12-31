// 3. The village wakes, on the Godavari: the well, women with water pots, fowl, a cow.
module.exports = { place: 'godavari', age: 1, seconds: 6, before: 4, lay: async (K) => {
  const { g } = K; K.empty(); K.noBeasts(); K.C = [240, 156]; K.look(2, 0, 0);
  const near = []; K.marks((m) => { const [l, w] = K.Q(m); if (Math.abs(l) < 14 && Math.abs(w) < 14) near.push([m.name, +l.toFixed(1), +w.toFixed(1)]); return Math.abs(l) < 15 && Math.abs(w) < 16; }); K.clear(-15, 15, -16, 16, (e) => e.kind === 'node' && e.type !== 'tree');
  K.decors([['well', 0, 0], ['pots', -1.5, 1.2], ['woodpile', 6, -1.4], ['haystack', -8.4, 5.4], ['pots', 4.8, -2.6], ['bed', -7.4, -1], ['cart', 8.3, 3.8]]);
  K.house('house', -4.8, -4.6, { r: 1, look: 1 }); K.house('house', 5.8, -4.4, { r: 1, look: 0 }); K.house('house', -10.6, 0.8, { r: 1, look: 2 }); K.house('house', 11.2, -0.6, { r: 1, look: 1 }); K.house('house', 5.6, 8, { r: 1, look: 2 }); K.house('house', -0.4, -9.6, { r: 1, look: 0 });
  const no = await K.trees([['mango_1', -8.6, -5.4], ['coconut_1', 2.6, -6.6], ['neem_1', 9.8, -6.8], ['banana', -7, 8.4], ['jamun_1', -12.6, 6.4], ['coconut_2', 9.6, 7.4]].filter((q) => K.R.sprites.man.nodes[q[0]]));
  K.walk('villagerw', [[0.9, 1.6], [3, 2.6], [8, 1.6], [14, 0.4]], 0.62, { cloth: 11, pot: true, calm: true, from: 1.4 }); K.walk('villagerw', [[-9, 4.6], [-4, 3.4], [-1.1, 1.9]], 0.62, { cloth: 13, calm: true, d: 1.4, look: 6 });
  K.stand('villagerw', 1.4, 0.4, 3, 'idle', { cloth: 14, rest: '' }); K.stand('villager', -3.2, -2, 0, 'idle', { cloth: 12, rest: 3 }); K.stand('villager', 7, -2, 2, 'chop', { cloth: 15 });
  K.walk('villager', [[3.6, -7], [2.6, -3], [-1.5, -2.4], [-6, 0.6], [-9, 4]], 0.7, { cloth: 10, load: 'wood', calm: true, d: 2 });
  K.beast('cow', 3.4, 5.2, 3, 'graze', { sheet: 'cow_b' }); K.beast('cow', -5.8, 6.4, 7, 'lie', { sheet: 'cow_a' });
  [[-2.2, 4.4, 1], [-1.6, 4.9, 5], [-2.9, 5, 0], [-1.2, 4.2, 3]].forEach(([l, w, d], k) => K.beast(k === 1 ? 'cock' : 'hen', l, w, d, 'peck')); K.beast('dog', 5.4, 1.2, 2, 'sit');
  [[-9.6, 3.6], [-10, 4.3], [-9.1, 4.4]].forEach(([l, w], k) => K.beast('goat', l, w, 7 - k, 'graze'));
  K.hour = (s) => ({ tone: '#ffeccb', gain: '#1c1a14', sun: [-0.02, -0.15, 0.95, 'rgba(255,214,140,1)', 0.42], warm: ['#ffbe70', 0.16] }); K.mist({ where: [[-8, -6, 9, 0.7], [7, -8, 9, 0.7]], thick: () => 0.28, col: '#ffe9c8', speed: 0.6 });
  K.glide(TALL ? [[0, 1.02, 0, 40], [6.6, 1.15, 0, 0]] : [[0, 1.22, 40, -10], [6.6, 1, 0, 60]]);
  return { near, no };
} };
