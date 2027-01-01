// 8. The shadow of the clouds comes over the ripe fields: people leave the sickles and run home with the sheaves; at the edge a peacock opens its fan, as they do before the rain.
module.exports = { battle: 'chittor', seconds: 6.6, before: 2, lay: async (K) => {
  K.empty(); K.noBeasts(); K.C = [150, 271]; K.look(2.6, 0, 0); K.clear(-15, 15, -16, 16, (e) => e.kind === 'node' && e.type !== 'tree'); if (K.g.task && K.g.task.foe) K.g.task.foe.dress = [];
  K.wild(-15, 15, -14, 16, 0.6);
  const no = await K.trees([['mango_1', -7.4, -5.4], ['neem_1', -2.6, -7.8], ['mango_2', 8.6, -7.6], ['banana', 5.4, 2], ['palash_1', 2.2, -9], ['coconut_1', 7.6, 7.6], ['jamun_1', -9.4, 5.4]].filter((q) => K.R.sprites.man.nodes[q[0]]));
  K.decors([['cart', 4.4, -0.4], ['haystack', 6.8, -4.6], ['haystack', 8.2, -3.6], ['woodpile', 2.4, 1.6], ['pots', 4.5, 7.6], ['shrub', -8, 7.6]]);
  // they reap; the light goes; one after another they stand up, take the basket and run
  [[-5.4, 1.2, 1.5, 11], [-4.2, 0.4, 2.1, 14, 'villagerw'], [-3.6, 2.4, 1.1, 12], [-2.4, 1.6, 1.8, 10], [-2.6, 3.2, 4.5, 13, 'villagerw']].forEach(([l, w, t, c, who], k) => { const u = K.walk(who || 'villager', [[l, w], [l + 1.6, w + 0.2], [-1.2, 3.4 + k * 0.25], [-1.4, 5.6 + k * 0.25], [0.8, 6.9 + k * 0.2], [5.6, 6.3 + k * 0.1]], 2.0, { cloth: c, from: t, before: 'reap' }); u.animT = k * 0.37; u.dir = 0; K.when(t, () => { u.carry = { res: 'food', n: 10 }; }); });
  K.walk('villager', [[-9, -3.6], [-3, -4.6], [2.6, -2.6], [6, 0.6], [9, 3.6]], 2.0, { cloth: 15, load: 'wood', from: 0.2 }); K.walk('villagerw', [[9, -7], [5.4, -5], [5.9, -1.4], [5.6, 1.4], [4.4, 3.2]], 1.9, { cloth: 12, pot: true, calm: false, from: 0.4 });
  const pea = K.beast('peacock', 1.9, -3.4, 1, 'stand'); K.when(1.0, () => { pea.pin = 'fan'; pea.an = 'fan'; pea.t = 0; pea.left = 99; pea.f = 0; }); K.beast('peahen', 3.1, -2.6, 3, 'peck'); K.beast('peahen', 0.6, -2.8, 7, 'stand');
  K.beast('cow', 7.2, 0.4, 3, 'stand', { sheet: 'cow_c' }); K.beast('goat', -6.4, -2.6, 0, 'graze'); K.beast('goat', -5.6, -3.2, 2, 'graze'); K.beast('goat', -6.9, -3.5, 7, 'stand');
  const dark = K.ramp([[0, 0], [5.4, 1]]); K.sky([[0, 0.5, 0.6, 0, 0, 0, 0, 0], [6, 1, 0.95, 0, 0, 0, 0, 0]]);
  // the shadow of the clouds comes over the fields; its edge is broad and uneven, a last piece of sun runs before it
  K.more = (c, w, h, s) => { const q = -0.45 + 0.30 * s, g = c.createLinearGradient(w * (q - 0.5), h * (q - 0.4), w * (q + 0.25), h * (q + 0.35)); g.addColorStop(0, '#a3b0c4'); g.addColorStop(0.5, '#bac4d2'); g.addColorStop(1, '#ffffff'); c.globalCompositeOperation = 'multiply'; c.globalAlpha = 1; c.fillStyle = g; c.fillRect(0, 0, w, h); };
  K.hour = (s) => ({ tone: K.mix([[0, '#ffe2bc'], [5.4, '#f0f1f2']])(s), gain: '#343230', grey: 0.1 * dark(s), deep: 0.26 });
  K.longShadows(1.7, 0.55, K.ramp([[0, 0.42], [4.5, 0.06]]));
  K.glide(TALL ? [[0, 1.1, 0, 0], [6.6, 1, 0, 0]] : [[0, 1, -130, 20], [6.6, 1.14, 60, 0]]); return { no };
} };
