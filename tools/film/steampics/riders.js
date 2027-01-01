// 8. The plain by the Godavari, where Peshwa Bajirao rode in 1728: a wedge of riders in saffron breaks through the tall grass, which lies flat behind them; before it the last scouts of the other side.
module.exports = { battle: 'palkhed', colours: [7, 1], seconds: 3, before: 4.2, lay: async (K) => {
  const { g } = K; K.empty(); K.age(3, 3); K.C = [176, 163]; K.war(); K.marks((m) => Math.hypot(m.x - 176, m.y - 163) < 24 && !/reed|lily|lotus|rock|flower/.test(m.name)); K.M.land.roads = []; K.face(7); K.gone((e) => { const [l, w] = K.Q(e); return e.kind === 'node' && l > -26 && l < 16 && w > -9 && w < 9; });
  K.gone((e) => e.kind === 'building' && K.Q(e)[0] > 0 && K.Q(e)[0] < 14 && Math.abs(K.Q(e)[1]) < 15); K.green((l, w) => Math.abs(l) < 32 && w > -14 && w < 20 && K.wave(l, w) > -9); K.wild(-32, 20, -12, 18, 1.02);
  await K.trees([['mango_1', -10, 9.4], ['neem_1', -7.4, 11], ['palash_1', 9.4, 10.8], ['coconut_1', 11, 9.4]]); for (const [l, w, look] of [[7, 9.8, 0], [3.6, 11.4, 1], [10, 12, 2]]) K.house('house', l, w, { look }); K.scatter(['tree'], -13, -4, 9, 14, 5, 2.4);
  // one wedge at the gallop, seen near: one rider ahead, every row broader by one
  const list = []; for (let r = 0; r < 6; r++) for (let k = 0; k <= r; k++) list.push([3.3 - r * 1.95 - Math.abs(k - r / 2) * 0.35, 0.4 + (k - r / 2) * 2.5]); for (let r = 0; r < 3; r++) for (let k = 0; k < 5; k++) list.push([-8.6 - r * 2, 0.4 + (k - 2) * 2.5 + (r % 2 ? 1.2 : 0)]);
  const host = K.march(K.set(['rajput', 'horseman', 'rajput'], 0, list, 7, 0.45), 4.4), scouts = K.march(K.set('horseman', 1, [[6.3, -2.3], [6.9, 2.1], [8.6, -0.4], [9.4, 3.6]], 7, 0.3), 4.5); K.lead = host[0]; for (const u of [...host, ...scouts]) { const f = u.climb.f; u.climb.f = (s) => f(s); }
  K.camera([[-1, 2.75, 0, 0.5], [4, 2.75, 0, 0.5]]);
  return K.count();
} };
