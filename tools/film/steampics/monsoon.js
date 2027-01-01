// 3. The monsoon at dusk: the rain has come over the town by the Tungabhadra, lamps in all windows, everybody hurries home.
module.exports = { place: 'tungabhadra', age: 3, colours: [1, 0], seconds: 2, before: 4, lay: async (K) => {
  const { g, R } = K; K.empty(); K.quiet = false; K.C = [148, 153]; K.age(3);
  K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 24 && Math.abs(w) < 26 && (e.kind === 'building' || (Math.abs(l) < 9 && w > -6 && w < 10)); }); K.marks((m) => Math.hypot(m.x - K.C[0], m.y - K.C[1]) < 24 && !/reed|lily|lotus/.test(m.name));
  const got = {}, put = (t, l, w, q = {}) => { const b = K.house(t, l, w, { r: 2, ...q }); if (!b) console.log('no room', t, l, w); got[t] = (got[t] || 0) + (b ? 1 : 0); return b; };
  K.green((l, w) => Math.abs(l) < 22 && Math.abs(w) < 22 && K.wave(l, w) > -0.5);
  put('town', -1, 0, { r: 1 });
  for (const [t, l, w, look] of [['market', 6.4, 3.4], ['house', 1.6, 6.2, 0], ['house', -3.6, 7, 1], ['house', 5.4, 8.4, 2], ['house', -7.6, 4.6, 2], ['house', 8.8, -0.8, 1], ['house', 11, 5.6, 0], ['smithy', -9.6, -1.6], ['house', 5.8, -4, 0], ['house', -8.4, 9.6, 0], ['house', 0.8, 11, 1], ['house', 10.4, 10, 1], ['vidya', -5.8, -7], ['house', 2.8, -8, 2], ['house', -12.6, 6.4, 1], ['house', 13.4, 1.6, 2], ['tower', 9.4, -5], ['house', -13, 1.4, 0], ['mill', -4, 11.4]]) put(t, l, w, { look });
  for (const [n, l, w] of [['well', 2.8, 3.4], ['pots', 3.4, 3.8], ['wares1', 8.8, 5.2], ['cart', -5.4, 4.4], ['lamp', 1.8, 2.4], ['lamp', -5, 2.6], ['lamp', 4.6, 6.2], ['haystack', -6.4, 11]]) K.decor(n, l, w);
  await K.trees([['peepal_1', 4, -1.4], ['coconut_1', -4.8, 9.2], ['coconut_2', 8, 7.4], ['bananas_1', -1, 8.4], ['neem_1', -9.4, 1.6], ['mango_1', 13, 8.2], ['coconut_3', 12, -3], ['banyan_1', -12, 10.6]]);
  K.stroll([[-11, 4.4], [-6, 6.6], [-0.6, 4.6], [4.2, 4.6], [5.6, 6.2]], 10, 'villager', 'food'); K.stroll([[-6.4, 1], [-5.2, 4.2], [0.4, 8.8], [4, 10]], 8, ['villagerw', 'villager'].filter((t) => t in K.U), 'wood'); K.stroll([[8.4, 1.8], [4, 3.4], [3.4, 0], [3.4, -5]], 7, 'villager'); K.stroll([[9.4, 8], [8.4, 2.6], [11.4, 2.4]], 5, 'villager', 'food'); K.stroll([[-3, 4], [2, 4.4], [4, 1]], 3, 'guardsman'); K.stroll([[-9, 7.6], [-3, 4.8], [3.4, 5]], 2, 'horseman');
  // many stand under the eaves and wait
  { let n = 0; for (const e of g.ents.filter((q) => q.kind === 'building' && ['house', 'market', 'vidya', 'smithy'].includes(q.type))) for (const [a, b] of [[0.62, -0.12], [0.1, 0.62], [0.66, 0.28]]) { const x = e.x + e.size * a + 0.06, y = e.y + e.size * b + 0.06; if ((n++ * 7) % 5 > 2 || !K.free(x, y)) continue; const u = g.addUnit(n % 3 ? 'villager' : 'villagerw' in K.U ? 'villagerw' : 'villager', 0, x, y); u.stay = null; u.firm = 1; u.dir = a > b ? 0 : 2; } }
  await K.homes(); K.duskUnder(0.48); K.fires = () => K.lit ||= g.ents.filter((e) => e.kind === 'building' && e.type !== 'farm').map((e) => ({ x: e.x + e.size * 0.35, y: e.y + e.size * 0.35, r: e.type === 'town' ? 4.6 : e.type === 'market' ? 4.2 : 3.2 }));
  K.sky([[-9, 0.45, 1, 1, 0, 1, 0.95, 0.95], [9, 0.45, 1, 1, 0, 1, 0.95, 0.95]]);
  K.camera([[-1, 1.95, 0.4, 2], [4, 1.95, 0.4, 2]]);
 
  return got;
} };
