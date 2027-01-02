// Soldiers come out of the barracks, two and two, and turn to the field.
module.exports = { place: 'ganges', age: 4, seconds: 1.5, before: 3, lay: async (K) => {
  const { g } = K; K.empty(); K.quiet = false; K.age(4); K.need = /_a4/; const [C, worth] = K.find(-11, 11, -12, 12); K.gone((e) => (e.kind === 'node' || e.kind === 'building') && Math.hypot(e.x - C[0], e.y - C[1]) < 13); K.marks((m) => Math.hypot(m.x - C[0], m.y - C[1]) < 15);
  const b = K.house('barracks', -2.6, -3.4, { r: 1 }), a = b.size || 3, door = K.Q({ x: b.tx + a - 0.5, y: b.ty + a / 2 }); // they come along the land's x, down to the right
  const v = 1.9, U = []; for (let k = 0; k < 26; k++) { const t = ['spearman', 'swordsman', 'guardsman'][Math.floor(k / 2) % 9 < 3 ? 0 : Math.floor(k / 2) % 9 < 6 ? 1 : 2], u = K.who(t), side = (k % 2 ? 0.38 : -0.38), d0 = 5.4 - Math.floor(k / 2) * 0.85; u.climb = { f: (s) => { const d = Math.max(-0.6, d0 + v * s), q = K.I({ x: b.tx + a - 0.5 + d, y: b.ty + a / 2 + side }); return [q[0], q[1], 0]; } }; U.push(u); K.each((s) => { u.hidden_ = d0 + v * s < -0.5; }); }
  { const R = K.R, f = R.drawUnit && R.drawUnit.bind(R); if (f) R.drawUnit = (c, u, ...q) => (u.hidden_ ? undefined : f(c, u, ...q)); }
  const post = [[1.2, -1.2], [3.2, -3.4]].map(([l, w]) => { const u = K.who('guardsman'), p = K.P(l, w), q = K.I({ x: p[0], y: p[1] }); u.climb = { f: () => [q[0], q[1], 1], stands: () => true }; return u; });
  for (let r = 0; r < 3; r++) for (let k = 0; k < 7; k++) { const u = K.who(r ? 'spearman' : 'guardsman'), p = K.P(4.6 + k * 0.62 + r * 0.5 + (K.rnd() - 0.5) * 0.1, -2.9 + k * 0.62 - r * 0.9 + (K.rnd() - 0.5) * 0.1), q = K.I({ x: p[0], y: p[1] }); u.climb = { f: () => [q[0], q[1], 2], stands: () => true }; }
  for (const [t, l, w, look] of [['house', 4.6, -8.4, 0], ['house', -8.6, -3, 1], ['smithy', -8, 3.4, 0], ['house', 9, -6, 2], ['range', -3, -11]]) K.house(t, l, w, { r: 2, look }); for (const [n, l, w] of [['armsrack_ochre', -4.4, 1.2], ['campspears', -2.6, 2], ['woodpile', -5.6, 2.2]]) K.decor(n, l, w);
  K.walks(K.who('villager'), [[-7, 6.4], [0, 6.2]], 1.2, -2); K.walks(K.who('villager'), [[-3.6, 4.4], [1.6, 6.8]], 1.2, -2, 'food'); K.dusty = [[U, 0.18, 0.5]];
  K.camera([[-1, 3.3, 0.4, -1.5], [2.6, 3.6, 1.2, -0.5]]); K.light = { tone: ['#ffdcb0', 0.55], sun: [-0.02, -0.08, 1, '#ffa550', 0.48], edge: 0.36 }; K.air = { grey: 0.14, deep: 0.5, glow: 0.22, far: [0.1, 3], near: [0.86, 5], mist: ['#ffdcae', 0.18, 0, 0.45, 1], beams: ['#ffc27a', 0.26, 0.5], motes: 0.3 };
  return { ...K.count(), C, worth, a, door };
} };
