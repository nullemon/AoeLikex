// 6. The first village, early morning on the bend of the Godavari: hall of bamboo and thatch, five huts, boats of the fishermen, the first field.
module.exports = { place: 'godavari', age: 1, colours: [1, 0], seconds: 2, before: 4, lay: async (K) => {
  const { g } = K; K.empty(); K.quiet = false; K.C = [139, 133]; K.age(1);
  K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 24 && Math.abs(w) < 24 && (e.kind === 'building' || (l > -9 && l < 8 && w > -5 && w < 8)); }); K.marks((m) => Math.hypot(m.x - K.C[0], m.y - K.C[1]) < 22 && !/reed|lily|lotus/.test(m.name));
  const got = [], put = (t, l, w, q = {}) => { const b = K.house(t, l, w, { r: 2, ...q }); got.push(t + (b ? '' : ' NO ROOM')); return b; };
  put('town', -2.4, 1, { r: 1 }); for (const [t, l, w, look] of [['house', 3.8, 0.4, 0], ['house', 4.4, 4.6, 1], ['house', -8, -1.4, 2], ['house', -7.2, 5.2, 0], ['house', 0.6, 6.6, 2], ['storehouse', -3, 7.8], ['mill', 7.6, 3]]) put(t, l, w, { look });
  const F = [[-10.8, 2.6], [-11.2, 7.4], [2, 11]].map(([l, w]) => put('farm', l, w, { r: 3 })).filter(Boolean); for (const f of F) { f.amount = f.def.food * 0.7; for (let k = 0; k < 3; k++) { const u = g.addUnit('villager', 0, f.x - 1 + k, f.y + 0.6 - (k % 2)); g.cmdGather([u], f); } }
  for (const [n, l, w] of [['well', 2, 3.4], ['pots', 2.7, 3.8], ['cart', -5, 9.4], ['haystack', -8.8, 8], ['cow', -9.2, -3.4], ['cow2', -7.6, -3.8], ['buffalo', 8.8, 0.4], ['woodpile', -5.4, 7.6], ['bed', 5.8, 1.6], ['peacocks', 0.4, -3], ['fishingboat', 7.4, -4.2]]) K.decor(n, l, w);
  K.stroll([[-9, 3.4], [-5, 5], [-0.4, 4.4], [2.6, 4.6], [6.4, 6.6]], 9, 'villager', 'food'); K.stroll([[-8.4, 0.6], [-6, -1.6], [-3, -3], [1.4, -1.6], [2.4, 2.4]], 7, ['villagerw', 'villager'].filter((t) => t in K.U), 'wood'); K.stroll([[-4.6, 9.6], [-1, 8.6], [3.2, 7.6]], 5, 'villager', 'wood'); K.stroll([[2, -2.6], [2.2, 0], [1.8, 2.6]], 4, 'villager');
  K.camera([[-1, 2.05, -1.6, 0.6], [4, 2.05, -1.6, 0.6]]);
 
  return got;
} };
