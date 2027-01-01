// 2a. THE WALL: the great gun looks into our eyes, its crew round it, the ranks waiting behind it.
module.exports = { battle: 'raichur', seconds: 1.8, before: 1.5, lay: async (K) => {
  const { g } = K; K.empty(); K.age(4); K.C = [205.5, 238.5]; K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 9 && w > -13 && w < 13; }); K.war(); K.marks((m) => { const [l, w] = K.Q(m); return Math.abs(l) < 9 && Math.abs(w) < 14; }); K.wild(-12, 12, -20, 14, 0.2);
  const G = K.one('siegegun', 0, [[-0.15, 0.6]], 0, { look: 1 }); K.gun = G;
  const T = ['swordsman', 'spearman', 'matchlockman', 'spearman', 'swordsman']; for (let r = 0; r < 7; r++) for (let k = 0; k < 9; k++) { const l = (k - 4) * 0.86 + (r % 2) * 0.43 + (K.rnd() - 0.5) * 0.2, w = -3.6 - r * 1.75 + (K.rnd() - 0.5) * 0.5; K.one(T[(r * 2 + (k > 4)) % 5], 0, [[l, w]], 0, { look: 1 }); }
  for (const [n, l, w] of [['tuft1', -3, 4.6], ['tuft2', 2.6, 5.4], ['stoneheap', 3.1, 3.2], ['shrub', -2.9, 7.4], ['fern', 2.2, 8.2], ['rocks1', -0.8, 9.2]]) K.decor(n, l, w);
  K.camera([[-1, 6, 0.1, 0.1], [2, 7.1, 0.05, -0.1]]);
  K.light = { tone: ['#ffcf98', 0.6], sun: [-0.05, 0, 1.4, '#ff9a3a', 0.42], edge: 0.42 };
  return K.count();
} };
