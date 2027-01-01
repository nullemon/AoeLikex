// 9. The first drops fall on the still river: ring upon ring between the lotus.
module.exports = { place: 'narmada', age: 1, river: 'deep', wade: false, seconds: 5.4, before: 2, lay: async (K) => {
  const { M, Z, R } = K; K.empty(); K.noBeasts();
  // a bank that lies across the picture, water before it, near the middle of the land
  let best = null, bs = -1e9; for (let x = 50; x < Z - 50; x += 2) for (let y = 50; y < Z - 50; y += 2) { if (Math.abs(x - y) > R.land.W - 30 || Math.abs(x + y - Z) > R.land.H - 32) continue; K.C = [x, y]; let s = 0; for (let l = -12; l <= 12; l += 2) for (let w = -12; w <= 12; w += 2) { const v = K.floor(...K.P(l, w)), want = w > -4; s += v === 2 ? (want ? 2 : -2) : v === 3 ? -4 : want ? -1.4 : 1; } if (s > bs) { bs = s; best = [x, y]; } } K.C = best; K.look(3, -0.6, 0.2);
  K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 18 && Math.abs(w) < 34 && e.kind !== 'unit' && e.type !== 'tree'; });
  K.decors([['lotus', -2.4, 1.6], ['pads', -1.2, 2.2], ['lotus', -3.6, 2.6], ['pads', 5.8, 0.4], ['lotus', 6.8, 1], ['pads', 7.2, 2.2], ['pads', 0.4, -2.6], ['lotus', 0.6, 2.4], ['pads', -4.8, 1.2], ['lotus', -5.6, 2.2], ['pads', 2.4, 1]]);
  K.beast('egret', -0.6, -6.8, 7, 'stand'); const b = K.beast('buffalo', 3.4, -2, 3, 'lie'); K.beast('egret', 3.4, -2, 3, 'stand', { on: b }); K.beast('buffalo', 5.1, -2.8, 7, 'lie'); K.beast('buffalo', 2.2, -3.2, 2, 'lie'); K.flock('egret', 5, 3, -6.6, -1, -0.2, { when: 1.1, up: 3, wide: 2, gap: 0.2 });
  const r = K.rnd, D = [[0.35, 0, 0, 1.7], [0.95, 6, 1.4, 1.1], [1.35, -4.6, -0.6, 1.2], [1.7, 1.4, 1.8, 1], [2, 4.6, 1.8, 0.9], [2.2, -1.6, -1.8, 0.9]]; for (let t = 2.4; t < 4.8; t += 0.9 / (1 + (t - 2.2) * 3.4)) D.push([t, -11 + r() * 22, -3.4 + r() * 8, 0.35 + r() * 0.5]); K.rings(D.filter(([, l, w]) => K.floor(...K.P(l, w)) >= 2));
  K.sky([[-2, 0.9, 0.3, 0.02, 0, 0.02, 0, 0], [1.8, 1, 0.35, 0.05, 0, 0.25, 0.02, 0.05], [4.8, 1, 0.45, 0.6, 0, 0.8, 0.2, 0.4]]);
  K.hour = (s) => ({ grey: 0.12, tone: '#bcc6d4', gain: '#2c2e32', deep: 0.3 }); K.glide(TALL ? [[0, 1.08, 0, 0], [5.4, 1, 0, 0]] : [[0, 1.16, 40, 0], [5.4, 1, -20, 20]]); return { C: K.C, bs };
} };
