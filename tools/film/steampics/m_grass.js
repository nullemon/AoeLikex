// Moving picture 5: tall grass parts before the riders and lies flat behind them.
module.exports = { battle: 'palkhed', colours: [7, 1], loop: 4.6, fold: 0.9, fps: 20, before: 0.5, lay: async (K) => {
  const { g } = K; K.empty(); K.age(3, 3); K.C = [168.5, 168.5]; K.war(); K.M.land.roads = []; K.marks((m) => Math.hypot(m.x - 168, m.y - 168) < 20 && !/reed|lily|flower/.test(m.name)); K.face(7); K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 22 && Math.abs(w) < 14; });
  K.green((l, w) => Math.abs(l) < 24 && Math.abs(w) < 15); K.wild(-22, 22, -14, 14, 1.05);
  K.noPrints(); K.stream([['rajput', 0, 0, 0.2], ['horseman', 0, -2.2, -1.9], ['rajput', 0, -2.6, 2.2], ['rajput', 0, -4.6, -0.3], ['horseman', 0, -5.2, 3.4], ['rajput', 0, -5, -3.3], ['horseman', 0, -7.2, 1.2]], 60, 4.3, -6.8, 2).forEach((u) => { const f = u.climb.f; u.climb.f = (s) => { const [l, w] = f(s); return [l > 30 ? l - 60 : l, w]; }; });
  K.camera([[-1, 3.2, 0, 0], [9, 3.2, 0, 0]]); return K.count();
} };
