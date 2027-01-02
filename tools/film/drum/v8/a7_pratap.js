// Maharana Pratap at Haldighati, 18 June 1576: on Chetak out of the mouth of the pass, his riders and the Bhil archers behind him, yellow earth, hard morning sun.
module.exports = { battle: 'haldighati', river: 'deep', seconds: 2.5, before: 2, lay: async (K) => {
  const { g, M } = K; K.empty(); K.age(3); const [C, worth] = K.find(-18, 14, -11, 8, (x, y) => { let s = 0; for (let k = 0; k < 40; k++) { const a = k * 0.16, i = Math.floor(x + Math.cos(a) * 15), j = Math.floor(y + Math.sin(a) * 15); if (M.inside(i, j) && M.steep[M.idx(i, j)]) s += 3; } return s; }); K.face(0); K.war(); K.gone((e) => (e.kind === 'node' || e.kind === 'building') && (() => { const [l, w] = K.I(e); return l > -18 && l < 16 && w > -7 && w < 6; })()); K.marks((m) => Math.hypot(m.x - C[0], m.y - C[1]) < 22);
  const v = 4.2, hero = (K.lead = K.man('pratap', 0, -5, 0)), near = [['hakimkhan', -7.3, -1.5], ['jhala', -7.6, 1.6], ['ramshah', -9.4, 0.1]].map(([t, l, w]) => K.man(t, 0, l, w));
  const F = K.host(['mewarhorse', 'rajput', 'mewarhorse'], 0, -7.8, 16, -8, 5, 0.95, { bend: 1, thin: 0.1, holes: 0 }).filter((u) => { const [l, w] = K.I(u); if (near.some((e) => { const [a, b] = K.I(e); return Math.abs(a - l) < 1.7 && Math.abs(b - w) < 1; }) || (l > -7.6 && Math.abs(w) < 1.3)) { K.gone((q) => q === u); return false; } return true; });
  K.march([hero], v, { sway: 0 }); K.march([...near, ...F], v, { sway: 0.3 }); K.dusty = [[[hero, ...near, ...F], 0.46, 0.85]]; K.dustTone = '#e8c27c';
  const P = (s) => { const [x, y] = K.T(-5 + v * s, 0); return K.Q({ x, y }); }, a = P(-1), b = P(3.4); K.camera([[-1, 3.4, a[0] - 0.9, a[1] - 1.3], [3.4, 3.8, b[0] - 0.5, b[1] - 0.2]]);
  K.light = { tone: ['#ffe2ac', 0.55], sun: [-0.02, -0.06, 1.0, '#ffad4a', 0.55], edge: 0.38 }; K.air = { grey: 0.16, deep: 0.55, glow: 0.22, far: [0.26, 5], near: [0.82, 6], mist: ['#ffdfa6', 0.22, 0, 0.5, 1], beams: ['#ffc878', 0.26, 0.5], motes: 0.3 };
  return { ...K.count(), C, worth };
} };
