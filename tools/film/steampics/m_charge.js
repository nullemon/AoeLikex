// Moving picture 1: war elephants charge. A stream without end: spearmen run, the elephants come behind them, swordsmen between; after four seconds the next band stands where the first one stood.
module.exports = { battle: 'seleucus', colours: [0, 1], loop: 4, fold: 0.5, fps: 20, before: 1, lay: async (K) => {
  const { g } = K; K.empty(); K.age(2, 2); K.C = [197, 185]; K.war(); K.face(7); K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 20 && Math.abs(w) < 15 && (e.kind === 'building' || Math.abs(w) < 7.5); });
  await K.trees([['mango_1', -5.2, -4.4], ['jamun_1', 5.6, 4.6]]); K.wild(-14, 14, -12, -4.4, 0.5);
  K.noPrints(); K.stream([['chandraguptaking', 0, 5.4, 0.1], ['elephant', 0, 2.9, -2.6], ['elephant', 0, 2.2, 2.5], ['elephant', 0, -0.6, -0.2], ['swordsman', 0, 3.4, -0.6], ['swordsman', 0, 2.2, 0.5], ['spearman', 0, 0.2, -2], ['swordsman', 0, -0.2, 1.9], ['spearman', 0, 5.2, 2], ['swordsman', 0, 6, -1.9], ['spearman', 0, 4.6, 3.3],
    ['spearman', 1, 7.8, -2.2], ['spearman', 1, 8.2, -0.8], ['spearman', 1, 7.9, 0.9], ['spearman', 1, 8.1, 2.6], ['spearman', 1, 9.1, -2.9], ['spearman', 1, 9.3, -1.4], ['spearman', 1, 9.2, 0.2], ['spearman', 1, 9.1, 1.8], ['spearman', 1, 9.4, 3.3], ['spearman', 1, 10.3, -2.2], ['spearman', 1, 10.4, -0.5], ['spearman', 1, 10.3, 1.1], ['spearman', 1, 10.5, 2.6]], 13.6, 3.4, -7);
  K.camera([[-1, 3.6, 0, -0.9], [9, 3.6, 0, -0.9]]); return K.count();
} };
