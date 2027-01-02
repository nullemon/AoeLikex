// Emperor Krishnadevaraya before Raichur, May 1520: at the head of riders and elephants, the red fort behind them, high clear light turning to gold.
module.exports = { battle: 'raichur', river: 'deep', seconds: 2.5, before: 2, lay: async (K) => {
  const { g } = K; K.empty(); K.age(4); K.need = /_a4/; K.C = [197, 225]; K.face(7); K.war(); { const N = K.M.size, T = K.M.terrain; for (let j = 217; j < 250; j++) for (let i = 180; i < 235; i++) if (T[j * N + i] === 1 && Math.sin(i * 0.7 + j * 0.3) + Math.sin(j * 0.8 - i * 0.4) > -0.9) T[j * N + i] = 0; K.M.ground = null; K.R.chunks.clear(); K.R.lows.clear(); }
  K.gone((e) => (e.kind === 'node' && e.y > 216 && Math.hypot(e.x - 198, e.y - 229) < 26) || (e.kind === 'building' && e.y > 217)); K.marks((m) => Math.hypot(m.x - K.C[0], m.y - K.C[1]) < 24); K.wild(-20, 20, 2.4, 12, 0.5);
  const v = 1.6, hero = (K.lead = K.man('krishnadevaraya', 0, 0, 0)), E = [[-4.4, -2.6], [-6.0, 1.4], [-8.2, -4.6], [-9.6, -0.6], [-12.4, -3]].map(([l, w]) => K.man('warelephant', 0, l, w)).filter(Boolean);
  const F = K.host(['rajput', 'horseman', 'rajput', 'guardsman', 'guardsman'], 0, -2, 16, -4.6, 2.6, 0.82, { bend: 0.5, thin: 0.1, holes: 0 }).filter((u) => { const [l, w] = K.I(u); if (E.some((e) => { const [a, b] = K.I(e); return Math.abs(a - l) < 1.7 && Math.abs(b - w) < 1.1; }) || (l > -2.2 && w > -1.6)) { K.gone((q) => q === u); return false; } return true; });
  K.march([hero], v, { sway: 0 }); K.march(E, v, { sway: 0.08 }); K.march(F, v, { sway: 0.1 }); K.dusty = [[[...E, ...F, hero], 0.24, 0.7]];
  K.onWall(['archer', 'spearman'], 1, 12, (e) => e.y > 213, 0.34, [68, 64]);
  K.camera([[-1, 2.7, -3.0, -3.2], [3.4, 3.2, 3.0, -2.2]]);
  K.light = { tone: ['#f8d2a2', 0.62], sun: [1.02, -0.08, 1.0, '#ffb25a', 0.5], edge: 0.36 }; K.air = { grey: 0.26, deep: 0.5, glow: 0.22, far: [0.22, 4], near: [0.82, 6], mist: ['#ffe2b8', 0.16, 0, 0.4, 1], beams: ['#ffcf90', 0.24, -0.5], motes: 0.25 };
  return { ...K.count() };
} };
