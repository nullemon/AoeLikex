// Moving picture 3: clouds come over the town, rain falls, puddles fill, and one house after the other lights its lamps. In the game this takes minutes; here the sky is hurried.
module.exports = { place: 'tungabhadra', age: 3, colours: [1, 0], loop: 5.6, fold: 0.9, fps: 20, before: 4, film: { '/js/hearth.js': [['const UP = 4, DOWN = 12;', 'const UP = 1.1, DOWN = 1;'], ['wet = weather.rain > 0.05 || weather.wet > 0.5', 'wet = window.now > 1.9 + (e.id * 0.618 % 1) * 1.1']] }, lay: async (K) => {
  const { g } = K; K.empty(); K.quiet = false; K.C = [148, 153]; K.age(3);
  K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 24 && Math.abs(w) < 26 && (e.kind === 'building' || (Math.abs(l) < 9 && w > -6 && w < 10)); }); K.marks((m) => Math.hypot(m.x - K.C[0], m.y - K.C[1]) < 24 && !/reed|lily|lotus/.test(m.name));
  for (const [t, l, w, look] of [['town', -6.6, -1.4], ['market', 3.6, 2.6], ['house', -1.2, 3.8, 0], ['house', 2.6, 6.6, 1], ['house', -3, 7.2, 2], ['house', 6.6, -0.2, 2], ['house', 0.6, -2.6, 1], ['house', 7.6, 5.4, 0], ['house', 4, -4.6, 0], ['house', -7.4, 5, 1], ['house', -0.8, -6.4, 2], ['house', 8.8, -4.6, 1]]) K.house(t, l, w, { look, r: 2 });
  for (const [n, l, w] of [['well', -2.8, 1.2], ['pots', -2.2, 1.6], ['lamp', 1.4, 1], ['wares1', 1.6, 4.8]]) K.decor(n, l, w); await K.trees([['coconut_1', 5, 5.2], ['bananas_1', -4.8, 4.6], ['mango_1', 3.4, -1.4]]);
  K.stroll([[-5, 2.4], [-1, 1.6], [2.4, 0.6], [5, 1.2]], 7, 'villager', 'food'); K.stroll([[-4.4, 6], [0.4, 5.4], [4.6, 4.8]], 5, ['villagerw', 'villager'].filter((t) => t in K.U), 'wood');
  await K.homes(); K.duskUnder((s) => 0.42 * Math.max(0, Math.min(1, (s - 0.7) / 1.8)));
  K.sky([[-9, 0.15, 0.25, 0, 0, 0, 0, 0], [0.5, 0.2, 0.3, 0, 0, 0, 0, 0], [1.3, 0.9, 0.7, 0.35, 0, 0.3, 0.05, 0], [2.4, 1, 0.7, 1, 0, 0.9, 0.5, 0.5], [4, 1, 0.6, 1, 0, 1, 0.95, 0.9], [9, 1, 0.6, 1, 0, 1, 1, 1]]);
  K.camera([[-4, 2.5, 0.2, 1.2], [9, 2.5, 0.2, 1.2]]); return K.count();
} };
