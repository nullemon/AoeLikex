// 7. An elephant and its keeper's boy walk through the tall silver grass by the Kaveri; it parts and closes behind them.
module.exports = { place: 'kaveri', age: 2, river: 'deep', seconds: 8, before: 3, lay: async (K) => {
  K.empty(); K.noBeasts(); K.C = [150, 124]; K.look(2.8, TALL ? -0.9 : 1.6, TALL ? 1 : 0); K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 16 && Math.abs(w) < 18 && e.kind !== 'unit'; }); K.marks((m) => { const [l, w] = K.Q(m); return Math.abs(l) < 18 && Math.abs(w) < 18; });
  K.wild(-22, 22, -20, 20, 0.95);
  const way = (d) => [[-12.6, -12.6 + d], [6, 6 + d], [16, 16 + d]]; K.walk('harsha', way(-0.6), 1.05, { cloth: 0, d: 13.4 });
  // the second stays in the ford, stretches its trunk and sprays water over its back, twice
  const e = K.stand('elephant', -2.5, -3.2, 7, 'guard', { cloth: 0 }), bursts = [[1.5, 3.1], [4.7, 6.3]]; for (const [a, b] of bursts) { K.when(a - 0.35, () => { e.my.hold = 'lift'; }); K.when(b + 0.3, () => { e.my.hold = 'guard'; }); }
  const R = K.R, m = R.sprites.man.units.elephant, tip = [79, -10], r = K.rnd, P = []; 
  for (const [a, b] of bursts) for (let t = a; t < b; t += 0.0024) { const u = (t - a) / (b - a), f = Math.sin(Math.PI * Math.min(1, u * 1.15)) ** 0.5 || 0; P.push({ t, x: -52 - r() * 40 * (0.5 + 0.5 * f), z: (146 + r() * 36) * (0.6 + 0.4 * f), y: (r() - 0.5) * 22, q: 0.5 + r() * 0.8 }); }
  K.more = (c, w, h, s, z) => { const [x0, y0] = R.project(e.x, e.y); c.globalCompositeOperation = 'source-over'; c.lineCap = 'round'; for (const p of P) { const v = s - p.t; if (v < 0 || v > 1.5) continue; const at = (v) => [x0 + (tip[0] + p.x * v) * z, y0 + (tip[1] + p.y * v - p.z * v + 88 * v * v) * z], [x, y] = at(v), [a, b] = at(Math.max(0, v - 0.028)); c.globalAlpha = 0.85 * Math.min(1, v * 20) * (1 - v / 1.5) ** 0.5; c.strokeStyle = p.q > 0.95 ? '#ffffff' : '#d8edf6'; c.lineWidth = p.q * z * 0.78; c.beginPath(); c.moveTo(a, b); c.lineTo(x, y); c.stroke(); } c.globalAlpha = 1; };
  K.rings([[2.3, -2.9, -2.6, 0.8], [2.9, -2, -2.5, 0.6], [5.5, -2.9, -2.6, 0.8], [6.2, -2.2, -2.5, 0.6]]);
  K.flock('egret', 6, 4, -1, 1, -0.5, { when: 2.8, up: 3.4, wide: 2.4, gap: 0.2 });
  const no = await K.trees([['palmyra_1', -9, -9], ['palmyra_2', 7.6, -8.4], ['coconut_1', 11, -5], ['banyan_2', -12.6, 9.6]].filter((q) => K.R.sprites.man.nodes[q[0]]));
  K.hour = () => ({ tone: '#fffaf4', gain: '#1e1e1e', sun: [1, -0.2, 0.7, 'rgba(255,226,190,1)', 0.10], deep: 0.32 }); K.sky([[0, 0.2, 0.42, 0, 0, 0, 0, 0]]);
  K.glide(TALL ? [[0, 1.1, 0, 0], [8, 1, 60, 60]] : [[0, 1.1, -150, -90], [8, 1, 90, 50]]); return { no };
} };
