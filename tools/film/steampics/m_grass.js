// Moving picture 5: a tight wedge at the gallop parts the tall grass by the river, which lies flat behind it. The stands are of unequal size, with reeds, bushes, flowers and open ground between them.
module.exports = { battle: 'palkhed', colours: [7, 1], loop: 4.4, fold: 0.6, fps: 20, before: 0.5, lay: async (K) => {
  const { g } = K; K.empty(); K.age(3, 3); K.C = [174, 163.7]; K.war(); K.M.land.roads = []; K.marks((m) => Math.hypot(m.x - 174, m.y - 163) < 20 && !/reed|lily|flower/.test(m.name)); K.face(7); K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 22 && Math.abs(w) < 14; });
  K.green((l, w) => Math.abs(l) < 24 && Math.abs(w) < 15 && K.wave(l, w) > -1.2); K.wild(-22, 22, -14, 14, 0.66); K.noPrints();
  for (const [n, l, w] of [['reeds1', -4.6, -4], ['reeds2', -1.2, -4.6], ['reeds1', 2.8, -2.6], ['reeds2', 4.8, 1], ['shrub', -3.4, 4.2], ['fern', 1.2, 4.5], ['shrub', 4.9, 3.9], ['flowerA', -0.6, 3.9], ['flowerB', 3.4, 3.6], ['rocks1', -5.2, 3.6], ['tuft1', 0.4, -3.9], ['fern', -5.4, -1.6], ['reeds1', 5.4, -0.8]]) K.decor(n, l, w);
  await K.trees([['bush_1', -2.2, 4.9], ['bush_3', 5.3, 4.8], ['bush_2', -5.6, 4.9], ['sapling_1', 2.4, 5]]);
  const list = [[0, 0]]; [2, 3, 4, 4, 3].forEach((n, r) => { for (let k = 0; k < n; k++) list.push([-(r + 1) * 1.72 - Math.abs(k - (n - 1) / 2) * 0.3, (k - (n - 1) / 2) * 1.95]); });
  const U = K.march(K.set(['rajput', 'horseman', 'rajput'], 0, list.map(([l, w]) => [l - 20, w * 0.95]), 7, 0.3), 4.9); for (const u of U) { const f = u.climb.f; u.climb.f = (s) => { const [l, w] = f(s); return [l + 15.6, w]; }; }
  K.camera([[-4, 3.3, 0, 0], [9, 3.3, 0, 0]]); return K.count();
} };
