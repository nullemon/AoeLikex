// Peshwa Bajirao: riders and nothing but riders, at full gallop over the plain of the Godavari, late sun, dust.
module.exports = { battle: 'palkhed', river: 'deep', seconds: 2.5, before: 2, lay: async (K) => {
  const { g } = K; K.empty(); K.age(4); const [C, worth] = K.find(-22, 22, -11, 8); K.face(7); K.war(); K.gone((e) => (e.kind === 'node' || e.kind === 'building') && (() => { const [l, w] = K.Q(e); return Math.abs(l) < 30 && w > -16 && w < 7 && !(l > 12 && w < -7); })()); K.marks((m) => Math.hypot(m.x - C[0], m.y - C[1]) < 26);
  const v = 4.6, hero = (K.lead = K.man('bajirao', 0, -6, 0)), near = [['malharrao', -8.3, -1.5], ['ranojishinde', -8.9, 1.5]].map(([t, l, w]) => K.man(t, 0, l, w));
  const F = K.host(['marathahorse', 'ownmaratha', 'marathahorse'], 0, -8.2, 17, -14, 2.6, 1.12, { bend: 1, thin: 0.1, holes: 0, squad: 4 }).filter((u) => { const [l, w] = K.I(u); if (near.some((e) => { const [a, b] = K.I(e); return Math.abs(a - l) < 1.7 && Math.abs(b - w) < 0.9; }) || (l > -8.6 && Math.abs(w) < 1.3)) { K.gone((q) => q === u); return false; } return true; });
  K.march([hero], v, { sway: 0 }); K.march([...near, ...F], v, { sway: 0.35 }); K.wild(-30, 30, 2.8, 12, 0.5); K.wild(-30, 30, -14, 2, 0.25); K.dusty = [[[hero, ...near, ...F], 0.42, 0.8]];
  K.camera([[-1, 3.5, -6 - 4.5 - 2.0, -1.5], [3.4, 3.8, -6 + 4.6 * 3.4 - 1.5, -1.0]]);
  K.light = { tone: ['#ffd9ae', 0.55], sun: [-0.03, -0.05, 1.0, '#ff8c38', 0.6], edge: 0.4 }; K.air = { grey: 0.2, deep: 0.5, glow: 0.25, far: [0.28, 5], near: [0.82, 6], mist: ['#ffd3a0', 0.28, 0, 0.5, 1], beams: ['#ffb066', 0.3, 0.5], motes: 0.3 };
  return { ...K.count(), C, worth };
} };
