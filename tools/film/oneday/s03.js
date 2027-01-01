// 3. The village wakes, on the Godavari: the well, women with water pots, fowl, a cow.
module.exports = { place: 'godavari', age: 1, seconds: 6.6, before: 4, lay: async (K) => {
  const { g } = K; K.empty(); K.noBeasts(); K.C = TALL ? [234, 150] : [240, 156]; if (TALL) K.clear(-9, 9, -12, 12); K.look(3, TALL ? 0.4 : 0, 0);
  const near = []; K.marks((m) => { const [l, w] = K.Q(m); if (Math.abs(l) < 14 && Math.abs(w) < 14) near.push([m.name, +l.toFixed(1), +w.toFixed(1)]); return Math.abs(l) < 15 && Math.abs(w) < 16; }); K.clear(-15, 15, -16, 16, (e) => e.kind === 'node' && e.type !== 'tree');
  K.decors([['well', 0, 0], ['pots', -1.5, 1.2], ['woodpile', 6.9, -1.2], ['haystack', -6.6, 5], ['pots', 2.9, -2], ['bed', -5.9, -1], ['cart', 7.3, 3.6]]);
  K.house('house', -4.4, -3.4, { r: 1, look: 1 }); K.house('house', 4.9, -3.4, { r: 1, look: 0 }); K.house('house', -8, 1.2, { r: 1, look: 2 }); K.house('house', 9, 0.4, { r: 1, look: 1 }); K.house('house', 4.6, 6.8, { r: 1, look: 2 }); K.house('house', -0.2, -6.6, { r: 1, look: 0 });
  const no = await K.trees([['mango_1', -7.6, -4], ['coconut_1', 2.4, -5.6], ['neem_1', 8.2, -5], ['banana', -7, 8.4], ['jamun_1', -12.6, 6.4], ['coconut_2', 8.6, 6.6], ['mango_2', -4, -8.6], ['jamun_2', 5.4, -9]].filter((q) => K.R.sprites.man.nodes[q[0]]));
  K.walk('villagerw', [[0.9, 1.6], [3, 2.6], [8, 1.6], [14, 0.4]], 0.62, { cloth: 11, pot: true, calm: true, from: 1.4 }); K.walk('villagerw', [[-9, 4.6], [-4, 3.4], [-1.1, 1.9]], 0.62, { cloth: 13, calm: true, d: 1.4, look: 6 });
  K.stand('villagerw', 1.4, 0.4, 3, 'idle', { cloth: 14, rest: '' }); K.stand('villagerw', -1.2, 0.2, 7, 'idle', { cloth: 15, rest: '' }); K.stand('villagerw', 3.2, -0.6, 3, 'idle', { cloth: 10, rest: 3 }); K.stand('villager', -2.6, -1.6, 0, 'idle', { cloth: 12, rest: 3 }); K.stand('villager', 6.2, -1, 7, 'chop', { cloth: 15, t: 0.75 });
  K.walk('villager', [[3, -4], [1.6, -2.4], [-2.4, -2], [-5, 0.8], [-9, 4]], 0.7, { cloth: 10, load: 'wood', calm: true, d: 2 });
  K.beast('cow', 2, 4.4, 3, 'graze', { sheet: 'cow_b' }); K.beast('cow', -3.4, 6.2, 7, 'lie', { sheet: 'cow_a' });
  [[-2.2, 4.4, 1], [-1.6, 4.9, 5], [-2.9, 5, 0], [-1.2, 4.2, 3]].forEach(([l, w, d], k) => K.beast(k === 1 ? 'cock' : 'hen', l, w, d, 'peck')); const fowl = app.life.groups.slice(-4).map((q) => q.all[0]), dog = K.beast('dog', 5.4, 1.2, 2, 'sit'); K.when(1.3, () => { const [a, b] = K.P(-1.2, 4.6); dog.goal = null; app.life.go(dog, a, b, true); dog.pin = 'stand'; }); K.when(2.9, () => fowl.forEach((c, k) => { const [a, b] = K.P(-3.6 - k * 0.7, 3.1 + k * 0.9); app.life.go(c, a, b, true); }));
  [[-5.2, 3.4], [-5.8, 4], [-4.6, 4.1]].forEach(([l, w], k) => K.beast('goat', l, w, 7 - k, 'graze'));
  K.hour = (s) => ({ tone: '#ffeeda', gain: '#1e1c1a', sun: [-0.02, -0.15, 0.8, 'rgba(255,196,120,1)', 0.22], warm: ['#ffb060', 0.14], deep: 0.34 }); K.longShadows(1.9, 0.6, () => 0.42); K.mist({ where: [[-8, -6, 9, 0.7], [7, -8, 9, 0.7]], thick: () => 0.28, col: '#ffe9c8', speed: 0.6 });
  K.glide(TALL ? [[0, 1.1, 0, 0], [6.6, 1, 0, 40]] : [[0, 1.16, 40, -30], [6.6, 1, -60, 40]]);
  return { near, no };
} };
