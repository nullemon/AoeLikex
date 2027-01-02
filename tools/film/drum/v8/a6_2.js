// Building: a great hall goes up from its first stones to the roof while the hammers fall.
module.exports = { place: 'ganges', age: 3, seconds: 1.5, before: 3, lay: async (K) => {
  const { g } = K; K.empty(); K.quiet = false; K.age(3); K.need = /_a3/; const [C, worth] = K.find(-12, 12, -13, 12); K.gone((e) => (e.kind === 'node' || e.kind === 'building') && Math.hypot(e.x - C[0], e.y - C[1]) < 12); K.marks((m) => Math.hypot(m.x - C[0], m.y - C[1]) < 15);
  const b = K.house('wonder', 0, -1.4, { r: 1, built: false }), a = b.size || 6, x0 = b.tx, y0 = b.ty, P = (x, y) => K.Q({ x, y }); const set = () => { const s = window.now, q = Math.max(0.3, Math.min(0.985, 0.3 + 0.69 * (s + 0.3) / 1.7)); b.progress = q; b.hp = b.maxHp * q; }; K.each(set); window.now = -3; set();
  for (let k = 0; k < 8; k++) { K.works(K.who(k % 3 ? 'villager' : 'mastersmith' in K.U && 0 ? 'mastersmith' : 'villager'), 'build', ...P(x0 + 0.4 + k * (a - 0.6) / 7, y0 + a + 0.35), 6, (k * 0.17) % 0.5, 0.5); K.works(K.who('villager'), 'build', ...P(x0 + a + 0.35, y0 + 0.4 + k * (a - 0.6) / 7), 4, (k * 0.23) % 0.5, 0.5); }
  for (const [t, l, w, look] of [['house', -8, -6, 1], ['house', 8.5, -6, 0], ['house', -5, -10, 2], ['house', 5, -10.5, 1], ['house', -10.5, -1, 0], ['house', 11, -1, 2]]) K.house(t, l, w, { r: 2, look });
  [['stone', [[-9, 5.4], [-4.6, 4.2], [-2, 3.6]], 1.3], ['wood', [[8.6, 5.6], [4.4, 4.4], [2, 3.8]], 1.3], ['stone', [[-1.4, 9], [-0.6, 6], [-0.2, 4.4]], 1.2], ['wood', [[-6.6, 7.4], [-3, 5.6], [-1, 4.6]], 1.25], ['stone', [[5.6, 8], [3, 6], [1, 4.8]], 1.2]].forEach(([r, way, v], k) => K.walks(K.who('villager'), way, v, -2.6 - k * 0.3, r));
  for (const [n, l, w] of [['stoneheap', -3.8, 5.2], ['woodpile', 4.6, 3.4], ['cart', -6.2, 4.4], ['stoneheap', 2.4, 6.4], ['elephant', 0, 0]].slice(0, 4)) K.decor(n, l, w);
  const e = K.who('elephant'); K.walks(e, [[10, 3.4], [3, 6.6]], 1, -3);
  K.camera([[-1, 2.15, 0, -0.6], [2.6, 2.3, 0, -1]]); K.light = { tone: ['#ffe9c6', 0.5], sun: [1.0, -0.1, 1, '#ffbf68', 0.42], edge: 0.32 }; K.air = { grey: 0.12, deep: 0.48, glow: 0.2, far: [0.16, 4], near: [0.9, 4], mist: ['#ffe4b8', 0.12, 0, 0.4, 1], beams: ['#ffd090', 0.22, -0.5], motes: 0.3 };
  return { ...K.count(), C, worth, b: [b.tx, b.ty, a] };
} };
