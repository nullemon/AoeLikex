// 8. Clouds come over the hills of the Sahyadri; the peacock opens its fan, as they do before the rain.
module.exports = { battle: 'pratapgad', seconds: 5.4, before: 2, lay: async (K) => {
  K.empty(); K.noBeasts(); K.C = [146, 240]; K.look(2, 0, 0);
  const pea = K.beast('peacock', 0.6, 1.4, 1, 'stand'); K.when(1.1, () => { pea.pin = 'fan'; pea.an = 'fan'; pea.t = 0; pea.left = 99; pea.f = 0; }); K.beast('peahen', 2.6, 2.6, 3, 'peck'); K.beast('peahen', -1.7, 2.9, 7, 'stand'); K.beast('peahen', 0.2, 4.2, 5, 'peck'); K.beast('peacock', -7.6, 4.6, 7, 'stand'); K.beast('langur', 7.2, 1.6, 2, 'sit'); K.beast('langur', 7.9, 2.4, 3, 'sit');
  const dark = K.ramp([[0, 0], [5.4, 1]]); K.sky([[0, 0.5, 0.3, 0, 0, 0, 0, 0], [6, 1, 0.7, 0, 0, 0, 0, 0]]);
  K.mist({ where: [[-14, -12, 15, 1], [0, -14, 15, 1], [13, -12, 14, 1]], thick: K.ramp([[0, 0.25], [5.4, 0.85]]), col: '#c3cddb', speed: 5 });
  // the shadow of the clouds comes down over the hillside; its edge is broad and uneven
  K.more = (c, w, h, s) => { const y = h * (-0.75 + 0.36 * s), g = c.createLinearGradient(w * 0.1, y - h * 0.1, 0, y + h * 0.75); g.addColorStop(0, '#93a1b6'); g.addColorStop(0.4, '#aab5c4'); g.addColorStop(1, '#ffffff'); c.globalCompositeOperation = 'multiply'; c.globalAlpha = 1; c.fillStyle = g; c.fillRect(0, 0, w, h); };
  K.hour = (s) => ({ tone: K.mix([[0, '#fff0d4'], [5.4, '#e9ebef']])(s), gain: '#262420', grey: 0.12 * dark(s) });
  K.glide(TALL ? [[0, 1.12, 20, -60], [5.4, 1, 20, 0]] : [[0, 1.16, 0, -40], [5.4, 0.84, 40, 30]]); return { at: K.C };
} };
