// 1. ELEPHANTS. A calm line of spearmen before a wood, their backs to us. The ground shakes, birds go up, the trees part, the war elephants come, straight at us.
module.exports = { battle: 'kalinga', seconds: 13.4, before: 2, lay: async (K) => {
  const { g } = K; K.empty(); K.age(3); const field = K.field(); K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 24 && Math.abs(w) < 48; }); K.marks((m) => { const [l, w] = K.Q(m); return Math.abs(l) < 24 && Math.abs(w) < 48; }); K.wild(-14, 14, -8, 34, 0.24);
  // ---- the wood: thick to the top of the picture, its edge a loose bow at w = -6
  const names = ['mango_1', 'mango_2', 'mango_3', 'banyan_2', 'teak_1', 'teak_2', 'teak_3', 'tamarind_1', 'neem_1', 'banyan_1', 'neem_2', 'bamboo_1', 'bush_1', 'bush_2', 'bush_3', 'bush_4']; await K.fetch(names);
  const big = names.slice(0, 11), put = [], gate = [];
  for (let t = 0; t < 2600; t++) { const l = -11 + K.rnd() * 22, w = -44 + K.rnd() * 39, edge = -6.2 - 1.1 * Math.sin(l * 0.9) + Math.abs(l) * 0.28; if (w > edge || put.some(([a, b]) => Math.hypot(a - l, (b - w) * 0.62) < (w > -13 ? 1.08 : 1.5))) continue; const e = K.tree(big[Math.floor(K.rnd() * big.length)], l, w); if (e) { put.push([l, w]); if (Math.abs(l) < 4.4 && w > -19) gate.push(e); } }
  for (const [n, l, w] of [['bush_1', -4.6, -3.6], ['bush_3', 4.2, -3.8], ['bush_2', -2.9, -4.6], ['bush_4', 2.9, -4.9], ['fern', 0.2, -4.6], ['shrub', 5, -2.6], ['shrub', -5.3, -2.2], ['tuft1', -3.8, 13.5], ['tuft2', 3.7, 15.5], ['shrub', -3.1, 14.6], ['tuft1', 1.4, 16], ['fern', 3.1, 13.4]]) K.decor(n, l, w);
  K.grow();
  // ---- the line: blue, two ranks, not one like the other
  const line = []; for (let r = 0; r < 4; r++) for (let k = 0; k < 11; k++) { const l = (k - 5) * 0.95 + (r % 2) * 0.48 + (K.rnd() - 0.5) * 0.22, w = 4.4 + r * 1.95 + 0.4 * Math.sin(l * 0.9) + (K.rnd() - 0.5) * 0.5, u = K.one('spearman', 1, [[l, w]], 0, { look: 5 }); if (u) { u.at0 = [l, w]; line.push(u); } }
  // ---- the great ones: first the greatest, then the herd behind it
  const E = [], herd = [['warelephant', 0.1, -23.5], ['elephant', -1.75, -25.4], ['warelephant', 1.85, -25.9], ['warelephant', -0.5, -28.2], ['elephant', 3.4, -28.6], ['warelephant', -2.9, -28.9], ['elephant', 1.3, -30.7], ['warelephant', -1.7, -32.2], ['warelephant', 2.8, -32.7], ['elephant', 0.3, -34.9], ['elephant', -3.4, -35.2], ['warelephant', 1.6, -37], ['warelephant', -1.2, -38.6], ['elephant', 3.2, -39], ['warelephant', 0.6, -41.4], ['elephant', -2.7, -42]];
  herd.forEach(([t, l, w], k) => { const u = K.one(t, 0, [[l, w], [l, -4], [l * 0.95, 60]], [[0, 2.9 + (k % 3) * 0.05], [7, 3.6 + (k % 3) * 0.05]], { from: -0.4 - (k % 4) * 0.07, first: 1, gait: 'rush' }); if (u) { u.pace0 = k * 0.37; E.push(u); } });
  K.fix = E;
  const steps = [0.3, 1.5, 2.5, 3.2, 3.75, 4.2, 4.6, 4.95, 5.3]; steps.forEach((t, k) => { K.shocks.push([t, 5 + k * 1.1]); K.shivers.push([t, 0.35 + k * 0.08, 0, -14, 16]); }); for (let t = 5.62, k = 0; t < 13.4; t += 0.3, k++) { K.shocks.push([t, t < 9.5 ? 9 : Math.max(2.5, 9 - (t - 9.5) * 3)]); K.shivers.push([t, 0.7, 0, -8, 9]); }
  K.each((s) => { for (const e of gate) { if (e.fell) continue; const [l, w] = K.Q(e); for (const u of E) { const [a, b] = K.Q(u); if (w - b < 3.4 && w - b > -1 && Math.abs(l - a) < 1.9) { const v = (l - a || 0.1) > 0 ? 1 : -1; K.lean(e, s, v * (1.36 + (e.id % 5) * 0.03), 0.62); if (w > -13) K.shocks.push([s + 0.6, 7]); break; } } } });
  K.birds(0.34, 'egret', 9, -1.2, -5.6, 0.55, 1, 1.6); K.birds(0.4, 'egret', 6, 1.8, -6.4, -0.9, 0.7, 1.4); K.birds(1.56, 'egret', 7, 0.4, -7, 1, 0.35, 2); K.birds(2.55, 'egret', 5, 0.5, -7, -1, 0.5, 2);
  K.each((s) => { for (const u of line) if (!u.ran) u.way.before = u.way.end = s < 4.1 + (u.id % 7) * 0.09 ? 'idle' : 'guard'; });
  // nobody is trodden down: whoever is before the breast of an elephant springs aside and runs
  const order = line.slice().sort((a, b) => Math.abs(a.at0[0]) - Math.abs(b.at0[0])); order.forEach((u, k) => { const [l, w] = u.at0, side = l >= 0 ? 1 : -1, t = 7.3 + Math.abs(l) * 0.1 + (w - 4.6) * 0.11 + (u.id % 5) * 0.05; K.when(t, () => { u.ran = 1; K.on(u, [[l + side * 1.2, w + 2.4], [side * (7.5 + (k % 4)), w + 2.4 + (6.3 - Math.abs(l)) * 2]], 3.1 + (k % 4) * 0.2, { gait: 'walk' }); }); });
  K.camera([[-1, 3.5, 0, 1.6], [4.4, 3.2, 0, -0.6], [6, 3.25, 0, -0.8], [8.4, 4.1, 0, 3.6], [10.4, 4.9, 0, 6.6], [13.5, 4.6, 0, 7.4]]);
  K.light = (s) => ({ tone: ['#ffe2b4', 0.55], sun: [-0.1, 0.05, 1.5, '#ffb050', 0.42], haze: ['#ffdca0', 0.26 * (1 - Math.max(0, Math.min(1, (s - 4.5) / 2.5))), 0.4], edge: 0.32 });
  return { field, trees: put.length, gate: gate.length, line: line.length, E: E.length, ...K.count() };
} };
