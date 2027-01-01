// The village on the bank of the Ganges: the first shot (before dawn) and the last (night). The same place, the same lamp, the same boat.
module.exports = async (K, last) => {
  const { g } = K; K.empty(); K.noBeasts(); K.C = [225, 132]; K.age(1);
  K.marks((m) => { const [l, w] = K.Q(m); return Math.abs(l) < 24 && Math.abs(w) < 24; }); K.clear(-14, 18, 1, 12); K.gone((e) => e.def && e.def.wet && e.kind !== 'unit');
  K.look(2.1, TALL ? 4.6 : 3.4, 0.4);
  const home = K.house('house', 5.2, 5.2, { r: 2, look: 0 }), left = K.house('house', -5.2, 5.6, { r: 2, look: 1 }), far = K.house('house', 12.6, 6.4, { r: 2, look: 2 }), low = K.house('house', -11.4, 7.4, { r: 2, look: 0 }), under = K.house('house', 0, 10.6, { r: 2, look: 1 });
  K.decors([['fishingboat', -1.2, 2.2], ['pots', 3.4, 6.4], ['woodpile', 8.2, 6.6], ['haystack', -8.6, 9.4], ['reeds1', -8.2, 1.4], ['reeds2', -6.9, 1.6], ['reeds1', 9.6, 1.5], ['reeds2', 10.4, 2], ['pads', 7.6, -0.6], ['lotus', 8.6, 0], ['pads', -4.2, -0.4], ['cart', 10, 7.6], ['pots', 7.4, 5], ['bed', 8.4, 9.6], ['lotus', 1.6, -1.4], ['pads', 2.6, -0.9], ['reeds1', -2.8, 1], ['reeds2', 4.2, 0.6], ['woodpile', -2.6, 5.4]]);
  const no = await K.trees([['mango_1', 9.4, 9.2], ['coconut_1', 8.6, 3.6], ['coconut_2', -8.4, 4], ['banana', 2.4, 7.4], ['bamboo_1', -14.6, 5], ['coconut_3', 15.8, 4.2], ['jamun_1', -3.4, 13.4], ['neem_1', 14.4, 10.8]].filter((q) => K.R.sprites.man.nodes[q[0]]));
  K.beast('cow', -2.6, 8.2, 7, 'lie', { sheet: 'cow_a' }); K.beast('dog', 5.4, 9, 0, 'lie');
  return { C: K.C, houses: [home, left, far, low, under].map((e) => e && K.Q(e).map((n) => +n.toFixed(1))), no, home, left, far, low, under };
};
