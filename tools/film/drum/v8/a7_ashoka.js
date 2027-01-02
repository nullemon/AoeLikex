// Samrat Ashoka before Kalinga, about 261 BCE: he rides at a walk at the head of his elephants, early light, the river mist still in the land.
module.exports = { battle: 'kalinga', river: 'deep', seconds: 2.5, before: 2, lay: async (K) => {
  const { g } = K; K.empty(); K.age(2); const [C, worth] = K.find(-16, 9, -11, 8); K.face(7); K.war(); K.gone((e) => (e.kind === 'node' || e.kind === 'building') && Math.hypot(e.x - C[0], e.y - C[1]) < 24 && (() => { const [l, w] = K.Q(e); return !(w > 6.5 || (l > 7 && w < -5)); })()); K.marks((m) => Math.hypot(m.x - C[0], m.y - C[1]) < 20);
  const hero = (K.lead = K.man('ashoka', 0, 0, 0)), v = 1.15, E = [[-3.0, -2.6], [-3.9, 1.0], [-5.0, -5.6], [-6.8, -1.6], [-8.0, -7.4], [-9.4, -4.0], [-10.4, 0.2], [-3.6, -8.6], [-12.4, -6.4], [-13, -2]].map(([l, w]) => K.man('elephant', 0, l, w)).filter(Boolean);
  const far = (L) => L.filter((u) => { const [l, w] = K.I(u); if (E.some((e) => { const [a, b] = K.I(e); return Math.abs(a - l) < 1.5 && Math.abs(b - w) < 1.1; }) || (l > -2.2 && w > -2.2)) { K.gone((q) => q === u); return false; } return true; }), F = far(K.host(['guardsman', 'spearman', 'guardsman', 'archer'], 0, -1.9, 14, -13, 2.2, 0.72, { bend: 0.4, thin: 0.1, holes: 0 }));
  K.march([hero], v, { sway: 0 }); K.march(E, v, { sway: 0.08 }); K.march(F, v, { sway: 0.1 }); K.wild(-20, 16, 2.6, 12, 0.5); K.wild(2, 16, -14, -2, 0.5); K.dusty = [[E, 0.28, 0.8], [F, 0.1, 0.4]]; K.dustTone = '#e6c79a';
  K.camera([[-1, 3.35, -2.5, -1.7], [3.4, 3.9, 1.5, -0.7]]);
  K.light = { tone: ['#eec4a4', 0.66], sun: [1.02, -0.05, 1.0, '#ff9a4a', 0.6], edge: 0.4 }; K.air = { grey: 0.22, deep: 0.5, glow: 0.25, far: [0.3, 5], near: [0.8, 6], mist: ['#ffdcb4', 0.3, 0, 0.5, 1], beams: ['#ffbe7a', 0.3, -0.5], motes: 0.3 };
  return { ...K.count(), C, worth };
} };
