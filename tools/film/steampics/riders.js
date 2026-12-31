// 8. The plain by the Godavari, where Peshwa Bajirao rode in 1728: riders in saffron break through tall grass and leave lanes behind them; a few scouts of the other side ride for their lives.
module.exports = { battle: 'palkhed', colours: [7, 1], seconds: 3, before: 4.2, lay: async (K) => {
  const { g } = K; K.empty(); K.age(3, 3); K.C = [176, 163]; K.war(); K.marks((m) => Math.hypot(m.x - 176, m.y - 163) < 24 && !/reed|lily|lotus|rock|flower/.test(m.name)); K.M.land.roads = []; K.face(7); K.gone((e) => { const [l, w] = K.Q(e); return e.kind === 'node' && l > -26 && l < 16 && w > -9 && w < 9; });
  K.gone((e) => e.kind === 'building' && K.Q(e)[0] > 0 && K.Q(e)[0] < 14 && Math.abs(K.Q(e)[1]) < 15); K.green((l, w) => Math.abs(l) < 32 && w > -14 && w < 20 && K.wave(l, w) > -9); K.wild(-32, 20, -12, 18, 1.02);
  await K.trees([['mango_1', -10, 9.4], ['neem_1', -7.4, 11], ['palash_1', 9.4, 10.8], ['coconut_1', 11, 9.4]]); for (const [l, w, look] of [[7, 9.8, 0], [3.6, 11.4, 1], [10, 12, 2]]) K.house('house', l, w, { look }); K.scatter(['tree'], -13, -4, 9, 14, 5, 2.4);
  const lead = K.man('rajput', 0, -11, 0.2), host = [lead]; const rows = [[-12.8, -2], [-13.1, 2.3], [-14.8, -4.6], [-14.6, 0.2], [-15, 4.7], [-16.7, -2.2], [-16.5, 2.4], [-17.2, -6.4], [-18, 0.3], [-17.4, 6.3], [-19, -4], [-19.2, 3.9], [-20.4, -1.6], [-20.6, 1.9], [-20.8, -6.2], [-21.4, 5.8], [-22.4, 0.2], [-22.8, -3.6], [-23, 3.4], [-24.4, -1.4], [-24.6, 5.2], [-25, 1.4], [-25.6, -4.8], [-26, 3.4], [-27, -0.4], [-27.4, 2.4], [-28, -3], [-13.4, -5.9], [-15.6, 7.6], [-19, 7.8], [-23.6, -6], [-26, 6.6], [-29, 1], [-29.4, -1.9]];
  host.push(...K.set(['rajput', 'horseman', 'rajput'], 0, rows, 7, 0.6)); const scouts = K.set('horseman', 1, [[-7.6, -1.8], [-7, 2.2], [-5.6, 0.2], [-5.4, 4.6], [-4, 2.4], [-4.6, -3], [-3, 0.4], [-2.6, 5], [-2, -2.2], [-1.4, 2.6]], 7, 0.3);
  K.pace(host, 3.9); K.pace(scouts, 3.8); K.when(-9, () => { K.go(host, 40, 0); K.go(scouts, 40, 0); }); K.lead = lead;
  K.camera([[-1, 2.15, 0, 0.8], [4, 2.15, 0, 0.8]]);
  return K.count();
} };
