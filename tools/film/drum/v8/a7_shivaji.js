// Chhatrapati Shivaji Maharaj on a hill fort of the Sahyadri (Vajragad beside Purandar): he rides out of the gate at the head of his Mavalas, evening light on black stone, cloud below.
module.exports = { battle: 'purandar1665', seconds: 2.5, before: 2, lay: async (K) => {
  const { g, M, R } = K; K.empty(); K.age(4); K.war(); K.C = [202.5, 159]; K.face(0);
  const b = (x, y) => g.ents.find((e) => e.kind === 'building' && e.tx === x && e.ty === y), old = b(202, 156), style = old && old.style; K.gone((e) => e.kind === 'building' && e.tx === 202 && e.ty >= 157 && e.ty <= 160); const gate = g.addBuilding('gate_y', 0, 202, 157, true); gate.style = style; gate.seen = true;
  K.gone((e) => e.kind === 'node' && (() => { const [l, w] = K.I(e); return l > -7 && l < 15 && w > -7 && w < 10 && !(l < 0 && w < 5) ; })());
  { const N = M.size; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const l = i - 202, w = j - 159; if (l > 0 && l < 14 && w > -12 && w < 9 - l * 0.35 && M.steep[j * N + i]) { M.steep[j * N + i] = 0; M.relief[j * N + i] = Math.min(M.relief[j * N + i], 0.3); } } M.ground = null; R.chunkMap = null; R.wornMap = null; } K.marks((m) => { const [l, w] = K.I(m); return l > -1 && l < 11 && w > -6 && w < 4; }); K.wild(-6, 14, 5, 14, 0.45);
  for (const [x, y] of [[198, 155], [195, 155]]) { const h = g.addBuilding('house', 0, x, y, true); if (h) { h.look = x % 3; h.seen = true; } }
  const v = 1.25, hero = (K.lead = K.man('shivajirides', 0, 2.5, 0)), F = []; for (let k = 0; k < 26; k++) F.push(K.man(k % 5 === 4 ? 'matchlockman' : 'mavala', 0, 0.5 - Math.floor(k / 2) * 0.85, (k % 2 ? 0.45 : -0.45) + (K.rnd() - 0.5) * 0.14));
  K.march([hero], v, { sway: 0 }); K.march(F, v, { sway: 0.05 }); const line = []; for (let k = 0; k < 6; k++) line.push(K.man(k % 3 === 2 ? 'spearman' : 'mavala', 0, 1.4 + k * 0.9, -2.7 - (k % 2) * 0.12, 2)); for (let k = 0; k < 6; k++) line.push(K.man('matchlockman', 0, 1.8 + k * 0.9, -3.7 - (k % 2) * 0.15, 2)); K.hold(line);
  K.onWall(['mavala', 'archer', 'mavala'], 0, 9, (e) => e.tx === 202, 0.2, [72, 66]); K.onWall(['mavala'], 0, 4, (e) => e.ty === 163 && e.tx > 198, 0.2, [72, 66]);
  K.dusty = [[[hero, ...F], 0.16, 0.5]];
  const P = (s) => { const [x, y] = K.T(2.5 + v * s, 0); return K.Q({ x, y }); }, a = P(-1), c = P(3.4); K.camera([[-1, 3.1, a[0] - 0.4, a[1] - 0.9], [3.4, 3.7, c[0] - 0.7, c[1] - 0.9]]);
  K.light = { tone: ['#ffc99a', 0.66], sun: [-0.03, -0.06, 1.0, '#ff7a2c', 0.62], edge: 0.42 }; K.air = { grey: 0.16, deep: 0.5, glow: 0.24, far: [0.22, 4], near: [0.82, 6], mist: [['#ffcfa4', 0.26, 0, 0.4, 1], ['#e8c8c4', 0.34, 0.74, 1.3, 1.2]], beams: ['#ffa860', 0.3, 0.5], motes: 0.3 };
  return { ...K.count(), style };
} };
