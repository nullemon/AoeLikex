// Moving picture 4: one village through the four ages. Every building takes on its new look by the game's own rule, from the hall outwards (js/town.js), only quicker; with each age new houses go up between the old ones.
module.exports = { place: 'kaveri', age: 1, colours: [0, 1], loop: 6, fold: 0.6, fps: 20, before: 3, film: { '/js/town.js': [['GATHER = 1.15, FAST = 9, LAST = 5.2', 'GATHER = 0.12, FAST = 26, LAST = 0.9'], ['T = e.def.line || this.calm ? 0.35 : hall ? 1.0 : 0.7', 'T = 0.3']] }, lay: async (K) => {
  const { g } = K; K.empty(); K.C = [141, 140.5]; K.age(1); K.noPrints();
  K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 22 && Math.abs(w) < 22 && (e.kind === 'building' || (Math.abs(l) < 11 && Math.abs(w) < 8)); }); K.marks((m) => Math.hypot(m.x - K.C[0], m.y - K.C[1]) < 22 && !/reed|lily|lotus/.test(m.name)); K.green((l, w) => Math.abs(l) < 14 && Math.abs(w) < 7 && K.wave(l, w) > -0.6 && K.floor(...K.P(l, w)) < 2);
  const put = (t, l, w, look) => K.house(t, l, w, { look, r: 2 }); put('town', -0.4, -0.6); put('house', 4.4, 0.6, 0); put('house', -5.2, 2.4, 1); put('house', 1.4, 4.6, 2); await K.trees([['mango_1', -6.4, -2.4], ['coconut_1', 6.8, 3.4]]);
  const kinds = ['town', 'house', 'market', 'storehouse', 'smithy', 'vidya', 'barracks', 'tower']; await K.ages(kinds);
  const later = (s, list) => list.forEach(([t, l, w, look], k) => K.when(s + k * 0.13, () => { K.house(t, l, w, { look, r: 2 }); })); later(1.35, [['house', -3.4, 5, 0], ['storehouse', 4.6, 4.2], ['house', 5.4, -3.6, 1]]); later(2.85, [['market', -6.2, -1.6], ['house', -1.4, 5.8, 2], ['smithy', 7.6, 1.6]]); later(4.3, [['house', -7.4, 4.8, 2], ['tower', 7.4, -1.4], ['house', 3.2, 6.6, 1], ['house', -4, -4.4, 0]]);
  for (const [t, a] of [[1.3, 2], [2.8, 3], [4.25, 4]]) K.when(t, () => { g.players[0].age = a; });
  K.stroll([[-5, 4.4], [-1, 3.2], [2.6, 3.2], [5.6, 2.8]], 8, 'villager', 'food'); K.stroll([[3.4, -2], [3.4, 2.4], [0, 3.4]], 4, 'villager', 'wood');
  K.camera([[-4, 2.15, 0.2, 0.8], [9, 2.15, 0.2, 0.8]]); return K.count();
} };
