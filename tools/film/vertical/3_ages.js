// 3. FOUR AGES. One village, one unmoving eye, four strokes of the drum: bamboo and thatch, timber and tile, carved stone, red sandstone and domes. The new age runs outwards from the hall over all the roofs.
module.exports = { place: 'ganges', age: 1, seconds: 14.4, before: 3, lay: async (K) => {
  const { g } = K; K.empty(); K.quiet = false; K.age(1); K.need = /_a[1234]/; const field = K.field(9, 26); K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 9.5 && Math.abs(w) < 26 && (e.kind === 'building' || e.kind === 'node'); }); K.marks((m) => { const [l, w] = K.Q(m); return Math.abs(l) < 10 && Math.abs(w) < 26; });
  const T = 3.2, B = [[], [], [], []], put = (age, t, l, w, look) => { const b = K.house(t, l, w, { r: 2, look, built: age === 1 }); if (!b) return bad.push(t + '@' + l + ',' + w); b.age0 = age; b.at0 = [l, w]; B[age - 1].push(b); return b; }, bad = [];
  put(1, 'town', 0, -2.5); put(1, 'house', -3.9, -7.6, 0); put(1, 'house', 3.6, -8.6, 1); put(1, 'house', -4.6, 2.4, 2); put(1, 'house', 4.3, 1.6, 0); put(1, 'storehouse', -1.6, 6.2); const F = [put(1, 'farm', 3.2, 9), put(1, 'farm', -4.4, 11.4)].filter(Boolean);
  put(2, 'house', 0, -11.6, 2); put(2, 'market', 0.1, 13.6); put(2, 'house', 5, -4.2, 1); put(2, 'house', -5.4, -2.6, 1); put(2, 'house', -4.6, 17.2, 0);
  put(3, 'smithy', -4.2, -13.2); put(3, 'vidya', 4.4, -14.2); put(3, 'house', 4.8, 15.6, 2); put(3, 'house', -0.2, 19.6, 1); put(3, 'house', 0.4, -17.4, 0);
  put(4, 'stable', -4.4, -19.4); put(4, 'barracks', 4.4, -20.4); put(4, 'house', 4.8, 20.6, 1); put(4, 'house', -4.6, 22, 2);
  // what comes with an age is built up while the one before it still lasts, and stands finished on the stroke
  B.forEach((L, a) => { if (!a) return; L.forEach((b, k) => { const at = a * T, from = at - 1.9 + (k % 3) * 0.2; K.each((s) => { const q = Math.max(0.02, Math.min(1, (s - from) / (at - from))); if (s < at) { b.hidden0 = s < from; b.progress = Math.min(0.97, q); b.hp = b.maxHp * b.progress; b.built = false; } else if (!b.built) { b.built = true; b.progress = 1; b.hp = b.maxHp; } }); }); });
  { const f = K.R.drawBuilding.bind(K.R); K.R.drawBuilding = (c, e, v) => { if (e.hidden0) return; f(c, e, v); }; }
  [2, 3, 4].forEach((a) => K.when((a - 1) * T - 1.15, () => { g.enterAge(0, a); })); K.shocks.push([0, 4], [T, 5], [2 * T, 6], [3 * T, 8]);
  // ---- the people: more with every age
  for (const f of F) { f.amount = f.def.food * 0.8; for (let k = 0; k < 3; k++) g.cmdGather([g.addUnit('villager', 0, f.x - 1 + k, f.y + 0.6 - (k % 2))], f); } K.each(() => { for (const f of F) f.amount = Math.max(f.amount, f.def.food * 0.7); });
  const W1 = [[-2.4, 4.4], [2.2, 4.4], [2.4, 1.4], [6, -1.4]], W2 = [[-2.2, 4.6], [-2.2, 9.6], [0.2, 10.4], [2.6, 12.4]], W3 = [[-2.4, -6], [1, -7], [2.2, -11.6], [2.4, -16]], W4 = [[-6.4, 6.6], [-3, 5], [1.4, 5.4], [6.4, 5.4]];
  K.stroll(W1, 5, 'villager', 'food'); K.stroll(W2, 5, 'villager', 'wood'); K.stroll(W3, 4, 'villager', 'food');
  K.when(T, () => { K.stroll(W4, 6, 'villager', 'stone'); K.stroll([[-2.2, 10], [-2, 16.4], [2.4, 17.6]], 4, 'villager', 'food'); K.stroll([[2.2, -7], [2.2, -12], [-2.4, -14.8]], 4, 'villager'); });
  K.when(2 * T, () => { K.stroll(W1, 4, ['spearman', 'guardsman']); K.stroll(W4, 5, 'villager', 'food'); K.stroll([[-2.4, -7], [-2, -15.6], [2, -19.6]], 5, 'villager', 'stone'); K.stroll([[2.4, 11], [2.4, 18], [-2.4, 19.6]], 4, 'villager'); });
  K.when(3 * T, () => { K.stroll([[-6.4, 7.4], [6.4, 7.4]], 4, ['horseman', 'rajput']); K.stroll(W2, 4, ['guardsman', 'villager']); K.stroll([[-6, 4.9], [6.4, 4.3]], 1, 'elephant'); });
  for (const [n, l, w] of [['well', 2.3, 5.6], ['pots', 3, 5.1], ['haystack', -2.3, 13.4], ['cow', -6.3, 8.4], ['buffalo', 6.2, 4.9], ['woodpile', -3.3, 5.2], ['peacocks', 1.9, -9.6], ['wares1', -2.3, 4.2], ['hen', 1, 2]]) K.decor(n, l, w);
  { const n = ['mango_1', 'neem_1', 'coconut_1', 'bananas_1', 'tamarind_1', 'coconut_3', 'neem_2', 'bananas_3']; await K.fetch(n); for (const [k, [l, w]] of [[-6.6, -9.6], [6.4, -11], [-6.4, -16.4], [6.6, 6.4], [-6.6, 7.4], [6.3, 12], [-2, 23.6], [1.9, 24.6], [-6.6, 14.6], [1.9, -4.9], [-1.8, -23], [6.4, -17.6], [6.6, 24]].entries()) K.tree(n[k % 8], l, w); K.grow(); }
  K.camera([[-3, 2.3, 0, -0.6], [15, 2.3, 0, -0.6]]); const cam = K.cam; K.cam = () => cam(0); await K.ages();
  K.light = (s) => { const q = Math.min(1, s / 12); return { tone: [q < 0.5 ? '#eef2ff' : '#ffe9c8', 0.35 + 0.25 * Math.abs(q - 0.5)], sun: [-0.05, 0, 1.4, '#ffb050', 0.16 + 0.22 * q], edge: 0.3 }; };
  return { field, bad, n: B.map((b) => b.length), ...K.count() };
} };
